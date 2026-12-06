# INF-05 — Imagens portáteis do frontend e backend

## Metadados

- Fase: Infraestrutura Docker após a validação nativa.
- Estado de execução inicial: BLOQUEADO até concluir dependências.
- Dependências: INF-04, TRN-05.
- Requisitos: RNF-01, RNF-02, RNF-04, RNF-06, RNF-08, RNF-10, RNF-11, RNF-12.
- Módulos: MOD-00.

## Tarefa e referências

Empacotar a SPA e a API em imagens distintas, preservando o monólito modular.
Leia [AGENTS.md](../../../AGENTS.md), [SPEC](../../../SPEC.md), o
[contexto](../00-contexto-de-execucao.md), o [contrato](../00-contrato-operacional.md),
[ADR-001](../../arquitetura/decisoes/ADR-001-stack-e-arquitetura.md),
[ADR-014](../../arquitetura/decisoes/ADR-014-docker-compose-local.md) e os guias
do [frontend](../../../frontend/README.md) e [backend](../../../backend/README.md).

## Escopo e restrições

- Criar `infra/docker/` para Dockerfiles e configuração do servidor estático/proxy.
  Usar arquivos `.dockerignore` por Dockerfile ou na raiz do contexto de build.
- Verificar `frontend/package-lock.json` e `backend/uv.lock`; manter os lockfiles
  vigentes e a stack definida. Limitar adaptações a parâmetros de build e
  inicialização relacionados e seus testes. Integrar os serviços no próximo cartão.
- Preservar REST/OpenAPI e DTOs JSON nas fronteiras. Chamadas internas continuam
  tipadas e o banco segue sob responsabilidade dos módulos existentes.
- Não versionar chaves, arquivos privados, bancos, uploads ou diretórios do host.
  Não incluir segredos em `ARG`, imagem, bundle, histórico ou logs. Não executar
  migrations, seed, provisionamento biométrico ou preparo do RAG durante o build.

## Entregáveis e critérios de aceite

1. Build por estágios a partir do repositório e lockfiles. Fixar bases e versões
   justificadas; manter o runtime enxuto e sem privilégios elevados sempre que
   o artefato permitir. Documentar a plataforma para a qual o build foi testado.
2. A SPA usa arquivos estáticos, fallback de rotas React e proxy na mesma origem
   em `/api`. Caminhos de API, imagens públicas autorizadas e erros genuínos
   mantêm o contrato. Não devolver HTML por erro de API ou de ativo. Conferir
   recarga de rota profunda, cache dos ativos versionados e origem de sessão.
3. A API roda com um worker, configurável por ambiente, com logs saneados,
   `/health` e `/openapi.json`. Os caminhos necessários a migrations, seeds
   e CLIs existentes podem ser usados por um processo dedicado. Emenda de
   compatibilidade do iniciador nativo somente se afetado.
4. As imagens são construídas sem depender de binários, volumes de dados,
   diretório `.git`, caminho absoluto ou configuração privada do host. As
   referências de imagens de UX-10 e os fluxos de TRN-05 acompanham o build.

## Testes e registro

Registrar os comandos concretos de `docker build` e smoke test das duas imagens
no [registro de comandos](../../testes/comandos.md). Conferir saída de build,
rotas profundas, proxy em teste, saúde e OpenAPI quando a API for provisionada
no ensaio. Verificar lockfiles, exclusão de dados privados, lint/tipos/build
afetados e DOC/SPEC/diff. A execução de Compose integrado fica em INF-06/07.
Siga GATE-05. Informe resultados, pendências e o próximo ID em até oito linhas.
