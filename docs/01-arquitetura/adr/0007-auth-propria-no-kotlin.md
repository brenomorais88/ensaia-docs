# ADR 0007 · Autenticação própria no Kotlin; front trata o token como opaco

- **Status:** Aceita
- **Data da decisão:** não registrada (`backend-spec.md`, seção 0)
- **Registrada em:** 2026-10-16

## Contexto

O projeto quer independência total do backend, sem depender de um vendor externo de identidade. O envio de e-mail transacional
(verificação, redefinição de senha) já estava resolvido via Resend.

## Decisão

Autenticação **própria** no Ktor:

- **Senhas** com argon2id; política: mínimo 10 caracteres e bloqueio de uma lista de senhas óbvias.
- **Access token:** JWT HS256, ~15 min. **Refresh token:** opaco (256 bits), ~30 dias, guardado só como hash SHA-256, **rotativo**.
- **Detecção de reuso:** reapresentar um refresh já rotacionado revoga todas as sessões do usuário.
- **Rate limit** de 5 tentativas / 15 min por IP e por e-mail em `register`, `login` e `forgot-password`.
- Tokens de verificação de e-mail (24 h) e de redefinição de senha (30 min) são de uso único e guardados com hash.
- E-mail não verificado **não bloqueia** o login; o front decide a UI com `emailVerifiedAt`.

No front, o token de sessão fica em **cookie httpOnly** e é tratado como **opaco**: o front nunca decodifica o JWT. As chamadas
passam pelo proxy `/api/backend/[...path]`, que injeta o `Authorization: Bearer`.

## Alternativas consideradas

- **Vendor de identidade (Cognito, Auth0, Clerk, Supabase…):** descartado pela independência pretendida.

## Consequências

- Responsabilidade total por segurança de credenciais, reset de senha e revogação.
- O rate limit é **em memória**: vale para uma instância só; com mais de uma, os contadores não se compartilham.
- Sem login social: o botão "Continuar com o Google" mockado foi removido do front.
- O `getMeServer()` do front não renova o token no servidor; só o cliente faz refresh ([fluxo 2](../fluxos.md)).
- O hard delete (`DELETE /me`) é irreversível e sem confirmação de senha no backend (a critério do front).

## Fontes

- `ensaia-back › specs/backend-spec.md`, `specs/fase-1-criterios.md`
