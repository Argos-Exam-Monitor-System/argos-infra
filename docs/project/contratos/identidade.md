# Identidade e acesso

## Realm

| Ambiente | Realm | Onde |
| --- | --- | --- |
| Local | `argos-dev` | `keycloak/realms/argos-dev.json` deste repositório, importado na subida (T02) |
| Produção | `argos` | Compose do sistema (T34), federado com o SUAP (T33) |

Decisão `0312-Q13`. Usuários de teste existem só no `argos-dev`.

## Papéis

| Papel | Quem | Acessa |
| --- | --- | --- |
| `professor` | Docente que conduz a avaliação | Dashboard; só as próprias sessões (RN-11) |
| `coordenador` | Professor com supervisão, atribuído pelo administrador (RN-23) | Tudo do professor e, em modo consulta, todas as sessões (`PT-PD-11`) |
| `participante` | Aluno | Só o cliente ARGOS; token de participante é recusado na dashboard |

O coordenador herda o professor. O usuário é identificado pela matrícula do SUAP.

## Clients

| Client | Tipo | Retorno |
| --- | --- | --- |
| `argos-dashboard` | Público, Authorization Code com PKCE | `http://localhost:5173` no local e a URL pública no deploy |
| `argos-client` | Público, Authorization Code com PKCE no navegador do sistema | `http://127.0.0.1:{porta livre}` |

## Clients aceitos pela API

Decisão `007-R-02`, de 04/12 (spec 007 do backend, revisão 1.1.0, PR #36):

- A API só aceita access tokens cujo `azp` seja `argos-dashboard` ou `argos-client`. Token válido no realm, mas emitido para outro client, é recusado.
- Fora do profile `local`, a variável de ambiente `KEYCLOAK_ISSUER_URI` é obrigatória: sem ela a aplicação não sobe, para não cair num emissor padrão por engano.
- Os testes de carga LOAD (T38 e T39) precisam obter os tokens por um desses dois clients, com Authorization Code e PKCE, porque o login direto por senha (`Direct Access Grants`) está desligado no realm. Não há como pedir token com usuário e senha no corpo da requisição.

## Validade dos tokens

Decisão `PT-PD-14`, de 03/12:

- O token do `argos-client` vale 5 h, e o SSO fica ocioso por até 5 h.
- O horário-limite da sessão é de no máximo 4 h depois do início.
- Se o token do participante vencer e não renovar (inclusive com SUAP ou Keycloak fora), o monitoramento continua, os eventos ficam na fila local e a bandeja pede novo login.
- No cliente, o token fica só em memória, nunca em disco.

Decisão `0612-sso-max`, de 06/12: nos dois realms, a sessão SSO dura no máximo 10 h (36000 s). É o limite do login no Keycloak, e não o da avaliação.

## Token da prova

- JWT emitido pela API, assinado em ES256, com `kid` no JWKS em `/.well-known/jwks.json` (`API-Q-07`). Vem em todo heartbeat com monitoramento autorizado (`014-Q-08`).
- `exp` no horário-limite vigente mais 10 min. Depois do fim, nenhum token novo é entregue, e o último vale para as evidências pendentes até o próprio `exp` (`PT-PD-02`).
- Claims `iss` (`argos-api`), `aud` (`argos-evidence`), `jti`, `iat`, `exp`, `session_id`, `participation_id` e `connection_id`; `session_id` e `participation_id` formam a chave do print (`API-Q-09`). Esquema `ProofTokenClaims` no OpenAPI.
- O Serviço de Evidências valida com a chave pública do JWKS. A chave privada é segredo do ambiente da API, em `ARGOS_SIGNING_KEY`; o `kid` é o thumbprint JWK (RFC 7638) da chave pública, e o JWKS publica só a chave vigente (`014-Q-11`).

## Serviços internos

- O Serviço de Relatórios chama as rotas internas da API com API keys próprias e não acessa o banco (`BCK-B5`): `ARGOS_REPORT_DATA_API_KEY` nos dados da sessão (T51) e `ARGOS_REPORT_RESERVATION_API_KEY` na reserva da geração (T48), diferentes entre si e enviadas no header `X-API-Key` (`0612-chaves-internas`).
- Credenciais de MinIO e RabbitMQ são individuais por serviço, com o mínimo de permissão (T08). Segredos ficam no ambiente, fora do código.

## Em produção

Keycloak servido em `/auth` do domínio único, com `KC_HTTP_RELATIVE_PATH=/auth`, `KC_HOSTNAME` com a URL pública e `KC_PROXY_HEADERS=xforwarded` (`INF-I2`, `INF-I3`).

Com esse caminho e o realm de produção (`0312-Q13`), a `KEYCLOAK_ISSUER_URI` da API em produção é `https://<domínio>/auth/realms/argos` (`007-R-02`).
