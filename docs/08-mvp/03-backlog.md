# 03 · Backlog priorizado

<p class="verificado">Verificado em 2026-12-15 contra ensaia-back <code>6ea7376</code> (<code>fix/reconcile-past-due-desde-vencimento</code>), ensaia-web <code>9cefe1e</code> (<code>feature/regularizar-cobranca</code>) e ensaia-ia <code>e0dcf13</code> (<code>feature/fase-3-avaliador-multiagente</code>). Ambiente descrito: HML.</p>

Prioridades: **P0** sem isso não posso cobrar · **P1** sem isso não posso ligar o anúncio ·
**P2** primeira semana com clientes · **CORTAR** não ajuda a validar.

Estimativa em horas suas com Claude Code, já incluindo escrever os critérios (SDD), revisar,
testar e abrir o PR: **otimista / provável / pessimista**. Confiança: alta, média ou baixa.
Caminhos relativos a `Ensaia/`.

---

## P0 · Sem isso não posso cobrar

### T01 · Fechar as decisões de produto (não é código)
- **Problema:** Seis escolhas bloqueiam o desenho de tudo que vem depois (`06-decisoes.md`, D1 a D5 e D8, a pré-venda, que pode mudar a ordem do roadmap).
- **Aceite:** D1 a D5 e D8 respondidas por escrito em `06-decisoes.md`; as demais (D6, D7, D9 a D11) até a fase MVP-7.
- **Arquivos:** `docs/mvp/06-decisoes.md`
- **Estimativa:** 1 / 2 / 3 h · confiança alta · **depende de:** nada
- **Se lançar sem isso:** você implementa o que o código já assume (assinatura no cartão, em português), ou seja, outro produto.

### T02 · Back: pacote de 3 créditos pago no Pix
- **Problema:** O código só vende assinatura recorrente no cartão (`ensa-ia-back/src/main/kotlin/br/com/ensaia/integration/AsaasHttpClient.kt:101-102`) e controla uso por cota mensal (`service/Gate1Support.kt:22-39`).
- **Aceite:**
  1. `POST /billing/pacote/checkout` cria um Asaas Checkout com `billingTypes: ["PIX"]`, `chargeTypes: ["DETACHED"]`, valor e quantidade de créditos lidos de `app_config` (R$ 49 e 3), e devolve a URL.
  2. Tabela de compras (`credit_purchases`) com valor, status, ids do Asaas e e-mail no momento da compra; `user_id` com `on delete set null`, para a venda sobreviver à exclusão da conta.
  3. Tabela de movimentos (`credit_ledger`): +3 na compra, −1 na criação da sessão, +1 na devolução, com unicidade por compra e por sessão (idempotência).
  4. Webhook de pagamento confirmado credita uma única vez, mesmo com evento duplicado, fora de ordem ou com os dois eventos (`CHECKOUT_PAID` e `PAYMENT_RECEIVED`) chegando.
  5. O crédito é debitado **quando a entrevista começa de fato** (emissão do primeiro token de voz), não na criação da sessão, na mesma transação que muda o status para `em_andamento`; sem saldo responde 402 com código próprio (`NO_CREDITS`); duas emissões simultâneas com saldo 1 geram exatamente uma sessão iniciada. Assim, quem trava no microfone não perde crédito.
  6. `GET /me` devolve `creditosDisponiveis`.
  7. Teste ao vivo no sandbox do Asaas: pagar o Pix de teste e ver o crédito cair. Registrar o payload real dos eventos (o `CHECKOUT_PAID` real já surpreendeu antes com `customer: null`).
  8. Rotas e gates de assinatura ficam desligados para o MVP, sem apagar código.
  9. O job de limpeza de contas (`repository/UserRepository.kt:102-110`) passa a considerar compras de crédito, ou fica explicitamente proibido de ser agendado; hoje ele apagaria quem pagou no Pix.
- **Arquivos:** nova migration `V16__creditos.sql`; `service/BillingService.kt`; `repository/UserRepository.kt`; `service/AsaasWebhookService.kt`; `http/routes/BillingRoutes.kt`; `service/TentativaService.kt:49-93`; `service/Gate1Support.kt`; `service/MeService.kt`; `integration/AsaasHttpClient.kt`; testes novos; `insomnia/`.
- **Estimativa:** 10 / 16 / 24 h · confiança média · **depende de:** T01
- **Riscos:** formato real dos eventos de checkout Pix; Asaas exigir CPF do pagador no checkout (o checkout hospedado coleta).
- **Se lançar sem isso:** não há como cobrar R$ 49 no Pix.

### T03 · Front: comprar, ver saldo, comprar de novo
- **Problema:** `/selecionar-plano` chama `subscribe-trial` com cartão (`ensa-ia-front/src/app/(billing)/selecionar-plano/SelecionarPlanoClient.tsx:41`); não existe saldo nem recompra.
- **Aceite:** depois do cadastro, a pessoa vê "3 simulações por R$ 49, Pix"; o botão abre o checkout; `/checkout/sucesso` faz polling até o saldo aparecer e, se passar de 45 s, mostra "pagamento em processamento, avisaremos por e-mail" com contato de suporte; saldo visível no painel; saldo zero leva para comprar; telas de assinatura (trocar cadência, cancelar) escondidas.
- **Arquivos:** `src/app/(billing)/*`, `src/app/(app)/layout.tsx`, `src/app/(app)/painel/*`, `src/app/(app)/perfil/GerenciarAssinaturaActions.tsx`, `src/lib/http/meServer.ts`.
- **Estimativa:** 5 / 8 / 12 h · confiança média · **depende de:** T02
- **Se lançar sem isso:** a pessoa paga e não vê o que comprou, nem consegue comprar de novo.

### T05 · Não perder a sessão paga (queda, refresh, falha no relatório)
- **Problema:** a transcrição vive só na memória da aba (`src/app/(session)/entrevista/[tentativaId]/EntrevistaLive.tsx:90`); recarregar devolve 409 no `voice-token` porque a sessão já está `em_andamento` (`service/TentativaService.kt:112-116`); falha no `/finish` oferece "Recarregar", que apaga tudo (`EntrevistaLive.tsx:121-124,377`). Resultado: crédito pago perdido, sem relatório.
- **Aceite:**
  1. Cada turno é salvo no `localStorage` com a id da sessão.
  2. O back emite um token novo para uma sessão `em_andamento` do próprio dono enquanto ela estiver dentro da duração máxima (25 min desde o início, ver T08) mais 5 min de tolerância. Regra única de tempos para T05, T08 e T17: cada conexão usa um token novo de uso único, válido só para o handshake (pode cair de 15 para 2 min); a sessão tem teto de 25 min de relógio; a retomada só vale dentro desse teto + 5 min.
  3. O serviço de voz aceita retomar com os turnos anteriores na mensagem `start` e continua de onde parou.
  4. Falha no relatório mostra "Tentar de novo", que reenvia a transcrição salva; recarregar a página também consegue finalizar.
  5. Se a pessoa não quiser continuar, "Encerrar e gerar relatório" funciona com a transcrição parcial (mínimo de 2 respostas; abaixo disso, o crédito é devolvido). Observação: para o critério de validação, só conta como "terminou" a sessão com 4 respostas ou mais (D10).
  6a. A tela de erro distingue "microfone bloqueado" de "não foi possível retomar" (hoje o 409 do token aparece como erro de microfone, `EntrevistaLive.tsx:170,192-195`).
  6. Erros do serviço de voz chegam ao usuário como mensagem amigável, sem o texto interno da exceção (`ensaia-ia/app/main.py:132,161`).
  7. Teste manual: derrubar o Wi-Fi no meio, voltar, continuar e receber relatório.
- **Arquivos:** `EntrevistaLive.tsx`, `src/lib/actions.ts`, `service/TentativaService.kt`, `repository/TentativaRepository.kt`, `ensaia-ia/app/main.py`, `ensaia-ia/app/agents/interviewer.py`.
- **Estimativa:** 8 / 12 / 16 h · confiança média · **depende de:** nada para começar; precisa ser revisado quando T08 e T17 chegarem (retomar a posição no roteiro, token de uso único)
- **Se lançar sem isso:** com celular em rede móvel, parte das pessoas perde a sessão paga. Com 5 compradores, uma perda já derruba o critério "4 terminarem a 1ª".

### T07 · Entrevista em inglês, com senioridade
- **Problema:** todo o pipeline é pt-BR (`ensaia-ia/app/prompts/interviewer_system.md:1`, `app/pipeline/tts.py:9,29`, `app/prompts/evaluator_system.md:1`, `app/prompts/pilar_*.md`), e o Whisper não recebe idioma (`app/pipeline/stt.py:30`).
- **Aceite:** entrevistador fala inglês como recrutador de empresa estrangeira, ajustado à senioridade; STT com `language="en"`; voz em inglês (D5); se a pessoa responder em português, o entrevistador pede em inglês para repetir em inglês; avaliador avalia a entrevista em inglês e escreve o relatório em português; campo "senioridade" (júnior, pleno, sênior, liderança) no formulário e no Ensaio; aviso antes de começar: "a entrevista é em inglês".
- **Arquivos:** `ensaia-ia/app/prompts/*.md`, `app/agents/interviewer.py`, `app/pipeline/stt.py`, `app/pipeline/tts.py`, `app/agents/evaluator.py`; migration de `ensaios.senioridade`; `Step2ColarVaga.tsx`; `src/lib/actions.ts`.
- **Estimativa:** 6 / 10 / 16 h · confiança média · **depende de:** T01
- **Se lançar sem isso:** o anúncio promete inglês e o produto entrevista em português.

### T08 · Roteiro, encerramento e duração máxima
- **Problema:** a entrevista não termina sozinha; o loop é infinito (`ensaia-ia/app/main.py:134-161`).
- **Aceite:** o entrevistador segue um roteiro de 6 a 8 perguntas (abertura, experiência, 2 ou 3 comportamentais, 1 da vaga, "do you have any questions for us?") e encerra com uma despedida; o servidor encerra a conexão ao fim do roteiro, ao atingir 25 min ou 20 turnos, enviando `encerrado`; o front mostra "pergunta X de N" e gera o relatório sem exibir "A conexão caiu" quando quem fecha a conexão é o servidor (hoje o `onclose` trataria isso como queda, `EntrevistaLive.tsx:110-113,185-190`).
- **Arquivos:** `ensaia-ia/app/prompts/interviewer_system.md`, `app/agents/interviewer.py`, `app/main.py`, `EntrevistaLive.tsx`.
- **Estimativa:** 4 / 6 / 10 h · confiança média · **depende de:** T07
- **Se lançar sem isso:** sessões sem fim (custo aberto) e uma experiência que não parece entrevista.

### T09 · Relatório que vale R$ 49
- **Problema:** hoje é nota, parágrafo e listas genéricas (`ensaia-ia/app/prompts/evaluator_system.md`). A página de preços promete o que não existe (`src/app/(marketing)/precos/planos.ts:58`).
- **Aceite:** para cada pergunta: a pergunta, resumo da resposta, nota, o que faltou e uma versão melhorada em inglês; seção "Seu inglês" com 3 a 5 erros reais da transcrição e a correção; top 3 prioridades para a próxima simulação; tudo citando trechos do que a pessoa disse. Persistido (coluna `jsonb` nova em `veredito`) e mostrado na página de relatório. Teste de contrato com o Kotlin.
- **Arquivos:** `ensaia-ia/app/agents/evaluator.py`, `app/prompts/*`, `app/main.py`; `integration/PythonVereditoLlmClient.kt`; `service/VereditoService.kt`; migration; `src/app/(session)/relatorio/[tentativaId]/page.tsx`.
- **Estimativa:** 8 / 12 / 18 h · confiança baixa (qualidade pede iteração) · **depende de:** T07
- **Riscos:** o Whisper tende a corrigir gramática e apagar hesitações na transcrição, o que esconde justamente os erros de inglês. Testar o parâmetro `prompt` do Whisper pedindo transcrição literal e, se não bastar, avaliar `gpt-4o-transcribe`. Não há avaliação de pronúncia (o pipeline é só texto): não prometer isso. O `gpt-5-nano` pode não ser bom o bastante para corrigir inglês; testar um modelo maior só no avaliador (custo por relatório ainda baixo). O avaliador pode passar de 60 s (timeout em `ensa-ia-back/src/main/kotlin/br/com/ensaia/Application.kt:73-83`). Medir e, se preciso, subir o timeout ou gerar o relatório de forma assíncrona.
- **Se lançar sem isso:** a pessoa termina a 1ª sessão, acha o retorno raso e não volta para a 2ª.

### T10 · Rate limit por pessoa, não global
- **Problema:** o IP usado é o do proxy, não o do usuário (`ensa-ia-back/src/main/kotlin/br/com/ensaia/http/RateLimitSupport.kt:29`; `ensa-ia-front/src/app/api/auth/register/route.ts:20-25` não repassa o IP). Limite de 5 a cada 15 min (`security/RateLimiter.kt`).
- **Aceite:** (o problema está confirmado no código: sem `XForwardedHeaders`, o limitador conta toda chamada, e o login certo só zera a chave do e-mail, `AuthRoutes.kt:41`.) O Next repassa o IP real do cliente num header assinado ou confiável, o Ktor só confia nesse header vindo do proxy, e o limite de cadastro por IP sobe para algo como 20/h. Teste com 10 cadastros seguidos de IPs diferentes.
- **Arquivos:** `RateLimitSupport.kt`, `Application.kt`, `src/app/api/auth/*/route.ts`.
- **Estimativa:** 2 / 3 / 5 h · confiança alta · **depende de:** nada
- **Se lançar sem isso:** a partir do 6º cadastro ou login em 15 minutos, somando todo mundo, as pessoas recebem "muitas tentativas".

### T11 · Ambiente de produção
- **Problema:** só existe HML; o Vercel de produção não tem `BACKEND_URL` (`ensa-ia-front/specs/pendencias-consolidadas.md:155-157`).
- **Aceite:** conforme D4: API e voz de produção no ar com HTTPS e WebSocket (`wss://`), variáveis de produção (Asaas produção, webhook de produção com token novo, OpenAI com limite de gasto, Polly, Resend), migrations aplicadas, `LANGSMITH_TRACING` desligado ou declarado na política de privacidade, smoke test com `/health` dos dois serviços.
- **Arquivos:** workflows de deploy dos três repos, variáveis no Vercel e na EC2, Nginx.
- **Estimativa:** 5 / 8 / 14 h · confiança média · **depende de:** T01, T25
- **Se lançar sem isso:** não há onde o cliente pagar.

### T12 · Teste real ponta a ponta, com dinheiro de verdade
- **Aceite:** você paga R$ 49 no Pix em produção e faz uma simulação completa em: iPhone/Safari, iPhone abrindo pelo Instagram, Android/Chrome, Android pelo Instagram, desktop. Em pelo menos uma: derrubar a rede no minuto 3, dar refresh, voltar. Registrar: tempo do relatório, custo da sessão (painéis OpenAI e AWS), problemas.
- **Estimativa:** 4 / 6 / 10 h · confiança média · **depende de:** P0 inteiro, T18
- **Se lançar sem isso:** o primeiro desconhecido encontra o bug por você.

### T13 · Legal mínimo para vender
- **Aceite:** termos de uso; política de privacidade (dados coletados, voz processada e não armazenada, texto da vaga, OpenAI e AWS como operadores fora do Brasil, retenção, direitos do titular, contato do encarregado); política de reembolso (direito de arrependimento de 7 dias, art. 49 do CDC, e como tratar créditos já usados, ver D7); rodapé com razão social, CNPJ e e-mail; aviso de cookies e menção ao Meta Pixel na política de privacidade; checkbox no cadastro que grava `users.consent_voice_at` (coluna existe e nunca é escrita); remover "o primeiro ensaio é de graça" (`ensa-ia-front/src/components/domain/AuthCard.tsx:257`).
- **Estimativa:** 4 / 7 / 12 h · confiança média (inclui sua revisão; advogado é opcional e fica fora da conta) · **depende de:** T01
- **Se lançar sem isso:** venda online sem identificação do vendedor e sem política de privacidade expõe a empresa (CDC e LGPD), e o Meta pode reprovar anúncios que levam a páginas sem essas informações.

---

## P1 · Sem isso não posso ligar o anúncio

### T15 · Landing do MVP
- **Aceite:** página leve, mobile-first, que abre rápido no navegador do Instagram: promessa ("Treine sua entrevista em inglês pra vaga gringa"), como funciona em 3 passos, exemplo real de relatório (print), preço R$ 49 por 3 simulações no Pix, FAQ (é em inglês? quanto dura? e se cair? reembolso?), CTA para cadastro; links legais e contato; `/precos` antigo removido ou redirecionado.
- **Arquivos:** `src/app/page.tsx`, `src/app/(marketing)/*`.
- **Estimativa:** 6 / 10 / 16 h · confiança média · **depende de:** T01, T13, T09 (para o print do relatório)
- **Se lançar sem isso:** o anúncio cai num login.

### T16 · Medição do funil
- **Aceite:** guardar UTMs e `fbclid` da primeira visita em cookie e gravar no usuário no cadastro; tabela `funnel_events` (cadastro, checkout iniciado, pago, sessão iniciada, sessão concluída com número); Meta Pixel com PageView, CompleteRegistration, InitiateCheckout e Purchase (no retorno do pagamento, com `event_id` para deduplicação futura); arquivo SQL pronto que responde "pagaram / terminaram a 1ª / fizeram a 2ª", por campanha.
- **Arquivos:** `src/app/layout.tsx`, rotas de cadastro, `CheckoutSucessoClient.tsx`, migration, serviços do back que geram os eventos, `docs/mvp/funil.sql`.
- **Estimativa:** 6 / 9 / 14 h · confiança média · **depende de:** T02, T15
- **Se lançar sem isso:** você não sabe se validou nem qual anúncio funcionou, e o Meta não otimiza para compra.

### T17 · Teto de custo e abuso
- **Aceite:** token de voz de uso único por conexão (regra de tempos em T05); `/finish` só aceita sessão `em_andamento`, recusa transcrição acima de um tamanho razoável (ex.: 60 mil caracteres) e, de preferência, usa a transcrição acumulada pelo serviço de voz em vez da enviada pelo navegador; registrar por sessão segundos de áudio, caracteres sintetizados e tokens do entrevistador, com custo estimado em `usage_log`; alerta de billing na AWS; limite mensal de gasto na conta OpenAI.
- **Arquivos:** `ensaia-ia/app/auth.py`, `app/main.py`, `service/VereditoService.kt`, `http/routes/TentativaRoutes.kt:54-60`, `http/dto/VereditoDtos.kt:16-20`, `src/lib/actions.ts:93-111`.
- **Estimativa:** 4 / 6 / 9 h · confiança média · **depende de:** T08
- **Se lançar sem isso:** um token vazado ou um curioso com script abre sessões em paralelo sem fim; você só descobre na fatura.

### T18 · Funcionar no navegador do Instagram e no iPhone
- **Aceite:** detectar navegador embutido (Instagram e Facebook) e mostrar "abra no navegador" com instrução visual, antes do pagamento e antes da entrevista; tocar um áudio silencioso no clique de "Começar" para destravar a reprodução no iOS; instrução de como liberar o microfone por plataforma; o texto da pergunta sempre visível.
- **Arquivos:** `EntrevistaLive.tsx`, componente novo de aviso, landing.
- **Estimativa:** 3 / 6 / 10 h · confiança baixa (depende do que o teste real mostrar) · **depende de:** teste exploratório de 1 h no celular, feito **já na fase MVP-0** com o HML atual, porque o resultado pode mudar o fluxo antes do pagamento
- **Se lançar sem isso:** a maior parte do tráfego do anúncio chega por esse navegador; se o microfone falhar ali, você paga clique e perde cliente.

### T19 · Operação mínima
- **Aceite:** e-mail para você a cada pagamento confirmado e a cada falha de relatório; monitor externo de `/health` da API e da voz com alerta; `pg_dump` diário para S3 com 14 dias de retenção e um restore testado; `docs/mvp/operacao.sql` com: saldo de um usuário, devolver crédito, sessões presas em andamento há mais de 1 h, funil do dia.
- **Estimativa:** 4 / 7 / 10 h · confiança média · **depende de:** T02, T11
- **Se lançar sem isso:** cliente paga e trava, e você só sabe quando ele reclamar (se reclamar).

### T20 · Canal de suporte
- **Aceite:** e-mail e WhatsApp no rodapé, na tela de erro da entrevista e no relatório.
- **Estimativa:** 1 / 2 / 3 h · confiança alta · **depende de:** nada

### T21 · Serviço de voz sem bloquear o event loop
- **Problema:** Whisper, LLM e Polly são chamados de forma síncrona dentro do handler `async` do WebSocket, com 1 worker (`ensaia-ia/app/main.py:153-159`, `ensaia-ia/Dockerfile:11`). Duas sessões simultâneas se enfileiram, e o `/health` também fica esperando, o que dispara falso alarme no monitor do T19.
- **Aceite:** chamadas em thread pool (`run_in_threadpool`) ou clientes assíncronos; teste com duas sessões ao mesmo tempo sem uma esperar a outra.
- **Estimativa:** 2 / 3 / 5 h · confiança alta · **depende de:** nada
- **Se lançar sem isso:** cliques de anúncio chegam em ondas; duas pessoas ao mesmo tempo já sentem a outra.

### T23 · Fluxo enxuto do MVP
- **Aceite:** painel mostra saldo, "Nova simulação" e a lista de relatórios; competências, múltiplos objetivos e assinatura ficam escondidos; restos de mock saem do layout (`src/app/(app)/layout.tsx:5,37`, `src/app/layout.tsx:4`); rota `/dev/preview` fora do build de produção.
- **Estimativa:** 3 / 5 / 8 h · confiança média · **depende de:** T03
- **Se lançar sem isso:** quem volta dias depois para a 2ª simulação se perde entre Objetivos, Ensaios e Tentativas.

### T24 · Anúncio no ar (não é código)
- **Aceite:** Business Manager e conta de anúncios com pagamento; domínio verificado; Pixel criado; 3 a 5 criativos (gravação de tela da entrevista e do relatório, depoimento seu); textos; público; campanha configurada com R$ 500 por 30 dias. Atenção às políticas do Meta: anúncio ligado a emprego pode cair na categoria especial "Emprego", que restringe a segmentação; e texto que afirma atributo pessoal ("você está procurando vaga?") é reprovado.
- **Estimativa:** 6 / 10 / 16 h · confiança baixa · **depende de:** T09 (criativo mostra o relatório), T15, T16

### T25 · Asaas em produção (não é código)
- **Aceite:** conta aprovada para a B8 Tecnologia, chave Pix cadastrada, webhook de produção apontando para a API, um Pix real de teste recebido; emissão automática de NFS-e configurada no Asaas e confirmação com o contador de que o CNAE e o regime da B8 cobrem esse serviço para pessoa física.
- **Estimativa:** 1 / 3 / 6 h de trabalho + **dias de espera** pela aprovação · confiança baixa · **depende de:** nada. **Comece já.**

### T26 · Calibrar a qualidade com 5 sessões reais
- **Aceite:** 5 simulações suas em inglês, vagas diferentes; ler cada relatório como cliente; ajustar prompts até cada relatório ter pelo menos 3 observações específicas e acionáveis citando o que você disse; anotar o custo de cada sessão.
- **Estimativa:** 3 / 5 / 8 h · confiança média · **depende de:** T07, T08, T09

---

## P2 · Primeira semana com clientes

| ID | Tarefa | Estimativa | Por que pode esperar |
|---|---|---|---|
| T04 | Conciliação de compra quando o webhook não chega (botão "já paguei" que consulta o Asaas) | 3 / 5 / 8 h | Com o alerta de pagamento (T19), você credita na mão em minutos |
| T27 | Conversions API do Meta para Purchase | 3 / 5 / 8 h | O Pixel no navegador basta para R$ 500 de teste |
| T28 | E-mail lembrando da 2ª simulação (D+2) | 2 / 3 / 5 h | Com 5 a 10 clientes, você manda à mão |
| T29 | 2ª sessão usar o que o avaliador aprendeu da 1ª (enviar KB e perguntas sugeridas no `start`, `EntrevistaLive.tsx:175-181`) | 1 / 2 / 3 h | Melhora a 2ª sessão, mas não impede que aconteça |
| T30 | Currículo como texto colado no contexto do entrevistador (se D6 = sim) | 2 / 3 / 5 h | Vaga e senioridade já personalizam |
| T31 | Teste falhando de reconciliação de assinatura (`ensa-ia-back/src/test/kotlin/br/com/ensaia/BillingReconcileRouteTest.kt:86`) | 1 / 1 / 2 h | Assinatura fica desligada no MVP |

## CORTAR

Assinatura, trial e troca de cadência (manter o código, desligar); EventBridge start/stop e job
de limpeza de contas não pagas; RDS e a Fase 9 completa como planejada; telas de competências
agregadas e KBs; múltiplos objetivos; otimização de custo de IA; plataforma de estudos; testes
automatizados de front (substituídos pelo roteiro manual de T12); `DROP` de tabelas legadas.

---

## Totais

| Bloco | Otimista | Provável | Pessimista |
|---|---|---|---|
| P0 (T01, T02, T03, T05, T07 a T13) | 57 h | 90 h | 140 h |
| P1 (T15 a T21, T23 a T26) | 39 h | 66 h | 105 h |
| **Até ligar o anúncio (P0 + P1)** | **96 h** | **156 h** | **245 h** |
| P2 (primeira semana) | 12 h | 19 h | 31 h |

## Caminho crítico

```
T25 Asaas produção (espera de aprovação) ─────────────────────────────┐
T01 decisões → T02 créditos Pix → T03 front compra → T11 produção ────┤→ T12 teste real → T24 anúncio no ar
T01 → T07 inglês → T08 roteiro → T09 relatório → T26 calibração ──────┤
T05 não perder sessão (independente, começar cedo) ───────────────────┤
T13 legal → T15 landing → T16 medição ────────────────────────────────┘
```

A sequência mais longa é T01 → T02 → T03 → T11 → T12 → T24 (cerca de 60 h prováveis), mas o
trabalho é seu sozinho: as trilhas não rodam em paralelo de verdade. Na prática, o prazo é a soma
(156 h prováveis), e o único paralelismo real é a espera do Asaas e do Meta.

## Data provável de lançamento

Considerando início em 04/01/2027 (depois das festas), uma semana perdida no Carnaval (8 e 9 de
fevereiro de 2027) e as horas da tabela acima:

| Ritmo | Otimista (96 h) | Provável (156 h) | Pessimista (245 h) |
|---|---|---|---|
| 8 h/semana | início de abril/2027 | **fim de maio/2027 (~27/05)** | meados de agosto/2027 |
| 15 h/semana | fim de fevereiro/2027 | **fim de março/2027 (~25/03)** | início de maio/2027 |

O que essas datas **não** incluem: retrabalho depois do teste real (T12), espera do Asaas e do Meta, outros feriados e semanas em que o emprego ou a família tomam o tempo. Manter 15 h/semana com emprego integral e filha pequena é otimista; trate a linha de 8 h como a mais realista.

E o resultado do teste demora mais que o lançamento: a 2ª simulação pode acontecer até 30 dias depois da compra (D10), então a resposta final sobre a validação sai entre 30 e 60 dias depois de ligar o anúncio.

Esse prazo é longo para um teste de R$ 500. Em `06-decisoes.md` (D8) há duas formas de encurtá-lo.
