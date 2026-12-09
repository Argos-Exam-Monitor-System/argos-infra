# T39 · LOAD-007

O método, as condições de aceite e a ordem `1, 3, 3, 1, 1, 3` estão na [SPEC-019](../../docs/infra/specs/019-escala-relatorios-load-007.md). Use somente a stack sintética isolada. A preparação e o pedido de verificação antecedem o piloto.

- [Relatório do ensaio em PDF](relatorio/T39-LOAD-007-relatorio.pdf)
- [Resultados essenciais e instruções de consulta](evidencias/README.md)

## Preparar a stack e as evidências

1. Consulte o [preparo histórico do ensaio T35](https://github.com/Argos-Exam-Monitor-System/argos-infra/blob/b4791e8c9bfe5e9671be920b08d80ce4e31619e9/tests/t35/README.md#imagens-e-configuração-isolada) para compilar as imagens, gerar certificado e truststore e obter as variáveis privadas. Fixe o backend no merge `05070841576d680b916635050b126ab881ccce1e`. No Report `a861df5f55c531db39753c7beb03c6a5e6dcaf9a`, aplique `report-render-observation.patch` somente a uma cópia descartável antes do build. Registre os IDs das imagens, a revisão e o SHA-256 do patch. Use exatamente essa imagem do Report em ambas as escalas. O patch produz eventos `t39_render_started` e `t39_render_finished` para conciliar pelo ID do contêiner, `report_id` e `attempt_id`.
2. Escolha um nome de projeto exclusivo e um diretório de configuração privado, com banco `argos_t39_*`. Na raiz, use nesta ordem `-f compose.yaml -f compose.prod.yaml -f tests/t35/compose.yaml -f carga/load-007/compose.t39.yaml` com `-p`, `--env-file`, `--profile relatorios`. Use imagens T35 referenciando os builds identificados. Valide via `config --quiet` e confira de forma filtrada os nomes de volumes e redes, as portas de loopback e o `report` sem porta publicada. Suba `keycloak api report prometheus grafana`. No overlay T39, API usa `127.0.0.1:28080`, Keycloak `localhost:28081`, Grafana `127.0.0.1:23000` e Prometheus `127.0.0.1:29090`. Para a troca de escala, use `up -d --no-build --scale report=1 report` ou `--scale report=3 report` e mantenha `REPORT_REPLICAS` coerente.
3. Obtenha o access token do professor no `argos-dev` com o client `argos-dashboard`, Authorization Code e PKCE S256, seguindo o roteiro T35 com o novo emissor. Passe o token à sessão que executa o k6. Mantenha-o em memória e evite o histórico do terminal e saídas de depuração HTTP.
4. Valide `python carga/load-007/massa-t48.py <massa>` e gere o SQL com `--output <arquivo-novo> --teacher-sub <sub-da-conta> --teacher-registration <matricula-da-conta>`. Aplique em transação via `psql -v ON_ERROR_STOP=1` no PostgreSQL isolado já migrado. Colisões abortam a carga, preservando o banco existente. `assinatura` dos eventos fica nula, conforme a migração V4, e a assinatura da versão de blacklist é um marcador do seed histórico para a sessão encerrada. Esse caminho semeia o estado de leitura da T51. Ele não exercita ingestão, HMAC ou assinatura de blacklist. Carregue os JPEGs com o [roteiro da massa T48](https://github.com/Argos-Exam-Monitor-System/argos-report/blob/a861df5f55c531db39753c7beb03c6a5e6dcaf9a/docs/testing/mass50.md). Confira os objetos armazenados pelas chaves e hashes. Exporte a projeção geral do endpoint interno T51 por acesso local autorizado e verifique todos os campos com `python carga/load-007/massa-t48.py <massa> --projection <t51.json>`.
5. Faça um POST de verificação pela API pública. Confira `202`, o ID, a conclusão `ready`, o download com SHA-256 correspondente, a renderização atribuída ao contêiner e o conteúdo do PDF conforme a SPEC. Esse pedido fica fora do piloto. Na preparação de três réplicas, confira os três endpoints do Report no Prometheus, os consumidores no broker e a associação aos IDs dos contêineres. Preserve o mapa IP → contêiner por tentativa. Valide a cadência efetiva da coleta de fila e a comparação de relógios, além da coleta de CPU e memória. A série padrão de 15 s do Grafana não tem a resolução exigida para as janelas oficiais.

## Executar uma tentativa

Use k6 local com as variáveis abaixo. Em PowerShell 7, informe os tokens com `Read-Host -MaskInput` e remova as variáveis de processo após a tentativa. O access token padrão do dashboard dura 300 s e a tentativa pode durar mais. `renovar-token.py` usa o refresh token originado na troca do Authorization Code com PKCE. Ele mantém apenas um estado de renovação em memória, protegendo o canal de loopback com uma chave aleatória do processo. A renovação fica fora dos tempos HTTP da API. A checagem de claims no k6 verifica validade temporal, emissor e papel, enquanto a API verifica a assinatura e a autorização. O servidor de renovação fecha com o processo do k6.

| Variável | Valor |
| --- | --- |
| `T39_API` | Origem HTTP(S) de loopback. Padrão `http://127.0.0.1:18080`, no overlay T39 use `http://127.0.0.1:28080` |
| `T39_ISSUER` | Emissor do token. Na T39 `http://localhost:28081/realms/argos-dev` |
| `T39_TOKEN` | Bearer de professor, obtido pelo client `argos-dashboard` |
| `T39_REFRESH_TOKEN` | Refresh token da mesma troca PKCE, entregue ao wrapper Python. O k6 recebe apenas o access token e a referência do canal de loopback. |
| `T39_K6_PID_FILE` | Opcional. Arquivo local para o PID do k6, para observar CPU e memória no host |
| `T39_MANIFEST` | Caminho absoluto ou relativo ao script para `manifest.json` da T48 |
| `T39_RUN_ID` | Identificador único da tentativa |
| `T39_REQUESTS` / `T39_ARRIVAL_SECONDS` | Perfil inicial `60` e `60`, respectivamente. Ajustes são registrados na calibração e congelados antes das rodadas oficiais |
| `T39_VUS` | VUs pré-alocados, por padrão uma por pedido da rodada. Fixar igualmente para as duas escalas |
| `T39_SUMMARY` | Caminho para o resumo JSON da tentativa. Use um arquivo novo para separar o resumo da saída do terminal |

```text
k6 inspect -e T39_RUN_ID=inspect -e T39_MANIFEST=<manifesto> carga/load-007/load-007.js
python carga/load-007/renovar-token.py k6 run -e T39_SUMMARY=<resumo-k6.json> --log-format raw --console-output <eventos.jsonl> carga/load-007/load-007.js
python carga/load-007/resumir.py <eventos.jsonl> <resumo-k6.json>
```

Escolha arquivos novos fora da árvore rastreada para cada tentativa. O executor agenda os POSTs em taxa aberta em uma janela de chegadas. Cada VU continua o polling do próprio pedido por até 300 s desde o POST, sem alterar a taxa dos novos POSTs enquanto houver VUs disponíveis. Os GETs seguem a grade de 5 s. A última consulta regular pode partir aos 295 s e sua resposta precisa chegar até o prazo. Se faltar tempo para uma consulta concluída, o resultado é timeout. O resumo preserva erros e `dropped_iterations`. O p95 usa posto `ceil(0,95 × n)` e os tempos HTTP do resumo correspondem ao intervalo observado pelo gerador, incluindo a espera pela resposta.

O JSONL do k6 comprova o resultado observado pela API. Para a vazão, concilie cada ID com o `generated_at` persistido exportado depois da drenagem, inclusive IDs cujo estado só foi confirmado depois do polling. Use a janela e o método de incerteza da SPEC. Em processo separado execute `python carga/load-007/coletar-fila.py <fila.jsonl> --seconds <duração>`, a partir de antes das submissões até depois da drenagem. O overlay publica o exporter RabbitMQ apenas em loopback e configura a atualização para 1 s nas duas escalas. Confirme com `rabbitmq-diagnostics environment` e verifique no preflight a resposta da série a mudanças observáveis na fila. [Coleta e atualização das métricas do RabbitMQ](https://www.rabbitmq.com/docs/prometheus)

Exporte a leitura pós-drenagem com as colunas CSV `id,status,generated_at`, uma linha por ID aceito, com estado público e timestamp UTC ou com fuso. Para calcular a janela, execute `python carga/load-007/vazao.py <eventos.jsonl> <fila.jsonl> <relatorios.csv> --offset-min-ms <mínimo> --offset-max-ms <máximo>`. Informe os limites aferidos de relógio da API menos relógio do coletor antes e depois da rodada. O cálculo informa elegibilidade da série de fila e taxas nominal, mínima e máxima em relatórios/s. Confira também a saúde, os consumidores esperados e os demais critérios da SPEC antes de usar a janela. `python carga/load-007/comparar.py <R1.json> <R2.json> <R3.json> <R4.json> <R5.json> <R6.json>` aplica as medianas e a verificação do limiar de 20%, preservando a classificação inconclusiva quando o intervalo cruza esse limiar.

Use `docker stats` filtrado pelos IDs do projeto isolado, com timestamps externos, e métricas do processo do k6 para CPU e memória. Exporte `docker logs` em um arquivo por contêiner desde antes da rodada. Use `python carga/load-007/verificar-render.py <ids.txt> --replicas <1-ou-3> <logs-por-contêiner>` quando todos os contêineres da verificação tiverem de participar. O arquivo de IDs contém um UUID por linha. Para o conteúdo do PDF, compile `VerificarPdfT39.java` em diretório temporário com o classpath de testes do Report e rode `br.edu.argos.report.VerificarPdfT39 <pdf...>` a partir da raiz do Report que contém a massa e as classes da T48. Use os JARs e as classes de teste de uma mesma compilação. O verificador reaproveita a conferência das 80 imagens por evento e participação do `Mass50ReportTest`.

Registre a razão e preserve todos os dados de uma tentativa interrompida ou repetida. Finalize com `stop` caso seja preciso liberar a máquina preservando filas, objetos e volumes.

## Casos fora da janela de carga

Para **MQ-013**, use uma sessão sintética exclusiva. Pare o Report, emita 30 pedidos pela API de criação e confira no broker `30 ready`, `0 unacked` e `0 consumidores` para `api.relatorios.gerar`. Inicie as três réplicas e concilie os 30 estados, eventos de renderização por contêiner, downloads e versões definitivas. A participação das três réplicas e a unicidade da renderização exigem evidência da trilha completa.

Para **NFR-35**, registre o POST de relatório e a leitura da sessão enquanto os workers estão parados nas duas configurações. Na retomada, registre `ready`. Reenvie de forma controlada uma mensagem válida do mesmo ID pelo broker isolado e confira que ela preserva a renderização e a versão. Para a falha persistente, use outra sessão sintética com uma evidência declarada `received` cujo JPEG nunca foi carregado. Correlacione as três tentativas, `failed`, ausência de PDF e encaminhamento por `delivery_limit`. Se consultar o conteúdo da DLQ, use leitura com requeue e confira que a mensagem permanece. Execute um pedido saudável como controle.
