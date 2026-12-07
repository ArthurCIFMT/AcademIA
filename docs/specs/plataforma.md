# Plataforma e operação — MOD-00

A plataforma mantém FastAPI, a SPA compilada, contratos de transporte,
configuração, arquivos privados, padrões de segurança e ambiente de teste.
A infraestrutura local serve os módulos por portas definidas em cada
contrato. O [mapa do projeto](../../SPEC.md) indica as demais capacidades.

## Arquitetura e operação

- A SPA React usa a mesma origem da API, encaminhada por proxy. A API
  roda em Python e mantém um banco PostgreSQL de domínio.
- Identidade, negócio e persistência têm propriedade por módulo. Tempo
  consistente, idempotência e erros sanitizados são responsabilidades
  transversais. O acesso de navegador a rotas protegidas passa pela sessão
  e autorização do backend.
- No Windows, os atalhos de dois cliques operam o modo nativo ou o Compose
  configurado. Cada modo usa configuração e dados próprios e exige
  preparação explícita. Mudanças de infraestrutura respeitam o contrato do iniciador.
- O modo Compose empacota frontend e backend em imagens separadas. O
  PostgreSQL facial é separado do banco de domínio. Qdrant abre em um
  processo e usa volumes para dados, pesos e uploads.
- No Compose normal, a SPA publica em loopback. O overlay de manutenção
  expõe Mailpit e o console facial localmente durante o preparo. Gestão de
  segredos, volumes e backups permanece separada do modo nativo.

## Fontes para a mudança

| Tema | Fonte |
|---|---|
| Stack e arquitetura modular | [ADR-001](../arquitetura/decisoes/ADR-001-stack-e-arquitetura.md) |
| Academia única e tempo | [ADR-003](../arquitetura/decisoes/ADR-003-academia-git-e-tempo.md) |
| Serviços nativos e Compose | [ADR-005](../arquitetura/decisoes/ADR-005-servicos-locais-e-entrega.md), [ADR-014](../arquitetura/decisoes/ADR-014-docker-compose-local.md) |
| Dependências | [API](../../backend/pyproject.toml), [SPA](../../frontend/package.json), [lockfiles](../../backend/uv.lock) e [npm](../../frontend/package-lock.json) |
| Configuração inicial | [Ambiente da API](../../.env.example), [SPA](../../frontend/.env.example), [iniciador nativo](../../iniciador.local.example.json), [iniciador Compose](../../iniciador.compose.local.example.json) e [ambiente Compose](../../.env.compose.example) |
| Instalação e manutenção | [Nativa](../instalacao/instalacao-local.md), [instalador e comandos Compose](../instalacao/instalacao-compose.md), [iniciador](../instalacao/iniciar-com-dois-cliques.md), [imagens](../../infra/docker/README.md) |
| Restrições de qualidade | [RNF](../requisitos/requisitos-nao-funcionais.md) |

## Aceite

Use as suites INF e de segurança/contrato pertinentes. Exercite instalação
limpa, saúde, OpenAPI, integração de serviço e preservação de volumes.
A [validação nativa](../testes/val02-aceitacao-final.md) e o
[aceite Compose](../testes/inf07-aceitacao-compose.md) têm revisões próprias.
A demonstração atual cobre Windows e Docker Desktop para Windows.
O [ensaio posterior em VM WSLc com AVX](../testes/inf07-aceitacao-compose.md#validação-posterior-em-vm-wslc-com-avx) passou via ponte local.
[Comandos](../testes/comandos.md).
