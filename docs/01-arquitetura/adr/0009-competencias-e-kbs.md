# ADR 0009 · Seis competências por agentes especialistas e KBs auto-retroalimentados

- **Status:** Aceita
- **Data da decisão:** 2026-09-28 (plano formal da feature; fases A e B concluídas e deployadas em HML)
- **Registrada em:** 2026-10-16

## Contexto

A tela `/competencias` era a última do front 100% mockada. Além de dar notas por competência, o produto precisa **aprender** com
o histórico do aluno. Acumular transcrição crua no prompt piora custo e qualidade.

## Decisão

**Competências.** O veredito ganha seis notas de pilar, agnósticas de vaga, cada uma pontuada por um agente especialista próprio no
`ensaia-ia`: *escuta e resposta*, *clareza*, *exemplos concretos*, *fechamento*, *estrutura da resposta* e *concisão*. A
`nota_geral` é a média dos seis ([fluxo 5](../fluxos.md)).

**KBs auto-retroalimentados.** Dois textos reescritos a cada Tentativa concluída:

- `objetivo_kb`, um por Objetivo, com o histórico **estruturado** de perguntas já feitas (`pergunta`, `respostaResumo`,
  `qualidade`) e as `perguntas_sugeridas` pelo planejador.
- `usuario_kb`, um por usuário, só comportamental/soft skills.

Um agente **planejador** decide o que perguntar na próxima entrevista do mesmo Objetivo.

**Regras que não devem ser reabertas:**

1. Agregação sempre por **pool direto das Tentativas cruas** (`AVG()` em SQL), nunca média de médias, nos três níveis (Ensaio,
   Objetivo, global).
2. O histórico de perguntas mora **só** no `objetivo_kb`, nunca no do usuário.
3. KBs são **reescritos por completo**, nunca acrescentados.
4. O gráfico de tendência usa as últimas 10 Tentativas, um ponto por Tentativa.

## Alternativas consideradas

- **Acumular a transcrição crua no prompt:** custo e ruído crescentes.
- **Média das médias por nível:** distorce quando os níveis têm quantidades diferentes de Tentativas.

## Consequências

- O `/finish` ficou mais lento: o grafo roda 10 nós de LLM antes de responder, dentro da mesma transação do veredito. A diretriz
  original era análise **assíncrona** pós-sessão; a implementação atual é síncrona.
- Vereditos anteriores à V14 não têm as seis notas (não há como recalcular).
- **O ciclo ainda não fecha:** o front não envia `kbObjetivo`, `perguntasSugeridas` nem `kbUsuario` na mensagem `start` e a API não
  expõe as perguntas sugeridas, então o entrevistador não usa o que o planejador gera ([backlog](../../07-backlog/backlog.md)).
- Custo: todos os nós usam `gpt-5-nano` hoje; o modelo por nó é configurável (`NODE_MODELS`).
- Os KBs entram no export LGPD e são removidos por cascata no hard delete.

## Fontes

- `ensaia-ia › specs/fase-3-criterios.md` · `ensaia-back › specs/integracao-competencias-criterios.md`
- `ensaia-web › specs/integracao-competencias-frontend-criterios.md`
