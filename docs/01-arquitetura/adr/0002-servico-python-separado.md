# ADR 0002 · Serviço Python separado, com LangGraph e LangSmith

- **Status:** Aceita
- **Data da decisão:** não registrada (anterior à implementação do `ensaia-ia`)
- **Registrada em:** 2026-10-16

## Contexto

A entrevista ao vivo e a avaliação precisam de orquestração de agentes de LLM, de áudio e de integração com SDKs de IA, cujo
ecossistema é mais maduro em Python. O backend de negócio já estava em Kotlin, com auth, billing e LGPD testados.

## Decisão

Um serviço **Python 3.13 / FastAPI** em repositório próprio (`ensaia-ia`), com:

- **Dois agentes** orquestrados por **LangGraph**: o *entrevistador* (conduz a conversa) e o *avaliador* (gera o veredito).
- **LangSmith** para observabilidade (tier gratuito, ~5 mil traces/mês).
- O avaliador substituiu a chamada direta à OpenAI que o Kotlin fazia. O Kotlin só troca **quem implementa** a interface
  `VereditoLlmClient`: hoje existe apenas `PythonVereditoLlmClient`, e `OpenAiVereditoLlmClient`, `OPENAI_API_KEY` e
  `VEREDITO_PROVIDER` foram removidos.
- O serviço roda como container **na mesma EC2 de HML**, na rede `ensaia-hml-net`, com `--memory=256m --cpus=0.5`
  para não disputar recurso com a API e o Postgres.

## Alternativas consideradas

- **Tudo em Kotlin:** perderia o ecossistema de agentes e de SDKs de IA.
- **Instância própria para o serviço de voz:** deixada para quando existir PROD.
- **Fine-tuning dos agentes:** fora de escopo; o pipeline foi desenhado para suportar depois sem mudança estrutural.

## Consequências

- Um serviço a mais para operar, deployar e monitorar, e uma segunda linguagem no projeto.
- O contrato Kotlin ↔ Python (`POST /veredito`) precisa ser mantido nos dois repos. Cada lado o testa isoladamente; a validação
  ponta a ponta contra as APIs reais foi feita à mão em HML (lição do projeto: testar só com mock não basta).
- O prompt do avaliador começou como cópia literal do prompt do Kotlin e divergiu por design com os 6 pilares ([ADR 0009](0009-competencias-e-kbs.md)).
- Os prompts vivem em `app/prompts/*.md`, versionados e revisáveis por diff, nunca como string solta no código.

## Fontes

- `ensaia-ia › specs/plano-arquitetura.md`, `CLAUDE.md`
- `ensaia-back › src/main/kotlin/…/integration/PythonVereditoLlmClient.kt`
