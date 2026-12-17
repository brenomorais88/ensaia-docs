# Front (`ensaia-web`)

!!! info "Esqueleto"
    Esta seção ainda não foi escrita. Abaixo, o essencial já verificado e o que falta.

**Stack:** Next.js 16 (App Router), React 19, Tailwind v4, TypeScript. Hospedado na Vercel.

!!! warning "Next.js 16 tem mudanças incompatíveis"
    Antes de codar, leia o guia em `node_modules/next/dist/docs/` (regra do `AGENTS.md` do repo).

## Estrutura de rotas (grupos de layout)

| Grupo | Rotas | Observação |
|---|---|---|
| `(marketing)` | `/precos`, `/login`, `/esqueci-senha`, `/reset-password`, `/verify-email` | Sem gate de sessão |
| `(onboarding)` | `/onboarding` | Criação de Objetivo e Ensaio |
| `(billing)` | `/selecionar-plano`, `/checkout/sucesso`, `/checkout/cancelado`, `/checkout/expirado` | Escolha de plano e retorno do Asaas |
| `(app)` | `/painel`, `/objetivos/[objetivoId]`, `/ensaios`, `/ensaios/[ensaioId]`, `/competencias`, `/perfil` | Exige sessão; redireciona a `/selecionar-plano` se `subscriptionRequiresAction` |
| `(session)` | `/entrevista/[tentativaId]`, `/relatorio/[tentativaId]` | Entrevista ao vivo e veredito |
| `api` | `/api/auth/*`, `/api/backend/[...path]` | BFF: cookies de sessão e proxy para a API Kotlin ([endpoints](../03-back/endpoints.md#bff-do-front-nextjs-ensaia-web)) |

## A escrever

- Autenticação: cookies httpOnly, `backendClient` com mutex de refresh, `getMeServer()`, os gates dos layouts.
- Mapa rota → fonte de dado (real ou ainda mock). Resíduos de mock em [`FEAT-05`](../07-backlog/backlog.md).
- Entrevista ao vivo: captura (`MediaRecorder`, push-to-talk), cliente WebSocket, acúmulo de transcrição.
- Convenções de componentes (`primitives`, `domain`, `layout`, `charts`) e como rodar/testar.

## Fontes existentes

`ensaia-web › SPEC.md` (da fase mock; desatualizado), `specs/integracao-*-criterios.md`, `src/design-tokens.ts`.
