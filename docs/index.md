# Ensa.ia — Documentação

Treino de entrevistas por voz com IA, em português do Brasil. O aluno cria um **Objetivo**
(a vaga ou carreira que quer conquistar), define **Ensaios** (variações da entrevista) e faz
**Tentativas** (cada sessão de voz). Ao concluir uma Tentativa, recebe um **Veredito**: nota,
pontos fortes e fracos, feedback e a nota de 6 competências.

## Por onde começar

<div class="grid cards" markdown>

- **Como as peças se encaixam**

    [Visão geral da arquitetura](01-arquitetura/visao-geral.md) ·
    [Fluxos](01-arquitetura/fluxos.md) ·
    [Infraestrutura AWS](01-arquitetura/aws.md)

- **Por que foi feito assim**

    [Decisões (ADRs)](01-arquitetura/adr/index.md)

- **API do backend**

    [Endpoints](03-back/endpoints.md) ·
    [Modelos](03-back/modelos.md) ·
    [Tabelas](03-back/tabelas.md)

- **O que falta fazer**

    [Backlog único](07-backlog/backlog.md)

</div>

## Mapa da documentação

| Seção | Estado |
|---|---|
| [Arquitetura](01-arquitetura/index.md) | Escrita (visão geral, fluxos, AWS, 12 ADRs) |
| [Back](03-back/index.md) | Referência escrita (endpoints, modelos, tabelas); narrativa a escrever |
| [Backlog](07-backlog/index.md) | Escrito (fonte única) |
| [Visão do produto](00-visao/index.md) · [Front](02-front/index.md) · [IA](04-ia/index.md) · [Design system](05-design-system/index.md) · [Operação](06-operacao/index.md) | Esqueleto: o índice de cada uma lista o que falta escrever e onde está a fonte |

!!! info "Datas de verificação"
    Cada página técnica traz a data e os commits contra os quais foi conferida. Se for muito
    antiga, desconfie. Veja [Como manter esta doc](convencoes.md).
