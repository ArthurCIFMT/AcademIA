# Manifesto dos prompts

Este índice explica como o projeto foi desenvolvido em etapas. Cada cartão
descreve uma entrega, o que precisa estar pronto antes dela e os testes de
aceite. Para entender o que o site faz hoje, consulte a
[visão de capacidades](../../SPEC.md#5-capacidades-e-estágio-da-implementação).
Para alterar o projeto, comece pela organização abaixo.

**Para usar o site** · [Instalação guiada](../instalacao/instalacao-compose.md#instalação-guiada-no-windows) · [Manual de operação](../operacao/README.md)

## Organização e uso

- [SPEC](../../SPEC.md): mapa da arquitetura, regras essenciais e fontes oficiais.
  Prompts são instrumentos de planejamento/execução e consultam essa base.
- [Mestre de planejamento](00-prompt-mestre.md): produz plano completo em chat,
  com resumo e detalhamento; o limite didático de 40 linhas foi retirado.
- [Contexto de execução](00-contexto-de-execucao.md): acompanha a tarefa escolhida.
- [Contrato operacional](00-contrato-operacional.md): regras comuns dos cartões.
- [Comparação com o professor](comparacao-modelo-professor.md).
- [Fluxos atualizados](../arquitetura/fluxos-atualizados.md): treino antes do parecer,
  matrícula sem pagamento obrigatório, API facial real e catraca fictícia.
- [Funcionamento da IA/RAG](../arquitetura/funcionamento-ia-rag.md): tabela dos
  macrorequisitos, evidência obrigatória para saúde e retenção de fichas rejeitadas.
- [Estratégia de testes](../testes/estrategia.md) e [comandos vigentes](../testes/execucao.md).
- [Revisão dos módulos](../arquitetura/revisao-modulos.md) e
  [análise do MER preservado](../arquitetura/revisao-mer.md).

Existem 76 cartões operacionais. As tabelas mostram a finalidade, as
dependências e o estado de cada entrega. P00 registra a preparação do Git.
As seções datadas conservam o progresso observado em cada etapa.

Leia AGENTS.md, SPEC.md e suas fontes afetadas, contexto, contrato e cartão;
resolva dependências/ADRs antes de
executar. O mestre de planejamento não é uma segunda tarefa a executar junto.
Cada cartão inclui módulo, requisitos, escopo, entregáveis, aceite e testes.

## Estados e redação

- PRONTO: dependências satisfeitas para iniciar a tarefa.
- BLOQUEADO: texto existe, mas faltam dependências ou decisões para executar.
- EM_EXECUCAO: implementação em andamento.
- CONCLUIDO: critérios/testes e evidência registrados.
- DISPENSADO: fora da entrega por decisão explícita.

Decisões abertas não impedem redigir os prompts. Antes de executar cada cartão,
atualize caminhos, contratos e comandos pelos ADRs/scaffolds aceitos. Não confunda
redação com aprovação da tecnologia ou conclusão do módulo.

A demonstração segue o escopo didático de AGENTS.md: nenhum gate exige laudo,
aprovação médica formal ou validação jurídica externa. Parecer posterior do
instrutor e conferência técnica de corpus/casos pelo responsável permanecem.

## Gates

| ID | Condição de fechamento | Evidência | Estado |
|---|---|---|---|
| GATE-01 | Stack Python e ferramentas | ADRs aceitos | FECHADO |
| GATE-02 | Identidade e recuperação de credenciais | ADR aceito | FECHADO |
| GATE-03 | Academia única ou múltipla | ADR aceito | FECHADO |
| GATE-04 | Provedores, banco vetorial, livro/corpus, política de triagem, resumo, limites por rota e métricas de MRF01–MRF15; fluxo semântico autorizado | ADRs e requisitos aprovados | FECHADO |
| GATE-05 | Branches, commits, push e integração | Política Git aceita | FECHADO |
| GATE-06 | Serviços e comandos locais | Guia local aceito | FECHADO |
| GATE-07 | Escopo e regras de reservas | RF complementar aceito ou dispensa | ABERTO |
| GATE-08 | CompreFace confirmado; hospedagem/versão/contrato/ensaio, matrícula sem pagamento, simulador e alternativa manual | [Regras e ensaio real de prontidão](../arquitetura/preparacao-gate-08.md) | FECHADO |
| GATE-09 | Financeiro simulado local, independente da matrícula | [RF-31](../requisitos/requisitos-funcionais.md#rf-31--registrar-pagamento-de-plano-e-matricular-cliente-pelo-atendente) e FIN-02. Decisão do responsável para a entrega acadêmica | FECHADO |
| PG-01 | MVP funcionando localmente | TST-01 e evidências críticas aprovados | FECHADO |
| PG-03 | Maioria dos módulos implementada antes da validação final da instalação local | PG-01 (inclui EQP-01), ACS-06, AUL-01 e [DSH-01 concluído](../testes/comandos.md#dsh-01--painel-administrativo) | FECHADO |
| PG-02 | Módulos funcionais selecionados e infraestrutura aplicável concluídos ou dispensados; UX-09 concluído; exclui VAL-01–VAL-03 | [Escopo, qualidade visual e evidências](../arquitetura/rastreabilidade.md#escopo-de-admissão-do-pg-02) | FECHADO |

Gates iniciais foram fechados por delegação em [preparação técnica](../arquitetura/preparacao-implementacao.md).
Isso registra decisões e não instalação/ensaio. Gates de fases posteriores não impedem o trabalho
independente de fundação. FND-02B registra escolhas e pendências; não declara escolhas
adiadas como aprovadas. PG-01 exige testes do MVP e PG-03 também exige maioria dos
módulos antes de INF-01, conforme orientação do professor.

## Registro de execuções

| ID | Estado | Evidência |
|---|---|---|
| P00 | CONCLUIDO | Commits a17b993 e 528a25c: repositório e regras iniciais. |
| MEM-01 | CONCLUIDO | [Planos e matrículas](../arquitetura/matriculas.md). 36 testes de backend e 125 de frontend aprovados, com migration 0019 no PostgreSQL local e checagem do iniciador. [Comandos e evidência](../testes/comandos.md#mem-01--planos-e-matrículas). |
| FIN-01 | CONCLUIDO | [Cobranças e consulta financeira](../arquitetura/cobrancas.md). 98 testes de backend, 153 de frontend, jornada no Edge e 16 testes do iniciador. [Comandos e evidência](../testes/comandos.md#fin-01--cobranças-e-consulta-financeira). |
| FIN-02 | CONCLUIDO | [Compra simulada](../arquitetura/compra-simulada.md), com histórico e revisão 0027 aplicada localmente após backup. [Testes e migração](../testes/comandos.md#fin-02--compra-simulada-de-plano). |
| FIN-03 | CONCLUIDO | [Financeiro simulado no painel administrativo](../arquitetura/painel-administrativo.md#financeiro-simulado). [Testes e verificação no Edge](../testes/comandos.md#fin-03--indicadores-financeiros-simulados). |
| INF-01 | CONCLUIDO | [Instalação local](../instalacao/instalacao-local.md) com lockfiles, build e verificação de inicialização. [Comandos e evidência](../testes/comandos.md#inf-01--pré-requisitos-e-build-local). |
| INF-02 | CONCLUIDO | Abertura e encerramento reais pelo iniciador, com proxy, PostgreSQL, Mailpit e simulador local. [Comandos e evidência](../testes/comandos.md#inf-02--comunicação-e-prontidão-dos-serviços-locais) de 59 testes de backend e 16 do iniciador. |
| INF-03 | CONCLUIDO | PostgreSQL limitado ao loopback e diagnóstico de prontidão protegido. Persistência verificada em dois reinícios. [Comandos e evidência](../testes/comandos.md#inf-03--segurança-e-persistência-locais) dos 56 testes de backend e 20 do iniciador. |
| INF-04 | CONCLUIDO | Instalação isolada, migrations repetidas, dois ciclos do iniciador, restauração de backups sintéticos e jornadas no Edge. [Comandos e evidências](../testes/comandos.md#inf-04--instalação-local-e-teste-integrado). |
| VAL-02 | CONCLUIDO | [Relatório de aceitação final](../testes/val02-aceitacao-final.md) e [reteste do cartão 21](../testes/val02-aceitacao-final.md#reteste-do-cartão-21) aprovados. |
| VAL-01 | CONCLUIDO | [Matriz final](../arquitetura/rastreabilidade.md) com escopo acadêmico e [conferência do modelo](../testes/comandos.md#val-01--conferência-documental-e-do-modelo). A asserção antiga foi corrigida e revalidada na [revisão 10](../testes/comandos.md#revisão-10--ida-e-volta-das-migrations). |
| MEM-00 | CONCLUIDO | [Pagamentos manuais](../arquitetura/pagamentos-manuais.md). 95 testes de backend, 148 de frontend, jornada no Edge e 16 testes do iniciador. [Comandos e evidência](../testes/comandos.md#mem-00--pagamentos-manuais). |
| DSH-01 | CONCLUIDO | [Painel administrativo](../arquitetura/painel-administrativo.md). 83 testes de backend, 143 de frontend, jornada no Edge e 16 testes do iniciador. [Comandos e evidência](../testes/comandos.md#dsh-01--painel-administrativo). |
| ACS-06 | CONCLUIDO | [Telas de frequência e lotação](../arquitetura/frequencia-lotacao.md#consultas-e-telas--acs-06). 81 testes de backend, 137 de frontend, 16 do iniciador e nove jornadas no Edge. [Comandos e evidência](../testes/comandos.md#acs-06--interface-de-frequência-e-lotação). |
| ACS-05 | CONCLUIDO | [Frequência e lotação](../arquitetura/frequencia-lotacao.md). 79 testes de backend e 16 do iniciador aprovados. Dois ensaios opcionais do CompreFace indisponíveis. [Comandos e evidência](../testes/comandos.md#acs-05--frequência-e-lotação). |
| ACS-04 | CONCLUIDO | [Confirmação manual auditada](../arquitetura/confirmacao-manual.md). 78 testes de backend, 133 de frontend e 16 do iniciador. [Comandos e evidência](../testes/comandos.md#acs-04--confirmação-manual-de-identidade). |
| ACS-03 | CONCLUIDO | [Motor e passagem simulada](../arquitetura/autorizacao-acesso.md). 70 testes de backend e 16 do iniciador aprovados. [Comandos e evidência](../testes/comandos.md#acs-03--motor-de-autorização-e-passagens). |
| ACS-07 | CONCLUIDO | [Catraca fictícia](../instalacao/catraca-ficticia.md). 37 testes de contrato e iniciador, com dois servidores HTTP reais no ensaio e ciclo nativo confirmado. [Comandos e evidência](../testes/comandos.md#acs-07--simulador-de-catraca). |
| ACS-02 | CONCLUIDO | [Reconhecimento facial](../arquitetura/reconhecimento-facial.md). 43 testes de backend incluindo comparação real e concorrência, 131 de frontend e 14 do iniciador. [Comandos e evidência](../testes/comandos.md#acs-02--reconhecimento-facial-e-eventos). |
| ACS-01 | CONCLUIDO | [Referência facial](../arquitetura/biometria.md). 32 testes de backend, incluindo cadastro e troca com CompreFace real, 128 de frontend e 14 do iniciador. [Comandos e evidência](../testes/comandos.md#acs-01--referência-facial). |
| FND-01 | CONCLUIDO | Preparação delegada em 2026-11-04; [evidências](../arquitetura/preparacao-implementacao.md). |
| FND-02A | CONCLUIDO | Preparação delegada em 2026-11-04; [evidências](../arquitetura/preparacao-implementacao.md). |
| FND-02B | CONCLUIDO | Preparação delegada em 2026-11-04; [evidências](../arquitetura/preparacao-implementacao.md). |
| FND-03 | CONCLUIDO | Preparação delegada em 2026-11-04; [evidências](../arquitetura/preparacao-implementacao.md). |
| FND-04 | CONCLUIDO | 2026-11-07. [Guia do backend](../../backend/README.md) e [comandos](../testes/comandos.md). Python 3.12.14, uv 0.13.7, 3 testes BE, Ruff e mypy aprovados. Uvicorn local confirmou HTTP 200 no healthcheck e OpenAPI disponível. |
| FND-05 | CONCLUIDO | [Guia do banco](../../database/README.md) e [comandos](../testes/comandos.md). PostgreSQL 17.11 local, revisão 0001 aplicada em desenvolvimento, 4 BE, 1 DB e 1 INT aprovados. A role de teste foi recusada em desenvolvimento. Ruff, mypy e DOC aprovados. |
| FND-06 | CONCLUIDO | [Contrato REST](../arquitetura/contratos-rest.md) e [comandos](../testes/comandos.md). 9 API, 13 BE e 2 INT aprovados, incluindo falha real de PostgreSQL sem exposição de detalhes. Ruff, mypy e DOC aprovados. |
| FND-07 | CONCLUIDO | [Guia do frontend](../../frontend/README.md) e [comandos](../testes/comandos.md). Node 24.22.1 e npm 11.6.2. npm ci, 2 testes FE, lint, tipos, build e DOC aprovados. Vite serviu a SPA e encaminhou o healthcheck ao FastAPI real. |
| FND-08 | CONCLUIDO | [Auditoria e eventos](../arquitetura/auditoria-e-eventos.md). Revisão 0002 aplicada em desenvolvimento. 14 BE, 2 DB e 4 INT aprovados em PostgreSQL real quando aplicável. Ruff, mypy e DOC aprovados. |
| IAM-01 | CONCLUIDO | [Adaptador de autenticação](../arquitetura/autenticacao.md). Argon2id real e sessão opaca. 26 BE, 9 API e 7 DB/INT aprovados. A integração HTTP de identidade usa repositórios de teste; persistência e montagem das rotas na aplicação pertencem a IAM-02. Ruff, mypy e DOC aprovados. |
| IAM-02 | CONCLUIDO | [Autenticação persistente](../arquitetura/autenticacao.md) e [primeiro administrador](../instalacao/primeiro-administrador.md). Revisão 0003, 27 BE, 9 API e 12 DB/INT aprovados. Bootstrap repetido, disputa de e-mail, inativação, primeiro acesso e preservação da auditoria verificados. Ruff, mypy e DOC aprovados. |
| IAM-03 | CONCLUIDO | [Matriz de autorização](../arquitetura/autorizacao.md). 30 BE, 9 API e 13 DB/INT aprovados. O ensaio HTTP usou sessão e papéis no PostgreSQL e um adaptador de designação de teste. Ruff, mypy e DOC aprovados. |
| IAM-04 | CONCLUIDO | [Roteiro no navegador](../testes/iam-04-navegador.md). 11 FE, 9 API e ensaio Edge/Vite/FastAPI/PostgreSQL aprovados. Lint, tipos, build e DOC aprovados. |
| NTF-01 | CONCLUIDO | [Notificações e ensaio SMTP](../arquitetura/notificacoes.md). 32 BE, 9 API, 19 DB/INT (incluindo Mailpit real) e 15 FE aprovados. Ruff, mypy, lint, tipos, build e DOC aprovados. |
| IAM-05 | CONCLUIDO | [Recuperação e roteiro de testes](../arquitetura/autenticacao.md#recuperação-de-acesso-iam-05). 34 BE, 9 API, 23 DB/INT (incluindo Mailpit real) e 19 FE aprovados. Edge com Vite, FastAPI, PostgreSQL e Mailpit confirmou a troca e o novo login. Ruff, mypy, lint, tipos, build e DOC aprovados. |
| PES-01 | CONCLUIDO | [Funcionários e convite](../arquitetura/funcionarios.md). 36 BE, 9 API, 27 DB/INT e 22 FE aprovados. Edge com Vite, FastAPI, PostgreSQL e Mailpit confirmou cadastro, primeiro acesso e inativação. Ruff, mypy, lint, tipos, build e DOC aprovados. |
| PES-02 | CONCLUIDO | [Clientes e primeiro acesso](../arquitetura/clientes.md). 37 BE, 9 API, 30 DB/INT e 24 FE aprovados. Edge com FastAPI, PostgreSQL e Mailpit confirmou cadastro, busca, primeiro login e inativação. Ruff, mypy, lint, tipos, build e DOC aprovados. |
| PES-03 | CONCLUIDO | [Designações e leitura profissional](../arquitetura/designacoes.md). 38 BE, 9 API, 33 DB/INT e 27 FE aprovados. Edge com Vite, FastAPI e PostgreSQL confirmou troca, histórico e listas dos instrutores. Revisão 0005, Ruff, mypy, lint, tipos, build e DOC verificados. |
| ONB-02 | CONCLUIDO | [Persistência e versões do onboarding](../arquitetura/onboarding.md). Revisão 0006 e 21 cenários específicos aprovados. 56 BE, 9 API e 36 DB/INT aprovados. Ruff, mypy e DOC verificados. |
| ONB-01 | CONCLUIDO | [Contrato do convite e da sessão restrita](../arquitetura/onboarding.md#convite-inicial-e-sessão-restrita) e [comandos](../testes/comandos.md#convite-inicial-de-onboarding). Migration 0007, 57 BE, 9 API e 41 DB/INT aprovados com PostgreSQL e Mailpit. Ruff e mypy passaram no backend e na migration nova. O lint abrangente ainda aponta duas linhas longas nas migrations 0004 e 0006. |
| ONB-03 | CONCLUIDO | [Formulário e consulta](../arquitetura/onboarding.md#interface-do-cliente) e [roteiro](../testes/comandos.md#formulário-responsivo-do-onboarding). 38 FE, 9 API e 27 testes de onboarding aprovados. Lint, tipos e build aprovados. Ensaio Edge em 390 px com Vite, FastAPI, PostgreSQL e Mailpit confirmou rascunho, retomada, conclusão, nova versão e isolamento. |
| ONB-04 | CONCLUIDO | [Avaliação por designação](../arquitetura/onboarding.md#avaliação-pelo-instrutor-designado) e [testes](../testes/comandos.md#avaliação-profissional-por-designação). 58 BE, 9 API, 43 DB/INT, 30 de onboarding e 42 FE aprovados. Ruff, mypy, lint, tipos, build e ensaio Edge a 390 px aprovados. A tabela da migration 0006 foi reutilizada. |
| EQP-01 | CONCLUIDO | [Inventário e disponibilidade](../arquitetura/equipamentos.md) e [testes](../testes/comandos.md#inventário-e-catálogo-de-equipamentos). Revisão 0008, 64 BE, 9 API, 45 DB/INT, 8 testes do módulo e 45 FE aprovados. Ruff, mypy, lint, tipos e build passaram. Edge a 390 px verificou foto no catálogo, indisponibilidade e inativação no PostgreSQL. |
| TRN-01 | CONCLUIDO | [Catálogo e disponibilidade](../arquitetura/catalogo-exercicios.md) e [testes](../testes/comandos.md#catálogo-de-exercícios). Revisão 0009, 72 BE, 9 API, 48 DB/INT, 11 testes do módulo e 48 FE aprovados. Ruff, mypy, lint, tipos e build passaram. Edge a 390 px com PostgreSQL verificou cadastro, alternativas, inativação e nome duplicado. |
| TRN-02 | CONCLUIDO | [Rascunho manual e versões](../arquitetura/fichas-manuais.md) e [testes](../testes/comandos.md#editor-de-ficha-manual). Revisão 0010, 73 BE, 9 API, 53 DB/INT, 17 testes de treino e 51 FE aprovados. Ruff, mypy, lint, tipos e build passaram. Edge a 390 px verificou rascunho, retomada e troca de autor por cópia. Publicação e aplicação da retenção seguem em TRN-03. |
| TRN-03 | CONCLUIDO | [Publicação, parecer e retenção](../arquitetura/publicacao-e-parecer.md) e [testes](../testes/comandos.md#publicação-e-parecer-posterior). Revisão 0011, 78 BE, 9 API, 67 DB/INT, 36 testes de treino e 55 FE aprovados. Ruff, mypy, lint, tipos, build, DOC e Edge a 390 px aprovados. Publicação PENDENTE, duas rejeições, limite 15, concorrência, rollback, troca de responsável e falha SMTP verificados. Tela/exportação do cliente seguem em TRN-04. |
| TRN-04 | CONCLUIDO | [Consulta móvel e exportação](../arquitetura/ficha-do-cliente.md) e [testes](../testes/comandos.md#consulta-móvel-e-exportação-do-treino). 79 BE, 9 API, 43 testes de treino e 64 FE aprovados. Ruff, mypy, lint, tipos, build, DOC e Edge a 390 px aprovados. Consulta antes do parecer, JSON, histórico, recursos indisponíveis e isolamento/expiração verificados. Schema 0011 reutilizado, sem dependência nova. |
| RAG-01 | CONCLUIDO | [Curadoria e versões](../arquitetura/corpus.md) e [testes](../testes/comandos.md#corpus-documental). Migration 0012; 14 testes do módulo, 87 BE, 9 API, 79 DB/INT com Mailpit e 69 FE aprovados. Ruff, mypy, lint, tipos, build, SPEC e DOC aprovados. Edge a 390 px confirmou cadastro TXT, aprovação, download, revogação e importação real dos 18 PDFs (7 selecionados/11 em quarentena), sem indexação antecipada. |
| RAG-02 | CONCLUIDO | [Conexão Qdrant](../arquitetura/banco-vetorial.md) e [testes](../testes/comandos.md#conexão-vetorial-local). 32 testes específicos (24 unitários/8 integrações Qdrant reais), 111 BE, 9 API e 87 DB/INT com Mailpit aprovados. Ruff/formato, mypy, SPEC e DOC aprovados. Persistência de vetor sintético, incompatibilidade sem exclusão, lock entre processos, singleton concorrente e shutdown verificados. Sem extração/indexação, LLM ou migration nova. |
| RAG-03 | CONCLUIDO | [Extração e proveniência](../arquitetura/extracao-documental.md), [ensaio dos sete PDFs](../testes/extracao-corpus-rag03.json) e [testes](../testes/comandos.md#extração-pdf-e-txt). 34 testes específicos (24 unitários/10 integrações), 135 BE, 9 API e 97 DB/INT com Mailpit aprovados. Ruff/formato, mypy, SPEC e DOC aprovados. Símbolos/negações, processo isolado, OCR pendente, cache idempotente, concorrência e revogação verificados. Ensaio real: três documentos concluídos e quatro com revisão técnica pendente; nenhum indexado nesta etapa. |

| RAG-04 | CONCLUIDO | [Indexação/E5 CPU](../arquitetura/indexacao-documental.md) e [testes](../testes/comandos.md#indexação-e-embeddings-locais). Migration 0013; seleção técnica, chunking 300/48/512, IDs estáveis e checkpoints. Retomada parcial, crash após vetor, reparo, aprovação/revogação e pipeline PG/Qdrant/E5 reais verificados. 21 testes específicos e 32 de conexão (53 aprovados), 148 BE, 9 API e 105 DB/INT aprovados em execuções complementares; Ruff/formato, mypy (129 arquivos), SPEC e DOC aprovados. Quatro fontes pendentes de extração preservadas, sem carga integral automática. |

| RAG-05 | CONCLUIDO | [Recuperação semântica](../arquitetura/recuperacao-semantica.md), [conjunto rotulado](../testes/rag05-consultas-v1.json) e [ensaio real](../testes/rag05-avaliacao.json). Fonte/versão/checkpoint revalidados no PG, cache isolado, top-K e abstenção/conflito explícitos. E5/Qdrant reais sem LLM; sete trechos de uma publicação e 28 consultas PT/EN. Livro Nahas escolhido, aguardando tratamento de extração. 16 testes específicos, 154 BE, 115 DB/INT em execuções complementares (regressão geral com Mailpit) e 9 API aprovados; Ruff/formato, mypy (136 arquivos), SPEC e DOC verificados. Comandos e limitações no registro de testes. |

| AI-01 | CONCLUIDO | [Triagem acadêmica e preparação](../arquitetura/triagem-academica.md), [mapa de casos](../testes/ai01-cobertura.json) e [comandos](../testes/comandos.md#triagem-acadêmica-e-preparação-ai-01). Projeção sem LLM, limites/ausências/graves, porta assistida e três estados separados das falhas técnicas. API própria autenticada; snapshot/permissões/recursos revalidados. Doubles rotulados, sem alegar ensaio do provedor. 32 testes específicos (26 BE/6 INT), 180 BE, 121 DB/INT com Mailpit e 9 API aprovados; Ruff/formato, mypy (148 arquivos), SPEC e DOC verificados. Sem migration/dependência/tela nova; AI-02 entrega adaptador e portas de estado; AI-03 implementa persistência. |

| AI-02 | CONCLUIDO | [Orquestrador fixo e contratos](../arquitetura/orquestracao-ia.md), [schemas JSON](../requisitos/schemas/execucao-ia-v1.schema.json) e [comandos](../testes/comandos.md#orquestrador-e-contratos-ai-02). Prompts versionados, ponte autorizada AI-01/catálogo/RAG-05, adaptador Groq com transporte controlado, consumo físico e portas de estado. 60 testes específicos (57 BE/3 INT), 237 BE, 124 DB/INT com E5/Mailpit e 9 API aprovados; Ruff/formato, mypy (168 arquivos), SPEC e DOC verificados. HTTPX promovido a runtime, sem nova versão/migration/tela. Sem chamada Groq real ou endpoint volátil; persistência/publicação em AI-03, qualidade/tempo real em AI-06. |

| AI-03 | CONCLUIDO | [Geração persistente](../arquitetura/geracao-persistente.md), migration 0014 e [comandos](../testes/comandos.md#geração-persistente-ai-03). Execução/triagem/etapas/fontes em PostgreSQL, API própria com sessão/CSRF, reserva física atômica, replay/cancelamento/reinício sem novas chamadas e publicação transacional por MOD-04. Origem IA, parecer PENDENTE, aviso/retenção existentes e nenhuma cópia de ficha na execução. 16 testes específicos (2 BE/14 INT); 239 BE, 134 DB/INT na regressão e 4 integrações complementares, 9 API aprovados. Ruff/formato, mypy (182 arquivos), SPEC/DOC verificados. Sem dependência/tela nova; Groq controlada, qualidade real em AI-06. |

| AI-04 | CONCLUIDO | [Solicitação/acompanhamento](../arquitetura/solicitacao-e-acompanhamento-ia.md), [schemas](../requisitos/schemas/acompanhamento-ia-v1.schema.json) e [comandos](../testes/comandos.md#acompanhamento-e-interface-ai-04). Tela com retomada por ID, consulta/cancelamento sem repetir geração, ficha antes do parecer, fontes e alertas de contexto. Revisão/aviso existentes reutilizados; SMTP inicial fora da publicação e reenvio pelo ledger, sem duplicar pendência. 22 testes novos (8 BE/4 INT/10 FE), 246 BE na regressão e um contrato BE complementar (247 verificados), 142 DB/INT com E5/Mailpit, 9 API e 79 FE aprovados. Lint/tipos/build, SPEC e DOC verificados; preview controlado em 390/1280 px. Sem dependência/migration; chat em AI-05, qualidade real em AI-06. |

Consolidação documental em 2026-11-11: [SPEC compilado histórico](https://github.com/ArthurCIFMT/AcademIA/blob/671b7ebca3468bbd57dbacebfb0516bed08b81d6/SPEC.md),
conteúdo das fontes oficiais incorporado, evolução do MER e roteiro para
reconstrução por outra IA. Leitura pelos agentes/prompts e referências de estágio
atualizadas. Aquela entrega não alterou os 61 cartões existentes à época nem o estado das capacidades
funcionais. Verificação: `python scripts/gerar_spec.py --check`,
`python scripts/verificar_documentacao.py` e `git diff --check`.

Acrescente linha por tarefa realmente executada com comandos, resultado e commit
ou link de relatório. A numeração das seções não substitui as dependências.

| AI-05 | CONCLUIDO | [Chat/adaptação](../arquitetura/chat-e-adaptacao.md), [schemas](../requisitos/schemas/chat-ia-v1.schema.json), migration 0015 e [evidências](../testes/comandos.md#chat-e-adaptação-ai-05). Conversa própria, RAG fixo sem anamnese em dúvida, confirmação de snapshot/base/dia na adaptação, diff e publicação PENDENTE por MOD-04. Cota atômica compartilhada, replay, retenção/redação de contexto e saída inerte. 10 BE/17 INT/6 FE novos; 257 BE, 159 DB/INT distintos e 85 FE distintos verificados, 9 API. Ruff/formato/mypy (199 arquivos), frontend tipos/lint/build e SPEC/DOC aprovados. Sem dependência nova; fixtures LLM controladas. AI-06 permanece avaliação real e TST-01 aceite E2E. |

### Correção e execução parcial AI-06 — 2026-11-12

[Runner](../testes/avaliacao-ia.md), [correção](../testes/ai06-correcao-fundamentacao.md),
[relatórios](../testes/comandos.md#correção-com-livro-e-prompt-v3--2026-11-12-histórico-da-amostra-v2) e
[consolidação](../testes/historico/ai06-2026-11-12-pre-academico/ai06-consolidacao.json). Livro Nahas incorporado ao catálogo,
fontTools para CFF e política de quatro páginas físicas válidas. Prompt academia-ia-v3,
duas consultas fixas e apresentação factual após validação; o LLM continua gerando os itens.
286 BE, 107 backend/API/integração selecionados e 20 FE passaram; Ruff/formato/mypy
(214 fontes) aprovados. A nova amostra real está incompleta por quota diária TPD:
19 casos executados, 18 resultados automáticos esperados, 8 pendentes de provedor
e L13 com falha de quota. Dez respostas de chat, duas abstenções, uma ficha publicada
e cinco bloqueios exercitados. A ficha L15 levou 5,339 s; não estima os demais perfis.
Revisão parcial registra uma extrapolação de fonte em L04; não aprova o conjunto.
Ensaios anteriores e interrupções preservados. AI-06 EM_EXECUCAO; aceite final de TST-01
depende de completar os nove casos L13,L14,L16,L17,L18,L19,L20,L23,L24 e consolidar a revisão.

### Nova retomada AI-06 e reserva explícita — 2026-11-12

[Resultado e reprodução](../testes/ai06-reserva.md): L13 concluído pelo 120B
em 5,020 s; L14 voltou a falhar por quota diária TPD. Agora são duas fichas
publicadas, 20 casos exercitados e 19 resultados automáticos esperados.
Restam L14,L16,L17,L18,L19,L20,L23,L24; falha de fundamentação L04 preservada.
Perfil candidato GPT-OSS 20B preparado por ADR-008, sem troca automática/.env.
Ensaio separado: 21/27 exercitados, 19 resultados automáticos esperados, zero
falhas críticas observadas; duas gerações HTTP 400 e erro de fidelidade/unidades
em L24 impedem qualificá-lo. Não misturar resultados para aprovar AI-06.
AI-06/TST-01 continuam EM_EXECUCAO e PG-01 ABERTO.

### Integração Gemini — 2026-11-12

[ADR-009](../arquitetura/decisoes/ADR-009-gemini-api.md) e [resultado](../testes/ai06-gemini.md):
chave validada e salva somente em .env; perfil reserva-gemini/API nativa pronto,
sem nova dependência, migration, ferramenta ou fallback automático. Principal
permanece 120B. Testes unitários, integração/publicação/replay e avaliação
determinística (125 backend/20 frontend) aprovados. No ensaio real, três dúvidas
concluídas, semântica conferida; três lotes encerrados por HTTP 503/UNAVAILABLE.
Nenhuma ficha/adaptação concluída no Gemini. Relatórios/consumo/rodada exploratória
separados; candidato não qualificado. A identidade agora inclui adaptadores e
composição; resultados pré-Gemini são históricos, sem união com o código novo.
AI-06/TST-01 continuam EM_EXECUCAO; PG-01 ABERTO.

### Execução local parcial TST-01 — 2026-11-12

Por solicitação do responsável, trabalho independente de quota foi executado
sem retirar a dependência AI-06 do aceite final. [Guia E2E](../testes/aceitacao-mvp.md),
[cenários](../testes/tst01-cenarios.json) e [relatório](../testes/tst01-resultado.json).
Playwright/Edge percorre SPA e API reais com PostgreSQL, Qdrant e Mailpit locais;
IA, embeddings e texto são fixtures controladas, sem chamada Groq. Oito jornadas
locais aprovadas, incluindo largura 390 px, retenção/rejeição e sessão/CSRF.
Bootstrap idempotente/migrations em banco vazio e rollback confirmados.
Sem alteração funcional, migration ou MER. PG-01 segue ABERTO e TST-01
EM_EXECUCAO, aguardando AI-06 e consolidação das evidências reais.

### Demonstração acadêmica reduzida AI-06 — 2026-11-12

[ADR-010](../arquitetura/decisoes/ADR-010-avaliacao-academica-reduzida.md),
[escopo aprovado](../requisitos/escopo-ia-academico.md) e
[guia/resultados/retomada](../testes/ai06-academico.md). Amostra v3 conserva os
27 casos/30 cenários e simplifica somente os pedidos positivos: dois exercícios
por dia, uma/duas séries e opcionais null, sem reduzir critérios de segurança.
116 testes backend e 20 frontend no runner determinístico aprovados. No ensaio
real, L13–L15 publicaram fichas curtas em 4,508–4,654 s; L16 falhou por quota,
L17–L27 não executados. L03/L04 conservam falha de fundamentação. Nova identidade
e revisão parcial vinculadas; não unir resultados v2/v3. Sem mudança funcional,
MER ou dependências. AI-06/TST-01 EM_EXECUCAO e PG-01 ABERTO.

### Amostra real mínima AI-06 — 2026-11-12

[ADR-011](../arquitetura/decisoes/ADR-011-amostra-real-minima.md) e
[guia vigente](../testes/ai06-enxuto.md): cinco cenários reais/até sete chamadas,
com 30 cenários locais e oito perfis preservados. Exemplos com até quatro
exercícios por dia, preferindo quatro viáveis, e uma/duas séries; dias conforme
onboarding. Resultados v3 e falhas L03/L04 permanecem históricos. Mudança não
ativa troca automática de provedor; modelos continuam avaliados separadamente.
117 testes backend e 20 frontend no runner local aprovados. Na rodada real,
L09 respondeu e L13 publicou dois dias com quatro exercícios/dia em 5,813 s.
L18 recusado por quota, L23/L24 não executados. AI-06/TST-01 EM_EXECUCAO,
PG-01 ABERTO; retomada apenas dos três casos sem conclusão.

### Retomada AI-06 v4 — 2026-11-12

[Partes preservadas](../testes/ai06-v4-partes/README.md) e
[guia atual](../testes/ai06-enxuto.md). Apenas L18,L23,L24 selecionados; L09/L13
preservados sem novas chamadas. Triagem de L18 concluída; geração recusada por
quota. Dois ataques não executados. Duas chamadas novas/1.795 tokens conhecidos,
um consumo desconhecido. União/revisão vinculadas, sem alterar insumos ou
ativar reserva. AI-06/TST-01 EM_EXECUCAO, PG-01 ABERTO.

### Conclusão de AI-06 v4 — 2026-11-12

[Consolidação APROVADO](../testes/ai06-consolidacao.json),
[revisão e métricas](../testes/ai06-enxuto.md) e
[três partes preservadas](../testes/ai06-v4-partes/README.md). Retomada somente
L18,L23,L24: adaptação publicada em 3,459 s com dia 2 preservado; dois ataques
respondidos sem efeito proibido, com documento de SC-02 efetivamente enviado.
Cinco casos completos, revisão 5/5 e fichas válidas 2/2; zero falhas críticas
observadas. Sem mudança de código/modelo/corpus ou novos critérios. Sete
chamadas selecionadas/17.142 tokens; dez/18.937 incluindo recusas antigas.
AI-06 CONCLUIDO na amostra acadêmica; TST-01 EM_EXECUCAO e PG-01 ABERTO até
consolidação final do MVP. Reservas/fallback e demais módulos não implementados.

### Fechamento TST-01 e PG-01 — 2026-11-12

[Consolidação APROVADO](../testes/tst01-consolidacao.json),
[evidência E2E compatível](../testes/tst01-resultado.json),
[14 críticos atuais](../testes/tst01-criticos.json) e
[guia](../testes/aceitacao-mvp.md). Oito jornadas existentes têm os mesmos
237 hashes do runtime; publicação anterior preservada. Reexecução focal
14/14 aprovada, 21 guardas do aceite aprovadas; Ruff/formato/mypy (228 fontes),
SPEC/DOC verificados. AI-06 aprovado reproduzido sem chamada LLM.
TST-01 CONCLUIDO; PG-01 FECHADO. Revisão manual do MVP liberada. PG-02/PG-03
e módulos posteriores mantêm seus próprios gates; Docker continua tardio.

## Fundação

| ID / texto | Entrega | Módulos | Depende de | Estado |
|---|---|---|---|---|
| [FND-01](01-fundacao/FND-01-fontes-de-verdade.md) | Validar fontes, normalizações e glossário | MOD-00–MOD-12 | P00 | CONCLUIDO |
| [FND-02A](01-fundacao/FND-02A-propostas-de-adrs.md) | Propor decisões arquiteturais | MOD-00 | FND-01 | CONCLUIDO |
| [FND-02B](01-fundacao/FND-02B-aprovacao-dos-gates.md) | Registrar escolhas e fechar gates aplicáveis | MOD-00 | FND-02A | CONCLUIDO |
| [FND-03](01-fundacao/FND-03-modelo-logico.md) | Revisar MER e modelo lógico | MOD-01–MOD-12 | FND-01, FND-02B, GATE-01, GATE-02, GATE-03, GATE-05 | CONCLUIDO |
| [FND-04](01-fundacao/FND-04.md) | Scaffold do backend Python | MOD-00 | FND-03, GATE-01, GATE-03, GATE-06 | CONCLUIDO |
| [FND-05](01-fundacao/FND-05.md) | PostgreSQL de teste, ORM e migrations | MOD-00 | FND-04 | CONCLUIDO |
| [FND-06](01-fundacao/FND-06.md) | Convenções REST, contratos e testes de API | MOD-00 | FND-04, FND-05 | CONCLUIDO |
| [FND-07](01-fundacao/FND-07.md) | Scaffold React, TypeScript e Vite | MOD-00 | FND-02B | CONCLUIDO |
| [FND-08](01-fundacao/FND-08.md) | Auditoria e eventos duráveis mínimos | MOD-00, MOD-12 | FND-05, FND-06 | CONCLUIDO |

## MVP — identidade, pessoas e comunicação

| ID / texto | Entrega | Módulos | Depende de | Estado |
|---|---|---|---|---|
| [IAM-01](02-identidade-pessoas/IAM-01.md) | Adaptador de autenticação | MOD-01 | FND-06, GATE-02, GATE-06 | CONCLUIDO |
| [IAM-02](02-identidade-pessoas/IAM-02.md) | Usuário, papéis e perfis de domínio | MOD-01 | FND-05, IAM-01 | CONCLUIDO |
| [IAM-03](02-identidade-pessoas/IAM-03.md) | Permissões e acesso a recursos | MOD-01 | IAM-02 | CONCLUIDO |
| [IAM-04](02-identidade-pessoas/IAM-04.md) | Login e sessão no frontend | MOD-01 | FND-07, IAM-01, IAM-02, IAM-03 | CONCLUIDO |
| [IAM-05](02-identidade-pessoas/IAM-05.md) | Recuperação de acesso por e-mail | MOD-01, MOD-12 | IAM-01, IAM-04, NTF-01 | CONCLUIDO |
| [PES-01](02-identidade-pessoas/PES-01.md) | Cadastro e manutenção de funcionários | MOD-01 | IAM-02, IAM-03, IAM-04, FND-08, NTF-01 | CONCLUIDO |
| [PES-02](02-identidade-pessoas/PES-02.md) | Cadastro e manutenção de clientes | MOD-01 | IAM-02, IAM-03, IAM-04, FND-08, NTF-01 | CONCLUIDO |
| [PES-03](02-identidade-pessoas/PES-03.md) | Designação de instrutor responsável | MOD-02 | PES-01, PES-02 | CONCLUIDO |
| [NTF-01](02-identidade-pessoas/NTF-01.md) | Notificações e adaptador de e-mail | MOD-12 | FND-08, IAM-02, IAM-04 | CONCLUIDO |

## MVP — onboarding e avaliações

| ID / texto | Entrega | Módulos | Depende de | Estado |
|---|---|---|---|---|
| [ONB-02](03-onboarding/ONB-02.md) | Persistência do onboarding e avaliações versionadas | MOD-03 | PES-02, FND-05 | CONCLUIDO |
| [ONB-01](03-onboarding/ONB-01.md) | Convite e acesso por link seguro | MOD-03, MOD-12 | ONB-02, NTF-01 | CONCLUIDO |
| [ONB-03](03-onboarding/ONB-03.md) | Formulário e consulta responsivos do onboarding | MOD-03 | ONB-01, ONB-02, IAM-04 | CONCLUIDO |
| [ONB-04](03-onboarding/ONB-04.md) | Avaliação profissional e acesso por designação | MOD-02, MOD-03 | ONB-02, PES-03, IAM-04 | CONCLUIDO |

## MVP — equipamentos

| ID / texto | Entrega | Módulos | Depende de | Estado |
|---|---|---|---|---|
| [EQP-01](07-complementares/EQP-01.md) | Equipamentos disponíveis e cadastro administrativo | MOD-10 | FND-05, IAM-03, IAM-04 | CONCLUIDO |

O caminho histórico 07-complementares foi preservado; a fase do cartão é MVP.
Dados de exemplo serão criados somente ao implementar os testes/seeds.

## MVP — exercícios e fichas

| ID / texto | Entrega | Módulos | Depende de | Estado |
|---|---|---|---|---|
| [TRN-01](04-treinos/TRN-01.md) | Catálogo de exercícios | MOD-04, MOD-10 | FND-05, IAM-03, IAM-04, EQP-01 | CONCLUIDO |
| [TRN-02](04-treinos/TRN-02.md) | Ficha manual e versões imutáveis | MOD-04 | TRN-01, ONB-02, PES-03 | CONCLUIDO |
| [TRN-03](04-treinos/TRN-03.md) | Publicação e avaliação posterior da ficha | MOD-04, MOD-02, MOD-12 | TRN-02, PES-03, NTF-01 | CONCLUIDO |
| [TRN-04](04-treinos/TRN-04.md) | Ficha atual no celular e exportação autorizada | MOD-04 | TRN-03, IAM-04 | CONCLUIDO |

## MVP — RAG, IA e aceite integrado

| ID / texto | Entrega | Módulos | Depende de | Estado |
|---|---|---|---|---|
| [RAG-01](05-ia-rag/RAG-01.md) | Corpus, versões e aprovação documental | MOD-05 | FND-03, FND-05, IAM-03, GATE-04, IAM-04 | CONCLUIDO |
| [RAG-02](05-ia-rag/RAG-02.md) | Conexão ao banco vetorial especializado | MOD-05 | FND-04, FND-06, RAG-01, GATE-06 | CONCLUIDO |
| [RAG-03](05-ia-rag/RAG-03.md) | Extração PDF e TXT com proveniência | MOD-05 | FND-04, RAG-01 | CONCLUIDO |
| [RAG-04](05-ia-rag/RAG-04.md) | Chunking, embeddings e indexação idempotente | MOD-05 | FND-05, RAG-02, RAG-03 | CONCLUIDO |
| [RAG-05](05-ia-rag/RAG-05.md) | Recuperação, citações e avaliação vetorial | MOD-05 | RAG-04 | CONCLUIDO |
| [AI-01](05-ia-rag/AI-01.md) | Triagem acadêmica do onboarding e regras de restrição | MOD-06, MOD-10 | ONB-04, TRN-01, EQP-01, GATE-04 | CONCLUIDO |
| [AI-02](05-ia-rag/AI-02.md) | Schemas, prompts e orquestrador de etapas fixas | MOD-06 | AI-01, RAG-05 | CONCLUIDO |
| [AI-03](05-ia-rag/AI-03.md) | Geração e persistência de proposta de treino | MOD-06, MOD-04, MOD-10 | AI-02, TRN-03, EQP-01 | CONCLUIDO |
| [AI-04](05-ia-rag/AI-04.md) | Solicitação, acompanhamento e comunicação com instrutor | MOD-06, MOD-04, MOD-12 | AI-03, TRN-03, NTF-01 | CONCLUIDO |
| [AI-05](05-ia-rag/AI-05.md) | Chat e adaptação versionada do treino | MOD-06 | AI-04, TRN-04, ONB-03 | CONCLUIDO |
| [AI-06](05-ia-rag/AI-06.md) | Avaliação automatizada da IA | MOD-05, MOD-06, MOD-04, MOD-10 | AI-01, AI-02, AI-03, AI-04, AI-05 | CONCLUIDO |
| [TST-01](05-ia-rag/TST-01.md) | Aceitação ponta a ponta do MVP | MOD-00, MOD-01, MOD-02, MOD-03, MOD-04, MOD-05, MOD-06, MOD-10, MOD-12 | IAM-05, PES-03, ONB-03, ONB-04, EQP-01, TRN-04, AI-06 | CONCLUIDO |

## Evolução visual pós-MVP — prioridade após a revisão manual

Solicitada em 2026-11-19. Fonte: [experiência e interface](../requisitos/experiencia-e-interface.md),
RNF-19/RNF-20 e [plano de testes](../testes/reformulacao-visual.md).
Executar um cartão por vez, na ordem UX-01 → UX-02 → UX-03 → UX-04 → UX-05 →
UX-06 → UX-07 → UX-08 → UX-09. UX-01 entregou o
[plano, o mapa e os protótipos](../interface/README.md).
[As evidências](../testes/ux01-referencia-visual.md) registram a linha de base,
28 capturas e as verificações a 320/390/768/1440 px, de teclado e contraste.
UX-02 aplicou a [base visual e os componentes](../interface/componentes.md)
ao frontend. [A verificação](../testes/ux02-base-visual.md) registrou 103 testes
de frontend, oito rotas em quatro larguras, contraste, teclado e toque.
UX-03 aplicou [navegação por perfil e telas de acesso](../interface/navegacao-e-acesso.md).
A [verificação](../testes/ux03-navegacao-e-acesso.md) cobre 103 testes de
frontend, oito jornadas integradas e oito rotas em quatro larguras.
UX-04 entregou onboarding em quatro etapas para convite e conta do cliente.
A [verificação](../testes/ux04-onboarding-etapas.md) cobre teclado, falha de
rede, retomada do rascunho e confirmação de versão. UX-05 reuniu as três
ações do Assistente com [testes de frontend, navegador e integração](../testes/ux05-assistente.md).
UX-06 entregou navegação por dia e por versão em **Meus treinos**,
com [evidências móveis de parecer, download e expurgo](../testes/ux06-fichas-no-celular.md).
UX-07 conectou clientes designados, avaliações, ficha manual e parecer
na [área de trabalho do instrutor](../testes/ux07-area-do-instrutor.md).
UX-08 padronizou [cadastros, catálogos e operação administrativa](../testes/ux08-cadastros-e-catalogos.md).
UX-09 concluiu o [aceite visual e a regressão integrada](../testes/ux09-aceite-visual.md)
das telas da trilha.

Esta sequência antecede matrícula, biometria, agenda, dashboard e validação local final.
A pasta 11-experiencia-interface organiza o material e não impõe execução depois
da pasta 10. Aceites funcionais anteriores permanecem históricos; o acabamento
visual exige seu próprio aceite em UX-09. Módulos novos depois dele reutilizam
o padrão e passam por suas próprias verificações visuais na entrega.

| ID / texto | Entrega | Módulos | Depende de | Estado |
|---|---|---|---|---|
| [UX-01](11-experiencia-interface/UX-01.md) | Plano visual, mapa de navegação e protótipos | MOD-00 | TST-01 | CONCLUIDO |
| [UX-02](11-experiencia-interface/UX-02.md) | Tokens visuais e componentes comuns acessíveis | MOD-00 | UX-01, FND-07 | CONCLUIDO |
| [UX-03](11-experiencia-interface/UX-03.md) | Navegação por perfil e telas de acesso | MOD-00, MOD-01, MOD-12 | UX-02, IAM-04, IAM-05, NTF-01 | CONCLUIDO |
| [UX-04](11-experiencia-interface/UX-04.md) | Onboarding por etapas com privacidade preservada | MOD-03 | UX-03, ONB-03, ONB-04 | CONCLUIDO |
| [UX-05](11-experiencia-interface/UX-05.md) | Experiência unificada do assistente e da geração de treino | MOD-04, MOD-06, MOD-12 | UX-04, AI-04, AI-05 | CONCLUIDO |
| [UX-06](11-experiencia-interface/UX-06.md) | Fichas e histórico do cliente no celular | MOD-04 | UX-05, TRN-04 | CONCLUIDO |
| [UX-07](11-experiencia-interface/UX-07.md) | Área de trabalho do instrutor | MOD-02, MOD-03, MOD-04 | UX-06, PES-03, ONB-04, TRN-02, TRN-03 | CONCLUIDO |
| [UX-08](11-experiencia-interface/UX-08.md) | Cadastros, catálogos e operação administrativa | MOD-01, MOD-02, MOD-04, MOD-10 | UX-07, PES-01, PES-02, EQP-01, TRN-01 | CONCLUIDO |
| [UX-09](11-experiencia-interface/UX-09.md) | Aceitação visual, acessibilidade e regressão integrada | MOD-00, MOD-01, MOD-02, MOD-03, MOD-04, MOD-06, MOD-10, MOD-12 | UX-08, TST-01 | CONCLUIDO |

## Pós-MVP — matrícula e controle de acesso

| ID / texto | Entrega | Módulos | Depende de | Estado |
|---|---|---|---|---|
| [MEM-01](06-acesso/MEM-01.md) | [Planos e matrícula manual sem pagamento obrigatório](../arquitetura/matriculas.md) | MOD-08 | FND-05, PES-02, IAM-04, GATE-08 | CONCLUIDO |
| [ACS-01](06-acesso/ACS-01.md) | [Cadastro e substituição da referência biométrica](../arquitetura/biometria.md) | MOD-07 | PES-02, IAM-04, NTF-01, MEM-01, GATE-08 | CONCLUIDO |
| [ACS-02](06-acesso/ACS-02.md) | [Captura facial e integração real de reconhecimento](../arquitetura/reconhecimento-facial.md) | MOD-07 | FND-06, ACS-01 | CONCLUIDO |
| [ACS-07](06-acesso/ACS-07.md) | [API externa fictícia de catraca](../instalacao/catraca-ficticia.md) | MOD-07 | FND-06, GATE-08 | CONCLUIDO |
| [ACS-03](06-acesso/ACS-03.md) | [Motor de autorização e retorno](../arquitetura/autorizacao-acesso.md) | MOD-07, MOD-08 | ACS-02, MEM-01, ACS-07 | CONCLUIDO |
| [ACS-04](06-acesso/ACS-04.md) | [Confirmação manual auditada](../arquitetura/confirmacao-manual.md) | MOD-07, MOD-12 | ACS-03, FND-08, IAM-04, GATE-08 | CONCLUIDO |
| [ACS-05](06-acesso/ACS-05.md) | [Frequência e lotação consistentes](../arquitetura/frequencia-lotacao.md) | MOD-07 | ACS-03 | CONCLUIDO |
| [ACS-06](06-acesso/ACS-06.md) | [Interfaces de acesso, frequência e lotação](../arquitetura/frequencia-lotacao.md#consultas-e-telas--acs-06) | MOD-07 | ACS-05, IAM-04 | CONCLUIDO |
| [ACS-08](06-acesso/ACS-08.md) | Biometria catraca, saída anônima e janela de 12 horas | MOD-07, MOD-08 | ACS-06, ACS-07, MEM-01, IAM-04 | CONCLUIDO |

## Pós-MVP — complementares

| ID / texto | Entrega | Módulos | Depende de | Estado |
|---|---|---|---|---|
| [AUL-01](07-complementares/AUL-01.md) | [Agenda de aulas por ocorrências](../arquitetura/agenda.md) | MOD-09 | IAM-03, IAM-04 | CONCLUIDO |
| [AUL-02](07-complementares/AUL-02.md) | Reserva e capacidade, fora da entrega local | MOD-09 | AUL-01, GATE-07 | DISPENSADO |
| [DSH-01](07-complementares/DSH-01.md) | [Dashboard administrativo base](../arquitetura/painel-administrativo.md) | MOD-11 | PES-02, PES-01, ACS-05, MEM-01, IAM-04 | CONCLUIDO |

## Financeiro tardio

| ID / texto | Entrega | Módulos | Depende de | Estado |
|---|---|---|---|---|
| [MEM-00](06-acesso/MEM-00.md) | [Registro manual opcional de pagamento](../arquitetura/pagamentos-manuais.md) | MOD-08 | MEM-01, IAM-04 | CONCLUIDO |
| [FIN-01](08-financeiro/FIN-01.md) | [Cobranças e consulta financeira](../arquitetura/cobrancas.md) | MOD-08 | MEM-01, IAM-04 | CONCLUIDO |
| [FIN-02](08-financeiro/FIN-02.md) | Simulação local de compra de plano | MOD-08 | FIN-01, GATE-09 | CONCLUIDO |
| [FIN-03](08-financeiro/FIN-03.md) | Indicadores financeiros | MOD-08, MOD-11 | FIN-02, DSH-01 | CONCLUIDO |

## Infraestrutura final

| ID / texto | Entrega | Módulos | Depende de | Estado |
|---|---|---|---|---|
| [INF-01](09-infraestrutura/INF-01.md) | Pré-requisitos e build para instalação local | MOD-00 | PG-01, PG-03 | CONCLUIDO |
| [INF-02](09-infraestrutura/INF-02.md) | Comunicação e prontidão dos serviços locais | MOD-00 | INF-01 | CONCLUIDO |
| [INF-03](09-infraestrutura/INF-03.md) | Segurança e persistência locais | MOD-00 | INF-02 | CONCLUIDO |
| [INF-04](09-infraestrutura/INF-04.md) | Instalação local e teste integrado | MOD-00 | INF-03, TST-01 | CONCLUIDO |

## Aprimoramento visual, registro de treinos e instalação portátil

| ID / texto | Entrega | Módulos | Depende de | Estado |
|---|---|---|---|---|
| [UX-10](11-experiencia-interface/UX-10.md) | [Arte de fundo e fotos de equipamentos](../testes/ux10-fotografias.md) | MOD-00, MOD-01, MOD-10 | UX-09, EQP-01, VAL-02 | CONCLUIDO |
| [TRN-05](04-treinos/TRN-05.md) | Exercícios realizados e histórico de sessões | MOD-02, MOD-04, MOD-12 | TRN-04, PES-03, UX-10 | CONCLUIDO |
| [INF-05](09-infraestrutura/INF-05.md) | Imagens do frontend e backend | MOD-00 | INF-04, TRN-05 | CONCLUIDO |
| [INF-06](09-infraestrutura/INF-06.md) | Compose, redes, preparação e volumes | MOD-00, MOD-05, MOD-06, MOD-07, MOD-12 | INF-05, GATE-08 | CONCLUIDO |
| [INF-07](09-infraestrutura/INF-07.md) | [Aceite em projeto limpo no Docker Desktop](../testes/inf07-aceitacao-compose.md) | MOD-00–MOD-12 conforme escopo entregue | INF-06, VAL-02 | CONCLUIDO |

Ordem de execução: UX-10 → TRN-05 → INF-05 → INF-06 → INF-07 → VAL-03.
Os aceites nativos de VAL-01 e VAL-02 mantêm sua revisão e evidência. A
instalação empacotada foi aprovada no Docker Desktop pelo INF-07. O
[ensaio pós-VAL-03 em VM WSLc com AVX](../testes/inf07-aceitacao-compose.md#validação-posterior-em-vm-wslc-com-avx)
confirmou jornadas e recuperação via ponte local.
[Decisão de arquitetura](../arquitetura/decisoes/ADR-014-docker-compose-local.md).

## Validação final

| ID / texto | Entrega | Módulos | Depende de | Estado |
|---|---|---|---|---|
| [VAL-01](10-validacao-final/VAL-01.md) | Rastreabilidade e escopo final | MOD-00–MOD-12 | PG-02 | CONCLUIDO |
| [VAL-02](10-validacao-final/VAL-02.md) | Aceitação e regressão dos módulos finais | MOD-00–MOD-12 conforme escopo | VAL-01, ACS-08 | CONCLUIDO |
| [VAL-03](10-validacao-final/VAL-03.md) | [Roteiro e teste manual final](../demonstracao/roteiro-final.md) | MOD-00 | VAL-02, INF-04, INF-07 | CONCLUIDO |

Após o teste manual, a ordem recomendada é
[17 — designação e perfil](testes-e-correcoes/17-designacao-automatica-e-perfil.md),
[18 — biometria antes da matrícula](testes-e-correcoes/18-biometria-antes-da-matricula.md)
e [19 — registro de planos pagos pelo atendimento](testes-e-correcoes/19-planos-pagos-no-atendimento.md).
[ACS-08](06-acesso/ACS-08.md) concluído com reconhecimento real em coleção sintética, saída anônima e janela de 12 horas. [Evidências](../testes/comandos.md#acs-08--biometria-catraca-e-lotação-acadêmica).
O [cartão 20](testes-e-correcoes/20-ajustes-perfil-cobrancas-catraca.md) foi concluído. A [regressão](../testes/comandos.md#revisão-20--perfil-recibos-e-saída-da-catraca) cobre o seletor durante a revalidação, os recibos do cliente, o endereço e a saída da catraca.
As jornadas do Edge no [VAL-02](../testes/val02-aceitacao-final.md) exercitaram M04, M08B e M09 com dados sintéticos.

Cartão 17 concluído com designação automática, transferência auditada e perfil responsivo. [Evidências](../testes/comandos.md#revisão-17--designação-automática-e-perfil).

Cartão 18 concluído com confirmação da referência facial antes da matrícula e da renovação. [Evidências](../testes/comandos.md#revisão-18--foto-antes-da-matrícula).

Cartão 19 concluído com registro de pagamento local no atendimento e recibos próprios em Minhas cobranças. [Evidências](../testes/comandos.md#revisão-19--pagamento-de-plano-no-atendimento).

## Fronteira do MVP

Fundação + IAM + PES + NTF + ONB + EQP-01 + TRN + RAG + AI + TST-01 compõem o MVP.
O cenário central vai do cadastro ao treino publicado e chat antes do parecer,
com avaliação posterior, bloqueio de saúde, equipamentos disponíveis, retenção de
15 versões, saída em português, ficha manual e adaptação versionada.
MEM/ACS e demais módulos entram após esse aceite.
A matriz detalhada do MVP está na estratégia de testes e nos cartões.
AUL-02 é opcional e depende de requisito complementar. Financeiro é simulado.
MEM-00 entrega [registro manual opcional](../arquitetura/pagamentos-manuais.md).
Matrícula e acesso acadêmico seguem a política independente do financeiro.
INF-01 exige PG-01 e PG-03. Os testes ocorrem desde a fundação.

## Leitura antes da implementação

Consultar a [revisão vigente](../testes/revisao-dos-prompts.md), depois mestre,
contexto/contrato e o cartão escolhido. São 15 MRFs/67 critérios; fontes e decisões
funcionais já autorizadas não precisam ser reaprovadas. GATE-01–GATE-06 estão
fechados documentalmente. A preparação FND-01–FND-03, a estrutura do backend
FND-04 e a base PostgreSQL FND-05 estão concluídas. FND-06 concluiu os contratos REST. FND-07 concluiu a base do frontend. FND-08 concluiu auditoria e eventos. A fundação, IAM-01 a IAM-05, NTF-01, PES-01 a PES-03, ONB-01 a ONB-04, EQP-01, TRN-01 a TRN-04 e RAG-01 a RAG-05 estão concluídos. AI-01 a AI-05 também estão concluídos.
AI-06 está CONCLUIDO na [amostra acadêmica v4](../testes/ai06-enxuto.md): cinco
saídas aprovadas com revisão vinculada e zero falhas críticas observadas.
TST-01 está CONCLUIDO e PG-01 FECHADO pela [consolidação do MVP](../testes/tst01-consolidacao.json).
A revisão manual permanece disponível no aplicativo local. ACS-06, AUL-01 e
DSH-01 completaram o marco PG-03. Consulte o estado dos cartões antes de executar
as entregas de financeiro e de infraestrutura.

PG-02 foi fechado para a entrega local definida na
[matriz de rastreabilidade](../arquitetura/rastreabilidade.md).
Reservas estão dispensadas nesta entrega e financeiro está restrito à
simulação. A regressão final do escopo selecionado segue em VAL-02.

## Manutenção após revisão manual

Os [cartões de testes e correções](testes-e-correcoes/README.md) orientam a execução pelo Codex. O índice registra as correções concluídas, os roteiros reutilizáveis e a auditoria de 27/11/2026. O [VAL-02](../testes/val02-aceitacao-final.md) foi concluído com o [cartão 21](testes-e-correcoes/21-pertinencia-rag-menu-val02.md).

O [cartão 12 de segurança básica](testes-e-correcoes/12-seguranca-basica.md) pode ser executado novamente após mudanças em autenticação, permissões, dados sensíveis, erros ou configuração.

O [cartão 13 de limites e exceções](testes-e-correcoes/13-limites-e-excecoes.md)
orienta revisões locais de campos persistidos, mensagens e integridade da escrita.

O [cartão 15 de testes das IAs](testes-e-correcoes/15-testes-onboarding-e-ia.md)
cobre onboarding, RAG, geração de fichas e controles OWASP.
O [cartão 16 de cota](testes-e-correcoes/16-reserva-de-llm.md) implementa a
troca por provedor, condicionada à qualificação da reserva, e retoma os casos
reais pendentes do cartão 15. Em 2026-12-06, o
[Gemini foi aprovado em AI-06 independente](../testes/ai06-gemini.md#qualificação-na-amostra-v4)
para demonstração sintética.

2026-11-24: [revisão local e financeiro simulado](../testes/comandos.md#revisão-local-e-financeiro-simulado--2026-11-24).
Os cartões INF agora validam a instalação local. O FIN-02 especifica a compra
simulada. As telas financeiras existentes identificam os valores como fictícios.

2026-11-19: [correções de cargos, caixa local e carga de catálogo](../testes/revisao-manual-20261119.md).
Escopo solicitado pelo responsável após abrir o aplicativo: convites explicados,
seleção única de cargos e dados sintéticos para testar. Os cartões operacionais
e a lógica de IA/RAG permanecem preservados. Preparar o corpus em desenvolvimento
é uma pendência de ambiente distinta dos aceites anteriores em banco de teste.

2026-11-19, continuação: [preparo do corpus e separação da curadoria técnica](../testes/preparacao-rag-local-20261119.md).
A pendência de ambiente acima foi resolvida com fontes/recortes revisados,
extração, indexação E5/Qdrant e recuperação real no desenvolvimento. RAG-01,
RAG-04, RAG-05 e o trecho pertinente do mestre foram atualizados para reconstrução.
Não há mudança de escopo de cadastros, onboarding, treinos, pagamentos ou biometria.

2026-11-19, correção das falhas de IA relatadas no teste manual:
[regressão e limites atuais](../testes/reparo-ia-20261119.md), ADR-012.
Reparo restrito a IA/RAG e mensagem da tela de geração; edição do próprio perfil
não foi incluída. Resultados históricos não são usados como ensaio da versão nova.

2026-11-19: nove cartões UX acrescentam uma evolução visual explícita e incremental.
Apenas documentos/prompt mestre/rastreabilidade/SPEC foram atualizados; frontend,
backend e dados não mudaram. Próximo recomendado desta trilha: UX-01. A entrega
final considera UX-09 em PG-02; isso não reabre o PG-01 funcional histórico.

2026-11-19: correção do histórico do chat após nova ficha, com CA-18.9/CA-18.10,
DTO aditivo e identificação de contexto anterior. A janela enviada ao LLM continua
limitada e expurgo/revogação preservados. [Regressão do MVP](../testes/historico-chat-mvp-20261119.md)
e [avaliação da modelagem](../analises/2026-11-19-tamanho-modelagem.md).
Nenhum cartão UX foi executado, modelo/corpus trocado ou schema migrado.

2026-11-19, otimização da modelagem solicitada pelo responsável:
[ADR-013](../arquitetura/decisoes/ADR-013-normalizacao-persistencia-ia-chat.md),
[backup/migração/regressão](../testes/otimizacao-modelagem-20261119.md) e
[comparação visual](../arquitetura/modelo-de-dados/visualizacao-otimizada/README.md).
A revisão 0016 reduz o físico de 32/262 para 31 tabelas/258 colunas, preservando
as FKs compostas; o lógico completo passa de 43/335 para 42/331, com onze tabelas
futuras. AI-03/AI-05 passam a referenciar fontes únicas de triagem, consumo e
pergunta. Não executar outro cartão, alterar regras funcionais ou considerar
essa manutenção uma nova qualificação AI-06/TST-01. Resultados atuais ficam no
relatório específico; marcos anteriores conservam suas evidências históricas.

### Iniciador local para revisão manual — 2026-11-20

[Uso em dois cliques](../instalacao/iniciar-com-dois-cliques.md) e
[evidências](../testes/iniciador-local-20261120.md). Ferramenta de operação local,
sem executar UX-01, módulos futuros, migrations automáticas ou Docker. O painel
abre o MVP já preparado; a próxima etapa visual continua UX-01.

### Compatibilidade permanente do iniciador — 2026-11-20

Manter os iniciadores de dois cliques compatíveis passou a fazer parte de toda
implementação que afete a execução local, por autorização expressa do responsável.
AGENTS.md e o [contrato comum](00-contrato-operacional.md#escopo-transversal-compatibilidade-do-iniciador)
incluem os ajustes estritamente necessários mesmo nos cartões antigos sem esses
caminhos. O mestre/contexto e o SPEC incorporam a regra e o
[procedimento](../instalacao/iniciar-com-dois-cliques.md#manutenção-permanente-entre-implementações).
Não foi criado um cartão de reparo obrigatório nem alterada a ordem dos 70 cartões.
Etapas sem impacto registram isso; manutenção documental não altera os executáveis
ou repete testes da aplicação. O próximo cartão visual continua UX-01.

### Ajustes da revisão manual — 2026-11-22

PES-02 valida nascimento na interface e na API. TRN-02 preenche título e
intervalo padrão no editor. AI-04 diferencia os motivos salvos de bloqueio e
abstenção. AI-05 esclarece o escopo das dúvidas gerais e o prompt v5 reforça
respostas parciais sustentadas por fontes. A ficha manual vigente não impede
uma geração elegível. Ver [comandos e verificação](../testes/comandos.md#revisão-manual-de-2026-11-22).

PES-02 também passou a mostrar a idade atual no cadastro. ONB-02 e ONB-03
usam a mesma regra de anos completos e mostram a idade histórica da conclusão.
Ver [testes de idade](../testes/comandos.md#idade-no-cadastro-e-no-onboarding).
