# ADR 0005 · Assinatura pelo Asaas Checkout (página hospedada)

- **Status:** Aceita
- **Data da decisão:** 2026-08-25 (emenda ao `backend-spec.md`)
- **Registrada em:** 2026-10-16

## Contexto

O desenho original tokenizava o cartão no front e criava cliente e assinatura de forma síncrona dentro de `/auth/register`. Na
prática isso se mostrou **impossível**: o token de cartão do Asaas só pode ser gerado depois que o cliente Asaas existe, e o
cliente só nascia dentro do próprio `/auth/register` (dependência circular).

## Decisão

Usar o **Asaas Checkout**, uma página hospedada pelo Asaas. O backend cria o checkout e devolve uma `checkoutUrl`; o usuário
informa o cartão na página do Asaas, que redireciona de volta. O número do cartão **nunca passa pelo nosso servidor**.

- O vínculo entre checkout e usuário vai no `externalReference`: `subscribe-trial:<userId>:<cadência>` ou
  `subscribe:<userId>:<cadência>`, lido de volta no webhook `CHECKOUT_PAID`.
- Meio de pagamento restrito a cartão de crédito (`billingTypes: ["CREDIT_CARD"]`).
- O link expira em `checkout_expiration_minutes` (60, em `app_config`).

## Alternativas consideradas

- **Tokenização no front:** impossível pela dependência circular acima.
- **Pix/boleto:** fora do escopo atual ([ADR 0004](0004-asaas-em-vez-de-stripe.md)).

## Consequências

- O Asaas exige `successUrl`, `cancelUrl` e `expiredUrl` em **HTTPS**. Em desenvolvimento local, use um `FRONTEND_BASE_URL`
  HTTPS mesmo que fictício (ex.: `https://app.ensaia.test`); com `http://localhost:3000` o Asaas recusa e a API responde
  `502 PAYMENT_PROVIDER_UNAVAILABLE`.
- Não há CPF/CNPJ obrigatório no backend; o Asaas coleta o que precisar na própria página.
- O README do back ainda registra que os nomes de campo do payload de checkout precisam de confirmação ao vivo.
- A mesma emenda introduziu `pending_registrations`, depois removida ([ADR 0006](0006-cadastro-sincrono.md)).

## Fontes

- `ensaia-back › specs/asaas-checkout-migracao-criterios.md`, `specs/backend-spec.md` (emenda de 2026-08-25)
