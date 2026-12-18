# ADR 0008 · Valores de negócio em `app_config`, nunca no código

- **Status:** Aceita
- **Data da decisão:** não registrada (`backend-spec.md`, seção 0.2)
- **Registrada em:** 2026-10-16

## Contexto

Vários valores do produto são **provisórios** até existir dado real: a cota mensal de sessões, os preços, o câmbio. Trocar
qualquer um não pode exigir novo deploy.

## Decisão

Valores de negócio ficam na tabela `app_config` (chave/valor), lidos pelo código, **nunca hardcoded**. Ver as chaves em
[Tabelas](../../03-back/tabelas.md#app_config-v1-seeds-v2-v3-v5-v8-v9-v11-v12).

- `sessions_limit` é um **snapshot** gravado em `usage_quota` na criação do período: mudar a config não altera períodos já abertos.
- `change-cadence` relê o preço a cada troca; nunca reaproveita um valor antigo.
- Ajustes em seed já aplicada são **migrations novas** (Flyway valida checksum). A V5 corrigiu a V3 e a V9 anotou a V2.

## Alternativas consideradas

- **Variáveis de ambiente:** exigiriam reinício e não ficam auditáveis junto dos dados.
- **Constantes no código:** exigiriam deploy para cada ajuste.

## Consequências

- Valores **provisórios** hoje: 30 sessões/mês (não validado contra custo real) e os preços trimestral e anual (iguais ao mensal,
  sem decisão comercial). A cota deve ser revisitada quando existir custo medido por sessão.
- O câmbio USD→BRL é manual (checado em 2026-08-25), sem integração com API.
- Ler `app_config` dentro de uma transação aberta exige a variante que recebe a `Connection` (evita travar o pool do HikariCP
  sob concorrência).

## Fontes

- `ensaia-back › specs/backend-spec.md`, `specs/fase-4-criterios.md`, migrations V2, V3, V5, V9, V11
