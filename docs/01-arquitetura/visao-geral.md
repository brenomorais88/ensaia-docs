# Visão geral da arquitetura

<p class="verificado">Verificado em 2026-10-16 contra ensaia-back <code>2ac34fc</code> (<code>feature/reconciliacao-cobranca</code>), ensaia-web <code>9cefe1e</code> (<code>feature/regularizar-cobranca</code>) e ensaia-ia <code>e0dcf13</code> (<code>feature/fase-3-avaliador-multiagente</code>, já mergeada via PR #8). Ambiente descrito: HML. Não existe backend de PROD.</p>

## O sistema em uma frase

Um **front** Next.js que conversa com uma **API de negócio** em Kotlin (usuários, assinatura, Objetivo →
Ensaio → Tentativa → Veredito) e, para a entrevista ao vivo, direto com um **serviço de voz e
avaliação** em Python. Os dois serviços de backend dividem o mesmo servidor em HML.

## Serviços e repositórios

| Serviço | Repositório | Pasta local | Stack | Onde roda (HML) |
|---|---|---|---|---|
| Front | `ensaia-web` | `ensa-ia-front` | Next.js 16 (App Router), React 19, Tailwind v4, TypeScript | Vercel · `hml.ensaia.ia.br` (branch `develop`); `ensaia.ia.br` (branch `main`) |
| API de negócio | `ensaia-back` | `ensa-ia-back` | Kotlin, Ktor, Postgres 16, Flyway, Gradle | Container `ensaia-api` na EC2 · `api-hml.ensaia.ia.br` · porta 8080 |
| Voz e avaliação | `ensaia-ia` | `ensaia-ia` | Python 3.13, FastAPI, LangGraph, Whisper, Amazon Polly | Container na mesma EC2 · `voz-hml.ensaia.ia.br` · porta 8081 (local) |
| Banco | n/a | n/a | Postgres 16 | Container na própria EC2 (RDS só em PROD, ver [ADR 0010](adr/0010-infra-hml-ec2.md)) |

Documentos fora desses repos: `ensa-ia-voz-spike*` (spikes descartáveis que mediram custo, ver
[ADR 0001](adr/0001-voz-em-cascata.md)) e `Ensa.ia-mvp` (protótipos HTML, referência visual).

## Diagrama de contêineres

```mermaid
flowchart LR
    U([Aluno<br/>navegador])

    subgraph VERCEL["Vercel"]
        FRONT["Front Next.js<br/>páginas + rotas /api"]
    end

    subgraph EC2["EC2 HML (Docker, rede ensaia-hml-net)"]
        NGINX["Nginx + Certbot<br/>HTTPS e WebSocket"]
        BACK["API Kotlin/Ktor<br/>:8080"]
        IA["Serviço Python/FastAPI<br/>:8081"]
        DB[("Postgres")]
    end

    subgraph EXT["Serviços externos"]
        ASAAS["Asaas<br/>cobrança"]
        RESEND["Resend<br/>e-mail"]
        OPENAI["OpenAI<br/>Whisper + gpt-6-luna"]
        POLLY["Amazon Polly<br/>TTS"]
        LS["LangSmith<br/>traces"]
        CW["CloudWatch Logs<br/>API e voz, 7 dias"]
        S3["S3<br/>backup diário, 14 dias"]
        GH["GitHub Actions<br/>monitor de saúde"]
    end

    U -->|HTTPS| FRONT
    FRONT -->|"proxy /api/backend<br/>Bearer (cookie httpOnly)"| NGINX
    U -.->|"WSS /interview?token="| NGINX
    NGINX --> BACK
    NGINX --> IA
    BACK --> DB
    BACK -->|"POST /veredito<br/>token de serviço"| IA
    BACK -->|API| ASAAS
    ASAAS -->|"webhook<br/>asaas-access-token"| BACK
    BACK -->|API| RESEND
    IA -->|"GET contexto-entrevista<br/>POST uso-voz"| BACK
    IA --> OPENAI
    IA --> POLLY
    IA -.-> LS
    BACK -.->|logs| CW
    IA -.->|logs| CW
    DB -.->|"pg_dump 23h30"| S3
    GH -.->|"GET /health a cada 15 min"| NGINX
```

O desenho da AWS (EC2, Route 53, IAM, Polly, etc.) com os ícones oficiais está em
[Infraestrutura AWS](aws.md). Os passos de cada fluxo estão em [Fluxos](fluxos.md).

## Quem fala com quem

| Origem | Destino | Protocolo | Autenticação | Para quê |
|---|---|---|---|---|
| Navegador | Front | HTTPS | Cookie de sessão httpOnly (opaco para o JS) | Telas e rotas `/api/auth/*` |
| Front (servidor) | API Kotlin | HTTPS via proxy `/api/backend/[...path]` | `Authorization: Bearer` montado a partir do cookie | Todas as chamadas de negócio |
| Navegador | Serviço Python | WebSocket `/interview?token=…` | Token de voz efêmero (HMAC) emitido pelo Kotlin | Entrevista ao vivo (áudio de ida e volta) |
| API Kotlin | Serviço Python | HTTP `POST /veredito` (rede Docker interna) | Token de serviço compartilhado (`VEREDITO_SERVICE_TOKEN`) | Gerar o veredito |
| API Kotlin | Asaas | HTTPS | `ASAAS_API_KEY` | Criar checkout, consultar pagamentos, cancelar, trocar cadência |
| Asaas | API Kotlin | HTTPS `POST /billing/webhook` | Header `asaas-access-token` = `ASAAS_WEBHOOK_TOKEN` (comparação em tempo constante) | Avisar pagamento, atraso, cancelamento |
| API Kotlin | Resend | HTTPS | `RESEND_API_KEY` | E-mails de verificação e redefinição de senha |
| Serviço Python | OpenAI | HTTPS | `OPENAI_API_KEY` | Whisper (STT) e `gpt-5-nano` (entrevistador e avaliador) |
| Serviço Python | Amazon Polly | HTTPS (SDK) | Chaves de um usuário IAM restrito a `polly:SynthesizeSpeech` | Voz do entrevistador |
| Serviço Python | LangSmith | HTTPS | Chave LangSmith | Observabilidade (tracing) |
| Agendador (EventBridge) | API Kotlin | HTTPS `POST /internal/cleanup-unpaid-accounts` | Header `internal-jobs-token` = `INTERNAL_JOBS_TOKEN` | Limpar contas nunca pagas. **Ainda não configurado** |

### Regras que valem para o conjunto

- **Chaves de LLM e AWS nunca vão para o navegador.** Só o servidor Python as tem.
- **O front nunca decodifica o JWT.** O token de sessão fica em cookie httpOnly e é tratado como opaco.
- **Áudio bruto nunca é persistido.** `POST /tentativas/:id/finish` recebe só transcrição, duração e eventos de uso.
- **Quem encerra a entrevista é o front**, não o Python: ele chama `/finish` no Kotlin com a transcrição acumulada.

## Autenticação: os cinco mecanismos

| Mecanismo | Quem emite | Quem valida | Detalhe |
|---|---|---|---|
| JWT de acesso (~15 min) + refresh token opaco (~30 dias) | Kotlin (`/auth/login`, `/auth/register`, `/auth/refresh`) | Kotlin | Refresh rotaciona; reuso de token já rotacionado revoga todas as sessões do usuário. Senhas com argon2id ([ADR 0007](adr/0007-auth-propria-no-kotlin.md)) |
| Token de voz | Kotlin (`POST /tentativas/:id/voice-token`, TTL de 15 min) | Python (handshake do WebSocket) | `tentativaId:userId:exp:hmac`, segredo `VOICE_TOKEN_SECRET` só entre Kotlin e Python ([ADR 0003](adr/0003-token-de-voz-efemero.md)) |
| Token de serviço do veredito | Configuração (`VEREDITO_SERVICE_TOKEN`) | Python | Kotlin → Python |
| Token do webhook do Asaas | Configuração (`ASAAS_WEBHOOK_TOKEN`) | Kotlin | Cadastrado nos dois lados; não é HMAC |
| Token de jobs internos | Configuração (`INTERNAL_JOBS_TOKEN`) | Kotlin | Para o agendador |

## Domínio

```mermaid
flowchart LR
    USER[Usuário] --> OBJ[Objetivo]
    OBJ --> ENS[Ensaio]
    ENS --> TENT[Tentativa]
    TENT --> VER[Veredito]
    OBJ --> OKB[(KB do Objetivo)]
    USER --> UKB[(KB do usuário)]
```

- **Objetivo** é o dono (`objetivos.user_id`). Ensaio e Tentativa não têm dono próprio: a posse é
  derivada subindo a cadeia por `join` até o Objetivo. "Não existe" e "é de outro usuário" respondem
  exatamente igual (`404`).
- **Veredito** guarda a nota geral, pontos fortes e fracos, feedback e as 6 notas de competência
  (escuta e resposta, clareza, exemplos concretos, fechamento, estrutura da resposta, concisão).
- Os **KBs** são textos reescritos por completo a cada Tentativa concluída ([ADR 0009](adr/0009-competencias-e-kbs.md)).

Detalhes: [Tabelas](../03-back/tabelas.md), [Modelos](../03-back/modelos.md), [Endpoints](../03-back/endpoints.md).

## Regras de acesso (gates)

Todas aplicadas no backend, em `POST /ensaios/:id/tentativas`:

| Gate | Regra | Resposta |
|---|---|---|
| **1 + 3** — assinatura | Permite se `trialing` com trial vigente, ou `active`, ou `past_due` dentro da carência (`payment_grace_period_days`, hoje 1) | `402 SUBSCRIPTION_REQUIRED` |
| **1** — cota | `sessions_used < sessions_limit` no mês calendário UTC (hoje 30, provisório) | `429 SESSION_QUOTA_EXCEEDED` |
| **2** — arquivamento | Bloqueia criar/editar/excluir filho de recurso arquivado (cascata Objetivo → Ensaio → Tentativa, checada em tempo de request) | `409 RESOURCE_ARCHIVED` |

Leitura (`GET`) nunca é bloqueada: o usuário sem assinatura continua vendo todo o histórico.
`GET /me` devolve `subscriptionRequiresAction`, calculado com a mesma função dos gates, para o front redirecionar.

## Ambientes

| Ambiente | Front | API | Voz | Banco |
|---|---|---|---|---|
| Local | `localhost:3000` | `localhost:8080` (Docker Compose) | `localhost:8081` | Postgres do Compose |
| HML | `hml.ensaia.ia.br` | `api-hml.ensaia.ia.br` | `voz-hml.ensaia.ia.br` | Container na EC2 |
| PROD | `ensaia.ia.br` (Vercel, `main`) | **não existe** (Fase 9 do back) | **não existe** | RDS planejado |

!!! warning "Produção"
    O domínio `ensaia.ia.br` já aponta para o front de `main`, mas `BACKEND_URL` do escopo Production
    no Vercel está pendente porque não há backend de PROD. Ver [backlog](../07-backlog/backlog.md).

## Observabilidade

- **API Kotlin:** logs estruturados com `requestId` (header `X-Request-Id`, devolvido em todo erro) e
  `GET /health`, que reflete o estado real do Postgres (`503` se estiver fora).
- **Serviço Python:** `GET /health` e traces no LangSmith (`LANGSMITH_TRACING`; a chave real ainda é pendência).
- **Custo:** `usage_log` guarda tokens e custo por Tentativa (USD e BRL). O custo da conversa ao vivo está
  zerado hoje, ver [backlog](../07-backlog/backlog.md).

## Onde ler mais

- Desenho original e motivos: `ensaia-ia › specs/plano-arquitetura.md` (escrito antes da implementação;
  o repositório ali chamado `ensa-ia-voz` é hoje `ensaia-ia`).
- Spec do backend: `ensaia-back › specs/backend-spec.md`.
