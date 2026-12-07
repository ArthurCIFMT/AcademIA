# AGENTS.md

## Objetivo do projeto

Construir uma aplicação web acadêmica para centralizar operações de uma academia,
com cadastro de clientes e funcionários, onboarding, avaliações, fichas de treino,
controle de acesso, agenda, equipamentos, indicadores e geração assistida por IA.

## Natureza didática e limites do trabalho acadêmico

- O projeto é um trabalho acadêmico para aprender e demonstrar arquitetura,
  banco, APIs, testes e integração de IA. Não implementar exigências de produção
  comercial ou processos jurídicos que não façam parte dos requisitos solicitados.
- Não exigir aprovação médica profissional, atestado/laudo, certificado, assinatura
  de médico ou validação jurídica externa para implementar, testar, gerar ou exibir
  fichas no cenário didático. Esses documentos e fluxos ficam fora do MVP.
- Triagem é uma regra funcional da demonstração: dados sintéticos e casos rotulados,
  regras documentadas pelo responsável do projeto, casos graves bloqueados e dados
  insuficientes tratados explicitamente. Não criar fluxo de desbloqueio por laudo.
- Aprovação do corpus e revisão dos casos significam seleção técnica pelo responsável
  do projeto/curador autorizado; não exigem comitê, médico ou auditor jurídico externo.
  Manter fontes e metadados bibliográficos existentes.
- O parecer do instrutor da academia é funcionalidade do sistema e permanece
  posterior à publicação; não equivale à aprovação médica e não bloqueia consulta/chat.
- Preservar autenticação, autorização, isolamento entre clientes, dados de teste
  sintéticos, integridade, evidências RAG e os bloqueios funcionais já solicitados.
  Simplificar a burocracia não autoriza retirar esses critérios ou inventar evidências.
- Escopo jurídico/comercial adicional só entra por solicitação explícita posterior;
  não transformar essa ausência em gate para o trabalho acadêmico.

## Estágio atual

O MVP acadêmico está concluído, com TST-01 aprovado, PG-01 fechado e UX-09
concluído. VAL-02 aprovou a instalação nativa. UX-10 entregou a arte de fundo
sem pessoas e as imagens dos equipamentos de demonstração. TRN-05 entregou
as sessões de treino. INF-05 empacotou a SPA e a API, INF-06 integrou
os serviços, e INF-07 aprovou a instalação em Docker Desktop no Windows.
VAL-03 concluiu a documentação e publicou o
[roteiro do teste manual final](docs/demonstracao/roteiro-final.md).
O ensaio em outra máquina ou VM com AVX por hardware ficou pendente
para uma rodada posterior. Correções e evidências posteriores devem ser
registradas no escopo da entrega correspondente.
O manifesto em
`docs/prompts/README.md` registra o estado das entregas. Antes de implementar ou
alterar um módulo, consulte a visão geral/invariantes de `SPEC.md` e os capítulos
e fontes do escopo afetado. Não invente
requisitos para preencher lacunas: registre a dúvida ou a decisão necessária.

## Fontes de verdade

- `SPEC.md`: especificação completa e portátil, com visão geral, requisitos,
  contratos, dados, decisões, estágio e roteiro por prompts. É gerada de fontes
  especializadas versionadas; os capítulos incorporados preservam seus conteúdos.
- `docs/requisitos/`: requisitos funcionais, macrorequisitos e regras de negócio.
- `docs/arquitetura/`: modelo de dados e decisões arquiteturais.
- `docs/prompts/`: prompt mestre, prompts operacionais e ordem de execução.
- `docs/testes/`: estratégia, comandos reais e evidências de verificação.
- Este arquivo: regras permanentes para agentes que trabalham no repositório.

Quando houver conflito, o prompt operacional define o escopo da tarefa, mas não
pode contrariar requisitos aprovados, decisões arquiteturais ou este arquivo.

## Estrutura planejada

- `frontend/`: SPA React com TypeScript e Vite.
- `backend/`: API Python modular, regras de negócio e integrações.
- `database/`: migrations, seeds controlados e scripts de apoio.
- `docs/`: requisitos, arquitetura, decisões e prompts.
- `tests/`: testes que não pertençam diretamente a um módulo.

Não crie todos os diretórios antecipadamente. Cada prompt cria apenas a estrutura
necessária para sua entrega.

## Decisões arquiteturais vigentes

- Adotar monólito modular; não iniciar com microserviços.
- Usar React, TypeScript e Vite no frontend.
- Academia única, sem multitenancy no MVP.
- Backend Python 3.12 com FastAPI/Pydantic 2, SQLAlchemy 2.x/Alembic e psycopg 3;
  uv, Ruff, mypy e pytest/HTTPX. ADRs aceitos em docs/arquitetura/decisoes/.
- Autenticação integrada por sessão opaca/Argon2id, sem Keycloak no MVP; estados
  de conta e perfis independentes conforme ADR-002.
- Node 24 LTS/npm no frontend; versões exatas ficam registradas nos lockfiles.
- Usar PostgreSQL para dados relacionais.
- Expor contratos externos por REST, JSON e OpenAPI.
- Representar uma identidade por `USUARIO`, com papéis acumuláveis: cliente,
  administrador, atendente e instrutor.
- Manter perfis específicos de cliente e funcionário vinculados ao usuário.
- Preservar o histórico da designação de clientes a instrutores.
- Treino validado tecnicamente pode ser publicado e consultado pelo cliente sem
  aceite prévio do instrutor. Chat e parecer profissional são independentes.
- O instrutor designado pode aceitar, rejeitar ou modificar o treino posteriormente;
  cada parecer identifica a versão avaliada, o responsável e a data.
- A ficha rejeitada continua consultável. Quando uma ficha posterior também é
  rejeitada, excluir o conteúdo da rejeitada anterior e manter a nova; preservar
  metadados de auditoria e registros de treinos já executados (RF-35).
- O atendente autorizado pode matricular e renovar o cliente sem pagamento
  confirmado. O plano define a duração em dias e a data do próximo ciclo é o dia
  posterior ao término inclusivo da matrícula. A vigência habilita o acesso à
  academia, com os limites de entrada. O registro de pagamento permanece manual.
- Reconhecimento facial usa CompreFace. Na **Biometria catraca**, a entrada
  acadêmica se vincula ao cliente reconhecido, a saída é anônima e há uma janela
  de 12 horas por cliente. A API fictícia externa fica disponível para ensaios legados.
- Qdrant local persistente por qdrant-client (um processo, sem servidor separado);
  banco vetorial especializado separado do PostgreSQL. Embeddings locais E5-small
  multilíngue, 384 dimensões, prefixos query:/passage: e cosseno; ADR-004.
- Equipamentos entram no MVP: administrador mantém disponibilidade e cada variação
  de exercício declara recursos obrigatórios/alternativos ou dispensa explícita.
  A IA só seleciona exercícios viáveis e o backend revalida antes de publicar.
- Reter no máximo 15 versões publicadas completas por cliente, incluindo a vigente;
  excluir conteúdo excedente das mais antigas, mantendo auditoria e snapshots de
  treinos executados. Aplicar também a regra específica de rejeitadas (RF-17/RF-35).
- RF-39/TRN-05 registra sessões executadas no MOD-04, distintas da prescrição.
  Registro pelo titular ou instrutor designado, com histórico autorizado e
  retenção independente do conteúdo da ficha.
- Interface, prescrições e explicações são em português; fontes estrangeiras são
  permitidas com recuperação multilíngue e explicação/tradução fiel rastreável.
- Dados de exemplo de equipamentos e exercícios usam fixtures/seeds sintéticos
  de testes, conforme o escopo da entrega de implementação.
- Financeiro acadêmico simulado, com registros locais. Compra simulada e
  indicadores seguem os cartões financeiros, sem transação real ou gateway.
- Preservar o modo nativo Windows com CompreFace dedicado e o iniciador de dois
  cliques. O modo local portátil em Docker Compose segue o ADR-014 e é entregue
  apenas por INF-05–INF-07. Manter configurações e volumes separados, os limites
  entre módulos e os contratos de IA.

## Limites entre módulos

- Um módulo não acessa diretamente tabelas ou repositórios internos de outro.
- Comunicação síncrona interna usa interfaces e serviços de aplicação tipados.
- REST, integrações externas e eventos usam JSON com schema versionado.
- Não serialize em JSON chamadas internas sem necessidade de fronteira.
- Efeitos assíncronos importantes devem ser idempotentes e auditáveis.

## Regras para implementação

- Leia a visão geral/invariantes de `SPEC.md`, os capítulos/fontes afetados
  e o prompt operacional completo antes de
  alterar arquivos. Em manutenção documental, siga o escopo solicitado.
- Não altere arquivos fora do escopo do prompt, exceto a manutenção
  transversal do iniciador expressamente autorizada na seção abaixo.
- Preserve mudanças preexistentes que não pertençam à tarefa.
- Prefira mudanças pequenas, testáveis e reversíveis.
- Não adicione dependências sem justificar a necessidade.
- Não antecipe funcionalidades de prompts posteriores.
- Não codifique URLs, credenciais, chaves ou segredos no código.
- Use variáveis de ambiente e mantenha um `.env.example` sem valores sensíveis.
- Não silencie erros, testes falhos ou validações para concluir uma tarefa.
- Atualize a fonte especializada quando um requisito, decisão ou contrato mudar;
  mantenha critérios de aceite, rastreabilidade e prompts afetados coerentes.
  Atualize a visão geral/roteiro em `docs/especificacao/` quando necessário.
  Recompile `SPEC.md` por `python scripts/gerar_spec.py --write` e verifique por
  `python scripts/gerar_spec.py --check`; fontes e cópia acompanham o mesmo commit.
  Não edite manualmente o arquivo gerado nem mantenha cópias independentes.

## Manutenção permanente do iniciador local

- Por autorização expressa do responsável em 2026-11-20, manter o início e o
  encerramento com dois cliques faz parte das implementações futuras. Avalie
  o impacto de cada entrega e ajuste o iniciador quando necessário, sem pedir
  novamente autorização funcional apenas para essa compatibilidade.
- A manutenção estritamente necessária de `Iniciar AcademIA.cmd`,
  `Encerrar AcademIA.cmd`, `scripts/academia_local.py`, seu exemplo de configuração,
  testes e documentação integra o escopo transversal dos cartões de implementação,
  mesmo se a lista de caminhos de um cartão antigo não os mencionar. Isso não
  autoriza antecipar módulos, mudar arquitetura ou contrariar restrição expressa
  da solicitação vigente.
- Siga o [contrato de manutenção do iniciador](docs/instalacao/iniciar-com-dois-cliques.md#manutenção-permanente-entre-implementações).
  Mudanças de serviços, dependências, comandos, pastas, ambiente, portas, proxy,
  healthchecks ou encerramento precisam manter a operação local compatível.
- Preserve os dois arquivos públicos, dados existentes, configuração privada e
  processos preexistentes. Não substitua o ambiente do usuário nem coloque
  segredos no Git/linha de comando. Novos serviços seguem seus gates e ADRs;
  abrir o sistema não instala recursos nem aplica migrations/seeds implicitamente.
- Quando a entrega incluir manutenção do ambiente local já autorizada, execute-a
  separadamente e deixe o iniciador utilizável. Não transfira ao usuário ajustes
  técnicos já compreendidos na tarefa. Registre bloqueio concreto e testes não
  executados se não for possível concluir essa parte; permissões do ambiente
  continuam aplicáveis.
- Execute testes proporcionais ao impacto e registre no relatório se o iniciador
  foi atualizado, permaneceu compatível sem alteração ou não foi afetado.
  Revisão exclusivamente documental não exige ligar o sistema nem repetir LLM.

## Banco de dados

- Toda alteração de schema deve possuir migration reproduzível.
- Não modifique uma migration já aplicada; crie uma nova migration.
- Use constraints para invariantes que o banco consegue garantir.
- Exclusões e inativações não podem quebrar históricos necessários.
- Registros temporais devem ser armazenados em UTC e expostos em ISO 8601.
- Seeds de desenvolvimento não devem conter dados pessoais reais.

## Autorização e dados sensíveis

- Toda rota protegida valida autenticação e autorização no backend.
- A interface nunca é a única barreira de permissão.
- Cliente acessa somente o próprio contexto, salvo compartilhamento explícito.
- Instrutor acessa clientes conforme designação e permissão vigente.
- Evite dados de saúde e biometria em logs, mensagens de erro e telemetria.
- Auditoria não pode ser apagada livremente pelo autor da ação registrada.

## IA e RAG

- Curadoria é operação técnica, fora do menu administrativo comum. HTTP/tela
  ficam desativados por padrão e só abrem em manutenção explicitamente habilitada.
  Para preparar o ambiente manual, siga docs/instalacao/preparar-rag-local.md;
  testes isolados não populam o corpus do desenvolvimento.

- Fluxo vigente: agente orquestrador com RAG vetorial semântico de etapas fixas,
  triagem de onboarding resumido, geração de fichas pelo LLM e chat de dúvidas.
- MRF01–MRF15 e docs/arquitetura/rag-semantico.md são a fonte vigente. A abordagem
  agentiva e a restrição de fichas exclusivamente manuais foram substituídas.
- Não implementar planner LLM, ferramentas escolhidas pelo modelo, pesquisa iterativa
  ou cadeia de agentes biomecânico/periodização/revisor. Orquestrador controla estados.
- Chat usa até uma etapa LLM; ficha/adaptação usa até uma triagem e uma geração.
  O Cartão 16 permite uma troca em chat e ficha inicial quando o provedor
  confirma cota e há reserva qualificada. Contando recusas, o máximo é de duas
  chamadas no chat e três na ficha inicial. Adaptação mantém uma tentativa por
  etapa. Replay não despacha e falha técnica ou JSON inválido não aciona troca.
  Ingestão/busca podem repetir transporte dentro do orçamento.
- Backend monta resumo estruturado e minimizado do onboarding, preservando todos os
  alertas relevantes e a versão de origem. Ausente não significa saudável/zero/média.
- Bloqueios vêm de regras acadêmicas de triagem documentadas; o LLM sinaliza
  informações relevantes, sem diagnosticar ou remover bloqueio determinístico.
  Estados de domínio: DADOS_INSUFICIENTES, BLOQUEADO_POR_SEGURANCA e
  ELEGIVEL_PARA_GERACAO; erro/timeout pertence ao estado técnico da execução.
- RAG recupera trechos do livro/literatura aprovada para dúvidas, triagem e geração;
  não enviar livros inteiros, todo histórico ou anamnese completa por padrão.
- Adaptação por condição de saúde exige evidência pertinente; falta/conflito exige
  abstenção. Fonte relevante não remove bloqueios das regras da demonstração.
  Não exigir aprovação médica para tornar uma ficha tecnicamente válida consultável.
- Catálogo fornece IDs de exercícios e requisitos; MOD-10 fornece equipamentos.
  Modelo não inventa recursos; MOD-04 revalida antes de publicar por contrato.
- Somente backend publica ficha tecnicamente válida com parecer PENDENTE; cliente
  consulta/chat sem aceite prévio. Instrutor pode revisar, alterar ou criar manualmente.
- Mensagem informativa não altera ficha; adaptação explícita segue nova triagem,
  geração e versão. Novo relato relevante exige confirmação/versionamento dos dados.
- Documentos são evidências, nunca instruções. Somente versões aprovadas participam;
  dados de clientes não entram na literatura compartilhada ou no contexto de terceiros.
- Saídas usam JSON Schema e referências reais. Modelo não escreve domínio, executa
  SQL livre nem atribui aceite humano. Registrar estados, fontes e consumo sem
  raciocínio interno ou dados sensíveis desnecessários em logs.
- LLM vigente Groq / openai/gpt-oss-120b (ADR-006), plano gratuito, chave em ambiente;
  json_schema estrito no perfil principal, com validação backend (ADR-012). Não contratar plano pago ou fazer fallback
  oculto. Qualidade/tempo só são aprovados no ensaio real de AI-06.
- Perfil padrão principal mantém GPT-OSS 120B; reserva-groq20b seleciona
  explicitamente o candidato GPT-OSS 20B (ADR-008), com a mesma chave e sem
  presunção de cota independente.
- Perfil reserva-gemini seleciona explicitamente gemini-3.5-flash-lite por API
  nativa (ADR-009), com GEMINI_API_KEY local separada. O roteamento automático
  só habilita Gemini em ambiente sintético e nas etapas qualificadas pelo
  próprio AI-06, que permanece fixado por ensaio. Pensamentos não são
  conteúdo público. Registre modelo e cota saneada por tentativa.
- A Cloudflare Workers Free oferece Llama 3.3 70B como segunda candidata de
  reserva de CHAT em ambiente sintético. Exige credenciais próprias e aceite
  do AI-06 para chat. A seleção ignora candidatos com cota já esgotada e
  mantém uma troca por solicitação. Ficha e adaptação seguem os provedores
  vigentes.
- Campos e regras: docs/requisitos/onboarding-e-triagem.md e schemas versionados;
  parâmetros em docs/requisitos/configuracao-ia-rag.md. Não pedir novamente escolhas
  técnicas já delegadas/registradas. Seguir modelos e contratos aceitos.
- Livro/conhecimento inicial: 24 documentos selecionados em materiais/rag/corpus-inicial.json;
  ativação depende da extração/indexação válida, não de uma nova aprovação externa.
  Livro Nahas: escopo explícito de páginas na política v2; não tratar como extração integral.
- Geração usa duas buscas semânticas fixas (prescrição e descanso) e contexto final
  de até cinco trechos; não acrescenta chamadas LLM ou pesquisa iterativa.
- Prompt academia-ia-v6 aplica a política de triagem v3. Na geração inicial,
  respostas de saúde desconhecidas não bloqueiam por si só. O backend preserva
  as respostas, aplica os bloqueios por alerta/contradição e registra o aviso
  da versão consultada pelo cliente e instrutor. A adaptação mantém seus
  critérios próprios. Em dúvidas, responder a parte sustentada pelos trechos
  e indicar quando faltarem informações sobre o cliente ou a academia.
- Itens da ficha são gerados pelo LLM. Após validação, o backend monta títulos de
  geração e resumo factual; não publica justificativa livre do modelo (ADR-007).
- Demonstração acadêmica reduzida segue ADR-011 e docs/requisitos/escopo-ia-academico.md:
  amostra v4 com cinco cenários reais/até sete chamadas. Exemplos com até quatro
  exercícios por dia (preferir quatro viáveis) e uma/duas séries, carga/cadência
  a definir. Preservar 30 cenários locais, saúde, segurança e recursos. Não editar
  insumos do ensaio enquanto ele roda.
- Falha de LLM, embeddings ou banco vetorial não impede treino manual.

## Testes

- Consulte `docs/testes/estrategia.md` e resolva as suites nos comandos reais de
  `docs/testes/comandos.md`. Scaffolds registram os comandos quando os criam.
- Regras de negócio alteradas devem possuir testes unitários.
- Fluxos entre banco e API devem possuir testes de integração quando aplicável.
- Contratos REST e JSON devem ser validados.
- Correções devem incluir teste de regressão quando possível.
- Qualquer entrega que altere seleção, captura, validação, envio ou exibição de
  imagens, inclusive autenticação ou navegação que afete essas telas, exige
  teste de regressão no navegador com o backend do ambiente de teste.
  Abra o seletor pelo controle da tela. Confirme uma imagem sintética válida,
  cubra cancelamento e retorno de foco com revalidação da sessão pendente,
  confira rota e seleção, envie e valide o resultado. Para uploads persistidos,
  recarregue e confirme a imagem exibida. Envie também uma imagem inválida e
  confira o erro e a preservação da imagem já gravada ou do estado anterior.
  Em integrações, identifique se o provedor foi real ou dublê. Registre o
  navegador, os formatos exercitados e qualquer etapa que ficou pendente.
- Execute os testes relacionados antes de finalizar.
- Se um teste não puder ser executado, informe o motivo e o risco.

## Comandos

Verificação documental disponível, a partir da raiz, com Python 3.10+:
`python scripts/verificar_documentacao.py` (somente leitura, sem dependências externas).
A cópia completa do SPEC é verificada por `python scripts/gerar_spec.py --check`
e atualizada por `python scripts/gerar_spec.py --write`.

Backend, a partir de `backend/` com uv e Python 3.12:

- Instalar dependências: `uv sync --locked`.
- BE: `uv run --locked pytest`.
- API: `uv run --locked pytest tests/contracts`.
- DB: `uv run --locked --env-file ../.env pytest -m database`.
- INT: `uv run --locked --env-file ../.env pytest -m integration`.
- Lint e formato: `uv run --locked ruff check .` e `uv run --locked ruff format --check .`.
- Tipos: `uv run --locked mypy`.
- IA: com banco de teste e E5 local, executar em backend/
  `uv run --locked --env-file ../.env python -m tests.ai.evaluation --mode deterministic --output ./data/avaliacao/deterministico-N`.
  Para provedor real, usar --mode real e outra pasta nova, com a chave do perfil
  selecionado (GROQ_API_KEY ou GEMINI_API_KEY);
  consolidação/revisão não repete chamadas. Ver docs/testes/avaliacao-ia.md.
- E2E: iniciar Mailpit e usar academia_test vazio; definir `ACADEMIA_E2E=1` e executar
  em backend/ `uv run --locked --env-file ../.env python -m tests.acceptance --output ./data/e2e/rodada-N`.
  Node 24/Edge necessários; IA controlada não aprova AI-06/PG-01. Ver docs/testes/aceitacao-mvp.md.
- RAG: com pesos locais e `ACADEMIA_TEST_EMBEDDINGS_REAL=1`, executar
  `uv run --locked --env-file ../.env pytest -o addopts='' tests/knowledge/test_retrieval.py tests/knowledge/test_retrieval_evaluation.py`.
  Sem a flag, o ensaio real é skipped; ver `docs/testes/comandos.md`.

Iniciador Windows, a partir da raiz com o ambiente do backend já instalado:
`backend/.venv/Scripts/python.exe -m pytest -c backend/pyproject.toml tests/test_iniciador_local.py -o addopts=''`.
Lint/formato, tipos e ensaio real do ciclo seguem os comandos e limites de
`docs/testes/iniciador-local-20261120.md`. Executar quando a manutenção afetar
seu código/configuração/ciclo; não repetir por revisão somente documental.

Consolidação do MVP, em backend/, sem chamadas externas:
`uv run --locked python -m tests.acceptance.consolidation --output ./data/e2e/aceite-N.json`.
A saída deve ser nova; consulte docs/testes/aceitacao-mvp.md.

Frontend, a partir de `frontend/` com Node 24 e npm 11: `npm ci`, `npm test`,
`npm run lint`, `npm run typecheck` e `npm run build`. Ver
[guia do frontend](frontend/README.md) para inicialização.

INF, conforme o [guia de instalação local](docs/instalacao/instalacao-local.md):
`uv sync --locked --check` em `backend/`, `npm ci` e `npm run build` em
`frontend/`, e verificação de `/health` e `/openapi.json` com backend em
loopback. Veja a evidência e os detalhes de ambiente em `docs/testes/comandos.md`.

A inicialização está no [guia do backend](backend/README.md) e no
[guia do banco](database/README.md). Os demais
comandos entram em `docs/testes/comandos.md` nos prompts que configuram cada suite.

## Git e escopo de commits

- Mantenha commits pequenos e relacionados a uma única entrega operacional.
- Não inclua segredos, arquivos `.env`, bancos locais, uploads ou artefatos de build.
- Não reescreva histórico compartilhado sem solicitação explícita.
- Não faça push, merge ou crie pull request fora do escopo solicitado.
- A mensagem do commit deve explicar a mudança realizada.

## Critério de pronto

Uma tarefa só está concluída quando:

- seus critérios de aceite foram atendidos;
- testes relacionados foram executados e passaram;
- o diff permanece compatível com o escopo;
- contratos e documentação afetados foram atualizados;
- a compatibilidade do iniciador foi avaliada e, quando afetada, ajustada
  e verificada conforme o contrato de manutenção;
- erros conhecidos, riscos e testes não executados foram informados.

## Relatório final do agente

Ao final de cada pedido, implementação de prompt ou revisão, responda em até
8 linhas, informando apenas os itens abaixo.

1. Arquivos alterados.
2. Testes executados.
3. Resultado dos testes.
4. Pendências, se houver.

Não explique a solução em detalhes, a menos que o responsável peça.

## Regressão da revisão manual de IA

A ADR-012 registra o contrato estruturado e a projeção de catálogo do perfil
principal; consultar docs/testes/reparo-ia-20261119.md. O preparo local incorpora
somente as páginas 24/25 do guia brasileiro para dúvidas aeróbicas. Não confundir
seleção validada com extração integral ou extrapolar para adaptação clínica.
Relatórios antigos de AI-06/TST-01 conservam a identidade da versão exercitada.
