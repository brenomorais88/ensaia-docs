# Operação

!!! info "Esqueleto"
    Esta seção ainda não foi escrita. A infraestrutura já está desenhada em [Infraestrutura AWS](../01-arquitetura/aws.md) e o
    pipeline em [Fluxos › CI/CD](../01-arquitetura/fluxos.md).

## A escrever

- **Setup local** de cada serviço (front: `npm run dev`; back: `docker compose up`; ia: `uvicorn app.main:app --reload --port 8081`).
- **Variáveis de ambiente** por serviço, quais são segredos compartilhados e onde cada uma vive. Referências:
    - Back (`Env.kt`): `APP_ENV`, `APP_PORT`, `LOG_LEVEL`, `DB_*`, `JWT_SECRET`, `ASAAS_API_KEY`, `ASAAS_BASE_URL`, `ASAAS_WEBHOOK_TOKEN`,
      `RESEND_API_KEY`, `RESEND_FROM_EMAIL`, `FRONTEND_BASE_URL`, `FRONTEND_ALLOWED_ORIGINS`, `INTERNAL_JOBS_TOKEN`,
      `VOICE_SERVICE_INTERNAL_URL`, `VOICE_SERVICE_PUBLIC_WS_URL`, `VOICE_TOKEN_SECRET`, `VEREDITO_SERVICE_TOKEN`.
    - IA (`config.py`): `OPENAI_API_KEY`, `VEREDITO_SERVICE_TOKEN`, `VOICE_TOKEN_SECRET`, `AWS_ACCESS_KEY_ID`,
      `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` (padrão `us-east-1`), `ENV`, `LANGSMITH_*`.
    - Front: `BACKEND_URL` (Vercel, escopos Preview e Production).
- **Deploy e rollback** de cada serviço; como recriar um container (um `docker restart` não relê o `--env-file`).
- **Runbook:** health checks, onde ver logs, o que fazer quando o webhook do Asaas não chega (`POST /billing/reconcile`), como rodar a limpeza de contas.
- **Rotação de segredos** (hoje manual; ver [`PROD-04`](../07-backlog/backlog.md)).

## Fontes existentes

`ensaia-back › specs/fase-8-guia-aws.md` (guia de execução da Fase 8, 1083 linhas), `README.md` do back (seções Subindo local, Configuração, Logs),
`scripts/verify-local.sh`.
