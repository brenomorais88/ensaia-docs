# Runbook de HML

<p class="verificado">Conferido em 2026-12-18 (Etapa 7 do <a href="../../08-mvp/07-plano-hml/">plano de HML</a>).</p>

O que existe para operar o HML sem entrar na EC2 por SSH. Os detalhes de cada rota e consulta
estão em `ensaia-back › ops/README.md` (repo privado). Nenhum segredo fica aqui.

## Quando o HML está ligado

A EC2 liga às 8h e desliga à 0h (horário de Brasília), de segunda a sexta, por dois
agendamentos do EventBridge Scheduler (`ensaia-hml-start` e `ensaia-hml-stop`). No fim de
semana fica desligada; para testar, ligue pelo console da EC2. Isso explica a EC2 "parada"
vista em 17/12: era o agendamento, não uma falha.

## Está no ar?

- `https://api-hml.ensaia.ia.br/health` e `https://voz-hml.ensaia.ia.br/health`.
- **Monitor externo:** o workflow `Monitor HML` deste repositório chama as duas a cada 15 min
  no horário em que a EC2 fica ligada. Duas falhas seguidas abrem uma issue com o rótulo
  `alerta-hml` (o GitHub manda e-mail); quando volta, a issue é fechada com um comentário.

## Logs

No console da AWS: **CloudWatch › Logs Insights**, grupos `/ensaia/hml/api` e `/ensaia/hml/voz`
(7 dias). Para os erros recentes:

```
fields @timestamp, @message
| filter @message like /ERROR|WARN|Falha|falhou/
| sort @timestamp desc
| limit 50
```

Para uma sessão, filtre pelo id da Tentativa. Os logs não têm e-mail completo, CPF, telefone,
token, transcrição nem fala do entrevistador (há teste para isso nos dois serviços). O banco
continua no `docker logs ensaia-hml-db`.

Os passos do entrevistador e do avaliador também ficam no **LangSmith** (projeto `ensaia-ia`),
com o id da Tentativa em `metadata.tentativa_id`. Esses traces têm a transcrição; a retenção do plano gratuito é de 14 dias.

## E-mails para o dono do produto

Para o endereço em `app_config.relatorio_diario_email` (vazio desliga tudo):

- **Resumo diário**, logo depois das 8h: funil dos últimos 7 e 30 dias (coorte de cadastro,
  sem contas internas) e custo médio por sessão, com a projeção de 30 sessões no mês contra o
  preço do plano.
- **Avisos na hora:** assinatura nova, pagamento recebido ou renovado, pagamento atrasado,
  cancelamento (pela pessoa ou no Asaas) e relatório que falhou. Só primeiro nome e plano.

## Custo por sessão

O serviço de voz mede cada conexão (segundos de áudio no Whisper, caracteres no Polly, tokens do
entrevistador) e manda ao back no fim. O back soma por Tentativa e calcula o custo com os preços
em `app_config` (`preco_*`), junto com o custo do relatório. Trocar de modelo é trocar o preço
no `app_config`, sem deploy.

## Backup

Todo dia útil às 23h30, um `pg_dump` compactado do banco de HML fica 7 dias na EC2 e vai para um
bucket S3 privado que apaga sozinho depois de 14 dias. O teste de restore carrega o backup mais
recente num Postgres temporário, separado do banco de HML; o primeiro passou em 18/12/2026.

## Problemas comuns

| Sintoma | O que fazer |
|---|---|
| Alerta `alerta-hml` aberto fora do horário | Conferir se alguém desligou a EC2 à mão; o monitor não roda à noite nem no fim de semana |
| Pessoa diz que a sessão foi descontada sem entrevista | Rota interna de resumo do usuário; se for o caso, a de devolver a sessão (uma vez só, auditada) |
| Sessão parada em andamento | O job de expiração roda a cada 5 min; a consulta `sessoes-presas.sql` mostra as que passaram |
| Webhook do Asaas não chegou | `POST /billing/reconcile` pelo próprio app (a tela de assinatura chama) |
