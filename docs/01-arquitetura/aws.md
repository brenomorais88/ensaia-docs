# Infraestrutura AWS

<p class="verificado">Verificado em 2026-10-16 a partir de <code>ensaia-back › specs/fase-8-guia-aws.md</code>, dos workflows de deploy dos dois repos e do histórico do projeto. <strong>Não foi conferido no console da AWS.</strong> Itens marcados "confirmar" vêm do guia (que recomendava, não que registrava a execução). Diagramas com os <a href="https://aws.amazon.com/architecture/icons/">AWS Architecture Icons</a> (pacote de 2026-07-31).</p>

Só existe o ambiente de **HML**. PROD (Fase 9) não foi iniciado. A decisão que desenhou este ambiente está no
[ADR 0010](adr/0010-infra-hml-ec2.md).

## HML hoje

[![Arquitetura AWS do ambiente de HML](../assets/diagramas/aws-hml.svg){ .diagrama }](../assets/diagramas/aws-hml.svg)

<small>Clique na imagem para abrir em tamanho real.</small>

### Legenda das setas

| # | De → Para | Como |
|---|---|---|
| 1 | Aluno → Front (Vercel) | HTTPS em `hml.ensaia.ia.br` (ou `ensaia.ia.br`) |
| 2 | Front (servidor na Vercel) → Nginx → API | HTTPS em `api-hml.ensaia.ia.br`; proxy `/api/backend` com `Authorization: Bearer` |
| 3 | Aluno → Nginx → serviço de voz | `wss://voz-hml.ensaia.ia.br/interview?token=…` (token de voz HMAC) |
| 4 | Nginx → `ensaia-api` | `proxy_pass` para `:8080` |
| 5 | Nginx → `ensaia-ia` | `proxy_pass` para `:8081`, com `Upgrade`/`Connection` para o WebSocket |
| 6 | `ensaia-api` → Postgres | Rede Docker `ensaia-hml-net`; a porta 5432 não é exposta no security group |
| 7 | `ensaia-api` → `ensaia-ia` | `POST /veredito` pela rede Docker, com o token de serviço |
| 8 | `ensaia-ia` → Amazon Polly | SDK (`boto3`), chaves do usuário IAM `ensaia-ia-voz-service` |
| 9 | `ensaia-ia` → OpenAI | Whisper e `gpt-5-nano` |
| 10 | `ensaia-ia` → LangSmith | Traces (tracejado: opcional) |
| 11 | `ensaia-api` ↔ Asaas (e Resend) | A API chama o Asaas e o Resend; o Asaas chama de volta o webhook `POST /billing/webhook` |
| 12 | GitHub Actions → EC2 | SSH (porta 22): `docker pull`, `docker run` e health check |
| 13 | EC2 ← registries | `docker pull` do GHCR (`ensaia-ia`) e do Docker Hub (`ensaia-back`) |
| 14 | Registro.br → Route 53 | Delegação de nameservers da zona `ensaia.ia.br` (tracejado) |

A linha tracejada entre o IAM e o Polly indica a permissão: o usuário IAM só pode `polly:SynthesizeSpeech`.

### Inventário

| Recurso | Nome / valor | Detalhe | Fonte |
|---|---|---|---|
| Conta AWS | Paid Plan | Sem Free Tier clássico (Billing mostrou "0 ofertas em uso"); crédito promocional de US$ 100 | Guia, etapa 1 |
| Região | `sa-east-1` (São Paulo) | O guia a **recomendava** e assumia; confirmar no console | Guia |
| EC2 | `ensaia-hml-ec2` | `t3.micro`, Ubuntu 24.04, Docker; ~US$ 0,0104/h (~US$ 7,50/mês ligada o mês todo) | Guia, etapa 3 |
| Disco | EBS gp3 20 GiB | ~US$ 1,60/mês | Guia |
| Security group | `ensaia-hml-ec2-sg` | Entrada: 22, 80 e 443. A **22 está aberta a `0.0.0.0/0`** para os runners do GitHub Actions | `backend-tarefas.md` |
| Key pair | `ensaia-hml-key` | Acesso SSH | Guia |
| IP público | Elastic IP `ensaia-hml-eip` | Recomendado no guia porque o IP muda a cada parada da instância; confirmar | Guia, etapa 5 |
| DNS | Route 53, zona `ensaia.ia.br` | ~US$ 0,50/mês. Registros: `api-hml` e `voz-hml` apontam para a EC2; `hml` e o domínio raiz apontam para a Vercel | Guia, etapa 2; `ensaia-web › specs/pendencias-consolidadas.md` |
| Domínio | `ensaia.ia.br` no Registro.br | O Route 53 não registra `.br`; só hospeda a zona | Guia |
| HTTPS | Nginx + Certbot no host | `api-hml` e `voz-hml`; renovação automática (o certificado da voz expira em 2026-12-27 e renova sozinho) | Histórico |
| Container API | `ensaia-api` | `:8080`, `--restart=always`, `--env-file /home/ubuntu/ensaia/.env.hml` | `develop-deploy.yml` (back) |
| Container IA | `ensaia-ia` | `:8081`, `--restart=always`, `--memory=256m --cpus=0.5`, `--env-file …/.env-ia.hml` | `develop-deploy.yml` (ia) |
| Container banco | `ensaia-hml-db` | Postgres 16; criado uma vez, **nunca tocado pelo deploy** | Guia, etapa 4 |
| Rede Docker | `ensaia-hml-net` | Compartilhada pelos três containers | Guias de deploy |
| Polly | Voz `Camila` (pt-BR), engine Standard | Chamado pelo `ensaia-ia` | `fase-2-criterios.md` (ia) |
| IAM | Usuário `ensaia-ia-voz-service` | Política restrita a `polly:SynthesizeSpeech`; chave de acesso guardada no `.env-ia.hml` | Histórico (2026-09-28) |
| Front | Vercel | `hml.ensaia.ia.br` (Preview, `develop`, sem proteção de deployment nesse domínio); `ensaia.ia.br` (Production, `main`) | `ensaia-web › specs/pendencias-consolidadas.md` |

!!! note "Região do Polly"
    O `config.py` do `ensaia-ia` usa `AWS_REGION` com padrão `us-east-1`. A região realmente configurada na EC2 não foi conferida.
    Se for diferente de `sa-east-1`, o tráfego do Polly sai da região da EC2 (sem problema funcional, só latência e a legenda do diagrama).

### Pontos de atenção

- **SSH aberto ao mundo** (porta 22 em `0.0.0.0/0`), troca consciente para o GitHub Actions conseguir fazer deploy. A proteção é só a chave.
- **Segredos em arquivos `.env`** na EC2 ([`PROD-04`](../07-backlog/backlog.md)). `docker restart` não recarrega o `--env-file`.
- **Ponto único de falha:** API, voz e banco numa instância só, **sem backup gerenciado** ([`PROD-05`](../07-backlog/backlog.md)).
- O `ensaia-ia` roda com 256 MB / 0,5 CPU; o uso real ainda não foi medido com `docker stats` sob carga.

## Planejado (ainda não existe)

[![Arquitetura AWS planejada: melhorias de HML e PROD](../assets/diagramas/aws-planejado.svg){ .diagrama }](../assets/diagramas/aws-planejado.svg)

| # | O que | Por quê | Backlog |
|---|---|---|---|
| 1 | EventBridge Scheduler liga e desliga a EC2 de HML (`ensaia-hml-start`/`stop`) | Economia de custo; exige Elastic IP para o DNS não quebrar | [`PROD-09`](../07-backlog/backlog.md) |
| 2 | EventBridge chama `POST /internal/cleanup-unpaid-accounts` todo dia | Apagar contas nunca pagas | [`PROD-06`](../07-backlog/backlog.md) |
| 3 | Segredos no SSM Parameter Store (`SecureString`), lidos no `docker run` | Tirar chaves de arquivos `.env`; evitar o bug do `--env-file` desatualizado | [`PROD-04`](../07-backlog/backlog.md) |
| 4 | Instance profile do IAM na EC2 (`ssm:GetParameters`) | Dispensa chaves de acesso estáticas para ler segredos | [`PROD-04`](../07-backlog/backlog.md) |
| 5 | Route 53 com registros de PROD (domínios a definir) | Ambiente separado | [`PROD-01`](../07-backlog/backlog.md) |
| 6 | RDS PostgreSQL em sub-rede privada, separado da EC2 da API | Backup e isolamento de falha em PROD | [`PROD-01`](../07-backlog/backlog.md) |
| n/d | AWS Budgets com alerta de US$ 5 (`ensaia-billing-alert`) | Evitar surpresa de custo | [`PROD-07`](../07-backlog/backlog.md) |

## Como regenerar os diagramas

Os SVGs são gerados por script, com os ícones oficiais embutidos. Para alterar o desenho, edite as coordenadas no script e rode:

```bash
python3 tools/gerar-diagramas-aws.py
```

Os ícones ficam em `docs/assets/aws/` e **não devem ser modificados** (termos em
[aws.amazon.com/architecture/icons](https://aws.amazon.com/architecture/icons/)). Eles são atualizados trimestralmente pela AWS
(janeiro, abril e julho); para trocar de versão, baixe o pacote novo e substitua os arquivos mantendo os nomes.
Para um desenho editável à mão, o [draw.io](https://www.drawio.com/) já traz essa biblioteca de ícones.
