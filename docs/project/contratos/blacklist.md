# Blacklist, catálogo e presets

A blacklist de uma sessão é o preset escolhido pelo professor mais os sinais gerais do sistema, sempre ativos (RN-19). O formato dos itens e das regras (`rules`) está na spec 006 do backend, seção 7.8 (proposta `API-Q-11`).

## Entrega ao cliente

- A sessão guarda uma cópia versionada das regras. Editar o preset depois não muda a sessão (`PT-PD-08`).
- O heartbeat informa a versão vigente; o cliente baixa a blacklist completa só quando a versão muda (RF-25).
- A blacklist é assinada pela API em ES256 sobre o JSON canônico (RFC 8785) de `{version, items}`, com o `kid` no JWKS (`API-Q-07`).
- A assinatura vai em `signature` no formato JWS (RFC 7518, seção 3.4): `R ‖ S`, com 32 bytes cada, em base64url sem `=` (86 caracteres); no Rust, `p256::ecdsa::Signature::from_slice`. A resposta devolve `items` exatamente como gravados, para que o cliente chegue aos mesmos bytes ao canonicalizar (`014-Q-09`).
- A blacklist só vem no heartbeat com monitoramento autorizado (sessão em andamento, participação aprovada e conexão aberta) e quando a versão informada pelo cliente é outra (`014-Q-07`).
- Assinatura inválida: o cliente gera alerta e continua com a última blacklist válida; se não tiver nenhuma, usa só os sinais gerais embutidos nele (`PT-PD-13`).

## Sinais gerais

São os da RN-19: janela oculta da captura de tela, acesso remoto, máquina virtual, troca de rede, proxy, monitor adicional, cliente encerrado ou sem sinal de presença por mais de 15 segundos, adulteração do cliente ou da fila local, alteração do relógio, bloqueio ou troca da sessão do Windows, depurador, usuário do Windows diferente do usuário SUAP e conexão simultânea do mesmo participante.

Decidido depois da RN-19: navegador não suportado (Firefox, Opera, inclusive portáteis) também é sinal geral (`PT-PD-12`).

## Catálogo inicial

Decisões `0312-C1` a `0312-C8`, de 03/12. Esta é a lista de itens. As regras de reconhecimento de cada um (nome original do executável, assinatura digital, linha de comando, domínios, ids de extensão) foram escritas na T12, na migração `V3__load_blacklist_catalog.sql` do argos-backend. As regras de 13 itens ainda precisam ser confirmadas numa instalação real; veja "Em aberto" no [registro de decisões](../decisoes.md#em-aberto).

| Grupo | Itens | Categoria |
| --- | --- | --- |
| C1 · Programas de IA | ChatGPT (app), Claude (app), Copilot (app do Windows), Ollama, LM Studio, GPT4All, Cursor, Windsurf; ferramentas de terminal Claude Code, Codex CLI, Gemini CLI e Aider | programa |
| C2 · Sites de IA | chatgpt.com, claude.ai, gemini.google.com, copilot.microsoft.com, perplexity.ai, chat.deepseek.com, poe.com, grok.com, meta.ai, huggingface.co/chat | site |
| C3 · Extensões de IA | VS Code: GitHub Copilot, GitHub Copilot Chat, Codeium, Continue, Tabnine, Cline e Amazon Q. Navegador: Sider, Monica, Merlin e MaxAI | extensão |
| C4 · Comunicação | WhatsApp, Telegram, Discord, Slack, Messenger e Microsoft Teams. As versões web desses mensageiros (por exemplo `web.whatsapp.com`, `web.telegram.org` e `discord.com/app`) fazem parte do grupo | programa e site |
| C5 · Acesso remoto | AnyDesk, TeamViewer, RustDesk, Chrome Remote Desktop, Parsec e clientes VNC | sinal geral |
| C6 · Máquinas virtuais | VirtualBox, VMware, Hyper-V, QEMU e Windows Sandbox. O WSL fica de fora | sinal geral |
| C7 · Buscadores e sites de código | Fora do catálogo (Google, Stack Overflow, GitHub, W3Schools e afins). O professor inclui como item livre, se quiser | — |

O catálogo tem só os itens desta tabela (`0412-catalogo`). Ficaram de fora, por decisão de 04/12, o GitHub Copilot CLI, o Mistral Le Chat, o GitHub Copilot na versão web e as extensões Claude Code, Codex e Gemini Code Assist do VS Code. Item novo entra por PR neste arquivo.

## Presets do sistema

Presets com autor `sistema`, disponíveis para qualquer professor, que pode usar ou copiar e editar (RN-20).

| Preset | Grupos |
| --- | --- |
| Prova sem IA | C1, C2 e C3 |
| Prova sem IA e sem comunicação | C1, C2, C3 e C4 |

Os grupos C5 e C6 não entram nos presets porque já são sinais gerais e valem em todas as sessões.
