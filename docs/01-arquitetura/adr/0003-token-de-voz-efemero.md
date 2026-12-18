# ADR 0003 · Token de voz efêmero e conexão direta com o Python

- **Status:** Aceita
- **Data da decisão:** não registrada (anterior à implementação da integração de voz)
- **Registrada em:** 2026-10-16

## Contexto

O áudio da entrevista precisa trafegar em tempo real por WebSocket. Duas restrições se chocam:

- O token de sessão do usuário fica em **cookie httpOnly** e o front o trata como **opaco** (nunca decodifica o JWT). Código do
  navegador não consegue lê-lo, então não pode abrir um WebSocket apresentando-o.
- Chaves de LLM e AWS **nunca** podem ir para o navegador, e passar o áudio pelo Kotlin adicionaria um salto desnecessário.

## Decisão

1. O front chama `POST /tentativas/:id/voice-token` no Kotlin (autenticação normal). O Kotlin valida a posse, exige que a
   Tentativa esteja `criada`, marca `em_andamento` e devolve `{token, wsUrl}`.
2. O token é `tentativaId:userId:exp:hmac`, assinado com HMAC e um segredo (`VOICE_TOKEN_SECRET`) **compartilhado só entre
   Kotlin e Python**. TTL de **15 minutos**.
3. O navegador abre o WebSocket **direto no Python** (`/interview?token=…`). O Python valida assinatura e validade sem consultar
   o Kotlin a cada mensagem.
4. Ao terminar, é o **front** quem chama `POST /tentativas/:id/finish` no Kotlin com a transcrição acumulada. O contrato do
   `/finish` não mudou.
5. Contexto da vaga (`vagaTitulo`, `vagaDescricao`, `estiloEntrevistador`) **não** vai no token: o front o envia na primeira
   mensagem `start` do WebSocket.

## Alternativas consideradas

- **Python validar o JWT do usuário:** exigiria expor o token ao JS ou compartilhar o segredo de sessão.
- **Proxy do áudio pelo Kotlin:** salto extra e carga de streaming no serviço de negócio.
- **Python chamar o Kotlin para finalizar:** o front já tem a transcrição e é quem sabe quando o usuário encerrou.

## Consequências

- O modelo de autenticação de usuário continua inteiramente no Kotlin. A comunicação nova fica atrás de um segredo simples,
  no mesmo espírito do `INTERNAL_JOBS_TOKEN`.
- O token não pode ser revogado antes de expirar (15 min).
- O token trafega na **query string** do WebSocket, que servidores e proxies costumam registrar em log. Vale conferir se o
  Nginx registra a URL completa (ver [backlog](../../07-backlog/backlog.md)).
- O Python não confia no front para o resultado: o veredito só nasce no `/finish`, que passa pelo Kotlin.

## Fontes

- `ensaia-ia › specs/plano-arquitetura.md`, `specs/fase-2-criterios.md`
- `ensaia-back › specs/integracao-voz-criterios.md`, `security/VoiceToken.kt`
