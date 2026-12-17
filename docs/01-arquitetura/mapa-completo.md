# Mapa completo: serviços, telas, BFF e banco

<p class="verificado">Verificado em 2026-12-17 contra ensaia-back <code>6ea7376</code> (<code>fix/reconcile-past-due-desde-vencimento</code>), ensaia-web <code>9cefe1e</code> (<code>feature/regularizar-cobranca</code>) e ensaia-ia <code>e0dcf13</code> (<code>feature/fase-3-avaliador-multiagente</code>). Ambiente descrito: HML.</p>

Os seis diagramas em um lugar: arquitetura, sessão de entrevista, cadastro e cobrança, telas, BFF e API, banco. Complementa a [visão geral](visao-geral.md) e os [fluxos](fluxos.md); endpoints e tabelas detalhados ficam em [Back](../03-back/endpoints.md).


## Arquitetura: quem fala com quem

O navegador só fala com o Next (páginas e BFF) e, durante a entrevista, abre um WebSocket direto no serviço de voz. O Next nunca expõe o JWT: guarda em cookie httpOnly e repassa como Bearer. O Kotlin é o dono do banco e das regras; o Python não tem banco, guarda a conversa só em memória.


```mermaid
flowchart LR
  U["Navegador<br/>microfone, push-to-talk"]
  subgraph V["Vercel"]
    F["Next.js 16<br/>páginas + BFF<br/>hml.ensaia.ia.br"]
  end
  subgraph E["EC2 t3.micro HML · Docker · rede ensaia-hml-net"]
    N["Nginx + Certbot<br/>api-hml / voz-hml"]
    K["API Kotlin/Ktor<br/>ensaia-api :8080"]
    P["Voz e avaliação<br/>FastAPI + LangGraph :8081"]
    DB[("Postgres<br/>container, sem backup")]
  end
  A["Asaas<br/>checkout + webhook"]
  R["Resend<br/>e-mails"]
  O["OpenAI<br/>Whisper + gpt-5-nano"]
  PL["Amazon Polly<br/>voz Camila pt-BR"]
  LS["LangSmith<br/>traces, opcional"]
  GH["GitHub Actions"]
  U -- "HTTPS páginas e /api/*" --> F
  F -- "HTTPS + Bearer JWT" --> N
  U -- "WSS /interview?token" --> N
  N --> K
  N --> P
  K -- SQL --> DB
  K -- "POST /veredito (rede interna)" --> P
  K -- "cria checkout, consulta" --> A
  A -- "webhook /billing/webhook" --> N
  U -. "redireciona para pagar" .-> A
  K --> R
  P --> O
  P --> PL
  P -.-> LS
  GH -. "imagem Docker Hub/GHCR + SSH" .-> E
  GH -. deploy .-> V
```

| Componente | Repo e stack | Onde roda | Responsabilidade | Segredos que usa |
|---|---|---|---|---|
| Front + BFF | `ensa-ia-front` (ensaia-web): Next.js 16, React 19, Tailwind 4 | Vercel: `hml.ensaia.ia.br` (develop), `ensaia.ia.br` (main, sem BACKEND_URL) | Telas; rotas `/api/auth/*` que gravam cookies; proxy `/api/backend/*`; server actions | `BACKEND_URL` |
| API de negócio | `ensa-ia-back` (ensaia-back): Kotlin, Ktor, Flyway, HikariCP | EC2, container `ensaia-api`, porta 8080, atrás do Nginx em `api-hml.ensaia.ia.br` | Auth própria (JWT + argon2id), domínio, cota, cobrança Asaas, e-mail, LGPD, custo | JWT, Asaas (API e webhook), Resend, segredo do token de voz, token de serviço do veredito, token de jobs internos |
| Voz e avaliação | `ensaia-ia`: Python 3.13, FastAPI, LangGraph, 1 worker uvicorn, 256 MB | EC2, porta 8081; público em `voz-hml` (não confirmado) | Entrevistador (1 nó) via WebSocket; avaliador (6 pilares + feedback + KBs + planejador) via `POST /veredito` | OpenAI, AWS (Polly), segredo do token de voz, token de serviço, LangSmith |
| Banco | Postgres 16 em container | Mesma EC2, sem backup | 16 tabelas (ver seção Banco) | usuário e senha do banco |
| CI/CD | GitHub Actions nos 3 repos | feature → PR develop → deploy HML; PR manual para main | Build, testes, imagem (Docker Hub no back, GHCR no Python), SSH na EC2, health check | Secrets do GitHub |


## Fluxo de uma sessão de entrevista

O crédito (cota) sai na criação da sessão. A conversa existe só na memória do Python e da aba; é o navegador que manda a transcrição para o Kotlin no fim. Por isso uma queda no meio perde tudo.


```mermaid
sequenceDiagram
  autonumber
  participant U as Navegador
  participant F as Next (BFF)
  participant K as API Kotlin
  participant DB as Postgres
  participant P as Python (voz)
  participant O as OpenAI
  participant PL as Polly
  U->>F: server action iniciarTentativa
  F->>K: POST /ensaios/:id/tentativas
  K->>DB: gate de assinatura + debita usage_quota + insere tentativa (1 transação)
  K-->>U: tentativa "criada", vai para /entrevista/:id
  U->>U: getUserMedia (microfone)
  U->>F: server action emitirVoiceToken
  F->>K: POST /tentativas/:id/voice-token
  K->>DB: status criada → em_andamento
  K-->>U: token HMAC (15 min) + wsUrl
  U->>P: WSS /interview?token=...
  U->>P: start {vaga, descrição, estilo}
  P->>O: gpt-5-nano gera a 1ª pergunta
  P->>PL: sintetiza a fala
  P-->>U: pergunta (texto + mp3 em base64)
  loop cada resposta (segura e solta o botão)
    U->>P: audio (webm ou mp4 em base64)
    P->>O: Whisper transcreve
    P->>O: gpt-5-nano com o histórico em memória
    P->>PL: sintetiza
    P-->>U: próxima pergunta
  end
  U->>P: end (botão Encerrar)
  P-->>U: encerrado
  U->>F: server action finalizarTentativa (transcrição guardada na aba)
  F->>K: POST /tentativas/:id/finish (usageEvents vazio)
  K->>P: POST /veredito + token de serviço
  P->>O: 6 pilares e feedback em paralelo, depois KBs e planejador
  P-->>K: notas, pontos, feedback, KBs, tokens usados
  K->>DB: usage_log + veredito + objetivo_kb + usuario_kb + tentativa concluída
  K-->>U: veredito, vai para /relatorio/:id
```


### Depois da fase MVP-1 (em revisão, ainda não está no HML)

Implementado em ensaia-back #19, ensaia-ia #10 e ensaia-web #20; critérios em
`ensaia-back › specs/fase-mvp-1-criterios.md`. Quando esses PRs forem publicados, o diagrama
acima é substituído por este.

- A cota sai no **primeiro token de voz**, não na criação. Quem trava no microfone não perde sessão.
- A sessão vale 25 min + 5 min de folga a partir do `started_at`. Dentro disso, cada novo token
  só retoma, sem cobrar de novo. Fora disso, a Tentativa vira `abandonada` e a sessão volta para a
  cota, exatamente uma vez (`tentativas.refunded_at`, `audit_log` `session.refunded`).
- A conversa fica salva no navegador. Na retomada, o front reenvia os turnos em `turnosAnteriores`
  e o entrevistador continua sem cumprimentar de novo.
- Uma conexão por sessão (`4409` derruba a anterior) e token de uso único com validade de 2 min.
- `/finish` só gera relatório de sessão `em_andamento` com 2 respostas ou mais; abaixo disso
  devolve a sessão (422). Falha do avaliador mantém a sessão aberta para "Tentar de novo".

```mermaid
sequenceDiagram
  autonumber
  participant U as Navegador
  participant F as Next (BFF)
  participant K as API Kotlin
  participant DB as Postgres
  participant P as Python (voz)
  U->>F: criar tentativa
  F->>K: POST /ensaios/:id/tentativas
  K->>DB: gate + checa cota (não cobra) + insere "criada"
  U->>U: getUserMedia (negou: nada é cobrado)
  U->>F: emitirVoiceToken
  F->>K: POST /tentativas/:id/voice-token
  K->>DB: trava a linha; 1º token: cobra a cota, em_andamento, started_at
  K-->>U: token (2 min) + startedAt + deadline
  U->>P: WSS /interview + start {vaga, turnosAnteriores?}
  P-->>U: pergunta (ou retomada sem cumprimentar)
  loop cada resposta
    U->>P: audio
    P-->>U: próxima pergunta
    U->>U: salva a conversa no localStorage
  end
  Note over U,P: queda ou refresh: novo voice-token dentro da janela (sem cobrar) e start com turnosAnteriores
  U->>F: finalizarTentativa (conversa salva)
  F->>K: POST /tentativas/:id/finish
  alt menos de 2 respostas
    K->>DB: abandonada + devolve a cota
    K-->>U: 422 SESSAO_CURTA_DEMAIS
  else avaliador falhou
    K-->>U: 502, segue em_andamento (Tentar de novo)
  else ok
    K->>DB: veredito + concluida
    K-->>U: relatório
  end
```

## Cadastro e cobrança (modelo atual: assinatura no cartão)

O usuário nasce na hora do cadastro. A assinatura só nasce quando o webhook `CHECKOUT_PAID` chega. Enquanto não houver assinatura válida, o layout do app manda para `/selecionar-plano`.


```mermaid
sequenceDiagram
  autonumber
  participant U as Navegador
  participant F as Next (BFF)
  participant K as API Kotlin
  participant DB as Postgres
  participant A as Asaas
  participant R as Resend
  U->>F: POST /api/auth/register
  F->>K: POST /auth/register (rate limit por IP e e-mail)
  K->>DB: users + refresh_tokens + email_verification_tokens
  K-)R: e-mail de verificação (assíncrono)
  K-->>F: par de tokens
  F-->>U: cookies httpOnly, vai para /selecionar-plano
  U->>F: /api/backend/billing/subscribe-trial
  F->>K: POST /billing/subscribe-trial {billingCycle}
  K->>A: POST /v3/checkouts (cartão, recorrente, 1º vencimento em 7 dias)
  K-->>U: checkoutUrl
  U->>A: paga no checkout hospedado
  A-->>U: volta para /checkout/sucesso
  A->>K: webhook CHECKOUT_PAID (token no header)
  K->>DB: dedupe em asaas_webhook_events + subscriptions "trialing"
  U->>F: /checkout/sucesso consulta /me até liberar
  F-->>U: /painel
  Note over A,K: Depois: PAYMENT_CONFIRMED → active, PAYMENT_OVERDUE → past_due,<br/>SUBSCRIPTION_DELETED → canceled. Sem webhook: POST /billing/reconcile
```


## Telas e features do site

18 telas em 5 grupos. Os grupos App e Sessão passam por dois portões: sem sessão vai para `/login`; sem assinatura válida vai para `/selecionar-plano`. Não existe landing: `/` só redireciona.


```mermaid
flowchart TD
  ROOT["/ (redireciona)"]
  subgraph PUB["Público"]
    LOGIN["/login<br/>entrar ou criar conta (?mode=up)"]
    PRECOS["/precos<br/>preços antigos (R$ 39)"]
    ESQ["/esqueci-senha"]
    RESET["/reset-password"]
    VER["/verify-email"]
  end
  subgraph COB["Cobrança"]
    SEL["/selecionar-plano<br/>planos com trial ou regularizar"]
    CO(["Checkout Asaas (externo)"])
    SUC["/checkout/sucesso"]
    CAN["/checkout/cancelado"]
    EXP["/checkout/expirado"]
  end
  subgraph APP["App (portão de sessão e assinatura)"]
    PAINEL["/painel"]
    ENSAIOS["/ensaios"]
    OBJ["/objetivos/:id"]
    ENS["/ensaios/:id"]
    COMP["/competencias"]
    PERFIL["/perfil<br/>dados, e-mail, assinatura, LGPD, sair"]
  end
  subgraph ONB["Onboarding"]
    WIZ["/onboarding<br/>1 objetivo · 2 vaga + estilo"]
  end
  subgraph SES["Sessão"]
    ENT["/entrevista/:id"]
    REL["/relatorio/:id"]
  end
  ROOT --> PAINEL
  PAINEL -. "sem sessão" .-> LOGIN
  PAINEL -. "assinatura exige ação" .-> SEL
  LOGIN -- "criar conta" --> SEL
  LOGIN -- entrar --> PAINEL
  LOGIN --> ESQ
  ESQ -. "link por e-mail" .-> RESET
  RESET --> LOGIN
  VER --> PAINEL
  SEL --> CO
  CO --> SUC
  CO --> CAN
  CO --> EXP
  CAN --> SEL
  EXP --> SEL
  SUC --> PAINEL
  PRECOS --> WIZ
  PAINEL --> WIZ
  ENSAIOS --> WIZ
  ENSAIOS --> OBJ
  OBJ -- "novo ensaio" --> WIZ
  OBJ --> ENS
  ENS -- "nova tentativa" --> ENT
  ENS --> REL
  WIZ -- "cria objetivo, ensaio e tentativa" --> ENT
  ENT -- encerrar --> REL
  REL --> PAINEL
  REL --> OBJ
  PERFIL -- "recontratar" --> SEL
  PERFIL -- "sair ou excluir conta" --> LOGIN
```

| Tela | O que a pessoa faz | O que chama | Estado |
|---|---|---|---|
| /login | Entrar; criar conta (nome, e-mail, senha) | `/api/auth/login`, `/api/auth/register` | Real |
| /esqueci-senha, /reset-password | Pedir link e definir senha nova | `/api/auth/forgot-password`, `/reset-password` | Real |
| /verify-email | Confirmar e-mail pelo link | `/api/auth/verify-email` | Real |
| /selecionar-plano | Escolher cadência com trial de 7 dias; ou regularizar cobrança vencida | `subscribe-trial`, `subscribe`, `reconcile` | Real |
| /checkout/* | Voltar do Asaas; sucesso consulta `/me` até liberar | `GET /me` | Real |
| /painel | Ver objetivos e últimos ensaios; começar novo | objetivos, ensaios, tentativas | Real; navegação usa mock |
| /onboarding | Escolher ou criar objetivo; colar vaga (cargo, empresa, descrição) e estilo | criar objetivo, ensaio e tentativa | Real |
| /ensaios, /objetivos/:id, /ensaios/:id | Listar, arquivar, nova tentativa, ver relatórios | CRUD de objetivos, ensaios, tentativas | Real |
| /entrevista/:id | Liberar microfone, segurar para falar, repetir, pausar, encerrar | `voice-token`, WebSocket, `finish` | Real, em português |
| /relatorio/:id | Nota, feedback, pontos fortes e fracos | `GET /veredito` | Real |
| /competencias | Evolução nos 6 pilares e perfil (KB do usuário) | `/me/competencias` | Real |
| /perfil | Editar dados, reenviar verificação, trocar cadência, cancelar, exportar, excluir conta, sair | `/me`, `/billing/*`, `/auth/resend-verification` | Real |
| /precos | Ver planos | nada (texto fixo) | Desatualizada |


## BFF (Next) e API (Kotlin): rotas, serviços e tabelas

O BFF é a camada de servidor do Next: rotas de auth, proxy genérico, server actions e leituras feitas no servidor. Ele não tem regra de negócio; tudo cai na API Kotlin, que tem uma camada de rotas, uma de serviços e uma de repositórios (SQL direto, sem ORM).


```mermaid
flowchart LR
  subgraph BFF["Next: BFF"]
    RA["/api/auth/*<br/>login, register, refresh, logout,<br/>forgot, reset, verify-email<br/>grava e limpa cookies httpOnly"]
    PX["/api/backend/[...path]<br/>proxy, injeta Bearer do cookie"]
    SA["Server actions (actions.ts)<br/>criarObjetivo, criarEnsaio, arquivar,<br/>iniciarTentativa, emitirVoiceToken,<br/>finalizarTentativa"]
    SR["Leituras no servidor<br/>dominioServer, meServer"]
  end
  subgraph API["Kotlin: rotas → serviços"]
    AU["/auth/* → AuthService"]
    ME["/me, /me/export → MeService, AccountService"]
    BI["/billing/* → BillingService"]
    WH["/billing/webhook → AsaasWebhookService"]
    DO["/objetivos, /ensaios → ObjetivoService, EnsaioService"]
    TE["/tentativas, voice-token, finish,<br/>veredito, competências<br/>→ TentativaService, VereditoService"]
    IN["/internal/cleanup → AccountCleanupService"]
  end
  subgraph INT["Integrações e segurança"]
    AS["AsaasHttpClient"]
    RE["ResendHttpClient"]
    PY["PythonVereditoLlmClient"]
    SEC["Jwt, PasswordHasher (argon2id),<br/>RateLimiter (memória), VoiceToken (HMAC)"]
    CO["CostCalculator"]
  end
  RA --> AU
  PX --> ME
  PX --> BI
  PX --> AU
  SA --> DO
  SA --> TE
  SR --> ME
  SR --> DO
  SR --> TE
  AU --> SEC
  AU --> RE
  BI --> AS
  WH --> RE
  TE --> PY
  TE --> SEC
  TE --> CO
```

| Grupo | Endpoints | Quem chama | Serviço | Tabelas |
|---|---|---|---|---|
| Auth | POST /auth/register, /login, /refresh, /logout, /verify-email, /forgot-password, /reset-password, /resend-verification | Rotas `/api/auth/*`; reenvio pelo proxy no perfil | AuthService | users, refresh_tokens, password_reset_tokens, email_verification_tokens |
| Perfil e LGPD | GET /me, PATCH /me, GET /me/export, DELETE /me | Layouts (meServer), /perfil via proxy | MeService, AccountService | users, subscriptions, app_config, audit_log; exclusão em cascata |
| Cobrança | POST /billing/subscribe, /subscribe-trial, /change-cadence, /reconcile, /cancel; GET /billing/subscription | /selecionar-plano, /perfil, /checkout/sucesso via proxy | BillingService | subscriptions, app_config, audit_log |
| Webhook | POST /billing/webhook (header `asaas-access-token`) | Asaas | AsaasWebhookService | asaas_webhook_events, subscriptions, users |
| Objetivos | POST, GET /objetivos; GET, PATCH, DELETE /objetivos/:id | Server actions, leituras no servidor | ObjetivoService | objetivos |
| Ensaios | POST, GET /objetivos/:id/ensaios; GET, PATCH, DELETE /ensaios/:id | Server actions, leituras no servidor | EnsaioService | ensaios, objetivos |
| Sessões | POST, GET /ensaios/:id/tentativas; GET /tentativas/:id; POST /tentativas/:id/voice-token; POST /tentativas/:id/finish; GET /tentativas/:id/veredito | Server actions, /entrevista, /relatorio | TentativaService, VereditoService | tentativas, usage_quota, subscriptions, veredito, usage_log, objetivo_kb, usuario_kb, app_config |
| Competências | GET /ensaios/:id/competencias, /objetivos/:id/competencias, /me/competencias | /competencias, painel | VereditoService | veredito, tentativas, usuario_kb |
| Interno | POST /internal/cleanup-unpaid-accounts (token interno); GET /health | Nada agendado; health pelo CI | AccountCleanupService | users, audit_log |
| Python | WS /interview; POST /veredito (token de serviço); GET /health | Navegador (WS), Kotlin (veredito) | Entrevistador e avaliador (LangGraph) | Nenhuma; estado só em memória |


## Banco de dados (Postgres, migrations V1 a V15)

Quase tudo pendura em `users` com `on delete cascade`: excluir a conta apaga o resto de uma vez. As exceções de propósito são `audit_log` (sobrevive à exclusão), `app_config` (preços e limites) e `asaas_webhook_events` (dedupe).


```mermaid
erDiagram
  users ||--o{ refresh_tokens : tem
  users ||--o{ password_reset_tokens : tem
  users ||--o{ email_verification_tokens : tem
  users ||--o{ subscriptions : assina
  users ||--o{ usage_quota : consome
  users ||--o{ objetivos : cria
  users ||--o| usuario_kb : perfil
  objetivos ||--o{ ensaios : contem
  objetivos ||--o| objetivo_kb : aprende
  ensaios ||--o{ tentativas : contem
  tentativas ||--o| veredito : gera
  tentativas ||--o| usage_log : custa
  users {
    uuid id PK
    text email UK
    text password_hash
    text name
    text phone
    text cpf_cnpj
    timestamptz email_verified_at
    timestamptz consent_voice_at
  }
  refresh_tokens {
    uuid id PK
    uuid user_id FK
    text token_hash UK
    timestamptz expires_at
    timestamptz revoked_at
    text revoked_reason
  }
  password_reset_tokens {
    uuid id PK
    uuid user_id FK
    text token_hash UK
    timestamptz expires_at
    timestamptz used_at
  }
  email_verification_tokens {
    uuid id PK
    uuid user_id FK
    text token_hash UK
    timestamptz expires_at
    timestamptz used_at
  }
  subscriptions {
    uuid id PK
    uuid user_id FK
    text asaas_customer_id
    text asaas_subscription_id
    enum billing_cycle
    enum status
    timestamptz past_due_since
    int price_cents
    timestamptz trial_ends_at
  }
  usage_quota {
    uuid id PK
    uuid user_id FK
    date period_start
    date period_end
    int sessions_used
    int sessions_limit
  }
  objetivos {
    uuid id PK
    uuid user_id FK
    text titulo
    text descricao
    timestamptz archived_at
  }
  ensaios {
    uuid id PK
    uuid objetivo_id FK
    text vaga_titulo
    text vaga_descricao
    text estilo_entrevistador
    timestamptz archived_at
  }
  tentativas {
    uuid id PK
    uuid ensaio_id FK
    int numero
    enum status
    timestamptz started_at
    timestamptz ended_at
  }
  veredito {
    uuid id PK
    uuid tentativa_id FK
    numeric nota_geral
    jsonb pontos_fortes
    jsonb pontos_fracos
    text feedback_texto
    numeric notas_6_pilares
  }
  usage_log {
    uuid id PK
    uuid tentativa_id FK
    int duration_ms
    int cost_brl_cents
    int veredito_cost_brl_cents
    jsonb raw_usage_events
  }
  objetivo_kb {
    uuid objetivo_id PK
    text texto
    jsonb perguntas
    text perguntas_sugeridas
  }
  usuario_kb {
    uuid user_id PK
    text texto
  }
  audit_log {
    uuid id PK
    uuid user_id "sem FK"
    text action
    jsonb metadata
  }
  app_config {
    text key PK
    text value
    text description
  }
  asaas_webhook_events {
    text event_id PK
    text event_type
    text asaas_subscription_id
  }
```

| Chave | Valor semeado | Uso |
|---|---|---|
| sessions_limit_per_month | 30 (provisório) | Cota mensal de sessões |
| payment_grace_period_days | 1 | Carência após cobrança vencida |
| price_cents_monthly / quarterly / annual | 9990 / 9990 / 9990 | Preço por cadência (trimestral e anual sem decisão) |
| checkout_expiration_minutes | 60 | Validade do link do Asaas |
| usd_brl_exchange_rate | 5.30 | Conversão de custo |
| unpaid_account_cleanup_days | 7 | Job de limpeza (não agendado) |


## O que precisa ficar redondo em HML

Os pontos da arquitetura que hoje impedem uma sessão confiável em HML. Detalhe e evidência na [auditoria do MVP](../08-mvp/index.md).

| Onde | Problema | Tarefa |
|---|---|---|
| Nginx / voz-hml | Subdomínio e bloco WebSocket do serviço de voz sem confirmação; voz nunca validada ponta a ponta | verificar V1, V2 |
| Kotlin, rate limit | IP sempre do proxy: 5 cadastros ou logins a cada 15 min para todo mundo | T10 · corrigido na MVP-1 (em revisão) |
| Sessão | Queda ou refresh perde a sessão; 409 no token aparece como erro de microfone | T05 · corrigido na MVP-1 (em revisão) |
| Python | Chamadas síncronas travam o event loop; sem limite de turnos ou duração; token reaproveitável; `str(exc)` vai para o cliente | T21, T08, T17 · event loop, token e erros corrigidos na MVP-1 (em revisão); limite de turnos e duração na Etapa 2 |
| Custo | `usageEvents` vazio: custo da conversa não é registrado | T17 |
| Aprendizado | KBs e perguntas sugeridas são gerados mas não chegam à próxima entrevista | T29 |
| EC2 | JVM + Python + Postgres em 1 GB, sem backup, HML ligado o tempo todo | V7, T19 |
