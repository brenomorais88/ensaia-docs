# ADR 0001 · Voz em cascata em vez da OpenAI Realtime

- **Status:** Aceita
- **Data da decisão:** não registrada (anterior à implementação do `ensaia-ia`, setembro de 2026)
- **Registrada em:** 2026-10-16

## Contexto

O plano original era a Realtime API da OpenAI (voz-a-voz unificada), testada nos spikes descartáveis
`ensa-ia-voz-spike` e `ensa-ia-voz-spikeV2`. O custo medido nos spikes foi de cerca de **US$ 0,71 por sessão de 15 minutos**.
Para um produto de assinatura de R$ 99,90 por mês com cota de 30 sessões, esse custo comprometia a margem.

## Decisão

Uma **cascata turno a turno**, em que cada fala do usuário passa por três etapas:

1. **STT:** Whisper (`whisper-1`, OpenAI).
2. **LLM:** agente entrevistador com `gpt-5-nano` (OpenAI).
3. **TTS:** Amazon Polly **Standard**, voz `Camila` (pt-BR).

A interação é **apertar para falar**: o usuário segura o botão e solta ao terminar. Não há detecção automática de fim de fala
nem tratamento de interrupção.

Custo estimado da cascata: cerca de **US$ 0,076 por sessão de 15 minutos**, ordem de grandeza menor.

## Alternativas consideradas

- **OpenAI Realtime (voz-a-voz):** melhor naturalidade e latência, mas ~9× mais cara.
- **TTS da OpenAI:** mais caro que o Polly nas medições.
- **STT/TTS self-hosted:** só faz sentido com volume alto.
- **Bedrock ou Azure:** sem vantagem de custo identificada.

## Consequências

- **Custo previsível e baixo.** Os números precisam ser revalidados com dados reais: o custo da conversa ao vivo não é
  rastreado hoje (`usageEvents` chega vazio ao `/finish`), então a cota de 30 sessões segue sendo uma aposta.
- **Latência percebida** pela soma das três etapas. Já foi relatada em testes em HML e não foi medida.
- **Voz robótica** da engine Standard do Polly (relatado em HML). A engine Neural custa um pouco mais.
- Sem interrupção: o entrevistador não pode ser cortado no meio da fala.
- Dois pontos de falha a mais por turno (STT e TTS); um erro num turno não derruba a conexão ([fluxo 3](../fluxos.md)).

## Fontes

- `ensaia-ia › specs/plano-arquitetura.md`, `specs/fase-2-criterios.md`
- `ensa-ia-voz-spikeV2` (medição de custo)
