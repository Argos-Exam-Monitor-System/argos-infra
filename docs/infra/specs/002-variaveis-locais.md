# SPEC-002 — Variáveis e segredos locais (retrospectiva)

Fonte: [issue #2](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/2), fechada; commits `3e82844` e `71815b2`; `.env.example`, `.gitignore`, `compose.yaml` e README. Aprovação histórica não verificada.

Objetivo: padronizar configuração dos quatro serviços e evitar segredos reais no Git. A árvore contém exemplo local, variáveis obrigatórias no Compose, `.env` ignorado e orientação de configuração. Os bancos e usuários do backend e Keycloak foram separados no código. Consultar o README para variáveis e limites de uso local.

Evidência: issue fechada e arquivos presentes. Inicialização com ambiente limpo e ausência histórica de segredos não foram comprovadas; testes históricos A EXECUTAR. Não se conclui segurança de produção a partir dessa configuração.
