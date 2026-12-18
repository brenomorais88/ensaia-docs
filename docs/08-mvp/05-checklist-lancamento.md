# 05 · Checklist antes de ligar o anúncio

<p class="verificado">Verificado em 2026-12-15 contra ensaia-back <code>6ea7376</code> (<code>fix/reconcile-past-due-desde-vencimento</code>), ensaia-web <code>9cefe1e</code> (<code>feature/regularizar-cobranca</code>) e ensaia-ia <code>e0dcf13</code> (<code>feature/fase-3-avaliador-multiagente</code>). Ambiente descrito: HML.</p>

Marque item por item, em produção, com o celular na mão. Se algum falhar, o anúncio espera.

## A. Verificações que só você consegue fazer (hoje estão "não verificado")

- [ ] **V1 · Nginx da voz.** Na EC2: `sudo nginx -T | grep -A15 voz`. Precisa ter `proxy_http_version 1.1`, `proxy_set_header Upgrade $http_upgrade`, `proxy_set_header Connection "upgrade"` e `proxy_read_timeout` de pelo menos 300s.
- [ ] **V2 · WebSocket público.** `VOICE_SERVICE_PUBLIC_WS_URL` do back aponta para um `wss://` que responde. Teste: abrir uma sessão em HML pelo celular em 4G.
- [ ] **V3 · Silêncio longo.** Numa sessão, segurar o botão falando por 90 s. A conexão não pode cair.
- [ ] **V4 · Tempo do relatório.** Em 5 sessões, anotar quanto o `/finish` demora. Precisa ficar com folga abaixo de 60 s (`ensa-ia-back/src/main/kotlin/br/com/ensaia/Application.kt:73-83`).
- [ ] **V5 · Custo real.** Depois de 5 sessões, conferir nos painéis da OpenAI e da AWS o custo por sessão. Anotar no `06-decisoes.md`.
- [ ] **V6 · Rate limit corrigido.** Depois do T10: 10 cadastros seguidos de aparelhos e redes diferentes, nenhum recebe "muitas tentativas".
- [ ] **V7 · Memória da EC2.** `free -m` e `docker stats` durante uma sessão. Se a memória disponível ficar abaixo de 100 MB, trocar para t3.small.
- [ ] **V8 · LangSmith.** Confirmar se `LANGSMITH_TRACING` está ligado em produção. Se estiver, as transcrições vão para lá e isso precisa estar na política de privacidade.
- [ ] **V9 · Limite na OpenAI.** Limite mensal de gasto configurado no painel da OpenAI.
- [ ] **V10 · Latência por turno.** Do soltar o botão até ouvir a próxima pergunta: anotar em 10 turnos no 4G. Acima de ~5 s a conversa deixa de parecer conversa.
- [ ] **V11 · Whisper literal.** Fale de propósito 3 frases com erro de inglês e confira se a transcrição manteve os erros (senão o relatório não consegue corrigi-los).

## B. Pagamento e créditos

- [ ] Conta Asaas de produção aprovada, chave Pix cadastrada.
- [ ] Webhook de produção configurado no painel do Asaas, com token diferente do de HML, e a fila de webhooks sem pausa.
- [ ] Pix real de R$ 49 pago por você: crédito de 3 aparece em menos de 1 minuto.
- [ ] O mesmo evento reenviado pelo painel do Asaas não gera crédito duplicado.
- [ ] Você recebeu o e-mail de "pagamento confirmado".
- [ ] Com saldo zero, a tela leva para comprar de novo.
- [ ] Reembolso de teste feito pelo painel do Asaas e procedimento anotado.

## C. A entrevista

- [ ] Sessão completa em inglês, do cumprimento à despedida, sem você apertar Encerrar.
- [ ] Respondendo em português, o entrevistador pede para repetir em inglês.
- [ ] Wi-Fi desligado no meio: ao voltar, a sessão continua e o relatório sai.
- [ ] Refresh no meio: a sessão continua.
- [ ] Relatório com falha simulada: "Tentar de novo" funciona sem perder a sessão.
- [ ] Microfone negado: a mensagem explica como liberar e o crédito não é gasto (depende do débito só no início real da entrevista, T02).
- [ ] Duração máxima respeitada (encerra sozinha no limite) sem mostrar "A conexão caiu".
- [ ] `/finish` chamado direto com transcrição inventada e gigante é recusado.
- [ ] O custo da sessão aparece no `usage_log`.

## D. Dispositivos (fluxo inteiro: anúncio → landing → cadastro → Pix → sessão → relatório)

- [ ] iPhone, Safari
- [ ] iPhone, abrindo o link dentro do Instagram
- [ ] Android, Chrome
- [ ] Android, abrindo o link dentro do Instagram
- [ ] Desktop, Chrome
- [ ] Quando o navegador do Instagram não deixa usar o microfone, aparece o aviso para abrir no navegador.

## E. Relatório

- [ ] Leu 5 relatórios como se fosse cliente: cada um tem análise por pergunta, correções de inglês com trechos reais e 3 prioridades.
- [ ] Nenhum relatório inventa algo que a pessoa não disse.
- [ ] Você pagaria R$ 49 por três desses. (Se hesitar, não lance.)

## F. Medição

- [ ] Link do anúncio com UTMs (`utm_source`, `utm_campaign`, `utm_content`).
- [ ] Meta Events Manager recebendo PageView, CompleteRegistration, InitiateCheckout e Purchase do domínio de produção.
- [ ] SQL do funil rodado em produção com os seus testes: mostra pagos, 1ª concluída e 2ª concluída por campanha.
- [ ] Seus usuários de teste marcados para sair da contagem.

## G. Legal e confiança

- [ ] Termos, privacidade e reembolso publicados e linkados no rodapé e no cadastro.
- [ ] Razão social, CNPJ e e-mail de contato no rodapé.
- [ ] Checkbox de consentimento no cadastro; `consent_voice_at` gravado.
- [ ] Nenhum texto promete o que não existe ("primeiro ensaio grátis", "trechos marcados", preço antigo, avaliação de pronúncia).
- [ ] Aviso de cookies e Meta Pixel citado na política de privacidade.
- [ ] NFS-e sendo emitida pelo Asaas a cada venda; contador confirmou CNAE e regime.
- [ ] WhatsApp ou e-mail de suporte visível na landing, no erro da entrevista e no relatório.

## H. Operação

- [ ] Monitor externo de `/health` da API e da voz, com alerta no seu e-mail.
- [ ] Alerta de billing na AWS.
- [ ] Backup do banco rodou hoje e o restore foi testado uma vez.
- [ ] `docs/mvp/operacao.sql` testado: ver saldo, devolver crédito, achar sessão presa.
- [ ] Você sabe o que fazer se: o webhook não chegar, a sessão travar, o relatório falhar, alguém pedir reembolso. Procedimento de uma linha para cada um.

## I. Anúncio

- [ ] Domínio verificado no Business Manager.
- [ ] Textos revisados contra as políticas do Meta (categoria especial "Emprego"; nada de "você está procurando vaga?").
- [ ] Criativos mostram o produto real (tela da entrevista e do relatório).
- [ ] Orçamento: R$ 500 em 30 dias, limite diário configurado.
- [ ] Você clicou no próprio anúncio pelo celular e fez o fluxo inteiro.
