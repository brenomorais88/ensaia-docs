# Runbook de PROD

<p class="verificado">Conferido em 2026-12-25, no primeiro dia de produção.</p>

Como operar a produção sem SSH. Nenhum segredo, IP ou id de conta fica aqui.

## O que está no ar

| Serviço | Endereço | Onde roda |
| --- | --- | --- |
| Site (Next.js) | `https://ensaia.ia.br` | Vercel, projeto `ensaia-web`, ambiente Production |
| API (Kotlin) | `https://api.ensaia.ia.br` | EC2 t3.small em sa-east-1, container `ensaia-api` |
| Voz (Python) | `https://voz.ensaia.ia.br` | Mesma EC2, container `ensaia-ia` |
| Banco | só na rede Docker | Mesma EC2, container `ensaia-db` (Postgres 16) |

A EC2 não tem a porta 22 aberta: só 80 e 443. O Nginx bloqueia `/internal/` nos dois domínios e
`/veredito` na voz para quem vem de fora.

## Deploy

1. Merge na `main` do repositório (sempre com **Create a merge commit**).
2. O workflow `Main → Deploy PROD` testa, publica a imagem `prod-<sha>` e entra na AWS pelo papel
   do GitHub (OIDC, sem chave fixa).
3. O deploy roda `deploy.sh` na EC2 pelo SSM. O token do registro vai pelo Parameter Store
   (`/ensaia/ci/*`); se ele já tiver expirado, o script usa a imagem que já está na máquina.
4. Conferir: `/health` da API (com `env: prod` e o banco ok) e da voz.

Rollback: rodar o workflow de novo a partir do commit anterior da `main`.

## Segredos

Ficam no Parameter Store em `/ensaia/prod/*` (os sensíveis como `SecureString`). O script
`render-env.sh` da EC2 monta os arquivos `.env` dos containers a partir deles, com permissão 600.
Para trocar um segredo: atualizar o parâmetro e refazer o deploy do serviço. Nunca copiar o valor
para docs, issues ou chats.

## Preços

Ficam no banco (`app_config`, chaves `price_cents_*`). O back lê a cada pedido, sem reiniciar.

## Backup

- Todo dia às 6h30 UTC, `backup-db.sh` faz `pg_dump` e manda para o bucket de backup de PROD
  (pasta `diario/`), com bloqueio contra apagar por 14 dias e expiração em 30.
- **Restauração testada em 25/12/2026:** um backup novo foi restaurado num Postgres temporário na
  própria EC2, e as contagens de usuários, assinaturas, tentativas e migrations bateram com a
  produção. O container temporário e o arquivo foram apagados depois.

## Observabilidade

- **Logs:** CloudWatch, grupos `/ensaia/prod/api` e `/ensaia/prod/voz`, por 30 dias.
- **Alarmes por e-mail** (tópico SNS `ensaia-prod-alertas`):
    - erro (`ERROR`) e resposta 5xx na API;
    - erro na voz;
    - CPU acima de 80%;
    - disco acima de 80%;
    - certificado HTTPS com menos de 15 dias.
- **Recuperação automática:** a EC2 é recuperada se falhar a verificação do sistema e reiniciada se
  falhar a da instância.
- **Métricas do servidor:** a cada 15 min, o cron `ensaia-metricas` manda o disco usado e os dias
  até o certificado vencer (namespace `Ensaia/Prod`).
- **E-mails do produto:** avisos de pagamento, estorno, contestação, cancelamento e relatório que
  falhou, e o resumo diário de funil e custo. O destino fica em `app_config`
  (`relatorio_diario_email`).
- **Conta AWS:** CloudTrail em todas as regiões, GuardDuty e orçamento mensal com aviso por e-mail.
- **OpenAI:** projeto `ensaia-prod` com limite mensal e bloqueio.

## Pagamentos (Asaas)

- O webhook de PROD aponta para `https://api.ensaia.ia.br/billing/webhook`, com token e fila
  sequencial.
- O estorno é feito no painel do Asaas e pede token por SMS. Ele sai do **saldo da conta**, e a
  taxa da cobrança original não volta. Manter uma reserva de saldo para os estornos dos 7 dias.

## Quando algo dá errado

| Sintoma | Primeiro passo |
| --- | --- |
| Alarme de erro na API | Logs Insights em `/ensaia/prod/api`, filtro `level = "ERROR"` |
| Webhook não chegou | Fila do webhook no painel do Asaas; depois `POST /billing/reconcile` pela conta da pessoa |
| Site fora | Status da Vercel e último deploy de Production |
| EC2 fora | Console da EC2: verificações de status; a recuperação automática deve agir sozinha |
