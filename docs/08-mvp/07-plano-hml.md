# Plano para fechar o MVP em HML

<p class="verificado">Verificado em 2026-12-17 contra ensaia-back <code>b03b48d</code>, ensaia-web <code>cd468d9</code> e ensaia-ia <code>a2192de</code> (todos na <code>develop</code>). Ambiente: HML. Reescrito com as <a href="06-decisoes.md">decisões de 17/12</a>.</p>

**Objetivo:** abrir `hml.ensaia.ia.br` no celular ou no computador e fazer tudo sem terminal,
banco ou painel:

1. entrar pela landing;
2. criar conta e começar o trial de 7 dias (cartão ou Pix);
3. fazer entrevistas em português que terminam sozinhas, com relatório útil;
4. usar objetivos, ensaios e competências;
5. virar assinante, comprar um pacote avulso, trocar de plano, cancelar.

**O MVP, como decidido em 17/12:**

- **Planos:** assinatura recorrente Mensal (R$ 39), Trimestral (R$ 99) e Anual (R$ 312), com trial de 7 dias.
- **Pagamento:** cartão ou Pix.
- **Sessões:** 30 por mês na assinatura, mais pacotes avulsos que não expiram.
- **Idioma:** entrevista e relatório em português.
- **Escopo do app:** todas as funções atuais continuam no ar (objetivos, competências, assinatura, LGPD).
- **Landing:** lançada junto com o MVP.
- **Sem anúncio.**

**Fora deste plano:** PROD, versão bilíngue, anúncio e revisão jurídica final.

**Como cada item vira código:**

1. Critérios em `specs/fase-mvp-N-criterios.md` no repo principal da etapa, e você revisa.
2. Implementação e testes, entregues por PR para a `develop`.
3. O CI faz o deploy em HML e você testa lá.
4. A documentação é atualizada no mesmo PR.

---

## Ponto de partida (conferido em 17/12)

| O quê | Estado |
|---|---|
| API, voz e front em HML | ✅ no ar |
| WebSocket em `voz-hml` | ✅ conexão chega ao serviço; falta testar com voz real |
| Assinatura no cartão com trial (checkout Asaas, webhook, reconciliação, cancelar, trocar cadência, regularizar) | ✅ existe; precisa de teste ponta a ponta no sandbox |
| Objetivos, ensaios, competências, LGPD, esqueci senha, verificação de e-mail | ✅ existem; precisam de teste em HML |
| Entrevista em português com voz Camila | ✅ existe; nunca testada do começo ao fim |
| Pix na assinatura, pacotes avulsos | 🔴 não existem |
| Preços | 💥 back cobra R$ 99,90 em tudo; `/precos` mostra R$ 39/33/26 |

---

## Etapa 0 · Decisões e acessos que faltam

### 0.1 Decisões ainda abertas

Assumo a recomendação de cada uma se você não disser o contrário.

- [ ] **Pacote avulso:** quantas sessões e qual preço? Recomendo 3 sessões por R$ 19, no Pix e no cartão.
- [ ] **Ordem de consumo:** recomendo gastar primeiro a cota do plano, depois o pacote.
- [ ] **Pacote sem assinatura:** quem não assina (ou cancelou) pode comprar e usar pacote? Recomendo que sim, porque a pessoa pagou.
- [ ] **Trial no Pix:** com Pix ninguém deixa um meio de pagamento guardado, então qualquer cadastro ganharia 7 dias e 30 sessões de graça. Recomendo limitar o trial a 2 sessões para todos (ou só para quem escolhe Pix).
- [ ] **Cota dos planos longos:** trimestral e anual também com 30 por mês de calendário? Recomendo que sim, como o código já faz.
- [ ] **Senioridade** no formulário da vaga (estava na definição original): recomendo manter, é barato.

### 0.2 Acessos para conferir (só você)

- [ ] **Asaas sandbox:**
  - chave ativa na EC2;
  - webhook apontando para `api-hml.ensaia.ia.br/billing/webhook` com o token certo;
  - fila de webhooks sem pausa;
  - Pix habilitado no sandbox;
  - descobrir como simular o pagamento de um Pix.
- [ ] **OpenAI:** limite mensal de gasto configurado.
- [ ] **AWS Polly:** permissão `polly:SynthesizeSpeech` na credencial do HML.
- [ ] **Resend:** domínio verificado e e-mail chegando fora do spam.
- [ ] **LangSmith:** conta no plano Developer **sem cartão cadastrado**. Assim fica no limite grátis de 5 mil traces por mês e não cobra nada; passando disso, os traces param.
- [ ] **AWS Budgets:** fica em US$ 5. Hoje a previsão é de US$ 12,75 por mês com o HML ligado 24 h, então o alerta vai continuar disparando até a Etapa 7.
- [ ] **Vercel:** `BACKEND_URL` do ambiente de develop apontando para `api-hml`.

**Seu tempo:** 2 a 4 h.

---

## Etapa 1 · A sessão não pode se perder (repos: back, web, ia)

- [ ] **1.1** Retomar depois de queda ou refresh. A transcrição fica salva turno a turno, um token novo é emitido para a sessão em andamento e o serviço de voz continua de onde parou.
- [ ] **1.2** Relatório com "Tentar de novo", sem perder a transcrição. Recarregar a página também gera o relatório.
- [ ] **1.3** Encerrar com o que houver: relatório a partir de 2 respostas; abaixo disso a sessão volta para a cota (ou para o pacote).
- [ ] **1.4** A sessão só conta quando a entrevista começa de fato (token de voz emitido), não quando é criada. Quem trava no microfone não perde sessão.
- [ ] **1.5** Sessão parada há mais de 1 h vira abandonada e devolve a sessão, se não teve relatório.
- [ ] **1.6** Erros do serviço de voz como mensagem amigável; a tela distingue "microfone bloqueado" de "não deu para retomar".
- [ ] **1.7** Rate limit por pessoa. Hoje são 5 cadastros ou logins a cada 15 min, somando todo mundo.
- [ ] **1.8** Serviço de voz não trava com duas sessões ao mesmo tempo.

**Teste:** desligar o Wi-Fi no meio, recarregar e continuar. Duas entrevistas em dois aparelhos. 10 cadastros seguidos.

**Estimativa:** 12 a 20 h · **seu tempo:** 3 a 5 h.

---

## Etapa 2 · Entrevista com roteiro e fim (repo principal: ia)

- [ ] **2.1** Roteiro de 6 a 8 perguntas: abertura, experiência, 2 ou 3 comportamentais, 1 específica da vaga e "tem alguma pergunta para nós?". Termina com despedida.
- [ ] **2.2** O servidor encerra a conexão ao fim do roteiro, aos 25 min ou aos 20 turnos. Tamanho máximo de áudio por turno.
- [ ] **2.3** O front trata o encerramento do servidor sem mostrar "A conexão caiu" e mostra "pergunta X de N".
- [ ] **2.4** Whisper com `language="pt"` e transcrição literal (sem corrigir o que a pessoa disse).
- [ ] **2.5** Campo de senioridade no formulário e no Ensaio, usado no prompt.
- [ ] **2.6** A 2ª sessão do mesmo objetivo usa o que o avaliador aprendeu na 1ª: hoje isso é gerado e guardado, mas nunca chega à entrevista.
- [ ] **2.7** Aviso antes de começar: use fone, segure o botão para falar, dura cerca de 15 a 20 min.
- [ ] **2.8** Voz: manter a Camila. Opcional: testar a versão Neural, mais natural e ainda barata.

**Teste:** uma entrevista inteira que termina sozinha; a 2ª do mesmo objetivo explorando o que foi fraco na 1ª.

**Estimativa:** 8 a 14 h · **seu tempo:** 3 a 5 h.

---

## Etapa 3 · Relatório que vale a assinatura (repos: ia, back, web)

- [ ] **3.1** Análise por pergunta: o que a pessoa disse, nota, o que faltou e um exemplo de resposta melhor. Isso também entrega o "trechos marcados e sugestões de resposta" que `/precos` promete.
- [ ] **3.2** Três prioridades para a próxima sessão.
- [ ] **3.3** Salvar no banco, ajustar o contrato entre Kotlin e Python e fazer a página nova do relatório, boa no celular. As 6 notas de competência continuam.
- [ ] **3.4** Medir o tempo do relatório. Se passar de ~45 s, subir o timeout de 60 s ou gerar em segundo plano com uma tela de espera.
- [ ] **3.5** Testar se o `gpt-5-nano` dá conta da análise por pergunta; se não, um modelo maior só nesses nós.
- [ ] **3.6** Calibrar com 5 sessões suas até cada relatório ter 3 ou mais observações específicas citando o que foi dito, sem nada inventado.

**Teste:** ler 5 relatórios como cliente: isso faz alguém voltar para a 2ª?

**Estimativa:** 12 a 20 h · **seu tempo:** 5 a 8 h.

---

## Etapa 4 · Assinatura, Pix e pacotes funcionando de ponta a ponta (repos: back, web)

O que já existe precisa ser testado de verdade. O que falta é Pix e pacote avulso.

**Preços e planos**
- [ ] **4.1** Preços novos no banco: Mensal R$ 39,00, Trimestral R$ 99,00, Anual R$ 312,00. Mesmo valor em `/precos`, `/selecionar-plano` e no checkout.
- [ ] **4.2** Textos de trial corretos: "7 dias grátis" só para quem nunca assinou; ex-assinante vê "assinar".

**Pix na assinatura**
- [ ] **4.3** Checkout com cartão **ou** Pix. Primeiro confirmar no sandbox se o Asaas Checkout aceita Pix em cobrança recorrente; se não aceitar, criar a assinatura Pix direto pela API do Asaas e mostrar o QR Code numa tela nossa.
- [ ] **4.4** Tratar `PAYMENT_RECEIVED`, o evento que o Pix gera. Hoje só `PAYMENT_CONFIRMED` (cartão) ativa a assinatura.
- [ ] **4.5** Renovação no Pix: a cada ciclo chega uma cobrança nova. E-mail com o link de pagamento e aviso no app; atraso cai no fluxo de regularização que já existe.
- [ ] **4.6** Trial com Pix, conforme a decisão da Etapa 0.

**Ciclo da assinatura**
- [ ] **4.7** Gravar `current_period_start` e `current_period_end`. Hoje nunca são gravados, então uma renovação que falha sem webhook passa despercebida.
- [ ] **4.8** Webhooks fora de ordem não podem desfazer um estado mais novo, por exemplo um cancelamento chegando depois de um pagamento.
- [ ] **4.9** Testar no sandbox, um por um: trial → ativo, renovação, atraso → regularizar → ativo, trocar cadência, cancelar, recontratar.
- [ ] **4.10** Corrigir o teste que falha na reconciliação (`BillingReconcileRouteTest`).

**Pacotes avulsos**
- [ ] **4.11** Comprar pacote (Pix ou cartão, cobrança única); valor e quantidade de sessões configuráveis no banco.
- [ ] **4.12** Tabelas de compras e de movimentos de sessão; o webhook credita uma única vez, mesmo com evento duplicado.
- [ ] **4.13** As sessões do pacote não expiram e são consumidas depois da cota do plano.
- [ ] **4.14** A venda continua registrada mesmo se a conta for excluída; o job de limpeza não apaga quem comprou pacote.
- [ ] **4.15** Telas: saldo (cota do mês + pacote) no painel e no perfil; botão "comprar mais sessões" quando a cota acabar.

**Teste:** trial no cartão e no Pix; virar ativo; renovar; atrasar e regularizar; trocar de plano; cancelar; comprar pacote e usar depois de esgotar a cota.

**Estimativa:** 22 a 36 h · **seu tempo:** 5 a 8 h.

---

## Etapa 5 · Landing, regras e acabamento (repo: web)

- [ ] **5.1** Landing em `/`: o que é, como funciona em 3 passos, exemplo real de relatório, planos e preços, trial de 7 dias, perguntas frequentes e botão de criar conta. Fica pronta em HML e vai ao ar junto com o MVP.
- [ ] **5.2** `/precos` vira uma seção da landing ou uma página com os mesmos valores do back.
- [ ] **5.3** Restos de mock fora do código (a navegação hoje decide com dados de mock); `/dev/preview` fora do build. Nenhuma função é escondida.
- [ ] **5.4** Termos de uso, privacidade (voz processada e não guardada; OpenAI, AWS e LangSmith como operadores fora do Brasil; direitos do titular) e reembolso de 7 dias. Rodapé com razão social, CNPJ e contato. Checkbox no cadastro que fica registrado. Rascunho meu, revisão sua.
- [ ] **5.5** Corrigir o texto do cadastro ("o primeiro ensaio é de graça" vira a regra real do trial).
- [ ] **5.6** Contato de suporte (e-mail e WhatsApp) no rodapé, no erro da entrevista e no relatório.
- [ ] **5.7** Celular: Safari no iPhone (liberar o áudio no clique de "Começar") e Chrome no Android; instruções de microfone por plataforma.

**Teste:** fluxo inteiro no iPhone, no Android e no computador.

**Estimativa:** 18 a 28 h · **seu tempo:** 5 a 8 h.

---

## Etapa 6 · Funil mínimo (repo: back)

Sem anúncio, então nada de Pixel. Só o suficiente para você ver o que acontece com quem entra.

- [ ] **6.1** Eventos no banco: cadastro, trial iniciado, assinatura ativa, pacote comprado, sessão iniciada, sessão concluída (com o número da sessão).
- [ ] **6.2** Consulta pronta do funil (cadastro → trial → 1ª sessão → 2ª sessão → pagou), sem contar as contas internas.
- [ ] **6.3** Marcar as suas contas e as de teste como internas.

**Estimativa:** 3 a 6 h · **seu tempo:** 1 h.

---

## Etapa 7 · Custo, logs, operação e infra

- [ ] **7.1** Token de voz de uso único, sem quebrar a retomada.
- [ ] **7.2** O passo que gera o relatório só aceita sessão em andamento e transcrição com tamanho máximo.
- [ ] **7.3** Custo de cada sessão registrado (áudio, voz e tokens). Hoje vai vazio, e é isso que vai dizer se 30 sessões por mês cabem em R$ 39.
- [ ] **7.4** Logs:
  - LangSmith ligado, sem cartão, para ver cada passo dos agentes;
  - logs dos três serviços acessíveis sem SSH, com o CloudWatch Logs no plano grátis ou um comando documentado;
  - nenhum dado pessoal nos logs.
- [ ] **7.5** E-mail para você a cada assinatura nova, pagamento, falha de pagamento e relatório que falhar.
- [ ] **7.6** Monitor externo da saúde da API e da voz, com alerta.
- [ ] **7.7** Backup diário do banco de HML, com um restore testado.
- [ ] **7.8** Consultas prontas de operação: assinatura e saldo de um usuário, devolver sessão, sessões presas.
- [ ] **7.9** Medir a memória da EC2 numa sessão; trocar para t3.small só se apertar (o custo sobe).
- [ ] **7.10** Nginx da voz com timeout de pelo menos 300 s; testar uma resposta de 90 s.
- [ ] **7.11** Liga e desliga agendado do HML nos horários em que você não testa, para aproximar o custo do teto de US$ 5.
- [ ] **7.12** Documentação e diagramas atualizados com o modelo novo.

**Estimativa:** 10 a 16 h · **seu tempo:** 2 a 4 h.

---

## Etapa 8 · Teste de aceitação (você só testa o produto)

No iPhone, no Android e no computador. Se algum passo exigir terminal, banco ou painel para funcionar, o item volta para a etapa de origem.

| # | Passo | Esperado |
|---|---|---|
| 1 | Abrir `hml.ensaia.ia.br` | Landing rápida, com planos e preços certos |
| 2 | Criar conta | Sem "muitas tentativas"; checkbox de consentimento; e-mail de verificação chega e o link funciona |
| 3 | Começar o trial no cartão (sandbox) | Volta para o app com o trial ativo |
| 4 | Criar objetivo e vaga | Cargo, empresa, descrição, senioridade e estilo |
| 5 | Liberar o microfone | Instrução clara; se negar, nenhuma sessão é gasta |
| 6 | Fazer a entrevista | Em português, termina sozinha com despedida, sem demora entre as perguntas |
| 7 | Derrubar o Wi-Fi e recarregar | Continua a mesma entrevista |
| 8 | Receber o relatório | Em menos de 1 min, com análise por pergunta e prioridades |
| 9 | 2ª sessão do mesmo objetivo | O entrevistador explora o que foi fraco na 1ª |
| 10 | Ver competências | Notas e evolução das duas sessões |
| 11 | Repetir com outra conta usando Pix | Trial conforme a regra; pagar o Pix no sandbox ativa a assinatura |
| 12 | Simular renovação, atraso e regularização | Fluxo de regularizar funciona e libera o acesso |
| 13 | Trocar de plano e cancelar | Estado e textos corretos no perfil |
| 14 | Esgotar a cota e comprar pacote | Saldo do pacote aparece e é usado |
| 15 | Exportar dados e excluir conta | Funciona; a venda continua registrada |
| 16 | Esqueci a senha | E-mail chega, redefine e entra |
| 17 | Funil, custo e logs | Funil mostra as duas contas; custo por sessão registrado; dá para ver os traces no LangSmith e os logs sem SSH |

**Seu tempo:** 4 a 6 h, em dois ou três dias.

---

## Esforço

| Etapa | Trabalho (feito aqui) | Seu tempo |
|---|---|---|
| 0 · Decisões e acessos | n/a | 2 a 4 h |
| 1 · Sessão não se perde | 12 a 20 h | 3 a 5 h |
| 2 · Roteiro e fim | 8 a 14 h | 3 a 5 h |
| 3 · Relatório | 12 a 20 h | 5 a 8 h |
| 4 · Assinatura, Pix e pacotes | 22 a 36 h | 5 a 8 h |
| 5 · Landing, regras e acabamento | 18 a 28 h | 5 a 8 h |
| 6 · Funil mínimo | 3 a 6 h | 1 h |
| 7 · Custo, logs, operação e infra | 10 a 16 h | 2 a 4 h |
| 8 · Teste de aceitação | n/a | 4 a 6 h |
| **Total** | **85 a 140 h** | **30 a 49 h** |

## Ordem

```mermaid
flowchart LR
  E0["0 · Decisões e acessos"] --> E1["1 · Sessão não se perde"]
  E0 --> E4["4 · Assinatura, Pix e pacotes"]
  E1 --> E2["2 · Roteiro e fim"]
  E2 --> E3["3 · Relatório"]
  E3 --> E5["5 · Landing, regras e acabamento"]
  E4 --> E5
  E4 --> E6["6 · Funil mínimo"]
  E2 --> E7["7 · Custo, logs, operação e infra"]
  E5 --> E8["8 · Teste de aceitação"]
  E6 --> E8
  E7 --> E8
```

As Etapas 1 e 4 podem andar juntas logo depois da Etapa 0. A landing (5) espera o relatório
novo (3) para mostrar um exemplo real.
