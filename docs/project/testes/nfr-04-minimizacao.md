# NFR-04 · Minimização (registro)

| Campo | Plano de Testes 5.6 |
| --- | --- |
| Caso | NFR-04 · Minimização · alta prioridade |
| Requisito | RNF-04, com RF-29 e PD-03 para título da janela |
| Procedimento | Navegação em sites fora da blacklist, com e sem lista de sites esperados |
| Critério | Sites registrados somente quando correspondem à blacklist ou, quando houver, à lista de sites esperados; sem gravação contínua; print só em alertas. Título da janela em foco gravado como registro. |

A descrição e os critérios vêm da linha NFR-04 do [Plano 5.6](plano-de-testes.md#12-testes-dos-requisitos-não-funcionais). A [SPEC-022](../../infra/specs/022-lgpd-readme-infra.md) fixa as versões do Cliente, do Backend e dos demais repositórios.

## Verificação de 09/12/2026

Foi feita a revisão do caso, dos contratos e das decisões. O fluxo foi conferido da leitura da aba ativa até a fila SQLite e o processamento no Backend. A auditoria confrontou a classificação esperada com os resultados dos testes existentes do Cliente e com o ensaio sintético já registrado na SPEC-009. Também conferiu os caminhos de título da janela, sinal de captura e associação de evidência. As fontes disponíveis permitem identificar uma violação do critério de URL sem repetir o ensaio Windows nesta rodada.

Execução local sequencial com Cargo offline, dois jobs e um thread de testes. Os artefatos de compilação ficaram em `/tmp/argos-t43-cargo`.

```bash
cargo test --offline --locked -j 2 --target-dir /tmp/argos-t43-cargo \
  -p argos-rules --test environment without_a_blacklist_the_address_is_only_a_record -- --test-threads=1
cargo test --offline --locked -j 2 --target-dir /tmp/argos-t43-cargo \
  -p argos-client --test monitor -- --test-threads=1
```

O teste de regras passou, e os 14 testes de monitor passaram com o servidor sintético em loopback. O teste `browser_address_becomes_alert_or_record` confirma que a URL fora da blacklist com parâmetros chega à fila. A primeira tentativa do monitor foi bloqueada pelas permissões locais de socket e repetida com acesso ao loopback. O sucesso da suíte comprova o comportamento atual, cuja gravação de URLs fora da lista viola o critério oficial.

| Cenário e requisito | Dado, finalidade e armazenamento | Acesso e retenção | Evidência e resultado |
| --- | --- | --- | --- |
| Site sem correspondência na blacklist e sem lista de sites esperados · RNF-04, RF-27 | `browser_url_changed` com URL e parâmetros, navegador, PID e flags. O endereço subsidia a classificação. O caminho checado grava `record` em SQLite e transmite o evento, que a API persiste no PostgreSQL | Participante origina o evento. Leitura funcional para docente responsável e coordenação. ACK mantém a linha local. A política de 180 dias ainda não expurga eventos T20 no Backend | **FAIL**. `BrowserTracker::update` anuncia a URL nova e o teste `browser_address_becomes_alert_or_record` espera o registro de URL fora da blacklist. O ensaio CA-03 da SPEC-009 confirma o comportamento com `exemplo.invalid/pagina`. [Rastreamento][browser] · [Teste][monitor] · [Ensaio][ensaio] · [Persistência][processamento] |
| Site fora da blacklist com lista de sites esperados · RNF-04 | A lista deveria restringir o registro às URLs elegíveis. A forma auditada da blacklist contém regras de reconhecimento. A auditoria não identificou lista separada de sites esperados nem filtro correspondente no fluxo do Cliente/Backend | Aplicam-se os mesmos controles e restrições quando um evento é gravado | **BLOCKED** para a variante funcional com lista. A resolução requer configuração disponível e critérios preservados. A decisão sobre correspondência por domínio ou trecho não autoriza marcar o caso como aprovado. [Blacklist](../contratos/blacklist.md) · [Rastreamento][browser] |
| Site que corresponde a domínio ou trecho da blacklist · RNF-04, RF-27 e RF-35 | O Cliente emite alerta quando reconhece item da lista. A API reaplica a regra antes de persistir o evento | Docente responsável e coordenação. Dados associados seguem a retenção dos eventos T20 | Evidência parcial. Teste e ensaio sintéticos cobrem domínio e termo. [Teste][monitor] · [Ensaio][ensaio] · [Eventos e integridade](../contratos/eventos-e-integridade.md) |
| Título da janela em foco · RF-29, PT-PD-03 e CT-045 | `window_focus_changed` contém `window_title`, PID e nome do processo quando disponível. Registro de foco para contextualizar a avaliação, persistido como evento | Acesso e retenção dos eventos de Cliente | Evidência estática e teste existente de notificação de foco. Trate título como registro, inclusive em navegador. [Coletor][janelas] · [Teste][monitor] · [Decisões](../decisoes.md) |
| Captura só em alertas e ausência de gravação contínua · RNF-04, RF-36 e RN-15 | As regras geram intenção de captura em condições específicas. O monitor atual envia o evento sem imagem. Evidências recebe JPEG autorizado e pode armazenar em MinIO, com metadados no PostgreSQL | JWT da prova, SHA-256, bucket privado e consulta via Backend. Lifecycle e Object Lock de 180 dias para JPEG definitivo. Metadados T20 permanecem protegidos | **BLOCKED** para a confirmação integrada do print. A captura nativa da T25 está fora do commit do Cliente. A revisão estática não encontrou gravação contínua, e o fluxo T22/T23 com JPEG sintético não exercita a captura nativa. [Monitor do Cliente][captura] · [Contrato de evidências](../contratos/evidencias.md) |

O [inventário de LGPD](../lgpd.md) registra o tratamento e a retenção por componente. O [registro de decisões](../decisoes.md) permite reter parâmetros em URLs e descreve o evento de página já aberta fora da blacklist. O Plano 5.6 e o RNF-04 continuam com o critério de minimização publicado. A equipe precisa resolver formalmente essa diferença.

## Resultado para a T42

**FAIL por evidência documental e de código.** A primeira variante viola o critério oficial. A auditoria não executou o roteiro integrado do Plano 5.6 com navegador Windows, lista de sites esperados e captura T25. As evidências citadas usam apenas endereços e dados sintéticos.

- Vincular a divergência de registro de URLs ao relatório de incidentes e ao resumo da T42. Registrar as variantes bloqueadas de forma independente.
- Rever a regra com a equipe. Para reexecutar o caso após disponibilizar a lista e a captura nativa, navegar em três páginas sintéticas (blacklist, lista esperada e fora das duas), com e sem lista de sites esperados. Alternar a janela em foco e provocar um alerta autorizado.
- Conferir payloads da fila local e da API, registros de evento e JPEGs associados no MinIO. Registrar a ausência do evento de URL fora das listas, o título como registro, os prints condicionados a alertas e a ausência de gravação contínua.
- Anexar resultados sintéticos com SHAs, ambiente e cenários. Obter revisão pela equipe e por outra pessoa antes de atualizar a issue.

[browser]: https://github.com/Argos-Exam-Monitor-System/argos-client/blob/998b1d950a9efd8637b9d08281128e270953488f/crates/argos-rules/src/browser.rs
[janelas]: https://github.com/Argos-Exam-Monitor-System/argos-client/blob/998b1d950a9efd8637b9d08281128e270953488f/crates/argos-rules/src/windows.rs
[monitor]: https://github.com/Argos-Exam-Monitor-System/argos-client/blob/998b1d950a9efd8637b9d08281128e270953488f/crates/argos-client/tests/monitor.rs
[ensaio]: https://github.com/Argos-Exam-Monitor-System/argos-client/blob/998b1d950a9efd8637b9d08281128e270953488f/docs/specs/009-navegador-integridade-e-ambiente.md
[captura]: https://github.com/Argos-Exam-Monitor-System/argos-client/blob/998b1d950a9efd8637b9d08281128e270953488f/crates/argos-client/src/monitor.rs
[processamento]: https://github.com/Argos-Exam-Monitor-System/argos-backend/blob/5d99acd3c70a3e8510603ad75285d299cba0996d/monitoring/src/main/java/br/edu/argos/monitoring/usecases/ProcessEventBatchUseCase.java
