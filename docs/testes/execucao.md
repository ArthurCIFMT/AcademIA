# Executar verificações do AcademIA

Use os comandos desta página para uma rodada nova. O [registro de comandos](comandos.md)
preserva a evidência e as versões dos ambientes de rodadas anteriores. Confira no
[manifesto](../prompts/README.md) os testes específicos do cartão em execução.

## Documentação

Na raiz, com Python 3.10 ou superior:

~~~text
python scripts/verificar_documentacao.py
git diff --check
~~~

O verificador lê links e âncoras locais, requisitos e critérios, grafo dos
cartões, manifesto, rastreabilidade, modelo de dados, MER e acervo. O parâmetro
`--json` devolve o relatório estruturado. Verifique endereços externos à parte.

## Backend e contratos

Em `backend/`, com Python 3.12 e uv:

~~~text
uv sync --locked
uv run --locked pytest
uv run --locked pytest tests/contracts
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
~~~

O comando pytest padrão exclui os marcadores `database` e `integration`.
Prepare um [PostgreSQL de teste dedicado](../../database/README.md#transações-e-testes)
e configure `ACADEMIA_TEST_DATABASE_URL` no ambiente privado antes das suítes
seguintes. Os testes de integração com serviços reais têm pré-requisitos próprios.

~~~text
uv run --locked --env-file ../.env pytest -m database
uv run --locked --env-file ../.env pytest -m integration
~~~

## Frontend e iniciador

Em `frontend/`, com Node 24 e npm 11:

~~~text
npm ci
npm test
npm run lint
npm run typecheck
npm run build
~~~

Na raiz, após preparar o ambiente Python do backend no Windows:

~~~text
backend/.venv/Scripts/python.exe -m pytest -c backend/pyproject.toml tests/test_iniciador_local.py tests/test_iniciador_compose.py -o addopts=''
~~~

Para fluxos de foto, siga o [ensaio de imagens do AGENTS](../../AGENTS.md#iniciador-e-ensaio-de-imagens),
incluindo seleção, cancelamento, retorno de foco, persistência e arquivo inválido.

## Ensaios com serviços

| Ensaio | Procedimento |
|---|---|
| Ponta a ponta no modo nativo | [Aceite do MVP](aceitacao-mvp.md) com banco dedicado, Mailpit e Playwright |
| RAG de verdade | [Ensaio E5/Qdrant](comandos.md#recuperação-semântica-e-avaliação-rag) |
| Avaliação determinística e com LLM real | [AI-06](avaliacao-ia.md), [amostra acadêmica e limites](ai06-enxuto.md) e [preparação do RAG](../instalacao/preparar-rag-local.md) |
| Reconhecimento e recuperação em Compose | [Procedimento INF-07](inf07-aceitacao-compose.md#reproduzir-as-jornadas) com CompreFace e fotos sintéticas |
| Demonstração manual | [Roteiro por papel](../demonstracao/roteiro-final.md), com sessões de navegador separadas |

Registre modo, revisão, dependências reais ou dublês, comandos, critérios,
resultados, casos pulados e o motivo. Use dados sintéticos nos ensaios.

## Prompts citados

- [Avaliação automatizada da IA (AI-06)](../prompts/05-ia-rag/AI-06.md)
- [Aceite da instalação Docker em ambiente limpo (INF-07)](../prompts/09-infraestrutura/INF-07.md)
