# T34 — Rota pública do JWKS

Na raiz do repositório, com Docker/Compose e OpenSSL no `PATH`:

```sh
python3 tests/t34/check-jwks.py
```

O teste usa a imagem Nginx selecionada pelo Compose de produção e os templates
reais. Sobe uma rede e três contêineres descartáveis, com API e dashboard
sintéticas, certificado local e uma porta HTTPS efêmera em `127.0.0.1`.
Remove somente esses recursos ao terminar; não usa volumes persistentes nem
acessa o domínio publicado.

Verifica `nginx -t`, JWKS anônimo com JSON e URI/query preservados, fallback da
dashboard em caminhos vizinhos, 401 da API sem token, 404 das rotas internas e de
métricas e classificação `api` no log JSON. Sem a rota exata, o teste falha ao
receber a página sintética da dashboard. O `Infra CI` executa esse cenário.

O JWKS é uma fixture de transporte. O teste não valida assinaturas, a API real
ou o login do cliente. Depois do deploy revisado, siga os checks públicos do
[guia de deploy](../../docs/infra/deploy.md#saúde-e-logs).
