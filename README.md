# ensaia-docs

Documentação técnica do **Ensa.ia** (treino de entrevistas por voz com IA, em português do Brasil).
Cobre os três serviços (front, back e IA), a arquitetura, o design system e o backlog.

Tudo é Markdown em `docs/` e vira um site com [MkDocs Material](https://squidfunk.github.io/mkdocs-material/)
(gratuito e open source). Os diagramas são Mermaid (renderizam no GitHub e no site) e SVG.

## Ver o site localmente

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdocs serve
```

Abra `http://127.0.0.1:8000`. Para gerar o site estático: `mkdocs build` (saída em `site/`, ignorada pelo git).

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `docs/00-visao/` | Produto, público, glossário |
| `docs/01-arquitetura/` | Visão geral, fluxos (Mermaid), infraestrutura AWS, ADRs |
| `docs/02-front/` | Next.js: rotas, auth/proxy, mock vs real |
| `docs/03-back/` | Kotlin/Ktor: **endpoints**, **modelos**, **tabelas** |
| `docs/04-ia/` | Python: pipeline de voz, agentes LangGraph, prompts, custo |
| `docs/05-design-system/` | Marca, cores, tipografia, componentes |
| `docs/06-operacao/` | Setup, deploy, runbook, variáveis de ambiente |
| `docs/07-backlog/` | Backlog único (pendências e dívida técnica) |
| `docs/08-mvp/` | Auditoria do MVP (dez/2026): estado, jornada, backlog priorizado, roadmap, checklist, decisões |
| `tools/` | Scripts que geram artefatos da doc (diagramas AWS) |

Regras de manutenção em [`docs/convencoes.md`](docs/convencoes.md).

## Repositórios documentados

| Pasta local | Repositório GitHub |
|---|---|
| `ensa-ia-front` | `brenomorais88/ensaia-web` |
| `ensa-ia-back` | `brenomorais88/ensaia-back` |
| `ensaia-ia` | `brenomorais88/ensaia-ia` |
