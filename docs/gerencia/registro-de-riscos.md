# Registro de riscos

Projeto Integrador ARGOS · T44 · 09/12/2026

Reunimos os riscos do nosso Plano de Tarefas (PT, pp. 12–13), a contingência de identidade de PL-D5 e o risco orçamentário identificado na T44. Distribuímos as respostas entre as frentes da [RACI](raci.md) e atualizamos o estado conforme as evidências registradas.

| Risco e fonte | Impacto e gatilho | Responsável e resposta | Estado e próxima ação |
| --- | --- | --- | --- |
| R01 · Base de código atrasada. PT p. 12. | Alto. O marco de base de 30/11 ficou aberto e as dependências passaram a disputar a janela de 01/12. | Cada frente fecha sua parte da base antes de abrir novas tarefas. Conferimos os bloqueios no Project. | O atraso ocorreu na baseline. Conferir nas issues quais dependências foram liberadas e quando. |
| R02 · Atraso no ingresso e nos eventos. PT p. 12. T13–T15 e T20. | Alto. Sem sessão, ingresso ou eventos na API, cliente e dashboard perdem a integração do marco. | Nathan com apoio de Vitor. Cliente e dashboard avançam com dados sintéticos aderentes ao OpenAPI enquanto a API é concluída. | Acompanhar pelo próximo teste integrado. Registrar a liberação das dependências pelas issues. |
| R03 · Cliente sem código inicial. PT p. 12. T01 e T19. | Alto. A ausência de base executável compromete captura e demonstração. | Murilo parte da sonda e usa servidor simulado para desenvolver os modos de captura enquanto a API é preparada. | Ocorrência registrada no plano. Conferir o fechamento com evidência da execução do cliente no fluxo integrado. |
| R04 · Ausência de repositório para Evidências. PT p. 12. T22. | Médio. Sem repositório, faltam versionamento, revisão e CI do serviço. | Murilo registra o serviço no repositório próprio e vincula as tarefas de proteção e CI. | Resolvido em 01/12 segundo o plano, com criação de argos-evidence. Acompanhar a integração via T22 e T23. |
| R05 · Ambiente de teste diferente do laboratório. PT p. 13. T19. | Alto. As diferenças podem alterar captura e comportamento com conta comum. | Murilo testa em máquina da equipe com conta sem privilégios de administrador. A validação no computador do laboratório fica fora desta entrega. | Limitação conhecida. Registrar configuração observada, cobertura e diferenças relevantes no teste. |
| R06 · Chrome ou Edge deixar de fornecer URL ou painel lateral. PT p. 13. T19. | Médio. Mudança do navegador pode impedir os modos de captura previstos. | Murilo testa os dois navegadores atualizados nas máquinas da equipe. | Acompanhar. Registrar versões exercitadas e resultados, mantendo a versão do laboratório como dependência externa. |
| R07 · Commits e revisões concentrados. PT p. 13. | Médio. A distribuição de contribuição afeta revisão e avaliação individual. | Cada integrante abre o PR do próprio trabalho e revisa o de outro integrante. | Acompanhar no Project e nos PRs. Conferir autoria e revisão na retrospectiva. |
| R08 · Serviço de Relatórios atrasar o LOAD-007. PT p. 13. T48 e T39. | Alto. Sem PDF funcional e massa representativa, a comparação de escala perde validade. | Ayrton prioriza o PDF geral e prepara a massa do LOAD-007 cedo. Confere dependências com API e observabilidade. | Rodadas documentadas na SPEC-019, com ganho inconclusivo. Preservar a evidência para a revisão do relatório e identificar as limitações da comparação. |
| R09 · Cadastro SUAP indisponível para a apresentação. PL-D5. T33 e T50. | Alto. Gatilho original: ausência da liberação até 04/12. | Murilo acompanha T50 com Vitor na federação. A contingência prevista usa as contas de teste do realm na apresentação e mantém a federação aguardando o cadastro. | Pedido assinalado na T50. Confirmar o estado da integração e registrar se a contingência foi acionada. |
| R10 · Custo de hospedagem acima do previsto. T44 e T50. | Médio. Consumo de CPU, armazenamento ou tráfego acima do cenário pode elevar o custo. | Murilo acompanha os recursos da hospedagem com apoio de Vitor. Revisamos a projeção quando o uso ou os preços mudam de forma relevante. | Monitorar. Registramos capacidade e hipóteses de uso na [estimativa da T50](estimativa-de-custos.md). |

## Ordem de corte

Se um atraso comprometer o próximo marco, priorizamos o adiamento da **T31**, conforme o Plano de Tarefas. Registramos o adiamento, o efeito sobre o próximo marco e a nova data na issue e no diário.

## Fontes

- ARGOS — Plano de tarefas até 06/12, 01/12/2026, pp. 12–13.
- [PL-D5](../project/decisoes.md#identidade-e-acesso), [T50](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/10) e [SPEC-019](../specs/019-escala-relatorios-load-007.md).
