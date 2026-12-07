# Histórico e evidências do AcademIA

O [índice da documentação](README.md) aponta para os procedimentos correntes.
Use estas referências para rastrear decisões, comparar versões ou reproduzir
uma rodada nas condições registradas.

| Registro | Utilidade |
|---|---|
| [MER original](arquitetura/modelo-de-dados/original/README.md), [análise inicial](arquitetura/revisao-mer.md) e [comparação após a normalização](analises/2026-11-19-tamanho-modelagem.md) | Preservam o ponto de partida do responsável e justificam a evolução do [modelo atual](specs/database-schema.md). |
| [Normalização dos requisitos](requisitos/registro-de-normalizacao.md) e [auditoria RF/RN/IA](analises/2026-11-06-auditoria-rf-rn-ia.md) | Explicam a origem das regras, as decisões de escopo e os critérios refinados. |
| [Compilação antiga da especificação](especificacao/visao-geral.md) e [inventário JSON](especificacao/compilacao-spec.json) | Registram o formato anterior ao [SPEC modular](../SPEC.md). Os comandos de compilação pertencem ao histórico Git. |
| [Proposta agentiva](analises/2026-11-04-compatibilidade-agentic-rag.md) e registros de [arquitetura](arquitetura/agentic-rag.md), [dados](arquitetura/modelo-de-dados/extensao-agentic-rag.md) e [testes](testes/agentic-rag.md) | Documentam o desenho substituído. O fluxo vigente é a [orquestração fixa com RAG semântico](arquitetura/funcionamento-ia-rag.md). |
| [Avaliação documental inicial de RAG](testes/avaliacao-documental-rag-2026-11-04.md) e [amostras anteriores à reserva](testes/historico/ai06-2026-11-12-antes-reserva/README.md) e [ao Gemini](testes/historico/ai06-2026-11-12-antes-gemini/README.md) | Preservam perguntas, lacunas da base e condição de avaliação antes dos ajustes posteriores. Confira [corpus atual](instalacao/preparar-rag-local.md) e [AI-06](testes/avaliacao-ia.md). |
| [Limpeza pós-MVP](analises/2026-11-12-limpeza-pos-mvp.md), [evolução visual](testes/reformulacao-visual.md) e [registro cronológico de comandos](testes/comandos.md) | Explicam a organização do repositório, as mudanças de UX e as evidências por entrega. Para novos ensaios, use [comandos vigentes](testes/execucao.md). |

Os documentos dos cartões preservam o escopo e as dependências das entregas.
Consulte o [manifesto operacional](prompts/README.md) para o estado registrado
e o [checklist final](demonstracao/roteiro-final.md) para demonstrar o sistema.

## Prompts citados

- [Avaliação automatizada da IA (AI-06)](prompts/05-ia-rag/AI-06.md)
