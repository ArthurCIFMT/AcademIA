# Documentação do AcademIA

O AcademIA é uma aplicação web acadêmica em português para uma única academia.
MVP, VAL-02, INF-07 e VAL-03 foram concluídos. O procedimento de instalação
especifica as integrações que exigem preparação própria.

## Instalar e usar

| Objetivo | Página |
|---|---|
| Instalar com os serviços nativos no Windows | [Instalação local](instalacao/instalacao-local.md), [primeiro administrador](instalacao/primeiro-administrador.md) e [iniciador de dois cliques](instalacao/iniciar-com-dois-cliques.md) |
| Instalar no Windows com Docker Desktop e CPU x86-64 com AVX | [Instalação guiada](instalacao/instalacao-compose.md#instalação-guiada-no-windows) e [procedimento manual](instalacao/instalacao-compose.md#configurar-e-iniciar) |
| Usar as telas no dia a dia | [Manual por papel](operacao/README.md) |
| Demonstrar o projeto ou fazer o teste manual final | [Roteiro VAL-03](demonstracao/roteiro-final.md) e [checklist para registrar resultados](testes/checklist-manual-final.md) |
| Preparar dados e integrações | [Banco e migrations](../database/README.md), [seed sintético](../database/seeds/README.md), [pesos e corpus RAG](instalacao/preparar-rag-local.md) e [CompreFace no modo nativo](arquitetura/preparacao-gate-08.md) |
| Diagnosticar a instalação ou preservar dados | [Diagnóstico nativo](instalacao/instalacao-local.md#diagnóstico-de-prontidão), [backup nativo](instalacao/instalacao-local.md#backup-e-restauração) e [volumes e backup Compose](instalacao/instalacao-compose.md#encerrar-reabrir-e-preservar-os-dados) |

## Entender e manter

| Tema | Página |
|---|---|
| Escopo entregue, arquitetura e fronteiras | [SPEC](../SPEC.md), [sub-specs por módulo](../SPEC.md#6-sub-specs-por-módulo) e [ADRs](arquitetura/decisoes/README.md) |
| Comportamento e aceite | [RF](requisitos/requisitos-funcionais.md), [RN](requisitos/regras-de-negocio.md), [RNF](requisitos/requisitos-nao-funcionais.md), [MRF da IA/RAG](requisitos/macrorequisitos-ia-rag.md) e [rastreabilidade](arquitetura/rastreabilidade.md) |
| APIs e persistência | [Contratos REST/JSON](specs/api-contracts.md), [esquema do banco](specs/database-schema.md) e [modelo lógico](arquitetura/modelo-de-dados/modelo-logico.dbml) |
| Interface e recursos visuais | [Referência da interface](interface/README.md) e [créditos e licenças](interface/creditos-de-imagens.md) |
| IA e RAG | [Fluxo e orquestração](arquitetura/funcionamento-ia-rag.md), [configuração vigente](requisitos/configuracao-ia-rag.md) e [acervo](../materiais/rag/README.md) |
| Fazer uma mudança ou reconstruir o sistema | [AGENTS](../AGENTS.md), [prompt mestre](prompts/00-prompt-mestre.md), [manifesto](prompts/README.md), [modelo de cartão](prompts/templates/prompt-operacional.md) e [roteiro de reconstrução](especificacao/roteiro-reconstrucao.md) |
| Validar uma mudança | [Comandos vigentes](testes/execucao.md), [estratégia](testes/estrategia.md) e [cartões de testes e correções](prompts/testes-e-correcoes/README.md) |

Comece pelo SPEC ao alterar o sistema. A sub-spec conduz à fonte canônica de
cada decisão e contrato. Use o manifesto para conferir dependências e evidência
de entrega. Atualize os documentos atingidos junto com a mudança de comportamento.

## Resultados e histórico

- [MVP (TST-01)](testes/aceitacao-mvp.md) e [regressão final (VAL-02)](testes/val02-aceitacao-final.md).
- [Aceite Docker Desktop (INF-07)](testes/inf07-aceitacao-compose.md) e [reteste WSLc com AVX e ponte local](testes/inf07-aceitacao-compose.md#validação-posterior-em-vm-wslc-com-avx).
- [Demonstração no navegador (VAL-03)](demonstracao/roteiro-final.md#evidência-do-val-03) e [avaliação acadêmica de IA (AI-06)](testes/ai06-enxuto.md).
- [Histórico de análises, formatos substituídos e evidências](historico.md).
