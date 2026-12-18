# Decisões de arquitetura (ADRs)

Cada ADR registra **uma** decisão já tomada: o contexto, o que foi escolhido, o que ficou de fora e o que isso custa.
Servem para não reabrir discussão sem motivo novo. Para mudar uma decisão, crie um ADR novo que **substitui** o antigo e
marque o antigo como *Substituída por ADR-NNNN*.

Estes 12 foram registrados retroativamente em 2026-10-16, a partir de `CLAUDE.md`, dos `specs/` e do código. Quando a data
original da decisão não está nos documentos, o ADR diz isso.

| ADR | Decisão | Status |
|---|---|---|
| [0001](0001-voz-em-cascata.md) | Voz em cascata (Whisper → LLM → Polly), turno a turno, em vez da OpenAI Realtime | Aceita |
| [0002](0002-servico-python-separado.md) | Serviço Python separado, com LangGraph e LangSmith | Aceita |
| [0003](0003-token-de-voz-efemero.md) | Token de voz efêmero (HMAC) emitido pelo Kotlin; o front fala direto com o Python | Aceita |
| [0004](0004-asaas-em-vez-de-stripe.md) | Asaas em vez de Stripe | Aceita |
| [0005](0005-asaas-checkout-hospedado.md) | Assinatura pelo Asaas Checkout (página hospedada) | Aceita |
| [0006](0006-cadastro-sincrono.md) | Cadastro síncrono; trial em chamada separada | Aceita (substitui um desenho anterior) |
| [0007](0007-auth-propria-no-kotlin.md) | Autenticação própria no Kotlin; front trata o token como opaco | Aceita |
| [0008](0008-config-no-banco.md) | Valores de negócio em `app_config`, nunca no código | Aceita |
| [0009](0009-competencias-e-kbs.md) | Seis competências por agentes especialistas e KBs auto-retroalimentados | Aceita |
| [0010](0010-infra-hml-ec2.md) | HML numa EC2 `t3.micro` com Postgres em container; RDS só em PROD | Aceita |
| [0011](0011-gitflow-e-sdd.md) | GitFlow e Spec-Driven Development | Aceita |
| [0012](0012-imagens-no-ghcr.md) | Imagens Docker no GHCR (migração do back pendente) | Aceita, parcialmente aplicada |

Use o [template](template.md) para novos registros.
