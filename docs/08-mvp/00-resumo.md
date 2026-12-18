# 00 · Resumo: dá para lançar o MVP do Ensa.ia?

<p class="verificado">Verificado em 2026-12-15 contra ensaia-back <code>6ea7376</code> (<code>fix/reconcile-past-due-desde-vencimento</code>), ensaia-web <code>9cefe1e</code> (<code>feature/regularizar-cobranca</code>) e ensaia-ia <code>e0dcf13</code> (<code>feature/fase-3-avaliador-multiagente</code>). Ambiente descrito: HML.</p>

**Não.** Hoje não dá para cobrar R$ 49 no Pix, a entrevista é em português, não existe landing e
não há como medir o critério de validação.

A base técnica é boa e está em HML: cadastro e login, entrevista por voz funcionando de ponta a
ponta (em português), avaliador multiagente, webhook do Asaas seguro e idempotente, LGPD
(exportar e apagar), CI/CD e HTTPS. Os testes passam (305 de 306 no back, 30 de 30 no Python;
front com lint e build OK). O problema é que o código foi construído para **outro produto**:
assinatura mensal no cartão com trial, em português, com hierarquia de objetivos e competências.

## Quanto está pronto

Dos 12 passos da jornada do cliente: **0 prontos**, 6 parciais, 4 inexistentes, 1 quebrado e
1 não verificado (detalhes em `02-jornada.md`). Em horas: o que falta até ligar o anúncio é de
**cerca de 156 h prováveis** (96 h no melhor caso, 245 h no pior).

## O código diverge do MVP em quatro pontos

1. **Cobrança:** assinatura recorrente só no cartão (`ensa-ia-back/.../integration/AsaasHttpClient.kt:101-102`),
   trial de 7 dias, R$ 99,90/mês (`V5__update_plan_prices.sql`) e cota de 30 sessões por mês.
   O MVP pede R$ 49 avulso no Pix por 3 créditos.
2. **Idioma:** entrevistador, voz, transcrição e avaliador são em português
   (`ensaia-ia/app/prompts/interviewer_system.md:1`, `app/pipeline/tts.py:9,29`).
3. **Landing:** não existe; `/` redireciona para o painel e `/precos` anuncia R$ 39/mês, preço que
   o backend não cobra.
4. **Stack:** a OpenAI Realtime foi trocada por uma cascata Whisper → `gpt-5-nano` → Polly num
   serviço Python à parte; Postgres em container na EC2, não no RDS; só existe HML.

## Top 10 bloqueios

| # | Bloqueio | Tarefa | Prioridade |
|---|---|---|---|
| 1 | Não há Pix nem compra avulsa de créditos | T02, T03 | P0 |
| 2 | Entrevista e relatório em português | T07 | P0 |
| 3 | **Queda de rede ou refresh perde a sessão paga, sem relatório e sem devolver o crédito.** E o crédito sai antes de a entrevista começar: quem trava no microfone também perde (`EntrevistaLive.tsx:90,185-190`, `TentativaService.kt:112-116`, `OnboardingWizard.tsx:87`) | T05, T02 | P0 |
| 4 | A entrevista não termina sozinha e não tem limite de duração nem de custo; o token de voz é reutilizável e o `/finish` aceita qualquer transcrição (`ensaia-ia/app/main.py:134-161`, `auth.py:18-46`, `TentativaRoutes.kt:54-60`) | T08, T17 | P0 / P1 |
| 5 | Relatório genérico demais para justificar R$ 49 (sem análise por pergunta nem correção de inglês) | T09 | P0 |
| 6 | Rate limit de cadastro e login compartilhado por todos os usuários (confirmado no código): a partir do 6º cadastro ou login em 15 min, somando todo mundo, a pessoa recebe "muitas tentativas" (`RateLimitSupport.kt:29`, `AuthRoutes.kt:41`) | T10 | P0 |
| 7 | Sem produção: nenhum ambiente além de HML, sem Asaas de produção | T11, T25 | P0 |
| 8 | Sem termos, privacidade, reembolso, CNPJ no site; consentimento de voz nunca gravado; cópia diz "primeiro ensaio grátis" | T13 | P0 |
| 9 | Sem landing e sem nenhuma medição (zero Pixel, UTM ou evento de funil) | T15, T16 | P1 |
| 10 | Nunca testado no navegador do Instagram nem no Safari do iPhone, que é por onde o tráfego do anúncio vai chegar | T18, T12 | P1 |

## Prazo

Começando em 04/01/2027:

- **8 h/semana:** lançamento provável no **fim de maio de 2027** (otimista: início de abril; pessimista: meados de agosto).
- **15 h/semana:** lançamento provável no **fim de março de 2027** (otimista: fim de fevereiro; pessimista: início de maio).

Com emprego integral e filha pequena, 15 h/semana sustentadas é otimista; a linha de 8 h é a
mais realista. E a resposta do teste só fecha 30 a 60 dias depois de ligar o anúncio, porque a
2ª simulação pode acontecer até 30 dias após a compra.

O que não depende de você e pode atrasar: aprovação do Asaas em produção e do Business Manager do
Meta. **Comece essas duas esta semana.** Em `06-decisoes.md` (D8) há duas formas de encurtar o
prazo, incluindo uma pré-venda que testa a disposição de pagar enquanto você constrói.

## Arquivos

- `01-estado-atual.md`: o que existe, por área, com evidência
- `02-jornada.md`: os 12 passos e os cenários de falha
- `03-backlog.md`: tarefas com aceite, estimativa e dependências; totais e caminho crítico
- `04-roadmap.md`: fases MVP-0 a MVP-10 no formato do seu SDD
- `05-checklist-lancamento.md`: o que conferir antes de ligar o anúncio
- `06-decisoes.md`: o que só você decide (D1 a D5 e D8 bloqueiam o início)
- `PROGRESSO.md`: para outra sessão continuar

## Revisão cética (Etapa 7)

Um agente independente, que não participou da análise, releu os sete documentos contra o código.
Conferiu 20 grupos de citações como corretas e encontrou problemas que foram corrigidos aqui:

- **Números de linha errados** em `TentativaService.kt`, `Gate1Support.kt`, `BillingService.kt`,
  `auth.py`, `tts.py`, `stt.py`, `interviewer.py` e `Dockerfile` (vieram de uma leitura que
  numerou vários arquivos em sequência). O conteúdo afirmado estava certo; as linhas foram
  corrigidas.
- **Rate limit:** era "provável", agora está confirmado no código e é pior do que eu tinha
  descrito (conta até as chamadas bem-sucedidas). T10 virou P0 sem depender de verificação.
- **Refresh** mostra "Não consegui acessar o microfone", não "a conexão caiu". Registrado no T05.
- **Esquecimentos incluídos:**
  - O job de limpeza apagaria quem comprou no Pix (T02).
  - O `/finish` aceita transcrição inventada e sem limite de tamanho (T17).
  - O crédito sai antes do microfone (T02 agora debita só no início real da entrevista).
  - O encerramento pelo servidor apareceria como queda (T08).
  - O Whisper limpa os erros de inglês e não há avaliação de pronúncia (T09, V11).
  - Latência por turno (V10).
  - NFS-e e CNAE (T25).
  - Cookies do Pixel (T13).
  - Políticas de anúncio de emprego no Meta (T24).
  - A conta do anúncio (D11).
- **Estimativas e ordem:**
  - T05 subiu para 8/12/16 h.
  - T21 (concorrência no serviço de voz) subiu para P1.
  - O teste exploratório no Instagram foi para a MVP-0.
  - D8 virou decisão bloqueante.
  - Os totais e as datas foram recalculados.
- **Contradições resolvidas:**
  - Regra única de tempos para retomada, token e duração (T05).
  - Divergências renomeadas para DV1-DV7, para não colidir com as decisões D1-D11.
  - Checklist de microfone alinhado com o novo momento do débito.

Ponto em que discordei do revisor: ele achou o Meta Pixel discutível como P1. Mantive, porque o
custo é baixo dentro do T16 e sem ele o Meta não aprende nada com as compras; a Conversions API
continua P2.
