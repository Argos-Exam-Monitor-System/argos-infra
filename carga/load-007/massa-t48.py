"""Valida a massa sintética T48 e gera SQL para o PostgreSQL isolado da T39."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from uuid import UUID, uuid5


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def index(rows, key):
    result = {row[key]: row for row in rows}
    if len(result) != len(rows):
        raise ValueError(f"Valor duplicado em {key}")
    return result


def load_fixture(root):
    manifest = read_json(root / "manifest.json")
    general = read_json(root / "session-report-data.json")
    events = read_json(root / "source-events.json")
    session = general["session"]
    participants = index(general["participants"], "participation_id")
    connections = {
        c["connection_id"]: (p, c) for p in participants.values() for c in p["computers"]
    }
    images = index(manifest["evidence"], "event_id")
    alerts = index(general["alerts"], "event_id")
    if (manifest["fixture_version"] != "argos-t48-mass50-v1"
            or session["id"] != manifest["session_id"]
            or session["teacher"]["id"] != manifest["teacher_id"]
            or set(participants) != set(manifest["participation_ids"])
            or (len(participants), len(connections), len(events), len(alerts), len(images))
            != (50, 100, 280, 80, 80)
            or len({c["computer_id"] for _, c in connections.values()}) != 100
            or len({row["event"]["event_id"] for row in events}) != 280
            or set(alerts) != set(images)):
        raise ValueError("Manifesto e dados T48 incompatíveis")

    by_connection = defaultdict(list)
    for row in events:
        participant, _ = connections[row["connection_id"]]
        event = row["event"]
        event_id = event["event_id"]
        if (row["session_id"] != session["id"]
                or row["participation_id"] != participant["participation_id"]
                or row["participant_id"] != participant["participant_id"]
                or event["origin"] != "client"
                or event["classification"] != ("alert" if event_id in alerts else "record")):
            raise ValueError(f"Vínculo de evento inválido: {event_id}")
        by_connection[row["connection_id"]].append(row)
        if event_id not in alerts:
            if "evidence" in event:
                raise ValueError(f"Registro com evidência inesperada: {event_id}")
            continue
        image = images[event_id]
        evidence = event["evidence"]
        key = f"sessoes/{UUID(session['id'])}/{UUID(row['participation_id'])}/{UUID(image['evidence_id'])}.jpg"
        expected_evidence = {field: image[field] for field in ("evidence_id", "storage_key", "sha256")}
        expected_evidence["status"] = "received"
        if (image["participation_id"] != row["participation_id"] or image["storage_key"] != key
                or image["file"] != f"evidence/{key}" or alerts[event_id]["evidence"] != evidence
                or evidence != expected_evidence):
            raise ValueError(f"Evidência não corresponde ao manifesto: {event_id}")
        content = (root / "evidence" / key).read_bytes()
        if sha256(content).hexdigest() != image["sha256"]:
            raise ValueError(f"SHA-256 divergente no JPEG do evento {event_id}")
        image["size"] = len(content)

    for connection in connections:
        sequences = sorted(row["sequence"] for row in by_connection[connection])
        if not sequences or sequences != list(range(1, len(sequences) + 1)):
            raise ValueError(f"Sequência não contígua na conexão {connection}")
    return general, by_connection, images


def literal(value):
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, int):
        return str(value)
    return "'" + str(value).replace("'", "''") + "'"


def insert(table, **fields):
    return f"INSERT INTO {table} ({', '.join(fields)}) VALUES ({', '.join(map(literal, fields.values()))});"


def normalized_projection(projection):
    participants = index(projection["participants"], "participation_id")
    for participant in participants.values():
        participant["computers"] = index(participant["computers"], "connection_id")
    return projection["session"], participants, index(projection["alerts"], "event_id")


def seed(general, groups, images, subject, registration):
    session = general["session"]
    session_id = UUID(session["id"])
    teacher = session["teacher"]
    created = session["created_at"]
    preset = uuid5(session_id, "preset-t39")
    statements = [
        "BEGIN;",
        "SET LOCAL standard_conforming_strings = on;",
        "DO $$ BEGIN IF current_database() !~ '^argos_t39_[a-z0-9_]+$' THEN "
        "RAISE EXCEPTION 'A massa só pode ser carregada em banco isolado argos_t39_*'; END IF; END $$;",
        insert("usuarios", id=teacher["id"], identity_subject=subject, matricula=registration,
               nome_completo=teacher["name"], criado_em=created),
        insert("presets_blacklist", id=preset, nome="Massa sintética T39", autor_tipo="sistema", criado_em=created),
        insert("sessoes_avaliacao", id=session_id, professor_id=teacher["id"], preset_id=preset,
               titulo_avaliacao=session["title"], turma=session["class_group"], descricao=session["description"],
               status="finalizada", horario_limite=session["deadline"], tipo_encerramento="horario_limite",
               codigo_acesso_hash=sha256(session_id.bytes).hexdigest(), codigo_acesso_gerado_em=created,
               blacklist_versao_atual=1, criado_em=created, iniciado_em=session["started_at"],
               finalizado_em=session["ended_at"]),
        insert("versoes_blacklist_sessao", id=uuid5(session_id, "blacklist-v1"), sessao_id=session_id,
               versao=1, conteudo='{}', assinatura="seed-historico-t39", criado_em=created),
    ]
    for participant in general["participants"]:
        participation_id = participant["participation_id"]
        participant_id = participant["participant_id"]
        joined = participant["joined_at"]
        statements.extend([
            insert("usuarios", id=participant_id, identity_subject=f"t39-{participant_id}",
                   matricula=participant["registration"], nome_completo=participant["name"], criado_em=created),
            insert("participacoes", id=participation_id, sessao_id=session_id, participante_id=participant_id,
                   status_participacao="encerrado", aviso_aceito_em=joined, ingresso_tardio=participant["late_entry"],
                   verificado_por_id=teacher["id"], verificado_em=joined, criado_em=joined,
                   encerrado_em=participant["left_at"]),
        ])
        for computer in participant["computers"]:
            connection = computer["connection_id"]
            computer_id = computer["computer_id"]
            events = groups[connection]
            statements.extend([
                insert("computadores", id=computer_id, identificador_hash=sha256(UUID(computer_id).bytes).hexdigest(),
                       nome_host=computer["hostname"], criado_em=created),
                insert("conexoes", id=connection, participacao_id=participation_id, computador_id=computer_id,
                       sistema_operacional="Windows", conta_so=participant["registration"], conta_so_divergente=False,
                       status_conexao="encerrada", ingressado_em=computer["joined_at"],
                       ultimo_numero_sequencia=max(row["sequence"] for row in events),
                       encerrado_em=computer["ended_at"]),
            ])
            for row in events:
                event = row["event"]
                event_id = event["event_id"]
                image = images.get(event_id, {})
                statements.append(insert(
                    "eventos", id=event_id, conexao_id=connection, numero_sequencia=row["sequence"], origem="cliente",
                    tipo_evento=event["type"], classificacao="alerta" if image else "registro",
                    item_blacklist=event.get("blacklist_item"), blacklist_versao=1,
                    dados_evento=json.dumps(event["data"], ensure_ascii=False), ocorrido_em=event["occurred_at"],
                    recebido_em=event["received_at"], assinatura=None, divergencia_classificacao=False,
                    evidencia_id=image.get("evidence_id"), evidencia_sha256=image.get("sha256"),
                ))
                if image:
                    statements.append(insert(
                        "evidencias", id=image["evidence_id"], evento_id=event_id, sha256=image["sha256"],
                        storage_key=image["storage_key"], status_evidencia="recebida", tamanho_bytes=image["size"],
                        recebida_em=event["received_at"], criado_em=event["received_at"],
                    ))
    return "\n".join([*statements, "COMMIT;", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--output", type=Path, help="cria arquivo SQL novo")
    parser.add_argument("--teacher-sub", type=UUID, help="sub da conta sintética do professor da rodada")
    parser.add_argument("--teacher-registration", help="matrícula da mesma conta no realm isolado")
    parser.add_argument("--projection", type=Path, help="compara o JSON da T51 real com a massa")
    args = parser.parse_args()
    if args.output and not (args.teacher_sub and args.teacher_registration):
        parser.error("--output exige --teacher-sub e --teacher-registration")
    general, groups, images = load_fixture(args.fixture)
    if args.projection:
        actual = normalized_projection(read_json(args.projection))
        expected = normalized_projection(general)
        for name, observed, reference in zip(("sessão", "participantes", "alertas"), actual, expected):
            if observed != reference:
                raise ValueError(f"Projeção T51 diverge da massa em {name}")
    if args.output:
        sql = seed(general, groups, images, args.teacher_sub, args.teacher_registration)
        with args.output.open("x", encoding="utf-8", newline="\n") as output:
            output.write(sql)
    print(f"Massa T48 validada: 50 participações, {len(groups)} conexões, 280 eventos e {len(images)} JPEGs")


if __name__ == "__main__":
    main()
