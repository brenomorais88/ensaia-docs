# Endpoints do backend

<p class="verificado">Verificado em 2026-10-16 contra ensaia-back <code>2ac34fc</code> (<code>feature/reconciliacao-cobranca</code>), lendo <code>http/routes/*.kt</code>, <code>http/dto/*.kt</code> e os serviços. São <strong>40 endpoints</strong> na API Kotlin; os 3 do serviço Python e as rotas do BFF do front estão no fim. A collection do Insomnia/Postman em <code>ensaia-back › insomnia/</code> deve ser atualizada junto com este documento.</p>

## Convenções

| Item | Regra |
|---|---|
| Formato | JSON, `camelCase`. Ids são UUID em string. Datas são ISO-8601 UTC (`2026-10-16T12:00:00Z`) |
| Autenticação | `Authorization: Bearer <accessToken>` nas rotas marcadas **JWT**. O front nunca o expõe ao navegador (ver [visão geral](../01-arquitetura/visao-geral.md)) |
| Posse | Só o Objetivo tem `user_id`. Ensaio e Tentativa são resolvidos por `join`. "Não existe", "id mal formado" e "é de outro usuário" respondem **o mesmo `404`** |
| Request id | Header `X-Request-Id` (aceito do cliente ou gerado). Volta em todo erro e nos logs |
| CORS | Origens em `FRONTEND_ALLOWED_ORIGINS`; métodos `GET`, `POST`, `PATCH`, `DELETE`; sem cookies (`allowCredentials` desligado) |
| Rate limit | `429 RATE_LIMITED` + `Retry-After`. 5 tentativas / 15 min por IP **e** por e-mail em `register`, `login`, `forgot-password`. `resend-verification` tem bucket próprio por usuário. Em memória (uma instância) |
| Arquivamento | `DELETE` de Objetivo/Ensaio é *soft delete* (`archived_at`) e responde `200` com o recurso arquivado, não `204` |

### Formato de erro

```json
{ "error": { "code": "NOT_FOUND", "message": "Recurso não encontrado.", "requestId": "…" } }
```

Nunca devolve stack trace nem mensagem crua de exceção. Corpo malformado ou inválido vira `400 INVALID_REQUEST`;
exceção não tratada vira `500 INTERNAL_ERROR`.

### Códigos de erro

| Código | HTTP | Quando |
|---|---|---|
| `INVALID_REQUEST` | 400 | Corpo inválido, e-mail fora do formato, telefone fora do E.164, CPF/CNPJ inválido, campo obrigatório vazio |
| `WEAK_PASSWORD` | 400 | Menos de 10 caracteres ou senha comum |
| `INVALID_TOKEN` | 400 / 401 | 400: token de verificação ou redefinição inválido/expirado. 401: refresh token inválido, expirado ou reutilizado |
| `UNAUTHORIZED` | 401 | Sem JWT válido; token de webhook ou de job interno errado |
| `INVALID_CREDENTIALS` | 401 | E-mail ou senha incorretos |
| `SUBSCRIPTION_REQUIRED` | 402 | Gate 1+3: sem assinatura elegível para criar Tentativa |
| `NOT_FOUND` | 404 | Não existe ou não é do usuário |
| `METHOD_NOT_ALLOWED` | 405 | Método não suportado na rota |
| `EMAIL_ALREADY_REGISTERED` | 409 | Cadastro com e-mail já existente |
| `RESOURCE_ARCHIVED` | 409 | Gate 2: recurso (ou ancestral) arquivado |
| `SUBSCRIPTION_ALREADY_EXISTS` | 409 | Já tem assinatura `trialing`/`active`/`past_due` |
| `SUBSCRIPTION_NOT_OPERABLE` | 409 | Assinatura num estado que não permite a operação |
| `TRIAL_NOT_ELIGIBLE` | 409 | Já teve qualquer assinatura (consumiu o trial) |
| `TENTATIVA_NOT_STARTABLE` | 409 | Tentativa não está em `criada`; não emite token de voz |
| `RATE_LIMITED` | 429 | Muitas tentativas |
| `SESSION_QUOTA_EXCEEDED` | 429 | Cota mensal de Tentativas esgotada |
| `INTERNAL_ERROR` | 500 | Erro não tratado |
| `PAYMENT_PROVIDER_UNAVAILABLE` | 502 | Falha ao falar com o Asaas |
| `VEREDICT_GENERATION_FAILED` | 502 | Falha ao gerar o veredito no serviço de IA |
| `SERVICE_UNAVAILABLE` | 503 | Dependência fora (reservado) |

---

## Saúde

| Método | Caminho | Auth | Resposta | Notas |
|---|---|---|---|---|
| GET | `/health` | Pública | `200` `{status, env, version, checks:{database:{status, latencyMs}}}` | `503` com `status:"error"` se o Postgres não responde. Detalhe da falha só no log |

## Autenticação

Modelos: [`RegisterRequest`, `LoginRequest`, `TokenPairResponse`…](modelos.md#autenticacao-e-perfil).

| Método | Caminho | Auth | Corpo | Sucesso | Erros |
|---|---|---|---|---|---|
| POST | `/auth/register` | Pública · rate limit | `{email, password, name, phone?}` | `200` `TokenPairResponse` | `400` INVALID_REQUEST / WEAK_PASSWORD · `409` EMAIL_ALREADY_REGISTERED · `429` |
| POST | `/auth/login` | Pública · rate limit | `{email, password}` | `200` `TokenPairResponse` | `401` INVALID_CREDENTIALS · `429` |
| POST | `/auth/refresh` | Pública | `{refreshToken}` | `200` `TokenPairResponse` (rotaciona) | `401` INVALID_TOKEN |
| POST | `/auth/logout` | Pública | `{refreshToken}` | `204` | n/a |
| POST | `/auth/verify-email` | Pública | `{token}` | `200` `{message}` | `400` INVALID_TOKEN |
| POST | `/auth/forgot-password` | Pública · rate limit | `{email}` | `200` `{message}` (**sempre**, exista ou não o e-mail) | `429` |
| POST | `/auth/reset-password` | Pública | `{token, newPassword}` | `200` `{message}` | `400` INVALID_TOKEN / WEAK_PASSWORD |
| POST | `/auth/resend-verification` | **JWT** · rate limit por usuário | sem corpo | `200` `{message}` (idempotente se já verificado) | `429` |

- `register` cria o usuário **sem** falar com o Asaas e já dispara o e-mail de verificação. O usuário nasce sem linha em `subscriptions`.
- Access token ≈ 15 min (`JWT_ACCESS_TTL_MINUTES`); refresh ≈ 30 dias (`JWT_REFRESH_TTL_DAYS`), guardado só como hash SHA-256.
- Reapresentar um refresh **já rotacionado** revoga todas as sessões do usuário; reapresentar um revogado por logout só invalida aquele token.
- Token de verificação: 24 h, uso único. Token de redefinição: 30 min, uso único, e a redefinição revoga todos os refresh tokens.
- E-mail não verificado **não** bloqueia login.

## Perfil, LGPD

| Método | Caminho | Auth | Corpo | Sucesso | Erros |
|---|---|---|---|---|---|
| GET | `/me` | **JWT** | n/a | `200` `MeResponse` | `404` |
| PATCH | `/me` | **JWT** | `{name?, phone?, cpfCnpj?}` | `200` `MeResponse` | `400` INVALID_REQUEST |
| GET | `/me/export` | **JWT** | n/a | `200` `MeExportResponse` (JSON aninhado) | `404` |
| DELETE | `/me` | **JWT** | n/a | `204` | `404` · `502` PAYMENT_PROVIDER_UNAVAILABLE |

- `MeResponse.subscriptionRequiresAction` usa a mesma regra do Gate 1+3: `true` quando criar Tentativa seria bloqueado. É o sinal para o front redirecionar a `/selecionar-plano`.
- `PATCH /me` **não** aceita `email`. O alvo é sempre o dono do token.
- `export` traz perfil, assinatura, Objetivos > Ensaios > Tentativas (com veredito e `usage_log`), KBs e `audit_log` do usuário. Nunca inclui `password_hash` nem tokens.
- `DELETE /me` é **hard delete** irreversível (cascata de FKs, sem confirmação de senha). Cancela a assinatura no Asaas antes. O `audit_log` registra `account.deleted` com snapshot de e-mail e id.
- Export e delete não passam por Gate 1/2/3.

## Billing (Asaas)

Modelos: [`SubscriptionResponse`, `ReconcileResponse`…](modelos.md#billing).

| Método | Caminho | Auth | Corpo | Sucesso | Erros |
|---|---|---|---|---|---|
| POST | `/billing/subscribe-trial` | **JWT** | `{billingCycle}` | `202` `{checkoutUrl}` | `409` TRIAL_NOT_ELIGIBLE · `502` |
| POST | `/billing/subscribe` | **JWT** | `{billingCycle}` | `202` `{checkoutUrl}` | `409` SUBSCRIPTION_ALREADY_EXISTS · `502` |
| GET | `/billing/subscription` | **JWT** | n/a | `200` `SubscriptionResponse` | `404` |
| POST | `/billing/change-cadence` | **JWT** | `{billingCycle}` | `200` `SubscriptionResponse` | `404` · `409` SUBSCRIPTION_NOT_OPERABLE · `502` |
| POST | `/billing/reconcile` | **JWT** | sem corpo | `200` `ReconcileResponse` | `404` |
| POST | `/billing/cancel` | **JWT** | n/a | `200` `SubscriptionResponse` | `404` · `409` SUBSCRIPTION_NOT_OPERABLE · `502` |
| POST | `/billing/webhook` | Header `asaas-access-token` | Payload de evento do Asaas | `200` sempre | `401` UNAUTHORIZED (token errado/ausente) |

- `billingCycle` ∈ `monthly`, `quarterly`, `annual`.
- `subscribe-trial` é o **único** lugar que concede os 7 dias de trial e só aceita quem nunca teve nenhuma assinatura. `subscribe` cobra direto (`active`) e serve à recontratação.
- O `userId` e a cadência viajam no `externalReference` do checkout (`subscribe-trial:<userId>:<cadência>` / `subscribe:<userId>:<cadência>`) e voltam no webhook `CHECKOUT_PAID`.
- `change-cadence` relê o preço de `app_config` a cada troca; trocar para a mesma cadência é `200` sem chamar o Asaas.
- `cancel` é **otimista**: marca `canceled` na resposta síncrona. Se o cancelamento remoto falhar de forma silenciosa, o estado local diverge até alguém perceber.
- `reconcile` só consulta o Asaas se o estado local está vencido (`trialing` com `trial_ends_at` no passado, ou `past_due`). Falha do Asaas devolve o estado local inalterado (fail-closed), nunca erro. `invoiceUrl` é a fatura em atraso mais antiga, ou `null`.
- **Webhook:** comparação de token em tempo constante antes de parsear o corpo; idempotente por `event.id` (`asaas_webhook_events`); **sempre `200`** (o Asaas pausa a fila após 15 respostas não-2xx).

  | Evento | Efeito |
  |---|---|
  | `CHECKOUT_PAID` | Cria `subscriptions` (`trialing` ou `active`, conforme o prefixo do `externalReference`) |
  | `PAYMENT_CONFIRMED` | `active`, zera `past_due_since` |
  | `PAYMENT_OVERDUE` | `past_due`; `past_due_since` só é setado se ainda não estava |
  | `SUBSCRIPTION_DELETED` | `canceled` |
  | Outros (`SUBSCRIPTION_INACTIVATED`, `PAYMENT_RECEIVED`…) | `200` sem efeito |

## Objetivos

Modelos: [`ObjetivoResponse`…](modelos.md#dominio).

| Método | Caminho | Auth | Corpo | Sucesso | Erros |
|---|---|---|---|---|---|
| POST | `/objetivos` | **JWT** | `{titulo, descricao?}` | `201` `ObjetivoResponse` | `400` |
| GET | `/objetivos` | **JWT** | n/a | `200` `ObjetivoResponse[]` | n/a |
| GET | `/objetivos/{id}` | **JWT** | n/a | `200` `ObjetivoResponse` | `404` |
| PATCH | `/objetivos/{id}` | **JWT** | `{titulo?, descricao?}` | `200` `ObjetivoResponse` | `404` · `409` RESOURCE_ARCHIVED |
| DELETE | `/objetivos/{id}` | **JWT** | n/a | `200` `ObjetivoResponse` (arquivado) | `404` · `409` (já arquivado) |

`GET` lista sem paginação (dívida aceita). Arquivar não é idempotente: um segundo `DELETE` dá `409`.

## Ensaios

| Método | Caminho | Auth | Corpo | Sucesso | Erros |
|---|---|---|---|---|---|
| POST | `/objetivos/{id}/ensaios` | **JWT** | `{vagaTitulo, vagaDescricao?, estiloEntrevistador?}` | `201` `EnsaioResponse` | `400` · `404` · `409` RESOURCE_ARCHIVED |
| GET | `/objetivos/{id}/ensaios` | **JWT** | n/a | `200` `EnsaioResponse[]` | `404` |
| GET | `/ensaios/{id}` | **JWT** | n/a | `200` `EnsaioResponse` | `404` |
| PATCH | `/ensaios/{id}` | **JWT** | `{vagaTitulo?, vagaDescricao?, estiloEntrevistador?}` | `200` `EnsaioResponse` | `404` · `409` |
| DELETE | `/ensaios/{id}` | **JWT** | n/a | `200` `EnsaioResponse` (arquivado) | `404` · `409` |

No `POST /objetivos/{id}/ensaios`, o `{id}` é o do **Objetivo** pai. O bloqueio por arquivamento é herdado: um Ensaio é bloqueado se ele **ou** o Objetivo estiver arquivado (checado por `join` em tempo de request; nada é escrito nos filhos).

## Tentativas e voz

Modelos: [`TentativaResponse`, `VoiceTokenResponse`, `FinishTentativaRequest`](modelos.md#dominio).

| Método | Caminho | Auth | Corpo | Sucesso | Erros |
|---|---|---|---|---|---|
| POST | `/ensaios/{id}/tentativas` | **JWT** | sem corpo | `201` `TentativaResponse` | `404` · `409` RESOURCE_ARCHIVED · `402` SUBSCRIPTION_REQUIRED · `429` SESSION_QUOTA_EXCEEDED |
| GET | `/ensaios/{id}/tentativas` | **JWT** | n/a | `200` `TentativaResponse[]` | `404` |
| GET | `/tentativas/{id}` | **JWT** | n/a | `200` `TentativaResponse` | `404` |
| POST | `/tentativas/{id}/voice-token` | **JWT** | sem corpo | `200` `{token, wsUrl}` | `404` · `409` TENTATIVA_NOT_STARTABLE |
| POST | `/tentativas/{id}/finish` | **JWT** | `{transcript, durationMs, usageEvents}` | `200` `VereditoResponse` | `404` · `502` VEREDICT_GENERATION_FAILED |
| GET | `/tentativas/{id}/veredito` | **JWT** | n/a | `200` `VereditoResponse` | `404` |

- Em `POST /ensaios/{id}/tentativas`, o `{id}` é o do **Ensaio**. Ordem das checagens: auth → `404` → `409` (Gate 2) → `402` (Gate 1+3) → `429` (cota) → `201`. A cota usa `UPDATE … WHERE sessions_used < sessions_limit` atômico; `numero` é sequencial por Ensaio, protegido por `unique(ensaio_id, numero)`.
- `voice-token`: só para Tentativa `criada`; marca `em_andamento`; token HMAC com TTL de **15 min**; não passa pelos gates.
- `finish`: não passa pelos gates (só posse). **Idempotente**: se já há veredito, devolve o mesmo sem nova chamada ao LLM. O `transcript` é JSON livre e **nunca é persistido**. Sob corrida, a violação de unicidade é tratada como sucesso relido.
- Hoje o front manda `usageEvents: []`, então o custo da conversa ao vivo fica zerado ([backlog](../07-backlog/backlog.md)).

## Competências

| Método | Caminho | Auth | Sucesso | Erros |
|---|---|---|---|---|
| GET | `/ensaios/{id}/competencias` | **JWT** | `200` `CompetenciasResponse` | `404` |
| GET | `/objetivos/{id}/competencias` | **JWT** | `200` `CompetenciasResponse` | `404` |
| GET | `/me/competencias` | **JWT** | `200` `MeCompetenciasResponse` (= `CompetenciasResponse` + `usuarioKbTexto`) | n/a |

Cada nível agrega as Tentativas cruas com `AVG()` em SQL (**pool direto**, nunca média de médias). Sem nenhuma Tentativa concluída, as notas vêm `null` e `historico` vazio. O gráfico de tendência usa o `historico`, um ponto por Tentativa.

## Jobs internos

| Método | Caminho | Auth | Sucesso | Erros |
|---|---|---|---|---|
| POST | `/internal/cleanup-unpaid-accounts` | Header `internal-jobs-token` | `200` `{deletedCount}` | `401` UNAUTHORIZED |

Apaga contas com `users.created_at` mais antigo que `unpaid_account_cleanup_days` (7) **e** nenhuma linha em `subscriptions`. Faz o mesmo hard delete de `DELETE /me`, mas registra `account.deleted_unpaid_expired` no `audit_log`. Pensada para um EventBridge Scheduler; **o agendamento ainda não existe**.

---

## Fora da API Kotlin

### Serviço de voz e avaliação (Python, `ensaia-ia`)

| Método | Caminho | Auth | Descrição |
|---|---|---|---|
| GET | `/health` | Pública | `{status, env, version}` |
| POST | `/veredito` | Header de serviço (`VEREDITO_SERVICE_TOKEN`); `401` se errado | Gera o veredito. Chamado só pelo Kotlin |
| WebSocket | `/interview?token=…` | Token de voz HMAC (fecha com `4401` sem token) | Entrevista ao vivo |

`POST /veredito`:

```json
// request
{ "transcript": "…", "historicoAnterior": [], "kbObjetivoAnterior": "string|null",
  "perguntasAnteriores": [{"pergunta":"…","respostaResumo":"…","qualidade":"…","tentativaNumero":1}],
  "kbUsuarioAnterior": "string|null" }
// response
{ "notaGeral": 7.5, "pontosFortes": [], "pontosFracos": [], "feedbackTexto": "…",
  "notaEscutaResposta": 8.0, "notaClareza": 7.0, "notaExemplosConcretos": 6.5,
  "notaFechamento": 7.0, "notaEstruturaResposta": 8.0, "notaConcisao": 6.5,
  "kbObjetivoAtualizado": "…", "perguntasAtualizadas": [], "perguntasSugeridas": "…",
  "kbUsuarioAtualizado": "…", "inputTokensFresh": 0, "inputTokensCached": 0, "outputTokens": 0 }
```

Mensagens do WebSocket `/interview`:

| Direção | Mensagem |
|---|---|
| Cliente → servidor | `{"tipo":"start","vagaTitulo":…,"vagaDescricao":…,"estiloEntrevistador":…}` (+ opcionais `kbObjetivo`, `perguntasSugeridas`, `kbUsuario`) |
| Cliente → servidor | `{"tipo":"audio","audioBase64":…,"mimeType":…}` (um turno de fala) |
| Cliente → servidor | `{"tipo":"end"}` |
| Servidor → cliente | `{"tipo":"pergunta","textoUsuario":str\|null,"textoAssistente":str,"audioBase64":str,"mimeType":"audio/mpeg"}` |
| Servidor → cliente | `{"tipo":"erro","mensagem":str}` (a conexão continua aberta) |
| Servidor → cliente | `{"tipo":"encerrado"}` (e fecha) |

!!! warning "Os campos de KB do `start` não são enviados hoje"
    O front não envia `kbObjetivo`, `perguntasSugeridas` nem `kbUsuario` na mensagem `start`, e a API Kotlin não expõe
    o KB do Objetivo nem as perguntas sugeridas. O planejador gera e persiste, mas o entrevistador não recebe.
    Ver [backlog](../07-backlog/backlog.md).

### BFF do front (Next.js, `ensaia-web`)

| Rota | Função |
|---|---|
| `/api/auth/login`, `/register`, `/logout`, `/refresh`, `/forgot-password`, `/reset-password`, `/verify-email` | Chamam a API e gravam/limpam os cookies httpOnly de sessão |
| `/api/backend/[...path]` | Proxy autenticado para a API Kotlin: lê o cookie e injeta o `Authorization: Bearer` |
