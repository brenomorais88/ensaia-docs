# Como manter esta documentação

## O que vive aqui e o que vive nos repos

| Aqui (`ensaia-docs`) | Nos repos de código |
|---|---|
| O que atravessa serviços ou muda devagar: arquitetura, fluxos, decisões (ADRs), contratos entre serviços, design system, backlog | Critérios de aceite (`specs/*-criterios.md`, o fluxo SDD), README de setup, `CLAUDE.md`, prompts (`app/prompts/*.md`), migrations |
| Referências que **espelham** o código (endpoints, modelos, tabelas), com data de verificação | O código em si, que é a fonte de verdade |

Os `specs/` continuam nos repos: fazem parte do ciclo de desenvolvimento (critério → código → teste)
e copiá-los para cá criaria duas fontes que divergem. Aqui, linke ou resuma com a referência exata.

## Regras

1. **Português do Brasil.** Termos técnicos consagrados ficam em inglês (webhook, token, endpoint).
2. **Toda página técnica começa com o selo "Verificado em"**, com a data e o commit/branch conferidos:

    ```markdown
    <p class="verificado">Verificado em 2026-10-16 contra ensaia-back <code>2ac34fc</code> (<code>feature/reconciliacao-cobranca</code>).</p>
    ```

3. **Backlog em um lugar só:** [`07-backlog/backlog.md`](07-backlog/backlog.md). Não crie listas de
   pendências em outros arquivos; linke para lá.
4. **Decisão fechada vira ADR.** Não reabra sem motivo novo; se reabrir, crie um ADR que substitui o
   anterior e marque o antigo como *Substituída*.
5. **Diagramas:** Mermaid dentro do `.md`. Diagramas de infraestrutura AWS são SVG gerados por
   `tools/gerar-diagramas-aws.py` com os [ícones oficiais da AWS](https://aws.amazon.com/architecture/icons/).
6. **Nunca registre segredos, IPs de servidor ou chaves.** Nomes de variáveis de ambiente podem
   (e devem) aparecer; valores nunca.
7. **Referência de código:** use o nome do repositório GitHub e o caminho: `ensaia-back › src/main/kotlin/…`.
   O mapa entre pasta local e repositório está no [README](https://github.com/brenomorais88/ensaia-docs).

## Como cada tipo de página envelhece

| Tipo | Ritmo | Como atualizar |
|---|---|---|
| ADR | Quase nunca | Só criar novo |
| Visão geral / fluxos | A cada mudança de arquitetura | Revisar quando um serviço, integração ou segredo compartilhado mudar |
| Endpoints / modelos / tabelas | A cada PR que mexe em rota, DTO ou migration | Reconferir contra o código e atualizar o selo |
| Backlog | Toda semana | Mover itens para "Resolvido" com a data, nunca apagar sem rastro |

## Publicar o site (opcional, ainda não feito)

O site é gerado com `mkdocs build`. Como a doc descreve infraestrutura e segurança, **não publique
em um endereço aberto**. Opções gratuitas que mantêm acesso restrito:

- **Vercel** (a conta do projeto já existe): importar o repo, build `pip install -r requirements.txt && mkdocs build`,
  saída `site`. Use a proteção de deployment da Vercel (login) para limitar o acesso.
- **GitHub Pages**: gratuito para repositório **público**; para repositório privado exige plano pago do GitHub.

Confira os limites de cada plano no momento de publicar; eles mudam.
