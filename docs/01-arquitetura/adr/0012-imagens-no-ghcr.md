# ADR 0012 · Imagens Docker no GHCR

- **Status:** Aceita, parcialmente aplicada (`ensaia-ia` migrado; `ensaia-back` pendente)
- **Data da decisão:** 2026-09-27
- **Registrada em:** 2026-10-16

## Contexto

O plano gratuito do Docker Hub permite **um** repositório privado, e o `ensaia-back` já o ocupa (`ensaia-backend`). Hospedar o
`ensaia-ia` como segundo repositório privado exigiria o Docker Pro (~US$ 9 por mês).

## Decisão

Publicar as imagens no **GitHub Container Registry** (`ghcr.io`), que não tem limite de repositórios privados nem custo de
armazenamento e tráfego em contas pessoais.

- `ensaia-ia`: migrado em 2026-09-27. O CI publica com `secrets.GITHUB_TOKEN` (`permissions: packages: write`) e a EC2 faz
  `docker login` e `pull` com o mesmo token, sem PAT extra.
- `ensaia-back`: **continua no Docker Hub** (`DOCKERHUB_USERNAME`/`DOCKERHUB_TOKEN`). A migração foi pedida, mas adiada.

## Alternativas consideradas

- **Docker Pro:** custo desnecessário.
- **Amazon ECR:** exigiria IAM adicional na EC2.

## Consequências

- Dois registries em uso até a migração do back. O padrão já está provado no `ensaia-ia`: `registry: ghcr.io`,
  `username: ${{ github.actor }}`, `password: ${{ secrets.GITHUB_TOKEN }}`, e depois remover os secrets do Docker Hub.
- Ver o item no [backlog](../../07-backlog/backlog.md).

## Fontes

- `ensaia-ia › .github/workflows/develop-deploy.yml` · `ensaia-back › .github/workflows/develop-deploy.yml`
