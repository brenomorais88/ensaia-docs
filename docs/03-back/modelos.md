# Modelos do backend

<p class="verificado">Verificado em 2026-10-16 contra ensaia-back <code>2ac34fc</code> (<code>feature/reconciliacao-cobranca</code>): <code>domain/Models.kt</code>, <code>domain/EnsaiaDomain.kt</code>, <code>http/dto/*.kt</code>, <code>service/TokenPair.kt</code> e <code>http/ApiError.kt</code>.</p>

Há dois níveis de modelo no Kotlin:

- **Modelos de domínio** (`br.com.ensaia.domain`): `data class` imutáveis que espelham uma linha do Postgres. Usam
  `UUID`, `Instant`, `BigDecimal`. Nunca saem pela API como estão.
- **DTOs** (`br.com.ensaia.http.dto`): `@Serializable`, o que entra e sai em JSON. Ids e datas viram `String`,
  notas viram `Double`.

A conversão fica nas funções `toResponse()` dentro de `http/routes/*.kt`. Tabelas e colunas estão em [Tabelas](tabelas.md);
rotas em [Endpoints](endpoints.md).

## Modelos de domínio

### Usuários e sessão

**`User`** → tabela `users`

| Campo | Tipo | Notas |
|---|---|---|
| `id` | `UUID` | |
| `email` | `String` | Único, normalizado em minúsculas |
| `passwordHash` | `String` | argon2id. Nunca sai em DTO nem no export |
| `name` | `String?` | |
| `phone` | `String?` | E.164 (`+5511999999999`) |
| `cpfCnpj` | `String?` | Validação de formato (11 ou 14 dígitos, não todos iguais), sem dígito verificador |
| `emailVerifiedAt` | `Instant?` | `null` = não verificado |
| `createdAt` | `Instant` | |
| `consentVoiceAt` | `Instant?` | Consentimento LGPD de captura de voz. **Nenhum código escreve nele hoje** |

**`RefreshToken`** → `refresh_tokens`: `id`, `userId`, `tokenHash` (SHA-256), `expiresAt`, `revokedAt?`, `revokedReason?`, `createdAt`.

`RevokedReason` (constantes de `revokedReason`):

| Valor | Significado |
|---|---|
| `rotated` | Trocado por um token novo no `/auth/refresh`. Reapresentá-lo revoga **todas** as sessões |
| `logout` | Revogado por logout. Reapresentá-lo não é suspeito |
| `reuse_detected_mass_revoke` | Revogado em massa após detecção de reuso |
| `password_reset` | Revogado pela redefinição de senha |

**`PasswordResetToken`** → `password_reset_tokens` e **`EmailVerificationToken`** → `email_verification_tokens`: ambos com
`id`, `userId`, `tokenHash`, `expiresAt`, `usedAt?` (uso único), `createdAt`. Validade: 30 min (senha) e 24 h (e-mail).

**`TokenPair`** (serviço, não persistido): `accessToken`, `refreshToken`, `accessTokenExpiresInSeconds`.

### Assinatura e cota

**`Subscription`** → `subscriptions`

| Campo | Tipo | Notas |
|---|---|---|
| `id`, `userId` | `UUID` | |
| `asaasCustomerId`, `asaasSubscriptionId` | `String?` | Ids no Asaas. Não saem no export |
| `billingCycle` | `String` | `monthly`, `quarterly`, `annual` (espelha o enum do Postgres) |
| `status` | `String` | Ver `SubscriptionStatus` |
| `pastDueSince` | `Instant?` | Início do atraso; base da carência (Gate 3) |
| `priceCents` | `Int?` | Snapshot do preço na contratação |
| `trialEndsAt` | `Instant?` | |
| `currentPeriodStart`, `currentPeriodEnd` | `Instant?` | **Nunca escritos** (dívida aceita) |
| `createdAt`, `updatedAt` | `Instant` | |

`SubscriptionStatus`: `trialing`, `active`, `past_due`, `canceled`, `expired` (este último nunca é escrito).

**`UsageQuota`** → `usage_quota`: `id`, `userId`, `periodStart`, `periodEnd` (`LocalDate`; mês calendário UTC),
`sessionsUsed`, `sessionsLimit` (snapshot de `app_config` na criação do período), `createdAt`.

### Domínio do produto

**`Objetivo`** → `objetivos`: `id`, `userId`, `titulo`, `descricao?`, `createdAt`, `archivedAt?`.

**`Ensaio`** → `ensaios`: `id`, `objetivoId`, `vagaTitulo`, `vagaDescricao?`, `estiloEntrevistador?`, `createdAt`, `archivedAt?`.

**`EnsaioWithParentArchived`**: `ensaio` + `objetivoArchivedAt?`. Base do Gate 2 com cascata.

**`Tentativa`** → `tentativas`

| Campo | Tipo | Notas |
|---|---|---|
| `id`, `ensaioId` | `UUID` | |
| `numero` | `Int` | Sequencial dentro do Ensaio |
| `status` | `String` | Ver `TentativaStatus` |
| `scriptUsado` | `String?` | `jsonb`. **Nunca escrito** (restou do desenho da Realtime API) |
| `startedAt`, `endedAt` | `Instant?` | |
| `createdAt` | `Instant` | Tentativa não tem `archived_at` próprio |

`TentativaStatus`: `criada` → `em_andamento` (ao emitir o voice-token) → `concluida` (no `/finish`). `abandonada` existe no enum mas nenhum código a escreve.

**`Veredito`** → `veredito`

| Campo | Tipo | Notas |
|---|---|---|
| `id`, `tentativaId` | `UUID` | `tentativa_id` é único (1 veredito por Tentativa) |
| `notaGeral` | `BigDecimal?` | Média dos 6 pilares |
| `pontosFortes`, `pontosFracos` | `String?` | JSON em texto (`jsonb`) |
| `feedbackTexto` | `String?` | |
| `notaEscutaResposta`, `notaClareza`, `notaExemplosConcretos`, `notaFechamento`, `notaEstruturaResposta`, `notaConcisao` | `BigDecimal?` | `null` em vereditos anteriores à V14 |
| `generatedAt` | `Instant` | |

**`ObjetivoKb`** → `objetivo_kb`: `objetivoId`, `texto`, `perguntas` (`jsonb` em texto), `perguntasSugeridas?`, `updatedAt`.
`perguntas` é `[{pergunta, respostaResumo, qualidade, tentativaNumero}]`.

**`UsuarioKb`** → `usuario_kb`: `userId`, `texto`, `updatedAt`.

KBs são **reescritos por completo** a cada Tentativa concluída, nunca acrescentados.

### Custo e auditoria

**`UsageLog`** → `usage_log` (1 por Tentativa)

| Campo | Tipo | Notas |
|---|---|---|
| `id`, `tentativaId` | `UUID` | `tentativa_id` único |
| `durationMs` | `Int?` | |
| `inputTokens`, `outputTokens`, `cachedTokens` | `Int?` | Da sessão de voz (via `usageEvents`) |
| `costUsdCents`, `costBrlCents` | `Int` | Custo da **sessão de voz** |
| `veredictoCostUsdCents`, `veredictoCostBrlCents` | `Int` | Custo da **geração do veredito**. As duas fontes nunca se misturam |
| `rawUsageEvents` | `String` | `jsonb` cru, para reprocessar custo |
| `createdAt` | `Instant` | |

Conversão USD → BRL com `app_config.usd_brl_exchange_rate` (manual).

**`AuditLogEntry`** → `audit_log`: `id`, `userId?` (**sem FK**, sobrevive ao hard delete), `action`, `metadata?` (`jsonb`), `createdAt`.
Ações escritas hoje: `account.deleted`, `account.deleted_unpaid_expired`, `subscription.canceled` e `billing_cycle.changed`.

### Agregação de competências

**`CompetenciasMedia`**: `notaGeral?` e as 6 notas de pilar (`BigDecimal?`), mais `historico: List<HistoricoCompetencia>`.
**`HistoricoCompetencia`**: `tentativaId`, `generatedAt`, `notaGeral?` e as 6 notas. Calculados por `AVG()` em SQL sobre as Tentativas cruas.

## DTOs

### Autenticação e perfil

| DTO | Campos |
|---|---|
| `RegisterRequest` | `email`, `password`, `name`, `phone?` |
| `LoginRequest` | `email`, `password` |
| `TokenPairResponse` | `accessToken`, `refreshToken`, `accessTokenExpiresInSeconds` |
| `RefreshRequest` · `LogoutRequest` | `refreshToken` |
| `VerifyEmailRequest` | `token` |
| `ForgotPasswordRequest` | `email` |
| `ResetPasswordRequest` | `token`, `newPassword` |
| `SimpleMessageResponse` | `message` |
| `PatchMeRequest` | `name?`, `phone?`, `cpfCnpj?` (sem `email`) |
| `MeResponse` | `id`, `email`, `name?`, `phone?`, `cpfCnpj?`, `emailVerifiedAt?`, `createdAt`, `subscription?: SubscriptionSummary`, `subscriptionRequiresAction` (default `false`) |
| `SubscriptionSummary` | `status`, `billingCycle`, `trialEndsAt?`, `trialDaysRemaining?`, `currentPeriodEnd?` |

### Billing

| DTO | Campos |
|---|---|
| `SubscribeRequest` · `ChangeCadenceRequest` | `billingCycle` |
| `SubscribeCheckoutResponse` | `checkoutUrl` |
| `SubscriptionResponse` | `id`, `status`, `billingCycle`, `priceCents?`, `trialEndsAt?`, `pastDueSince?`, `currentPeriodStart?`, `currentPeriodEnd?`, `createdAt`, `updatedAt` |
| `ReconcileResponse` | `subscription: SubscriptionResponse`, `subscriptionRequiresAction`, `invoiceUrl?` |
| `AsaasWebhookPayload` | `id`, `event`, `payment?`, `subscription?`, `checkout?` (os três últimos como `JsonObject` cru; só se extrai id da assinatura, `externalReference` e id do cliente) |

### Domínio

| DTO | Campos |
|---|---|
| `CreateObjetivoRequest` | `titulo`, `descricao?` |
| `PatchObjetivoRequest` | `titulo?`, `descricao?` |
| `ObjetivoResponse` | `id`, `titulo`, `descricao?`, `createdAt`, `archivedAt?` |
| `CreateEnsaioRequest` | `vagaTitulo`, `vagaDescricao?`, `estiloEntrevistador?` |
| `PatchEnsaioRequest` | `vagaTitulo?`, `vagaDescricao?`, `estiloEntrevistador?` |
| `EnsaioResponse` | `id`, `objetivoId`, `vagaTitulo`, `vagaDescricao?`, `estiloEntrevistador?`, `createdAt`, `archivedAt?` (não expõe o `archived_at` do pai) |
| `TentativaResponse` | `id`, `ensaioId`, `numero`, `status`, `startedAt?`, `endedAt?`, `createdAt` |
| `VoiceTokenResponse` | `token`, `wsUrl` |
| `FinishTentativaRequest` | `transcript` (JSON livre), `durationMs`, `usageEvents` (array JSON no formato nativo da OpenAI Realtime, hoje sempre `[]`) |
| `VereditoResponse` | `id`, `tentativaId`, `notaGeral`, `pontosFortes`, `pontosFracos` (JSON), `feedbackTexto`, 6 notas de pilar (`Double?`), `generatedAt` |
| `CompetenciasResponse` | `notaGeral?`, 6 notas de pilar, `historico: HistoricoCompetenciaResponse[]` |
| `HistoricoCompetenciaResponse` | `tentativaId`, `generatedAt`, `notaGeral?`, 6 notas de pilar |
| `MeCompetenciasResponse` | Igual a `CompetenciasResponse` + `usuarioKbTexto?` |
| `CleanupUnpaidAccountsResponse` | `deletedCount` |

### Export LGPD (`GET /me/export`)

```text
MeExportResponse
├── profile: ExportProfile          (id, email, name?, phone?, cpfCnpj?, emailVerifiedAt?, createdAt, consentVoiceAt?)
├── subscription?: ExportSubscription   (sem ids do Asaas)
├── objetivos: ExportObjetivo[]     (+ objetivoKb?)
│   └── ensaios: ExportEnsaio[]
│       └── tentativas: ExportTentativa[]
│           ├── veredito?: ExportVeredito   (notaGeral?, pontosFortes, pontosFracos, feedbackTexto?, generatedAt)
│           └── usageLog?: ExportUsageLog   (tokens, custos em USD e BRL de voz e de veredito)
├── auditLog: ExportAuditLogEntry[] (action, metadata?, createdAt)
└── usuarioKb?: String
```

O export **não** inclui `password_hash` nem os tokens de sessão/redefinição/verificação, e as notas por pilar não
aparecem em `ExportVeredito` (só a nota geral).

### Erro

| Tipo | Campos |
|---|---|
| `ApiErrorResponse` | `error: ApiErrorBody` |
| `ApiErrorBody` | `code`, `message`, `requestId?` |
| `HealthResponse` | `status`, `env`, `version`, `checks: Map<String, CheckResult>` |
| `CheckResult` | `status`, `latencyMs?`, `detail?` |

## Do outro lado: o front

O front tem seus próprios tipos (`ensaia-web › src/lib/domain/`). Existem **quatro formatos de "me"** coexistindo
(`MeServerSnapshot`, `MeResponse`, `MeSnapshot` inline e `Usuario` do `AuthProvider`); é uma observação registrada, sem ação
necessária. O backend tem um `MeResponse` só.
