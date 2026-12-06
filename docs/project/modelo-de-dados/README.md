# Modelo de dados

[`der-rev3.dbml`](der-rev3.dbml) é o DER rev. 3, de 01/12/2026, copiado do Drive (`Diagrama de Modelo Relacional rev. 3 (01-12).dbml`). Abre no [dbdiagram.io](https://dbdiagram.io).

O comentário no topo do arquivo diz que o `PD-06` segue em aberto; ele foi decidido em 03/12 e não muda tabelas (veja o [registro de decisões](../decisoes.md)).

A migração que implementa o modelo é a `V2` do argos-backend (spec 009 daquele repositório). A `V4` (spec 015, T20) acrescenta `evidencia_id` e `evidencia_sha256` em `eventos` e deixa o evento do cliente sem assinatura quando ele chega sem chave (`015-P-02`, `015-P-07`). A `V5` (T48) cria `reservas_geracao_relatorio`, a reserva da geração de cada relatório (`0612-reservas`), e a `V6` (T52) só acrescenta índices de consulta em `auditoria`. Os enums do banco ficam em português, como no DER; a API expõe os mesmos valores em inglês.

As imagens do DER rev. 3 (PNG e PDF) ainda precisam ser adicionadas a esta pasta.
