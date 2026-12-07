# AcademIA

Aplicação web acadêmica para gestão de uma academia e geração assistida de treinos.

- **Instalar** · [Instalador de dois cliques para Docker Desktop](docs/instalacao/instalacao-compose.md#instalação-guiada-no-windows) ou [Windows nativo](docs/instalacao/instalacao-local.md).
- **Usar** · [Manual por papel](docs/operacao/README.md) e [checklist de demonstração](docs/demonstracao/roteiro-final.md).
- **Manter** · [Índice da documentação](docs/README.md) e [comandos de verificação](docs/testes/execucao.md).

## Comece pela especificação

O [SPEC.md](SPEC.md) é o mapa de arquitetura, fluxos e
[sub-specs de domínio](SPEC.md#6-sub-specs-por-módulo). Abra a sub-spec da
tarefa e siga seus links para as fontes específicas de requisitos, contratos
e testes. Para reconstruir em outra IA, compartilhe o repositório ou o recorte
da fase conforme o [roteiro](docs/especificacao/roteiro-reconstrucao.md).

O [AGENTS.md](AGENTS.md) define as regras de trabalho dos agentes.
O [prompt mestre](docs/prompts/00-prompt-mestre.md) orienta planejamento e os
[prompts operacionais](docs/prompts/README.md) delimitam tarefas de implementação.

## Estado e navegação

**MVP acadêmico concluído**, com TST-01 aprovado e PG-01 fechado.
[Evidências e limites do aceite](docs/testes/aceitacao-mvp.md).
A revisão manual pode ser feita no aplicativo local. As entregas pós-MVP incluem
o acesso biométrico e os registros financeiros didáticos. A instalação acadêmica
já validada usa serviços nativos no Windows e CompreFace em Docker. O
[modo portátil com Docker Compose](docs/instalacao/instalacao-compose.md) foi
integrado em INF-06 e [aprovado no Docker Desktop para Windows](docs/testes/inf07-aceitacao-compose.md)
em INF-07. O [reteste posterior em VM WSLc com AVX](docs/testes/inf07-aceitacao-compose.md#validação-posterior-em-vm-wslc-com-avx)
passou com uma ponte de teste restrita a loopback.
[Decisão e sequência](docs/arquitetura/decisoes/ADR-014-docker-compose-local.md).

O [manifesto](docs/prompts/README.md) registra capacidades entregues, pendentes,
dependências e evidências. O resumo por módulo está no
[SPEC](SPEC.md#5-capacidades-e-estágio-da-implementação). Funcionalidade descrita
em um requisito ou cartão não significa implementação concluída.

- [Requisitos funcionais](docs/requisitos/requisitos-funcionais.md),
  [regras de negócio](docs/requisitos/regras-de-negocio.md) e
  [requisitos não funcionais](docs/requisitos/requisitos-nao-funcionais.md).
- [Macrorequisitos IA/RAG](docs/requisitos/macrorequisitos-ia-rag.md) e
  [arquitetura semântica](docs/arquitetura/rag-semantico.md).
- [Módulos](docs/arquitetura/modulos.md) e [ADRs aceitos](docs/arquitetura/decisoes/README.md).
- [Modelo lógico](docs/arquitetura/modelo-de-dados/modelo-logico.dbml) e
  [análise do MER preservado](docs/arquitetura/revisao-mer.md).
- [Estratégia](docs/testes/estrategia.md) e [comandos/resultados](docs/testes/comandos.md).
- [Materiais para RAG](materiais/rag/README.md).

## Teste manual final e execução local

Comece pelo [checklist final do AcademIA](docs/demonstracao/roteiro-final.md).
Ele reúne os comandos reais de abertura e encerramento, a preparação de
contas de demonstração e o roteiro por papel. Consulte também a
[evidência do VAL-03](docs/demonstracao/roteiro-final.md#evidência-do-val-03).

Siga os guias de [PostgreSQL e migrations](database/README.md),
[backend Python](backend/README.md), [frontend React](frontend/README.md) e
[primeiro administrador](docs/instalacao/primeiro-administrador.md).
Os exemplos de ambiente são versionados; credenciais locais ficam fora do Git.

## Trabalho com IA e evolução

Leia AGENTS.md, SPEC.md, a sub-spec e as fontes da capacidade antes de executar
o cartão escolhido. A especificação define o produto e os contratos, e o prompt
organiza a entrega. Mudanças aprovadas atualizam a fonte especializada, os
critérios, a rastreabilidade e os cartões afetados, conforme o
[protocolo do SPEC](SPEC.md#9-protocolo-de-alteração-e-manutenção).

O [registro de preparação](docs/arquitetura/preparacao-implementacao.md) e as
[análises datadas](docs/analises/2026-11-06-auditoria-rf-rn-ia.md) preservam decisões
e verificações históricas. Use o manifesto para acompanhar a execução atual.

## Verificação documental

Python 3.10+, sem dependências externas:

```text
python scripts/verificar_documentacao.py
```

O verificador confere os limites de linhas de SPEC, AGENTS e sub-specs,
a cobertura dos módulos e os links locais, além de requisitos, cartões,
rastreabilidade, MER e corpus. Os testes da aplicação e os ensaios de
integrações/IA têm comandos e evidências próprios.

## Inicialização com dois cliques no Windows

Abra **Iniciar AcademIA.cmd** na raiz para ligar o ambiente preparado e abrir
o site. Use **Encerrar AcademIA.cmd** ao terminar. Os atalhos operam o
Docker Compose quando configurado e o painel nativo nos demais casos.
[Guia de dois cliques](docs/instalacao/iniciar-com-dois-cliques.md).
