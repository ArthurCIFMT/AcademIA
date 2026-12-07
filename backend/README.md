# Backend do AcademIA

Esta pasta contém a API Python que recebe os pedidos do site, aplica as
regras da academia e acessa o banco. As instruções abaixo servem a quem vai
desenvolver ou testar a API localmente. Para o sistema completo, use o instalador.

**Para usar o site** · [Instalação guiada](../docs/instalacao/instalacao-compose.md#instalação-guiada-no-windows) · [Manual de operação](../docs/operacao/README.md)

O FastAPI é montado por `app.main:create_app`. `app/core/` contém a configuração
e a rota técnica. A fábrica valida `ACADEMIA_APP_NAME` na inicialização e usa
seu valor como título da documentação OpenAPI.

## Execução local

Prepare o PostgreSQL e o arquivo privado `.env` pelo guia de instalação
nativa. Depois, com Python 3.12 e uv, execute na raiz do projeto.
[Guia de instalação nativa](../docs/instalacao/instalacao-local.md) · [Instalação do uv](https://docs.astral.sh/uv/getting-started/installation/)

```powershell
Set-Location backend
uv sync --locked
uv run --locked --env-file ../.env uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000 --workers 1 --no-access-log
```

A API lê as variáveis do processo. O arquivo `.env.example` da raiz lista
os campos de configuração. O `.env` privado guarda os valores da sua instalação.

- `GET /health` responde HTTP 200 com JSON `{"status":"ok"}` quando a API atende requisições.
- A documentação interativa está em <http://127.0.0.1:8000/docs>.
- O contrato gerado está em <http://127.0.0.1:8000/openapi.json>.

Os erros seguem o [contrato REST](../docs/arquitetura/contratos-rest.md). A
inicialização acima desabilita o log bruto de acesso do Uvicorn.

## Verificações

A partir de `backend/`:

```powershell
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
```

`uv.lock` fixa versões diretas e transitivas. Uvicorn executa a API e
Pydantic Settings valida o ambiente. Pytest e HTTPX exercitam a aplicação,
enquanto Ruff e mypy verificam estilo e tipos.

## Banco vetorial local

Para preparar o ambiente de revisão manual, use o
[guia de preparação do RAG](../docs/instalacao/preparar-rag-local.md).
Com API parada, em backend/, execute
`uv run --locked --env-file ../.env python -m scripts.prepare_knowledge --actor UUID_DO_RESPONSAVEL`.
Curadoria HTTP é opcional e fica desativada por padrão; o chat e a geração
continuam usando normalmente o corpus preparado offline.

A conexão Qdrant usa um único processo e diretório persistente separado do
PostgreSQL. Após uv sync --locked, com a API parada, execute a partir de backend/:

```powershell
uv run --locked --env-file ../.env python -m app.modules.knowledge.vector
```

O [guia vetorial](../docs/arquitetura/banco-vetorial.md) descreve configuração,
coleção versionada, persistência, falhas e exclusão entre processos. Não é
necessário instalar um servidor nem Docker. A API fecha a conexão no shutdown;
suas rotas manuais não dependem de abrir o índice. A [extração offline](../docs/arquitetura/extracao-documental.md)
já oferece serviço interno com proveniência e registro privado de estados.
[RAG-04](../docs/prompts/05-ia-rag/RAG-04.md "Chunking, embeddings e indexação idempotente") entrega [chunking e indexação com E5 CPU](../docs/arquitetura/indexacao-documental.md).
[RAG-05](../docs/prompts/05-ia-rag/RAG-05.md "Recuperação, citações e avaliação vetorial") entrega [recuperação semântica/citações](../docs/arquitetura/recuperacao-semantica.md),
sem LLM. Geração, triagem e chat foram integrados pelos cartões [AI-01](../docs/prompts/05-ia-rag/AI-01.md "Triagem acadêmica do onboarding e regras de restrição")–[AI-05](../docs/prompts/05-ia-rag/AI-05.md "Chat e adaptação versionada do treino");
[AI-06](../docs/testes/ai06-enxuto.md) e
[TST-01](../docs/testes/aceitacao-mvp.md) registram os aceites concluídos do MVP.

## Embeddings e indexação offline

Com `.env` configurado, migration 0013 aplicada e a API parada, em `backend/`:

```powershell
uv sync --locked
uv run --locked --env-file ../.env python -m app.modules.knowledge.embeddings.provision
uv run --locked --env-file ../.env python -m app.modules.knowledge.ingestion --actor UUID_CURADOR --version UUID_VERSAO --selection CAMINHO_JSON
```

O provisionamento obtém os pesos fixados do E5 (internet, aproximadamente 470 MB),
sem chave de LLM. A inferência depois é local CPU/offline. Pesos ficam em
`backend/models/multilingual-e5-small` e fora do Git; configure caminho absoluto
por ACADEMIA_EMBEDDING_PATH se necessário. Modelo e SHA-256 estão no
[manifesto](../docs/requisitos/schemas/embedding-e5-v1.json).

A seleção JSON segue o [schema](../docs/requisitos/schemas/selecao-indexacao-v1.schema.json)
e usa offsets do artefato extraído, não texto copiado manualmente do PDF. Exige
curador administrador ativo e versão aprovada. Não indexar páginas com qualidade
pendente. Um único processo por diretório Qdrant; manutenção e API não abrem o
mesmo diretório simultaneamente. A coleção v2 preserva a v1 sem revisão de pesos.
O guia detalha retomada, falhas e quatro documentos ainda pendentes de extração.

## Recuperação técnica local

Com .env configurado, modelo provisionado e API parada, em backend/:

~~~powershell
uv run --locked --env-file ../.env python -m app.modules.knowledge.retrieval --request CAMINHO_JSON
~~~

Entrada segue o [schema](../docs/requisitos/schemas/recuperacao-v1.schema.json).
contexto_id é um UUID do contexto autorizado. Nas rotas públicas de IA/chat,
o backend resolve o titular pela sessão. A CLI é ferramenta do operador local e não substitui
a autorização REST. Coleção vazia resulta em SEM_EVIDENCIAS. Não há chamada LLM.
O guia detalha aprovação/revogação, saúde, cache e inicialização fria do modelo.

## Preparação de triagem

AI-01 entrega GET /api/v1/ia/triagem/preparacao para cliente autenticado, usando
o snapshot próprio mais recente, sem body ou seleção de outro titular. O
[contrato](../docs/arquitetura/triagem-academica.md) descreve estados, códigos,
limites e revalidação. A resposta não inclui anamnese ou resumo completo.
Sem adaptador LLM configurado, caso não bloqueado fica AGUARDANDO_ANALISE, sem geração
permitida. O serviço interno já recebe porta assistida tipada para composição;
não habilitar doubles por variável de ambiente ou entrada do cliente.

## Orquestrador fixo AI-02

[Contrato e limites](../docs/arquitetura/orquestracao-ia.md). Schemas e prompts
versionados, adaptador HTTP Groq e pontes de contexto/RAG estão implementados.
A composição exige StatePort explícito, implementado com PostgreSQL no [AI-03](../docs/prompts/05-ia-rag/AI-03.md "Geração e persistência de proposta de treino").
Não há armazenamento volátil de produção; a API de execução está descrita abaixo.
GET de preparação continua sem LLM. Testes [AI-02](../docs/prompts/05-ia-rag/AI-02.md "Schemas, prompts de execução da IA e orquestrador") usam MockTransport, sem chave
pessoal/rede Groq. Qualidade e latência reais foram avaliadas na
[amostra acadêmica de AI-06](../docs/testes/ai06-enxuto.md).
HTTPX passou de dependência de teste a runtime, sem alterar sua versão.

## Geração persistente AI-03

A revisão 0014 introduziu a geração persistente. Aplique as migrations até
a versão mais recente seguindo o guia do banco.
[Contrato, rotas e limites](../docs/arquitetura/geracao-persistente.md) · [Migrations](../database/README.md#migrations)

O POST autenticado em `/api/v1/ia/fichas/execucoes` gera a ficha do titular
com `solicitacao_id` em formato UUID e proteção CSRF.
GET/DELETE da própria solicitação consultam/cancelam sem repetir LLM.
Publicação cria origem IA/parecer PENDENTE e aplica retenção pelo MOD-04.
O uso real requer corpus, embeddings e credencial do perfil de IA
configurado. A geração se abstém quando a evidência é insuficiente.
A interface foi entregue em [AI-04](../docs/prompts/05-ia-rag/AI-04.md "Solicitação, acompanhamento e comunicação com instrutor").
O aceite de qualidade/latência está na amostra aprovada de [AI-06](../docs/prompts/05-ia-rag/AI-06.md "Avaliação automatizada da IA"); os testes
controlados deste módulo são evidência separada.

## Acompanhamento AI-04

GET próprio de execucoes/{id}/acompanhamento e contexto de versão IA para titular/
instrutor designado, sob /api/v1/ia/fichas, sem resumo privado.
[Contrato](../docs/arquitetura/solicitacao-e-acompanhamento-ia.md). O aviso usa o
mesmo evento de [TRN-03](../docs/prompts/04-treinos/TRN-03.md "Publicação e avaliação posterior da ficha") e SMTP fora da transação; GET não tenta envio.

## Chat e adaptação — AI-05

A revisão 0015 introduziu o chat. As rotas em /api/v1/ia/chat exigem sessão/CSRF;
GET não dispara geração. Dúvida funciona sem onboarding; adaptação confirma
snapshot/base e dia-alvo antes de nova triagem/publicação. O limite compartilhado
é seis novas dúvidas/adaptações por minuto/cliente. Replay conserva o UUID.
[Contrato completo](../docs/arquitetura/chat-e-adaptacao.md) e
[schema](../docs/requisitos/schemas/chat-ia-v1.schema.json).
A configuração local opcional ACADEMIA_RAG_HEALTH_CONFIG usa o
[schema de suporte](../docs/requisitos/schemas/suporte-saude-ia-v1.schema.json);
sem mapeamento/evidência pertinente, adaptação por saúde abstém-se.
Não colocar configurações privadas ou dados pessoais no Git/corpus.
A manutenção de AI-03 também expurga mensagens com mais de 90 dias.
Testes controlados não representam aceite do provedor real (AI-06).

## Avaliação IA e modelo vigente — AI-06

Configuração v2: Groq/openai/gpt-oss-120b, reasoning_effort=low e
include_reasoning=false; sem alterar etapas ou limites. A v1 é histórica.
GROQ_API_KEY e eventual ACADEMIA_LLM_PROXY_URL são apenas ambiente local.
O adaptador fixa host e TLS. A política de troca por cota é aplicada pelo
orquestrador segundo o perfil e as etapas qualificadas.
[Decisão do modelo principal](../docs/arquitetura/decisoes/ADR-006-modelo-groq-vigente.md) ·
[Configuração de IA](../docs/requisitos/configuracao-ia-rag.md#gestão-de-cota-e-reserva-por-etapa).

O [runner de avaliação](../docs/testes/avaliacao-ia.md) executa modos
determinístico/real e consolidação independente. Em backend/:
uv run --locked --env-file ../.env python -m tests.ai.evaluation --mode deterministic --output ./data/avaliacao/det-N
Usar outra pasta nova no modo real. Saídas/logs privados não entram no Git.
Falha ou abstenção permanece no relatório; o runner não repara resultados.

## Inicialização com dois cliques no Windows

Com a instalação preparada, use **Iniciar AcademIA.cmd** e **Encerrar
AcademIA.cmd** na raiz. Os atalhos usam o ambiente configurado no seu PC.
[Guia dos atalhos](../docs/instalacao/iniciar-com-dois-cliques.md).

## Prompts citados

- [Aceitação ponta a ponta do MVP (TST-01)](../docs/prompts/05-ia-rag/TST-01.md)
