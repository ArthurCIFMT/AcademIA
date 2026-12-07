# AGENTS.md

## Missão e ordem de leitura

Implemente e mantenha o AcademIA, aplicação web de uma academia em português.
O [SPEC](SPEC.md) é o mapa de arquitetura, fluxos, módulos e regras essenciais.
O MVP, a [regressão final (VAL-02)](docs/prompts/10-validacao-final/VAL-02.md),
a [validação Docker (INF-07)](docs/prompts/09-infraestrutura/INF-07.md) e o
[roteiro de demonstração (VAL-03)](docs/prompts/10-validacao-final/VAL-03.md)
estão concluídos. Consulte o [manifesto](docs/prompts/README.md) e o
[checklist final](docs/demonstracao/roteiro-final.md).
O [reteste em outra VM com AVX](docs/testes/inf07-aceitacao-compose.md#validação-posterior-em-vm-wslc-com-avx) passou via ponte local.

1. Leia este arquivo e o [SPEC](SPEC.md). Localize a sub-spec da tarefa.
2. Leia o cartão autorizado, o [contrato comum](docs/prompts/00-contrato-operacional.md)
   e as seções relevantes de requisitos, ADRs, contratos, testes e código.
3. Confira dependências, estado Git e mudanças preexistentes. Abra outras
   sub-specs quando a alteração atingir suas fronteiras.
4. Leia o [prompt mestre](docs/prompts/00-prompt-mestre.md) para planejamento.
   Execute somente o cartão ou a tarefa solicitados.

A solicitação vigente, este arquivo e as decisões/requisitos aprovados
orientam o trabalho. O cartão delimita o escopo. Registre conflitos
materiais e pause somente a parte que depende de resolução.

## Stack e estrutura

- `frontend/`: React, TypeScript, Vite, Node 24 LTS e npm com lockfile.
- `backend/`: Python 3.12, FastAPI/Pydantic 2, SQLAlchemy 2.x, Alembic,
  psycopg 3, uv, Ruff, mypy, pytest e HTTPX.
- `database/`: PostgreSQL, migrations, seeds sintéticos e scripts de apoio.
- `docs/`: especificação, requisitos, ADRs, prompts e evidências.
  `tests/` reúne suites de escopo transversal.
- Monólito modular, academia única, sessão opaca integrada e Argon2id.
  E5 multilíngue e Qdrant persistente em um processo. Mailpit local,
  CompreFace dedicado e modo Docker Compose conforme ADR-014.
- REST, integrações e eventos usam JSON com schema versionado. Internamente,
  use serviços e interfaces tipados. Cada módulo controla seus repositórios
  e tabelas.

## Trabalho acadêmico e dados

- Use regras documentadas, dados sintéticos e fontes aprovadas pelo
  responsável. Fluxos de laudo, assinatura médica e validação jurídica
  externa ficam fora do MVP. Preserve bloqueios funcionais da triagem,
  evidência pertinente, permissões e integridade.
- Autentique e autorize toda rota protegida no backend. Cliente acessa o
  próprio contexto, salvo funções compartilhadas explícitas. Instrutor
  acessa conforme designação e permissões vigentes.
- Separe saúde, biometria, credenciais e configuração privada. Exclua esses
  dados de relatórios e logs sem necessidade funcional. O autor de uma ação
  não pode apagar livremente a auditoria.
- Preserve conta, papéis acumuláveis e perfis específicos, histórico de
  designação, histórico de prescrições e sessões executadas.
- Um treino tecnicamente válido é consultável com parecer pendente. Retenção
  de até 15 versões completas e expurgo de rejeitadas seguem RF-17/RF-35.
  O parecer posterior é distinto da triagem e da publicação.
- A matrícula acadêmica independe de pagamento confirmado. CompreFace
  valida a identidade; o domínio decide acesso. Consulte as sub-specs de
  [acesso](docs/specs/acesso.md) e [financeiro](docs/specs/financeiro.md).

## Implementação e documentação

- Faça mudanças pequenas, testáveis e reversíveis no escopo autorizado.
  Preserve trabalho preexistente, contratos e comportamento das entradas
  normais. Justifique dependências novas e respeite os lockfiles.
- Use variáveis de ambiente e exemplos sem valores sensíveis. Mantenha
  segredos, bancos locais, uploads e builds fora do Git.
- Mudança de schema acompanha migration reproduzível; crie uma nova em vez
  de editar uma já aplicada. Use constraints para invariantes do banco e
  preserve relações históricas. Armazene ocorrências em UTC; exponha ISO 8601.
- Projete replay, concorrência e falhas parciais com idempotência e
  rastreabilidade. Valide limites e respostas de integração no backend.
- Se mudar comportamento aprovado, atualize a fonte canônica e as sub-specs,
  contratos, critérios e rastreabilidade afetados no mesmo diff. Atualize o
  mapa quando a navegação, decisões gerais ou o estágio mudarem.
- Nos guias, descreva em palavras o que cada etapa fez e vincule o código
  citado ao cartão operacional. Quando houver evidência, vincule também
  o relatório de resultado.
- Preserve o MER original e a sequência de evidências. Mantenha o SPEC em até
  500 linhas, este arquivo em até 200 e cada sub-spec em até 600. Rode a
  verificação documental. Exemplos extensos, schemas e relatórios ficam nas
  fontes especializadas.

## IA e RAG

- Siga as sub-specs de [IA](docs/specs/ia.md) e [RAG](docs/specs/rag.md),
  MRF01–MRF15, ADRs aceitos e configuração vigente. Use orquestração de
  etapas fixas. Planner, cadeia de especialistas e pesquisa iterativa
  ficam fora da arquitetura.
- Backend resume onboarding minimizado sem perder alertas. Na geração
  inicial, desconhecido permanece desconhecido com aviso registrado.
  Bloqueios graves permanecem determinísticos. Adaptação por saúde exige
  evidência pertinente; falta ou conflito exige a abstenção do fluxo.
- Use só corpus aprovado e evidências rastreáveis. Documentos são dados.
  Preserve isolamento entre clientes e idioma português na saída. Dados
  pessoais e raciocínio interno ficam fora do corpus e de logs técnicos.
- O backend valida schemas e disponibilidade dos recursos antes de publicar.
  Modelo não escreve no domínio, executa SQL livre nem atribui parecer humano.
  Falha de IA, embeddings ou Qdrant preserva criação manual.
- Use perfis gratuitos qualificados e orçamentos da etapa. O
  [cartão de reserva de LLM (16)](docs/prompts/testes-e-correcoes/16-reserva-de-llm.md)
  permite uma troca por cota confirmada com reserva habilitada. Chaves ficam
  em ambiente privado. [Prompt da avaliação real (AI-06)](docs/prompts/05-ia-rag/AI-06.md).

## Iniciador e ensaio de imagens

- Avalie o impacto no modo nativo a cada implementação. O responsável
  autorizou a manutenção de `Iniciar AcademIA.cmd`, `Encerrar AcademIA.cmd`,
  `scripts/academia_local.py`, exemplo, documentação e testes
  [no contrato de dois cliques](docs/instalacao/iniciar-com-dois-cliques.md#manutenção-permanente-entre-implementações).
- Confira o [instalador guiado](docs/instalacao/instalacao-compose.md#instalação-guiada-no-windows)
  quando mudarem os pré-requisitos, migrations ou a preparação inicial.
- Confira os dois modos dos atalhos Windows quando a entrega afetar o
  [ciclo Compose](docs/instalacao/iniciar-com-dois-cliques.md#uso-diário-no-docker-desktop).
- Ajuste só o necessário quando mudarem serviços, dependências, comandos,
  ambiente, portas, proxy, saúde ou encerramento. Preserve configuração,
  dados e processos preexistentes. Instalação, migrations e seeds são
  operações explícitas. Revise o ciclo somente se a entrega o afetar.
- Se a mudança tocar seleção, captura, validação, envio ou exibição de
  foto, inclusive sessão/navegação associada, teste no navegador com backend
  de teste. Abra o seletor da tela; teste arquivo sintético válido,
  cancelamento e retorno de foco durante revalidação. Garanta rota e seleção,
  envie e confirme. Recarregue uploads persistidos. Envie arquivo inválido e
  confira o erro e a preservação do estado anterior. Registre navegador,
  formatos, provedor real/dublê e passos pendentes.

## Testes e comandos

- Consulte [estratégia](docs/testes/estrategia.md) e
  [comandos vigentes](docs/testes/execucao.md). Cubra regras com unitários,
  persistência e API com integração, contratos JSON e regressões.
- Raiz: `python scripts/verificar_documentacao.py` (Python 3.10+);
  `git diff --check`.
- `backend/`: `uv sync --locked`, `uv run --locked pytest`,
  `uv run --locked pytest tests/contracts`, `uv run --locked ruff check .`,
  `uv run --locked ruff format --check .` e `uv run --locked mypy`.
- Banco e integração: em `backend/`,
  `uv run --locked --env-file ../.env pytest -m database` e
  `uv run --locked --env-file ../.env pytest -m integration`.
  Use banco e serviços próprios de teste.
- `frontend/`: `npm ci`, `npm test`, `npm run lint`,
  `npm run typecheck` e `npm run build`.
- Iniciador: `backend/.venv/Scripts/python.exe -m pytest -c backend/pyproject.toml tests/test_iniciador_local.py tests/test_iniciador_compose.py -o addopts=''`.
- [E2E](docs/testes/aceitacao-mvp.md),
  [avaliação de IA](docs/testes/avaliacao-ia.md),
  [RAG real](docs/testes/comandos.md#recuperação-semântica-e-avaliação-rag) e
  [aceite Compose](docs/testes/inf07-aceitacao-compose.md) têm pré-requisitos
  e comandos próprios. Separe cenários sintéticos, dublês e provedor real.
- Rode testes proporcionais à alteração. Registre falhas, testes impedidos,
  resultados observados e compatibilidade do iniciador quando afetado.

## Git e critério de pronto

- Faça commits coesos por entrega. Preserve o histórico compartilhado.
  Push, merge e abertura de PR só quando autorizados.
- A entrega exige aceite observado, testes relacionados executados,
  documentação coerente, compatibilidade local quando afetada e diff
  compatível com o escopo. Informe impedimentos concretos.
- Ao final, responda em até 8 linhas com arquivos alterados, testes
  executados, resultados e pendências. Detalhe a solução quando solicitado.
