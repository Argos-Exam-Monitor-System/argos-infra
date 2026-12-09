# Evidências da T39 · LOAD-007

O [relatório](../relatorio/T39-LOAD-007-relatorio.pdf) apresenta a análise do ensaio de 08/12/2026. A [SPEC-019](../../../docs/infra/specs/019-escala-relatorios-load-007.md) registra os critérios, a calibração, as tentativas e a precisão dos cálculos.

- [Perfil congelado](perfil-congelado.json) com a ordem das escalas, o volume, a janela de chegadas e os tempos do ensaio.
- [Resultados das seis rodadas oficiais](rodadas-oficiais.csv) com contagens, latências, drenagem e elegibilidade da fila. O p95 até `ready` é apurado por rodada. Os finais `_min_30s` e `_max_30s` nas contagens indicam a faixa de incerteza da correlação dos relógios.

Os 540 pedidos oficiais foram aceitos e chegaram a `ready` sem erros HTTP. A mediana nominal observada passou de 0,800 para 1,367 relatórios/s, aumento descritivo de 70,8%. As rodadas 3 e 6, ambas com três instâncias, ficaram abaixo do mínimo de três mensagens prontas na janela de 30 s. A comparação formal do ganho e o aceite integral de NFR-36 ficaram inconclusivos. Uma nova medição permanece como pendência futura.

MQ-013 passou com 30 mensagens enfileiradas antes da liberação, 10 renderizações únicas em cada um dos três contêineres e uma versão final por ID. NFR-35 passou com resposta da API enquanto o Report estava parado, geração única após reentrega e uma falha encaminhada à DLQ após três tentativas. Os dois cenários usaram sessões separadas das rodadas oficiais.

## Consultar os registros brutos

O pacote completo está no arquivo `T39-evidencias.zip` preservado com a entrega da T39. Para consultar os registros em outra máquina, obtenha uma cópia do ZIP com a equipe responsável pelo ensaio e confira o SHA-256 abaixo.

```text
fd388accc2ca1769d24921d92f4c72d8da514f83599ebf050a2a48ad62c34c9e
```

Abra `oficial-1-1r` a `oficial-6-3r` para consultar `eventos.jsonl`, `fila.jsonl`, `relatorios.csv`, `relogios.json`, `vazao.json` e as séries de recursos de cada rodada. `mq013/` e os diretórios `nfr35-*/` guardam as evidências dos cenários separados. O inventário sanitizado e as reservas oficiais permitem conferir as versões definitivas. A checagem do conteúdo dos 540 PDFs está nos seis arquivos `pdf-check.log`.
