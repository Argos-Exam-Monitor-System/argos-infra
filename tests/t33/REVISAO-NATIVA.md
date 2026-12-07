# T33 — Decisão nativa vigente e limites medidos

07/12/2026. A decisão atual utiliza o tipo_usuario String da identidade autenticada
no SUAP. A hipótese anterior de arrays como vínculos simultâneos legítimos foi
substituída explicitamente pelo responsável. Não há seleção própria de vínculos.

## Configuração adotada

- Aluno → /suap-alunos → participante.
- Docente → /suap-docentes → professor.
- Strings desconhecidas/ausência → sem grupo SUAP; coordenador só administrativo.
- Dois Advanced Claim to Group nativos, igualdade sem regex e FORCE.
- email_academico fixo, opcional e não verificado; sem fallback personalizado.
- Identidade/nome pelo broker; matricula String derivada do username nos dois clients.

Os dois grupos são exclusivos da sincronização SUAP. FORCE remove a associação
quando o vínculo deixa de corresponder, sem alterar roles diretas ou outros grupos.
[roles.json](../../keycloak/suap/roles.json) é um fragmento declarativo instalado
pelos helpers existentes. Não há Java próprio, SPI, Maven ou imagem customizada.

## Compatibilidade OAuth2 genérico

O [AdvancedClaimToGroupMapper](https://github.com/keycloak/keycloak/blob/26.8.2/services/src/main/java/org/keycloak/broker/oidc/mappers/AdvancedClaimToGroupMapper.java)
declara apenas oidc/keycloak-oidc em COMPATIBLE_PROVIDERS. /mapper-types do oauth2
não o anuncia. A API aceita a configuração e o mapper lê o perfil no contexto
compartilhado USER_INFO nesta versão. O suporte em runtime é comprovado pela
suíte na imagem oficial **26.8.2 por digest**, sem equivaler a suporte declarado
para OAuth2 genérico. Não depender de configuração manual pelo seletor do painel.

O mapper direto Claim to Role anteriormente avaliado podia remover professor
administrativo. Ele não faz parte da configuração instalada; grupos foram adotados
para preservar a origem administrativa das concessões.

## Contraexemplos mantidos

1. Arrays contendo Aluno/Docente: violação do contrato String. A comparação nativa
   aceita elementos de listas e pode conceder um ou ambos os grupos. Não é seguro.
2. Strings com espaços externos: a extração nativa faz trim; "Aluno " pode conceder
   participante. Igualdade literal com o JSON bruto não é garantida. Não é PASS da
   exigência estrita para todos os valores diferentes de Aluno/Docente.
3. Tipos nulos, números, booleanos e objetos: testados como contrato inválido,
   registrando rejeição/falha ou ausência de concessão observada, sem presumir
   validação de tipo pelo Keycloak.

Fontes fixas: [extração JSON com trim](https://github.com/keycloak/keycloak/blob/26.8.2/services/src/main/java/org/keycloak/broker/oidc/mappers/AbstractJsonUserAttributeMapper.java),
[comparação de valores/listas](https://github.com/keycloak/keycloak/blob/26.8.2/services/src/main/java/org/keycloak/broker/oidc/mappers/AbstractClaimMapper.java),
[sincronização dos grupos](https://github.com/keycloak/keycloak/blob/26.8.2/services/src/main/java/org/keycloak/broker/oidc/mappers/AbstractClaimToGroupMapper.java).
Sem lógica adicional ou extensão própria, esses limites permanecem documentados.

## Evidências e cobertura

[RESULTADOS](RESULTADOS.md) distingue os testes atuais das revisões históricas.
A suíte atual usa somente perfis sintéticos, Code/PKCE, validação da assinatura dos
JWTs, verificação de papéis/grupos/tempo, mudança de vínculo e preservação administrativa.
Arrays são contraexemplos de contrato, não uma regra de negócio a implementar.
Evidências históricas anteriores continuam preservadas nas suas versões.

O login real local foi confirmado pelo responsável antes desta revisão de grupos;
não foi executado pelo agente. Docente real e casos integrados continuam pendentes.
Produção OFF, sem alteração em outros repositórios ou operação Git/publicação.
