# Triagem, chat e geração — MOD-06

Coordena estágios fixos de dúvidas, resumo/triagem, geração e adaptação.
Consome [onboarding](onboarding.md), [RAG](rag.md), catálogo e disponibilidade
por contratos. MOD-04 continua proprietário da publicação.

## Fluxos e limites

| Fluxo | Sequência |
|---|---|
| Dúvida | Autorizar titular → recuperar trechos pertinentes → responder em português com fontes rastreáveis ou abster-se. |
| Geração inicial | Autorizar → resumir snapshot → aplicar triagem → recuperar referências e candidatos → gerar JSON → validar/publicar. |
| Adaptação explícita | Revalidar snapshot, versão-base e dia → repetir triagem aplicável → exigir evidência pertinente → publicar versão nova quando válida. |
| Acompanhamento | Consultar estado pelo ID, cancelar quando aplicável e preservar execução e consumo em replay. |

Triagem separa `DADOS_INSUFICIENTES`, `BLOQUEADO_POR_SEGURANCA` e
`ELEGIVEL_PARA_GERACAO`. Falha de rede, cota, timeout ou saída inválida fica
no estado técnico da execução. A política v3 admite desconhecidos na
geração inicial com aviso na ficha; alertas graves e contradições
continuam conforme as regras acadêmicas. O LLM sinaliza, e o backend
aplica bloqueios determinísticos e valida as referências e restrições.

## Orquestração, orçamento e provedores

- Dúvida usa até uma etapa LLM de resposta. Ficha/adaptação usam até
  uma análise de triagem e uma geração. Na geração as duas consultas
  semânticas fixas tratam prescrição e descanso, com até cinco trechos finais.
- O [cartão de reserva de LLM (16)](../prompts/testes-e-correcoes/16-reserva-de-llm.md)
  permite uma troca elegível na ficha inicial e no chat após
  cota confirmada do provedor. Máximo físico com recusas: duas chamadas no
  chat e três na ficha inicial. Adaptação mantém uma tentativa por etapa.
  Replay não despacha. Erro técnico ou JSON inválido encerra sem troca.
- Principal Groq GPT-OSS 120B com JSON Schema estrito. Reserva Groq
  GPT-OSS 20B é explícita e não presume cota independente. Gemini
  3.5 Flash-Lite tem qualificação por etapa; Cloudflare Llama 3.3 70B
  é candidata de chat sob qualificação e contexto sintético.
- Chaves privadas, configurações habilitadas e perfis reais seguem os
  ADRs e AI-06. A saída não ganha permissão por conteúdo recuperado.
  O backend publica JSON validado, versões e resumo factual; guarda
  auditoria de origem, fontes, modelo e consumo. O instrutor atua depois.

## Fontes

| Tema | Fonte |
|---|---|
| Comportamento e limites | [MRFs](../requisitos/macrorequisitos-ia-rag.md), [configuração](../requisitos/configuracao-ia-rag.md), [escopo do ensaio](../requisitos/escopo-ia-academico.md) |
| Fluxo vigente e triagem | [IA/RAG](../arquitetura/funcionamento-ia-rag.md), [triagem](../arquitetura/triagem-academica.md), [orquestração](../arquitetura/orquestracao-ia.md) |
| Chats, jobs, segurança e contexto | [Chat/adaptação](../arquitetura/chat-e-adaptacao.md), [geração persistente](../arquitetura/geracao-persistente.md), [acompanhamento](../arquitetura/solicitacao-e-acompanhamento-ia.md) |
| Provedores, schemas e avaliação | [ADRs](../arquitetura/decisoes/README.md), [schemas](../requisitos/schemas/), [AI-06](../prompts/05-ia-rag/AI-06.md), [reserva de LLM (cartão 16)](../prompts/testes-e-correcoes/16-reserva-de-llm.md) |

## Aceite

AI-06 distingue cenário determinístico e avaliação real qualificada.
Teste casos graves, respostas desconhecidas, evidência ausente ou conflitante,
catálogo indisponível, isolamento, validação JSON, cota, replay e continuidade
do treino manual. O ensaio real baixo custo usa matriz aprovada e orçamento
vigente, sem editar insumos em execução.
[Avaliação](../testes/avaliacao-ia.md).
