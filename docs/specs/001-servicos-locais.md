# SPEC-001 — Serviços locais (retrospectiva)

Fonte: [issue #1](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/1), fechada; commits `3e82844`, `71815b2`, `fe25161`; `compose.yaml`, `minio/Dockerfile`, `postgres/init-keycloak-db.sh`. Aprovação histórica e resultados dos testes não estão disponíveis.

Objetivo e escopo solicitados: quatro serviços locais, rede, volumes, health checks, portas locais e bucket privado de evidências, sem deploy de produção. Estado atual observado: PostgreSQL, RabbitMQ, MinIO, Keycloak e job `minio-init`; versões, portas, volumes e verificações em [arquitetura](../reference/architecture.md). Script configura banco separado para Keycloak; job cria bucket e aplica política privada. Configuração de desenvolvimento não comprova produção.

Evidência de conclusão: issue fechada e código presente; os critérios históricos de inicialização, persistência e consoles não têm evidência de execução disponível. Status desses testes: A EXECUTAR, não PASS. Validação sintática do Compose realizada nesta organização não demonstra inicialização nem persistência. Fontes posteriores descrevem serviços adicionais que não constam deste Compose.
