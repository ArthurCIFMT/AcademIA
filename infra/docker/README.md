# Imagens portáteis do AcademIA

Esta pasta define como o Docker constrói e conecta as imagens do site e
da API. Para instalar o AcademIA completo no Windows, comece pelo instalador
guiado. Os comandos abaixo servem para inspecionar ou construir uma imagem
separadamente.

**Para usar o site** · [Instalação guiada](../../docs/instalacao/instalacao-compose.md#instalação-guiada-no-windows) · [Manual de operação](../../docs/operacao/README.md)

## Construir imagens separadamente

Execute os comandos na raiz do repositório, com Docker em modo Linux e
BuildKit habilitado.

```powershell
docker build --platform linux/amd64 -f infra/docker/frontend.Dockerfile -t academia-frontend:inf05 .
docker build --platform linux/amd64 -f infra/docker/backend.Dockerfile -t academia-backend:inf05 .
```

## Imagem web

A primeira etapa usa Node 24.22.3 e npm 11.6.2 para instalar do lockfile e
compilar com TypeScript e Vite. O Nginx 1.30.6 serve o resultado na porta 8080
com UID 101. As bases são fixadas por versão e digest. [Node oficial](https://hub.docker.com/_/node/) · [Nginx oficial](https://hub.docker.com/_/nginx)

- A SPA usa /api e desativa o painel técnico de curadoria por padrão.
  Recargas de caminhos React devolvem o index.html. O HTML revalida a cada
  consulta e os arquivos versionados em /assets/ têm cache imutável.
- A API é encontrada pelo DNS Docker com o nome backend, na porta 8000.
  /api/health e /api/openapi.json chegam aos caminhos correspondentes da API.
  As rotas /api/v1, seus parâmetros, cookies e erros do backend são preservados.
  Arquivo ausente e indisponibilidade do proxy têm resposta JSON.
- Fotos sob /images/ viajam com a imagem web. Fotos cadastradas continuam
  vindo pelas rotas da API, com as permissões existentes.
- Para autenticação, ACADEMIA_AUTH_ORIGIN contém a URL exata vista pelo
  navegador, incluindo a porta publicada. HTTP com
  ACADEMIA_AUTH_ALLOW_LOCAL_HTTP=true é aceito apenas em loopback. O Nginx
  define Host e cabeçalhos encaminhados. Para confiar nos encaminhados,
  configure FORWARDED_ALLOW_IPS somente para o proxy ou a rede privada
  que isola a API.

## Imagem Python

A etapa de dependências usa a mesma base Debian slim e Python 3.12.16 do
runtime. O uv 0.13.13 respeita uv.lock e instala somente as dependências de
execução. O UID 10001 inicia o Uvicorn com um worker, preservando o uso
exclusivo do Qdrant local por processo. A escuta usa UVICORN_HOST e
UVICORN_PORT, com porta padrão 8000. Os logs de acesso brutos estão
desativados. O /health mede vivacidade HTTP. [Python oficial](https://hub.docker.com/_/python/) · [uv em Docker](https://docs.astral.sh/uv/guides/integration/docker/)

A imagem inclui código, migrations, seeds, schemas, seleções aprovadas e
os documentos catalogados do repositório. A preparação é explícita, em
processo dedicado, a partir de /opt/academia/backend. Exemplos de comandos
nesse diretório:

```text
alembic -c ../database/alembic.ini upgrade head
python -m scripts.bootstrap_admin
python -m scripts.seed_catalog --actor UUID_DO_ADMINISTRADOR
python -m app.modules.knowledge.embeddings.provision
python -m scripts.prepare_knowledge --actor UUID_DO_ADMINISTRADOR
```

Cada comando usa suas variáveis já documentadas e portas dos serviços
configurados. A imagem contém os insumos versionados; o build e o start
não preparam banco, catálogo, biometria, corpus ou pesos. data, models e
uploads começam vazios, graváveis pelo usuário da API, e são pontos para
persistência no [INF-06](../../docs/prompts/09-infraestrutura/INF-06.md "Orquestração local de todos os serviços com Compose"). A aplicação usa PyTorch na CPU. O lockfile Linux
também traz bibliotecas CUDA como dependências transitivas, o que
responde pela maior parte do tamanho da imagem. Nenhuma GPU é necessária.

## Verificação isolada

```powershell
python infra/docker/verificar_imagens.py
python infra/docker/verificar_imagens.py --edge
```

O ensaio usa PostgreSQL 17 descartável e uma rede com identificadores
gerados no momento. Apenas a web recebe uma porta de loopback. A primeira
forma usa apenas Python e Docker no host. A opção Edge também usa Node,
as dependências de teste do frontend e Microsoft Edge locais para
verificar upload pelo navegador. A autenticação usa credenciais sintéticas
em memória. O ensaio remove seus contêineres e sua rede ao terminar.

A instalação integrada usa as imagens, redes e volumes do INF-06. O
ensaio [INF-07](../../docs/prompts/09-infraestrutura/INF-07.md "Aceite da instalação Docker em ambiente limpo") registra o aceite em um ambiente limpo.
[Instalação integrada](../../docs/instalacao/instalacao-compose.md) ·
[Resultados do aceite](../../docs/testes/inf07-aceitacao-compose.md).
