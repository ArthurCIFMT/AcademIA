# INF-06 — Orquestração local de todos os serviços com Compose

## Metadados

- Fase: Infraestrutura Docker, serviços e preparação.
- Estado de execução inicial: BLOQUEADO até concluir dependências.
- Dependências: INF-05, GATE-08.
- Requisitos: RNF-03, RNF-05, RNF-06, RNF-07, RNF-08, RNF-09, RNF-10, RNF-11, RNF-12, RNF-15, RNF-17.
- Módulos: MOD-00, MOD-05, MOD-06, MOD-07, MOD-12.

## Tarefa e referências

Orquestrar o AcademIA e suas dependências locais com Docker Compose.
Leia [AGENTS.md](../../../AGENTS.md), [SPEC](../../../SPEC.md), o
[contexto](../00-contexto-de-execucao.md), o [contrato](../00-contrato-operacional.md),
[ADR-014](../../arquitetura/decisoes/ADR-014-docker-compose-local.md),
[primeiro administrador](../../instalacao/primeiro-administrador.md),
[preparo local do RAG](../../instalacao/preparar-rag-local.md),
[preparação do CompreFace](../../arquitetura/preparacao-gate-08.md) e a
[ordem de inicialização no Compose](https://docs.docker.com/compose/how-tos/startup-order/).

## Escopo e restrições

- `compose.yaml`, `infra/docker/`, exemplo de configuração Compose e regras
  de exclusão, testes de configuração/integração e guias afetados.
- Backend somente para parâmetros e composição dos adaptadores existentes,
  como origem HTTP local, bind e SMTP, se necessário. Preservar o modo nativo
  com checagem de regressão. Sem mudar regras de domínio, REST/DTOs, schema,
  corpus, embeddings, contratos de IA ou regras de biometria.
- Nenhum segredo ou configuração de desenvolvimento pode ser requisito do
  clone. Usar arquivo de ambiente de Compose separado e ignorado no Git, com
  exemplo versionado e sem credenciais. Proteger a interface da aplicação,
  SMTP, Postgres e administração do CompreFace. Proibir `latest`, modo
  privilegiado, socket do Docker, rede do host e comandos que removam volumes
  como procedimento padrão.

## Entregáveis e critérios de aceite

1. Um projeto Compose sobe frontend, backend Python com os módulos entregues,
   PostgreSQL 17, Mailpit e CompreFace dedicado com seu banco isolado. O simulador
   HTTP legado pode ser iniciado por perfil explícito de ensaio. A catraca
   padrão funciona na aplicação. Qdrant local persistente fica sob um único
   processo no backend, separado do PostgreSQL. E5 local usa pesos fixados e
   previamente verificados. LLMs gratuitos continuam pelos adaptadores existentes.
2. Rede interna usa DNS de serviço e portas privadas. Preservar saída de rede
   para as integrações externas autorizadas e para o provisionamento explícito.
   A SPA é publicada
   em loopback por padrão e faz proxy `/api` na mesma origem. Interfaces de
   manutenção abrem em loopback somente quando explicitamente necessárias.
   Adapte o transporte SMTP em Compose apenas para o Mailpit interno permitido,
   sem relay externo. Mantenha CSRF, cookies, limites de upload e autorização.
3. Preparação explícita e reproduzível, em etapas ou comandos de administração:
   criar schema via Alembic, cadastrar primeiro administrador, carregar seeds
   sintéticos quando selecionados, provisionar pesos/preparar RAG e configurar
   a coleção/aplicativo CompreFace. Reusar os comandos e hashes existentes.
   Manter exclusão mútua entre a API e a CLI que abre o diretório Qdrant.
   Repetir a preparação sem duplicar dados ou apagar cadastros.
4. Usar healthchecks e ordem de prontidão sem sleeps arbitrários. Volumes
   nomeados preservam PostgreSQL, Qdrant, corpus/extrações, uploads privados e
   públicos, caixa de teste e banco facial. Manter pares de backup de referências
   biométricas e CompreFace. Segredos, dados do host e volumes nativos ficam
   separados. Ausência de chave de LLM ou indisponibilidade externa se traduz
   em estado controlado e preserva cadastro, treino manual e operação geral.
5. O guia começa em um clone com Docker/Compose compatíveis, incluindo os
   passos explícitos de configuração e primeiro acesso. Iniciar, consultar
   saúde, encerrar e reabrir são operações documentadas e previsíveis.
   Especificar CPU/arquitetura e pré-requisitos comprovados, sem prometer
   suporte a plataformas ainda não testadas.

## Testes e registro

Usar `docker compose config --quiet` e projeto/volumes sintéticos isolados.
Conferir build, rede, prontidão, migrations idempotentes, visibilidade das
portas, repetição da preparação, persistência ao recriar serviços, falha
controlada sem chave e paridade do modo nativo afetado. Registrar as versões e
comandos reais em [testes](../../testes/comandos.md). DOC/SPEC/diff e lint/tipos
afetados são obrigatórios. O aceite ponta a ponta em outra máquina fica em
INF-07. Siga GATE-05 e o relatório de até oito linhas.
