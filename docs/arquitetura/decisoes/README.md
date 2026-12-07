# Decisões de arquitetura do AcademIA

Aqui estão os registros das decisões de arquitetura (ADRs). Cada registro
explica a escolha feita para o projeto e o que ela afeta. Para entender o
conjunto antes de abrir uma decisão, veja a [especificação](../../../SPEC.md).

**Para usar o site** · [Instalação guiada](../../instalacao/instalacao-compose.md#instalação-guiada-no-windows) · [Manual de operação](../../operacao/README.md)

A seleção técnica foi delegada pelo responsável em 2026-11-04.

- [ADR-001 — Stack e arquitetura](ADR-001-stack-e-arquitetura.md)
- [ADR-002 — Identidade integrada e papéis](ADR-002-identidade-e-papeis.md)
- [ADR-003 — Academia única, Git e convenções](ADR-003-academia-git-e-tempo.md)
- [ADR-004 — RAG semântico, modelos e corpus](ADR-004-rag-llm-e-corpus.md)
- [ADR-005 — Serviços locais e entrega incremental](ADR-005-servicos-locais-e-entrega.md)

GATE-01–GATE-06 ficam fechados quanto às decisões documentais.
O estado dos serviços entregues está no [manifesto](../../prompts/README.md).
Chave pessoal e ensaios reais de IA/RAG pertencem às entregas correspondentes.
GATE-08 está fechado pelo ensaio de prontidão do CompreFace. GATE-09 está fechado
pela decisão de financeiro simulado. Consulte o manifesto para reservas e marcos.

- [ADR-006 — Modelo Groq vigente](ADR-006-modelo-groq-vigente.md): ACEITA; migração explícita para GPT-OSS 120B.

- [ADR-007 — Livro e fundamentação](ADR-007-livro-e-fundamentacao.md): aceita; extração com escopo explícito, consultas fixas e instruções de idioma/evidências.

- [ADR-008 — Perfil alternativo de LLM](ADR-008-reserva-llm-explicita.md) registra a escolha inicial do GPT-OSS 20B para ensaios separados. A política operacional posterior está na [configuração de IA](../../requisitos/configuracao-ia-rag.md#gestão-de-cota-e-reserva-por-etapa).

- [ADR-009 — Gemini API](ADR-009-gemini-api.md): integração explícita nativa, credencial separada e avaliação por modelo.

- [ADR-010 — Avaliação acadêmica reduzida](ADR-010-avaliacao-academica-reduzida.md): amostra v3 curta, opcionais explícitos e versão estável, sem retirar critérios críticos.

- [ADR-011 — Amostra real mínima e quatro exercícios por dia](ADR-011-amostra-real-minima.md).

- [ADR-012 — Contrato estruturado, contexto compacto e cobertura aeróbica](ADR-012-estabilidade-ia-e-cobertura-aerobica.md).

- [ADR-013 — Normalização da persistência de IA e chat](ADR-013-normalizacao-persistencia-ia-chat.md): revisão 0016, fontes canônicas, backup e reversão, preservando contratos e regras.

- [ADR-014 — Instalação acadêmica portátil com Docker Compose](ADR-014-docker-compose-local.md): imagens e orquestração entregues em [INF-05](../../prompts/09-infraestrutura/INF-05.md "Imagens portáteis do frontend e backend")/06, com aceite final em [INF-07](../../prompts/09-infraestrutura/INF-07.md "Aceite da instalação Docker em ambiente limpo").
