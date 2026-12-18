# Backlog único

<p class="verificado">Consolidado em 2026-10-16 a partir de <code>ensaia-back › specs/pendencias-consolidadas.md</code>, <code>ensaia-web › specs/pendencias-consolidadas.md</code>, <code>backend-tarefas.md</code>, do histórico do projeto e de verificações diretas no código (ensaia-back <code>2ac34fc</code>, ensaia-web <code>9cefe1e</code>, ensaia-ia <code>e0dcf13</code>). Cada item marca se foi <strong>confirmado no código</strong> nesta data ou se vem só de documento.</p>

**Legenda de tipo:** `PROD` bloqueia produção · `BUG` comportamento errado relatado · `FEAT` funcionalidade/produto ·
`DT` dívida técnica · `DOC` documentação e processo · `INFRA` infraestrutura.
**Estado:** 🔴 aberto · 🟡 parcial / a reconfirmar · 🟢 resolvido (ver seção final).
**`✔ código`** = confirmado lendo o código nesta data (não só um documento).

## Sugestão de ordem

Isto é uma sugestão, não uma decisão já tomada.

1. **`PROD-02`, `PROD-03`**: preços e custo real de voz definem a viabilidade comercial. Sem eles, cota e preço seguem "apostas".
2. **`FEAT-01`**: sem ele, a feature de aprendizado (planejador + KBs) gera dado mas não muda a entrevista.
3. **`BUG-01`, `BUG-04`, `BUG-05`**: qualidade percebida da entrevista, o coração do produto.
4. **`PROD-01`, `PROD-04`, `PROD-06`, `PROD-07`**: infraestrutura de PROD e higiene de HML.
5. **`FEAT-04`**: remover (ou definir de verdade) o streak fixo em `7`.
6. **`DOC-01` a `DOC-04`**: tirar o que está desatualizado antes de virar fonte de engano.

---

## 1. Bloqueantes para produção

| Id | Item | Repo | Estado | Fonte |
|---|---|---|---|---|
| `PROD-01` | **Ambiente de PROD do backend** (Fase 9): EC2 e RDS próprios, migrations no RDS, deploy, checklist da Fase 8 replicado. Nada iniciado. Depende dele preencher `BACKEND_URL` do escopo Production no Vercel (o domínio `ensaia.ia.br` já aponta para o front de `main`) | back, infra | 🔴 | `ensaia-back › specs/backend-tarefas.md` (Fase 9) |
| `PROD-02` | **Preço mostrado ao usuário diverge do cobrado.** O front exibe preços estáticos (`planos.ts`): mensal R$ 39/mês, trimestral R$ 99 a cada 3 meses, anual R$ 312 por ano. O backend cobra, em `app_config`, **R$ 99,90 por ciclo nas três cadências** (a trimestral e a anual são placeholders iguais ao mensal, sem decisão comercial). Quem escolhe "mensal por R$ 39" é levado a um checkout de R$ 99,90. Definir a tabela de preços real, gravar em `app_config` e fazer o front ler dela (hoje não lê) | back, front, negócio | 🔴 ✔ código | `ensaia-web › src/app/(marketing)/precos/planos.ts`; migration `V5__update_plan_prices.sql`; [tabelas](../03-back/tabelas.md#app_config-v1-seeds-v2-v3-v5-v8-v9-v11-v12) |
| `PROD-03` | **Custo real da voz desconhecido.** A cota de 30 sessões/mês é uma aposta. O front manda `usageEvents: []` e o `CostCalculator.kt` só entende o formato da Realtime API (descartada), então o custo da conversa ao vivo é gravado como zero. Só o custo do veredito é real. Falta redesenhar o formato para Whisper + `gpt-5-nano` + Polly e medir 8–10 sessões reais (só 2 no `custo-log.jsonl`) | back, front, ia | 🔴 ✔ código | `ensaia-back › specs/fase-5-criterios.md` §4; `ensaia-web › specs/integracao-voz-frontend-criterios.md` |
| `PROD-04` | **Segredos em arquivos `.env` na EC2** (`.env.hml`, `.env-ia.hml`). Direção escolhida: SSM Parameter Store (`SecureString`) + instance profile na EC2, buscando os valores no `docker run`. Já causou um bug: `docker restart` não recarrega `--env-file`. Começar pelo `ensaia-ia`, depois o back | infra | 🔴 | histórico do projeto (2026-09-28) |
| `PROD-05` | **Banco de HML sem backup** e sem isolamento de falha (risco aceito para HML). Definir a política de backup e restauração para PROD (RDS) antes de ter usuário real | infra | 🔴 | [ADR 0010](../01-arquitetura/adr/0010-infra-hml-ec2.md) |
| `PROD-06` | **Job de limpeza de contas nunca pagas sem agendamento.** A rota existe e é testada; falta o EventBridge Scheduler chamar `POST /internal/cleanup-unpaid-accounts` (diário). Documentar `INTERNAL_JOBS_TOKEN` no guia da Fase 8. Enquanto isso, contas abandonadas acumulam | infra, back | 🔴 | `backend-tarefas.md` (migração usuário síncrono) |
| `PROD-07` | **Alerta de billing da AWS** (ex.: US$ 5) e as 5 tarefas de onboarding (US$ 200 de crédito) não feitos | infra | 🔴 | `backend-tarefas.md` (Fase 8) |
| `PROD-08` | **LangSmith:** tracing ligado em `.env.example` (`LANGSMITH_TRACING=true`), mas a chave real é pendência do usuário | ia | 🔴 | `ensaia-ia › specs/fase-3-criterios.md` |
| `PROD-09` | **Start/stop agendado da EC2 de HML** (EventBridge `ensaia-hml-start`/`stop`) não configurado, nem a confirmação do start/stop manual. Sem Elastic IP, o IP muda a cada parada | infra | 🔴 | `backend-tarefas.md` (Fase 8) |

## 2. Bugs e melhorias relatados em HML (2026-09-28)

Relatados em lote; na época só foram anotados.

| Id | Relato | Estado | Observação |
|---|---|---|---|
| `BUG-01` | Demora nas respostas do entrevistador | 🔴 | Latência de Whisper + `gpt-5-nano` + Polly por turno. **Não medida.** Instrumentar por etapa (LangSmith ajuda) antes de otimizar |
| `BUG-02` | E-mail confirmado, mas `/perfil` mostra "não confirmado" | 🟡 | A causa provável era a página `/verify-email` nunca ter sido construída (404 no link do e-mail). O PR #17 do ensaia-web a criou. **Reconfirmar em HML** |
| `BUG-03` | `/competencias` ainda era mock | 🟢 | Resolvido (PRs #14 e #15 do ensaia-web) |
| `BUG-04` | Falta indicador de "pensando" na entrevista enquanto o agente responde | 🔴 ✔ código | Nenhum indicador achado em `src/app` ou `src/components`. O `ListeningOrb` só mostra rótulo quando está gravando |
| `BUG-05` | Voz do Polly muito robótica | 🔴 | Hoje engine **Standard** (voz `Camila`). Avaliar a **Neural**, que custa um pouco mais ([ADR 0001](../01-arquitetura/adr/0001-voz-em-cascata.md)) |
| `BUG-06` | "Início" às vezes leva ao `/login` mesmo logado; `/login` logado deveria ir à home do app | 🟡 | O PR #16 redireciona para `/login` quando a sessão não confirma. Mas `login/page.tsx` **não** redireciona quem já está logado ✔ código. A causa do "Início → /login" não foi investigada; hipótese: `getMeServer()` não faz refresh no servidor ([fluxo 2](../01-arquitetura/fluxos.md)) |

## 3. Produto e funcionalidades abertas

| Id | Item | Repo | Estado | Fonte |
|---|---|---|---|---|
| `FEAT-01` | **Fechar o ciclo de aprendizado.** O planejador gera `perguntas_sugeridas` e os KBs são gravados, mas o entrevistador não os recebe: o front não envia `kbObjetivo`, `perguntasSugeridas` nem `kbUsuario` no `start` do WebSocket, e a API não expõe o KB do Objetivo nem as perguntas sugeridas (só `usuarioKbTexto`). Falta endpoint/campo no Kotlin e o front repassar | back, front | 🔴 ✔ código | `ensaia-ia › specs/fase-3-criterios.md`; achado desta documentação |
| `FEAT-02` | **Gerenciamento de assinatura e LGPD no front.** Existem `LgpdActions.tsx` e `GerenciarAssinaturaActions.tsx` em `/perfil`. Reconfirmar se cobrem export, exclusão, cancelamento e troca de cadência de ponta a ponta | front | 🟡 | `ensaia-web › src/app/(app)/perfil/` |
| `FEAT-03` | **Reconciliação de cobrança** (back: `POST /billing/reconcile`) e **tela de regularização** (front, `/selecionar-plano`): implementadas em branches ainda não mergeadas. Pendência explícita: validar `GET /v3/subscriptions/:id/payments` contra o sandbox real do Asaas e diagnosticar a entrega de webhook | back, front | 🟡 | `ensaia-back › specs/integracao-reconciliacao-cobranca-criterios.md` |
| `FEAT-04` | **Streak fixo em `7`.** `AppHeader` renderiza `StreakBadge` com `streakDias = 7` por padrão quando a navegação está ativa; não existe conceito de streak no backend. Exibe um número inventado. Decidir: definir o que conta como streak (e criar o dado) ou remover o selo | front, produto | 🔴 ✔ código | `ensaia-web › src/components/layout/AppHeader.tsx` |
| `FEAT-05` | **Resíduos de mock no front:** `(app)/layout.tsx` ainda importa `listarObjetivos, USUARIO_ID` de `@/lib/mock-data`; `Step2ColarVaga.tsx` usa a lista estática `estilosEntrevistador` do mock. Verificar se o primeiro ainda é usado de fato | front | 🟡 ✔ código | idem |
| `FEAT-06` | **Nota média, variação e sparkline no `/painel`.** Estavam bloqueadas por falta de endpoint agregado; agora existem `/objetivos/:id/competencias` e `/me/competencias`, e `painel/page.tsx` já usa `competencias`. Reconfirmar o que ainda falta | front | 🟡 | `ensaia-web › specs/pendencias-consolidadas.md` |
| `FEAT-07` | **Pix/boleto.** O motivo original do Asaas (Pix) não é usado: o checkout é só cartão. **Pix entra no MVP** (decisão de 17/12, [plano de HML](../08-mvp/07-plano-hml.md), Etapa 4); boleto fica fora. Implementar o handler de `PAYMENT_RECEIVED` | back | 🔴 | [ADR 0004](../01-arquitetura/adr/0004-asaas-em-vez-de-stripe.md) |
| `FEAT-08` | **Pacotes avulsos de sessões** (fora do MVP, decisão de 17/12). Vários pacotes, todos configuráveis (sessões e preço; ponto de partida 3 sessões por R$ 19); compráveis e usáveis sem assinatura; não expiram; consumo depois da cota do plano | back, front | 🔴 | [Decisões do MVP](../08-mvp/06-decisoes.md) |
| `FEAT-09` | **Versão bilíngue** (entrevista em inglês), depois do MVP (decisão de 17/12) | ia, back, front | 🔴 | [Decisões do MVP](../08-mvp/06-decisoes.md) |

## 4. Dívida técnica

### Back (aceita conscientemente, com o motivo original)

| Id | Item | Por que foi aceito | Reabrir quando |
|---|---|---|---|
| `DT-01` | Sem paginação em `GET /objetivos` e `GET /ensaios/:id/tentativas` | Volume por usuário é baixo | Virar problema real |
| `DT-02` | Sem proteção contra webhooks fora de ordem (ex.: `PAYMENT_OVERDUE` atrasado após `PAYMENT_CONFIRMED`) | Sem caso real ainda | Virar problema real |
| `DT-03` | **Cancelamento otimista:** `POST /billing/cancel` marca `canceled` antes de o Asaas confirmar | UX melhor; o handler é idempotente | Detectar divergência |
| `DT-04` | `PAYMENT_RECEIVED` e `SUBSCRIPTION_INACTIVATED` sem handler | Só cartão de crédito; o produto não definiu o que fazer com "inativada" | Reabrir Pix/boleto |
| `DT-05` | `subscriptions.current_period_start/end` nunca escritos; `status = active` basta sozinho | Decisão fechada: webhooks mantêm o status | Se a entrega de webhook provar ser pouco confiável |
| `DT-06` | Sem limpeza de Tentativas `criada` abandonadas; status `abandonada` nunca é escrito | "Não bloqueia" | Acúmulo relevante |
| `DT-07` | Câmbio USD→BRL manual (`app_config`, checado em 2026-08-25) | Fora de escopo integrar API de câmbio | Revisão periódica |
| `DT-08` | `gpt-5-nano` em todos os nós, priorizando custo sobre qualidade | Troca é só de configuração | Qualidade insuficiente |
| `DT-09` | `GET /me/export` só em JSON | Sem urgência | Pedido de PDF/CSV |
| `DT-10` | `tentativas.script_usado`, `users.consent_voice_at` e o status `expired` existem no schema, mas **nenhum código os escreve** ✔ código | Restos de desenhos anteriores | Decidir remover ou implementar (o consentimento de voz é tema LGPD) |
| `DT-11` | Rate limit em memória (vale para uma instância) | Uma instância só | Escalar para mais de uma |
| `DT-12` | Payload de eventos de checkout: nomes de campo registrados como "ainda não confirmados ao vivo" no README do back | Convenção igual a `payment`/`subscription` | Confirmar com um evento real |
| `DT-13` | Sem teste que exercite Kotlin + Python juntos; o contrato `POST /veredito` é testado em cada repo e validado à mão em HML | Dois bugs críticos já passaram só com mocks | Antes de mudar o contrato |
| `DT-14` | `/finish` gera o veredito de forma síncrona: 10 chamadas de LLM antes de responder, dentro da transação. A diretriz era análise assíncrona pós-sessão. Latência não medida | Simplicidade e atomicidade | Latência do `/finish` incomodar |
| `DT-15` | Token de voz na query string do WebSocket; conferir se o Nginx registra a URL completa em log | TTL de 15 min | Auditoria de segurança |

### Front

| Id | Item | Observação |
|---|---|---|
| `DT-20` | `AuthProvider` não sincroniza com o logout automático do `backendClient` (`autenticado` fica obsoleto até recarregar) | Sem efeito visível hoje; deixa de ser cosmético se algum componente passar a depender de `autenticado` |
| `DT-21` | Quatro formatos de "me" coexistindo (`MeServerSnapshot`, `MeResponse`, `MeSnapshot` inline, `Usuario`) | Só registro, sem ação |
| `DT-22` | `entrar()`/`sair()` nunca tiveram o nome decidido | Só nomenclatura |
| `DT-23` | `design-tokens.ts` declara-se "ainda não conectado a Tailwind/CSS" | Provável comentário obsoleto: conferir |

## 5. Documentação e processo

| Id | Item | Estado |
|---|---|---|
| `DOC-01` | `ensaia-back › README.md`: cabeçalho diz "Fases 0 a 3 concluídas"; ainda cita a Realtime API e o `OpenAiVereditoLlmClient` | 🔴 |
| `DOC-02` | `ensaia-ia › CLAUDE.md` manda marcar tarefas em `specs/tarefas.md`, que **não existe** ✔ | 🔴 |
| `DOC-03` | `ensaia-ia › specs/plano-arquitetura.md` chama o repo de `ensa-ia-voz` e descreve o plano, não o estado | 🔴 |
| `DOC-04` | `ensaia-web › README.md` é o boilerplate do `create-next-app`; `SPEC.md` descreve a fase mock | 🔴 |
| `DOC-05` | Os dois `pendencias-consolidadas.md` e o estado em `backend-tarefas.md` estão desatualizados (ex.: dizem que a Fase 8 não começou, que `/verify-email` não existe, que `DROP pending_registrations` falta). Este backlog os substitui: marcá-los como histórico ou removê-los | 🔴 |
| `DOC-06` | **Coleção Insomnia/Postman sem 5 rotas** ✔: `POST /billing/reconcile`, os 3 `GET …/competencias` e `POST /internal/cleanup-unpaid-accounts`. Quebra o passo 4 do SDD. Os endpoints existentes estão em [Endpoints](../03-back/endpoints.md) | 🔴 |
| `DOC-07` | **Dois design systems conflitantes:** `Ensa.ia-mvp/_ds/modernist-…` (vermelho `#ec3013`, Archivo, raio 0) não bate com a marca (terracota `#C15B3D`, creme, blob, Familjen Grotesk). O front carrega Geist, General Sans, Inter e JetBrains Mono; conferir onde entra a fonte da marca. Decidir a fonte de verdade | 🔴 |
| `DOC-08` | **Publicar o site** (restrito; ver [convenções](../convencoes.md)) e preencher as seções-esqueleto: visão do produto, front, IA, design system, operação | 🔴 |
| `DOC-09` | Os checkboxes dentro dos `*-criterios.md` são template e nunca são atualizados (regra do projeto); considerar remover para não induzir a erro | 🟡 |

---

## 6. Resolvido

Mantido como rastro. Datas aproximadas quando o documento não registra o dia.

| Item | Como foi resolvido | Referência |
|---|---|---|
| Página `/verify-email` inexistente (link do e-mail dava 404) | Página criada | ensaia-web PR #17 |
| `/competencias` mock; 6 pilares no front | De-mockada; card vazio corrigido para tentativas anteriores à Fase B | ensaia-web PRs #14 e #15 |
| Feature de competências, **Fase A** (ia) e **Fase B** (back) | Avaliador multiagente, KBs, V14/V15, 3 rotas de competência | ensaia-ia PR #8; ensaia-back PR #13 (2026-09-28) |
| `DROP TABLE pending_registrations` | Migration V13 e código legado removidos | ensaia-back PR #7 |
| `(app)/layout.tsx` sem gate de sessão | `hasSessionCookie()` antes de `getMeServer()`; depois redireciona em todas as páginas quando a sessão não confirma | ensaia-web (F8) e PR #16 |
| `(session)/layout.tsx` sem nenhum gate | Mesmo gate adicionado | ensaia-web PR #7 |
| `/perfil`, `/painel`, `AppHeader` 100% mockados | Dados reais (`GET /me`, domínio) | ensaia-web `integracao-f8-perfil-criterios.md`, `integracao-f5-dominio-criterios.md` |
| `/entrevista` e `/relatorio` mockados | Voz real (WebSocket, push-to-talk) e veredito real | ensaia-web PR #7 |
| Sem UI para iniciar a primeira Tentativa; "Novo ensaio" abria o Objetivo errado | Botão restaurado e `?objetivoId=` | ensaia-web PRs #12 e #10 |
| "Esqueceu a senha?" decorativo | Páginas `/esqueci-senha` e `/reset-password` | ensaia-web `integracao-esqueci-senha-criterios.md` |
| Sem UI de LGPD nem de gerenciar assinatura | `LgpdActions.tsx`, `GerenciarAssinaturaActions.tsx` (reconfirmar: `FEAT-02`) | ensaia-web `src/app/(app)/perfil/` |
| Botão "Continuar com o Google" decorativo | Removido | ensaia-web (F2) |
| Campo de e-mail editável em `/perfil` sem efeito | Virou somente leitura | ensaia-web `integracao-f8-perfil-criterios.md` |
| Front sem deploy; domínios | Vercel + Route 53: `ensaia.ia.br` (main), `hml.ensaia.ia.br` (develop) | `ensaia-web › specs/pendencias-consolidadas.md` |
| Polly sem credenciais; DNS/SSL da voz | IAM `polly:SynthesizeSpeech`, `voz-hml.ensaia.ia.br` com Certbot (expira 2026-12-27, renova sozinho) | histórico do projeto (2026-09-28) |
| CI não disparava em `fix/*` | Gatilho `fix/**` nos três repos | histórico do projeto |
| Veredito em HML via OpenAI direto | `PythonVereditoLlmClient` apenas; `OpenAiVereditoLlmClient` e `VEREDITO_PROVIDER` removidos | ensaia-back PR #13 |
| `ensaia-ia` no Docker Hub (limite de 1 repo privado) | Migrado para GHCR (o back segue pendente: `INFRA-01`) | [ADR 0012](../01-arquitetura/adr/0012-imagens-no-ghcr.md) |

### Pendente desta lista

| Id | Item | Estado |
|---|---|---|
| `INFRA-01` | Migrar o CI/CD do `ensaia-back` do Docker Hub para o GHCR e remover os secrets `DOCKERHUB_*`. Adiado a pedido | 🔴 |
