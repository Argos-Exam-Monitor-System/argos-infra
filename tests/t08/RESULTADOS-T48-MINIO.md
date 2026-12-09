# Validação MinIO da T48

## Bucket temporário e finalização condicional

Foram usados dois projetos isolados da T08, sem portas publicadas, com o
mesmo MinIO e mc fixados no Compose. A instalação nova usou
`argos-t48-staging-custom` para verificar que o nome configurado também
define o ARN da política. A atualização partiu do provisionamento do
commit `b064da1`, gravou um PDF sintético pela T08 e só então executou
o job novo, com o nome padrão `argos-relatorios-temporarios`.

| Verificação | Resultado nos dois ambientes |
| --- | --- |
| Relatórios grava duas versões no mesmo `tmp/<report_id>/…` e lê pelo ID da primeira | HTTP 200, IDs distintos e bytes iguais aos da primeira versão |
| Relatórios grava ou lê uma versão fora de `tmp/`, lista o bucket ou exclui a versão registrada | HTTP 403 |
| API lê a versão registrada ou a versão atual, lista ou grava no temporário | HTTP 403 |
| Leitura anônima da versão temporária | HTTP 403 |
| Dois commits multipart com `If-None-Match: *` no destino | HTTP 200 e 412, uma única versão definitiva |
| Download definitivo com a identidade da API | HTTP 200, versão e bytes esperados |
| Aborto do multipart perdedor | Relatórios recebeu 403, administração recebeu 204 e a inspeção do upload retornou 404 |
| Retenção e migração | A versão definitiva recebeu GOVERNANCE por 180 dias. A versão, os metadados e o lifecycle do PDF existente foram preservados. |

`minio-validate.sh`, `minio-policy-migration.sh` e `minio-report-reads.sh`
passaram. A reaplicação do job preservou as versões temporárias e as regras
da T08. A sintaxe dos scripts, a validação de Compose base e de desenvolvimento
e `git diff --check` passaram. A leitura versionada segue o contrato do adaptador. Uma sondagem
adicional de GET sem `versionId` com Relatórios também retornou HTTP 200 no
MinIO fixado, mesmo com apenas `s3:GetObjectVersion` para leitura no temporário.

Para reproduzir, execute na raiz com um nome de projeto e rede ainda não
usado. Na atualização, execute as duas linhas comentadas antes do job novo.

```powershell
$env:ARGOS_DEV_PASSWORD='synthetic-t48-validation'
$env:T08_TEST_NETWORK='argos-t48-stage-repro'
$env:MINIO_REPORTS_TEMP_BUCKET='argos-relatorios-temporarios'
$t48Compose=@('-p',$env:T08_TEST_NETWORK,'--env-file','.env.example','-f','compose.yaml','-f','compose.override.yaml','-f','tests/compose.t08-isolated.yaml')
docker compose @t48Compose config --quiet
docker compose @t48Compose up -d --wait --build minio
docker compose @t48Compose build minio-init
# git show b064da1:minio/provision.sh | docker compose @t48Compose run --rm -T --no-deps --entrypoint /bin/sh minio-init -ec "tr -d '\r' | sh"
# docker compose @t48Compose run --rm -T --no-deps -v "${PWD}/tests/t08/minio-validate.sh:/test.sh:ro" --entrypoint /bin/sh minio-init /test.sh
docker compose @t48Compose run --rm -T --no-deps minio-init
docker run --rm --network $env:T08_TEST_NETWORK --env-file .env.example -e MINIO_REPORTS_TEMP_BUCKET -v "${PWD}/tests/t08/minio-report-finalization.sh:/test.sh:ro" --entrypoint /bin/sh argos-local-minio:2025-09-06 /test.sh
docker compose @t48Compose stop minio
```

A validação exercita as operações S3 do adaptador. A limpeza de versões
temporárias aguarda integração com a reserva do backend, conforme o
[procedimento de limpeza](../../docs/infra/operacao.md#finalização-e-limpeza-de-temporários-da-t48).
O consumidor segue desativado.

## Leitura de PDFs já gerados

O ajuste atende à consulta de PDFs já gerados na T48. O provisionamento aceita a política vigente, a política T08 de escrita limitada ao prefixo e a versão T08 v1.0. A escrita, a retenção GOVERNANCE de 180 dias e o ciclo de vida continuam cobertos pelos testes da T08. Esta evidência cobre a Infra usada por RPT-004 e pela idempotência da T48.

## Comandos

Execute na raiz da Infra com as credenciais sintéticas de `.env.example`, em um projeto e uma rede isolados com nomes novos. No Windows, os arquivos `.sh` montados nos contêineres devem estar com finais de linha LF.

```powershell
$env:ARGOS_DEV_PASSWORD='synthetic-t48-validation'
$env:T08_TEST_NETWORK='argos-t48-confirmacao'
$t48Compose = @('-p',$env:T08_TEST_NETWORK,'--env-file','.env.example','-f','compose.yaml','-f','tests/compose.t08-isolated.yaml')
docker compose @t48Compose config --quiet
docker compose @t48Compose up -d --wait minio
docker compose @t48Compose exec -T minio minio --version
docker compose @t48Compose run --rm --no-deps minio-init
foreach ($t48Case in @(@('minio-validate.sh','relatorios/teste.pdf'), @('minio-policy-migration.sh','relatorios/t48-migration/preexisting.pdf'))) {
 $t48Test, $t48Key = $t48Case
 docker compose @t48Compose run --rm --no-deps -v "${PWD}/tests/t08/${t48Test}:/test.sh:ro" --entrypoint /bin/sh minio-init /test.sh
 docker run --rm --network $env:T08_TEST_NETWORK --env-file .env.example -v "${PWD}/tests/t08/minio-report-reads.sh:/test.sh:ro" --entrypoint /bin/sh argos-local-minio:2025-09-06 /test.sh $t48Key
}
docker run --rm --network $env:T08_TEST_NETWORK --env-file .env.example -v "${PWD}/tests/t08/minio-retention-denial.go:/test.go:ro" --entrypoint /bin/sh golang:1.24.6-alpine3.21 -ec 'mkdir /tmp/s3test; cd /tmp/s3test; cp /test.go main.go; go mod init argos-t08-s3; go get github.com/minio/minio-go/v7@v7.0.91; go run .'
```

## Resultados

Ambiente isolado com MinIO `RELEASE.2025-09-06T17-38-46Z` e mc `RELEASE.2024-10-29T15-34-59Z`, conforme as tags de código-fonte fixadas no Compose da Infra. O binário local do servidor informa DEVELOPMENT.GOGET ao executar minio --version.

- A instalação nova criou os buckets privados com Object Lock, versionamento, retenção e as três regras de ciclo de vida. A validação confirmou a escrita no prefixo, a leitura do relatório pela identidade de Relatórios e as negativas de escrita fora do prefixo, exclusão por serviços, leitura anônima e exclusão de versões protegidas sem bypass.
- Na atualização, a identidade de Relatórios gravou o PDF com a política T08 de escrita no prefixo. O mc cat recebeu HTTP 403 antes da migração. Após o provisionamento, os bytes, o ETag, o ID da versão e os metadados de retenção conferiram com os valores anteriores.
- A migração da política T08 v1.0 preservou o objeto e a versão da fixture. O provisionamento recusou políticas personalizadas de Evidências e de Relatórios, preservou a política personalizada de Relatórios para revisão e recusou associações extras e grupos. A reaplicação preservou as regras de ciclo de vida.

- A regressão S3 da T08 confirmou multipart dentro do prefixo com retenção GOVERNANCE de 180 dias. Alteração de retenção, exclusão de versões, bypass, administração de políticas e multipart fora do prefixo foram recusados nas sondagens aplicáveis.

As requisições S3 abaixo foram assinadas com a credencial de Relatórios e verificadas na instalação nova e após a migração. O objeto de controle fora do prefixo foi gravado com a credencial administrativa.

| Solicitação | Resultado observado |
| --- | --- |
| HeadObject de PDF existente em `relatorios/` | HTTP 200 |
| GetObject de PDF existente em `relatorios/` | HTTP 200 |
| HeadObject de objeto existente em `relatorios-invalido/` | HTTP 403 |
| GetObject de objeto existente em `relatorios-invalido/` | HTTP 403 `AccessDenied` |
| HeadObject de chave ausente em `relatorios/` | HTTP 404 |
| GetObject de chave ausente em `relatorios/` | HTTP 404 `NoSuchKey` |
| ListObjectsV2 com prefixo `relatorios/` | HTTP 403 |

A versão testada distingue ausência de acesso negado com `s3:GetObject` no prefixo. Nenhuma permissão de listagem do bucket de relatórios é necessária. O `mc stat` dessa versão tentou listar a pasta com a credencial restrita. O teste HTTP usa HEAD direto para medir `HeadObject` sem essa consulta auxiliar.



`git diff --check` e a análise de sintaxe com `bash -n` nos quatro scripts alterados passaram. Os projetos isolados foram parados com `docker compose stop minio` para preservar os volumes de teste.
