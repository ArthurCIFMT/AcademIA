# Documentação do AcademIA

Escolha o caminho pela tarefa que você quer fazer no AcademIA.

## Instalar e usar

| Quero… | Comece aqui |
|---|---|
| Instalar o site pela primeira vez | [Instalador guiado no Docker Desktop](instalacao/instalacao-compose.md#instalação-guiada-no-windows) ou [instalação nativa no Windows](instalacao/instalacao-local.md) |
| Entrar com uma conta ou aprender os menus | [Manual de operação por perfil](operacao/README.md) |
| Abrir e fechar o sistema após a instalação | [Atalhos de dois cliques](instalacao/iniciar-com-dois-cliques.md) |
| Apresentar o trabalho ou testar pelo navegador | [Roteiro de demonstração](demonstracao/roteiro-final.md) e [checklist para registrar resultados](testes/checklist-manual-final.md) |
| Voltar à apresentação do projeto | [README principal](../README.md) |

## Operar e manter a instalação

| Preciso… | Guia |
|---|---|
| Criar o primeiro administrador ou preparar exemplos | [Primeiro administrador](instalacao/primeiro-administrador.md) e [catálogo de demonstração](../database/seeds/README.md) |
| Configurar os serviços de apoio | [E-mails e biometria no Docker](instalacao/instalacao-compose.md#abrir-caixa-de-e-mail-e-provisionar-biometria), [CompreFace nativo](arquitetura/preparacao-gate-08.md) e [preparo da base de conhecimento](instalacao/preparar-rag-local.md) |
| Fazer backup ou diagnosticar uma falha | [Diagnóstico nativo](instalacao/instalacao-local.md#diagnóstico-de-prontidão), [backup nativo](instalacao/instalacao-local.md#backup-e-restauração) e [volumes e backup Compose](instalacao/instalacao-compose.md#encerrar-reabrir-e-preservar-os-dados) |

## Desenvolver e revisar

| Tema | Fonte |
|---|---|
| Arquitetura e escopo entregue | [SPEC](../SPEC.md), [módulos](arquitetura/modulos.md), [sub-specs](../SPEC.md#6-sub-specs-por-módulo) e [decisões de arquitetura](arquitetura/decisoes/README.md) |
| Regras e critérios de aceite | [Requisitos funcionais](requisitos/requisitos-funcionais.md), [regras de negócio](requisitos/regras-de-negocio.md), [requisitos não funcionais](requisitos/requisitos-nao-funcionais.md), [macrorequisitos da IA](requisitos/macrorequisitos-ia-rag.md) e [rastreabilidade](arquitetura/rastreabilidade.md) |
| Código e dados | [Backend](../backend/README.md), [frontend](../frontend/README.md), [banco e migrations](../database/README.md), [contratos da API](specs/api-contracts.md) e [esquema relacional](specs/database-schema.md) |
| Interface | [Referência visual](interface/README.md) e [créditos das imagens](interface/creditos-de-imagens.md) |
| IA e base de conhecimento | [Fluxos de IA](arquitetura/funcionamento-ia-rag.md), [configuração](requisitos/configuracao-ia-rag.md) e [acervo](../materiais/rag/README.md) |
| Alterar ou reconstruir o sistema | [Instruções para agentes](../AGENTS.md), [prompt mestre](prompts/00-prompt-mestre.md), [manifesto](prompts/README.md), [modelo de cartão](prompts/templates/prompt-operacional.md) e [roteiro de reconstrução](especificacao/roteiro-reconstrucao.md) |
| Verificar uma mudança | [Comandos de teste](testes/execucao.md), [estratégia](testes/estrategia.md), [registro de comandos e resultados](testes/comandos.md) e [cartões de testes e correções](prompts/testes-e-correcoes/README.md) |

## Evidências e versões anteriores

- [Aceitação do MVP](testes/aceitacao-mvp.md) e [regressão final](testes/val02-aceitacao-final.md).
- A instalação no Docker Desktop passou por um teste em ambiente limpo, com
  biometria e restauração dos dados. [Prompt da validação Docker (INF-07)](prompts/09-infraestrutura/INF-07.md) ·
  [Relatório com o reteste em VM](testes/inf07-aceitacao-compose.md).
- [Demonstração no navegador](demonstracao/roteiro-final.md#evidência-do-val-03) e [avaliação acadêmica de IA](testes/ai06-enxuto.md).
- [Histórico de análises, decisões substituídas e evidências](historico.md) e [registro da preparação inicial](arquitetura/preparacao-implementacao.md).
