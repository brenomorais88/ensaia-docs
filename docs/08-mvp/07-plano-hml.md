# Plano para fechar o MVP em HML

<p class="verificado">Verificado em 2026-12-17 contra ensaia-back <code>b03b48d</code>, ensaia-web <code>cd468d9</code> e ensaia-ia <code>a2192de</code> (todos na <code>develop</code>). Ambiente: HML.</p>

**Objetivo:** ao fim deste plano você abre `hml.ensaia.ia.br` no celular, entra pela landing,
cria conta, paga R$ 49 no Pix do sandbox, recebe 3 créditos, faz uma entrevista em inglês do
começo ao fim, recebe um relatório que vale o preço, volta dias depois para a 2ª e consegue ver
tudo isso medido no funil. Sem precisar abrir terminal, banco ou painel para "destravar" nada.

**Fora deste plano (fica para PROD):** ambiente de produção, Asaas de produção e dinheiro real,
domínio `ensaia.ia.br` com backend, anúncio no Meta, criativos, Conversions API, revisão
jurídica final dos textos legais.

**Como cada item vira código:** critérios em `specs/fase-mvp-N-criterios.md` no repo principal
da fase → você revisa → implementação e testes → PR para `develop` → CI faz o deploy em HML →
você testa no HML. A doc (`mapa-completo.md` e esta página) é atualizada no mesmo PR.

---

## Ponto de partida (conferido em 17/12)

| O quê | Estado |
|---|---|
| `api-hml.ensaia.ia.br/health` | ✅ no ar, banco ok |
| `voz-hml.ensaia.ia.br/health` | ✅ no ar |
| WebSocket em `voz-hml` | ✅ o handshake chega ao serviço (token inválido é recusado pelo próprio serviço). Falta testar com token válido e voz real |
| `hml.ensaia.ia.br` | ✅ no ar (develop) |
| Entrevista de voz real, ponta a ponta | ❓ nunca validada |
| Custo real de uma sessão | ❓ nunca medido |
| Testes | ✅ back 305/306, Python 30/30, front lint e build |

---

## Etapa 0 · Decisões e acessos (antes de qualquer código)

Nada aqui é código. Sem isso, as etapas seguintes ficam bloqueadas ou são feitas duas vezes.

### 0.1 Decisões a confirmar
Assumo as recomendações de [Decisões](06-decisoes.md) se você não disser o contrário.

- [ ] **D1** Cobrança: Pix avulso de R$ 49 por 3 créditos via Asaas Checkout, crédito automático pelo webhook.
- [ ] **D2** Entrevista em inglês, relatório em português.
- [ ] **D3** Assinatura, trial, cadências, competências e múltiplos objetivos: esconder, sem apagar código.
- [ ] **D5** Voz do entrevistador: Polly Neural em inglês (ouvir 2 ou 3 vozes antes de fechar).
- [ ] **D6** Currículo: fora do MVP (ou só texto colado, se você quiser).
- [ ] **D7** Reembolso: integral em 7 dias durante o teste.
- [ ] **D9** Formato: 6 a 8 perguntas, 15 a 20 min, teto de 25 min ou 20 turnos, apertar-pra-falar.
- [ ] **D10** Regra de contagem do critério (o que é "terminou a 1ª").
- [ ] **Novo** Créditos expiram? Recomendo: não expiram durante o teste.
- [ ] **Novo** O que acontece com as contas de teste e assinaturas que já existem no banco de HML? Recomendo: zerar os dados de HML na virada para créditos.

### 0.2 Acessos e configurações que só você consegue conferir
- [ ] **Asaas sandbox:** chave de API do sandbox ativa na EC2 (`ASAAS_API_KEY`, `ASAAS_BASE_URL` de sandbox) e webhook do sandbox apontando para `https://api-hml.ensaia.ia.br/billing/webhook` com o mesmo `ASAAS_WEBHOOK_TOKEN`; fila de webhooks sem pausa. Conferir no painel se o sandbox aceita Pix e como simular o pagamento de um Pix (pelo painel ou pela API de sandbox).
- [ ] **OpenAI:** chave usada em HML com limite mensal de gasto configurado no painel.
- [ ] **AWS Polly:** a credencial IAM de HML tem `polly:SynthesizeSpeech`; vale para voz Neural também (mesma permissão).
- [ ] **Resend:** domínio de envio verificado e chegando na sua caixa (não no spam).
- [ ] **LangSmith:** ligado ou desligado em HML? Se ligado, as transcrições vão para lá.
- [ ] **AWS Budgets:** o alerta já estourou (US$ 12,75 previstos contra US$ 5). Decida o teto de HML durante o desenvolvimento e ajuste o orçamento.
- [ ] **Vercel:** projeto do front com `BACKEND_URL` de Preview/develop apontando para `api-hml` (já funciona, só confirmar que ninguém mudou).

**Seu tempo:** 2 a 4 h.

---

## Etapa 1 · A sessão não pode se perder (repos: back, web, ia)

Hoje uma queda de rede, um refresh ou uma falha no relatório faz perder a sessão inteira, sem
caminho de volta. É a primeira coisa a fechar porque todo o resto depende de conseguir testar
uma entrevista inteira.

- [ ] **1.1 Retomar após queda ou refresh (T05).** A transcrição é salva turno a turno no navegador; o back emite um token novo para uma sessão em andamento do mesmo dono dentro do teto de duração; o serviço de voz aceita retomar com os turnos anteriores; a tela distingue "microfone bloqueado" de "não deu para retomar".
- [ ] **1.2 Relatório com "Tentar de novo".** Falha no `/finish` não joga a transcrição fora; recarregar a página também consegue gerar o relatório.
- [ ] **1.3 Encerrar com o que houver.** Sessão parcial gera relatório a partir de 2 respostas; abaixo disso o crédito volta.
- [ ] **1.4 Sessões abandonadas.** Sessão `em_andamento` há mais de 1 h vira `abandonada` (job ou verificação na leitura), com devolução do crédito se não houve relatório.
- [ ] **1.5 Mensagens de erro do serviço de voz** sem o texto interno da exceção (`str(exc)` hoje vai para o navegador).
- [ ] **1.6 Rate limit por pessoa (T10).** IP real do usuário repassado pelo Next e aceito pelo Kotlin só vindo do proxy; limite de cadastro e login por IP que não trave todo mundo depois de 5 tentativas.
- [ ] **1.7 Serviço de voz sem travar (T21).** Chamadas de Whisper, LLM e Polly fora do event loop; duas sessões simultâneas não esperam uma pela outra; `/health` responde durante uma sessão.

**Como você testa no HML:** começar uma entrevista no celular, desligar o Wi-Fi por 30 s, religar, recarregar a página, continuar e receber o relatório. Abrir duas entrevistas em dois aparelhos ao mesmo tempo. Fazer 10 cadastros seguidos sem "muitas tentativas".

**Estimativa:** 12 a 20 h de trabalho · **seu tempo:** revisar 3 critérios e 3 PRs, testar (3 a 5 h).

---

## Etapa 2 · Entrevista em inglês, com roteiro e fim (repo principal: ia)

- [ ] **2.1 Prompts do entrevistador em inglês (T07)**, como recrutador de empresa estrangeira, ajustado à senioridade e ao estilo.
- [ ] **2.2 Transcrição em inglês:** Whisper com `language="en"` e instrução para transcrever literalmente (sem corrigir gramática nem apagar hesitações, senão o relatório não enxerga os erros).
- [ ] **2.3 Voz em inglês:** Polly Neural com a voz escolhida em D5.
- [ ] **2.4 Campo de senioridade** no formulário da vaga e no Ensaio (migration nova).
- [ ] **2.5 Resposta em português:** o entrevistador pede, em inglês, para repetir em inglês.
- [ ] **2.6 Roteiro (T08):** 6 a 8 perguntas (abertura, experiência, 2 ou 3 comportamentais, 1 da vaga, "do you have any questions for us?"), despedida e encerramento pelo próprio servidor.
- [ ] **2.7 Limites no servidor:** 25 min de relógio ou 20 turnos; tamanho máximo de áudio por turno.
- [ ] **2.8 Encerramento pelo servidor no front:** gera o relatório sem mostrar "A conexão caiu"; mostra "pergunta X de N".
- [ ] **2.9 Aviso antes de começar:** "a entrevista é em inglês, use fone, segure o botão para falar".
- [ ] **2.10 Aprendizado entre sessões (T29):** o front envia ao serviço de voz o que o avaliador aprendeu da sessão anterior (KB e perguntas sugeridas), para a 2ª não repetir a 1ª.

**Como você testa:** uma entrevista inteira em inglês sem apertar Encerrar; responder uma em português; ver a 2ª sessão explorar pontos fracos da 1ª.

**Estimativa:** 16 a 26 h · **seu tempo:** 4 a 6 h (inclui ouvir as vozes e fazer sessões).

---

## Etapa 3 · Relatório que vale R$ 49 (repos: ia, back, web)

- [ ] **3.1 Avaliação por pergunta (T09):** a pergunta, resumo do que você disse, nota, o que faltou e uma versão melhorada em inglês.
- [ ] **3.2 Seção "Seu inglês":** 3 a 5 erros reais tirados da transcrição, cada um com a correção.
- [ ] **3.3 Três prioridades** para a próxima sessão.
- [ ] **3.4 Avaliador em inglês**, escrevendo em português (prompts dos 6 pilares inclusive).
- [ ] **3.5 Persistir e mostrar:** coluna nova em `veredito`, contrato Kotlin ↔ Python atualizado, página de relatório nova (boa no celular).
- [ ] **3.6 Tempo do relatório:** medir; se passar de ~45 s, subir o timeout ou gerar de forma assíncrona com tela de "gerando seu relatório".
- [ ] **3.7 Modelo do avaliador:** testar se o `gpt-5-nano` corrige inglês bem; se não, um modelo maior só nos nós do relatório.
- [ ] **3.8 Calibração (T26):** 5 sessões reais suas, vagas diferentes; ajustar prompts até cada relatório ter pelo menos 3 observações específicas citando o que foi dito, e nada inventado.
- [ ] **3.9 Remover promessa falsa:** "Trechos marcados e sugestões de resposta" em `/precos` só volta se existir.

**Como você testa:** ler 5 relatórios como cliente. Pergunta de controle: você pagaria R$ 49 por três desses?

**Estimativa:** 14 a 22 h · **seu tempo:** 5 a 8 h (as 5 sessões e a leitura).

---

## Etapa 4 · Créditos e Pix no sandbox (repos: back, web)

- [ ] **4.1 Compra avulsa (T02):** `POST /billing/pacote/checkout` cria Asaas Checkout com Pix e cobrança única; valor e quantidade em `app_config` (R$ 49, 3 créditos).
- [ ] **4.2 Tabelas de compras e de movimentos de crédito**, com a venda sobrevivendo à exclusão da conta (`user_id` vira nulo, e-mail guardado no momento da compra).
- [ ] **4.3 Webhook do Pix:** credita uma única vez, mesmo com evento duplicado, fora de ordem ou com `CHECKOUT_PAID` e `PAYMENT_RECEIVED` chegando os dois. Registrar o payload real do sandbox.
- [ ] **4.4 Débito no início real da entrevista** (emissão do token de voz), não na criação da sessão. Quem trava no microfone não perde crédito.
- [ ] **4.5 Saldo em `GET /me`** e bloqueio `NO_CREDITS` (402) sem saldo.
- [ ] **4.6 Desligar o gate de assinatura** e as rotas de trial/cadência no MVP (sem apagar).
- [ ] **4.7 Job de limpeza de contas** ajustado para não apagar quem comprou créditos (ou proibido de agendar).
- [ ] **4.8 Front de compra (T03):** depois do cadastro, tela "3 simulações por R$ 49 no Pix"; retorno do checkout com polling do saldo; mensagem clara se demorar mais de 45 s; saldo no painel; saldo zero leva para comprar de novo.
- [ ] **4.9 "Já paguei" (T04):** botão que consulta o Asaas quando o webhook não chega. Em HML ajuda a não depender do sandbox.
- [ ] **4.10 Zerar os dados de HML** (decisão da Etapa 0) e semear `app_config` novo.

**Como você testa:** cadastrar, comprar, simular o Pix no sandbox, ver +3; reenviar o mesmo webhook pelo painel e continuar 3; fazer 3 sessões e ver o botão de comprar de novo; negar o microfone e o saldo não mudar.

**Estimativa:** 18 a 30 h · **seu tempo:** 4 a 6 h.

---

## Etapa 5 · Vitrine, fluxo simples e regras (repo: web)

- [ ] **5.1 Landing (T15) em `/`:** "Treine sua entrevista em inglês pra vaga gringa"; como funciona em 3 passos; exemplo real de relatório (print da Etapa 3); preço R$ 49 por 3 simulações no Pix; FAQ (é em inglês? quanto dura? e se a internet cair? reembolso?); CTA para criar conta. Leve, abrindo rápido no navegador do Instagram.
- [ ] **5.2 `/precos` antigo** removido ou redirecionado para a landing.
- [ ] **5.3 Fluxo enxuto (T23):** painel com saldo, "Nova simulação" e lista de relatórios; Objetivos, Competências e Assinatura escondidos; onboarding pede só vaga, descrição, senioridade e estilo.
- [ ] **5.4 Restos de mock:** sair do layout (`AuthProvider` mock, navegação decidida por dados de mock); rota `/dev/preview` fora do build.
- [ ] **5.5 Textos honestos:** remover "o primeiro ensaio é de graça" do cadastro e qualquer menção a trial.
- [ ] **5.6 Legal (T13):** páginas de termos, privacidade (voz processada e não guardada, OpenAI e AWS fora do Brasil, LangSmith se ligado, Pixel e cookies, direitos do titular) e reembolso; rodapé com razão social, CNPJ e contato; checkbox no cadastro que grava `consent_voice_at`. Rascunho meu, revisão sua.
- [ ] **5.7 Suporte (T20):** e-mail e WhatsApp no rodapé, na tela de erro da entrevista e no relatório.
- [ ] **5.8 Navegador do Instagram e iPhone (T18):** detectar o navegador embutido e oferecer "abrir no navegador"; destravar o áudio no clique de "Começar" (iOS); instruções de microfone por plataforma.

**Como você testa:** mandar o link `hml.ensaia.ia.br` para você mesmo por direct no Instagram e fazer o fluxo inteiro no iPhone e num Android.

**Estimativa:** 22 a 34 h · **seu tempo:** 5 a 8 h (revisar textos legais e testar no celular).

---

## Etapa 6 · Medição (repos: web, back)

- [ ] **6.1 UTMs e `fbclid`** da primeira visita guardados em cookie e gravados no usuário no cadastro.
- [ ] **6.2 Eventos de funil** no banco: cadastro, checkout iniciado, pago, sessão iniciada, sessão concluída (com o número da sessão).
- [ ] **6.3 Meta Pixel** com um pixel de teste em HML: PageView, CompleteRegistration, InitiateCheckout, Purchase (com `event_id`).
- [ ] **6.4 Consulta do funil** pronta (`funil.sql`): pagaram, terminaram a 1ª, fizeram a 2ª, por campanha, sem contar contas marcadas como internas.
- [ ] **6.5 Marcar contas internas** (as suas e de testes) para não entrarem na conta.

**Como você testa:** abrir a landing com `?utm_source=teste&utm_campaign=x`, fazer o fluxo inteiro duas vezes e ver 1/1/1 na campanha `x`; ver os eventos no Events Manager do Meta.

**Estimativa:** 8 a 14 h · **seu tempo:** 2 h.

---

## Etapa 7 · Custo, operação e infra do HML

- [ ] **7.1 Token de voz de uso único (T17)** compatível com a retomada da Etapa 1.
- [ ] **7.2 `/finish` restrito:** só sessão em andamento, transcrição com tamanho máximo, de preferência a acumulada pelo serviço de voz em vez da enviada pelo navegador.
- [ ] **7.3 Custo por sessão registrado:** segundos de áudio, caracteres sintetizados e tokens do entrevistador em `usage_log` (hoje `usageEvents` vai vazio).
- [ ] **7.4 Avisos para você:** e-mail a cada pagamento confirmado e a cada relatório que falhar.
- [ ] **7.5 Monitor externo** de `/health` da API e da voz, com alerta por e-mail.
- [ ] **7.6 Backup diário** do Postgres de HML para S3, com um restore testado.
- [ ] **7.7 `operacao.sql`:** saldo de um usuário, devolver crédito, sessões presas, funil do dia.
- [ ] **7.8 Capacidade da EC2:** medir memória durante uma sessão (`free -m`, `docker stats`); se sobrar menos de 100 MB, trocar para t3.small.
- [ ] **7.9 Nginx da voz:** conferir `proxy_read_timeout` de pelo menos 300 s e testar uma resposta de 90 s segurando o botão.
- [ ] **7.10 Liga e desliga do HML:** agendar para ficar ligado só nos horários em que você testa (ou aceitar o custo), para parar o alerta de orçamento.
- [ ] **7.11 Doc atualizada:** `mapa-completo.md`, endpoints, tabelas e o diagrama na página de arquitetura refletindo créditos, inglês e o fluxo novo.

**Estimativa:** 12 a 20 h · **seu tempo:** 2 a 4 h (os itens de AWS e Nginx que dependem do seu acesso).

---

## Etapa 8 · Teste de aceitação no HML (é aqui que você "só testa o produto")

Roteiro para fazer em dois aparelhos (iPhone e Android), um deles abrindo pelo Instagram. Se
algum passo pedir terminal, banco ou painel para funcionar, o item volta para a etapa dele.

| # | Passo | Esperado |
|---|---|---|
| 1 | Abrir `hml.ensaia.ia.br/?utm_source=teste&utm_campaign=aceite` pelo direct do Instagram | Landing carrega rápido; se o navegador embutido não deixar usar o microfone, aparece o aviso para abrir no navegador |
| 2 | Ler a landing | Entende o que é, o preço e como funciona sem rolar demais |
| 3 | Criar conta | Sem "muitas tentativas"; checkbox de consentimento; e-mail de verificação chega |
| 4 | Comprar 3 simulações | Checkout do Asaas com Pix; simular o pagamento no sandbox; voltar e ver saldo 3 em menos de 1 min |
| 5 | Configurar a vaga | Cargo, empresa, descrição, senioridade, estilo |
| 6 | Liberar o microfone | Instrução clara; se negar, saldo continua 3 |
| 7 | Fazer a entrevista | Em inglês, voz natural, 6 a 8 perguntas, termina sozinha com despedida; latência aceitável entre resposta e próxima pergunta |
| 8 | No meio, desligar o Wi-Fi 30 s e recarregar | Volta para a mesma entrevista e continua |
| 9 | Receber o relatório | Sai em menos de 1 min; análise por pergunta, seus erros de inglês corrigidos, 3 prioridades; saldo 2 |
| 10 | Dias depois, voltar e logar | Painel mostra saldo 2, relatórios anteriores e "Nova simulação" |
| 11 | Fazer a 2ª | O entrevistador explora o que foi fraco na 1ª |
| 12 | Gastar a 3ª e tentar mais uma | Leva para comprar de novo |
| 13 | Pedir suporte e excluir a conta | Contato visível; exclusão funciona; a compra continua registrada |
| 14 | Rodar o funil | `aceite`: 1 pagou, 1 terminou a 1ª, 1 fez a 2ª; você recebeu os e-mails de pagamento |
| 15 | Conferir o custo | `usage_log` mostra custo por sessão; bate com os painéis da OpenAI e da AWS |

**Seu tempo:** 4 a 6 h, em dois ou três dias.

---

## Resumo de esforço

| Etapa | Trabalho (com Claude) | Seu tempo (revisar e testar) |
|---|---|---|
| 0 · Decisões e acessos | n/a | 2 a 4 h |
| 1 · Sessão não se perde | 12 a 20 h | 3 a 5 h |
| 2 · Inglês, roteiro e fim | 16 a 26 h | 4 a 6 h |
| 3 · Relatório | 14 a 22 h | 5 a 8 h |
| 4 · Créditos e Pix | 18 a 30 h | 4 a 6 h |
| 5 · Vitrine, fluxo e regras | 22 a 34 h | 5 a 8 h |
| 6 · Medição | 8 a 14 h | 2 h |
| 7 · Custo, operação e infra | 12 a 20 h | 2 a 4 h |
| 8 · Teste de aceitação | n/a | 4 a 6 h |
| **Total** | **102 a 166 h** | **31 a 49 h** |

Com a implementação feita aqui e entregue por PR, o seu tempo vira revisar critérios, revisar PRs
e testar no celular. O ritmo real depende de quantas rodadas de revisão cabem na sua semana: cada
etapa pede pelo menos uma revisão de critérios e uma de PR.

## Ordem e dependências

```mermaid
flowchart LR
  E0["0 · Decisões e acessos"] --> E1["1 · Sessão não se perde"]
  E0 --> E4["4 · Créditos e Pix"]
  E1 --> E2["2 · Inglês, roteiro e fim"]
  E2 --> E3["3 · Relatório"]
  E4 --> E5["5 · Vitrine, fluxo e regras"]
  E3 --> E5
  E5 --> E6["6 · Medição"]
  E2 --> E7["7 · Custo, operação e infra"]
  E6 --> E8["8 · Teste de aceitação"]
  E7 --> E8
```

As Etapas 1 e 4 podem andar em paralelo depois da Etapa 0 (repos e telas diferentes). A Etapa 5
depende do relatório pronto porque a landing mostra um exemplo real dele.
