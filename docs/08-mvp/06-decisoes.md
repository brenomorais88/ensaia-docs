# 06 · Decisões que só você pode tomar

<p class="verificado">Verificado em 2026-12-15 contra ensaia-back <code>6ea7376</code> (<code>fix/reconcile-past-due-desde-vencimento</code>), ensaia-web <code>9cefe1e</code> (<code>feature/regularizar-cobranca</code>) e ensaia-ia <code>e0dcf13</code> (<code>feature/fase-3-avaliador-multiagente</code>). Ambiente descrito: HML.</p>

D1 a D5 e D8 bloqueiam a implementação (D8 porque pode mudar a ordem do roadmap inteiro). Para cada uma: opções, minha recomendação e por quê.
Escreva a resposta embaixo de cada item.


## Respostas de 17/12/2026 (valem sobre as recomendações abaixo)

| # | Decisão do Breno |
|---|---|
| D1 | **Cobrança recorrente**, com planos Mensal, Trimestral e Anual (o modelo de assinatura que já existe). Pix avulso de R$ 49 sai do escopo. |
| D2 | **Entrevista e relatório em português.** Versão bilíngue fica para depois do MVP. |
| D3 | **Nada é apagado nem escondido:** assinatura, trial, cadências, competências e múltiplos objetivos precisam funcionar no MVP. |
| D4 | HML primeiro; PROD só depois de tudo validado e testado. |
| D5 | Qualquer voz em português (a Camila, atual, serve). |
| D6 | Currículo fora do MVP (recomendação aceita). |
| D7 | Reembolso integral em 7 dias (recomendação aceita). |
| D8 | Landing será construída, mas lançada junto com o MVP. Sem pré-venda. |
| D9 | 6 a 8 perguntas, 15 a 20 min, teto de 25 min ou 20 turnos, apertar-pra-falar (recomendação aceita). |
| D10 | Regra de contagem aceita. |
| D11 | **Sem anúncio por enquanto:** fora do escopo. |
| Créditos | Assinatura dá 30 sessões por mês de calendário em todos os planos; pacotes avulsos somam sessões que não expiram. |
| Pacotes avulsos | **Fora do MVP.** Quando vierem: vários pacotes, todos configuráveis (sessões e preço); ponto de partida 3 sessões por R$ 19; podem ser comprados e usados sem assinatura; consumo depois da cota do plano (primeiro o que expira). |
| Trial | **Sem trial no MVP**, nem no cartão nem no Pix. O código do trial fica, desligado por configuração. |
| Pagamento | Cartão e Pix na assinatura. |
| Preços | Mensal R$ 39, Trimestral R$ 99, Anual R$ 312 (os valores de `/precos`). |
| Senioridade | Campo mantido no formulário da vaga. |
| LangSmith | Ligado em HML se não houver custo; se houver, desligado, mas com outro jeito de ver os logs. |
| AWS Budgets | Teto mantido em US$ 5; ajuste manual se necessário. |

---

## D1 · Como cobrar os R$ 49

| Opção | Esforço | Prós | Contras |
|---|---|---|---|
| **A. Asaas Checkout com Pix avulso integrado** (créditos caem sozinhos pelo webhook) | ~16 h back + 8 h front | Acesso imediato depois do Pix; reaproveita o checkout e o webhook que já existem; mede tudo | Mais trabalho |
| B. Link de pagamento criado no painel do Asaas e crédito manual quando você vir o pagamento | ~4 h | Rápido de fazer | Comprador de anúncio, às 22h, espera horas pelo acesso; você vira o gargalo; o funil fica manual |
| C. Manter a assinatura e só trocar para Pix | não se aplica | n/a | Assinatura recorrente no Pix exige o cliente pagar todo mês manualmente; não é o que o MVP quer testar |

**Recomendação: A.** A compra por impulso vinda de anúncio morre se o acesso não for imediato, e a
maior parte do código já existe.

**Sua decisão:**

## D2 · Idioma da entrevista e do relatório

| Opção | Comentário |
|---|---|
| **A. Entrevista em inglês, relatório em português** | Quem treina para vaga gringa ainda pensa e decide em português; a correção do inglês fica mais clara explicada em português |
| B. Tudo em inglês | Mais "imersivo", mas o feedback sobre o próprio inglês fica mais difícil de absorver |
| C. Pessoa escolhe | Mais trabalho e mais um passo no onboarding |

**Recomendação: A.** O código em português continua no repositório; o MVP só troca prompts, voz e
STT.

**Sua decisão:**

## D3 · O que fazer com a assinatura e com o resto do app

**Recomendação:** desligar (esconder telas e rotas de assinatura, trial e cadência) sem apagar
código; esconder competências e múltiplos objetivos. Se o MVP validar, você decide depois se a
recompra vira assinatura.

**Sua decisão:**

## D4 · Onde roda a produção

| Opção | Custo mensal | Esforço | Risco |
|---|---|---|---|
| **A. Promover a EC2 atual (HML) a produção, com backup diário para S3** e testar tudo localmente daqui pra frente | o atual | baixo | Você fica sem HML; um deploy ruim afeta clientes |
| B. Nova EC2 de produção, igual à de HML | dobra | médio | Mais coisa para manter |
| C. Fase 9 como planejada (EC2 + RDS) | maior | alto | Trabalho que não ajuda a validar |

**Recomendação: A, trocando para t3.small se a verificação V7 do checklist mostrar memória
apertada.** Para 5 a 30 clientes em 30 dias, um ambiente bem monitorado e com backup é suficiente.

**Sua decisão (17/12/2026):** deixar tudo redondo e validado em HML primeiro; só depois de testado sobe para PROD, como ambiente separado.

## D5 · Voz do entrevistador em inglês

| Opção | Comentário |
|---|---|
| A. Polly Standard (como hoje, trocando a voz) | Mais barata; soa robótica em inglês |
| **B. Polly Neural** | Bem mais natural; custo por sessão ainda baixo (confirme na V5) |
| C. TTS da OpenAI | Natural; outro fornecedor na conta de custo |

**Recomendação: B.** A naturalidade é parte do que se vende; ouça uma amostra de cada antes de fechar.
O custo do MVP inteiro é pequeno perto dos R$ 500 de anúncio.

**Sua decisão:**

---

## D6 · Currículo entra no MVP?

**Recomendação: não no lançamento.** Vaga, descrição e senioridade já personalizam a entrevista.
Se entrar, que seja um campo de texto colado (T30, ~3 h), nunca upload de PDF (mais trabalho e
mais dado pessoal para declarar na LGPD).

**Sua decisão:**

## D7 · Reembolso e direito de arrependimento

O CDC (art. 49) dá 7 dias para desistir de compra feita fora do estabelecimento. Opções:
- **A. Reembolso integral em 7 dias se nenhuma simulação foi usada; depois de usar, reembolso
  proporcional às não usadas.** Precisa estar escrito antes da compra.
- B. Reembolso integral em 7 dias, sem perguntas. Mais simples, mais generoso, e com 5 a 10
  clientes o impacto é pequeno.

**Recomendação: B durante o teste.** Remove objeção na compra e você aprende o motivo de cada
pedido. Não sou advogado; confirme o texto da política antes de publicar.

**Sua decisão:**

## D8 · Como encurtar o prazo de 3 a 5 meses

Pelas estimativas (`03-backlog.md`), o lançamento provável fica em fim de março (15 h/semana) ou
fim de maio (8 h/semana). Duas alavancas:

1. **Corte extra de escopo (~30 h a menos).** Relatório mais simples (por pergunta, sem seção de
   inglês separada), landing de uma tela só, medição só com UTM + SQL (Pixel depois), retomada de
   sessão sem retomar (só salvar a transcrição e gerar o relatório do que houve). Risco: relatório
   mais fraco reduz a chance de a pessoa voltar para a 2ª.
2. **Pré-venda enquanto constrói.** Em 2 a 3 semanas, pôr no ar a landing + link de pagamento Pix
   do Asaas, dizendo com clareza "acesso a partir de DD/MM, reembolso garantido". Valida já a parte
   mais incerta (desconhecido paga R$ 49 por anúncio?) com parte da verba. Exige entregar na data
   prometida e devolver o dinheiro de quem pedir. Tem uma tensão com o roadmap: a landing
   da pré-venda vai ao ar antes de existir relatório em inglês para mostrar, então ela usa um
   exemplo de relatório montado por você, marcado como exemplo.

**Recomendação:** considere seriamente a 2. Ela testa o maior risco cedo, combina com a sua regra de
validar demanda antes de construir tudo, e a resposta muda o que vale a pena construir. Se não
quiser pré-venda, use a 1.

**Sua decisão:**

## D9 · Formato da entrevista

**Recomendação:** 6 a 8 perguntas, 15 a 20 minutos, teto técnico de 25 minutos ou 20 turnos;
apertar-pra-falar continua (é mais robusto em rede móvel do que detecção automática de voz).

**Sua decisão:**

## D10 · Como contar o critério de validação

Fechar antes de ligar o anúncio, para não mudar a régua depois:
- "Desconhecido" = qualquer pagante que não seja você, família ou amigos (marque essas contas).
- "Terminar a 1ª" = sessão com relatório gerado e pelo menos 4 respostas.
- "Fazer a 2ª" = segunda sessão com relatório gerado, em até 30 dias da compra.

Consequência: a resposta final só sai 30 a 60 dias depois de ligar o anúncio.

## D11 · A conta do anúncio fecha?

R$ 500 em 30 dias dá cerca de R$ 16 por dia. Com esse volume o Meta não consegue otimizar
para compra (precisa de dezenas de conversões por semana); a campanha vai rodar
principalmente com otimização para cliques ou cadastros. Para 5 compras, a taxa de clique para
compra precisa ficar perto de 1% a 2%, dependendo do custo por clique que você conseguir.
Decida antes: se na metade do mês houver 0 ou 1 compra, você muda criativo e público,
concentra a verba ou encerra? Anote o critério para não decidir no calor.

**Sua decisão:**

---

## Números para anotar quando existirem

- Custo real por sessão (V5): ______
- Tempo p95 do relatório (V4): ______
- Memória livre na EC2 durante uma sessão (V7): ______
