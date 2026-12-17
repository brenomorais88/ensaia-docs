# Design system

!!! info "Esqueleto, com a marca já documentada"
    Marca, cores e tipografia abaixo vêm de `assets/logo/readme.md`. Tokens e componentes do front ainda precisam ser documentados.

## Marca

Um símbolo só: silhueta orgânica (o **blob**) com o canto inferior esquerdo recolhido, a origem da fala. Sem miolo, gradiente, sombra
ou 3D. Orientação fixa: não girar nem espelhar.

| Papel | Cor | Hex |
|---|---|---|
| Terracota (símbolo em fundo claro) | <span style="display:inline-block;width:1em;height:1em;background:#C15B3D;vertical-align:middle"></span> | `#C15B3D` |
| Coral (símbolo em fundo escuro) | <span style="display:inline-block;width:1em;height:1em;background:#F0876B;vertical-align:middle"></span> | `#F0876B` |
| Oliva (secundária) | <span style="display:inline-block;width:1em;height:1em;background:#6B7C4F;vertical-align:middle"></span> | `#6B7C4F` |
| Tinta (wordmark em fundo claro) | <span style="display:inline-block;width:1em;height:1em;background:#2E2A26;vertical-align:middle"></span> | `#2E2A26` |
| Creme (wordmark em fundo escuro) | <span style="display:inline-block;width:1em;height:1em;background:#FFF7F0;border:1px solid #ccc;vertical-align:middle"></span> | `#FFF7F0` |
| Fundo claro da marca | <span style="display:inline-block;width:1em;height:1em;background:#FAF3EA;border:1px solid #ccc;vertical-align:middle"></span> | `#FAF3EA` |
| Fundo escuro da marca | <span style="display:inline-block;width:1em;height:1em;background:#24211E;vertical-align:middle"></span> | `#24211E` |

**Tipografia da marca:** Familjen Grotesk 700, tracking −0,045 em, caixa baixa (fallback: Archivo 700). Os SVGs de lockup usam
`<text>`; para arte final imutável, use os PNGs de lockup.

**Mínimos:** lockup horizontal 96 px de largura; símbolo isolado 16 px; margem livre de 40% da altura do símbolo.

**Arquivos:** `assets/logo/` na raiz do workspace e `ensaia-web › public/logo/` (`svg/`, `png/` em 1024 px, `favicon/`).

## A escrever

- **Tokens do front** (`src/design-tokens.ts`): cores de texto, bordas, `brand`, `olive`; espaçamento; tipografia. Os valores de fundo/superfície/texto já existem lá.
- **Componentes:** `primitives` (Card, Pill, OrganicBlob…), `domain` (ObjetivoCard, SkillCard, ScoreHero…), `layout`, `charts`.
- **Padrões:** estado vazio, tela escura da entrevista (`#2E2A26`), mobile (`BottomTabBar`).
- **Fontes realmente carregadas no front** (hoje Geist, General Sans, Inter e JetBrains Mono; a Familjen Grotesk precisa ser conferida).

!!! warning "Dois sistemas de design no workspace"
    `Ensa.ia-mvp/_ds/modernist-…` (vermelho `#ec3013`, Archivo, raio zero, grid duro) **não é a marca**: parece um sistema padrão
    gerado pelo Claude Design. A fonte de verdade é a marca acima e `design-tokens.ts`. Ver [`DOC-07`](../07-backlog/backlog.md).
