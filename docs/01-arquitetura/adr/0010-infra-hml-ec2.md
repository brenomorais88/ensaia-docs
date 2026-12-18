# ADR 0010 · HML numa EC2 `t3.micro` com Postgres em container; RDS só em PROD

- **Status:** Aceita
- **Data da decisão:** 2026-09-26 (Postgres em container); demais itens do guia da Fase 8
- **Registrada em:** 2026-10-16

## Contexto

O plano original da Fase 8 era EC2 para a API e **RDS** gerenciado para o banco. Ao configurar o RDS de verdade, o custo mínimo
(`db.t3.micro` + 20 GB) ficou em **~US$ 32 por mês**, descontando rápido do crédito promocional de US$ 100 da conta. A conta não é
elegível ao Free Tier clássico de 12 meses (confirmado em Billing → Free Tier: "0 ofertas em uso").

## Decisão

**HML** roda numa única EC2 `t3.micro` (Ubuntu, Docker), região `sa-east-1` (São Paulo) segundo o guia, com:

- **Postgres em container** na própria EC2 (rede Docker `ensaia-hml-net`), custo adicional ~zero.
- **API e serviço de voz** em containers (`docker run --restart=always`), recriados a cada deploy. O container do Postgres **nunca**
  é tocado pelo workflow de deploy.
- **Nginx + Certbot** como proxy reverso com HTTPS (renovação automática) e WebSocket para a voz.
- DNS no **Route 53** (zona `ensaia.ia.br`); o domínio foi registrado no **Registro.br** (o Route 53 não registra `.br`).
- **Em PROD (Fase 9) a decisão original permanece:** EC2 e RDS próprios, separados de HML.

Detalhes e o desenho: [Infraestrutura AWS](../aws.md).

## Alternativas consideradas

- **RDS em HML:** ~US$ 32/mês, descartado por custo.
- **ECR em vez de Docker Hub/GHCR:** exigiria IAM adicional; ver [ADR 0012](0012-imagens-no-ghcr.md).

## Consequências

Riscos aceitos conscientemente para HML:

- **Sem backup gerenciado** do banco.
- **Sem isolamento de falha:** se a EC2 cair, API, voz e banco caem juntos.
- Acoplamento ao ciclo de liga/desliga (EventBridge Scheduler), **ainda não configurado**. Sem Elastic IP, o IP público muda a cada
  parada; o guia recomenda alocar um.
- Os segredos ficam em arquivos `.env` na EC2; migração para o SSM Parameter Store está no backlog.
- Itens da Fase 8 ainda abertos: alerta de billing e start/stop agendado.

## Fontes

- `ensaia-back › specs/fase-8-guia-aws.md`, `specs/backend-spec.md` (§0.1), `specs/backend-tarefas.md`
