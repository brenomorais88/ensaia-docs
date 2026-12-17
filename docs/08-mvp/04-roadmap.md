# 04 · Roadmap em fases

<p class="verificado">Verificado em 2026-12-15 contra ensaia-back <code>6ea7376</code> (<code>fix/reconcile-past-due-desde-vencimento</code>), ensaia-web <code>9cefe1e</code> (<code>feature/regularizar-cobranca</code>) e ensaia-ia <code>e0dcf13</code> (<code>feature/fase-3-avaliador-multiagente</code>). Ambiente descrito: HML.</p>

Fases pequenas, cada uma com um resultado que dá para verificar, na ordem de execução.
Compatível com o seu SDD: cada fase abre com `specs/fase-mvp-N-criterios.md` no repo principal da
fase (o prefixo `mvp` evita colisão com as fases já numeradas do back e do Python). Sequência de
sempre: critérios → PARAR para revisão → implementação → testes → Insomnia (se mudou rota) →
marcar concluído.

Ordem pensada assim: primeiro o que é incerto (a qualidade do produto em inglês), porque sem ela
não há criativo nem motivo para alguém voltar; depois o que é conhecido (pagamento, que reaproveita
o checkout que já existe); por último o que só faz sentido com o resto pronto (medição, produção,
anúncio).

---

## Fase MVP-0 · Coisas que não são código (começar esta semana)

- T25 · abrir/validar conta Asaas de produção da B8 Tecnologia e cadastrar a chave Pix
- T01 · responder `06-decisoes.md`
- T24 (parte 1) · criar Business Manager e conta de anúncios, verificar o domínio `ensaia.ia.br`
- T18 (parte 1) · teste exploratório de 1 h: abrir `hml.ensaia.ia.br` pelo link num direct do Instagram, no iPhone e no Android, e tentar fazer uma entrevista. O resultado diz se o fluxo precisa mandar a pessoa para o navegador antes de pagar
- Se D8 = pré-venda: landing simples + link de pagamento Pix do Asaas no ar (fase extra, ~10 h, antes da MVP-1)

**Pronto quando:** Asaas aprovado (ou em análise com prazo conhecido), decisões D1 a D5 e D8
respondidas, conta de anúncio ativa, resultado do teste no Instagram anotado.

## Fase MVP-1 · Não perder o cliente (repos: front, back, ensaia-ia)

- T05 · retomar sessão após queda ou refresh; relatório com retry; mensagem de erro amigável
- T10 · rate limit por pessoa (problema confirmado no código)
- T21 · serviço de voz sem bloquear o event loop

**Verificação:** em HML, começar uma sessão, desligar o Wi-Fi por 30 s, religar, recarregar a
página, continuar e receber o relatório. Forçar o Python a devolver erro no `/veredito` e
conseguir gerar o relatório pelo "Tentar de novo". Fazer 10 cadastros seguidos sem 429. Duas sessões simultâneas sem uma esperar a outra.

## Fase MVP-2 · Entrevista em inglês (repo principal: ensaia-ia)

- T07 · prompts, voz, STT e avaliador em inglês; senioridade

**Verificação:** uma sessão local completa em inglês; resposta em português é redirecionada; o
relatório sai em português avaliando o inglês.

## Fase MVP-3 · Roteiro, fim e teto de custo (repo principal: ensaia-ia)

- T08 · roteiro de 6 a 8 perguntas, encerramento, 25 min ou 20 turnos no máximo
- T17 · token de uso único, `/finish` restrito, custo estimado por sessão no `usage_log`, alertas de gasto
- Revisitar T05: a retomada precisa voltar à posição certa no roteiro e conviver com o token de uso único (regra de tempos descrita em T05)

**Verificação:** a sessão termina sozinha com despedida; uma segunda conexão com o mesmo token é
recusada, e a retomada da MVP-1 continua funcionando com um token novo; `/finish` com transcrição gigante ou sessão não iniciada é recusado; a linha de `usage_log` mostra custo de voz diferente de
zero.

## Fase MVP-4 · Relatório que vale R$ 49 (repos: ensaia-ia, back, front)

- T09 · relatório por pergunta, seção "seu inglês", prioridades
- T26 · 5 sessões reais suas e ajuste de prompt

**Verificação:** 5 relatórios lidos como cliente; cada um com pelo menos 3 observações específicas
citando o que foi dito; tempo para gerar o relatório anotado (p95 abaixo do timeout).

## Fase MVP-5 · Créditos e Pix no back (repo: back)

- T02 · compra avulsa no Pix, saldo, débito e devolução, assinatura desligada

**Verificação:** no sandbox do Asaas, pagar o Pix e ver +3 créditos; reenviar o mesmo webhook e o
saldo continuar 3; criar duas sessões em paralelo com saldo 1 e só uma passar; apagar a conta e a
compra continuar registrada.

## Fase MVP-6 · Compra e fluxo enxuto no front (repo: front)

- T03 · comprar, saldo, recompra
- T23 · painel simples, esconder o que não é MVP, tirar mocks

**Verificação:** de ponta a ponta em HML com Pix de sandbox: cadastro → compra → sessão →
relatório → saldo 2 → nova sessão → saldo 1.

## Fase MVP-7 · Vitrine e regras (repo: front)

- T13 · termos, privacidade, reembolso, identificação da empresa, consentimento de voz
- T15 · landing
- T20 · contato

**Verificação:** landing abre em menos de 3 s no 4G do celular, dentro do Instagram; links legais
no rodapé; `consent_voice_at` preenchido depois do cadastro.

## Fase MVP-8 · Medição (repos: front, back)

- T16 · UTMs, eventos de funil, Pixel, SQL do funil

**Verificação:** abrir a landing com `?utm_source=teste&utm_campaign=x`, cadastrar, pagar no
sandbox, fazer 2 sessões; o SQL do funil mostra 1/1/1 para a campanha `x`; o Meta Events Manager
mostra os eventos.

## Fase MVP-9 · Produção e operação (infra)

- T11 · produção (conforme D4)
- T19 · alertas, backup, SQL de operação
- T18 (parte 2) · Instagram e iPhone, conforme o teste da MVP-0

**Verificação:** `/health` dos dois serviços em produção; alerta de queda chega no seu e-mail;
restore do backup testado; e-mail de "pagamento recebido" chega.

## Fase MVP-10 · Ensaio geral e lançamento

- T12 · R$ 49 de verdade, 5 dispositivos, queda de rede de propósito
- `05-checklist-lancamento.md` inteiro
- T24 (parte 2) · criativos gravados do produto real, campanha no ar

**Pronto quando:** o checklist está todo marcado. Aí liga o anúncio.

---

## Depois do lançamento (P2, primeira semana)

T04 conciliação sem webhook, T27 Conversions API, T28
lembrete da 2ª sessão, T29 contexto da 1ª sessão na 2ª, T30 currículo, T31 teste de assinatura.
