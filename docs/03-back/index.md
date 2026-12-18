# Back (`ensaia-back`)

API de negócio em **Kotlin + Ktor + Postgres 16** (Flyway, Gradle, Docker): autenticação própria, Objetivo / Ensaio / Tentativa,
Veredito, billing com o Asaas, e-mail com o Resend, LGPD e jobs internos.

## Referência (escrita)

| Página | Conteúdo |
|---|---|
| [Endpoints](endpoints.md) | As 40 rotas da API, erros, regras de cada uma; mais Python e BFF do front |
| [Modelos](modelos.md) | Modelos de domínio, DTOs e o formato do export LGPD |
| [Tabelas](tabelas.md) | Schema completo, ER, `app_config`, histórico das 15 migrations |

## A escrever

- Organização em camadas (`http/routes` → `service` → `repository`, `integration`, `security`, `config`) e como adicionar uma rota.
- Billing em profundidade: checkout, webhook, reconciliação, estados ([fluxo 6](../01-arquitetura/fluxos.md)).
- Regras de negócio: gates, cota, carência, custo e câmbio.
- Testes: Testcontainers (exigem Docker), `scripts/verify-local.sh`, os dois bugs críticos que só apareceram contra APIs reais.
- Setup local e variáveis de ambiente (ver [operação](../06-operacao/index.md)).

## Fontes existentes

`ensaia-back › README.md` (longo, parte desatualizada), `specs/backend-spec.md`, `specs/fase-N-criterios.md`,
`specs/integracao-*-criterios.md`, `insomnia/` (coleção; faltam 5 rotas, [`DOC-06`](../07-backlog/backlog.md)).
