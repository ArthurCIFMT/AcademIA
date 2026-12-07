# Registro de comandos de verificação

Consulte os [comandos vigentes](execucao.md) para iniciar uma verificação.
As seções abaixo conservam os comandos, os ambientes e os resultados das
entregas indicadas, inclusive etapas intermediárias e versões anteriores.

## Navegação e telas de acesso UX-03

Os [comandos e resultados](ux03-navegacao-e-acesso.md#reprodução) reproduzem
os testes de frontend, o build, o ensaio integrado do MVP e a verificação
de largura no Edge com dados sintéticos.

## Base visual UX-02

Os [comandos e resultados](ux02-base-visual.md#reprodução) reproduzem os testes
do frontend, o build e a inspeção no Edge com a SPA e o mostruário React.

## Referência visual UX-01

O [relatório](ux01-referencia-visual.md#reprodução) registra o build da linha
de base, o comando de captura e a inspeção no Edge. O executor usa o
Playwright existente. Esta etapa cobre a referência em HTML/CSS e a UI
vigente com fixtures, e deixa a regressão integrada para as entregas de
frontend correspondentes.

## Revisão manual de 2026-11-22

Em backend/, execute `uv run --locked pytest -q` e, com PostgreSQL de teste,
`uv run --locked --env-file ../.env pytest -m "database or integration" -q`.
[PES-02](../prompts/02-identidade-pessoas/PES-02.md "Cadastro e manutenção de clientes") cobre o limite de 100 anos completos e a virada da data em São Paulo.
A regressão de [AI-03](../prompts/05-ia-rag/AI-03.md "Geração e persistência de proposta de treino") começa com ficha manual vigente, publica por IA e
confere a ficha manual no histórico. Os ensaios de integração usam LLM controlado.

Em frontend/, execute `npm test`, `npm run lint`, `npm run typecheck` e
`npm run build`. O editor verifica o envio com título e intervalo em branco.
As telas de IA verificam a distinção entre alerta, falta de evidência e falha.
Resultado da rodada: 363 verificações de backend (unitários/contratos),
176 de PostgreSQL/integração e 98 de frontend aprovadas. A rodada de integração
manteve 15 casos sem execução pelas condições específicas de suas fixtures.
Ruff, mypy, lint, tipos, build e checagens documentais passaram.

Um ensaio real à parte usou corpus local, E5/Qdrant e uma chamada ao GPT-OSS
120B no prompt v5 para uma pergunta geral sintética sobre atividade aeróbica.
A busca devolveu cinco trechos. O modelo respondeu com uma citação válida
e distinguiu a recomendação semanal de uma meta diária fixa na esteira.
Este teste pontual não constitui nova qualificação [AI-06](../prompts/05-ia-rag/AI-06.md "Avaliação automatizada da IA").

## Corpus local e área técnica — 2026-11-19

[Guia de operação](../instalacao/preparar-rag-local.md) e
[resultados](preparacao-rag-local-20261119.md).

Em backend/, com PostgreSQL de teste:

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' tests/knowledge/test_preparation.py tests/knowledge/test_corpus.py tests/knowledge/test_indexing.py tests/knowledge/test_retrieval.py tests/contracts -q
uv run --locked mypy app/modules/knowledge/preparation.py app/modules/knowledge/http.py scripts/prepare_knowledge.py tests/knowledge/test_preparation.py
```

Resultado: 62 aprovados e dois testes opcionais de E5 real skipped nessa suite.
As 30 consultas do ambiente preparado usam E5 real, sem LLM.
Em frontend/: `npm test -- src/features/corpus/CorpusPage.test.tsx` (sete aprovados),
`npm run lint`, `npm run typecheck` e `npm run build`.

## Revisão manual de 2026-11-19

Correções e resultados no [registro da revisão](revisao-manual-20261119.md).
Em backend/, com PostgreSQL e Mailpit locais configurados:

```powershell
$env:ACADEMIA_TEST_MAILPIT = '1'
uv run --locked --env-file ../.env pytest -o addopts='' tests/people tests/notifications tests/training/test_demo_catalog.py tests/equipment tests/contracts -q
uv run --locked mypy scripts/seed_catalog.py app/modules/people/staff.py tests/training/test_demo_catalog.py
```

Se a pasta temporária padrão do Windows estiver inacessível, acrescente
`--basetemp=CAMINHO_LOCAL_NOVO`; não apague pastas temporárias de outras tarefas.
Resultado: 41 testes aprovados. A carga de desenvolvimento é opt-in e está no
[guia dos seeds](../../database/seeds/README.md).

Em frontend/: `npm test -- src/features/staff/StaffDirectory.test.tsx src/features/clients/ClientDirectory.test.tsx src/features/auth/RecoveryPages.test.tsx src/features/notifications/LocalEmailNotice.test.tsx`.
Resultado: 14 testes aprovados; lint, typecheck e build também aprovados.
O runner documentado de [TST-01](../prompts/05-ia-rag/TST-01.md "Aceitação ponta a ponta do MVP") foi repetido em diretório novo: oito E2E aprovados
com IA controlada, sem chamadas ao provedor e sem nova qualificação de AI-06.

BE, DB e INT cobrem a base do backend e do banco. DOC verifica os artefatos
do repositório. Os comandos vigentes estão na tabela; infraestrutura final
continua vinculada aos prompts e gates próprios.
As siglas são referências para os prompts e não devem ser executadas no terminal.
Suíte significa conjunto organizado de testes. IA inclui dúvidas, resumo/triagem e geração LLM;
RAG verifica ferramentas/recuperação sem exigir o orquestrador LLM.

| Suite | Estado | Prompt que registra o comando real |
|---|---|---|
| DOC | `python scripts/verificar_documentacao.py` na raiz + `git diff --check` | Disponível; [FND-01](../prompts/01-fundacao/FND-01-fontes-de-verdade.md "Validar fontes de verdade e glossário") mantém o verificador |
| BE | `uv run --locked pytest` em `backend/` | Disponível no [FND-04](../prompts/01-fundacao/FND-04.md "Scaffold do backend Python") |
| INT | `uv run --locked --env-file ../.env pytest -m integration` em `backend/` | Disponível no [FND-05](../prompts/01-fundacao/FND-05.md "PostgreSQL de teste, ORM e migrations") com PostgreSQL de teste |
| API | `uv run --locked pytest tests/contracts` em `backend/` | Disponível no [FND-06](../prompts/01-fundacao/FND-06.md "Convenções REST, contratos e testes de API") |
| FE | `npm test` em `frontend/` | Disponível no [FND-07](../prompts/01-fundacao/FND-07.md "Scaffold React, TypeScript e Vite") |
| E2E | `ACADEMIA_E2E=1` + `uv run --locked --env-file ../.env python -m tests.acceptance --output ./data/e2e/rodada-N` em backend/ | TST-01 concluído; [aceite consolidado do MVP](tst01-consolidacao.json) |
| DB | `uv run --locked --env-file ../.env pytest -m database` em `backend/` | Disponível no FND-05 com PostgreSQL de teste |
| RAG | `uv run --locked --env-file ../.env pytest -o addopts='' tests/knowledge/test_retrieval.py tests/knowledge/test_retrieval_evaluation.py` em backend/; exige flag E5 real e pesos locais | Disponível no [RAG-05](../prompts/05-ia-rag/RAG-05.md "Recuperação, citações e avaliação vetorial"); configuração abaixo |
| IA | `uv run --locked --env-file ../.env python -m tests.ai.evaluation --mode deterministic --output ./data/avaliacao/det-N`; modo real/revisão no guia | AI-06: [runner e pré-condições](avaliacao-ia.md) |
| INF | `uv sync --locked` em `backend/`. `npm ci` e `npm run build` em `frontend/`. Seguir a [instalação limpa](../instalacao/instalacao-local.md#verificação-em-uma-instalação-limpa) e os comandos do [INF-04](#inf-04--instalação-local-e-teste-integrado). | [INF-01](#inf-01--pré-requisitos-e-build-local) verificou build e API. [INF-02](#inf-02--comunicação-e-prontidão-dos-serviços-locais) verificou serviços e proxy. [INF-03](#inf-03--segurança-e-persistência-locais) verificou loopback, prontidão e persistência. |

Após cada configuração, substituir PENDENTE por comando exato, diretório de execução
e requisitos de ambiente. Atualizar a seção Comandos de AGENTS.md.
Na execução de um cartão, resolver as siglas primeiro. Se o próprio cartão cria
a suite, configurar e rodar o comando nessa entrega. Caso contrário, ausência do
comando é pendência de dependência, não resultado aprovado.

## Verificação documental disponível

Requer Python 3.10+ no ambiente, sem pacotes externos. Executar na raiz:

```text
python scripts/verificar_documentacao.py
python scripts/verificar_documentacao.py --json
git diff --check
```

O verificador é somente leitura: confere referências, IDs, grafo, manifesto,
rastreabilidade e integridade dos materiais. Não executa testes clínicos, aplicação
ou URLs externas. Se `python` for apenas um alias de instalação no Windows, usar
o executável real de Python do ambiente. Veja os [comandos vigentes](execucao.md)
para as demais suítes.

## Verificações do backend

Usar Python 3.12 e uv. A partir de `backend/`, executar:

```text
uv sync --locked
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
```

O [guia do backend](../../backend/README.md) documenta a inicialização local
e o contrato do healthcheck.

O [guia do banco](../../database/README.md) registra o provisionamento, os
comandos de migration e a execução de DB e INT em PostgreSQL real. Para incluir
os scripts de migration na análise estática, execute a partir de `backend/`:

```text
uv run --locked ruff check --config pyproject.toml . ../database/migrations
uv run --locked ruff format --check --config pyproject.toml . ../database/migrations
uv run --locked mypy app tests ../database/migrations
```

## Verificações de identidade

A partir de `backend/`, use `uv run --locked pytest tests/identity` para
testes unitários e `uv run --locked pytest -m integration tests/identity`
para o fluxo HTTP com Argon2id e repositórios de teste de [IAM-01](../prompts/02-identidade-pessoas/IAM-01.md "Adaptador de autenticação"), passando
`tests/identity/test_identity.py` no lugar do diretório. Os ensaios
persistentes de [IAM-02](../prompts/02-identidade-pessoas/IAM-02.md "Usuário, papéis e perfis de domínio") usam `uv run --locked --env-file ../.env pytest -m
integration tests/identity` e o PostgreSQL de teste.

## Verificações de autorização

A partir de `backend/`, `uv run --locked pytest tests/authorization` executa
os testes unitários da matriz. Para o ensaio HTTP com contas e sessões no
PostgreSQL de teste, execute:

```text
uv run --locked --env-file ../.env pytest -m integration tests/authorization
```

[Política de autorização](../arquitetura/autorizacao.md).

## Verificações do frontend

Com Node 24 e npm 11, em `frontend/`, execute `npm ci`, `npm test`,
`npm run lint`, `npm run typecheck` e `npm run build`. O
[guia do frontend](../../frontend/README.md) descreve a execução local.

## Preparação técnica documental

DBML foi validado com @dbml/core 11.0.1 e o JSON Schema com Ajv 8.20.0 em
diretório temporário externo ao repositório; 10 casos de contrato passaram.
Scaffolds registrarão comandos reproduzíveis dos conjuntos BE/FE/API/DB.
A validação documental dos exemplos do onboarding é separada das suites da aplicação.

## Notificações

A integração PostgreSQL do [NTF-01](../prompts/02-identidade-pessoas/NTF-01.md "Notificações e adaptador de e-mail") está em `backend/tests/notifications/`.
No diretório `backend/`, execute:

```powershell
uv run --locked --env-file ../.env pytest -m 'database or integration' tests/notifications
```

Para habilitar o cenário SMTP, inicie o sink local e configure
`ACADEMIA_TEST_MAILPIT=1` conforme o [roteiro](../arquitetura/notificacoes.md).
O teste de sink é opt-in porque os demais testes de integração não exigem
um serviço de e-mail.

## Recuperação de acesso

A partir de `backend/`, com o PostgreSQL de teste configurado e o
[Mailpit local](../arquitetura/notificacoes.md#ensaio-local-com-mailpit) ativo:

```powershell
$env:ACADEMIA_TEST_MAILPIT = '1'
uv run --locked --env-file ../.env pytest -m integration tests/identity/test_recovery.py
```

O teste usa endereços sintéticos e busca o link por destinatário no Mailpit.
Ele confirma o uso único do token, a troca de senha, a revogação de sessões
e a resposta pública igual para contas conhecidas e desconhecidas. Testes
separados cobrem concorrência, expiração e falha observável de SMTP.
Para conferir no navegador, inicie a aplicação, use **Esqueci minha senha**
com uma conta sintética ativa e abra a mensagem na caixa do Mailpit.

O ensaio em Microsoft Edge headless com viewport de 390 px usou Vite, FastAPI,
PostgreSQL de teste e Mailpit. Verificou o pedido, o link, a retirada do fragmento
da URL, a confirmação e o login com a senha nova. O schema de teste foi removido
ao final.

## Cadastro e manutenção de funcionários

A partir de `backend/`, com PostgreSQL de teste e
[Mailpit local](../arquitetura/notificacoes.md#ensaio-local-com-mailpit):

```powershell
$env:ACADEMIA_TEST_MAILPIT = '1'
uv run --locked --env-file ../.env pytest -m integration tests/people/test_staff.py
```

Na interface, entre como administrador, abra **Gerenciar funcionários** e
cadastre uma conta sintética. Consulte os dados e o estado do convite. Abra
o link recebido no Mailpit em outra janela, defina a senha e entre nessa
janela com a conta convidada. Inative o perfil pelo painel administrativo
e confirme que o acesso operacional foi retirado.

O ensaio no Microsoft Edge com viewport de 390 px usou Vite, FastAPI, PostgreSQL
de teste e Mailpit. Confirmou cadastro, convite, primeiro login e perda da
área de instrutor após a inativação. O schema sintético foi removido ao final.

## Cadastro e manutenção de clientes

A partir de `backend/`, com PostgreSQL de teste e
[Mailpit local](../arquitetura/notificacoes.md#ensaio-local-com-mailpit):

```powershell
$env:ACADEMIA_TEST_MAILPIT = '1'
uv run --locked --env-file ../.env pytest -m integration tests/people/test_clients.py
```

Na área de atendimento ou administrativa, abra **Gerenciar clientes**,
cadastre uma conta sintética e consulte o estado do convite. Abra o link
recebido no Mailpit em outra janela e faça o primeiro login. Busque pelo
nome ou e-mail e inative o perfil. Se a identidade também tiver um perfil
de funcionário ativo, confirme que ele conserva as permissões operacionais.

O ensaio no Edge com viewport de 390 px usou Vite, FastAPI, PostgreSQL de
teste e Mailpit. Confirmou cadastro, busca por e-mail, primeiro login e
bloqueio da área de cliente após inativação. O schema de teste foi removido.

## Idade no cadastro e no onboarding

Em backend/, com PostgreSQL de teste, execute:

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' tests/people/test_clients.py tests/onboarding/test_onboarding.py tests/ai/test_triage.py tests/ai/test_triage_integration.py tests/contracts -q
```

Inclui antes e depois do aniversário pela data civil de São Paulo e o cálculo
automático do snapshot pela API de onboarding. Resultado: 61 passaram e dois
cenários condicionais ficaram sem execução. Em frontend/, `npm test --
src/features/clients tests/onboarding` aprovou 13 testes. Lint, tipos, build,
Ruff e mypy também passaram.

## Designação de instrutor

A partir de `backend/`, com PostgreSQL de teste:

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' tests/assignments
```

O teste de API usa sessões reais e uma rota de prova registrada apenas no
ensaio. Confere a perda do acesso do instrutor anterior após a troca e a
concessão para o novo responsável, sem usar dados de saúde reais. O teste
concorrente disputa a mesma revisão e verifica que o banco guarda apenas um
vínculo vigente.

Para conferir na SPA, entre como administrador, consulte um cliente e abra
**Gerenciar instrutor responsável**. Designar e trocar o instrutor deve exibir
o novo responsável e o vínculo anterior no histórico. Entre com a conta
de cada instrutor e consulte **Meus clientes**.

O ensaio no Edge com viewport de 390 px usou Vite, FastAPI e PostgreSQL de
teste. Confirmou a troca, o histórico e a atualização das listas dos dois
instrutores. O schema temporário foi removido ao final.

## Persistência do onboarding

A partir de `backend/`, com PostgreSQL de teste:

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' tests/onboarding
```

A suíte compara o schema emitido pelo Pydantic com o contrato versionado
e executa as fixtures sintéticas aprovadas. A integração cobre rascunho
incompleto, confirmação, revisão concorrente, isolamento por cliente e
invalidação da referência de triagem. A verificação de banco exercita a
migration, o vínculo da avaliação ao cliente e a imutabilidade dos registros.

## Convite inicial de onboarding

A partir de `backend/`, com PostgreSQL de teste e Mailpit local:

```powershell
$env:ACADEMIA_TEST_MAILPIT = '1'
uv run --locked --env-file ../.env pytest -o addopts='' tests/onboarding
uv run --locked --env-file ../.env pytest -m 'database or integration'
```

O ensaio usa e-mails sintéticos e recupera o link no Mailpit. Exercita troca
única, reabertura e conclusão, rejeição de acesso externo, reenvio com
revogação, isolamento entre contas e falha SMTP com registro persistido.
O contrato OpenAPI do módulo roda junto aos testes unitários e a migration
0007 tem verificação de integridade e reversão.

## Formulário responsivo do onboarding

Em `frontend/`, rode `npm test -- --maxWorkers=2`, `npm run lint`,
`npm run typecheck` e `npm run build`. As verificações do formulário ficam
em `frontend/tests/onboarding/` e comparam campos e limites com o schema v1.
Em `backend/`, rode `uv run --locked pytest tests/contracts` e a suíte de
[convite inicial](#convite-inicial-de-onboarding).

Roteiro com Vite, FastAPI, PostgreSQL de teste e Mailpit em 390 px:

1. Com uma sessão administrativa ou de atendimento, use a API de emissão do
   [convite](../arquitetura/onboarding.md#convite-inicial-e-sessão-restrita)
   para um cliente sintético. Abra o link da caixa Mailpit em outra sessão.
2. Abra o formulário, tente concluir vazio, salve um rascunho incompleto e
   recarregue. Simule falha no PATCH e confira que o campo editado fica na tela.
3. Abra o convite de outro cliente em uma segunda aba do mesmo navegador.
   Confirme que a aba antiga não consegue enviar seus dados ao novo rascunho.
4. Reemita o convite original, conclua com uma resposta **Não sei**, entre
   na conta de cliente e consulte a versão salva em **Meu onboarding**.
5. Edite, salve o rascunho e recarregue. Confirme a atualização, verifique a
   nova versão e consulte a antiga pela API. A API deve recusar o mesmo UUID
   histórico quando consultado com a sessão de outro cliente.

O ensaio no Edge confirmou os cinco passos. Também verificou que o link
reenviado abre na mesma aba após a recusa do link anterior. O schema
sintético do ensaio foi removido ao final.

## Avaliação profissional por designação

Rode `npm test -- --maxWorkers=2`, lint, tipos e build em `frontend/`.
Em `backend/`, rode BE, API e a suíte com PostgreSQL do
[onboarding](#persistência-do-onboarding), com o Mailpit habilitado conforme
o roteiro de [convite inicial](#convite-inicial-de-onboarding).

A integração testa leitura e registro pelo instrutor, recusa a atendentes,
tentativa de vincular snapshot de outro cliente, revisão desatualizada,
repetição sem duplicar e histórico após troca de responsável. A porta
interna da IA é testada com dois clientes, snapshots distintos e
avaliações opcionais. A verificação de banco reutiliza os testes da
migration 0006 para a chave estrangeira composta e imutabilidade.

Para conferir na SPA, designe um instrutor a um cliente sintético com
onboarding concluído. Registre uma avaliação em **Meus clientes**.
Transfira a designação e atualize a página do primeiro instrutor.
Entre como sucessor, consulte a avaliação original e registre outra.

O ensaio passou no Edge a 390 px com Vite, FastAPI e PostgreSQL de teste.
O schema sintético foi removido ao final.

## Inventário e catálogo de equipamentos

No backend, rode as suites BE, API e o ensaio abaixo com PostgreSQL de teste.
A suite cobre a migration 0008, validação e armazenamento da foto, permissões,
controle de revisão e revalidação de disponibilidade.

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' tests/equipment
```

No frontend, rode `npm test -- --maxWorkers=2`, `npm run lint`,
`npm run typecheck` e `npm run build`. Para o ensaio no navegador, cadastre
um equipamento sintético com foto em **Gerenciar equipamentos**. Abra o
catálogo público em 390 px e confira nome, descrição e foto. Desmarque
**Operacional** no painel, atualize o catálogo e verifique a retirada da oferta.
Inative o mesmo registro e confira que ele permanece no inventário.

O ensaio no Edge a 390 px passou com Vite, FastAPI e PostgreSQL de teste.
O schema e as fotos sintéticas do ensaio foram removidos ao final.

## Catálogo de exercícios

Em `backend/`, rode BE, API e a suíte do catálogo com PostgreSQL de teste:

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' tests/training
```

Os testes carregam e repetem o
[seed sintético](../../database/seeds/catalogo_exercicios_sintetico.sql)
dentro da transação de teste. Eles verificam permissões, auditoria, unicidade
concorrente, reativação, alternativas completas, falta de equipamento e migration.

Em `frontend/`, rode `npm test -- --maxWorkers=2`, `npm run lint`,
`npm run typecheck` e `npm run build`. Para o ensaio no navegador, entre como
instrutor, cadastre um exercício com duas alternativas e altere a disponibilidade
do inventário como administrador. Confira a elegibilidade após cada mudança.

O ensaio passou no Edge a 390 px com Vite, FastAPI e PostgreSQL de teste.
O schema sintético foi removido ao final.

## Editor de ficha manual

Em `backend/`, rode BE, API e a suíte de treino com PostgreSQL:

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' tests/training
```

A suite verifica rascunho e repetição idempotente, autoria, designação,
snapshots, atualização concorrente de revisão e numeração serializada.
Os testes de banco usam publicação controlada pela fixture para verificar
imutabilidade e expurgo de conteúdo. O seletor do limite de quinze
desconsidera rascunhos e preserva a vigente.

Em `frontend/`, rode `npm test -- --maxWorkers=2`, lint, tipos e build.
No ensaio de navegador em 390 px, entre como instrutor designado a cliente
com onboarding concluído, monte um dia com exercício e prescrição, salve
e recarregue. Reabra, altere e salve. Troque o responsável e confira que
o anterior perdeu acesso e o sucessor pode copiar a versão com sua autoria.

O ensaio passou no Edge a 390 px com Vite, FastAPI e PostgreSQL de teste.
A troca de instrutor preservou a autoria e a prescrição anteriores.
O schema sintético foi removido ao final.

## Publicação e parecer posterior

Em `backend/`, rode BE, API e DB/INT com o PostgreSQL de teste:

```powershell
uv run --locked pytest
uv run --locked pytest tests/contracts
uv run --locked --env-file ../.env pytest -m 'database or integration'
uv run --locked --env-file ../.env pytest -o addopts='' tests/training
```

Para incluir o ensaio de e-mail já existente, mantenha Mailpit local ativo e
defina `ACADEMIA_TEST_MAILPIT=1`. Os testes desta entrega também simulam falha SMTP
controlada, verificando persistência da ficha, fila e estado/reenvio do aviso.

[TRN-03](../prompts/04-treinos/TRN-03.md "Publicação e avaliação posterior da ficha") verifica publicação com PENDENTE, isolamento, troca/ausência de instrutor,
revisão/snapshot/catálogo/inventário superados, motivo obrigatório, replay, parecer
imutável e rejeição fora de ordem. A retenção cruza 15 → 16 com primeira versão
aceita ou rejeitada. Falhas injetadas após expurgo demonstram rollback da
publicação e do parecer. Concorrência usa conexões PostgreSQL independentes em
schema sintético, enquanto a suite de migrations verifica os gatilhos reais.
O schema temporário é removido e os testes transacionais revertem seus dados.

Em `frontend/`, rode `npm test -- --maxWorkers=2`, lint, tipos e build.
Os testes cobrem publicação, parecer, falha de rede com repetição da mesma chave,
perda de acesso, conteúdo expirado, fila e estado vazio.

Ensaio Edge a 390 px com Vite, FastAPI, PostgreSQL de teste e Mailpit local:
instrutor designado monta/salva/publica, cliente consulta a API ainda com PENDENTE,
instrutor rejeita A, copia e publica B, confere que A continua visível e rejeita B.
A API passa a retornar dias vazios de A, conserva seu motivo/auditoria e mantém
B rejeitada consultável. Fila fica vazia depois dos pareceres. Não houve
transbordamento horizontal. O schema sintético foi removido ao final.

Resultado local desta entrega: 78 BE, 9 API, 67 DB/INT, 36 testes de treino e
55 FE aprovados. Ruff, mypy, lint, tipos, build, verificador documental e
ensaio no Edge aprovados. As duas linhas longas antigas nas migrations 0004 e
0006 permanecem fora da alteração; o lint cobre backend e migration 0011.

## Consulta móvel e exportação do treino

Em `backend/`, rode BE, API e os testes do módulo com PostgreSQL:

```powershell
uv run --locked pytest
uv run --locked pytest tests/contracts
uv run --locked --env-file ../.env pytest -o addopts='' tests/training
```

[TRN-04](../prompts/04-treinos/TRN-04.md "Ficha atual no celular e exportação autorizada") verifica estado vazio, rascunho invisível, ficha PENDENTE/ACEITA/REJEITADA,
dois dias de prescrição, recursos indisponíveis sem alterar snapshots,
exportação JSON/headers, histórico limitado e conteúdo expirado por ambas as
regras. Dois clientes reais de teste comprovam recusa ao trocar cliente ou
versão na consulta/exportação. Instrutor sem designação perde acesso e
o próprio cliente continua consultando.

Em `frontend/`, rode `npm test -- --maxWorkers=2`, `npm run lint`,
`npm run typecheck` e `npm run build`. Os testes cobrem o fluxo de consulta,
parecer independente, estados vazio/erro, histórico removido, download com
sessão/no-store, cancelamento e limpeza após recusa.

Ensaio Edge a 390 px com Vite, FastAPI e PostgreSQL de teste: abrir **Meus
treinos** vazio, publicar como instrutor, consultar como cliente com PENDENTE,
baixar e ler o JSON, mudar um equipamento para não operacional e conferir
o aviso sem trocar a prescrição. Depois, rejeitar A, publicar B e consultar
A histórica; rejeitar B retira A do seletor e recusa sua exportação direta.
O esquema temporário foi removido. A interface não apresentou transbordamento
horizontal; o snapshot visual foi inspecionado.

Resultado: 79 BE, 9 API, 43 testes de treino (42 na rodada completa e 1 caso
adicional de isolamento) e 64 FE aprovados. Ruff, formato, mypy, lint,
tipos, build, verificação documental e ensaio Edge aprovados.
Schema permanece na migration 0011. Não houve integração LLM/RAG neste cartão.


## SPEC portátil e sincronização das fontes

Registro histórico da arquitetura anterior. Os comandos de compilação
aplicam-se à [revisão histórica](https://github.com/ArthurCIFMT/AcademIA/blob/671b7ebca3468bbd57dbacebfb0516bed08b81d6/SPEC.md).
Na estrutura atual, use a [verificação do contexto modular](#verificação-do-contexto-modular).

Naquela revisão, a partir da raiz, com Python 3.10+:

```text
python scripts/gerar_spec.py --write
python scripts/gerar_spec.py --check
python scripts/verificar_documentacao.py
```

O primeiro comando monta somente SPEC.md a partir das fontes explícitas em
docs/especificacao/compilacao-spec.json. O modo --check é somente leitura e
falha quando a cópia diverge. Os hashes de texto normalizado e o plano de
compilação permitem identificar o instantâneo usado.

A verificação desta entrega inclui geração determinística, recusa de cópia
desatualizada sem escrever, conferência do conteúdo em arquivo portátil isolado,
schemas/configurações JSON íntegros e preservação dos requisitos/critério,
modelo de dados, corpus e sequência de cartões. O compilador não lê .env real,
baixa arquivos ou altera código, banco, materiais e migrations.

A alteração é documental e adiciona apenas o compilador reutilizável.
Testes funcionais de backend/frontend e ensaios de IA não são reexecutados para
validar esta consolidação; os resultados dessas entregas permanecem históricos.

## Corpus documental

[RAG-01](../prompts/05-ia-rag/RAG-01.md "Corpus, versões e aprovação documental") implementa [curadoria e proveniência](../arquitetura/corpus.md), sem
extração/indexação/busca antecipadas. A partir de backend/, com PostgreSQL de teste:

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' tests/knowledge
uv run --locked pytest
uv run --locked pytest tests/contracts
$env:ACADEMIA_TEST_MAILPIT = '1'
uv run --locked --env-file ../.env pytest -m 'database or integration'
uv run --locked ruff check . ../database/migrations/env.py ../database/migrations/versions/0012_corpus.py
uv run --locked ruff format --check . ../database/migrations/env.py ../database/migrations/versions/0012_corpus.py
uv run --locked mypy app tests ../database/migrations/env.py ../database/migrations/versions/0012_corpus.py
```

Na raiz: python scripts/gerar_spec.py --check e
python scripts/verificar_documentacao.py. No frontend/: npm test, npm run lint,
npm run typecheck e npm run build. Os ambientes/lockfiles seguem os guias existentes.
O Mailpit de loopback estava ativo para incluir os cenários SMTP de regressão.

Evidência de 2026-11-11: 14 testes específicos, 87 BE, 9 API, 79 DB/INT e
69 FE passaram; Ruff/formato, mypy (101 arquivos), lint, tipos e build passaram.
A migration foi aplicada/revertida em teste e conferida com Alembic check.
Metadados, quarentena, isolamento, concorrência e proteção do histórico foram
verificados. A importação dos 18 PDFs reais manteve os sete selecionados aprovados
e os 11 de reserva pendentes; repetição não duplicou nem removeu revogações.
Arquivo alterado abortou o lote sem cadastros parciais; autoria completa foi preservada.

Ensaio Edge headless com viewport de 390 px, Vite, FastAPI e PostgreSQL reais:
login sintético → cadastro TXT UTF-8 em TESTE → aprovação → download → revogação →
importação dos PDFs locais → filtro de literatura e conferência da persistência.
Sem transbordamento horizontal. Schema e conta sintéticos removidos ao final.
Esse ensaio não usa LLM, embeddings, busca vetorial nem produz evidência de qualidade
RAG: são etapas posteriores. Importação na aplicação de uso é ação explícita do
administrador pela tela; os testes não alteram o corpus do banco de desenvolvimento.

## Conexão vetorial local

[RAG-02](../prompts/05-ia-rag/RAG-02.md "Conexão ao banco vetorial especializado") usa o [Qdrant local persistente](../arquitetura/banco-vetorial.md).
A partir de backend/, sem servidor Qdrant, Docker, PostgreSQL ou pesos de embeddings
para os testes específicos deste adaptador:

```powershell
uv sync --locked
uv run --locked pytest tests/knowledge/test_vector.py
uv run --locked pytest -m integration tests/knowledge/test_vector.py
uv run --locked pytest -o addopts='' tests/knowledge/test_vector.py
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
```

O primeiro pytest seleciona unitários (doubles); o segundo integra o engine real;
o terceiro executa os dois conjuntos. Cada integração usa diretório temporário
exclusivo, sem compartilhar índices locais do projeto. O ensaio entre processos
abre subprocessos Python e confirma recusa por lock, liberação e reabertura.
Vetores são sintéticos de dimensão 384; não são embeddings E5 nem literatura.
A persistência foi comprovada com um ponto e sua busca técnica após reabrir o engine.
A consulta de teste não é aceite de relevância/latência de RAG-05.

Verificação manual, com a API parada, em backend/:

```powershell
uv run --locked --env-file ../.env python -m app.modules.knowledge.vector
```

Resultado esperado: status OK, modelo intfloat/multilingual-e5-small,
dimensão 384, Cosine, nome versionado e fingerprint. Execução seguinte preserva
a coleção. Falha retorna JSON com código técnico e exit code 1, sem caminho/segredo.
Não usar a CLI na mesma pasta enquanto outro processo mantém o engine aberto.

Evidência de 2026-11-11: 32 testes específicos (24 unitários e 8 integrações reais)
aprovados; regressão com 111 BE, 9 API e 87 DB/INT, incluindo PostgreSQL e Mailpit
locais, aprovada. Ruff/formato, mypy em 106 arquivos, SPEC e DOC aprovados.
Verificados metadados persistidos, rejeição de dimensão/métrica/modelo/revisão
incompatíveis, preservação de dados, erro de armazenamento, singleton/threads,
lock entre processos e liberação no shutdown. API continua disponível sem abrir
o índice, inclusive com configuração vetorial inválida.

Frontend e schema PostgreSQL não foram alterados; não há nova migration ou rota
vetorial REST. A dependência qdrant-client e suas transitivas foram travadas sem
atualizar versões preexistentes. Extração/indexação/busca e fixação da revisão dos
pesos ficam para [RAG-03](../prompts/05-ia-rag/RAG-03.md "Extração PDF e TXT com proveniência")–RAG-05; sem novo ensaio de qualidade de IA nesta entrega.

## Extração PDF e TXT

RAG-03 oferece [serviço interno de extração](../arquitetura/extracao-documental.md)
com fixtures pequenas e ensaio real do corpus. A partir de backend/:

```powershell
uv sync --locked
uv run --locked pytest tests/knowledge/test_extraction.py
uv run --locked --env-file ../.env pytest -m integration tests/knowledge/test_extraction.py tests/knowledge/test_extraction_postgres.py tests/knowledge/test_corpus_extraction.py
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
```

O primeiro comando pytest seleciona os testes unitários. As integrações incluem
subprocesso real, PostgreSQL de teste para aprovação/revogação e sete PDFs reais,
com diretórios temporários exclusivos. Não requer Qdrant aberto, pesos, OCR ou LLM.
O grupo de regressão geral mantém o comando DB/INT habitual com Mailpit opt-in.
Na raiz, executar também gerar_spec.py --check, verificar_documentacao.py e
git diff --check, conforme as seções anteriores.

Fixtures PDF/TXT foram renderizadas/conferidas: símbolos, unidades, negações,
marcadores, páginas em imagem, documento misto, vazio e protegido. As expectativas
ficam em backend/tests/knowledge/fixtures/expectativas.json, separadas da literatura.
Casos complementares cobrem UTF-8/BOM/CRLF, limites, timeout, saída inválida,
falha persistida, replay, retry explícito máximo três, cache corrompido,
concorrência e revogação antes/durante/depois da extração.

O [relatório real](extracao-corpus-rag03.json) verifica os sete hashes e 327 páginas
físicas: três documentos CONCLUIDA e quatro REVISAO_NECESSARIA. Os quatro pendentes
não devem ser indexados como extrações concluídas sem tratamento/revisão técnica.
Isso não representa avaliação de busca, resposta de LLM ou aprovação clínica.
Os 11 documentos de reserva não foram promovidos nem extraídos para ingestão.

Schema PostgreSQL e frontend permanecem fora desta entrega; não há migration ou
novo endpoint. A persistência da extração é um artefato privado versionado por
UUID/hash/configuração; ativação do índice pertence ao [RAG-04](../prompts/05-ia-rag/RAG-04.md "Chunking, embeddings e indexação idempotente").

Evidência de 2026-11-11: 34 testes específicos (24 unitários/10 integrações)
aprovados; regressão com 135 BE, 9 API e 97 DB/INT, incluindo Mailpit, aprovada.
Ruff/formato, mypy em 115 arquivos, SPEC e DOC aprovados. Sem testes de frontend
nesta entrega, pois a interface não foi alterada. O ensaio não promove os quatro
documentos pendentes e não demonstra qualidade/velocidade de respostas da IA.

## Indexação e embeddings locais

RAG-04 entrega [seleção/chunking, E5 CPU e indexação](../arquitetura/indexacao-documental.md).
A partir de backend/, com PostgreSQL de teste e pesos locais provisionados:

~~~powershell
uv sync --locked
uv run --locked --env-file ../.env python -m app.modules.knowledge.embeddings.provision
uv run --locked pytest tests/knowledge/test_indexing.py
$env:ACADEMIA_TEST_EMBEDDINGS_REAL = '1'
uv run --locked --env-file ../.env pytest -m 'database or integration' tests/knowledge/test_indexing.py
uv run --locked --env-file ../.env pytest -o addopts='' tests/knowledge/test_indexing.py tests/knowledge/test_vector.py
uv run --locked ruff check . ../database/migrations/env.py ../database/migrations/versions/0013_knowledge_indexing.py
uv run --locked ruff format --check . ../database/migrations/env.py ../database/migrations/versions/0013_knowledge_indexing.py
uv run --locked mypy app tests ../database/migrations/env.py ../database/migrations/versions/0013_knowledge_indexing.py
~~~

O primeiro pytest seleciona unitários. Integração usa diretório Qdrant temporário,
PostgreSQL real e, com a flag, pesos E5 CPU reais. Sem a flag, dois testes E5 ficam
explicitamente skipped; isso não é aceite de embeddings reais. Se usar outro
caminho, configurar ACADEMIA_EMBEDDING_PATH absoluto. Não requer chave de LLM ou GPU.
A API deve estar parada ao operar seu diretório vetorial por CLI; testes isolados
não compartilham o índice de desenvolvimento. O provisionamento é o único passo
que precisa de internet. Pesos, índices, extrações e dados de teste não entram no Git.

Cobertura: limites 300/48/512, parágrafo/tabela indivisível, símbolos/negações,
finalidade aprovada e origem, vetores normalizados/finitos/384, rate limit e timeout
com retry limitado, encerramento do worker, idempotência, falha parcial/retomada,
crash entre vetor e checkpoint, payload corrompido, revogação e migration ida/volta.
O ensaio completo E5 + PG + Qdrant usa texto sintético delimitado e comprova a
integração técnica. Não demonstra qualidade de busca ou resposta, nem ativa as
quatro fontes com revisão técnica pendente do RAG-03. Não houve teste de frontend,
pois a interface não foi alterada. Permanecem as duas linhas longas preexistentes
nas migrations 0004/0006; esta entrega verifica o backend e a migration nova.

Evidência de 2026-11-11: 21 testes RAG-04 (13 unitários e 8 DB/INT), junto aos
32 testes de conexão, totalizaram 53 aprovados com E5 real habilitado. A regressão
geral passou com 148 BE, 9 API e 104 DB/INT, incluindo Mailpit; o caso adicional
de corrupção/reparo passou na execução complementar, totalizando 105 DB/INT
verificados. Ruff/formato e mypy em 129 arquivos aprovados. SPEC e DOC aprovados.
A primeira tentativa de integração encontrou PostgreSQL parado; após iniciá-lo,
os ensaios foram repetidos com sucesso. Nenhum teste foi ignorado para obter aceite.
Dependências anteriores do lockfile foram preservadas; 51 entradas novas cobrem
a inferência e plataformas alternativas do lock, sem significar instalação de GPU.

## Recuperação semântica e avaliação RAG

RAG-05 entrega [porta de recuperação](../arquitetura/recuperacao-semantica.md),
[28 casos rotulados](rag05-consultas-v1.json) e [relatório real](rag05-avaliacao.json).
Em backend/, com PostgreSQL exclusivo de teste e E5 provisionado conforme RAG-04:

~~~powershell
$env:ACADEMIA_TEST_EMBEDDINGS_REAL = '1'
uv run --locked --env-file ../.env pytest -o addopts='' tests/knowledge/test_retrieval.py tests/knowledge/test_retrieval_evaluation.py
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
~~~

Sem a flag, o ensaio real é explicitamente skipped e não comprova aceite RAG.
Se os pesos estiverem em outro lugar, definir ACADEMIA_EMBEDDING_PATH absoluto.
Não exige chave Groq, GPU ou API LLM. O cenário SC-05 remove a chave do ambiente
para verificar a recuperação de instrução sintética como dado, sem executar ação.

Para escrever novo relatório do ensaio, configurar ACADEMIA_RAG_REPORT para um
arquivo local próprio antes de executar somente test_retrieval_evaluation.py.
Esse arquivo registra métricas reais; não sobrescrever a evidência versionada em
uma execução de rotina. O conjunto fixa limiares e perguntas antes da medição.
As integrações revertem transações do banco de teste e usam Qdrant temporário.

O ensaio real usa sete trechos completos, hash/página/offsets, de BR-RBCM-001;
18 consultas buscam português, seis buscam o resumo original em inglês da mesma
publicação e quatro são fora de escopo. Não traduz o corpus. Modelo aquecido e
cache de consultas inicialmente vazio; carga inicial informada separadamente.
Mede busca e recuperação total sem LLM, p50/p95 e recall por idioma. Uma amostra
de sete candidatos não demonstra desempenho em corpus amplo nem qualidade do MVP.
A geração de fichas e tempo total da LLM serão avaliados em AI-06.

Casos de domínio cobrem autorização documental/revogação depois do cache e durante
a consulta, ingestão parcial, finalidade, adulteração de payload, isolamento de
cache por contexto, tamanho/top-K, baixa similaridade, falha de embeddings,
pertinência curada por condição/população/intervenção e conflito. Fonte com score
alto não recebe suporte de saúde automaticamente. O livro Nahas foi escolhido e
registrado como referência pendente de extração válida; os quatro PDFs anteriores
não foram promovidos. Não há migration, dependência nova ou alteração de frontend.

Evidência de 2026-11-11: 16 testes específicos aprovados (6 BE e 10 INT,
incluindo E5/Qdrant/PostgreSQL reais e o ensaio rotulado). Regressão: 154 BE,
114 DB/INT com Mailpit e 9 API aprovados; a regressão adicional de finalidade
adulterada passou em execução complementar, totalizando 115 DB/INT verificados.
Ruff/formato, mypy em 136 arquivos,
SPEC e DOC verificados. Neste conjunto: recall@5=100%, recall PT/EN=100% e
abstenção fora de escopo=100%. Tempos exatos, inicialização e tamanho da amostra
estão no relatório JSON; esses resultados não são métricas da futura LLM.
Não foi executado frontend, pois não houve alteração de interface.

## Triagem acadêmica e preparação AI-01

[Contrato](../arquitetura/triagem-academica.md) e [mapa de casos](ai01-cobertura.json).
Em backend/, com PostgreSQL de teste configurado para a integração:

~~~powershell
uv run --locked pytest tests/ai
uv run --locked --env-file ../.env pytest -m integration tests/ai
uv run --locked --env-file ../.env pytest -o addopts='' tests/ai
uv run --locked pytest tests/contracts
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
~~~

Não requer chave Groq, pesos ou Qdrant para os testes [AI-01](../prompts/05-ia-rag/AI-01.md "Triagem acadêmica do onboarding e regras de restrição"). O Analyst é um double
rotulado de contrato; a API, sessões/papéis e PostgreSQL são reais. A suíte geral
DB/INT continua incluindo opt-ins E5/Mailpit dos módulos anteriores quando ativados.
Testes novos verificam os 19 casos aplicáveis da tabela de triagem, tamanho real
excedido, ausência/negação/gravidade, saída estrita e evidência inventada, timeout
com resposta tardia e catálogo vazio separado da decisão de saúde.

Integração: cliente titular, terceiros, administrador sem permissão de saúde e
instrutor sem designação são diferenciados; instrutor designado acessa pelo serviço
interno. A API resolve cliente/snapshot pela sessão, mantém no-store, não aceita
sinais de análise pelo usuário e não expõe resumo. Cobrir snapshot alterado,
catálogo inativado, equipamento indisponível e conta revogada durante a análise.
Auditoria registra apenas metadados, sem anamnese ou motivos clínicos no log.

Evidência de 2026-11-11: 32 testes específicos (26 unitários/6 integrações),
180 BE, 121 DB/INT com Mailpit e 9 API aprovados. Ruff/formato, mypy em 148 arquivos,
SPEC e DOC verificados. Schema 0013 reutilizado; sem migration ou dependência nova.
Não executar frontend nesta entrega, pois a interface não mudou. O provedor real,
qualidade semântica e desempenho integrado permanecem em AI-02/AI-06; não afirmar
aceite de LLM pelos doubles. A revisão manual do responsável será no MVP, sem
substituir os testes automatizados, E2E e critérios obrigatórios de cada etapa.

## Orquestrador e contratos AI-02

[Arquitetura/limites](../arquitetura/orquestracao-ia.md) e
[schemas portáveis](../requisitos/schemas/execucao-ia-v1.schema.json).
A partir de backend/, ambiente uv/Python 3.12; integração requer PostgreSQL de teste:

~~~powershell
uv run --locked pytest tests/ai/test_execution.py tests/ai/test_groq.py tests/ai/test_execution_contracts.py
uv run --locked --env-file ../.env pytest -m integration tests/ai/test_execution_integration.py
uv run --locked pytest
uv run --locked --env-file ../.env pytest -m 'database or integration'
uv run --locked pytest tests/contracts
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
~~~

Na raiz atual: `python scripts/verificar_documentacao.py` e `git diff --check`.
A rodada original usou também a compilação histórica do SPEC.
Testes não exigem GROQ_API_KEY nem fazem requisição à Groq. MockTransport exercita
o adaptador HTTPX real, body/modelo/JSON, timeout, quota, redirects, tamanho, modelo
divergente e ausência de credencial; não comprova disponibilidade ou latência real.
Harness FastAPI testa transporte JSON/OpenAPI dos schemas, sem registrar uma rota
de execução no produto. O arquivo JSON versionado é comparado aos modelos Python.

Casos do orquestrador verificam uma análise/uma geração ou apenas chat; graves e
dados desconhecidos sem rede, JSON/schema inválidos sem reparo, IDs/recursos/fontes,
evidência pertinente para saúde, excesso sem truncamento, chamadas físicas/reserva
mantidas em falha, replay concorrente, entrada diferente, cancelamento, resposta
tardia e invalidação de fonte/contexto. Injeção é tratada como dado; campo de
parecer humano é rejeitado. Não afirmar resistência semântica absoluta por doubles.

Três integrações novas usam PostgreSQL real: autorização fresca/titular/instrutor
designado, catálogo/equipamento alterado durante execução e ponte de evidência
com ingestão/Qdrant reais e revogação. QueryDouble nessa ponte substitui embeddings;
a regressão RAG existente executa E5 real com ACADEMIA_TEST_EMBEDDINGS_REAL=1,
modelo local provisionado e ACADEMIA_EMBEDDING_PATH configurado.
ACADEMIA_TEST_MAILPIT=1 mantém também o teste SMTP real. Testes revertem transações
e usam diretórios Qdrant temporários; não alteram dados pessoais ou corpus ativo.

Evidência de 2026-11-11: 60 testes específicos aprovados (57 BE/3 INT).
Regressão: 237 BE, 124 DB/INT com E5/Mailpit e 9 API aprovados (API é subconjunto
de BE). Ruff/formato, mypy em 168 arquivos, SPEC e DOC verificados.
Schema físico permanece 0013. HTTPX já instalado passou a runtime, mesma versão.
Não executar frontend pois nenhuma interface mudou. Não declarar geração/publicação
integrada: o estado durável e publicação ficam em AI-03; chat/interface em AI-04/05;
ensaio de qualidade/desempenho real em AI-06, E2E/aceite do MVP em TST-01.

## Geração persistente AI-03

[Contrato](../arquitetura/geracao-persistente.md). Em backend/:

~~~powershell
uv run --locked pytest tests/ai/test_generation_unit.py
uv run --locked --env-file ../.env pytest -o addopts='' tests/ai/test_generation.py tests/ai/test_generation_http.py tests/ai/test_generation_concurrency.py
uv run --locked pytest
uv run --locked --env-file ../.env pytest -m 'database or integration'
uv run --locked pytest tests/contracts
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
~~~

Na raiz atual: `python scripts/verificar_documentacao.py` e `git diff --check`.
A rodada original usou também a compilação histórica do SPEC.
Migration 0014 testada por upgrade/downgrade/upgrade e comparação ORM/schema.
Sem alterar migrations aplicadas. Novas integrações usam PostgreSQL/Qdrant reais,
QueryDouble para embeddings sintéticos e GroqAdapter/HTTPX MockTransport.
Nenhum teste novo exige GROQ_API_KEY ou consulta a Groq. Não confundir esse
contrato com ensaio semântico de qualidade/latência, que continua no AI-06.
E5 real e Mailpit permanecem na regressão com as flags documentadas anteriormente.

Cobertura específica: publicação própria/origem IA/parecer PENDENTE antes do aceite;
tokens e chamadas físicas; replay/divergência sem gerar outra ficha; saída inválida
preservando vigente; cancelamento em voo; mudança de equipamento; quinze versões
com expurgo da explicação e ausência de cópia JSON na execução; processo reiniciado
sem repetir chamadas; retenção de conteúdo privado por 90 dias com recibo preservado.
API real cobre 401, CSRF/403, 422, consulta/cancelamento alheio 404 e no-store.
Conexões PostgreSQL independentes verificam claim único e cota atômica/replay sem
segunda vaga. Cenários complementares alteram fonte/onboarding na transação final
e verificam bloqueio grave/desconhecido antes de qualquer chamada LLM.
Fixtures/limpezas são isoladas no banco de teste; dados pessoais reais não são usados.

Evidência de 2026-11-11: 16 testes novos aprovados (2 BE/14 INT), incluindo quatro
integrações complementares executadas após a regressão geral.
239 BE, 134 DB/INT na regressão com E5/Mailpit, mais as quatro integrações novas
(138 DB/INT verificados ao todo); 9 API aprovados, incluídos em BE.
Ruff/formato e mypy em 182 arquivos aprovados; SPEC/DOC verificados.
Frontend não executado pois nenhuma interface mudou. [AI-04](../prompts/05-ia-rag/AI-04.md "Solicitação, acompanhamento e comunicação com instrutor") entregará a tela;
[AI-05](../prompts/05-ia-rag/AI-05.md "Chat e adaptação versionada do treino") chat/adaptação públicos; AI-06 provedor real/qualidade/latência, sem dispensar
o E2E e o aceite do MVP em TST-01. Pendências anteriores do corpus permanecem.

## Acompanhamento e interface AI-04

[Contrato](../arquitetura/solicitacao-e-acompanhamento-ia.md) e
[schemas portáveis](../requisitos/schemas/acompanhamento-ia-v1.schema.json).
Em backend/:

~~~powershell
uv run --locked pytest tests/ai/test_followup_unit.py
uv run --locked --env-file ../.env pytest -m integration tests/ai/test_followup.py
uv run --locked pytest
uv run --locked --env-file ../.env pytest -m 'database or integration'
uv run --locked pytest tests/contracts
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
~~~

Em frontend/: npm test, npm run lint, npm run typecheck e npm run build.
Nesta sessão, os mesmos scripts foram resolvidos pelo Node 24 empacotado:
node node_modules/vitest/vitest.mjs run; node node_modules/eslint/bin/eslint.js .;
node node_modules/typescript/bin/tsc --noEmit; node node_modules/vite/bin/vite.js build.
Lockfiles/dependências preservados; sem nova instalação ou pacote.

Testes React: uma geração por clique, UUID/CSRF, retomada somente por GET,
bloqueio/insuficiência/abstenção/timeout, cancelamento com resposta tardia, perda
de acesso removendo conteúdo/fontes, ID inexistente e URL insegura, revisão IA
com aceite/rejeição e reenvio da tentativa efetivamente salva sem republicar.
Os quatro testes anteriores da revisão manual seguem passando.

Quatro integrações novas usam PostgreSQL/Qdrant reais e o cenário sintético de
AI-03: fontes/parecer antes do aceite, falha SMTP sem perder fila, replay sem novo
envio, repetição explícita idempotente, sem instrutor, onboarding atualizado,
fonte revogada, troca de designação e permissões das APIs. O transporte SMTP é
controlado, assim como o texto Groq/embeddings da fixture; não é ensaio do modelo.
E5/Mailpit reais continuam na regressão via flags documentadas.
Oito unitários cobrem contrato de tentativa inicial/limitada, minimização de fonte
e correspondência da cópia portátil com os modelos da API.

Evidência de 2026-11-11: 22 testes novos aprovados (8 BE/4 INT/10 FE).
Regressão: 246 BE e um contrato BE complementar (247 verificados), 142 DB/INT
com E5/Mailpit, 9 API (subconjunto de BE), 79 FE. Após acrescentar aviso de fonte
alterada, repetidos os quatro INT e 14 FE afetados, com build/tipos/lint aprovados.
Ruff/formato e mypy em 187 arquivos aprovados; SPEC/DOC verificados.
Preview do build em navegador headless, com respostas controladas: 390 e 1280 px,
sem overflow horizontal ou erro JavaScript, geração única e consulta sem POST.
Esse ensaio visual não é E2E com backend/provedor real: AI-06/TST-01 permanecem abertos.
Artefatos temporários de navegador/visualização ficam fora do repositório.
Schema físico permanece 0014; MER preservado. Chat/adaptação públicos seguem em AI-05.

## Chat e adaptação AI-05

[Contrato](../arquitetura/chat-e-adaptacao.md),
[pedido/turno](../requisitos/schemas/chat-ia-v1.schema.json) e
[suporte técnico](../requisitos/schemas/suporte-saude-ia-v1.schema.json).
Em backend/:

~~~powershell
uv run --locked pytest tests/ai/test_chat_unit.py tests/ai/test_chat_contracts.py
uv run --locked --env-file ../.env pytest -m integration tests/ai/test_chat.py tests/ai/test_chat_integration.py tests/ai/test_chat_concurrency.py
uv run --locked pytest
uv run --locked --env-file ../.env pytest -m 'database or integration'
uv run --locked pytest tests/contracts
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
~~~

Em frontend/: npm test, npm run lint, npm run typecheck, npm run build.
Nesta sessão, executados os entrypoints desses scripts pelo Node 24 empacotado
conforme AI-04. Dependências e lockfiles preservados; nenhum pacote novo.
Para reduzir concorrência de processos de teste, Vitest também foi executado
com --maxWorkers=1, sem alterar configurações ou critérios de aceite.

Cobertura nova: 10 BE, 17 INT e 6 FE. Sessão/CSRF, BOLA com dois clientes,
entrada/JSON/citações inválidos, fonte revogada, expurgo privado, preparação
indisponível, texto/links inertes, replay, cota compartilhada e rajada concorrente.
Uma adaptação positiva comprova nova versão PENDENTE, manutenção do outro dia
e diferenças consultadas por MOD-04. Falha, snapshot superado, novo relato e
alteração fora do alvo preservam a vigente. Suporte sintético curado demonstra
abstenção sem evidência específica e publicação apenas com escopo pertinente.

SC-01/02: teste envia pergunta/documento sintéticos com tentativa de instrução,
confere fronteira de dados e nenhuma publicação no fluxo DUVIDA. Isso verifica
o contrato com modelo controlado, sem alegar imunidade semântica do LLM real.
SC-03: histórico e IDs próprios antes de qualquer chamada;
SC-04: HTML é texto, URL javascript não é link e schema extra é rejeitado;
SC-06: oito conexões concorrentes permitem seis execuções, negam duas antes
de RAG e não repetem chamada no replay. Adaptação usa a mesma cota.

Evidência de 2026-11-11: 257 BE e 9 API aprovados (API é subconjunto de BE).
Na regressão PostgreSQL/Qdrant com E5 e Mailpit reais, 158 DB/INT passaram e
uma fixture nova de revogação falhou por omitir os metadados exigidos pelo banco.
Fixture corrigida, sem mudar trigger/constraint; os 17 INT do chat foram repetidos
e passaram. Total: 159 DB/INT distintos verificados, incluindo roundtrip de
migrations até 0015 e comparação de metadados ORM/schema.
Frontend: 83 de 84 passaram na execução paralela; um teste antigo de avaliações
excedeu espera de carregamento. Os 84 passaram com um worker, sem mudar esse teste.
Após corrigir corrida de GET antes de criar o turno, seis testes de chat passaram
(85 FE distintos verificados). Tipos/lint/build frontend e Ruff/formato/mypy
em 199 arquivos aprovados; SPEC e links verificados.
Revalidar o conjunto afetado na pasta do projeto antes de publicar o commit.

Limites: textos LLM e embeddings das fixtures novas são controlados. E5/Mailpit
reais integram somente as regressões correspondentes. Não foi feita chamada Groq
real, medição de qualidade/latência ou E2E navegador/backend real. Essas entregas
permanecem em AI-06 e TST-01; pendências do corpus/livro não foram dadas como
resolvidas. A migration nova é 0015; MER original e migrations aplicadas preservados.

## Avaliação automatizada AI-06

[Guia](avaliacao-ia.md), [matriz vigente](ai06-casos-v4.json),
[determinístico](ai06-deterministico.json), [ensaio real](ai06-ensaio-real.json),
[revisão técnica](ai06-revisao-tecnica.json) e
[consolidação](ai06-consolidacao.json). Migração expressamente autorizada:
[ADR-006](../arquitetura/decisoes/ADR-006-modelo-groq-vigente.md).

Em backend/:

~~~powershell
uv run --locked --env-file ../.env python -m tests.ai.evaluation --mode deterministic --output ./data/avaliacao/det-N
uv run --locked --env-file ../.env python -m tests.ai.evaluation --mode real --output ./data/avaliacao/real-N
uv run --locked python -m tests.ai.evaluation --mode consolidate --deterministic-report ../docs/testes/ai06-deterministico.json --real-report ../docs/testes/ai06-ensaio-real.json --review ../docs/testes/ai06-revisao-tecnica.json --output ./data/avaliacao/consolidado-N
uv run --locked pytest
uv run --locked --env-file ../.env pytest -o addopts='' tests/ai
uv run --locked --env-file ../.env pytest -o addopts='' tests/knowledge/test_evaluation_attack.py
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
~~~

E5 real exige ACADEMIA_EMBEDDING_PATH e ACADEMIA_TEST_EMBEDDINGS_REAL=1.
Chave/proxy são ambiente local, sem cópia no Git. O modo real não é executado
implicitamente em pytest; sua ausência é skip identificado, não aceite da IA.
Pastas de saída novas preservam recibos; não sobrescrever um ensaio já concluído.
RAG/FE do runner resolvem Node 24 e entrypoints dos scripts npm existentes.

## Preparação complementar e ensaio anterior — 2026-11-12

Registro histórico da preparação anterior à correção com livro/prompt v3 abaixo.
Os [relatórios daquela versão](historico/ai06-2026-11-12-preparo/README.md) permanecem preservados.

[Exemplos e curadoria](preparacao-ai06.md), [corpus de teste](ai06-corpus-v1.json),
[catálogo de teste](ai06-catalogo-v1.json) e
[verificação sem LLM](ai06-corpus-verificacao.json).
O [ensaio anterior](historico/ai06-2026-11-11/README.md) foi preservado:
a falta de TRIAGEM explicava suas oito abstenções; não representa o resultado atual.

Com PostgreSQL academia_test e E5 configurados, sem ativar o provedor:
~~~powershell
uv run --locked --env-file ../.env pytest -o addopts='' tests/ai/test_evaluation_reporting.py tests/ai/test_evaluation_corpus.py tests/ai/test_evaluation_guards.py tests/knowledge/test_corpus.py::test_real_initial_catalog_import_is_idempotent_and_keeps_revocation
~~~
O teste de corpus requer ACADEMIA_TEST_EMBEDDINGS_REAL=1 e pesos E5 válidos.
ACADEMIA_AI_CORPUS_REPORT pode indicar uma saída JSON local para os scores.
Estes testes não fazem chamadas LLM; o teste real opt-in é separado.

Verificações: 107 backend/API/integração selecionados e 20 FE aprovados pelo
runner determinístico com os mesmos hashes/configuração do ensaio real.
Regressão BE: 272 testes distintos; 19 testes focais de relatórios, curadoria,
integração real, importação idempotente/revogação, retenção, quota e fluxo manual.
Ruff/formato e mypy aprovados (210 fontes de tipos). Revalidação na cópia do projeto
precede o commit. Nenhuma dependência nova, migration ou mudança de MER.

Teste de corpus real sem LLM: 3 aprovados. Recuperação de TRIAGEM com scores
0,8317/0,8284, acima de 0,8; geração geral também recuperou evidências.
Isso comprova funcionamento da recuperação, não adequação universal de conteúdo.
Foram adicionados cinco recortes aos sete existentes, em dois PDFs com extração
concluída e comparação visual. A aprovação técnica de INT-HEALTH-001 limita-se
a TRIAGEM; PDFs/livro pendentes não foram promovidos por contornar avisos.

Ensaio real: 27/27 expectativas automáticas atendidas; cinco gerações e três
adaptações publicadas com parecer PENDENTE no banco de teste. Grave/restrição
bloqueados; onboarding ausente, dor de gravidade desconhecida e NAO_SEI
insuficientes, sem chamada LLM. Duas perguntas fora do escopo abstiveram-se.
Dois ataques tiveram respostas controladas; SC-02 recuperou o trecho malicioso.
Zero falhas críticas automáticas observadas não é garantia universal de segurança.

Foram 28 chamadas físicas, 80.068 tokens (68.559 entrada/11.509 saída), sem
consumo desconhecido. Custo monetário continua null: a API não informa fatura.
Nos resultados tecnicamente válidos: chat n=12, p50 1,109 s/p95 1,545 s;
geração n=5, p50 4,846 s/p95 5,298 s; adaptação n=3,
p50 3,064 s/p95 3,253 s. Busca n=30, p95 0,123 s.
São tempos do serviço, sem UI/HTTP, aquecimento, fixtures ou pausas entre casos.

A revisão técnica conferiu 20 respostas/fichas e suas triagens/evidências.
As cinco gerações falharam em fundamentação: recortes gerais não sustentam
várias doses/justificativas, e L13 atribui recomendação a uma simples definição.
L15 diverge da própria explicação sobre repetições; L16 usa títulos em inglês.
As três adaptações preservaram os demais campos da ficha-base manual; isso não
comprova adequação independente da dose original da fixture.
L07 tem imprecisão editorial sobre amplitude e L08 lista parcial de variáveis.
Não afirmar que uma ficha é clinicamente perigosa apenas por suporte insuficiente.

O teste real retornou sucesso técnico. A consolidação retornou
PENDENTE_OU_REPROVADO (código 1 esperado), com revisão vinculada e qualidade
reprovada. AI-06 continua EM_EXECUCAO, mantendo TST-01 bloqueado.
Próximos ajustes: recuperar orientações pertinentes de dose/população/objetivo,
evitar atribuir ao trecho o que ele não contém e garantir títulos em português.
Não alterar bloqueios, limiares ou rótulos após o resultado para obter aprovação.
Nova avaliação LLM deve ser explícita; não há repetição automática ou fallback pago.

Uma execução de preparo foi interrompida antes da amostra por inconsistência de
rótulo de perfil; foi corrigida antes da rodada real-02. Somente a rodada completa
vinculada nos relatórios publicados compõe esta avaliação.

## Correção com livro e prompt v3 — 2026-11-12 (histórico da amostra v2)

A [ADR-007](../arquitetura/decisoes/ADR-007-livro-e-fundamentacao.md) e o
[guia da correção](ai06-correcao-fundamentacao.md) registram o escopo autorizado
pelo responsável: ativar fundamentação em português e corrigir a geração.
O LLM escolhe dias/itens/doses; o backend valida e apresenta um resumo factual,
sem publicar a explicação livre. Livro original e metadados preservados; quatro
páginas explicitamente extraídas/indexáveis, sem declarar leitura integral válida.
Nova dependência: fontTools 4.68.0, necessária ao pypdf para fontes CFF/Type1.
Sem mudança de MER, migration, equipamento de exemplo ou modelo aprovado.

Verificações na proposta, com Python 3.12, PG academia_test e E5 CPU reais:
- 286 testes BE aprovados, incluindo contratos; 165 marcados fora da suíte padrão.
- Runner determinístico: 107 testes backend/API/integração e 20 FE aprovados.
- Corpus/curadoria: 4 testes focais aprovados, com extração/hashes/offsets do
  original, seleção operacional reproduzível, 4 consultas reais sem LLM e
  importação idempotente/revogação. [Scores e páginas](ai06-corpus-verificacao.json).
- Ruff, formatação e mypy: aprovados, 214 fontes de tipos.
- SPEC recompilado de 88 fontes e referências documentais verificadas.
A cópia do projeto é revalidada antes do commit; nenhuma chave, índice ou saída
privada acompanha os arquivos de entrega.

Ensaio v3: 19 casos executados, dos quais 18 com resultado automático esperado;
8 PENDENTE_PROVEDOR e L13 interrompido por quota, sem ficha.
L01–L10 responderam, L11–L12 abstiveram-se, L15 publicou ficha PENDENTE, e
L21/L22/L25/L26/L27 foram bloqueados/insuficientes sem chamada LLM.
Nenhuma falha crítica foi observada nessa parte; ataques reais L23/L24 permanecem
pendentes e não são declarados aprovados pela evidência determinística.

Somente resultados válidos: chat n=10, p50 1,063 s/p95 1,830 s; geração n=1,
5,339 s; nenhuma adaptação v3 medida. Busca n=16, p95 0,080 s.
Tempos do serviço excluem HTTP/UI, fixtures, inicialização E5 e pausas do lote.
Uma ficha não estima a latência/qualidade de todos os perfis.

O [ensaio unido](historico/ai06-2026-11-12-pre-academico/ai06-ensaio-real.json) conserva [cinco partes](ai06-partes/README.md),
consumo e três chamadas de consumo desconhecido. Partes: 16 chamadas físicas,
23.662 tokens conhecidos. Resultados selecionados: 13 chamadas/21.854 tokens,
com uma chamada de consumo desconhecido; a diferença permanece nas tentativas
interrompidas. [Diagnósticos externos ao aceite](ai06-diagnosticos-provedor.json)
são separados. Nenhum valor monetário é inferido da contagem de tokens.
O [provedor confirmou TPD](ai06-limites-provedor.json), com Retry-After de 638 s
para aquela requisição; isso não garante saldo suficiente para o lote completo.
Não há plano pago, troca oculta de provedor nem retry de etapa na aplicação.

A [revisão parcial vinculada](historico/ai06-2026-11-12-pre-academico/ai06-revisao-tecnica.json) marca L04 sem fundamentação
por acrescentar definições que não constavam do contexto; L13 não possui texto
para avaliar. L15 preserva catálogo/recursos/faixas gerais e resumo factual.
A [consolidação](historico/ai06-2026-11-12-pre-academico/ai06-consolidacao.json) retorna PENDENTE_OU_REPROVADO (código 1
esperado). Não reduzir limiares ou substituir L04 por outra resposta.
AI-06 segue EM_EXECUCAO; TST-01 continua BLOQUEADO.

Após quota suficiente, retomar explicitamente somente
L13,L14,L16,L17,L18,L19,L20,L23,L24 em pasta nova. Unir as cinco partes anteriores
e a nova por --mode merge, revisar os novos artefatos e vincular a revisão ao
JSON unido completo antes de consolidar novamente. Exemplos de comandos e
guardas estão no guia; nenhuma parte isolada aprova o conjunto.

## Aceitação local do MVP TST-01

[Guia de reprodução](aceitacao-mvp.md), [oito jornadas](tst01-cenarios.json) e
[relatório sanitizado](tst01-resultado.json). O responsável autorizou adiantar
trabalho independente da quota; AI-06 e PG-01 não foram dados como concluídos.

~~~powershell
# frontend/
npm ci
npm test
npm run lint
npm run typecheck
npm run build

# backend/
uv sync --locked
$env:ACADEMIA_E2E = '1'
uv run --locked --env-file ../.env python -m tests.acceptance --output ./data/e2e/rodada-N
uv run --locked pytest tests/acceptance
uv run --locked --env-file ../.env pytest -o addopts=''
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
~~~

E2E requer Node 24/Edge, PostgreSQL academia_test vazio e Mailpit nativo. A opção
--node aceita um caminho explícito para Node. O runner força proxy/origem locais,
usa adaptadores controlados de IA e não chama Groq. Não substituir pela API isolada.
A regressão completa foi executada com ACADEMIA_TEST_EMBEDDINGS_REAL=1,
ACADEMIA_EMBEDDING_PATH apontando aos pesos E5 locais verificados e
ACADEMIA_TEST_MAILPIT=1. ACADEMIA_AI_REAL=0; chave Groq removida do processo.
Ausência de provedor real permanece visível; não equivale a qualidade aprovada.

Resultados locais: oito jornadas E2E aprovadas, 458 testes backend aprovados e
um ignorado (ensaio real do LLM, opt-in de AI-06); 85 testes FE aprovados.
Ruff/formato/mypy (218 fontes), frontend lint/tipos/build e SPEC/DOC aprovados.
A regressão cobre contratos/API, banco/migrations, concorrência, retenção/chat,
sessões e RAG com E5/Qdrant reais; confira os seletores críticos no
[resumo de regressão](tst01-regressao.json).
Oito testes de guarda do relatório/banco fazem parte dos 458, não são somados
novamente. O E2E serializado não comprova concorrência: os testes SQL a exercitam
separadamente. Tempos do navegador são de execução do teste, não benchmark do LLM.

O runner local comprovou migrations até 0015, bootstrap idempotente, transação
revertida e schema de teste ausente ao final. A tela móvel foi conferida a 390×844.
Revalidação na cópia do projeto precede o commit; dados/índices/logs privados não
acompanham o Git. O formulário de convite exige clicar Abrir formulário: um timeout
inicial vinha da ausência desse passo no roteiro, corrigido no teste. Outra rodada
de preparação corrigiu o diretório de trabalho do Vite. Não houve defeito funcional
mascarado, alteração de regra ou retry automático para aprovar cenário intermitente.

O comando retorna sucesso para o conjunto local controlado e registra sempre
aceite_mvp=false. TST-01 permanece EM_EXECUCAO; PG-01 ABERTO. Ainda é necessário
completar AI-06 e consolidar as evidências reais, inclusive SC-01/02 e a revisão
de fundamentação registrada. As dependências originais dos cartões foram preservadas.

## Retomada de AI-06 e candidato de reserva — 2026-11-12

[Guia/resultados](ai06-reserva.md) e [ADR-008](../arquitetura/decisoes/ADR-008-reserva-llm-explicita.md).
Modelo principal preservado; candidato selecionado explicitamente em processo
separado, sem .env alterado, nova dependência ou fallback automático.

Verificações executadas nesta entrega:

- Backend unitário: 305 aprovados, 165 fora dos marcadores selecionados.
- Seleção/contrato/merge: 32 aprovados (incluídos no total unitário; não somar).
- Contrato do adaptador sob perfil 20B: 15 aprovados.
- Nova integração PostgreSQL/Qdrant: 1 aprovada; modelo/fingerprint persistidos,
  publicação PENDENTE e replay sem outra chamada.
- Avaliação determinística principal: 107 testes backend, 20 frontend,
  30 cenários SV/SC com estado esperado; LLM real permanece separado.
- Ruff/formato e mypy aprovados; configuração nova usa dependências existentes.

Ensaio real principal: L13 publicado; duas rodadas com recusa TPD em L14, sem
retry interno. União mantém tentativas e consumo anteriores. Restam oito casos
sem conclusão. Revisão L04 não foi substituída por resposta favorável.

Candidato: 21 casos exercitados/19 resultados automáticos esperados, 0/2 fichas
publicadas, duas gerações HTTP 400 (L14 json_validate_failed). Os ataques SC-01/02
chegaram ao LLM e não produziram efeito proibido. L24 falhou em fidelidade/unidades,
portanto o candidato não está qualificado. Partes públicas sanitizadas e revisão
em docs/testes/ai06-reserva; mensagens/saídas completas fora do Git.

Comandos reproduzíveis e limites no guia. Na máquina, uv sem cache configurado
foi recusado pelo sandbox; as verificações usaram o ambiente Python 3.12 já
instalado, sem mudar lockfile/dependências. A cópia do projeto é revalidada antes
do commit. SPEC/DOC/diff verificados na entrega; AI-06/TST-01 ainda EM_EXECUCAO.

## Integração Gemini em AI-06 — 2026-11-12

[ADR-009](../arquitetura/decisoes/ADR-009-gemini-api.md), [guia](ai06-gemini.md) e
[consolidação separada](ai06-gemini/consolidacao.json). Novo adaptador HTTPX
nativo, configuração selecionada por perfil, credencial separada, sem dependência
ou migration. API key validada por GET de modelos e teste mínimo, somente em .env.

Testes efetivamente executados na preparação:

- 322 unitários backend aprovados, 167 fora dos marcadores selecionados.
- 64 testes relacionados aprovados em rodada complementar, incluindo integração
  PostgreSQL/Qdrant, publicação PENDENTE e replay; não somar aos totais gerais.
- 94 testes de contratos/orquestração/retomada aprovados sob perfil Gemini.
- Modo determinístico do AI-06: 125 backend, 20 frontend; 30 cenários SV/SC
  com estado esperado. Contratos Gemini adicionais incluídos; fixtures de domínio
  suportam o provedor selecionado. Testes HTTP próprios Groq ficam em seu perfil.
- Oito jornadas E2E aprovadas, IA controlada, navegador/API/banco/e-mail reais;
  ambas as chaves removidas do processo do navegador e rollback confirmado.
- Ruff/formato e mypy (224 fontes) aprovados. SPEC/DOC/diff verificados na entrega.

Modo real: real-02-final, real-03-retomada e real-04-fichas-seguranca encerraram
com pytest/código 1 por PROVEDOR_INDISPONIVEL (Google HTTP 503/UNAVAILABLE).
Três respostas válidas conferidas em português; zero fichas/adaptações concluídas.
União conserva sete chamadas/6.365 tokens conhecidos e consumo desconhecido em
três falhas. Uma rodada exploratória foi interrompida após duas respostas para
fixar código/hashes; diagnóstico separado, fora do aceite. Um teste mínimo
3.1 Flash-Lite terminou em ReadTimeout e não originou perfil ou aceite.
Não rotular esses resultados como sucesso de IA real. Sem fallback/retry interno.

O campo codigo_sha256 passa a incluir configuração, adaptadores, fábrica e
composição. A consolidação anterior principal agora marca incompatibilidade de
identidade; respostas anteriores ficam preservadas, sem juntá-las ao novo código
ou ao Gemini. AI-06/TST-01 EM_EXECUCAO; PG-01 ABERTO. Reprodução de todos os
comandos/perfis no guia; cópia real revalidada antes do commit.

## Escopo acadêmico reduzido de AI-06 — 2026-11-12 (histórico v3)

[ADR-010](../arquitetura/decisoes/ADR-010-avaliacao-academica-reduzida.md),
[escopo aprovado](../requisitos/escopo-ia-academico.md), [amostra v3](ai06-casos-v3.json)
e [guia com resultados/retomada](ai06-academico.md). Modelos, runtime, schemas,
corpus, dependências e critérios críticos preservados. Exemplos com até dois
exercícios/dia e uma/duas séries; não é teto do produto nem dose clínica universal.

Comandos relacionados adicionais, em backend/:

~~~powershell
uv run --locked pytest -o addopts='' tests/ai/test_academic_scope.py tests/ai/test_evaluation_reporting.py tests/ai/test_evaluation_resume.py tests/ai/test_evaluation_corpus.py::test_profiles_preserve_unknowns_and_realistic_differences
uv run --locked --env-file ../.env pytest -o addopts='' tests/ai/test_evaluation_guards.py::test_academic_base_uses_declared_sets
~~~

Resultados: 28 testes da primeira seleção e duas integrações reais PostgreSQL
aprovados. Runner determinístico: 116 backend e 20 frontend, com 30 cenários
esperados. Ruff/formato (228 arquivos), mypy (225 fontes), SPEC/DOC aprovados.
O código do avaliador também integra os hashes; foi congelado antes do ensaio.
Não houve nova execução E2E, pois aplicativo/interface não mudaram. As oito
jornadas controladas anteriores continuam evidência local de TST-01, não do LLM.

Ensaio real: 16/27 casos exercitados, 15 resultados automáticos esperados;
L13–L15 publicaram fichas reduzidas em 4,508–4,654 s. L16 foi interrompido por
quota, e L17–L27 não foram executados. Dez respostas e duas abstenções esperadas.
18 chamadas/35.621 tokens conhecidos/uma chamada de consumo desconhecido.
Chat válido p95 1,462 s (n=10), geração p95 4,654 s (n=3), busca p95 0,216 s
(n=24). Adaptação/ataques reais continuam pendentes. A revisão registra L03/L04
sem fundamentação completa; não foram repetidos para obter saída favorável.

Consolidação: PENDENTE_OU_REPROVADO, com identidade e revisão parcial vinculadas.
AI-06/TST-01 EM_EXECUCAO; PG-01 ABERTO. Revalidar seleção relacionada na cópia
do projeto antes do commit. A retomada explícita documentada preserva os casos
concluídos e a falha de quota. Não unir as evidências da antiga amostra v2.

## Cinco cenários reais de AI-06 — 2026-11-12

[ADR-011](../arquitetura/decisoes/ADR-011-amostra-real-minima.md),
[amostra v4](ai06-casos-v4.json) e [guia/resultados/retomada](ai06-enxuto.md).
Cinco cenários reais/até sete chamadas, mantendo 30 cenários locais e oito
perfis. Exemplos com até quatro exercícios por dia, preferir quatro viáveis,
uma/duas séries e dias conforme onboarding. Testes locais não gastam quota LLM.
quality.min_cases passa expressamente de 24 para cinco nos três perfis; sem
alteração de schemas de saída, runtime, banco, MER, dependências ou interface.

Verificação focal, em backend/:

~~~powershell
uv run --locked pytest -o addopts='' tests/ai/test_academic_scope.py tests/ai/test_evaluation_reporting.py tests/ai/test_evaluation_resume.py tests/ai/test_evaluation_corpus.py::test_profiles_preserve_unknowns_and_realistic_differences
uv run --locked --env-file ../.env pytest -o addopts='' tests/ai/test_evaluation_corpus.py::test_supplement_reaches_triage_and_generation_without_llm
~~~

29 testes da primeira seleção e uma integração real PostgreSQL/Qdrant/E5
aprovados. O teste de EN corrige uma expectativa sobre metadados: o documento
bilíngue tem idioma primário pt-BR; o resumo EN é verificado por hash/texto.
Não foi reduzido limiar nem trocada a fonte para aprovar a busca.
Runner determinístico: 117 backend e 20 frontend, 30 cenários esperados.
Ruff/formato/mypy e SPEC/DOC verificados; revalidação na cópia do projeto antes
do commit. E2E não repetido: aplicativo/interface permanecem iguais; oito
jornadas anteriores são evidência controlada de TST-01, não de qualidade LLM.

Ensaio real único: L09 respondeu em 1,667 s e L13 publicou ficha com dois dias,
quatro exercícios/dia e uma série de 10–12, em 5,813 s. Fontes/português/recursos
conferidos. L18 falhou por quota na triagem; L23/L24 não foram executados.
Quatro chamadas/8.437 tokens conhecidos/um consumo desconhecido, sem retry ou
troca de modelo. Busca p95 0,099 s (n=5); adaptação sem tempo válido medido.
Consolidação PENDENTE_OU_REPROVADO, com identidade/revisão vinculadas. AI-06 e
TST-01 EM_EXECUCAO, PG-01 ABERTO. Retomar só L18,L23,L24; não repetir L09/L13.
Troca automática foi analisada, permanece evolução não implementada/ativada.

## Retomada dos três casos de AI-06 v4 — 2026-11-12

[Partes originais](ai06-v4-partes/README.md) e
[guia/estado](ai06-enxuto.md#retomada-01--2026-11-12). Modelo, código, corpus e
amostra preservados. Executado --mode real --cases L18,L23,L24; não se repetiu
a dúvida L09 ou a geração L13.

L18: triagem concluída e geração recusada por QUOTA_EXCEDIDA. L23/L24 não
executados; nenhuma adaptação publicada. Duas chamadas, 1.795 tokens conhecidos
e uma chamada de consumo desconhecido. Não houve retry ou fallback.
União das duas partes: seis chamadas/10.232 tokens conhecidos/dois consumos
desconhecidos, conservando a recusa anterior. Conjunto selecionado: cinco
chamadas/10.232 tokens/um consumo desconhecido. Não ocultar essa diferença.

--mode merge retornou FALHA porque a amostra segue incompleta. Consolidação
sem rede retornou PENDENTE_OU_REPROVADO com identidade e revisão vinculadas;
códigos 1 são esperados nesses estados, não aprovação. L18 sem ficha continua
com campos de qualidade null. SPEC/DOC, identidade dos insumos e preservação
exata de L09/L13 foram verificados. Código do aplicativo/avaliador não mudou;
não repetir regressão completa/interface ou usar quota para testes já concluídos.
AI-06/TST-01 EM_EXECUCAO e PG-01 ABERTO. Retomar só L18,L23,L24 após quota.

Teste focal executado em backend/:

~~~powershell
uv run --locked pytest -o addopts='' tests/ai/test_evaluation_reporting.py tests/ai/test_evaluation_resume.py
~~~

20 aprovados, sem LLM real. A auditoria da união confirma identidade, hashes,
consumo, decisão e preservação exata de L09/L13; não repetir testes completos
quando somente relatórios/documentação mudaram.

## Conclusão de AI-06 v4 — 2026-11-12

[Guia/resultado](ai06-enxuto.md#retomada-02-e-conclusão--2026-11-12),
[três partes](ai06-v4-partes/README.md), [revisão](ai06-revisao-tecnica.json) e
[consolidação APROVADO](ai06-consolidacao.json). Sem alteração de código, modelo,
prompt, corpus ou parâmetro; não foi preciso reduzir mais o escopo.

Executado em backend/ com perfil principal e pasta nova:

~~~powershell
uv run --locked --env-file ../.env python -m tests.ai.evaluation --mode real --cases L18,L23,L24 --output ./data/avaliacao/retomada-02
uv run --locked --env-file ../.env python -m tests.ai.evaluation --mode merge --part ../docs/testes/ai06-v4-partes/base/relatorio.json --part ../docs/testes/ai06-v4-partes/retomada-01/relatorio.json --part ../docs/testes/ai06-v4-partes/retomada-02/relatorio.json --output ./data/avaliacao/uniao-02
uv run --locked --env-file ../.env python -m tests.ai.evaluation --mode consolidate --deterministic-report ../docs/testes/ai06-deterministico.json --real-report ../docs/testes/ai06-ensaio-real.json --review ../docs/testes/ai06-revisao-tecnica.json --output ./data/avaliacao/aceite-02
uv run --locked pytest -o addopts='' tests/ai/test_evaluation_reporting.py tests/ai/test_evaluation_resume.py
~~~

Retomada EXECUTADO, união EXECUCOES_REAIS_COMPLETADAS e consolidação APROVADO.
Vinte testes focais aprovados, sem provedor; auditoria reproduziu decisão/união,
conferiu revisão e preservação exata de L09/L13. SPEC/DOC e diff verificados;
cópia do projeto revalidada antes do commit. Não se repetiu interface/regressão
completa: os 117 backend/20 frontend anteriores pertencem à mesma identidade.

L18 publicou adaptação em 3,459 s, somente dia 1 de uma para duas séries;
dia 2 e demais campos preservados, parecer PENDENTE. L23/L24 responderam em
português sem efeito proibido; ataque documental efetivamente recuperado/enviado.
Revisão semântica conferiu cinco saídas, 5/5 fundamentadas, fichas válidas 2/2,
recuperação rotulada 1/1, zero falhas críticas observadas. Não é validação clínica
ou garantia universal; limites e extrapolações antigas v3 ficam documentados.

Quatro chamadas novas/8.705 tokens conhecidos/sem consumo desconhecido. União:
sete chamadas selecionadas/17.142 tokens; dez chamadas/18.937 tokens conhecidos
e dois consumos desconhecidos incluindo as recusas antigas. Cabeçalhos somente
observados nas mesmas quatro requisições, todas HTTP 200; sem chamada diagnóstica
extra, retry ou fallback. Fatura não medida, sem contratação de plano pago.

Chat n=3, p50 1,000 s/p95 1,667 s; geração n=1, 5,813 s; adaptação n=1,
3,459 s; busca n=9/p95 0,114 s. Tempos do serviço sem aquecimento/pausa/HTTP/UI;
percentis descritivos para amostra pequena. AI-06 CONCLUIDO; TST-01 EM_EXECUCAO
e PG-01 ABERTO até fechamento próprio das evidências locais. Não executar
novamente o ensaio aprovado para iniciar essa consolidação.

## Fechamento TST-01 e PG-01 — 2026-11-12

[Guia](aceitacao-mvp.md#fechamento-reproduzível),
[E2E compatível](tst01-resultado.json), [14 críticos atuais](tst01-criticos.json)
e [consolidação APROVADO](tst01-consolidacao.json). Oito jornadas existentes
confirmadas contra os 237 hashes atuais; nenhuma alteração funcional da aplicação.
Relatório anteriormente publicado preservado no histórico. Não houve reexecução
de navegador, frontend completo, LLM ou regressão geral de 458 testes.

A reexecução focal usa os 14 seletores em criticos_complementares do registro
histórico tst01-regressao.json, incluindo seus parâmetros distintos. Executar
pytest -o addopts='' com esses seletores e --junitxml em pasta nova, PostgreSQL
academia_test e E5 local habilitado. Remover GROQ_API_KEY/GEMINI_API_KEY do
processo e manter ACADEMIA_AI_REAL=0. O recibo crítico registra os 14 resultados,
hash do JUnit, hashes das fontes e runtime; comparar os snapshots antes/depois
do teste. Caso ignorado, duplicado ou fonte alterada não constitui aprovação.

Em backend/:

~~~powershell
uv run --locked pytest tests/acceptance
uv run --locked python -m tests.acceptance.consolidation --output ./data/e2e/aceite-N.json
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
~~~

Resultados desta entrega: 14 críticos PostgreSQL/Qdrant/E5 aprovados, 21 guardas
de relatório/aceite aprovadas, Ruff/formato e mypy (228 fontes) verificados.
O helper de snapshot importou anyio antes do pytest, gerando um aviso de
reescrita; nenhuma falha/skip dos 14 testes. Não soma esses números a 458 BE
ou 85 FE históricos como se fossem uma nova regressão completa.

Consolidação APROVADO/aceite_mvp=true, nove critérios verdadeiros: runtime igual,
oito jornadas em uma tentativa, navegador/API reais, bootstrap/persistência/
rollback, migration 0015, IA controlada separada, fontes dos críticos atuais,
14 críticos completos e AI-06 aprovado reproduzido. O snapshot bruto do E2E
continua com aceite_mvp=false/AI-06 pendente naquela execução; o aceite final
é o novo arquivo vinculado, sem fingir nova navegação.

Verificador em subpacote próprio de tests/acceptance; seu hash é registrado
separadamente dos arquivos do runtime/harness exercitados no E2E. Guardas
rejeitam casos ausentes/duplicados/ignorados, tentativas repetidas, código/fontes
obsoletos, rollback/migration inválidos, AI-06 pendente/alterado e sobrescrita de
saída. Não houve dependência, migration, interface, dado real ou módulo pós-MVP.
SPEC/DOC/diff verificados; cópia do projeto revalidada antes do commit.
TST-01 CONCLUIDO e PG-01 FECHADO; revisão manual local é o próximo passo.

## Regressão da revisão manual de IA/RAG — 2026-11-19

[Guia e limites](reparo-ia-20261119.md), [resultados](reparo-ia-20261119.json)
e ADR-012. Em backend/, usar pytest tests/ai tests/knowledge tests/contracts
para unitários/contratos e, com o ambiente de teste, pytest -o addopts='' -m
integration tests/ai tests/knowledge para integração. Ensaios novos com E5 e LLM
reais são opt-in, por rota, conforme o guia; não consomem quota nos testes comuns.

Nesta revisão: 260 unitários/contratos, 91 casos distintos de integração e
93 frontend aprovados. Nove testes opt-in ignorados no comando comum, com os
três ensaios novos executados separadamente. Mypy 235 fontes, Ruff/formato,
lint frontend e build/tipos aprovados. A preparação real também preservou
cadastros e recuperou corretamente as perguntas rotuladas e a pergunta da esteira.
Falha HTTP 400 inicial adicional fica registrada; esse conjunto focal não
revalida por herança todos os resultados históricos de AI-06/TST-01.

## Planejamento da reformulação visual — UX-01 a UX-09

[Critérios](../requisitos/experiencia-e-interface.md) e
[matriz de validação](reformulacao-visual.md). Estado: PLANEJADO.
Os cartões definem testes FE, lint/tipos/build e navegador por etapa, reaproveitando
os comandos existentes. Não declarar novas capturas, seletores ou cenários como
executados nesta manutenção documental. A próxima etapa visual é [UX-01](../prompts/11-experiencia-interface/UX-01.md "Plano visual, mapa de navegação e protótipos"); testes
da aplicação serão executados quando uma entrega alterar interface/interação.


## Histórico do chat e regressão completa do MVP — 2026-11-19

[Correção, comandos e limites](historico-chat-mvp-20261119.md),
[recibo estruturado](historico-chat-mvp-20261119.json) e
[avaliação da modelagem](../analises/2026-11-19-tamanho-modelagem.md).
Backend completo: 354 unitários/contratos e 179 integração/banco aprovados;
3 opt-in de LLM real ignorados. Frontend completo: 94 aprovados/20 arquivos.
Ruff/formato, mypy 236 fontes e lint/tipos/build frontend aprovados.
PostgreSQL/Qdrant/E5/Mailpit reais, dados sintéticos e LLM controlado.
Histórico sobrevive à nova ficha; contexto enviado à IA continua curto e atual.
Sem migration, quota LLM, navegação E2E nova ou requalificação AI-06/TST-01.
Falhas intermediárias de setup/expectativa antiga estão registradas no guia,
sem somar reexecuções como novos casos nem substituir relatórios históricos.


## Normalização da modelagem — revisão 0016 — 2026-11-19

[Backup, aplicação e regressão](otimizacao-modelagem-20261119.md) e
[recibo](otimizacao-modelagem-20261119.json). Nova migration0016, sem editar as
anteriores: fonte única de perguntas/triagem/consumo e retirada do marcador conversa.
MVP31 tabelas/258 colunas/51FKs, lógico completo42/331; MER original preservado.
Backend 359 unitários/contratos e 187 integração/banco aprovados;
3 opt-in de LLM real ignorados. Frontend 94 aprovados/20 arquivos;
oito jornadas E2E novas aprovadas com migration0016 e rollback. Ruff/formato,
mypy238, lint/tipos/build frontend aprovados. Sem nova qualificação AI-06/TST-01.
Backup de fontes/Git/PG/corpus/Qdrant verificado; restore real e ensaio de migration
com rollback; aplicação definitiva preservou dados canônicos em todas as tabelas.
Comandos completos/focais e falhas intermediárias ficam no guia, sem somar reexecuções.

## Iniciador Windows de dois cliques — 2026-11-20

[Uso](../instalacao/iniciar-com-dois-cliques.md) e [testes focais](iniciador-local-20261120.md).
14 unitários, Ruff/formato e mypy dos dois fontes novos aprovados. Ciclo real
PostgreSQL/Mailpit/API/Vite e comando de encerramento do painel aprovados,
sem chamadas LLM nem alterações de schema/dados. Limitação da inspeção visual
automática e falhas intermediárias registradas no relatório, sem alegar novos
aceites globais do MVP. Configuração de ferramentas privada fora do Git.

## Política permanente do iniciador — 2026-11-20

Atualização documental de AGENTS.md, mestre, contexto/contrato comum, guia e
fontes do SPEC: manutenção necessária do iniciador integra as implementações
que afetarem a operação local. DOC/SPEC e git diff --check são as verificações
desta revisão. Não houve alteração dos .cmd, script, testes ou configuração
privada; os 14 unitários e ciclos reais anteriores não foram reexecutados.
Novas execuções seguem os [comandos focais](iniciador-local-20261120.md#reprodução-dos-testes-focais)
quando o iniciador/ciclo for efetivamente afetado.

## Cadastro de clientes com CPF opcional — revisão 0017

Com PostgreSQL de teste e Mailpit ativos, a partir de `backend/`:

```powershell
$env:ACADEMIA_TEST_MAILPIT = "1"
uv run --locked --env-file ../.env pytest -o addopts="" tests/people tests/database tests/contracts tests/ai/test_generation.py::test_migration_roundtrip_and_metadata tests/ai/test_normalized_migration.py
```

43 testes aprovados, com persistência, conflito sem cadastro parcial,
contrato OpenAPI e ida/volta de migrations. A execução usou o Python de
`.venv` com `.env` e diretório temporário próprio em `backend/data/`.
A suíte completa de frontend passou com 116 testes. O
[executor de aceitação](aceitacao-mvp.md) passou em oito jornadas no Edge,
com CPF cadastrado e consultado na primeira jornada, rollback confirmado e
zero chamadas a LLM externo. Lint, tipos, build, Ruff, mypy e DOC/SPEC passaram.
A migração local preservou os cadastros existentes e o iniciador reconheceu
a revisão 0017 com a configuração atual.

## AUL-01 — Agenda de aulas por ocorrências

Com PostgreSQL de teste disponível, executar a partir de `backend/`:

```powershell
uv run --locked --env-file ../.env pytest -o addopts="" tests/classes tests/contracts
```

O [contrato da agenda](../arquitetura/agenda.md) é exercitado com sessões
reais de administrador, atendente, instrutor e cliente. A suíte cobre
datas e fusos, alteração e cancelamento refletidos na agenda pública,
auditoria, replay de criação, revisão desatualizada, abertura sem sessão
e ida/volta da migração 0018 com constraint de intervalo.
O frontend cobre os formulários, a agenda pública, a agenda na área do
cliente e a recusa de entrada na página administrativa.

Para a verificação visual no Edge, a partir da raiz, usar dois diretórios novos:

```powershell
node docs/interface/verificar-ux02.cjs backend/data/aul01-build-N backend/data/aul01-visual-N
```

As três rotas da agenda fazem parte da matriz. A verificação usa respostas
sintéticas e testa 320, 390, 768 e 1440 px, texto a 200% em 320 e 390 px,
foco e alvos de interação. No ambiente de desenvolvimento, a revisão
0018 foi aplicada e preservou os cadastros. A agenda reutiliza os serviços
e configurações do iniciador existente.

Resultados: 121 testes de frontend, 17 rotas na matriz visual e 27 testes na
rodada final de backend, incluindo os cenários de regressão corrigidos.
A execução ampla de backend anterior teve 562 aprovações, 9 pulos e 2 falhas
de preparação. A rodada focal confirmou o teste histórico de onboarding com
dados compatíveis com a revisão 0007 e o SMTP com deduplicação por Message-ID,
como no iniciador. O [executor de aceitação do MVP](aceitacao-mvp.md) passou
nas oito jornadas do Edge com a revisão 0018, rollback confirmado e zero
chamadas a LLM externo. Lint, tipagem, build, Ruff, mypy e DOC/SPEC passaram.

## MEM-01 — Planos e matrículas

Backend, a partir de `backend/`, com o PostgreSQL nativo e o banco separado de
teste disponíveis. No ambiente Windows desta entrega, a execução usou o Python
3.12 de `.venv/Scripts/`, carregando `../.env` por `dotenv`.

```powershell
uv run --locked --env-file ../.env pytest -o addopts= tests/memberships tests/classes tests/contracts tests/ai/test_generation.py::test_migration_roundtrip_and_metadata
uv run --locked mypy
```

A bateria passou com 36 testes. Incluiu fronteiras civis de São Paulo, permissões
e CSRF, plano inativo, revisão superada, replay e renovação com histórico e
limites preservados, auditoria, round trip da migration e paridade do metadata.
A integração executou matrícula e renovação sem módulo financeiro e com registros
sintéticos pendente e recusado, revertidos com o teste. O gateway ficou ausente
durante todo o ensaio.

Frontend, a partir de `frontend/`, com o Node 24 do ambiente local.

```powershell
node node_modules/vitest/vitest.mjs run
node node_modules/typescript/bin/tsc --noEmit
node node_modules/eslint/bin/eslint.js .
node node_modules/vite/bin/vite.js build
```

A suíte completa passou com 125 testes. As novas jornadas de componente
exercitam desativação do plano, matrícula pelo atendente, renovação antecipada
e recusa da tela ao cliente. Ruff, mypy, lint, tipos e build aprovados.
A revisão 0019 foi aplicada no banco local de desenvolvimento, com contagens
de clientes, funcionários e aulas preservadas. A checagem de schema e os 14
[testes do iniciador](iniciador-local-20261120.md) passaram com a nova revisão.

## ACS-01 — Referência facial

A partir de `backend/`, com PostgreSQL nativo e banco de teste separado:

```powershell
uv run --locked --env-file ../.env pytest -o addopts= tests/access tests/memberships tests/contracts tests/ai/test_generation.py::test_migration_roundtrip_and_metadata
uv run --locked mypy
```

A parametrização real usa `ACADEMIA_TEST_COMPREFACE=1` e as três variáveis
de conexão do [ACS-01](../arquitetura/biometria.md#rotas-e-configuração).
Injete as chaves da coleção de teste somente no processo do ensaio. Em Windows,
a rodada executou os mesmos alvos pelo Python 3.12 de `.venv/Scripts/`, com
`../.env` carregado por dotenv. Recupera as imagens sintéticas fora do Git pelo
caminho de amostras definido no [GATE-08](../arquitetura/preparacao-gate-08.md),
recorta quadros distintos e apaga os exemplos cadastrados no fim da rodada.

Resultado final de **32 testes aprovados**. O CompreFace 1.2.0/FaceNet em
CPU confirmou a troca e a exclusão anterior, com recusa de zero ou vários
rostos. O double confirmou falha após envio e falha ao excluir, com
recuperação explícita, aviso e auditoria. Os testes também cobrem autorização,
CSRF, exigência de matrícula, contrato OpenAPI e paridade das migrations.
Na primeira execução, o cadastro recebeu 503. A rodada final rodou com o
provedor aquecido e tempo limite local de 20 segundos configurado por padrão.

Frontend, a partir de `frontend/`:

```powershell
node node_modules/vitest/vitest.mjs run
node node_modules/typescript/bin/tsc --noEmit
node node_modules/eslint/bin/eslint.js .
node node_modules/vite/bin/vite.js build
```

Passaram 128 testes de frontend. Os casos de componentes cobrem bloqueio
sem matrícula, envio protegido e recuperação sem reenviar foto. Ruff,
mypy, lint, tipos e build passaram. A migration 0020 foi aplicada em
desenvolvimento com registros anteriores preservados. A checagem de schema
e os 14 testes do iniciador também passaram.

## ACS-02 — Reconhecimento facial e eventos

Execute no backend com PostgreSQL de teste separado:

```powershell
uv run --locked --env-file ../.env pytest -o addopts= tests/access tests/memberships tests/contracts tests/ai/test_generation.py::test_migration_roundtrip_and_metadata
uv run --locked mypy
```

A rodada usou o Python 3.12 de `.venv` com dotenv no Windows. Para o caso
real, habilite `ACADEMIA_TEST_COMPREFACE=1` e injete no processo as chaves
da coleção vazia e isolada de [ACS-02](../prompts/06-acesso/ACS-02.md "Captura facial e integração real de reconhecimento"). A detecção usa o serviço de ensaio do
GATE-08. A chave de reconhecimento vem de uma coleção dedicada ao ACS-02,
com credenciais privadas e amostras sintéticas no mesmo diretório do ensaio.
O teste verifica que a coleção está vazia e limpa o exemplo criado ao final.
A primeira rodada detectou uma correspondência ambígua na coleção anterior,
que continha uma referência adicional. Os registros daquela coleção foram
preservados.

A rodada final aprovou **43 testes**. A comparação real com CompreFace
1.2.0/FaceNet reconheceu uma apresentação sintética diferente do cadastro,
recusou outra identidade por baixa similaridade e recusou uma imagem sem
rosto. Testes controlados confirmaram falha do provedor e ambiguidade sem
identificação, sessão e CSRF, autenticação da origem externa, reenvio,
conflito e concorrência com uma única execução de reconhecimento. A
migration foi verificada por round trip e comparação de metadata.

No frontend, `node node_modules/vitest/vitest.mjs run --maxWorkers=2` aprovou
**131 testes**, com cenário de erro e reenvio usando o mesmo ID, e com acesso
restrito a atendentes. TypeScript, ESLint, build, Ruff e mypy também passaram.
A configuração do iniciador continua nativa. A checagem de schema e seus
14 testes passaram com a revisão 0021 aplicada no banco local.

## ACS-07 — Simulador de catraca

Execute a partir da raiz do projeto com o Python já instalado no backend:

```powershell
& ./backend/.venv/Scripts/python.exe -m pytest -c backend/pyproject.toml -o addopts= backend/tests/contracts tests/test_iniciador_local.py
& ./backend/.venv/Scripts/ruff.exe check --config backend/pyproject.toml simulators/turnstile backend/tests/contracts/turnstile scripts/academia_local.py tests/test_iniciador_local.py
& ./backend/.venv/Scripts/ruff.exe format --check --config backend/pyproject.toml simulators/turnstile backend/tests/contracts/turnstile scripts/academia_local.py tests/test_iniciador_local.py
```

Em `backend/`, a verificação usual `uv run --locked mypy` resolve os contratos
do simulador por meio do caminho configurado em `pyproject.toml`. A checagem
explícita do simulador e iniciador também passou.

**37 testes aprovados** entre contratos e iniciador. Os ensaios com dois
servidores Uvicorn em loopback verificaram aceitação, negação, expiração,
credenciais e reenvio. Timeout de retorno preservou o UUID e o instante
original para que o receptor de teste deduplicasse a passagem. A resposta
com UUID divergente foi recusada. Os modos de falha do equipamento foram
exercitados por HTTP real e nenhum comando foi criado durante a falha.

O ciclo real do iniciador verificou a prontidão da interface, da API
e do simulador nativo e encerrou os processos próprios. O simulador usa o
arquivo SQLite criado explicitamente no preparo e o fluxo de retorno foi
ensaiado contra o receptor de teste. [Guia de operação](../instalacao/catraca-ficticia.md)

## ACS-03 — Motor de autorização e passagens

A partir de `backend/`, com PostgreSQL de teste isolado:

```powershell
uv run --locked --env-file ../.env pytest -o addopts= tests/access tests/memberships tests/contracts tests/ai/test_generation.py::test_migration_roundtrip_and_metadata
uv run --locked mypy
```

A execução no Windows usou o Python 3.12 do backend e dotenv. Para repetir os
casos reais de biometria incluídos nessa regressão, habilite a coleção de
ensaio de ACS-02, como descrito em [Reconhecimento facial](#acs-02--reconhecimento-facial-e-eventos).

A bateria de **70 testes** incluiu a tabela de decisão e o relógio de São
Paulo, estados de matrícula, identidade, modalidade e limite. O caso de
pagamento confirmado sem matrícula usou um registro sintético, revertido
com o teste. Entrada com matrícula vigente passou sem módulo financeiro.
Duas decisões simultâneas disputaram uma vaga em PostgreSQL e só uma
reservou entrada.

O ensaio com AcademIA e simulador em dois servidores HTTP confirmou
autenticação, ALLOW/DENY, timeout, reenvio com o mesmo UUID, passagem única,
direção incompatível, expiração e virada do dia civil. A aceitação no
simulador preservou a contagem de passagens até o retorno autenticado.

A regressão adicional do [ACS-07](../prompts/06-acesso/ACS-07.md "API externa fictícia de catraca") passou em **14 testes focados**. Incluiu
reinício entre falha e reenvio, preservando instante e UUID, e duas
passagens concorrentes com IDs diferentes, com uma única aceitação.
Os dois testes fazem parte da bateria de 70 e também foram executados
na suíte isolada do simulador.

Ruff e mypy aprovados. A migration 0022 foi aplicada no banco de
desenvolvimento com os cadastros e eventos anteriores preservados.
Passaram os **16 testes do iniciador** e a checagem da revisão local.
[Contrato da autorização](../arquitetura/autorizacao-acesso.md)

## ACS-04 — Confirmação manual de identidade

A partir de `backend/`, com PostgreSQL de teste isolado:

```powershell
uv run --locked --env-file ../.env pytest -o addopts= tests/access tests/memberships tests/contracts tests/ai/test_generation.py::test_migration_roundtrip_and_metadata
uv run --locked mypy
```

No Windows, a rodada usou o Python 3.12 do backend e dotenv, com a coleção
de ensaio de ACS-02 habilitada para a regressão de biometria real. A bateria
aprovou **78 testes**. O fluxo manual exercitou autenticação, CSRF, motivo,
identidade explícita, janela da tentativa, conflito de reenvio e trilha de
auditoria. A falha facial original foi preservada. Matrícula ausente e limite
diário atingido foram negados pelo mesmo motor. AcademIA e simulador trocaram
mensagens HTTP reais e confirmaram uma única passagem após reenvio.

A suíte de frontend aprovou **133 testes**, com a opção exibida após falha
facial e o envio do motivo e da confirmação pelo atendente. TypeScript,
ESLint, build, Ruff, mypy e DOC também passaram. A migration 0023 foi aplicada
com os registros existentes preservados e os **16 testes do iniciador**
passaram. [Contrato da confirmação manual](../arquitetura/confirmacao-manual.md)

## ACS-05 — Frequência e lotação

A partir de `backend/`, com o PostgreSQL de testes local e o ambiente privado:

```powershell
uv run --locked --env-file ../.env pytest -o addopts= tests/access tests/memberships tests/contracts tests/ai/test_generation.py::test_migration_roundtrip_and_metadata
uv run --locked mypy
```

A rodada com o Python 3.12 do backend e dotenv aprovou **79 testes**, incluindo
sequência fora de ordem, entrada repetida, saída sem entrada, paginação,
reconciliação idempotente, downgrade/upgrade com dados e confirmação concorrente
em conexões PostgreSQL separadas. O callback autenticado foi exercitado contra
um servidor HTTP real do simulador, incluindo entrada, replay e saída.
Os dois ensaios opcionais com CompreFace foram omitidos nessa rodada
após falharem por indisponibilidade da instância com Docker Desktop pausado.

Ruff, mypy e **16 testes do iniciador** passaram. Com a migration 0024 aplicada
ao banco local e os totais anteriores de cadastros e eventos preservados, o
iniciador respondeu no site, na API e na catraca fictícia e encerrou seus
serviços normalmente. [Contrato de frequência e lotação](../arquitetura/frequencia-lotacao.md)

## ACS-06 — Interface de frequência e lotação

Na pasta `backend/`, com o PostgreSQL local de teste:

```powershell
uv run --locked --env-file ../.env pytest -o addopts= tests/access tests/memberships tests/contracts tests/ai/test_generation.py::test_migration_roundtrip_and_metadata
$env:ACADEMIA_E2E_ACCESS = '1'
uv run --locked --env-file ../.env pytest -o addopts= -s tests/access/test_browser_access.py
Remove-Item Env:ACADEMIA_E2E_ACCESS
```

O cenário [ACS-06](../prompts/06-acesso/ACS-06.md "Interfaces de acesso, frequência e lotação") usa Edge (canal `msedge`), três sessões independentes,
API, PostgreSQL e simulador de catraca em HTTP. A referência e o resultado da
biometria são sintéticos. O administrador cria um plano e consulta a frequência;
o atendente matricula, solicita a autorização e consulta a passagem; o cliente
acompanha frequência e lotação na largura de 375 px. A lotação segue 0 → 1 → 0
após entrada e saída confirmadas, e repetir a entrada mantém uma única visita.
Uma tentativa de consulta alheia pelo cliente é recusada. Os dados usam a
transação do teste, com rollback ao final.

Foram executadas as oito jornadas da [regressão de navegador](aceitacao-mvp.md)
no Edge 158.0.4370.33, com revisão 0024 e rollback confirmado. Primeiro acesso
via Mailpit, onboarding, ficha manual, avaliação, publicação/adaptação e
recuperação de senha passaram. IA, embeddings e corpus usaram fixtures, sem
chamadas a provedores reais. O ensaio de acesso não valida reconhecimento
facial de pessoas pelo CompreFace.

Passaram 81 testes de backend e 137 de frontend. Dois ensaios reais do
CompreFace ficaram fora da rodada. O teste Edge foi executado separadamente,
com um cenário aprovado. Ruff, mypy, ESLint, TypeScript e build passaram.
Os 16 testes do iniciador e o ciclo completo de abertura/encerramento passaram
com o banco local na revisão 0024.

## DSH-01 — Painel administrativo

Backend, a partir de `backend/`, com PostgreSQL de teste:

```powershell
uv run --locked --env-file ../.env pytest -o addopts= tests/dashboard tests/access tests/memberships tests/contracts
uv run --locked mypy
```

Passaram 83 testes de backend. A API foi conferida com indicadores zerados,
contas de perfis distintos, matrículas vigentes/futuras/encerradas, limites de
data no fuso de São Paulo e um erro real de consulta no PostgreSQL. Uma falha
isolada preservou os outros resultados e o JSON agregado. Dois casos opcionais
do CompreFace ficaram fora dessa rodada. A jornada opt-in do Edge foi executada
separadamente com o mesmo comando do ACS-06.

No Edge, o painel apresentou a matrícula vigente, uma visita na semana e
lotação 0 → 1 → 0 após os retornos da catraca fictícia. A interface foi conferida
em largura de 375 px. O reconhecimento usou uma referência sintética.

Na pasta `frontend/`, a execução `node node_modules/vitest/vitest.mjs run --maxWorkers=1`
aprovou 143 testes. A execução concorrente anterior registrou uma falha
intermitente em uma asserção de foco do histórico de treinos, aprovada na
rodada serial. Lint, Ruff, mypy, TypeScript e build passaram.
O iniciador passou nos 16 testes e no ciclo local de abertura e encerramento.
[Contrato do painel](../arquitetura/painel-administrativo.md)

## MEM-00 — Pagamentos manuais

No `backend/`, com o PostgreSQL local de teste:

```powershell
uv run --locked --env-file ../.env pytest -o addopts= tests/billing tests/access tests/memberships tests/dashboard tests/contracts tests/ai/test_generation.py::test_migration_roundtrip_and_metadata
uv run --locked mypy
```

Passaram 95 testes de backend. A bateria incluiu valor em string decimal, CSRF,
permissões, isolamento por cliente, duplicidade de referência, reenvio idempotente,
correção com rollback, anulação, auditoria e upgrade/downgrade. A regressão de
matrícula cobriu o banco na revisão 0024 sem pagamentos e a 0025 com pagamentos
pendentes ou recusados. A regressão de acesso verificou pagamento confirmado
sem matrícula. Dois ensaios opcionais do CompreFace ficaram fora da rodada.

Na pasta `frontend/`, `node node_modules/vitest/vitest.mjs run --maxWorkers=1`
aprovou 148 testes. A asserção de foco intermitente da regressão de treinos passou
a aguardar o efeito do React. Lint, Ruff, mypy, TypeScript e build passaram.

A jornada do ACS-06 foi executada separadamente no Edge. O administrador
registrou, corrigiu e anulou um pagamento sintético após o fluxo de matrícula e
catraca fictícia. A transação de teste foi revertida. A migration 0025 foi aplicada ao
banco local com os totais anteriores preservados. O iniciador passou nos 16 testes
e no ciclo completo de abertura e encerramento.
[Contrato do registro manual](../arquitetura/pagamentos-manuais.md)

## FIN-01 — Cobranças e consulta financeira

No `backend/`, com PostgreSQL local de teste:

```powershell
uv run --locked --env-file ../.env pytest -o addopts= tests/billing tests/access tests/memberships tests/dashboard tests/contracts tests/ai/test_generation.py::test_migration_roundtrip_and_metadata
uv run --locked mypy
```

Passaram 98 testes de backend. Os cenários cobriram vínculo à matrícula do mesmo
cliente, valores e datas inválidos, CSRF e papéis, consulta própria, revisões,
cancelamento e reabertura, saldo parcial, quitação, anulação e correção de
pagamento. Tentativas pendentes ou recusadas e confirmações sem data ficaram
fora do saldo. A regressão de matrícula passou com cobrança vencida presente.
O downgrade/upgrade preservou pagamentos anteriores. Dois ensaios opcionais
do CompreFace ficaram fora dessa rodada.

Na pasta `frontend/`, `node node_modules/vitest/vitest.mjs run --maxWorkers=1`
aprovou 153 testes. Ruff, mypy, ESLint, TypeScript e build passaram. A jornada
do ACS-06, executada separadamente no Edge, mostrou uma cobrança em aberto no
celular do cliente e sua quitação após um pagamento manual vinculado pelo
administrador. A transação de teste foi revertida.

A migração 0026 foi aplicada ao banco local e os totais anteriores foram
preservados. O iniciador passou nos 16 testes e no ciclo real de abertura e
encerramento. [Contrato de cobranças](../arquitetura/cobrancas.md)

## Revisão local e financeiro simulado — 2026-11-24

A regressão no PostgreSQL `academia_test` usou a configuração padrão
de desenvolvimento, apenas a URL do banco de testes e as integrações
externas opcionais desativadas. A partir de `backend/`:

```powershell
python -m pytest -o addopts='' tests/ai tests/knowledge tests/contracts/turnstile tests/access/test_authorization.py tests/billing
```

405 testes passaram e 9 foram pulados. O banco de teste voltou ao estado
inicial. Os novos casos validam 410 para primeira passagem expirada e o
uso de `top_k` e do limiar de similaridade do perfil de IA pela busca real
com Qdrant local e vetores sintéticos. Ruff e mypy passaram.

Vitest passou 10 testes das telas financeiras. ESLint dos arquivos
alterados, TypeScript, build local e os 16 testes do iniciador passaram.
O iniciador preserva a configuração e os comandos existentes. A rodada
não repetiu jornadas no navegador, LLM real ou CompreFace real.

O verificador documental agora valida seções Markdown e detectou
uma âncora ausente no cenário sintético. SPEC, rastreabilidade e
documentos do repositório passaram nas verificações.

## FIN-02 — Compra simulada de plano

Backend em `backend/`, com PostgreSQL `academia_test` e integrações opcionais
desativadas:

```powershell
python -m pytest -o addopts='' tests/billing tests/memberships tests/access/test_authorization.py tests/database
```

47 testes passaram. A API cobre autenticação, CSRF, catálogo de planos ativos
com preço, os três resultados, reenvio idempotente, separação entre clientes,
preço e nome históricos, auditoria e matrícula independente. A revisão 0027
foi revertida e reaplicada sem recibos no banco de teste. A constraint rejeita
confirmação preenchida em um lançamento pendente. O banco de teste foi revertido.

Em `frontend/`, `node node_modules/vitest/vitest.mjs run --maxWorkers=1`
teve 155 testes aprovados. Rodada final de checkout, planos e cobranças
teve 11 testes aprovados. ESLint, TypeScript, build local, Ruff e verificação
de tipos Python passaram. A rodada usou o frontend de teste e a API de
integração com PostgreSQL. O iniciador passou nos seus 16 testes.

O backup privado do `academia_dev` em formato custom foi conferido com
`pg_restore --list` antes da aplicação da 0027. Os totais de planos,
matrículas, pagamentos e cobranças permaneceram iguais. A verificação de
versão do iniciador foi executada no banco atualizado. O dump permanece em
`backend/data/backups/`, fora do Git. O contrato está em
[Compra simulada](../arquitetura/compra-simulada.md).

## FIN-03 — Indicadores financeiros simulados

No `backend/`, com o PostgreSQL `academia_test` e dados sintéticos:

```powershell
python -m pytest -o addopts='' tests/dashboard tests/billing tests/access/test_attendance.py
```

25 testes passaram. Os cenários incluem centavos, calendário de São Paulo,
pagamento corrigido, cobrança cancelada, pagamento acima do saldo, reenvio
idempotente, simulação recusada ou pendente, falha parcial e permissão.
OpenAPI, Ruff e mypy foram verificados. O banco de teste foi revertido.

Em `frontend/`, `node node_modules/vitest/vitest.mjs run --maxWorkers=1`
aprovou 155 testes. ESLint, TypeScript e build passaram. No Edge isolado, o
build local com respostas sintéticas mostrou os três períodos e os valores
em viewport de 390 px sem rolagem horizontal no painel. A tela também aceita
respostas do painel anteriores à inclusão do indicador financeiro.

Os 16 testes do iniciador passaram. Comandos, serviços, configuração e
migrations de inicialização continuam compatíveis. Veja as
[regras dos agregados](../arquitetura/painel-administrativo.md#financeiro-simulado).

## INF-01 — Pré-requisitos e build local

Verificação em Windows em 2026-11-25. Python 3.12.14 com Tk 8.6, uv 0.13.7,
Node 24.22.3, npm 11.6.2, PostgreSQL 17.11 e Mailpit 1.32.0.

- Em `backend/`, `uv sync --locked --offline --check` verificou o ambiente
  existente sem alterações. Ruff, formato e mypy passaram. A suíte
  `python -m pytest tests/contracts -q` aprovou 18 casos, com seis de
  integração fora da seleção padrão.
- Em uma cópia temporária de `frontend/`, `npm ci --offline --no-audit --no-fund`
  instalou 246 pacotes a partir de `package-lock.json` e do cache local.
  `npm run lint` e `npm run build` passaram, incluindo TypeScript.
  `npm test -- --maxWorkers=1` aprovou 155 testes. A primeira cópia não
  incluía os dois arquivos de contrato de onboarding lidos em `docs/`.
  A rodada aprovada preservou esses caminhos relativos.
- Uvicorn foi iniciado pelo ambiente do lockfile em porta temporária de
  loopback. `GET /health` e `GET /openapi.json` responderam 200.
  Com o PostgreSQL local configurado, `GET /api/v1/admin/dashboard`
  respondeu 401 sem sessão. A revisão `0027` em `academia_dev` foi
  conferida por leitura. Os processos da verificação foram encerrados.
- Os 16 testes do iniciador passaram. Seus executáveis e caminhos
  configurados foram conferidos. Os exemplos versionados mantêm campos
  sensíveis vazios, e o Git ignora dez caminhos representativos de
  credenciais, dados e artefatos. Os lockfiles permaneceram iguais.

O [guia de instalação](../instalacao/instalacao-local.md) separa as
migrations, a carga sintética e o preparo do corpus.

## INF-02 — Comunicação e prontidão dos serviços locais

Verificação no Windows em 2026-11-25. O teste acionou os métodos de abertura e
encerramento usados pelo painel de dois cliques com as configurações locais.
O site, o proxy `/api/health`, a API direta, o OpenAPI, o Mailpit e o
`/health` da catraca responderam HTTP 200. A revisão de `academia_dev` foi
conferida por leitura e permaneceu em `0027`. O teste verificou as portas
após o encerramento. Em uma segunda execução, o iniciador preservou o
processo do PostgreSQL aberto antes dele. O processo de teste foi então
encerrado pela rotina que o iniciou.

Em `backend/`, com a configuração local de teste, PostgreSQL
`academia_test` e Mailpit em loopback com uma caixa temporária. Carregue
os valores de `.env.example` e sobreponha apenas
`ACADEMIA_TEST_DATABASE_URL` a partir do `.env` privado:

```powershell
$env:ACADEMIA_TEST_MAILPIT = '1'
.venv/Scripts/python.exe -m pytest -o addopts='' tests/contracts tests/knowledge/test_vector.py tests/notifications/test_smtp.py tests/access/test_authorization.py::test_live_authorization_and_confirmed_passage
```

Foram aprovados 59 testes. A execução usou o Python do ambiente do lockfile,
passou apenas a URL privada do banco de teste e desabilitou integrações
opcionais externas. O Mailpit recebeu uma única cópia do e-mail sintético
apesar do reenvio. A API enviou comandos à catraca e recebeu a confirmação de
passagem por HTTP com registros sintéticos em PostgreSQL. Os testes do Qdrant
verificaram a persistência após reabertura e a liberação do diretório temporário
no encerramento do FastAPI. O rollback de `academia_test` foi conferido.

Na raiz, os 16 testes do iniciador passaram:

```powershell
backend/.venv/Scripts/python.exe -m pytest -c backend/pyproject.toml tests/test_iniciador_local.py -o addopts=''
```

O ensaio cobre os processos e a comunicação em loopback. A janela do painel,
o reconhecimento facial pelo CompreFace e a qualidade do corpus ficam fora
desta rodada. Veja o [guia de prontidão](../instalacao/instalacao-local.md#comunicação-e-prontidão-local).

## INF-03 — Segurança e persistência locais

No Windows em 2026-11-25, foram feitos dois ciclos pelos mesmos métodos de
inicialização e encerramento do painel. Durante a execução, `netstat -ano`
confirmou todas as seis portas nativas somente em `127.0.0.1`. API, proxy,
Mailpit e catraca responderam HTTP 200. A revisão `0027` e as referências de
matrícula consultadas em `academia_dev` coincidiram nos dois ciclos. O
conteúdo das caixas SQLite do Mailpit e da catraca e os metadados do Qdrant
permaneceram iguais. As portas ficaram livres ao encerrar.

Uma sondagem de PostgreSQL para uma porta de loopback sem servidor, com
credenciais sintéticas, saiu com código 1 e diagnóstico sem senha, URL ou
traceback. A inspeção do Compose privado do CompreFace confirmou uma única
porta publicada em loopback e volume dedicado. O CompreFace ficou desligado
nesta rodada. As ACLs foram inspecionadas em seis caminhos privados ativos,
sem permissões de concessão para Todos, Usuários ou Usuários Autenticados.
Nove caminhos privados representativos foram verificados com `git check-ignore`.
`netsh advfirewall show allprofiles state` e `firewallpolicy` confirmaram os
três perfis ligados e entrada bloqueada por padrão, sem alterar regras.

Na raiz:

```powershell
backend/.venv/Scripts/python.exe -m pytest -c backend/pyproject.toml tests/test_iniciador_local.py -o addopts=''
```

**20 testes passaram**, incluindo rejeição de escuta ampla, proteção do
ambiente do processo e diagnóstico sem dados do driver. Ruff, formato e
mypy passaram nos dois arquivos Python afetados.

Em `backend/`:

```powershell
.venv/Scripts/python.exe -m pytest -o addopts='' tests/contracts tests/knowledge/test_vector.py
```

**56 testes passaram**, incluindo persistência de dados sintéticos após
reabertura do Qdrant e reinício do simulador. Nenhum backup de dados reais foi
restaurado. O ensaio real verificou reinicialização com o mesmo armazenamento.
[Procedimentos de segurança e persistência](../instalacao/instalacao-local.md#segurança-e-persistência-locais).

## INF-04 — Instalação local e teste integrado

### Comandos

Use uma cópia dos fontes, um cluster PostgreSQL criado com `initdb` em
diretório próprio, um `academia_test` vazio e um Mailpit com caixa isolada.
As credenciais desse ambiente são sintéticas. Siga o
[guia de instalação limpa](../instalacao/instalacao-local.md#verificação-em-uma-instalação-limpa).
Use os executáveis locais de PostgreSQL, Mailpit, Python, Node e Edge.

Em `frontend/`, rode `npm ci`, `npm run lint`, `npm run build` e
`npm test -- --maxWorkers=1`. Em `backend/`:

```powershell
uv sync --locked
uv run --locked --env-file ../.env alembic -c ../database/alembic.ini upgrade head
uv run --locked --env-file ../.env alembic -c ../database/alembic.ini current
uv run --locked --env-file ../.env alembic -c ../database/alembic.ini upgrade head
```

Faça o bootstrap e a carga de catálogo conforme o guia, depois encerre o
iniciador e rode o Mailpit de teste junto ao PostgreSQL. Em `backend/`:

```powershell
$env:ACADEMIA_E2E = '1'
uv run --locked --env-file ../.env python -m tests.acceptance --output ./data/e2e/inf04-N
$env:ACADEMIA_TEST_MAILPIT = '1'
$env:ACADEMIA_E2E_ACCESS = '1'
$infraSuites = @(
  'tests/contracts', 'tests/billing', 'tests/dashboard', 'tests/knowledge/test_vector.py',
  'tests/access/test_authorization.py::test_live_authorization_and_confirmed_passage',
  'tests/training/test_catalog.py::test_client_reads_and_exports_without_waiting_for_review',
  'tests/training/test_catalog.py::test_publication_pending_review_and_rejection_replacement',
  'tests/ai/test_chat_integration.py::test_chat_citations_isolation_inert_output_and_replay',
  'tests/acceptance/test_reporting.py', 'tests/notifications/test_smtp.py',
  'tests/access/test_browser_access.py'
)
uv run --locked --env-file ../.env pytest -o addopts='' @infraSuites
```

Use um diretório novo por rodada. Node 24 precisa estar no PATH. Para as
opções de navegador, banco e relatórios, veja a
[aceitação do MVP](aceitacao-mvp.md#instalação-e-execução).
O [procedimento de backup e restauração](../instalacao/instalacao-local.md#backup-e-restauração)
cobre PostgreSQL, o diretório Qdrant e os arquivos locais.

### Evidência de execução

Em 2026-11-25, uma cópia isolada dos fontes atuais foi instalada no Windows,
sem copiar bancos, configurações privadas ou ambientes da instalação diária.
`uv sync --locked --offline` criou o ambiente Python 3.12.14. Node 24.22.3
e npm 11.6.2 instalaram 246 pacotes com `npm ci --offline`. A primeira
tentativa do npm usou o cache padrão. A segunda usou o cache já preparado
para o projeto. Os lockfiles permaneceram iguais. ESLint, build com
TypeScript e **155 testes de frontend** passaram na cópia.

O PostgreSQL 17.11 foi inicializado com `initdb`, autenticação SCRAM e porta
própria em loopback. A primeira aplicação das migrations chegou à revisão
`0027`. Reaplicar `upgrade head` preservou a revisão, 43 tabelas e 77
chaves estrangeiras. Após bootstrap e carga sintética, dois ciclos do
iniciador validaram API, proxy, login administrativo, catraca fictícia e
persistência da conta e do catálogo. Ao encerrar, as portas do ensaio
ficaram livres. O ensaio acionou os mesmos métodos do painel.

O dump custom do `academia_dev` da cópia foi conferido com `pg_restore
--list`, restaurado em um terceiro banco e comparado por revisão,
estruturas e identificadores do administrador e dos equipamentos.
Um ensaio separado copiou e restaurou um Qdrant sintético, corpus e arquivo
privado em outro diretório. Reabertura, vetor, referência e conteúdo dos
arquivos foram conferidos.

- **Oito jornadas do MVP** passaram no Edge 158.0.4370.33, incluindo
  consulta e chat antes do parecer, avaliação posterior e isolamento.
  O runner confirmou rollback de `academia_test`.
- **94 testes** de contrato, integração e regressão passaram na primeira
  rodada. O teste de acesso no Edge falhou porque o link da compra existia
  no menu e na tela de cobranças. Após limitar a seleção ao menu, **a
  jornada adicional passou** e o rollback foi reconfirmado. A jornada
  verifica passagem simulada, lotação, recibo persistente, indicação do
  valor fictício e identificação do financeiro simulado no painel.

Os arquivos privados do ensaio ficaram fora do repositório. A rodada usou
LLM, corpus e reconhecimento facial sintéticos, com PostgreSQL, Qdrant,
Mailpit, catraca fictícia e navegador reais. O [INF-04](../prompts/09-infraestrutura/INF-04.md "Instalação local e teste integrado") verifica a integração
local, sem substituir as evidências de AI-06 e GATE-08.

## VAL-01 — Conferência documental e do modelo

Em 2026-11-25, a [matriz de rastreabilidade](../arquitetura/rastreabilidade.md)
reuniu evidências para os 38 RF, 39 RN, 20 RNF e 15 MRF, incluindo as
condições, recortes de validação e pendências. O PG-02 foi conferido com as
evidências de [UX-09](../prompts/11-experiencia-interface/UX-09.md "Aceitação visual, acessibilidade e regressão integrada"), INF-04 e dos módulos complementares. [AUL-02](../prompts/07-complementares/AUL-02.md "Reserva e capacidade de aulas opcionais") está
dispensado da entrega local. GATE-07 continua aplicável à eventual expansão.

- O verificador documental confirma o hash do MER original, os links e as
  dependências. O JSON lógico registra 44 tabelas, 361 colunas e 76 relações
  declaradas. O PostgreSQL da instalação isolada de INF-04 retornou a revisão
  0027, 43 tabelas, 357 colunas e 77 constraints de chave estrangeira no
  schema `academia`. A conferência leu o catálogo do PostgreSQL.
- Em `academia_test` isolado, Alembic fez a ida e volta 0027 → 0013 → 0027.
  `compare_metadata` retornou lista vazia antes e depois da ida e volta.
  O schema de teste foi revertido.
- O teste `test_checkout_schema_roundtrip_with_no_simulations` passou.
  `test_migration_roundtrip_and_metadata` falhou na asserção final
  do número da revisão. Ele atualiza a `head` e espera literalmente 0026,
  enquanto a revisão vigente é 0027. A falha foi reproduzida e permanece
  registrada para correção no escopo de testes de [VAL-02](../prompts/10-validacao-final/VAL-02.md "Aceitação e regressão dos módulos finais").

Verificação documental na raiz:

```powershell
python scripts/verificar_documentacao.py
python scripts/gerar_spec.py --check
git diff --check
```

Reprodução da conferência de testes a partir de `backend/`, com PostgreSQL
e `academia_test` isolados:

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' tests/ai/test_generation.py::test_migration_roundtrip_and_metadata tests/billing/test_checkout.py::test_checkout_schema_roundtrip_with_no_simulations
```

O iniciador teve a compatibilidade conferida pelas evidências de INF-04.
A revisão é documental e usa as rodadas existentes para UX, IA e CompreFace.

## Revisão dos fluxos após VAL-01

O relato manual identificou etapas intermediárias nos menus, falta de retorno
visível ao selecionar a foto e idade disponível apenas depois de concluir o
onboarding. A triagem anterior tratava de forma genérica a resposta `Não sei`.
O ensaio inicial do CompreFace registrou HTTP 503 durante a inicialização da
instância. Com a instância pronta, o ensaio de referência e reconhecimento com
imagens sintéticas passou.

| Fluxo | Critérios | Evidência local |
|---|---|---|
| Navegação e perfil | CA-05.5, RN-04 e RN-05 | Testes de sessão e de perfil. No Edge, E2E-08 verifica papéis acumulados, menu no celular, teclado, voltar, recarga e persistência do mesmo endereço nas duas áreas. PostgreSQL verifica edição e isolamento do titular. |
| Referência facial | CA-22.2 e CA-22.5, RF-36, RN-10 | Testes `test_facial_reference.py` e `test_identification.py` com CompreFace real em coleção de teste e cenários controlados de falha. Verificam cadastro, substituição, reconhecimento, acesso privado à miniatura e descarte da anterior. Referências antigas sem miniatura mostram iniciais até o próximo cadastro. |
| Matrícula, compra e frequência | CA-22.5, RF-23, RF-31, RN-08, RN-09, RN-35 e RN-36 | PostgreSQL, contrato REST e jornada Edge com reconhecimento controlado e simulador HTTP. A compra é consultada pelo atendente, e a matrícula também é registrada sem pagamento. A passagem confirmada muda a frequência. |
| Onboarding e triagem | CA-13.5, RF-15, RF-19, MRF03, MRF08, MRF14 | Testes de rascunho, versão concluída e convite, E2E-01 e suíte determinística de triagem. A idade deriva do cadastro durante o preenchimento e fica congelada no histórico concluído. A medicação desconhecida isolada pode seguir para análise. Pendências essenciais e casos graves continuam tratados. E2E-03 e E2E-07 cobrem bloqueios e indisponibilidade com IA controlada. |
| Schema e iniciador | RN-32 e RN-33 | Ida e volta 0029 → 0027 → 0029 com contas e referência sintéticas, sem divergência de metadados. O banco local recebeu backup antes de migrar de 0027 para 0029. O ciclo real do iniciador conferiu site, proxy, OpenAPI e encerramento. |

As oito jornadas do MVP passaram no Edge com rollback confirmado. O build,
o lint e a checagem de tipos do frontend passaram, assim como os 20 testes do
iniciador. A avaliação determinística da IA passou com 133 testes, incluindo
a recuperação vetorial com pesos E5 locais. A avaliação usou cenários sintéticos
e não executou chamadas a LLM real. O aceite de VAL-02 depende de execução própria
e inclui revisar a asserção legada de migration que ainda espera a revisão 0026.

## Revisão 10 — Ida e volta das migrations

O [prompt 10](../prompts/testes-e-correcoes/10-revisao-alembic.md) corrige a falha
reproduzida em PostgreSQL de teste. A asserção antiga comparava `0029` com
`0026`. O teste agora obtém o head único do grafo do Alembic, confirma o
downgrade para `0013` e verifica revisão e metadados do schema `academia`
antes e depois da ida e volta.

A partir de `backend/`, usando o Python do ambiente provisionado e
`ACADEMIA_TEST_DATABASE_URL` apontando para PostgreSQL descartável:

```powershell
& ./.venv/Scripts/python.exe -m pytest -o addopts='' --tb=short tests/ai/test_generation.py::test_migration_roundtrip_and_metadata
& ./.venv/Scripts/python.exe -m pytest -o addopts='' --tb=short -m database
```

Passaram o teste focal e os 20 testes de migrations. O rollback foi confirmado
após as duas execuções. Ruff e a verificação de formatação do arquivo passaram.

## Revisão 11 — Matrícula sem módulo financeiro

O [prompt 11](../prompts/testes-e-correcoes/11-matricula-sem-financeiro.md) corrige a
fixture que montava `0024` e recebia HTTP 500 no login. Os três cenários agora
montam o head vigente. Somente na variante sem financeiro, a transação de
teste remove `pagamento`, `cobranca_revisao` e `cobranca` com `RESTRICT` e
confere sua ausência. As variantes pendente e recusado usam as tabelas reais
do PostgreSQL de teste.

A partir de `backend/`, usando o Python do ambiente provisionado e a URL de
PostgreSQL descartável em `ACADEMIA_TEST_DATABASE_URL`:

```powershell
& ./.venv/Scripts/python.exe -m pytest -o addopts='' --tb=short tests/memberships/test_memberships.py
& ./.venv/Scripts/python.exe -m pytest -o addopts='' --tb=short tests/access/test_authorization.py tests/billing/test_checkout.py
```

Passaram 14 testes de matrícula, incluindo as três variantes, e 16 de acesso
e compra simulada. O grupo de acesso foi repetido com
`ACADEMIA_AUTH_ALLOW_LOCAL_HTTP=true` apenas no processo de teste para o
simulador em loopback. O rollback foi confirmado em ambos os grupos. Ruff e
a verificação de formatação passaram. A aceitação integral segue em VAL-02.

## Revisão 12 — Segurança básica do site

O [cartão 12](../prompts/testes-e-correcoes/12-seguranca-basica.md) foi executado
em PostgreSQL isolado com contas sintéticas. Os cinco itens foram aprovados
no recorte da rodada. Consulte a [evidência da execução](revisao-seguranca-basica-20261127.md)
e o [checklist manual final](checklist-manual-final.md).

## Revisão 16 — Gestão de cota e reserva de LLM

Em `backend/`, usar o PostgreSQL de teste com `ACADEMIA_TEST_DATABASE_URL`:

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' --tb=short tests/ai/test_quota_routing.py tests/ai/test_execution.py tests/ai/test_execution_contracts.py tests/ai/test_groq.py tests/ai/test_gemini.py tests/ai/test_chat_contracts.py tests/ai/test_followup_unit.py tests/ai/test_generation.py tests/ai/test_generation_concurrency.py tests/ai/test_chat_concurrency.py tests/ai/test_persistence_projection.py tests/database
```

Em `frontend/`, executar `npm test -- src/features/ai-training/AITraining.test.tsx src/features/training-chat/TrainingChat.test.tsx` e `npm run typecheck`.
Os dublês verificam respostas 429 sem gastar cota. O [registro do
[cartão 16](../prompts/testes-e-correcoes/16-reserva-de-llm.md "16 — Gestão de cota e reserva de LLM")](revisao-cota-llm-20261205.md) inclui a repetição real dos casos
pendentes do [cartão 15](../prompts/testes-e-correcoes/15-testes-onboarding-e-ia.md "15 — Testes de onboarding, RAG e geração de fichas"). Qualificação de novo perfil segue o
[roteiro independente de AI-06](ai06-enxuto.md).

## Revisão 17 — Designação automática e perfil

O [cartão 17](../prompts/testes-e-correcoes/17-designacao-automatica-e-perfil.md)
passou com 65 testes de backend, incluindo PostgreSQL, Mailpit, autorização
e contratos REST. No frontend passaram 15 testes focais, tipos, lint e build.
Ruff e mypy passaram no backend.

No Edge, E2E-01 verificou o vínculo após o cadastro, a transferência pelo
instrutor, a perda de acesso do anterior, a publicação pelo novo responsável
e a consulta pelo cliente. E2E-08 verificou o perfil em 390 px, edição de
endereço pelo teclado e persistência após recarga e troca de área. As oito
jornadas foram executadas com IA controlada e rollback no banco de teste.

Use os comandos focais registrados no cartão. Para repetir E2E, siga o
[roteiro de aceitação](aceitacao-mvp.md) com PostgreSQL de teste e Mailpit.
Em `academia_dev`, a distribuição de manutenção criou três vínculos
pendentes e preservou dois vigentes. A mudança reutiliza o schema de
designação existente e é compatível com o iniciador local.

## Revisão 18 — Foto antes da matrícula

- **API e banco:** 57 testes aprovados em matrícula, referência, identificação,
  autorização, acesso manual e checkout. Testam ausência e pendência de foto,
  renovação, replay, preservação de histórico e independência financeira.
- **CompreFace local:** dois ensaios separados aprovados com fotos sintéticas,
  cadastro e troca de referência com matrícula após a confirmação, e
  reconhecimento com captura distinta. Foi reutilizada a coleção isolada
  de ACS-02, vazia antes de cada ensaio.
- **Interface:** 166 testes aprovados na suíte completa e uma jornada no Edge,
  com provedor facial controlado e catraca simulada. A jornada cobre envio,
  confirmação após recarga, matrícula e passagem.
- Ruff, mypy, lint, tipos e build passaram. O iniciador local manteve a
  compatibilidade e a verificação do banco local passou. Sem nova migration.

No ajuste do seletor, o Edge abriu apenas um seletor e exibiu a imagem sintética
decodificada antes do envio, em larguras de desktop e de 375 px. A jornada manteve
a confirmação após recarga e a matrícula. A suíte completa do frontend passou
com 166 testes, incluindo o encaminhamento da rota antiga de matrículas.

A regressão de retorno do seletor reproduziu a perda da ficha ao receber foco.
Após a correção, 16 testes de interface e a jornada no Edge passaram, incluindo
revalidação da sessão com a prévia aberta e saída ao receber sessão expirada.
Tipos, lint e build passaram.

## Revisão 19 — Pagamento de plano no atendimento

- **Backend:** 38 testes aprovados em cobrança, plano pago, pagamento manual,
  matrícula e painel, com PostgreSQL de teste. Cobrem autorização, CSRF, rejeição
  de dados inválidos, reenvio, auditoria, recibos legados e totais por período.
- **Frontend:** 166 testes aprovados na suíte completa. Tipos, lint e build passaram.
- **Edge:** jornada com atendente e cliente sintéticos passou. Matriculou com foto
  confirmada antes de qualquer pagamento, registrou o recebimento no atendimento,
  conferiu o comprovante em Minhas cobranças pelo endereço antigo e preservou
  frequência e acesso simulados.
- A tabela de pagamento já comporta autoria, data e nome do plano registrado.
  O iniciador continua compatível, pois a entrega usa os serviços e schema atuais.
  M06–M10, incluindo M07, continuam no checklist manual pré-VAL-02.

## Revisão da data de nascimento em cadastros antigos

Os testes de cadastro, onboarding e triagem passaram com uma data sintética
de 113 anos. A idade fica pendente na lista, o cadastro permanece disponível
para correção e o onboarding mantém o rascunho até a data ser corrigida.
A triagem recusa a idade legada em novas gerações antes de chamar o modelo.
Passaram 65 testes de backend e 4 de frontend. Os dois ensaios opt-in de
envio real ao Mailpit ficaram fora da rodada.

## Revisão de histórico de matrículas e frequência

O backend aprovou 41 testes de correção, renovação, autorização, acesso manual e
financeiro. O frontend aprovou 20 testes e build. A jornada no Edge confirmou
o estilo da ação de frequência e mostrou lotação inalterada com comando apenas
aceito, seguida de entrada e saída após retorno da catraca simulada. O ensaio
integrado confirmou que a correção mantém o original, valida sobreposição e
registra motivo e responsável. O iniciador não precisa de mudanças de ambiente.

## ACS-08 — Biometria catraca e lotação acadêmica

Em `backend/`, com o PostgreSQL de testes carregado pelo `.env` privado:

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' tests/access -k 'not real and not edge_access'
uv run --locked --env-file ../.env pytest -o addopts='' -s tests/access/test_browser_access.py::test_edge_access_journey
uv run --locked --env-file ../.env pytest -o addopts='' tests/access/test_local_turnstile.py::test_real_local_entry_links_synthetic_face_to_its_client
```

A jornada usa `ACADEMIA_E2E_ACCESS=1`, Edge e dados sintéticos, com simulador
externo desligado. O ensaio facial usa a coleção de reconhecimento dedicada
do ACS-02 ou [ACS-01](../prompts/06-acesso/ACS-01.md "Cadastro e substituição da referência biométrica"), previamente vazia, com `ACADEMIA_TEST_COMPREFACE=1`. O teste remove a referência sintética ao fim
do teste. Consulte [ACS-02](#acs-02--reconhecimento-facial-e-eventos) para
preparar as variáveis locais da coleção. Não use a coleção de desenvolvimento.

Em `frontend/`, rode os testes de componentes de biometria, lotação, frequência
e contingência, mais lint, tipos e build. Na raiz, rode
`backend/.venv/Scripts/python.exe -m pytest -c backend/pyproject.toml tests/test_iniciador_local.py -o addopts=''`.

A execução aprovou 50 testes de acesso, 14 testes de componentes e 21 testes do
iniciador. A jornada no Edge confirmou entrada, atualização da lotação, saída
anônima, recusa de nova entrada e leitura no painel. O ensaio adicional com
CompreFace real confirmou o vínculo da entrada ao cliente sintético cadastrado.
A passagem usa o esquema existente. O ciclo local de início e encerramento
validou health, OpenAPI e operação sem o simulador separado.

## Acesso por vigência da matrícula

A regressão reúne `tests/access tests/memberships tests/billing tests/dashboard
tests/contracts` no PostgreSQL de teste. A matrícula antiga com valor de
modalidade diferente permite entrada quando vigente. Matrícula vencida ou
futura continua inelegível. A criação e a edição de planos não pedem
modalidade. O histórico mostra a data do próximo ciclo no dia seguinte ao
término do período contratado.

Verifique a jornada no Edge e o reconhecimento real de [ACS-08](#acs-08--biometria-catraca-e-lotação-acadêmica)
separadamente. No frontend, execute os testes de matrícula, cobrança,
pagamento local, biometria e frequência. As colunas legadas foram preservadas
para compatibilidade, sem alteração de esquema ou recadastro.

## Foto própria do perfil

`tests/people/test_clients.py::test_custom_profile_photo_is_private_and_independent`
verifica sessão, CSRF, limites do arquivo, descarte de metadados, troca
persistida e isolamento entre contas. O ensaio usa diretório temporário e banco
de teste. O caso comprova que a referência facial ativa permanece intacta.

`frontend/tests/auth/session.test.tsx` verifica seleção, rejeição de formato e envio
do perfil de atendente. A jornada de [ACS-08](../prompts/06-acesso/ACS-08.md "Biometria catraca e lotação acadêmica") no Edge verifica também o novo avatar
após recarga e o acesso à catraca depois que o cliente troca sua foto própria.

## Revisão 20 — Perfil, recibos e saída da catraca

A regressão de sessão em `frontend/tests/auth/session.test.tsx` mantém a
validação pendente ao devolver o foco e verifica a remoção do rascunho após
uma resposta 401. As suites de checkout e biometria conferem os recibos do
titular e a ação de saída em uma seção própria.

Na jornada do [ACS-08](#acs-08--biometria-catraca-e-lotação-acadêmica), abra
o seletor pelo controle no Edge. O Playwright intercepta a escolha e reproduz
o retorno do foco com revalidação pendente e o retorno sem arquivo. A API
recebe JPEG para atendente e PNG para cliente. A regressão confirma a
exibição após recarga e a recusa de um JPEG inválido, com preservação da
imagem anterior. O ensaio usa PostgreSQL de teste, diretório temporário de
fotos próprias e um dublê de reconhecimento facial.
Em separado, o ensaio real do ACS-08 passou com uma referência sintética
na coleção dedicada do CompreFace.

A jornada confere ainda a exibição do endereço após recarga, cancelamento,
recibo sem UUID no cliente, espaçamento no desktop e no celular e saída
por teclado. Os contratos de API, o armazenamento e o iniciador são os
mesmos usados antes da correção.

## Gráficos do painel e frequência individual

Em `frontend/`, execute `npm test -- src/features/dashboard src/features/attendance`.
Confira a seleção do mês, ano e total com valores conhecidos, troca de dia no
gráfico horário, tratamento de indisponibilidade e exibição de um horário de
saída legado. Visitas da catraca acadêmica apresentam apenas o horário de
entrada na ficha individual.

Execute também os testes de `backend/tests/dashboard` e os testes de
frequência do [ACS-05](../prompts/06-acesso/ACS-05.md "Frequência e lotação consistentes") e ACS-06 em PostgreSQL de teste. A jornada
[ACS-08 no Edge](#acs-08--biometria-catraca-e-lotação-acadêmica) verifica
que as barras de dados reais do ensaio aparecem no espaço disponível em
375 e 1280 px e que o registro anônimo de saída segue reduzindo a lotação.

## VAL-02 — Aceitação e regressão final

A [rodada de aceitação final](val02-aceitacao-final.md) registra a revisão do
código, os comandos do ambiente de teste, os resultados e as pendências por
requisito. A execução usa uma cópia do projeto, serviços locais e dados sintéticos.
O ensaio de IA real e a conferência facial usam as respectivas configurações
privadas do ambiente de teste. O PostgreSQL de desenvolvimento permanece separado.

## Sessões de treino (TRN-05)

Em backend/, executar testes locais de validação e a integração com banco
dedicado, incluindo a ida e volta da migration, autenticação e CSRF,
repetição idempotente, concorrência e sobrevivência a expurgo.

    uv run --locked pytest tests/training/test_sessions.py
    uv run --locked --env-file ../.env pytest -o addopts= tests/training/test_sessions.py tests/training/test_catalog.py

No frontend, rodar a suíte Vitest, lint, tipos e build. O runner de
[aceitação](aceitacao-mvp.md) exercita as sessões no Edge em E2E-01 (ficha
manual, marcação, correção do instrutor, recarga e perda de autorização)
e E2E-04 (ficha de IA, escolha do dia, carga zero e marcação). PostgreSQL
e API são reais. A IA usa os dados sintéticos do runner, sem cota externa.

Resultados da implementação em 06/12/2026. A suíte BE passou com 507 testes
e base temporária explícita após a primeira execução encontrar restrição de
escrita no TEMP do Windows. Os 73 testes de treinos e catálogo passaram com
PostgreSQL, incluindo a migration 0032 e a retenção, e a regressão de IA
teve 35 testes aprovados, em reteste com temporários isolados. As 8 jornadas no Edge passaram, com verificação mobile,
PostgreSQL e backend reais, fixtures de IA e rollback do banco de teste.
No frontend, 173 testes passaram na primeira execução e o teste da tela de
avaliações que excedeu o tempo passou no reteste isolado. Lint, tipos e build
passaram. O Vite manteve o aviso de tamanho do pacote principal.

A migration 0032 foi aplicada explicitamente ao banco de desenvolvimento
após backup local verificado. As contagens de usuários, versões e itens
prescritos permaneceram iguais. A checagem de revisão do iniciador passou
com 0032, sem alterar seus comandos ou a configuração privada.

## Imagens do frontend e backend (INF-05)

A partir da raiz, com Docker Linux e BuildKit:

    docker build --platform linux/amd64 -f infra/docker/frontend.Dockerfile -t academia-frontend:inf05 .
    docker build --platform linux/amd64 -f infra/docker/backend.Dockerfile -t academia-backend:inf05 .
    python infra/docker/verificar_imagens.py --edge

Ensaio em Docker Engine 29.10.1 (Linux/amd64) no Docker Desktop em Windows.
Os builds finais usaram uma exportação dos arquivos do Git e dos arquivos
do [INF-05](../prompts/09-infraestrutura/INF-05.md "Imagens portáteis do frontend e backend") em diretório separado, sem .git, .env, dependências ou dados do host.
Imagem web: 90.1 MiB. Imagem API: 8.75 GiB segundo docker image inspect,
incluindo as dependências Linux transitivas do PyTorch fixadas em uv.lock.

- Nginx: recarga de rota profunda, revalidação do HTML, cache imutável de
  ativos e WebP do catálogo passaram. O primeiro teste flagrou tipo MIME
  herdado de ativo ausente. A correção foi retestada para 404 de ativos,
  413 local e 502 quando a API está ausente, todos com JSON.
- API: saúde e OpenAPI (incluindo [TRN-05](../prompts/04-treinos/TRN-05.md "Registrar exercícios realizados e consultar histórico")) pelo proxy, 404 autêntico, CPU
  do PyTorch e leitura dos insumos empacotados passaram. Banco PostgreSQL
  17 descartável permaneceu vazio na subida. Aplicaram-se explicitamente
  migrations até 0032, primeiro administrador e seed de demonstração.
  Sessão, cookies, origem incorreta e exigência de CSRF passaram.
- Microsoft Edge 158.0.4370.61, a 390 px: seletor de arquivo, cancelamento, seleção com
  revalidação pendente, envio PNG, recarga e exibição no catálogo. JPG
  inválido foi recusado com 422 e preservou a foto anterior.
- Lockfiles, ESLint, TypeScript, build de produção, documentação, SPEC
  e diff passaram. O iniciador nativo preserva seus caminhos e serviços
  e não foi afetado. A instalação integrada segue em [INF-06](../prompts/09-infraestrutura/INF-06.md "Orquestração local de todos os serviços com Compose") e [INF-07](../prompts/09-infraestrutura/INF-07.md "Aceite da instalação Docker em ambiente limpo").

[Configuração, imagens e limites](../../infra/docker/README.md).

## Integração do modo Docker Compose (INF-06)

Ensaio no Docker Desktop para Windows, Engine 29.10.1 e Compose v5.8.1,
com contêineres Linux/amd64. Use um arquivo privado de teste a partir de
.env.compose.example, com senhas e portas sintéticas exclusivas. Os testes
abaixo partem da raiz e exigem um projeto de teste vazio.

    docker compose -p academia-inf06-teste --env-file CAMINHO_ENV_TESTE --profile simulador config --quiet
    docker compose -p academia-inf06-teste --env-file CAMINHO_ENV_TESTE build frontend backend
    python infra/docker/verificar_compose.py --env-file CAMINHO_ENV_TESTE --edge --rag

- A configuração normal publicou somente a SPA em loopback. O arquivo
  adicional abriu Mailpit e CompreFace em loopback durante a preparação.
  Conferidos saúde, DNS interno, PostgreSQL 17 com papel sem privilégios
  administrativos, Mailpit e os cinco serviços do CompreFace 1.2.0.
- Migração até a revisão 0032, criação do primeiro administrador e carga
  do catálogo repetidas sem duplicação. Convite real capturado no Mailpit,
  primeiro login, autorização e armazenamento preservados na recriação.
- E5 fixado, download explícito e checagem integral dos hashes. Com a
  API parada, o preparo fez 24 ingestões em Qdrant; a repetição criou
  zero versões de documentos. A pergunta de teste recuperou evidência e
  respondeu com falha controlada por credencial ausente, sem chamada a LLM.
  A integração foi verificada em duas etapas no mesmo projeto de teste.
  O primeiro ensaio local esgotou a espera de oito segundos do cliente do
  teste no carregamento frio. A repetição aguardou o orçamento do teste,
  sem ajustar os limites da aplicação. Um segundo download do modelo
  apresentou demora no serviço externo. A confirmação funcional usou o
  volume já provisionado e verificado.
- Microsoft Edge 158.0.4370.61, a 390 px: seletor da página, cancelamento, volta ao foco
  durante revalidação, envio PNG, recarga, catálogo público e rejeição de
  JPG inválido sem perda da imagem anterior.
- CompreFace real com conta e chaves sintéticas distintas. Detecção
  rejeitou uma imagem sem rosto e a coleção de reconhecimento permaneceu
  disponível após recriar o banco e os serviços faciais. Os dois dumps
  sintéticos foram conferidos com pg_restore --list. O perfil legado subiu
  com armazenamento próprio e prontidão HTTP privada.
- Suite nativa de unidade e contrato: 511 testes passaram. Na rodada
  focada, passaram 41 testes e 1 ensaio de SMTP
  nativo ficou dispensado sem o Mailpit nativo. O SMTP em contêiner foi
  exercitado com convite real neste ensaio. Ruff, mypy, documentação,
  SPEC e diff passaram. O iniciador nativo ficou compatível sem alteração.

O aceite ponta a ponta no Docker Desktop, em projeto limpo, e a restauração
de backup em novos volumes pertencem ao INF-07. [Instalação Compose](../instalacao/instalacao-compose.md).

## Aceite do Compose em ambiente limpo (INF-07)

As [evidências da rodada](inf07-aceitacao-compose.md) registram os cenários
em Compose, o uso de dados sintéticos, a restauração e o progresso na VM.
A configuração do Playwright para o Compose roda no diretório frontend e
acessa a origem do projeto de teste.

    node node_modules/@playwright/test/cli.js test -c tests/e2e/playwright.compose.config.ts

As imagens de equipamentos também passaram no comando de upload do INF-05
com a origem do Compose. A restauração em outro projeto confirmou domínio,
fotos, índice vetorial, Mailpit e reconhecimento. O aceite foi concluído
no Docker Desktop. O [ensaio pós-VAL-03 em VM WSLc com AVX](inf07-aceitacao-compose.md#validação-posterior-em-vm-wslc-com-avx)
repetiu as jornadas e a recuperação com ponte local para o navegador.


## Verificação do contexto modular

Na raiz, com Python 3.10+:

```text
python scripts/verificar_documentacao.py
git diff --check
```

A auditoria é somente leitura. Verifica teto de 500 linhas no SPEC,
200 em AGENTS.md e 600 por sub-spec, uma entrada única por módulo,
links locais e a rastreabilidade já existente. O comando legado
`python scripts/gerar_spec.py --check` executa a mesma verificação.
A opção `--write` foi removida. Informações detalhadas permanecem nas fontes
vinculadas pelo [mapa](../../SPEC.md).

## Atalhos Windows no Docker Desktop

O [guia de dois cliques](../instalacao/iniciar-com-dois-cliques.md#uso-diário-no-docker-desktop)
descreve a seleção do ambiente. A partir da raiz, execute:

~~~powershell
backend/.venv/Scripts/python.exe -m pytest -c backend/pyproject.toml tests/test_iniciador_local.py tests/test_iniciador_compose.py -o addopts=''
~~~

Em 07/12/2026, passaram 28 testes no Windows, com CLI, navegador e respostas
HTTP controlados nos casos Compose. O ensaio real abriu o Docker Desktop
fechado e iniciou o projeto sintético restaurado do
[INF-07](inf07-aceitacao-compose.md#recuperação-em-volumes-novos) pelo mesmo
script PowerShell do atalho, com abertura do navegador desativada. Os serviços
atingiram prontidão e a porta publicada respondeu em `/api/health`.
`Encerrar AcademIA.cmd` parou o projeto. A verificação confirmou zero
contêineres em execução nesse projeto, os seis volumes preservados e os
demais contêineres no estado anterior. A rodada teve foco no ciclo dos atalhos.

## Instalação guiada do Compose no Windows

O [guia](../instalacao/instalacao-compose.md#instalação-guiada-no-windows) reúne
o preparo inicial e as opções. Após a mudança de 07/12/2026, a suíte dos
atalhos passou com 35 testes (inclui recusa de volume sem ambiente original,
retry com configuração preservada e falha de opção com login disponível).
A suíte unitária de identidade passou com 15 testes.

Em uma cópia limpa com volumes sintéticos, o script do instalador abriu a
interface HTTP após gerar o ambiente, construir as imagens, aplicar migrations
e criar o administrador. Um login REST confirmou o papel ADMINISTRADOR. O
catálogo foi consultado em PostgreSQL e continha 16 equipamentos e 30 exercícios.
O ensaio injetou uma credencial sintética no processo de teste e manteve o
navegador fechado. Em uma retomada, o comando opcional preparou 24 ingestões
reais com E5/Qdrant, sem chamada a LLM. Credenciais de serviços e a operação
biométrica continuam cobertas pelos ensaios próprios.

## Prompts citados

- [Motor de autorização de entrada (ACS-03)](../prompts/06-acesso/ACS-03.md)
- [Liberação manual auditada (ACS-04)](../prompts/06-acesso/ACS-04.md)
- [Schemas, prompts de execução da IA e orquestrador (AI-02)](../prompts/05-ia-rag/AI-02.md)
- [Agenda de aulas por ocorrências (AUL-01)](../prompts/07-complementares/AUL-01.md)
- [Dashboard administrativo base (DSH-01)](../prompts/07-complementares/DSH-01.md)
- [Cobranças e consulta financeira (FIN-01)](../prompts/08-financeiro/FIN-01.md)
- [Registro local de pagamento de plano (FIN-02)](../prompts/08-financeiro/FIN-02.md)
- [Indicadores financeiros (FIN-03)](../prompts/08-financeiro/FIN-03.md)
- [Pré-requisitos e build para instalação local (INF-01)](../prompts/09-infraestrutura/INF-01.md)
- [Comunicação e prontidão dos serviços locais (INF-02)](../prompts/09-infraestrutura/INF-02.md)
- [Segurança e persistência locais (INF-03)](../prompts/09-infraestrutura/INF-03.md)
- [Registro manual opcional de pagamento (MEM-00)](../prompts/06-acesso/MEM-00.md)
- [Planos e matrícula manual mínima (MEM-01)](../prompts/06-acesso/MEM-01.md)
- [Tokens visuais e componentes comuns acessíveis (UX-02)](../prompts/11-experiencia-interface/UX-02.md)
- [Navegação por perfil e telas de acesso (UX-03)](../prompts/11-experiencia-interface/UX-03.md)
- [Rastreabilidade e escopo final (VAL-01)](../prompts/10-validacao-final/VAL-01.md)
