# Glossário

Termos usados em código, issues e documentos. Use estes nomes; os da última tabela estão em desuso.

| Termo | Significado |
| --- | --- |
| Sessão (de avaliação) | Prova monitorada, criada pelo professor, com título, turma, horário-limite e preset. Estados: criada, em andamento, finalizada. |
| Código de ingresso | Código que o participante digita no cliente para pedir ingresso. Único entre sessões não finalizadas; guardado como hash. |
| Horário-limite | Hora em que a sessão encerra sozinha, no máximo 4 h depois do início. O cliente para nela mesmo sem rede. |
| Participante | Aluno autenticado pelo SUAP que pede ingresso numa sessão. |
| Professor | Docente que conduz a sessão. Vê só as próprias sessões. |
| Coordenador | Professor com papel de supervisão, atribuído pelo administrador; consulta todas as sessões sem conduzi-las. |
| Administrador | Quem instala o cliente nos computadores e atribui o papel de coordenador. Não é um papel da aplicação. |
| Participação | Vínculo de um participante com uma sessão. Uma por participante e sessão. Estados: pendente, aprovada (confirmada), recusada, encerrada. |
| Computador | Máquina do laboratório, identificada por um hash. É diferente da identidade do participante (RN-03). |
| Conexão | Ligação de uma participação a um computador. A troca de computador cria uma conexão nova na mesma participação. |
| Situação inicial | Programas abertos, extensões, monitores, rede e proxy enviados no pedido de ingresso. |
| Heartbeat (sinal de presença) | Chamada do cliente a cada 3 a 5 s. Sem heartbeat por 15 s, o participante aparece desconectado. |
| Evento | Fato observado pelo cliente ou gerado pela API. Não é conclusão de fraude (RN-08). |
| Registro | Evento que não bate com a blacklist. |
| Alerta | Evento que bate com a blacklist ou é sinal geral. No cliente, aciona captura de tela. |
| Evidência (print) | Captura de tela ligada a um alerta, guardada no MinIO. |
| Blacklist | Lista de itens que geram alerta numa sessão: preset escolhido mais sinais gerais. Versionada e assinada. |
| Catálogo | Itens de blacklist mantidos pelo sistema, com as regras para reconhecer cada um. |
| Preset | Conjunto nomeado de itens do catálogo e itens livres, compartilhado entre professores. |
| Item livre | Item informado pelo professor como nome de programa ou como domínio ou URL. |
| Sinal geral | Item sempre ativo em toda sessão (RN-19), como acesso remoto e máquina virtual. |
| Token da prova | JWT da API que autoriza o envio de evidências de uma conexão. |
| Chave HMAC | Chave entregue pela API ao cliente para assinar os eventos em cadeia; fica só em memória. |
| Serviço ARGOS | Parte do cliente que roda numa conta virtual de serviço e guarda a chave, a fila e o envio. |
| Agente de tela e bandeja | Partes do cliente que rodam na conta do aluno: captura, janelas, navegador e ícone na área de notificação. |
| Serviço de Evidências | Microsserviço em Rust (argos-evidence) que recebe os prints. |
| Serviço de Relatórios | Microsserviço em Spring Boot (argos-report) que gera os PDFs. |

## Termos em desuso

| Em desuso | Use |
| --- | --- |
| Aplicador | Professor |
| Regras de bloqueio | Blacklist |
| Dispositivo | Computador |
