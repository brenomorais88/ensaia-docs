# ADR 0004 · Asaas em vez de Stripe

- **Status:** Aceita
- **Data da decisão:** não registrada
- **Registrada em:** 2026-10-16

## Contexto

O produto cobra assinatura recorrente de brasileiros, e a empresa é brasileira. O Stripe não oferece **Pix** para empresa
brasileira, e Pix é o meio de pagamento mais comum no país.

## Decisão

Usar o **Asaas** como gateway: cliente, assinatura recorrente, checkout hospedado e webhooks. O Asaas cuida da cobrança
recorrente; o backend apenas reage aos eventos e reconcilia quando o webhook se perde ([fluxo 6](../fluxos.md)).

## Alternativas consideradas

- **Stripe:** sem Pix para empresa brasileira.

## Consequências

- **Observação:** o checkout foi fechado com `billingTypes: ["CREDIT_CARD"]` ([ADR 0005](0005-asaas-checkout-hospedado.md)),
  então hoje o motivo original (Pix) **não está sendo usado**. Se Pix/boleto entrar, falta o handler de `PAYMENT_RECEIVED`.
- O webhook do Asaas **não usa HMAC**: é um token fixo, cadastrado nos dois lados, enviado no header `asaas-access-token` e comparado
  em tempo constante.
- Entrega **at-least-once**: o backend deduplica por `event.id` (`asaas_webhook_events`) e responde sempre `200`, pois o Asaas
  pausa a fila após 15 respostas não-2xx seguidas.
- O estado local depende de webhook. Quando um se perde, o usuário fica preso; a reconciliação sob demanda mitiga.
- Dívidas aceitas: eventos fora de ordem, `PAYMENT_RECEIVED` sem handler, cancelamento otimista.
- Há dependência de um sandbox: o formato de `GET /v3/subscriptions/:id/payments` ainda não foi validado contra o Asaas real.

## Fontes

- `CLAUDE.md` (raiz) · `ensaia-back › specs/fase-3-criterios.md`, `specs/integracao-reconciliacao-cobranca-criterios.md`
