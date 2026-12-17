# ADR 0011 · GitFlow e Spec-Driven Development

- **Status:** Aceita
- **Data da decisão:** não registrada (prática desde o início do projeto)
- **Registrada em:** 2026-10-16

## Contexto

Projeto de fundador solo, com três repositórios e uso intenso de IA para implementar. Dois bugs críticos passaram pela suíte
automatizada e só apareceram contra APIs reais; sem critérios escritos antes, o risco de implementar a coisa errada é alto.

## Decisão

**Spec-Driven Development (SDD)** em todos os repos. Nunca implementar sem critérios de aceite escritos e confirmados:

1. Escrever os critérios (`specs/fase-N-criterios.md` ou `specs/integracao-*-criterios.md`) e **parar para revisão**.
2. Implementar referenciando as decisões confirmadas por número de seção.
3. Escrever testes que provam os critérios.
4. No back, se mudou rota HTTP, atualizar a collection do Insomnia em `insomnia/`.
5. Marcar a tarefa como concluída.

Toda fase termina com um **resultado verificável**, validado primeiro **local**, depois na nuvem. Os checkboxes dentro dos
`*-criterios.md` são o template original e **nunca** são atualizados; o estado real fica em `backend-tarefas.md` e nos
`pendencias-consolidadas.md` (agora consolidados no [backlog único](../../07-backlog/backlog.md)).

**GitFlow:** commits só em `feature/*` ou `fix/*`; um workflow abre o PR para `develop` e o merge é manual, exigindo o status check
`build-test`. Push em `develop` roda o CI, faz o deploy de HML e abre um PR `develop → main`, também de merge manual.
Ver [fluxo 8](../fluxos.md).

**Modelos:** Sonnet para segurança, billing e operações irreversíveis; Haiku para scaffolding mecânico.

## Alternativas consideradas

- **Commits direto em `main`:** sem revisão nem status check.

## Consequências

- Muita documentação em `specs/` (cerca de 40 arquivos nos três repos); o custo é o envelhecimento dos documentos de estado,
  motivo da consolidação do backlog.
- A regra "validar contra API real, não só mock" é parte do processo, não opcional.
- Em `develop` o CI faz deploy automático para HML; para PROD, o merge `develop → main` é manual.

## Fontes

- `CLAUDE.md` (raiz) e de cada repo · `.github/workflows/*.yml` · `ensaia-back › specs/backend-tarefas.md`
