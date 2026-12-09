"""Operações reais da API e coordenação dos participantes de cada sessão."""

import hashlib
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from common import PRIVATE, LocalHTTP, identifier, millis, require, save


def iso_now(seconds=0):
    return (datetime.now(timezone.utc) + timedelta(seconds=seconds)).isoformat(timespec="milliseconds")


class Service:
    def __init__(self, cfg, tokens):
        self.api = cfg["api"] + "/api/v1"
        self.http = LocalHTTP([cfg["api"]])
        self.tokens = tokens

    def teacher(self, session, path="", method="GET", status=200, **kwargs):
        return self.http.expect("API professor " + method + " " + (path.split("?")[0] or "/sessions/{id}"),
                                self.api + "/sessions/" + session["id"] + path, method,
                                status=status, token=self.tokens.teacher(session["teacher"]), **kwargs)

    def catalog_preset(self, run_id, teacher):
        token = self.tokens.teacher(teacher)
        catalog = self.http.expect("Catálogo", self.api + "/catalog", token=token)
        item = next((row for row in catalog if row["id"] == "ca7a1060-0000-4000-8000-000000000101"
                     and row.get("category") == "program" and row.get("rules", {}).get("process_names")), None)
        require(item is not None, "Item de programa previsto no catálogo real está indisponível.")
        preset = self.http.expect("Criar preset", self.api + "/presets", "POST", status=201, token=token,
                                  body={"name": run_id, "items": [{"catalog_item_id": item["id"]}]})
        return identifier(preset["id"]), {"name": item["name"], "executable": item["rules"]["process_names"][0]}

    def create(self, state, teacher, preset):
        run_id = state["run_id"]
        title = f"{run_id} / sessão {len(state['sessions']) + 1}"
        body = {"title": title, "class_group": "T38", "deadline": iso_now(3900), "preset_id": preset}
        journal = PRIVATE / (run_id + ".json")
        entry = {"title": title, "teacher_id": teacher["id"]}
        state["sessions"].append(entry)
        save(journal, state)
        response = self.http.expect("Criar sessão", self.api + "/sessions", "POST",
                                    status=201, token=self.tokens.teacher(teacher), body=body)
        entry["id"] = identifier(response["id"])
        save(journal, state)
        return {"id": entry["id"], "title": title, "teacher": teacher, "code": response["code"]}

    def enroll_all(self, run_id, sessions, accounts, tokens, members):
        def enroll(i):
            session = sessions[i // members]
            account = accounts[i]
            hostname = f"T38-{run_id[-8:]}-{i + 1:03d}"
            token = tokens[i]
            body = {"code": session["code"], "notice_accepted_at": iso_now(),
                    "computer_id_hash": hashlib.sha256(f"{run_id}/{i}".encode()).hexdigest(),
                    "hostname": hostname, "windows_user": account["matricula"], "os": "Windows 11 Pro",
                    "initial_state": {"programs": [], "browser_extensions": [], "vscode_extensions": [],
                                      "monitors": [], "network": {"interfaces": []}, "proxy": {"enabled": False}}}
            joined = self.http.expect("Ingresso sintético", self.api + "/enrollments", "POST",
                                      status=201, token=token, body=body)
            return {"token": token, "subject": account["id"], "session": session["id"], "host": hostname,
                    "participation": identifier(joined["participation_id"]),
                    "connection": identifier(joined["connection_id"]), "index": i}

        def approve(client):
            session = sessions[client["index"] // members]
            approved = self.http.expect("Aprovar participação", self.api + "/participations/" +
                                        client["participation"] + "/approve", "POST",
                                        token=self.tokens.teacher(session["teacher"]))
            require(approved["status"] == "approved" and approved["session_id"] == session["id"]
                    and approved["id"] == client["participation"]
                    and approved["participant"]["registration"] == accounts[client["index"]]["matricula"],
                    "Aprovação com associação divergente.")

        with ThreadPoolExecutor(max_workers=8) as pool:
            clients = list(pool.map(enroll, range(len(accounts))))
            list(pool.map(approve, clients))
        return clients

    def end_registered(self, entry):
        if "id" in entry:
            self.end(entry)
            return
        # A resposta de criação pode ter se perdido após a persistência.
        for page in range(20):
            rows = self.http.expect("Recuperar sessão sintética", self.api + f"/sessions?page={page}&size=100",
                                    token=self.tokens.teacher(entry["teacher"]))
            matches = [session for session in rows["items"] if session["title"] == entry["title"]]
            require(len(matches) <= 1, "Sessões com título sintético ambíguo.")
            if matches:
                self.end(entry | {"id": identifier(matches[0]["id"])})
                return
            if page + 1 >= rows["total_pages"]:
                return
        require(False, "Limite de páginas na recuperação da sessão sintética.")

    def find_preset(self, title, teacher):
        token = self.tokens.teacher(teacher)
        presets = self.http.expect("Recuperar preset sintético", self.api + "/presets", token=token)
        matches = [preset for preset in presets if preset["name"] == title]
        require(len(matches) <= 1, "Presets com nome sintético ambíguo.")
        return identifier(matches[0]["id"]) if matches else None

    def end(self, session):
        current = self.teacher(session)
        require(current["title"] == session["title"], "Título da sessão difere do diário T38.")
        if current["status"] != "finished":
            self.teacher(session, "/end", "POST")

    def report_health(self, report_id, teacher):
        return self.http.expect("Consultar relatório", self.api + "/reports/" + identifier(report_id),
                                token=self.tokens.teacher(teacher))

    def download(self, path, teacher):
        return self.http.call(self.api + path, token=self.tokens.teacher(teacher), timeout=12, limit=50 * 1024 * 1024)


def online_snapshot(sessions, clients, service):
    by_session = {session["id"]: {} for session in sessions}
    for client in clients:
        by_session[client["session"]][client["participation"]] = client
    by_client = {}
    counts = []
    for session in sessions:
        started = millis()
        response = service.teacher(session, "/participations", timeout=2)
        completed = millis()
        targets = by_session[session["id"]]
        require({row["id"] for row in response} == targets.keys(), "Conjunto de participações da sessão divergente.")
        online = 0
        for row in response:
            target = targets.get(row["id"])
            if target is None or row["session_id"] != session["id"]:
                continue
            for connection in row["connections"]:
                if connection["id"] == target["connection"]:
                    active = (row["status"] == "approved" and connection["status"] == "online")
                    online += active
                    by_client[target["index"]] = {"status": connection["status"], "active": active,
                                                   "started": started, "ended": completed,
                                                   "last_seen": connection["last_seen_at"]}
        counts.append(online)
    return counts, by_client
