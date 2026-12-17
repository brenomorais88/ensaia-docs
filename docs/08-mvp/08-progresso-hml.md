# Progresso do MVP em HML

<p class="verificado">Atualizado em 2026-12-17. Controle de execução do <a href="07-plano-hml.md">Plano para fechar o MVP em HML</a>: o plano diz <b>o que</b> fazer; esta página diz <b>onde cada item está</b>.</p>

**Como atualizar:** a cada item que muda de estado, trocar o status na tabela da etapa, preencher a coluna "Onde" (PR, commit ou quem confirmou) e acrescentar uma linha no Histórico, no fim da página. Um item só vira ✅ quando o código está mergeado em `develop`, publicado no HML e o teste da etapa passou, ou, para itens seus, quando você confirmou.

**Legenda:** ⬜ não iniciado · 🟡 em andamento · 🔵 em revisão (PR aberto) · ✅ concluído · ⛔ bloqueado

## Visão geral

| Etapa | Itens | ✅ | Status | Próximo passo |
|---|---|---|---|---|
| 0 · Decisões e acessos | 9 | 1 | 🟡 | Você conferir os acessos da 0.2 |
| 1 · Sessão não se perde | 8 | 0 | 🔵 | Critérios no PR #18 do back esperando merge; implementação só com o seu ok |
| 2 · Roteiro e fim | 8 | 0 | ⬜ | Escrever critérios |
| 3 · Relatório | 6 | 0 | ⬜ | Escrever critérios |
| 4 · Assinatura no cartão e no Pix | 11 | 0 | ⬜ | Depende da 0.2 (Asaas sandbox com Pix) |
| 5 · Landing, regras e acabamento | 7 | 0 | ⬜ | Depois das etapas 3 e 4 |
| 6 · Funil mínimo | 3 | 0 | ⬜ | Depois da etapa 4 |
| 7 · Custo, logs, operação e infra | 12 | 0 | ⬜ | 7.1 e 7.2 entraram nos critérios da etapa 1 |
| 8 · Teste de aceitação | 17 | 0 | ⬜ | Último |

---

## Etapa 0 · Decisões e acessos

| # | Item | Status | Onde / observação |
|---|---|---|---|
| 0.1 | Decisões do MVP | ✅ | Fechadas em 17/12, ver [Decisões](06-decisoes.md) |
| 0.2a | Asaas sandbox: chave na EC2, webhook para `api-hml` com o token certo, fila sem pausa, Pix habilitado, como simular um Pix | ⬜ | Só você confere |
| 0.2b | OpenAI: limite mensal de gasto | ⬜ | Só você confere |
| 0.2c | AWS Polly: `polly:SynthesizeSpeech` na credencial do HML | ⬜ | Só você confere |
| 0.2d | Resend: domínio verificado, e-mail fora do spam | ⬜ | Só você confere |
| 0.2e | LangSmith: plano Developer sem cartão | ⬜ | Só você confere |
| 0.2f | AWS Budgets em US$ 5 | ⬜ | Só você confere |
| 0.2g | Vercel: `BACKEND_URL` de develop apontando para `api-hml` | ⬜ | Só você confere |
| 0.2h | Porta 8080 da EC2 fechada no security group | ⬜ | Necessário para confiar no `X-Real-IP` do rate limit (item 1.7) |

## Etapa 1 · A sessão não se perde

Critérios: `specs/fase-mvp-1-criterios.md` no ensaia-back, [PR #18](https://github.com/brenomorais88/ensaia-back/pull/18) (aprovados por você em 17/12, merge pendente).

| # | Item | Status | Onde / observação |
|---|---|---|---|
| 1.1 | Retomar depois de queda ou refresh | ⬜ | |
| 1.2 | Relatório com "Tentar de novo" | ⬜ | |
| 1.3 | Relatório a partir de 2 respostas; abaixo, devolve a sessão | ⬜ | |
| 1.4 | Sessão só conta quando a entrevista começa | ⬜ | |
| 1.5 | Sessão parada vira abandonada e devolve a sessão | ⬜ | Prazo pelos critérios: 25 min + 5 min de folga |
| 1.6 | Erros amigáveis; microfone bloqueado ≠ falha ao retomar | ⬜ | |
| 1.7 | Rate limit por IP (20 por IP e 5 por e-mail a cada 15 min) | ⬜ | Depende da 0.2h |
| 1.8 | Duas sessões ao mesmo tempo sem travar a voz | ⬜ | |

Nota: existe um rascunho do código do back (branch local `feature/fase-mvp-1-sessao`, sem commit) feito antes da sua liberação. Aguarda você decidir se segue ou se é descartado.

## Etapa 2 · Roteiro e fim

| # | Item | Status | Onde / observação |
|---|---|---|---|
| 2.1 | Roteiro de 6 a 8 perguntas com despedida | ⬜ | |
| 2.2 | Servidor encerra no fim do roteiro, 25 min ou 20 turnos | ⬜ | |
| 2.3 | Front mostra "pergunta X de N" e trata o encerramento | ⬜ | |
| 2.4 | Whisper em português, transcrição literal | ⬜ | |
| 2.5 | Senioridade no formulário e no prompt | ⬜ | |
| 2.6 | 2ª sessão usa o que foi aprendido na 1ª | ⬜ | |
| 2.7 | Aviso antes de começar | ⬜ | |
| 2.8 | Voz Camila (Neural opcional) | ⬜ | |

## Etapa 3 · Relatório

| # | Item | Status | Onde / observação |
|---|---|---|---|
| 3.1 | Análise por pergunta | ⬜ | |
| 3.2 | Três prioridades para a próxima sessão | ⬜ | |
| 3.3 | Banco, contrato Kotlin↔Python e página nova do relatório | ⬜ | |
| 3.4 | Tempo do relatório e timeout | ⬜ | |
| 3.5 | `gpt-5-nano` dá conta? | ⬜ | |
| 3.6 | Calibração com 5 sessões suas | ⬜ | |

## Etapa 4 · Assinatura no cartão e no Pix

| # | Item | Status | Onde / observação |
|---|---|---|---|
| 4.1 | Preços: R$ 39 / R$ 99 / R$ 312 | ⬜ | |
| 4.2 | Trial desligado por configuração | ⬜ | |
| 4.3 | Checkout com cartão ou Pix | ⬜ | Depende da 0.2a |
| 4.4 | Tratar `PAYMENT_RECEIVED` | ⬜ | |
| 4.5 | Renovação no Pix | ⬜ | |
| 4.6 | Gravar o período da assinatura | ⬜ | |
| 4.7 | Webhooks fora de ordem | ⬜ | |
| 4.8 | Reconciliação sem assinatura local | ⬜ | |
| 4.9 | Teste completo no sandbox | ⬜ | |
| 4.10 | Corrigir `BillingReconcileRouteTest` | ⬜ | |
| 4.11 | Saldo de sessões visível | ⬜ | |

## Etapa 5 · Landing, regras e acabamento

| # | Item | Status | Onde / observação |
|---|---|---|---|
| 5.1 | Landing em `/` | ⬜ | |
| 5.2 | Preços iguais aos do back | ⬜ | |
| 5.3 | Sem mock e sem `/dev/preview` | ⬜ | |
| 5.4 | Termos, privacidade, reembolso, CNPJ, consentimento | ⬜ | Rascunho meu, revisão sua |
| 5.5 | Cadastro sem trial e sem "grátis" | ⬜ | |
| 5.6 | Contato de suporte visível | ⬜ | |
| 5.7 | iPhone e Android | ⬜ | |

## Etapa 6 · Funil mínimo

| # | Item | Status | Onde / observação |
|---|---|---|---|
| 6.1 | Eventos no banco | ⬜ | |
| 6.2 | Consulta pronta do funil | ⬜ | |
| 6.3 | Contas internas marcadas | ⬜ | |

## Etapa 7 · Custo, logs, operação e infra

| # | Item | Status | Onde / observação |
|---|---|---|---|
| 7.1 | Token de voz de uso único | ⬜ | Coberto pelos critérios da etapa 1 |
| 7.2 | Relatório só de sessão em andamento e com tamanho máximo | ⬜ | Coberto pelos critérios da etapa 1 |
| 7.3 | Custo por sessão registrado | ⬜ | |
| 7.4 | Logs: LangSmith, sem SSH, sem dado pessoal | ⬜ | |
| 7.5 | E-mails de alerta para você | ⬜ | |
| 7.6 | Monitor externo da API e da voz | ⬜ | |
| 7.7 | Backup diário com restore testado | ⬜ | |
| 7.8 | Consultas prontas de operação | ⬜ | |
| 7.9 | Memória da EC2 | ⬜ | |
| 7.10 | Nginx da voz com timeout de 300 s | ⬜ | |
| 7.11 | Liga e desliga agendado do HML | ⬜ | |
| 7.12 | Documentação e diagramas atualizados | ⬜ | |

## Etapa 8 · Teste de aceitação

Os 17 passos estão no [plano](07-plano-hml.md). Marcar aqui cada passo que passou, com aparelho e data.

| Passo | iPhone | Android | Computador | Observação |
|---|---|---|---|---|
| 1 · Landing | ⬜ | ⬜ | ⬜ | |
| 2 · Criar conta | ⬜ | ⬜ | ⬜ | |
| 3 · Assinar no cartão | ⬜ | ⬜ | ⬜ | |
| 4 · Objetivo e vaga | ⬜ | ⬜ | ⬜ | |
| 5 · Microfone | ⬜ | ⬜ | ⬜ | |
| 6 · Entrevista | ⬜ | ⬜ | ⬜ | |
| 7 · Queda de Wi-Fi | ⬜ | ⬜ | ⬜ | |
| 8 · Relatório | ⬜ | ⬜ | ⬜ | |
| 9 · 2ª sessão | ⬜ | ⬜ | ⬜ | |
| 10 · Competências | ⬜ | ⬜ | ⬜ | |
| 11 · Pix | ⬜ | ⬜ | ⬜ | |
| 12 · Renovar, atrasar, regularizar | ⬜ | ⬜ | ⬜ | |
| 13 · Trocar plano e cancelar | ⬜ | ⬜ | ⬜ | |
| 14 · Cota esgotada | ⬜ | ⬜ | ⬜ | |
| 15 · Exportar e excluir conta | ⬜ | ⬜ | ⬜ | |
| 16 · Esqueci a senha | ⬜ | ⬜ | ⬜ | |
| 17 · Funil, custo e logs | ⬜ | ⬜ | ⬜ | |

---

## Histórico

| Data | O que mudou |
|---|---|
| 2026-12-17 | Decisões do MVP fechadas (0.1 ✅) |
| 2026-12-17 | Critérios da etapa 1 escritos e aprovados; PR #18 aberto no ensaia-back |
| 2026-12-17 | Página de progresso criada |
