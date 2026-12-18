# ADR 0006 · Cadastro síncrono; trial em chamada separada

- **Status:** Aceita (substitui o desenho assíncrono da migração do Checkout)
- **Data da decisão:** 2026-08-27 (emenda 2 do `backend-spec.md`)
- **Registrada em:** 2026-10-16

## Contexto

Em 2026-08-25, o [ADR 0005](0005-asaas-checkout-hospedado.md) tornou o cadastro **assíncrono**: `/auth/register` gravava uma
linha em `pending_registrations` e o usuário só passava a existir quando o webhook `CHECKOUT_PAID` chegava. Dois dias depois o
desenho foi revertido. O raciocínio detalhado está na auditoria do repositório do back; o efeito do desenho antigo era que o
usuário não existia, não tinha sessão e não podia verificar o e-mail até pagar.

## Decisão

- `POST /auth/register` **cria o usuário na hora**, sem falar com o Asaas, e devolve a sessão (o mesmo par de tokens do login).
  Dispara o e-mail de verificação já no cadastro. O usuário nasce **sem** linha em `subscriptions`.
- O trial de **7 dias** é concedido por um endpoint dedicado e autenticado, `POST /billing/subscribe-trial`, chamado em seguida.
  Só aceita quem nunca teve nenhuma assinatura (`409 TRIAL_NOT_ELIGIBLE` caso contrário).
- `POST /billing/subscribe` permanece **sem trial**, para recontratação.
- O `AsaasWebhookService` passou a distinguir três formatos de `externalReference` durante a transição; o legado foi removido
  junto com a tabela `pending_registrations` (migration V13, PR #7).
- Para não deixar contas nunca pagas acumulando, existe o job `POST /internal/cleanup-unpaid-accounts`.

## Alternativas consideradas

- **Manter o cadastro assíncrono:** o usuário não existe até pagar.
- **Reusar `/billing/subscribe` para o trial:** conflitava com a regra "sem trial" já fechada naquele endpoint.

## Consequências

- Existe um estado novo no produto: **usuário autenticado sem assinatura**. `GET /me` devolve `subscriptionRequiresAction`
  para o front redirecionar à seleção de plano.
- Contas abandonadas passam a existir; o job de limpeza as apaga após 7 dias (`unpaid_account_cleanup_days`), mas o **agendamento
  automático ainda não está configurado** (EventBridge, [backlog](../../07-backlog/backlog.md)).
- Janela de corrida (TOCTOU) no período de transição foi tratada com `SAVEPOINT` e não existe mais com o branch legado removido.

## Fontes

- `ensaia-back › specs/integracao-usuario-sincrono-auditoria.md`, `specs/integracao-usuario-sincrono-criterios.md`
