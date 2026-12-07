# INF-07 — Aceite da instalação Docker

Rodada de 06/12/2026 sobre a revisão `9b9366b29192af7dbf64421fe70c5438247ae86e`.
**Aceite acadêmico concluído em 07/12/2026 no Docker Desktop para Windows.**
O responsável aprovou essa plataforma para o [INF-07](../prompts/09-infraestrutura/INF-07.md "Aceite da instalação Docker em ambiente limpo") e adiou a jornada em
outra máquina ou VM com AVX por hardware para depois de [VAL-03](../prompts/10-validacao-final/VAL-03.md "Documentação e roteiro de demonstração acadêmica"). O ensaio
usou contas, fotos e volumes sintéticos dedicados. O modo nativo permanece
com a evidência própria de [VAL-02](val02-aceitacao-final.md).

## Checkout e execução local

A exportação de `git archive --format=tar HEAD` corresponde à revisão publicada.
O SHA-256 do tar foi
`7b4eb9dcc151ec345a008caa7d65c972f43e8930d6c0ba2d1364ec212564e7d9`.
A pasta extraída começou sem Git, credenciais, pacotes instalados, pesos ou
dados do host. A execução usou Docker Desktop no Windows, Engine 29.10.1,
Compose v5.8.1, Linux/amd64. Portas e nomes de projeto foram exclusivos.
`docker compose config --quiet`, builds das duas imagens, prontidão e o
preparo da revisão 0032 passaram. Duas aplicações da migration, repetição
do bootstrap e da carga de catálogo preservaram os cadastros.
O E5 foi baixado e verificado por hash. Com a API parada, o preparo
registrou 24 ingestões no Qdrant real.

| Ensaio em Microsoft Edge 158.0.4370.61 | Resultado |
|---|---|
| Acesso autorizado e perfis móveis | Passou em 375 px. Exercitou convidado, papéis, fotos JPEG/PNG de perfil, matrícula, primeiro reconhecimento e saída. Lotação 0 → 1 → 0, segunda entrada em 12 horas recusada e frequência com isolamento. |
| CompreFace e dados de teste | CompreFace 1.2.0/FaceNet real. A referência e a nova captura são quadros distintos da identidade sintética de DigiFace-1M usada no ensaio. As chaves são exclusivas da rodada. |
| Financeiro e painel | A jornada de acesso passou pelo registro simulado e pelo painel administrativo. |
| Onboarding, ficha e agenda | Passou em 390 px. Convite real no Mailpit, rascunho, reabertura, conclusão, agenda editável conforme papel, ficha manual publicada, consulta antes do parecer e parecer do instrutor. |
| [TRN-05](../prompts/04-treinos/TRN-05.md "Registrar exercícios realizados e consultar histórico") | Passou em 390 px. Exercício marcado como feito, carga e repetições informadas e sessão consultada no histórico após recarga. |
| Assistente e geração | Pergunta recuperou evidência com Qdrant/E5 real. A credencial ausente foi tratada na resposta. A geração falhou de forma controlada, com a ficha manual preservada. O ensaio usou chaves externas vazias. |
| Equipamentos e fotos | Passou em 390 px. Seletor da página, cancelamento, foco com sessão em revalidação, envio PNG, recarga e catálogo público. JPG inválido foi rejeitado com a imagem anterior preservada. |

[DigiFace-1M, imagens renderizadas da revisão usada no GATE-08](https://github.com/microsoft/DigiFace1M/tree/1d173f305de9afefafb8589ce8e726ec685863e5/docs/img).

## Recuperação em volumes novos

A API, o frontend, a caixa de teste e as interfaces de escrita da biometria
foram parados para o backup coordenado. Os dumps de `academia_dev` e `frs`
foram copiados pelo Compose e acompanhados dos arquivos dos volumes da API
(`data`, `models` e `uploads`) e do Mailpit. Os arquivos gerados foram
identificados por SHA-256 na saída privada da rodada.

O novo projeto usou senhas de banco e portas diferentes. Restauraram-se o banco
de domínio com o dono `academia_dev_app` e o banco facial com o papel do
serviço. Os volumes foram extraídos com seus identificadores de usuário
e grupo. O novo ambiente confirmou login, foto de perfil, imagem do catálogo,
lotação, histórico de treino, busca semântica, mensagens e uma nova detecção
reconhecida acima de 0,95 na coleção restaurada.
Após remover a configuração de manutenção, apenas a SPA ficou publicada
em loopback. Os projetos da rodada foram parados com os volumes preservados.

## VM independente e pendências

Foi criado um convidado Ubuntu 24.04.5 LTS Linux/x86_64 com 4 vCPUs,
8 GiB, QEMU/WHPX, Docker Engine 29.10.1 e Compose v5.8.1. A exportação
do Git teve o mesmo SHA-256 dentro do convidado. As imagens das dependências
foram obtidas pelo daemon do Ubuntu. O ambiente é separado do Docker
Desktop usado na primeira rodada.
Os builds das duas imagens terminaram com sucesso. Frontend, backend,
PostgreSQL e Mailpit subiram na VM. As migrações foram aplicadas duas vezes,
o administrador de teste autenticou-se e /api/health e /api/openapi.json
responderam pelo proxy. O ensaio da VM cobriu esses serviços.

O QEMU 11.1.0 permitiu a instalação do Ubuntu, mas o kernel convidado
desabilitou XSAVE e AVX devido à inconsistência de tamanhos 832/576.
A distribuição portátil de QEMU 11.2 incluía uma camada SDL2 sem a SDL3.
A cópia da SDL3 3.4.22 autenticada resolveu o aviso de inicialização.
As duas variantes de 11.2 RC ainda falharam no acelerador WHPX desse host.
O FaceNet requer AVX na configuração adotada. O aceite nessa VM ficou
incompleto. A validação da plataforma independente foi adiada.

[Discussão e correção de XSAVE no QEMU](https://lore-kernel.gnuweeb.org/qemu-devel/20261109133035.7985-3-mohamed%40unpredictable.fr/T/) ·
[CompreFace e requisitos de CPU](https://github.com/exadel-inc/CompreFace/tree/v1.2.0) ·
[SDL 3.4.22](https://github.com/libsdl-org/SDL/releases/tag/release-3.4.22).

### Reteste de 07/12/2026 com AVX emulado

O mesmo convidado iniciou em QEMU 11.1.0, com TCG multithread e CPU `max`.
O convidado enumerou AVX e carregou os registradores estendidos. O catálogo
de demonstração criou 16 equipamentos e 30 exercícios. O E5-small de
384 dimensões foi obtido pelo procedimento de preparo. A API respondeu
`200` ao teste interno estendido e a caixa Mailpit respondeu `200`.

O núcleo FaceNet permaneceu indisponível pela verificação de prontidão.
O teste HTTP de dentro do contêiner expirou em 90 segundos e o Compose
manteve o serviço como `unhealthy`. Os demais serviços dependentes do
núcleo facial não concluíram a subida completa. A simples presença de AVX
no convidado é insuficiente para confirmar prontidão e reconhecimento.
A rodada anterior no Windows conserva sua evidência de biometria real,
jornadas no Edge e recuperação de volumes. O responsável aprovou essa
rodada para concluir o cartão e liberar VAL-03. Para ampliar o suporte
comprovado, repetir instalação, reconhecimento e restauração em outra
máquina ou VM limpa Linux/amd64 com AVX por hardware e identificar a
revisão executada. A VM de teste e seus arquivos temporários foram removidos.

[Suporte de QEMU/TCG a AVX e AVX2](https://www.qemu.org/2022/12/14/qemu-7-2-0/).

## Validação posterior em VM WSLc com AVX

Em 07/12/2026 foi usada uma VM local do WSL Containers 3.0.5
(`x86_64`, kernel 6.18.58.1, cerca de 12 GiB de RAM). O convidado expôs AVX
e tinha boot próprio, distinto do WSL Ubuntu. O servidor Docker Engine
25.0.3/API 1.44 tinha ID próprio e iniciou sem imagens, contêineres ou
volumes. A exportação limpa de `fe9b2fa` teve o SHA-256
`89c4a0789f8cf280292e76dd658c04eaac2cecd2d7f961ccea43833bc51e9811`
conferido dentro da VM.

O convidado precisou do Compose v5.8.1 e do Buildx v0.19.3, verificados
pelos checksums oficiais e mantidos em um volume do ensaio. A construção
limpa das duas imagens passou. Todos os contêineres reportaram prontidão.
As portas de loopback publicadas pelo Compose ficaram sem resposta no
WSLc; para o ensaio, uma ponte temporária em `127.0.0.1` encaminhou a
SPA, o Mailpit e a interface de manutenção facial para as redes internas.
Os serviços e suas políticas de autorização permaneceram iguais.

| Verificação | Resultado |
|---|---|
| Instalação | API e OpenAPI responderam 200. A migration 0032, bootstrap e seed foram repetidos. O segundo seed preservou 16 equipamentos e 30 exercícios. |
| RAG | Pesos E5-small verificados e 24 ingestões concluídas no Qdrant local. A aplicação tratou ausência de chave externa de forma controlada. |
| Acesso e fotos | Edge confirmou referência e reconhecimento em capturas sintéticas distintas, matrícula sem pagamento, lotação 0 → 1 → 0, limite de 12 horas, permissões e persistência de fotos de perfil JPEG/PNG. |
| Treino e operação | Edge confirmou convites no Mailpit, onboarding, agenda, ficha manual antes do parecer, sessão realizada, revisão e falha controlada do provedor. A checagem de equipamento confirmou upload e recusa de arquivo inválido. |
| Recuperação | Dois dumps PostgreSQL e volumes de dados, pesos, uploads e Mailpit foram restaurados em um projeto novo. A verificação confirmou login, histórico, fotos, busca semântica e reconhecimento facial acima de 0,95. |

A rodada comprova o funcionamento da aplicação em outra VM local com
AVX, com acesso ao navegador pela ponte de teste. A publicação direta
das portas nessa variante WSLc ficou sem validação. O modo Docker Desktop
continua sendo o caminho de instalação documentado no Windows. LLM
externo não foi chamado nesta rodada.

[Infraestrutura WSL Containers](https://learn.microsoft.com/windows/wsl/wsl-container) ·
[Compose v5.8.1](https://github.com/docker/compose/releases/tag/v5.8.1) ·
[Buildx v0.19.3](https://github.com/docker/buildx/releases/tag/v0.19.3).

## Reproduzir as jornadas

Prepare o projeto sintético pelo [guia Compose](../instalacao/instalacao-compose.md).
Instale as dependências bloqueadas do frontend para executar o Playwright
e use as portas de loopback do projeto de teste. Crie o administrador, o
atendente e o instrutor e ative as contas de dois clientes sintéticos chamados
`Cliente seguranca` e `Cliente manual` pelo Mailpit. Use exclusivamente senhas
da rodada. Na fixture privada, inclua `usuarios` com `admin`, `atendente`,
`instrutor`, `seguranca` e `manual`, cada um com `id` e `email`, além de
`sufixo` com um rótulo único. A jornada espera catálogo preparado, dois
clientes sem sessões anteriores e lotação vazia.

Configure `ACADEMIA_E2E_ORIGIN`, `ACADEMIA_E2E_MAILPIT_ORIGIN`,
`ACADEMIA_E2E_FIXTURE`, `ACADEMIA_E2E_PASSWORD` e `ACADEMIA_E2E_OUTPUT`.
Informe `ACADEMIA_E2E_ACCESS_PHOTO` para referência e
`ACADEMIA_E2E_ACCESS_CAPTURE` para o segundo quadro da mesma identidade.
Informe `ACADEMIA_E2E_PROFILE_PNG` para a foto de teste do perfil.
Os arquivos privados e as capturas da rodada ficam fora do Git.

Em `frontend/`, com Edge instalado, execute:

```text
node node_modules/@playwright/test/cli.js test -c tests/e2e/playwright.compose.config.ts
```

O ensaio do cartão usa configuração de testes apontada para o frontend
publicado por Compose. A configuração original da jornada nativa segue
pelo executor descrito no [guia de aceitação](aceitacao-mvp.md).

## Prompts citados

- [Aceitação e regressão dos módulos finais (VAL-02)](../prompts/10-validacao-final/VAL-02.md)
