# SPEC — Mapa do AcademIA

Aplicação acadêmica em português para operar uma academia, acompanhar treinos
e apoiar clientes e instrutores com IA. Este mapa aponta onde encontrar os
contratos, requisitos, dados e testes de cada capacidade.
O [índice da documentação](docs/README.md) dá acesso aos guias de instalação,
operação, verificação e demonstração.

## 1. Ordem de leitura

1. Leia [AGENTS.md](AGENTS.md) e o objetivo da tarefa.
2. Localize o módulo na [tabela de sub-specs](#6-sub-specs-por-módulo).
3. Abra a sub-spec, o cartão operacional quando aplicável e somente as seções
   de requisitos, ADRs, contratos e testes que governam a mudança.
4. Consulte módulos vizinhos quando a tarefa atravessar sua fronteira. Abra
   relatórios completos, schemas extensos e materiais do corpus sob demanda.

Para planejar uma fase, use o [prompt mestre](docs/prompts/00-prompt-mestre.md).
Para implementar, veja o [manifesto de cartões](docs/prompts/README.md) e o
[contrato comum](docs/prompts/00-contrato-operacional.md). Para reconstruir
o projeto, forneça o repositório ou os arquivos vinculados conforme o
[roteiro de reconstrução](docs/especificacao/roteiro-reconstrucao.md).

## 2. Produto e atores

O sistema reúne cadastros, atendimento, onboarding, avaliações, catálogo,
prescrição e execução de treino, agenda, matrícula, frequência, lotação
e financeiro simulado. A operação inicial atende uma única academia.

| Papel | Responsabilidade |
|---|---|
| Cliente | Preenche onboarding, consulta o próprio contexto, usa o Assistente e registra o treino realizado. |
| Atendente | Cadastra clientes, registra matrículas, prepara a referência facial e opera a catraca acadêmica. |
| Instrutor | Acompanha os clientes designados, cria e publica fichas, registra parecer e consulta sessões realizadas. |
| Administrador | Gerencia pessoas, catálogo, equipamentos, agenda, planos, designações e indicadores autorizados. |

Uma identidade pode acumular papéis. Perfis específicos de cliente e
funcionário e as condições da conta são independentes. A autorização cruza
o papel, a titularidade e a designação vigente. A curadoria do RAG é
manutenção técnica, desativada na interface por padrão.

O escopo acadêmico usa cenários sintéticos para demonstrar bloqueios e
evidências. Laudos, aprovação médica formal, cobrança real, hardware físico
de catraca e reservas de aula ficam fora da entrega demonstrada.
[Contexto e escopo](docs/requisitos/contexto-e-escopo.md).

## 3. Arquitetura e fronteiras

| Camada | Tecnologia e responsabilidade |
|---|---|
| Web | React, TypeScript e Vite. Node 24 LTS e versão npm no lockfile. |
| API | Python 3.12, FastAPI e Pydantic 2. REST, JSON e OpenAPI na fronteira. |
| Domínio | Monólito modular, comunicação síncrona por serviços e interfaces tipados. |
| Persistência | PostgreSQL, SQLAlchemy 2.x, Alembic e psycopg 3. |
| Identidade | Sessão opaca integrada e Argon2id. Papéis e autorização no backend. |
| Conhecimento | Qdrant local persistente e E5-small multilíngue com 384 dimensões e cosseno. |
| IA | Orquestrador de etapas fixas e adaptador para LLM gratuito. |
| Integrações | Mailpit para SMTP acadêmico, CompreFace 1.2.0/FaceNet e catraca simulada. |
| Operação | Windows nativo com iniciador de dois cliques ou Docker Compose local. |

O módulo proprietário aplica regras e controla suas tabelas. Módulos
consumidores usam seus serviços públicos e contratos tipados. REST,
integrações externas e eventos usam JSON conforme seus schemas. UTC e
ISO 8601 são a referência para instantes, com datas civis no fuso da
academia quando exigido pela regra de negócio. Idempotência, transações,
restrições de banco e auditoria protegem operações repetíveis e críticas.

[Stack e arquitetura](docs/arquitetura/decisoes/ADR-001-stack-e-arquitetura.md) ·
[ADRs aceitos](docs/arquitetura/decisoes/README.md) ·
[Contratos de API](docs/specs/api-contracts.md) ·
[Esquema de dados](docs/specs/database-schema.md).

## 4. Fluxos principais

### Cadastro, designação e treino

Cadastro → primeiro acesso pelo Mailpit → onboarding com idade calculada
→ snapshot concluído → ficha manual ou geração assistida. O cadastro
designa um instrutor ativo quando disponível, com histórico auditado.
Dados físicos e de saúde mantêm sua versão, titularidade e regras de acesso.

Na geração, a aplicação resume o onboarding, aplica bloqueios determinísticos
e recupera evidências semânticas específicas para a etapa. O LLM recebe
candidatos de exercícios viáveis e contexto minimizado. A publicação revalida
restrições, recursos e saída estruturada. Respostas desconhecidas, por si
sós, não bloqueiam a geração inicial, e a ficha registra o aviso de
informações incompletas. Alertas graves e contradições seguem a política vigente.

A ficha tecnicamente válida fica disponível com parecer pendente. O
instrutor designado pode aceitar, rejeitar ou publicar outra versão.
Até 15 versões publicadas completas são retidas por cliente, com regras
específicas para rejeitadas e preservação de auditoria e sessões executadas.
Carga, repetições e conclusão de uma sessão pertencem ao realizado.

### Dúvidas e adaptação

Pergunta do cliente → recuperação semântica com proveniência → resposta
em português com evidências pertinentes ou abstenção. O chat continua
disponível antes do parecer e mantém o contexto isolado por titular.
Adaptação explícita gera proposta versionada, com triagem e suporte para
restrições declaradas. Falha do provedor preserva as fichas existentes e
a criação manual.

### Matrícula e acesso

Foto de referência confirmada → plano ativo e matrícula pelo atendente →
captura da catraca → reconhecimento → autorização por vigência e limites →
entrada registrada para o cliente reconhecido. O financeiro é independente
da matrícula. A catraca acadêmica aplica janela de 12 horas por cliente,
saída anônima e lotação derivada de passagens confirmadas.

### Operação e relatórios

Catálogo, equipamentos e agenda são mantidos pelos papéis autorizados.
A administração acompanha frequência, lotação e registros financeiros
simulados. Notificações, operações críticas e mudanças de responsabilidade
mantêm autoria e histórico.

[Fluxos e exceções](docs/arquitetura/fluxos-atualizados.md) ·
[Regras de negócio](docs/requisitos/regras-de-negocio.md).

## 5. Capacidades e estágio da implementação

- O MVP foi aprovado no [teste integrado do núcleo acadêmico (TST-01)](docs/prompts/05-ia-rag/TST-01.md).
  O [marco de aceite do MVP (PG-01)](docs/prompts/README.md#gates) foi fechado.
  O manifesto e a rastreabilidade registram os critérios e as evidências.
- A [regressão final (VAL-02)](docs/prompts/10-validacao-final/VAL-02.md) validou
  o Windows nativo. A [validação da instalação Docker (INF-07)](docs/prompts/09-infraestrutura/INF-07.md)
  cobriu CompreFace, jornadas no Edge e restauração em volumes novos.
- O [roteiro de demonstração (VAL-03)](docs/prompts/10-validacao-final/VAL-03.md)
  orienta o teste manual. O [reteste em VM WSLc com AVX](docs/testes/inf07-aceitacao-compose.md#validação-posterior-em-vm-wslc-com-avx)
  confirmou as jornadas e a restauração via ponte local.
- Avaliações com provedor real são vinculadas ao perfil, à amostra e à
  versão ensaiados. O chat e a geração em execução exigem chave configurada.

[Manifesto](docs/prompts/README.md) ·
[Rastreabilidade](docs/arquitetura/rastreabilidade.md) ·
[Checklist final](docs/demonstracao/roteiro-final.md) ·
[Aceite Compose](docs/testes/inf07-aceitacao-compose.md).

## 6. Sub-specs por módulo

| Módulo | Responsabilidade | Sub-spec |
|---|---|---|
| MOD-00 | Plataforma, operação e fundação | [Plataforma](docs/specs/plataforma.md) |
| MOD-01 | Autenticação, perfis e pessoas | [Identidade](docs/specs/identidade.md) |
| MOD-02 | Responsabilidade do instrutor | [Designações](docs/specs/designacoes.md) |
| MOD-03 | Convites, dados de treino e avaliações | [Onboarding](docs/specs/onboarding.md) |
| MOD-04 | Catálogo, ficha, parecer e sessões | [Treinos](docs/specs/treinos.md) |
| MOD-05 | Corpus, ingestão e recuperação semântica | [RAG](docs/specs/rag.md) |
| MOD-06 | Triagem, chat e geração/adaptação | [IA](docs/specs/ia.md) |
| MOD-07 | Biometria, passagem e lotação | [Acesso](docs/specs/acesso.md) |
| MOD-08 | Planos, matrículas e finanças | [Financeiro](docs/specs/financeiro.md) |
| MOD-09 | Ocorrências e agenda | [Agenda](docs/specs/agenda.md) |
| MOD-10 | Capacidade e imagens de equipamentos | [Equipamentos](docs/specs/equipamentos.md) |
| MOD-11 | Indicadores e consultas administrativas | [Indicadores](docs/specs/indicadores.md) |
| MOD-12 | Auditoria, avisos e eventos duráveis | [Auditoria e notificações](docs/specs/auditoria-notificacoes.md) |

Leituras transversais: [dados](docs/specs/database-schema.md),
[API](docs/specs/api-contracts.md) e [interface](docs/specs/interface.md).
O [catálogo de módulos](docs/arquitetura/modulos.md) detalha o grafo e a
propriedade dos dados.

## 7. Fontes de verdade

| Assunto | Fonte canônica |
|---|---|
| Comportamento e critérios de aceite | [RF](docs/requisitos/requisitos-funcionais.md) e [RN](docs/requisitos/regras-de-negocio.md) |
| Segurança, desempenho e operação | [RNF](docs/requisitos/requisitos-nao-funcionais.md) |
| IA e base de conhecimento | [MRF](docs/requisitos/macrorequisitos-ia-rag.md), política de triagem e configuração |
| Decisões técnicas aceitas | [ADRs](docs/arquitetura/decisoes/README.md) |
| Dados e evolução | [Modelo lógico e migrations](docs/specs/database-schema.md) |
| Etapas, dependências e resultados | [Manifesto](docs/prompts/README.md), [rastreabilidade](docs/arquitetura/rastreabilidade-prompts.md) e [testes](docs/testes/comandos.md) |

O mapa orienta e as sub-specs indicam contratos e testes relevantes.
Requisitos, ADRs, schemas e evidências conservam sua autoridade e IDs.
Análises datadas e decisões substituídas preservam o histórico. Para
divergência material, registre a origem e atualize a fonte aprovada.

## 8. Execução, reconstrução e testes

- [Windows nativo](docs/instalacao/instalacao-local.md) e
  [Docker Compose](docs/instalacao/instalacao-compose.md) preservam
  configurações e dados separados.
- No Windows, o [instalador guiado](docs/instalacao/instalacao-compose.md#instalação-guiada-no-windows)
  prepara o projeto Compose, o banco e o primeiro administrador. Os
  [atalhos de uso diário](docs/instalacao/iniciar-com-dois-cliques.md) operam
  o ambiente escolhido. Catálogo e RAG são opções explícitas.
- [Estratégia de testes](docs/testes/estrategia.md) e
  [comandos vigentes](docs/testes/execucao.md) identificam suítes, ambiente e evidências.
- Para reconstruir, use a revisão desejada do repositório, os documentos
  vinculados, lockfiles, recursos públicos aprovados e configuração privada
  própria. Para uma tarefa pontual, basta o recorte do módulo e das fronteiras
  afetadas. [Roteiro](docs/especificacao/roteiro-reconstrucao.md).

## 9. Protocolo de alteração e manutenção

1. Identifique o requisito, as fronteiras, os testes e o escopo autorizado.
2. Atualize a fonte canônica e a sub-spec afetada no mesmo diff. Atualize
   o mapa apenas se a decisão geral, a navegação ou o estágio mudar.
3. Preserve a rastreabilidade entre requisitos, contrato, código, testes
   e cartão. Se a mudança envolver dados, revise as migrations, o modelo
   lógico e o dicionário. Preserve o [MER de origem](docs/arquitetura/modelo-de-dados/original/README.md).
4. Rode `python scripts/verificar_documentacao.py` e as suites pertinentes.
   A verificação documental confere também os limites de linhas, a cobertura
   das sub-specs e os links locais.
5. Registre a revisão e as evidências. Preserve o histórico no Git.

Os detalhes permanecem nos arquivos vinculados. O SPEC central tem teto de
500 linhas; AGENTS.md tem teto de 200; cada sub-spec tem teto de 600.
