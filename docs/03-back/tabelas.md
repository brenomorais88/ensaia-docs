# Tabelas do banco

<p class="verificado">Verificado em 2026-10-16 contra as 15 migrations Flyway (<code>V1</code> a <code>V15</code>) de ensaia-back <code>2ac34fc</code>. Postgres 16, <code>gen_random_uuid()</code> nativo. O estado das migrations em HML não foi conferido nesta data; a V13 consta como aplicada com base no histórico do projeto.</p>

**16 tabelas** e 3 tipos enumerados. As migrations rodam sozinhas na subida da API (Flyway). Nunca edite uma migration já
aplicada: o Flyway valida o checksum. Correções de seed viram migration nova (foi assim com a V5 e a V9).

## Diagrama ER

```mermaid
erDiagram
    direction LR
    users ||--o{ refresh_tokens : "cascade"
    users ||--o{ password_reset_tokens : "cascade"
    users ||--o{ email_verification_tokens : "cascade"
    users ||--o{ subscriptions : "cascade"
    users ||--o{ usage_quota : "cascade"
    users ||--o{ objetivos : "cascade"
    users ||--o| usuario_kb : "cascade"
    objetivos ||--o{ ensaios : "cascade"
    objetivos ||--o| objetivo_kb : "cascade"
    ensaios ||--o{ tentativas : "cascade"
    tentativas ||--o| veredito : "cascade, 1 por tentativa"
    tentativas ||--o| usage_log : "cascade, 1 por tentativa"
    users }o..o{ audit_log : "user_id sem FK"

    users {
        uuid id PK
        text email UK
        text password_hash
        text name
        text phone
        text cpf_cnpj
        timestamptz email_verified_at
        timestamptz created_at
        timestamptz consent_voice_at
    }
    subscriptions {
        uuid id PK
        uuid user_id FK
        billing_cycle billing_cycle
        subscription_status status
        timestamptz past_due_since
        int price_cents
        timestamptz trial_ends_at
    }
    usage_quota {
        uuid id PK
        uuid user_id FK
        date period_start
        int sessions_used
        int sessions_limit
    }
    objetivos {
        uuid id PK
        uuid user_id FK
        text titulo
        timestamptz archived_at
    }
    ensaios {
        uuid id PK
        uuid objetivo_id FK
        text vaga_titulo
        timestamptz archived_at
    }
    tentativas {
        uuid id PK
        uuid ensaio_id FK
        int numero
        tentativa_status status
    }
    veredito {
        uuid id PK
        uuid tentativa_id FK
        numeric nota_geral
        jsonb pontos_fortes
        jsonb pontos_fracos
    }
    usage_log {
        uuid id PK
        uuid tentativa_id FK
        int cost_usd_cents
        int veredito_cost_usd_cents
    }
    objetivo_kb {
        uuid objetivo_id PK
        text texto
        jsonb perguntas
    }
    usuario_kb {
        uuid user_id PK
        text texto
    }
    audit_log {
        uuid id PK
        uuid user_id
        text action
        jsonb metadata
    }
    asaas_webhook_events {
        text event_id PK
        text event_type
    }
    app_config {
        text key PK
        text value
    }
```

`asaas_webhook_events` e `app_config` não têm relação por FK com as demais. O diagrama mostra só as colunas principais;
os campos completos estão abaixo.

## Tipos enumerados

| Tipo | Valores |
|---|---|
| `billing_cycle` | `monthly`, `quarterly`, `annual` |
| `subscription_status` | `trialing`, `active`, `past_due`, `canceled`, `expired` |
| `tentativa_status` | `criada`, `em_andamento`, `concluida`, `abandonada` |

## Usuários e sessão

### `users` (V1)

| Coluna | Tipo | Restrições | Notas |
|---|---|---|---|
| `id` | `uuid` | PK, default `gen_random_uuid()` | |
| `email` | `text` | NOT NULL, UNIQUE | |
| `password_hash` | `text` | NOT NULL | argon2id |
| `name` | `text` | | |
| `phone` | `text` | | E.164 |
| `cpf_cnpj` | `text` | | Obrigatório para o Asaas em teoria; o checkout hospedado coleta por conta própria |
| `email_verified_at` | `timestamptz` | | |
| `created_at` | `timestamptz` | NOT NULL, default `now()` | |
| `consent_voice_at` | `timestamptz` | | Consentimento LGPD de voz. Só é lido, **nunca escrito** |

Todas as tabelas filhas de `users` têm `ON DELETE CASCADE`: o hard delete de `DELETE /me` remove o usuário e tudo que é dele numa só operação.

### `refresh_tokens` (V1, V4)

| Coluna | Tipo | Restrições | Notas |
|---|---|---|---|
| `id` | `uuid` | PK | |
| `user_id` | `uuid` | NOT NULL, FK → `users` cascade | Índice |
| `token_hash` | `text` | NOT NULL, **UNIQUE** | Hash SHA-256; o valor cru nunca é guardado |
| `expires_at` | `timestamptz` | NOT NULL | |
| `revoked_at` | `timestamptz` | | |
| `revoked_reason` | `text` | | V4: `rotated`, `logout`, `reuse_detected_mass_revoke`, `password_reset` |
| `created_at` | `timestamptz` | NOT NULL | |

### `password_reset_tokens` e `email_verification_tokens` (V1)

Mesma forma nas duas:

| Coluna | Tipo | Restrições | Notas |
|---|---|---|---|
| `id` | `uuid` | PK | |
| `user_id` | `uuid` | NOT NULL, FK → `users` cascade | Índice |
| `token_hash` | `text` | NOT NULL, **UNIQUE** | |
| `expires_at` | `timestamptz` | NOT NULL | 30 min (senha) · 24 h (e-mail) |
| `used_at` | `timestamptz` | | Uso único |
| `created_at` | `timestamptz` | NOT NULL | |

## Assinatura e cota

### `subscriptions` (V1)

| Coluna | Tipo | Restrições | Notas |
|---|---|---|---|
| `id` | `uuid` | PK | |
| `user_id` | `uuid` | NOT NULL, FK → `users` cascade | Índice. **Sem UNIQUE**: um usuário pode ter várias linhas ao longo do tempo |
| `asaas_customer_id` | `text` | | |
| `asaas_subscription_id` | `text` | | Índice (o webhook localiza a linha por aqui) |
| `billing_cycle` | `billing_cycle` | NOT NULL | |
| `status` | `subscription_status` | NOT NULL | |
| `past_due_since` | `timestamptz` | | Base da carência (Gate 3) |
| `price_cents` | `int` | | Snapshot do preço na contratação |
| `trial_ends_at` | `timestamptz` | | |
| `current_period_start` / `current_period_end` | `timestamptz` | | **Nunca escritos** |
| `created_at` / `updated_at` | `timestamptz` | NOT NULL | |

### `usage_quota` (V1)

| Coluna | Tipo | Restrições | Notas |
|---|---|---|---|
| `id` | `uuid` | PK | |
| `user_id` | `uuid` | NOT NULL, FK → `users` cascade | |
| `period_start` / `period_end` | `date` | NOT NULL | Mês calendário UTC |
| `sessions_used` | `int` | NOT NULL, default 0 | Incremento atômico condicionado a `< sessions_limit` |
| `sessions_limit` | `int` | NOT NULL | Snapshot de `app_config` na criação do período |
| `created_at` | `timestamptz` | NOT NULL | |

Restrição: `UNIQUE (user_id, period_start)`. A linha é criada sob demanda na primeira Tentativa do mês.

### `asaas_webhook_events` (V6)

| Coluna | Tipo | Restrições | Notas |
|---|---|---|---|
| `event_id` | `text` | PK | Id do evento do Asaas. Inserção com `ON CONFLICT DO NOTHING` deduplica reenvios |
| `event_type` | `text` | NOT NULL | |
| `asaas_subscription_id` | `text` | | Índice |
| `received_at` | `timestamptz` | NOT NULL | |

## Domínio do produto

### `objetivos` (V1)

| Coluna | Tipo | Restrições | Notas |
|---|---|---|---|
| `id` | `uuid` | PK | |
| `user_id` | `uuid` | NOT NULL, FK → `users` cascade | Índice. **Única coluna de posse** do domínio |
| `titulo` | `text` | NOT NULL | |
| `descricao` | `text` | | |
| `created_at` | `timestamptz` | NOT NULL | |
| `archived_at` | `timestamptz` | | Soft delete (Gate 2) |

### `ensaios` (V1)

| Coluna | Tipo | Restrições | Notas |
|---|---|---|---|
| `id` | `uuid` | PK | |
| `objetivo_id` | `uuid` | NOT NULL, FK → `objetivos` cascade | Índice |
| `vaga_titulo` | `text` | NOT NULL | |
| `vaga_descricao` | `text` | | |
| `estilo_entrevistador` | `text` | | É do Ensaio, não da Tentativa |
| `created_at` | `timestamptz` | NOT NULL | |
| `archived_at` | `timestamptz` | | |

### `tentativas` (V1)

| Coluna | Tipo | Restrições | Notas |
|---|---|---|---|
| `id` | `uuid` | PK | |
| `ensaio_id` | `uuid` | NOT NULL, FK → `ensaios` cascade | Índice |
| `numero` | `int` | NOT NULL | Sequencial por Ensaio |
| `status` | `tentativa_status` | NOT NULL, default `criada` | |
| `script_usado` | `jsonb` | | **Nunca escrito** |
| `started_at` / `ended_at` | `timestamptz` | | |
| `created_at` | `timestamptz` | NOT NULL | |

Restrição: `UNIQUE (ensaio_id, numero)`. Não tem `archived_at`.

### `veredito` (V1, V14)

| Coluna | Tipo | Restrições | Notas |
|---|---|---|---|
| `id` | `uuid` | PK | |
| `tentativa_id` | `uuid` | NOT NULL, **UNIQUE**, FK → `tentativas` cascade | 1 veredito por Tentativa |
| `nota_geral` | `numeric` | | |
| `pontos_fortes` / `pontos_fracos` | `jsonb` | | |
| `feedback_texto` | `text` | | |
| `generated_at` | `timestamptz` | NOT NULL | |
| `nota_escuta_resposta` | `numeric` | | V14 |
| `nota_clareza` | `numeric` | | V14 |
| `nota_exemplos_concretos` | `numeric` | | V14 |
| `nota_fechamento` | `numeric` | | V14 |
| `nota_estrutura_resposta` | `numeric` | | V14 |
| `nota_concisao` | `numeric` | | V14 |

As seis colunas de V14 são `NULL` nos vereditos anteriores a ela (não há como recalcular).

### `objetivo_kb` e `usuario_kb` (V15)

| Tabela | Colunas | Notas |
|---|---|---|
| `objetivo_kb` | `objetivo_id` `uuid` **PK**, FK → `objetivos` cascade · `texto` `text` NOT NULL · `perguntas` `jsonb` NOT NULL default `'[]'` · `perguntas_sugeridas` `text` · `updated_at` `timestamptz` NOT NULL | 1 por Objetivo. `perguntas`: `[{pergunta, respostaResumo, qualidade}]` (+ `tentativaNumero`). Sem duplicatas garantidas em código no `ensaia-ia`, não por constraint |
| `usuario_kb` | `user_id` `uuid` **PK**, FK → `users` cascade · `texto` `text` NOT NULL · `updated_at` `timestamptz` NOT NULL | 1 por usuário. Só comportamento/soft skills |

Reescritos por completo a cada Tentativa concluída, na mesma transação do veredito.

## Custo, auditoria e configuração

### `usage_log` (V1, V10)

| Coluna | Tipo | Restrições | Notas |
|---|---|---|---|
| `id` | `uuid` | PK | |
| `tentativa_id` | `uuid` | NOT NULL, **UNIQUE** (V10), FK → `tentativas` cascade | |
| `duration_ms` | `int` | | |
| `input_tokens` / `output_tokens` / `cached_tokens` | `int` | | Da sessão de voz |
| `cost_usd_cents` / `cost_brl_cents` | `int` | | Custo da sessão de voz |
| `veredito_cost_usd_cents` / `veredito_cost_brl_cents` | `int` | NOT NULL (V10) | Custo da geração do veredito |
| `raw_usage_events` | `jsonb` | | Eventos crus para reprocessar custo |
| `created_at` | `timestamptz` | NOT NULL | |

### `audit_log` (V1)

| Coluna | Tipo | Restrições | Notas |
|---|---|---|---|
| `id` | `uuid` | PK | |
| `user_id` | `uuid` | índice, **sem FK de propósito** | Sobrevive ao hard delete (LGPD) |
| `action` | `text` | NOT NULL, índice | `account.deleted`, `account.deleted_unpaid_expired`, `subscription.canceled`, `billing_cycle.changed` |
| `metadata` | `jsonb` | | Snapshot (e-mail, ids, de/para) |
| `created_at` | `timestamptz` | NOT NULL | |

### `app_config` (V1, seeds V2, V3, V5, V8, V9, V11, V12)

Chave/valor lido pelo código; nada disso fica hardcoded.

| Coluna | Tipo | Notas |
|---|---|---|
| `key` | `text` PK | |
| `value` | `text` NOT NULL | |
| `description` | `text` | |
| `updated_at` | `timestamptz` NOT NULL | |

| Chave | Valor semeado | Significado | Situação |
|---|---|---|---|
| `sessions_limit_per_month` | `30` | Gate 1: Tentativas por usuário por mês | **Provisório**, não validado contra custo real |
| `payment_grace_period_days` | `1` | Gate 3: carência após `PAYMENT_OVERDUE` | |
| `price_cents_monthly` | `9990` | R$ 99,90 | Confirmado (V5) |
| `price_cents_quarterly` | `9990` | Mesmo valor do mensal, sem desconto | **Placeholder**: preço não decidido |
| `price_cents_annual` | `9990` | Mesmo valor do mensal, sem desconto | **Placeholder**: preço não decidido |
| `checkout_expiration_minutes` | `60` | Validade do link do Asaas Checkout | |
| `usd_brl_exchange_rate` | `5.30` | Câmbio do cálculo de custo | Manual, checado em 2026-08-25 |
| `unpaid_account_cleanup_days` | `7` | Idade para apagar conta nunca paga | |

!!! warning "Preços trimestral e anual"
    A V3 semeou valores com desconto (R$ 262,00 e R$ 932,00); a V5 os substituiu pelo preço mensal, sem decisão
    comercial. Hoje a cadência trimestral/anual cobra o valor mensal por ciclo, o que não é uma proposta coerente.
    Ver [backlog](../07-backlog/backlog.md).

## Histórico de migrations

| Versão | Arquivo | O que faz |
|---|---|---|
| V1 | `initial_schema` | 3 enums e 13 tabelas base |
| V2 | `seed_app_config` | Cota (30) e carência (1) |
| V3 | `seed_plan_prices` | Preços placeholder |
| V4 | `refresh_token_revocation_reason` | `refresh_tokens.revoked_reason` |
| V5 | `update_plan_prices` | Mensal R$ 99,90; trimestral e anual = mensal |
| V6 | `create_asaas_webhook_events` | Dedupe de webhook |
| V7 | `create_pending_registrations` | Fluxo assíncrono de cadastro (**removido na V13**) |
| V8 | `seed_checkout_expiration` | `checkout_expiration_minutes` |
| V9 | `annotate_sessions_limit_provisional` | Marca a cota como provisória |
| V10 | `usage_log_veredito_cost` | `UNIQUE(tentativa_id)` + colunas de custo do veredito |
| V11 | `seed_usd_brl_exchange_rate` | Câmbio |
| V12 | `seed_unpaid_account_cleanup_days` | Idade da limpeza |
| V13 | `drop_pending_registrations` | Remove `pending_registrations` e seu enum |
| V14 | `veredito_competencias` | 6 colunas de pilar em `veredito` |
| V15 | `knowledge_bases` | `objetivo_kb`, `usuario_kb` |
