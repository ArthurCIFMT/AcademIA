# ADR-014 — Instalação acadêmica portátil com Docker Compose

Status: ACEITA. [Imagens web e API](../../../infra/docker/README.md) validadas
em INF-05 e [integração Compose](../../instalacao/instalacao-compose.md)
validada em INF-06. O [aceite do INF-07](../../testes/inf07-aceitacao-compose.md)
foi concedido para Docker Desktop no Windows em 07/12/2026. O responsável
adiou a validação em outra máquina ou VM com AVX por hardware para depois
de VAL-03.
Data: 2026-12-06.
Origem: solicitação do responsável por uma instalação completa com Docker
em outras máquinas, após o MVP e antes da documentação final.

## Decisão

Manter o modo nativo Windows e acrescentar uma instalação local empacotada
em Docker Compose. Esta decisão amplia a exclusividade de Docker para
CompreFace do [ADR-005](ADR-005-servicos-locais-e-entrega.md) no novo modo.
A instalação acadêmica preserva o domínio, a arquitetura e o iniciador nativo.

- Frontend React/TypeScript/Vite compilado e servido como arquivos estáticos.
  O servidor web encaminha `/api` na mesma origem para o backend FastAPI.
- O backend Python empacota os módulos do monólito modular em uma imagem.
  Portas internas tipadas, propriedade dos dados e contratos REST/JSON/OpenAPI
  seguem o [ADR-001](ADR-001-stack-e-arquitetura.md). Não criar um serviço de
  rede por módulo nem permitir acesso direto ao repositório de outro módulo.
- PostgreSQL 17 para o domínio, Mailpit para e-mail de teste, e CompreFace
  1.2.0/FaceNet e seu banco isolado como no [GATE-08](../preparacao-gate-08.md).
  A catraca principal continua na aplicação. O simulador externo é opcional
  para ensaio legado.
- Qdrant especializado permanece com armazenamento local persistente e um
  único processo de abertura, inclusive quando executado em contêiner.
  E5 mantém os pesos/revisão aprovados. Provedores de LLM continuam externos
  e selecionados pelos adaptadores vigentes. As chaves pessoais são
  opcionais para iniciar a aplicação e necessárias para os ensaios reais.
- Apenas a interface web necessita de porta publicada na operação normal.
  Portas administrativas abertas para preparação ficam em loopback. Usar
  origens coerentes com sessões/CSRF, isolamento de redes e volumes privados.
  Credenciais e dados pessoais ficam fora do Git, do build e dos logs.
- A preparação explicita migrations, primeiro administrador, catálogo de
  demonstração, corpus, pesos e credenciais biométricas. Volume nomeado
  conserva os dados entre subidas. O procedimento de parada preserva os
  volumes. Testes usam um projeto Compose independente e dados sintéticos.

## Implantação e validação

A sequência é [UX-10](../../prompts/11-experiencia-interface/UX-10.md) →
[TRN-05](../../prompts/04-treinos/TRN-05.md) →
[INF-05](../../prompts/09-infraestrutura/INF-05.md) →
[INF-06](../../prompts/09-infraestrutura/INF-06.md) →
[INF-07](../../prompts/09-infraestrutura/INF-07.md) →
[VAL-03](../../prompts/10-validacao-final/VAL-03.md).
A rodada nativa de [VAL-02](../../prompts/10-validacao-final/VAL-02.md "Aceitação e regressão dos módulos finais") permanece associada à revisão que exercitou.
O modo Docker será declarado utilizável apenas nas plataformas comprovadas.
As imagens oficiais do CompreFace têm requisitos de CPU/arquitetura a conferir
na entrega. Referências técnicas:
[Docker Compose e prontidão](https://docs.docker.com/compose/how-tos/startup-order/) e
[CompreFace 1.2.0](https://github.com/exadel-inc/CompreFace/releases/tag/v1.2.0).
