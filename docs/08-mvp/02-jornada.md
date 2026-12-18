# 02 · Jornada do cliente e cenários de falha

<p class="verificado">Verificado em 2026-12-15 contra ensaia-back <code>6ea7376</code> (<code>fix/reconcile-past-due-desde-vencimento</code>), ensaia-web <code>9cefe1e</code> (<code>feature/regularizar-cobranca</code>) e ensaia-ia <code>e0dcf13</code> (<code>feature/fase-3-avaliador-multiagente</code>). Ambiente descrito: HML.</p>

Legenda: ✅ pronto · 🟡 parcial · 🔴 não existe · 💥 quebrado · ❓ não verificado.
Caminhos relativos a `Ensaia/`. IDs de tarefa (T##) apontam para `03-backlog.md`.

## Parte 1 · Os 12 passos

| # | Passo | Status | Evidência | O que falta |
|---|---|---|---|---|
| 1 | Clica no anúncio e abre no navegador interno do Instagram | ❓ | Nunca testado. A entrevista depende de `getUserMedia` e `MediaRecorder` (`EntrevistaLive.tsx:167,201`) e de tocar áudio fora de um clique (`EntrevistaLive.tsx:155-159`). Os dois são pontos fracos conhecidos de navegadores embutidos e do iOS | Testar em iPhone e Android (T12). Detectar o navegador do Instagram e oferecer "abrir no navegador"; destravar o áudio no clique de "Começar" (T18). UTM no link (T16) |
| 2 | Entende o produto na landing | 🔴 | `/` redireciona para `/painel` (`ensa-ia-front/src/app/page.tsx:7-8`). `/precos` mostra assinatura de R$ 39/mês que não existe no backend (`planos.ts:21-53`) | Landing do MVP com promessa, como funciona, exemplo de relatório, preço R$ 49/3 simulações, FAQ, CTA (T15) |
| 3 | Cria a conta | 🟡 | Cadastro síncrono funciona e já devolve sessão (`src/app/api/auth/register/route.ts`, `AuthService`). Cópia errada: "o primeiro ensaio é de graça" (`AuthCard.tsx:257`). Termos sem link. Rate limit global confirmado no código: 5 cadastros ou logins de todos os usuários a cada 15 min (`RateLimitSupport.kt:29`, `AuthRoutes.kt:41`) 💥 | Corrigir rate limit (T10), cópia e checkbox de termos e consentimento de voz (T13). Avaliar cadastro mais curto (só e-mail e senha já é o caso) |
| 4 | Paga no Pix | 🔴 | Checkout só aceita `CREDIT_CARD` + `RECURRENT` (`AsaasHttpClient.kt:101-102`) | Checkout Pix avulso de R$ 49 (T02, T03) |
| 5 | Recebe os 3 créditos | 🔴 | Modelo é 30 sessões por mês com assinatura (`Gate1Support.kt:22-39`, `TentativaService.kt:67-79`) | Saldo de créditos com crédito idempotente via webhook (T02) |
| 6 | Configura a entrevista (vaga, senioridade, currículo) | 🟡 | Cargo, empresa, descrição e estilo (`Step2ColarVaga.tsx:120-127`). Sem senioridade e sem currículo | Senioridade no formulário e no prompt (T07). Currículo: decisão D6 (recomendo cortar do MVP ou aceitar texto colado) |
| 7 | Libera o microfone | 🟡 | Pede o microfone antes do token de voz, então dá para tentar de novo depois de liberar (`EntrevistaLive.tsx:163-196`). Mas o crédito já foi debitado quando o onboarding criou a sessão (`OnboardingWizard.tsx:87`): quem desiste por não conseguir liberar o microfone perde o crédito. Mensagem genérica em caso de erro | Debitar só ao emitir o token de voz (T02); instruções por plataforma e saída para o navegador externo (T18) |
| 8 | Faz a entrevista do começo ao fim | 💥 | Funciona em português (DV3 em `01-estado-atual.md`). Não termina sozinha (`main.py:134-161`). Queda ou refresh perde tudo (ver cenários abaixo) | Inglês (T07), roteiro e duração (T08), não perder a sessão (T05) |
| 9 | Recebe o relatório | 🟡 | Gera e mostra nota, feedback, pontos fortes e fracos (`src/app/(session)/relatorio/[tentativaId]/page.tsx`, `VereditoService.kt:56-140`). Avalia em português. Falha no `/finish` faz perder o relatório (cenário abaixo) | Relatório por pergunta com correções de inglês (T09). Retry sem perder transcrição (T05) |
| 10 | Volta dias depois para a 2ª simulação | 🟡 | Login funciona; painel e "nova tentativa" no Ensaio existem (commit `8195803` do front). A 2ª sessão não usa nada da 1ª (o front não manda `kbObjetivo` nem `perguntasSugeridas`, `EntrevistaLive.tsx:175-181`). Nenhum e-mail lembrando de voltar | Caminho óbvio "nova simulação" com saldo visível (T23). E-mail de lembrete é P2 |
| 11 | Gasta os créditos e quer comprar de novo | 🔴 | Sem pacote, sem tela de compra. Hoje cairia no erro 429 de cota (`DomainErrors.quotaExceeded`) | Botão comprar sempre disponível quando o saldo é zero (T03) |
| 12 | Pede suporte, reembolso ou exclusão dos dados | 🟡 | Exclusão e exportação ✅ (`LgpdActions.tsx`, `AccountService.kt:81-107`). Sem canal de suporte visível. Reembolso inexistente no código | Contato visível (T20). Reembolso manual pelo painel do Asaas + política escrita (T13). Registro da venda que sobreviva à exclusão da conta (T02) |

## Parte 2 · Tentando quebrar

| Cenário | O que acontece hoje | Status | Evidência | Tarefa |
|---|---|---|---|---|
| Paga o Pix e fecha a aba | Não existe Pix. No cartão atual: a assinatura é criada pelo webhook, independente da aba; ao voltar e logar, o gate libera | 🔴 Pix / ✅ cartão | `AsaasWebhookService.kt:194-219` | T02, T03 |
| Webhook chega duas vezes | Segunda vez é ignorada | ✅ | `AsaasWebhookService.kt:74-79` | Manter no fluxo novo |
| Webhook atrasado | A tela de sucesso faz polling de ~45 s e depois mostra "aguardando" | 🟡 | `CheckoutSucessoClient.tsx` (backoff de 8 tentativas) | T03 |
| Webhook nunca chega | Usuário paga e fica preso: a reconciliação exige uma assinatura já existente, que só o webhook criaria | 💥 | `BillingService.kt:218-220` | T04 (P2) + alerta de pagamento (T19) + crédito manual |
| Internet cai no minuto 12 | `ws.onclose` mostra "A conexão caiu. Recarregue a página". Ao recarregar, `voice-token` responde 409 porque a Tentativa já está `em_andamento`. A transcrição estava só na memória da aba. **Crédito perdido, sem relatório, sem caminho de volta** | 💥 | `EntrevistaLive.tsx:90,185-190`; `TentativaService.kt:112-116`; `TentativaRepository.kt:75-85` | T05 |
| Refresh no meio da entrevista | Igual ao anterior, com um agravante: o 409 do token cai no mesmo `catch` do microfone, então a pessoa lê "Não consegui acessar o microfone", o que confunde ela e o suporte | 💥 | `EntrevistaLive.tsx:170,192-195` | T05 |
| Nega o microfone | Mensagem de erro; a Tentativa continua `criada` e dá para tentar de novo depois de liberar. Se a pessoa desistir, o crédito já debitado não volta | 🟡 | `EntrevistaLive.tsx:167,192-195` | T18 (instruções por navegador) |
| Safari no iPhone | `MediaRecorder` escolhe `audio/mp4`, aceito pelo Whisper. O áudio da primeira pergunta toca fora de um gesto do usuário e pode ser bloqueado (o texto aparece mesmo assim) | ❓ | `EntrevistaLive.tsx:43-48,155-159`; `stt.py:11-18` | T12, T18 |
| Duas entrevistas ao mesmo tempo com 1 crédito | A segunda criação de Tentativa recebe 429 | ✅ | `TentativaService.kt:79`, `UsageQuotaRepository.kt:56-58`, teste `Fase4GateTest.kt:328` | n/a |
| ...mas na **mesma** Tentativa, em duas abas | O 2º `voice-token` recebe 409, mas o **mesmo token** pode abrir várias conexões por 15 min | 💥 (custo) | `auth.py:18-46` não marca uso | T17 |
| Chama `/finish` com transcrição inventada ou enorme | Aceito: não confere status nem tamanho. Gera relatório sem entrevista e custo de LLM proporcional ao texto | 💥 (custo) | `TentativaRoutes.kt:54-60`, `VereditoDtos.kt:16-20` | T17 |
| Fica em silêncio | O áudio vazio vai para o Whisper, que pode devolver texto vazio ou inventado, e o entrevistador responde. Sem limite de turnos | 🟡 | `main.py:151-159` | T08 |
| Responde em português | Hoje é o idioma esperado. No MVP em inglês o entrevistador precisa redirecionar com gentileza e o relatório precisa registrar | 🔴 | DV3 | T07 |
| Tenta manipular o entrevistador | Prompt tem regras básicas ("nunca revele que é IA"). Nada impede desviar do assunto, e a sessão não tem fim | 🟡 | `interviewer_system.md:9-16` | T08 (limite) |
| OpenAI cai durante a sessão | O erro vira mensagem para o cliente (com texto interno da exceção) e a conexão continua; o usuário precisa regravar a resposta | 🟡 | `main.py:151-161` | T05 (mensagem amigável), P2 para o resto |
| O relatório falha | `/finish` devolve 502; a tela oferece "Recarregar", que joga fora a transcrição da memória. Crédito perdido | 💥 | `VereditoService.kt:90-93`; `EntrevistaLive.tsx:121-124,377` | T05 |
| Chama a API direto sem ter pago | Criar Tentativa responde 402; sem Tentativa não há token de voz; WebSocket sem token é fechado com 4401; `/veredito` exige segredo de serviço | ✅ | `TentativaService.kt:68`; `main.py:101-104`; `main.py:39-41` | Repetir com o modelo de créditos (T02) |
| Acessa a entrevista ou o relatório de outro usuário | 404: toda consulta filtra pelo dono via join com `objetivos.user_id` | ✅ | `TentativaRepository.kt:52-64`, teste `OwnershipTest` | n/a |
| Cadastro com muitos usuários em 15 min | 429 para todos a partir do 6º cadastro ou login somados | 💥 | `RateLimitSupport.kt:29`, `RateLimiter.kt` | T10 |
| Fala mais de 60 s sem soltar o botão | Nenhum dado trafega até soltar. Se o Nginx do subdomínio de voz estiver com o timeout padrão de 60 s, pode derrubar a conexão; os pings do uvicorn a cada 20 s devem evitar | ❓ | Config do Nginx de voz não está no repo | Checklist |

| Servidor encerra a entrevista (depois do T08) | Hoje, `finalizar()` fecha o WebSocket e o `onclose` ainda vê a fase `ativo`, mostrando "A conexão caiu" | 🟡 (vai aparecer com T08) | `EntrevistaLive.tsx:110-113,136-139,185-190` | T08 |
