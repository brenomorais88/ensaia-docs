# IA (`ensaia-ia`)

!!! info "Esqueleto"
    Esta seção ainda não foi escrita. Os fluxos e o grafo já estão em [Fluxos](../01-arquitetura/fluxos.md).

Serviço **Python 3.13 / FastAPI** que conduz a entrevista ao vivo e gera o veredito, com agentes **LangGraph**, Whisper (STT),
`gpt-5-nano` (LLM) e Amazon Polly (TTS). Dependências: `fastapi`, `uvicorn`, `langgraph`, `langchain-openai`, `langsmith`, `openai`, `boto3`.

## Já documentado

- Por que existe e por que em cascata: [ADR 0001](../01-arquitetura/adr/0001-voz-em-cascata.md) e [ADR 0002](../01-arquitetura/adr/0002-servico-python-separado.md).
- Contrato HTTP e WebSocket: [Endpoints › Serviço de voz e avaliação](../03-back/endpoints.md#servico-de-voz-e-avaliacao-python-ensaia-ia).
- Entrevista ao vivo: [fluxo 3](../01-arquitetura/fluxos.md). Grafo do avaliador: [fluxo 5](../01-arquitetura/fluxos.md).
- Competências e KBs: [ADR 0009](../01-arquitetura/adr/0009-competencias-e-kbs.md).

## A escrever

- Estrutura do código: `app/agents` (`interviewer.py`, `evaluator.py`), `app/pipeline` (`stt.py`, `tts.py`), `app/auth.py`, `app/prompts/`.
- Catálogo dos 6 pilares e dos prompts (o que cada `app/prompts/*.md` avalia).
- Modelo de custo por sessão (cascata vs Realtime) e como medir de verdade ([`PROD-03`](../07-backlog/backlog.md)).
- Observabilidade com LangSmith; como depurar um turno.
- Variáveis de ambiente (`OPENAI_API_KEY`, `VEREDITO_SERVICE_TOKEN`, `VOICE_TOKEN_SECRET`, `AWS_*`) e limites de recurso do container.

## Fontes existentes

`ensaia-ia › specs/plano-arquitetura.md`, `specs/fase-0` a `fase-3-criterios.md`, `app/prompts/*.md`, `README.md`.
