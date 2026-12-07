# Instalação portátil com Docker Compose

O mesmo AcademIA roda em modo nativo ou neste projeto Compose. Cada modo usa
configuração e dados próprios. Os comandos abaixo partem da raiz do clone e
usam PowerShell. A configuração foi testada com Docker Engine 29.10.1,
Compose v5.8.1 e contêineres Linux/amd64 no Docker Desktop para Windows. O CompreFace 1.2.0
com FaceNet exige CPU x86-64 com AVX. Reserve espaço para imagens, cache e
volumes. A imagem da API tem cerca de 8,75 GiB e o núcleo facial cerca de
6 GB. A primeira preparação baixa os pesos públicos E5.

[Compose e dependências](https://docs.docker.com/compose/how-tos/startup-order/) ·
[CompreFace 1.2.0](https://github.com/exadel-inc/CompreFace/releases/tag/v1.2.0) ·
[Mailpit em Docker](https://mailpit.axllent.org/docs/install/docker/)

## Instalação guiada no Windows

1. Instale o Docker Desktop com contêineres Linux e extraia o ZIP do GitHub
   ou clone o repositório. Abra a pasta que contém `compose.yaml`.
2. Dê dois cliques em [Instalar AcademIA.cmd](../../Instalar%20AcademIA.cmd).
   Confirme o preparo, informe o e-mail e o nome do administrador e escolha
   se deseja carregar o catálogo sintético e preparar o RAG.
3. Quando solicitado, digite a senha do administrador no terminal. Ela tem
   de 10 a 128 caracteres e a digitação fica oculta.
4. Ao terminar, o navegador abre o endereço local. Entre com o e-mail e a
   senha escolhidos. No dia a dia, use **Iniciar AcademIA.cmd** e
   **Encerrar AcademIA.cmd**. [Guia dos atalhos](iniciar-com-dois-cliques.md).

O instalador abre o Docker Desktop, prepara `.env.compose` com senhas
aleatórias de banco, constrói as imagens, aplica as migrations e cria a
conta. O catálogo e o RAG dependem das escolhas feitas no assistente.
Para receber e-mails de teste, configurar as chaves do CompreFace e usar
um LLM real, siga o [preparo complementar](#abrir-caixa-de-e-mail-e-provisionar-biometria)
e as [opções de IA](#preparar-pesos-e-rag).

A primeira rodada precisa de acesso aos registros de imagens e pacotes.
O RAG opcional também baixa os pesos E5. Se o catálogo ou o RAG falhar após
o cadastro do administrador, o site abre com aviso e você pode preparar
a opção pendente depois. Em uma instalação já usada, encerre
a aplicação e guarde um backup antes de rodar o instalador novamente.
Use o e-mail do administrador já registrado. A senha da conta, os volumes
e os cadastros existentes são preservados. Se perder o `.env.compose` de um
projeto que já possui volumes, recupere a configuração original antes de
continuar. Se os atalhos apontarem para outra cópia, execute o instalador
na pasta da instalação desejada.

## Configurar e iniciar

Esta seção descreve a instalação manual e a preparação para manutenção.

1. Copie `.env.compose.example` para `.env.compose` na raiz, uma vez. Preencha
   as três senhas de banco com valores independentes de pelo menos 48
   caracteres hexadecimais gerados localmente. A senha da API entra numa URL
   PostgreSQL e hexadecimal dispensa escape. No PowerShell, execute este
   trecho uma vez para gerar os três valores e cole cada um no arquivo local.

   ```powershell
   $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
   try {
     1..3 | ForEach-Object {
       $buffer = New-Object byte[] 24
       $rng.GetBytes($buffer)
       [BitConverter]::ToString($buffer).Replace('-', '').ToLowerInvariant()
     }
   } finally { $rng.Dispose() }
   ```

2. Mantenha o arquivo privado. A API usa o papel `academia_dev_app` no banco
   de domínio. A primeira subida de um volume vazio inicializa o banco e
   o papel do PostgreSQL, e as migrations da aplicação seguem separadas.
   Escolha outra `ACADEMIA_COMPOSE_WEB_PORT` se a porta estiver ocupada.
   Use sempre a origem com `127.0.0.1` para login e formulários da aplicação.

3. Valide, construa e prepare os serviços. O modo normal publica só
   a SPA em `http://127.0.0.1:18081`; a API chega pelo proxy `/api`.

   ```powershell
   $dc = @('compose', '--env-file', '.env.compose', '-f', 'compose.yaml')
   docker @dc config --quiet
   docker @dc build frontend backend
   docker @dc up -d --no-build --wait --wait-timeout 300
   docker @dc ps
   ```

   Abra `http://127.0.0.1:18081/api/health` para conferir a API e
   `http://127.0.0.1:18081/api/openapi.json` para consultar o contrato.
   A saúde HTTP da aplicação mede atividade do processo. O banco
   e os demais serviços têm verificações de prontidão separadas.

## Aplicar migrations e criar o administrador

Execute os comandos abaixo com os bancos em execução. O comando do primeiro
administrador abre o prompt da senha sem eco. Você pode repetir com o mesmo
e-mail. Use uma data real de admissão ou uma data sintética de demonstração.

```powershell
docker @dc run --rm --no-deps -T backend alembic -c ../database/alembic.ini upgrade head
docker @dc run --rm --no-deps -e ACADEMIA_BOOTSTRAP_EMAIL=admin@academia.example.test -e "ACADEMIA_BOOTSTRAP_NOME=Administrador de demonstração" -e ACADEMIA_BOOTSTRAP_DATA_ADMISSAO=2026-01-01 backend python -m scripts.bootstrap_admin
```

Entre na SPA com essa conta. Em `/api/v1/auth/session`, após o login, consulte
`user_id` para obter o UUID do administrador. A carga de demonstração é
opcional e preserva cadastros existentes quando repetida.

```powershell
docker @dc run --rm --no-deps -T backend python -m scripts.seed_catalog --actor UUID_DO_ADMINISTRADOR
```

## Preparar pesos e RAG

Na primeira preparação, ou ao aplicar um novo plano de curadoria, pare a API
para excluir abertura concorrente do Qdrant. Rode os comandos sequencialmente.
Em um ambiente já usado, faça backup antes da manutenção. Se a preparação
falhar, confira o erro e conclua a etapa antes de voltar a usar as funções
de IA que dependem da base.

```powershell
docker @dc stop backend
docker @dc run --rm --no-deps -T backend python -m app.modules.knowledge.embeddings.provision
docker @dc run --rm --no-deps -T backend python -c "from app.modules.knowledge.embeddings.provision import verify; from app.modules.knowledge.embeddings.settings import EmbeddingSettings; verify(EmbeddingSettings(), full=True)"
docker @dc run --rm --no-deps -T backend python -m scripts.prepare_knowledge --actor UUID_DO_ADMINISTRADOR
docker @dc up -d --no-build --wait --wait-timeout 300 backend frontend
```

Os pesos e o corpus ficam em volumes separados. Ao iniciar normalmente, a
API usa um único worker e lê os pesos verificados. Repita a preparação
usando o mesmo projeto, ator e volumes para preservar índices e cadastros.
Para chamadas reais, preencha as opções `ACADEMIA_COMPOSE_*API_KEY` ou as
credenciais da Cloudflare conforme o exemplo versionado e a
[política de configuração e qualificação](../requisitos/configuracao-ia-rag.md).
O modo acadêmico inicia com chaves vazias. A indisponibilidade da IA preserva
cadastros, sessões e treinos manuais.

[Preparo e acervo semântico](preparar-rag-local.md).

## Abrir caixa de e-mail e provisionar biometria

Abra as interfaces auxiliares só durante a configuração ou a consulta
de mensagens. O Mailpit recebe os convites e recuperações na rede interna,
sem relay, e preserva a caixa no volume próprio. Para exibir as interfaces:

```powershell
$adm = $dc + @('-f', 'infra/docker/compose.manutencao.yaml')
docker @adm up -d --no-build --wait --wait-timeout 300 mailpit compreface-fe
```

- Em `http://127.0.0.1:18025`, abra o convite ou a recuperação de uma conta
  sintética. Os links apontam para a origem configurada da SPA.
- Em `http://127.0.0.1:18082/login`, crie uma conta técnica no CompreFace.
  Crie uma aplicação para o AcademIA com um serviço **Detection** e outro
  **Recognition**. Copie as respectivas chaves para
  `ACADEMIA_COMPOSE_FACE_DETECTION_KEY` e
  `ACADEMIA_COMPOSE_FACE_RECOGNITION_KEY` no arquivo privado. A API passa a
  acessar `compreface-fe` via DNS interno após sua recriação. As duas
  chaves ficam no backend. A catraca do sistema usa a coleção desse projeto.

[Como criar serviços no CompreFace](https://github.com/exadel-inc/CompreFace/blob/v1.2.0/docs/Face-services-and-plugins.md).

Feche a exposição de manutenção e aplique as mudanças planejadas usando
apenas o arquivo base em uma nova subida. Os bancos e volumes persistem.

```powershell
docker @adm stop backend
docker @dc up -d --no-build --wait --wait-timeout 300
docker @dc ps
```

A operação normal dispensa o simulador legado. Para um ensaio que o use,
preencha os dois tokens distintos `ACADEMIA_COMPOSE_TURNSTILE_*_TOKEN`
com valores aleatórios URL-safe de pelo menos 32 caracteres. Depois prepare
a base da catraca e suba o perfil explicitamente.

```powershell
docker @dc --profile simulador run --rm --no-deps -T turnstile python -m simulators.turnstile --prepare
docker @dc --profile simulador up -d --no-build --wait --wait-timeout 300
```

Os comandos do simulador e o retorno à API circulam na rede privada
`catraca`. Para testar um comando interativo, rode o cliente HTTP de teste
dentro dessa rede. O perfil mantém a catraca principal do sistema disponível.

## Encerrar, reabrir e preservar os dados

No Windows, após a preparação inicial, abra **Iniciar AcademIA.cmd** e use
**Encerrar AcademIA.cmd** ao terminar. Consulte o
[guia de dois cliques](iniciar-com-dois-cliques.md#uso-diário-no-docker-desktop).

Para aplicar mudanças nas imagens ou na configuração pelo terminal:

```powershell
docker @dc --profile simulador stop
docker @dc up -d --no-build --wait --wait-timeout 300
```

Mantenha o mesmo nome de projeto e o mesmo arquivo privado em cada subida.
O PostgreSQL de domínio, o PostgreSQL facial, a caixa do Mailpit, Qdrant,
corpus, extrações, fotos privadas, pesos e uploads usam volumes nomeados.
Se tiver habilitado o simulador, a base SQLite do perfil usa volume próprio.

Antes de uma restauração, registre a revisão da aplicação e faça um backup
coordenado. Pare a API e os serviços de escrita facial para suspender
alterações, guarde os dois bancos da mesma rodada com `pg_dump -Fc`
(domínio `academia_dev`, facial `frs`) e preserve os demais volumes nomeados
com o mesmo ponto de referência. O backup facial e os vínculos biométricos
do banco de domínio devem ser restaurados juntos. Preserve o arquivo privado
em armazenamento protegido separado do repositório. Use um projeto alternativo
para conferir uma restauração. O iniciador nativo continua com seu próprio
fluxo e seus próprios dados. O [ensaio de recuperação em volumes novos](../testes/inf07-aceitacao-compose.md#recuperação-em-volumes-novos)
registra os artefatos e as verificações efetuadas.

## Como a instalação foi validada

- A etapa de integração reuniu a aplicação, o banco e os serviços de apoio
  no mesmo projeto Compose. [Prompt de integração do Docker Compose (INF-06)](../prompts/09-infraestrutura/INF-06.md)
- O teste em ambiente limpo partiu da revisão publicada no GitHub e foi executado no Docker Desktop
  para Windows. Conferiu a abertura do site, a biometria e a restauração dos
  dados. [Prompt de validação (INF-07)](../prompts/09-infraestrutura/INF-07.md) ·
  [Relatório do teste e da restauração](../testes/inf07-aceitacao-compose.md)
- Uma segunda rodada em VM com AVX usou uma ponte local para acessar o site.
  [Relatório do reteste em VM](../testes/inf07-aceitacao-compose.md#validação-posterior-em-vm-wslc-com-avx).
