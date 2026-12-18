# Fluxos

<p class="verificado">Verificado em 2026-10-16 contra ensaia-back <code>2ac34fc</code>, ensaia-web <code>9cefe1e</code> e ensaia-ia <code>e0dcf13</code>. Os diagramas descrevem o comportamento atual em HML; o que ainda não existe aparece indicado.</p>

Participantes usados nos diagramas: **Navegador**, **Front** (Next.js; rotas `/api/*` rodam no servidor),
**API** (Kotlin/Ktor), **IA** (Python/FastAPI), **Asaas**, **Resend**.

## 1. Cadastro, trial e primeiro checkout

O cadastro é síncrono: cria o usuário na hora e devolve a sessão. O trial de 7 dias é uma chamada
separada e autenticada ([ADR 0006](adr/0006-cadastro-sincrono.md)).

```mermaid
sequenceDiagram
    autonumber
    actor N as Navegador
    participant F as Front
    participant A as API Kotlin
    participant R as Resend
    participant S as Asaas

    N->>F: Preenche cadastro
    F->>A: POST /auth/register
    A->>A: Cria users (argon2id), sem falar com o Asaas
    A->>R: E-mail de verificação (link /verify-email?token=…)
    A-->>F: 200 + par de tokens
    F-->>N: Cookies httpOnly + redireciona para /selecionar-plano

    N->>F: Escolhe a cadência
    F->>A: POST /billing/subscribe-trial (Bearer)
    A->>S: Cria checkout (externalReference = subscribe-trial:userId:cadência)
    A-->>F: 202 + checkoutUrl
    F-->>N: Redireciona para a página hospedada do Asaas
    N->>S: Informa o cartão (nunca passa pelo nosso servidor)
    S->>A: Webhook CHECKOUT_PAID
    A->>A: Cria subscriptions em trialing (7 dias)
    S-->>N: Redireciona para /checkout/sucesso
    N->>F: Abre /checkout/sucesso
    F->>A: GET /me
    A-->>F: subscriptionRequiresAction = false
    F-->>N: Libera o app (/painel)
```

Se o usuário nunca completar o checkout, o job `POST /internal/cleanup-unpaid-accounts` apaga a conta
após `unpaid_account_cleanup_days` (7). O agendamento automático **ainda não está configurado**.

## 2. Sessão: login, renovação e logout

```mermaid
sequenceDiagram
    autonumber
    actor N as Navegador
    participant F as Front
    participant A as API Kotlin

    N->>F: Login
    F->>A: POST /auth/login
    A-->>F: accessToken (~15 min) + refreshToken (~30 dias)
    F-->>N: Guarda os dois em cookies httpOnly

    Note over N,A: Chamada de negócio qualquer
    N->>F: Ação na tela
    F->>A: GET /… (Bearer)
    alt access token expirado (401)
        F->>A: POST /auth/refresh (refreshToken)
        A->>A: Revoga o token usado e emite um par novo (rotação)
        A-->>F: Par novo
        F->>A: Repete a chamada original
    end

    alt refresh reapresentado depois de já rotacionado
        A->>A: Revoga TODAS as sessões do usuário
        A-->>F: 401 INVALID_TOKEN
        F->>A: POST /api/auth/logout (limpa os cookies)
        F-->>N: Redireciona para /login
    end
```

!!! note "Limitação conhecida"
    O refresh automático acontece no cliente (`backendClient`) com mutex. O `getMeServer()`, usado no
    layout do servidor, **não** renova o token. Um access token expirado pode redirecionar para `/login`
    mesmo com sessão válida (relatado em HML, ainda não investigado; ver [backlog](../07-backlog/backlog.md)).

## 3. Entrevista ao vivo

```mermaid
sequenceDiagram
    autonumber
    actor N as Navegador
    participant F as Front
    participant A as API Kotlin
    participant I as IA Python
    participant O as OpenAI
    participant P as Amazon Polly

    N->>F: "Começar entrevista"
    F->>A: POST /ensaios/:id/tentativas
    Note right of A: Gates: arquivamento (409), assinatura (402), cota (429)
    A-->>F: 201 Tentativa (status criada)
    F->>A: POST /tentativas/:id/voice-token
    A->>A: Valida posse e status "criada", marca em_andamento
    A-->>F: token HMAC (15 min) + wsUrl
    F->>I: WSS /interview?token=…
    I->>I: Valida assinatura HMAC e validade
    F->>I: {tipo: start, vagaTitulo, vagaDescricao, estiloEntrevistador}
    I->>O: Agente entrevistador gera a abertura
    I->>P: Sintetiza a voz (Camila, pt-BR)
    I-->>F: {tipo: pergunta, textoAssistente, audioBase64}

    loop a cada turno (apertar para falar)
        N->>F: Fala e solta o botão
        F->>I: {tipo: audio, audioBase64, mimeType}
        I->>O: Whisper transcreve (whisper-1)
        I->>O: Entrevistador decide a próxima fala (gpt-5-nano)
        I->>P: Sintetiza a resposta
        I-->>F: {tipo: pergunta, textoUsuario, textoAssistente, audioBase64}
    end

    N->>F: Encerra
    F->>I: {tipo: end}
    I-->>F: {tipo: encerrado}
    Note over F,A: Segue para o fluxo 4 (finish e veredito)
```

- Em caso de falha de STT, LLM ou TTS num turno, o Python responde `{tipo: erro}` e **mantém a conexão aberta**.
- Handshake sem token: o Python fecha com código `4401`.
- Quem decide o fim da entrevista é o usuário/front; o agente nunca encerra sozinho.
- Hoje o front envia `usageEvents: []` no `/finish`, então o custo da conversa ao vivo fica zerado
  (ver [backlog](../07-backlog/backlog.md)).

## 4. Fim da entrevista e veredito

O veredito é gerado de forma **síncrona** dentro do `/finish`, e a chamada é **idempotente**: se já
existe veredito, devolve o existente sem nova chamada ao LLM.

```mermaid
sequenceDiagram
    autonumber
    participant F as Front
    participant A as API Kotlin
    participant I as IA Python
    participant DB as Postgres

    F->>A: POST /tentativas/:id/finish {transcript, durationMs, usageEvents}
    A->>DB: Veredito já existe?
    alt já existe
        A-->>F: 200 com o veredito existente
    else não existe
        A->>DB: Lê histórico de Tentativas concluídas do Ensaio e os KBs (Objetivo e usuário)
        A->>I: POST /veredito (token de serviço)
        I->>I: Grafo do avaliador (fluxo 5)
        I-->>A: Notas, textos, KBs atualizados, perguntas sugeridas, tokens usados
        alt IA falhou
            A-->>F: 502 VEREDICT_GENERATION_FAILED
        else sucesso
            A->>DB: Numa única transação: usage_log, veredito, upsert dos 2 KBs, Tentativa = concluida
            A-->>F: 200 Veredito
        end
    end
    F->>A: GET /tentativas/:id/veredito (tela /relatorio)
```

## 5. Grafo do avaliador (LangGraph)

Dez nós de LLM, todos com `gpt-5-nano` hoje (modelo por nó em `NODE_MODELS`), mais a agregação, que é código puro. Os seis
pilares e o texto de feedback partem em paralelo.

```mermaid
flowchart LR
    START([transcrição + histórico + KBs]) --> P1[escuta_resposta]
    START --> P2[clareza]
    START --> P3[exemplos_concretos]
    START --> P4[fechamento]
    START --> P5[estrutura_resposta]
    START --> P6[concisao]
    START --> TF[texto_feedback<br/>nota, pontos fortes e fracos,<br/>perguntas desta tentativa]

    P1 & P2 & P3 & P4 & P5 & P6 --> AG["agregação<br/>nota_geral = média dos 6 pilares"]
    AG --> FIM1([fim])

    TF --> OKB[objetivo_kb<br/>reescreve o KB do Objetivo]
    TF --> UKB[usuario_kb<br/>reescreve o KB do usuário]
    OKB --> PL[planejador_perguntas<br/>sugere perguntas da próxima entrevista]
    PL --> FIM2([fim])
    UKB --> FIM3([fim])
```

Os prompts de cada nó ficam em `ensaia-ia › app/prompts/*.md` (`pilar_*.md`, `evaluator_system.md`,
`objetivo_kb_writer.md`, `usuario_kb_writer.md`, `planejador_perguntas.md`).

## 6. Ciclo de vida da assinatura

```mermaid
stateDiagram-v2
    [*] --> SemAssinatura: cadastro
    SemAssinatura --> trialing: CHECKOUT_PAID (subscribe-trial)
    SemAssinatura --> active: CHECKOUT_PAID (subscribe, sem trial)

    trialing --> active: PAYMENT_CONFIRMED<br/>ou reconciliação confirma o pagamento
    trialing --> past_due: PAYMENT_OVERDUE<br/>ou reconciliação acha fatura em atraso
    active --> past_due: PAYMENT_OVERDUE
    past_due --> active: PAYMENT_CONFIRMED<br/>(fatura paga)

    trialing --> canceled: SUBSCRIPTION_DELETED / POST /billing/cancel
    active --> canceled: SUBSCRIPTION_DELETED / POST /billing/cancel
    past_due --> canceled: SUBSCRIPTION_DELETED / POST /billing/cancel
    canceled --> active: nova assinatura (POST /billing/subscribe)

    note right of past_due
        Carência de payment_grace_period_days (1 dia).
        Depois dela, escrita bloqueada (402).
    end note
```

- `expired` existe no enum do banco, mas **nenhum código escreve esse estado hoje**.
- **Reconciliação** (`POST /billing/reconcile`): se o webhook se perdeu e o estado local está vencido
  (`trialing` com `trial_ends_at` no passado, ou `past_due`), a API consulta os pagamentos da assinatura no
  Asaas e corrige o estado. Falha do Asaas não vira erro (continua bloqueado, fail-closed). O webhook
  segue sendo o caminho principal.
- Webhook é **idempotente** (deduplicado em `asaas_webhook_events`) e **sempre responde 200**, para o Asaas
  não pausar a fila de sincronização.

## 7. Verificação de e-mail e redefinição de senha

```mermaid
sequenceDiagram
    autonumber
    actor N as Navegador
    participant F as Front
    participant A as API Kotlin
    participant R as Resend

    Note over N,R: Verificação (e-mail enviado no cadastro)
    N->>F: Abre /verify-email?token=…
    F->>A: POST /auth/verify-email {token}
    A-->>F: 200 (token de uso único, validade 24 h)

    Note over N,R: Reenvio
    N->>F: "Reenviar" em /perfil
    F->>A: POST /auth/resend-verification
    A->>A: Invalida tokens anteriores, emite um novo
    A->>R: Envia o e-mail

    Note over N,R: Redefinição de senha
    N->>F: /esqueci-senha
    F->>A: POST /auth/forgot-password {email}
    A->>R: Envia link (sempre responde 200, não revela quais e-mails existem)
    N->>F: Abre /reset-password?token=…
    F->>A: POST /auth/reset-password {token, newPassword}
    A->>A: Token de 30 min e uso único, revoga todos os refresh tokens
```

## 8. Integração e deploy (CI/CD)

```mermaid
flowchart TB
    DEV(["Commit em feature/* ou fix/*"]) --> PR["GitHub Actions abre o PR para develop<br/>e roda build e testes"]
    PR -->|"merge manual<br/>(status check exigido)"| DEVELOP[develop]

    DEVELOP --> BE["ensaia-back e ensaia-ia<br/>build e testes, versão X.Y.Z,<br/>build da imagem se for nova,<br/>deploy por SSH na EC2 HML e health check"]
    DEVELOP --> FE["ensaia-web<br/>lint, typecheck e build"]
    DEVELOP -.-> VP["Vercel publica o Preview<br/>hml.ensaia.ia.br"]

    BE --> PRM["abre PR develop → main<br/>(merge manual)"]
    FE --> PRM
    PRM --> MAIN[main]
    MAIN -.-> VPR["Vercel publica a Production<br/>ensaia.ia.br"]
    MAIN -.-> NOPROD["back e IA: sem deploy de PROD<br/>(o ambiente ainda não existe)"]
```

- Registro de imagens: `ensaia-ia` publica no **GHCR**; `ensaia-back` ainda publica no **Docker Hub**
  ([ADR 0012](adr/0012-imagens-no-ghcr.md)).
- O container do `ensaia-ia` roda com `--memory=256m --cpus=0.5` na rede `ensaia-hml-net`, compartilhada
  com a API e o Postgres.
- Os segredos ficam em arquivos `.env` na EC2 (`--env-file`). Um `docker restart` **não** recarrega esse
  arquivo; é preciso recriar o container ([backlog](../07-backlog/backlog.md): migrar para SSM).
