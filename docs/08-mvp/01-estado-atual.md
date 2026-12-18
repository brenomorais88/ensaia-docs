# 01 · Estado atual: o que existe e funciona

<p class="verificado">Verificado em 2026-12-15 contra ensaia-back <code>6ea7376</code> (<code>fix/reconcile-past-due-desde-vencimento</code>), ensaia-web <code>9cefe1e</code> (<code>feature/regularizar-cobranca</code>) e ensaia-ia <code>e0dcf13</code> (<code>feature/fase-3-avaliador-multiagente</code>). Ambiente descrito: HML.</p>

Foto de 2026-12-15. Caminhos relativos à pasta `Ensaia/`. "Pronto" só quando li a implementação
ou rodei. Legenda: ✅ pronto · 🟡 parcial · 🔴 não existe · 💥 quebrado · ❓ não verificado.

## 1. A stack real (confirmada no código)

A stack esperada no pedido não bate com o código em quatro pontos:

| Item | Esperado | Real | Evidência |
|---|---|---|---|
| Voz | OpenAI Realtime API | **Descartada.** Cascata turno a turno: Whisper (STT) → `gpt-5-nano` (entrevistador, LangGraph) → Amazon Polly Standard voz `Camila` pt-BR (TTS), num **terceiro serviço em Python** | `ensaia-ia/app/main.py:93-161`, `app/pipeline/stt.py:30`, `app/pipeline/tts.py:9-29`, `app/agents/interviewer.py:18` |
| Serviços | Kotlin + Next | **Três**: Kotlin/Ktor (negócio), Next.js 16 (Vercel), Python/FastAPI (voz + avaliação) | `CLAUDE.md` da raiz, `ensaia-ia/Dockerfile` |
| Banco | Postgres no RDS | Postgres **em container na própria EC2** de HML, sem backup gerenciado | `ensa-ia-back/specs/backend-tarefas.md` (Fase 8), `fase-8-guia-aws.md:39` |
| Ambientes | Produção | **Só HML existe.** Fase 9 (PROD) com 0 de 3 itens. `BACKEND_URL` de Production no Vercel não preenchida | `backend-tarefas.md` (Fase 9), `ensa-ia-front/specs/pendencias-consolidadas.md:148-157` |

Front no Vercel: `ensaia.ia.br` (main) e `hml.ensaia.ia.br` (develop). API em
`api-hml.ensaia.ia.br` (Nginx + Certbot na EC2 t3.micro). Os dois serviços de backend rodam na
mesma EC2, junto com o Postgres. O Python roda com `--memory=256m`, um worker uvicorn
(`ensaia-ia/.github/workflows/develop-deploy.yml:141-148`, `ensaia-ia/Dockerfile:11`).

## 2. Divergências entre o código e a definição do MVP

Numeradas DV1 a DV7 para não confundir com as decisões D1 a D11 de `06-decisoes.md`.

| # | MVP pede | Código faz | Evidência | Esforço p/ ajustar |
|---|---|---|---|---|
| DV1 | R$ 49, pagamento único, **Pix** | Assinatura **recorrente só no cartão** (mensal/trimestral/anual), trial de 7 dias | `ensa-ia-back/.../integration/AsaasHttpClient.kt:101-102` (`CREDIT_CARD`, `RECURRENT`); `service/BillingService.kt:54-137` | Alto (16h prováveis). O Asaas Checkout aceita `PIX` + `DETACHED`, então a integração de checkout e webhook já existente é reaproveitável |
| DV2 | 3 simulações por compra | Cota de **30 sessões por mês calendário**, condicionada a assinatura ativa | `db/migration/V2__seed_app_config.sql`; `service/Gate1Support.kt:22-39`; `service/TentativaService.kt:67-79` | Médio, junto com D1 (troca o gate de assinatura por saldo de créditos) |
| DV3 | Entrevista **em inglês** | Tudo em **português**: prompt do entrevistador, voz Polly pt-BR, Whisper sem idioma, avaliador e os 6 pilares avaliam "em português do Brasil" | `ensaia-ia/app/prompts/interviewer_system.md:1`; `app/pipeline/tts.py:9,29`; `app/prompts/evaluator_system.md:1`; `app/prompts/pilar_*.md` | Médio (10h). Prompts, voz, STT e critérios de inglês no relatório |
| DV4 | Landing "Treine sua entrevista em inglês pra vaga gringa" | **Não existe landing.** `/` redireciona pro `/painel`; `/precos` anuncia R$ 39/33/26 por mês, mas o backend cobra R$ 99,90 | `ensa-ia-front/src/app/page.tsx:7-8`; `src/app/(marketing)/precos/planos.ts:21-53`; `V5__update_plan_prices.sql` | Médio (10h) |
| DV5 | Vaga, senioridade, currículo | Cargo + empresa + descrição colada + estilo. **Sem senioridade, sem currículo** | `src/app/(onboarding)/onboarding/Step2ColarVaga.tsx:120-127`; tabela `ensaios` em `V1__initial_schema.sql` | Baixo para senioridade (campo de texto). Currículo: ver a decisão D6 em `06-decisoes.md` |
| DV6 | Fluxo simples: comprar → simular → relatório | Hierarquia Objetivo > Ensaio > Tentativa, competências agregadas, KBs, painel. Funciona, mas é mais produto do que o MVP precisa | `src/app/(app)/*` | Esconder, não apagar (5h, T23) |
| DV7 | Cópia honesta | Texto do cadastro diz "Nada de cobrança agora, o primeiro ensaio é de graça" | `src/components/domain/AuthCard.tsx:257` | Trivial, mas obrigatório (CDC) |

## 3. Por área

### Produto e UX 🟡
- ✅ Onboarding em 2 passos cria Objetivo, Ensaio e Tentativa e já leva pra entrevista (`src/app/(onboarding)/onboarding/OnboardingWizard.tsx:87`).
- ✅ Entrevista com apertar-pra-falar, timer, repetir áudio, encerrar (`src/app/(session)/entrevista/[tentativaId]/EntrevistaLive.tsx`).
- 🟡 Restos de mock: `app/layout.tsx:4` usa `AuthProvider` de `lib/mock-auth`; `app/(app)/layout.tsx:5,37` decide a navegação com `listarObjetivos(USUARIO_ID)` do mock, não com os dados reais.
- 🟡 Rota `/dev/preview` vai pro build de produção (saída do `next build`).
- 🔴 Sem landing (DV4), sem página de ajuda ou contato.
- ❓ Mobile: layout tem barra inferior para telas pequenas, mas não testei visualmente.

### Qualidade do core 🟡
- ✅ Entrevistador reage à resposta e faz uma pergunta por vez (`interviewer_system.md`).
- 🔴 **A entrevista não termina sozinha.** Não existe roteiro, número de perguntas, encerramento pelo entrevistador nem duração máxima. O loop do WebSocket só acaba quando o usuário clica Encerrar ou desconecta (`ensaia-ia/app/main.py:134-161`).
- 🟡 Relatório: nota geral, 6 notas de pilar, pontos fortes, pontos fracos e um parágrafo de feedback (`app/prompts/evaluator_system.md`). **Falta o que justifica R$ 49 para inglês**: análise por pergunta, exemplo de resposta melhor e correções de inglês (gramática, vocabulário, naturalidade). A página de preços promete "Trechos marcados e sugestões de resposta" (`planos.ts:58`), o que não existe.
- 🟡 As sugestões do planejador de perguntas (`perguntasSugeridas`) e os KBs são gerados, mas o front não os envia no `start` do WebSocket (`EntrevistaLive.tsx:175-181`). Na 2ª simulação o entrevistador não sabe nada da 1ª.
- ❓ Naturalidade da voz Polly Standard em inglês: não ouvi.
- ❓ Latência por turno: cada resposta passa por Whisper, `gpt-5-nano` e Polly em sequência, sem streaming. Não medida.
- 🟡 Limite estrutural para o relatório de inglês: o Whisper tende a "limpar" gramática e hesitações na transcrição, e o pipeline é só texto, então **não existe avaliação de pronúncia**. A landing não pode prometer isso.

### Pagamento 🟡 (para o modelo atual) / 🔴 (para o MVP)
- ✅ Webhook autenticado por token em tempo constante, antes do parse (`http/routes/BillingRoutes.kt:35-41`, `service/AsaasWebhookService.kt:52-53`).
- ✅ Idempotência por `event_id` na mesma transação do efeito (`AsaasWebhookService.kt:74-79`, `V6__create_asaas_webhook_events.sql`).
- ✅ Reconciliação quando o webhook não chega, mas **só para quem já tem linha em `subscriptions`** (`BillingService.kt:218-220` devolve 404 sem assinatura). Quem pagou e nunca recebeu o `CHECKOUT_PAID` fica preso.
- 🔴 Pix, compra avulsa, pacote de créditos, recompra (DV1).
- 🔴 Reembolso: nenhum fluxo no código. Seria manual pelo painel do Asaas.
- 🟡 Teste falhando: `BillingReconcileRouteTest.kt:86` (1 de 306). Irrelevante se o modelo mudar para créditos.

### Créditos 🟡
- ✅ Débito atômico na criação da Tentativa: Gate + cota + insert na mesma transação, com `update ... where sessions_used < sessions_limit` (`TentativaService.kt:49-93`, `repository/UsageQuotaRepository.kt:56-58`). Teste de concorrência existe (`Fase4GateTest.kt:328`).
- 💥 **Débito acontece ao criar a Tentativa, antes da entrevista começar, e nunca há devolução.** O onboarding já cria a Tentativa ao terminar o formulário (`OnboardingWizard.tsx:87`). Quem não consegue liberar o microfone (comum no navegador do Instagram), cuja sessão cai ou cujo relatório falha perde o crédito para sempre. Nenhum job marca `abandonada`.
- 🟡 `/finish` não confere o status da Tentativa e aceita uma transcrição enviada pelo navegador, sem limite de tamanho (`http/routes/TentativaRoutes.kt:54-60`, `http/dto/VereditoDtos.kt:16-20`). Dá para gerar relatório sem ter feito a entrevista, ou mandar um texto enorme para os 9 nós de LLM do avaliador. Limitado a um relatório por crédito, mas é custo aberto.
- 🟡 Job de limpeza de contas apaga quem não tem linha em `subscriptions` após 7 dias (`repository/UserRepository.kt:102-110`). Hoje não está agendado; se for agendado sem mudar a regra, **apaga quem comprou créditos no Pix**.

### Segurança 🟡
- ✅ Auth própria com JWT + argon2id, refresh com rotação e detecção de reuso (`V4__refresh_token_revocation_reason.sql`, testes `RefreshLogoutRouteTest`).
- ✅ Autorização por dono em todas as leituras de Tentativa/Veredito (`repository/TentativaRepository.kt:52-64`, teste `OwnershipTest`).
- ✅ Chaves de LLM e AWS só no servidor. Cookie de sessão httpOnly; o front trata o token como opaco.
- ✅ `/veredito` do Python exige segredo de serviço (`ensaia-ia/app/main.py:39-41`).
- 💥 **Rate limit global, confirmado no código.** A chave de IP é `request.origin.remoteAddress` e o back não instala nenhum plugin de `X-Forwarded-For` (`http/RateLimitSupport.kt:29`; nenhum `install(XForwardedHeaders)` no projeto). Atrás do Nginx, esse endereço é sempre o do proxy. Além disso, o cadastro e o login chegam pelo servidor do Next no Vercel, que não repassa o IP do usuário (`src/app/api/auth/register/route.ts:20-25`). O limitador conta **toda** chamada, inclusive as bem-sucedidas, e o login certo só zera a chave do e-mail, não a do IP (`http/routes/AuthRoutes.kt:41`). Resultado: **5 cadastros, logins ou pedidos de "esqueci a senha", somando todos os usuários, a cada 15 minutos** (`security/RateLimiter.kt`, `maxAttempts = 5`). O 6º recebe 429. Com anúncio no ar, isso trava a entrada de clientes.
- 💥 **Token de voz reutilizável** por 15 minutos e sem uso único (`ensaia-ia/app/auth.py:18-46`, TTL em `TentativaService.kt:23`). Com um crédito dá para abrir várias conexões em paralelo, cada uma sem limite de duração.
- 🟡 Mensagens de exceção internas vão para o navegador (`main.py:132,161`, `str(exc)`).
- 🟡 Contexto da vaga vem do cliente na mensagem `start` (`main.py:117-124`): o usuário controla parte do prompt. Risco baixo (afeta só a própria sessão), mas é vetor de abuso de custo combinado com o item acima.
- 🟡 Sem rate limit nas rotas autenticadas (criar Tentativa, finish, voice-token). Mitigado pelo débito de crédito.

### Controle de custo 🔴
- 🔴 Sem duração máxima, sem limite de turnos, sem teto de gasto (`main.py:134-161`).
- 🔴 Custo da conversa ao vivo **não é registrado**: o front manda `usageEvents: []` (`src/lib/actions.ts:93-111`). Só o custo do veredito entra em `usage_log` (`VereditoService.kt:95-115`).
- 🟡 O README do workspace cita cerca de US$ 0,076 por sessão de 15 min na cascata. ❓ Número não medido com sessões reais em inglês.
- 🔴 Alerta de billing da AWS não configurado (`backend-tarefas.md`, Fase 8). ❓ Limite de gasto na conta OpenAI: não verificável pelo código.

### Analytics 🔴
- 🔴 Zero. Nenhuma ocorrência de Meta Pixel, `fbq`, gtag, UTM, Conversions API ou qualquer ferramenta de analytics em `ensa-ia-front/src` (busca por `pixel|fbq|gtag|utm_|analytics|posthog|plausible|umami` sem resultado).
- 🔴 Nenhuma tabela de eventos de funil. Hoje dá para contar "pagou" e "concluiu Tentativa nº 1 e nº 2" por SQL nas tabelas de domínio, mas não origem (UTM/anúncio).
- Consequência: **hoje você não consegue medir o seu critério de validação.**

### Infra 🟡
- ✅ CI/CD nos três repos (GitHub Actions → imagem → SSH na EC2 → health check). Front no Vercel.
- ✅ HTTPS em `api-hml.ensaia.ia.br`, `ensaia.ia.br` e `hml.ensaia.ia.br` (documentado como validado ao vivo em `pendencias-consolidadas.md` do front).
- ❓ Subdomínio público do WebSocket de voz (`voz-hml.ensaia.ia.br` no plano, `ensaia-ia/specs/plano-arquitetura.md:111`) e o bloco Nginx com `Upgrade`: não há evidência no repo de que existam e funcionem.
- 🔴 Sem backup (risco aceito em `fase-8-guia-aws.md:39`). Sem alertas. Logs só no `docker logs`.
- 🟡 Capacidade: JVM + Postgres + Python numa t3.micro (1 GB). O handler do WebSocket faz chamadas **síncronas** (Whisper, LLM, Polly) dentro de função `async` (`main.py:153-159`), com 1 worker: duas entrevistas simultâneas se enfileiram. Para o volume do teste (dezenas de usuários em 30 dias) é tolerável, não ideal.
- ❓ Timeout de 60 s entre Kotlin e Python para gerar o veredito (`Application.kt:73-83`), com 9 nós de LLM no avaliador. Não medi o tempo real.

### Legal 🔴
- 🔴 Sem termos de uso, sem política de privacidade, sem política de reembolso. O cadastro diz "você aceita os termos" sem link (`AuthCard.tsx:257`).
- 🔴 Consentimento de voz: a coluna `users.consent_voice_at` existe (`V1__initial_schema.sql`) e **nunca é gravada** (nenhum código escreve nela).
- 🔴 Sem identificação da empresa (razão social, CNPJ, contato) no site.
- ❓ Nota fiscal: nada no código emite NFS-e por venda (o Asaas pode emitir, mas precisa ser configurado). Confirmar se o CNAE e o regime da B8 Tecnologia cobrem esse serviço vendido a pessoa física.
- 🔴 Ao instalar o Meta Pixel, ele precisa aparecer na política de privacidade, com aviso de cookies.
- 🟡 Dados pessoais vão para OpenAI (áudio e texto), AWS Polly (texto) e, se `LANGSMITH_TRACING` estiver ligado, LangSmith (transcrição). Precisa estar na política de privacidade como transferência internacional.
- ✅ O áudio não é armazenado (só a transcrição vai para o avaliador; o banco guarda veredito e KBs).
- ✅ Exportar dados e apagar conta: backend (`MeRoutes.kt`, `AccountService.kt:81-107`) e front (`src/app/(app)/perfil/LgpdActions.tsx`).
- 🟡 Apagar a conta remove em cascata as assinaturas (`V1__initial_schema.sql`, comentário das FKs). Com compras avulsas, o registro da venda precisa sobreviver (obrigação fiscal). O `audit_log` guarda e-mail, mas não valor.

### Operação 🔴
- 🔴 Você não é avisado quando alguém paga. Só vendo o painel do Asaas ou o banco.
- 🔴 Não há como descobrir que alguém travou (sem alerta, sem evento, sem Tentativa `abandonada`).
- 🔴 Não há ferramenta para devolver crédito. Hoje seria `update` manual em `usage_quota`.
- ✅ E-mail transacional via Resend com domínio verificado.

### Testes 🟡
- ✅ Back: 306 testes de integração com Postgres real (Testcontainers), 305 passando.
- ✅ Python: 30 testes, todos passando, com LLM e Polly simulados.
- 🔴 Front: nenhum teste automatizado (só lint e build no CI).
- 🔴 Nenhum teste ponta a ponta do fluxo completo (cadastro → pagamento → entrevista em voz → relatório) contra APIs reais. O próprio `CLAUDE.md` da raiz registra que os dois bugs críticos do projeto só apareceram contra APIs reais.

## 4. O que já está bom e não precisa ser refeito

Auth completa (cadastro, login, refresh, esqueci a senha, verificação de e-mail), autorização por
dono, débito atômico de cota, webhook seguro e idempotente, integração Asaas Checkout, LGPD
(exportar e apagar), pipeline de voz funcionando ponta a ponta em português, avaliador
multiagente, CI/CD e HTTPS. A base técnica é sólida. O que falta é **adequar ao MVP** (inglês,
Pix, créditos, landing), **não perder o cliente no meio** (queda, refresh, relatório) e
**conseguir medir**.
