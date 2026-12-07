# Visão geral da compilação antiga — registro histórico

> Esta página registra a abordagem anterior. Para trabalhar no repositório
> atual, use o [mapa SPEC](../../SPEC.md) e as sub-specs vinculadas.
> As instruções de compilação abaixo pertencem à versão histórica do Git.

Versão documental: 1.0. Revisão: 2026-11-25.
Natureza: especificação de uma aplicação web acadêmica para uma única academia.
Esta revisão consolida a especificação existente e incorpora seu conteúdo
para transporte a outra IA. Requisitos e decisões conservam IDs e autoridade.

<!-- SUMARIO_SPEC -->

## 1. Finalidade e leitura

Este arquivo reúne a definição do produto: capacidades, regras, arquitetura,
dados, contratos e critérios de verificação. Serve de entrada para compreender,
modificar ou reconstruir funcionalmente o sistema, inclusive com outra IA.

A manutenção da especificação é modular. Este arquivo reúne a visão geral e
o conteúdo das fontes responsáveis por cada assunto. As cópias incorporadas
são geradas a partir dessas fontes, evitando versões independentes de requisitos.

| Documento | Função |
|---|---|
| Este SPEC e suas fontes vinculadas | Definem o comportamento e a estrutura esperados do sistema. |
| [AGENTS.md](../../AGENTS.md) | Estabelece instruções permanentes para trabalhar no repositório. |
| [Prompt mestre](../../docs/prompts/00-prompt-mestre.md) | Orienta a elaboração/revisão de um plano a partir da especificação. |
| [Prompts operacionais](../../docs/prompts/README.md) | Delimitam tarefas de implementação, dependências, entregáveis e testes. |
| Código, migrations e lockfiles | Materializam uma implementação reproduzível de um determinado commit. |

Leia AGENTS.md, este SPEC e as fontes da capacidade afetada antes de planejar ou
implementar. O [manifesto](../../docs/prompts/README.md) registra o estado de cada cartão.
Uma capacidade especificada pode ainda estar pendente de implementação.

## 2. Fontes oficiais e resolução de divergências

| Assunto | Fonte detalhada |
|---|---|
| Domínio, atores, escopo e glossário | [Contexto e escopo](../../docs/requisitos/contexto-e-escopo.md) |
| Comportamentos e critérios de aceite | [Requisitos funcionais](../../docs/requisitos/requisitos-funcionais.md) |
| Invariantes do domínio | [Regras de negócio](../../docs/requisitos/regras-de-negocio.md) |
| Segurança, qualidade e restrições técnicas | [Requisitos não funcionais](../../docs/requisitos/requisitos-nao-funcionais.md) |
| Capacidades e critérios específicos da IA | [Macrorequisitos IA/RAG](../../docs/requisitos/macrorequisitos-ia-rag.md) |
| Origem e normalização dos requisitos | [Registro de normalização](../../docs/requisitos/registro-de-normalizacao.md) |
| Decisões técnicas aprovadas | [ADRs aceitos](../../docs/arquitetura/decisoes/README.md) |
| Responsabilidade e fronteiras dos módulos | [Módulos](../../docs/arquitetura/modulos.md) |
| Fluxos do domínio | [Fluxos atualizados](../../docs/arquitetura/fluxos-atualizados.md) |
| Dados relacionais previstos | [DBML](../../docs/arquitetura/modelo-de-dados/modelo-logico.dbml), [JSON](../../docs/arquitetura/modelo-de-dados/modelo-logico.json), [dicionário](../../docs/arquitetura/modelo-de-dados/dicionario.md) e [invariantes/estados](../../docs/arquitetura/modelo-de-dados/invariantes-e-estados.md) |
| Origem conceitual e diferenças conhecidas | [MER preservado](../../docs/arquitetura/modelo-de-dados/original/README.md) e [revisão do MER](../../docs/arquitetura/revisao-mer.md) |
| Contratos REST | [Convenções](../../docs/arquitetura/contratos-rest.md), contratos de cada módulo e schemas OpenAPI da API |
| Cobertura requisito → módulo/tarefa | [Rastreabilidade](../../docs/arquitetura/rastreabilidade.md) e [rastreabilidade dos prompts](../../docs/arquitetura/rastreabilidade-prompts.md) |
| Aceite, execução e evidências | [Estratégia](../../docs/testes/estrategia.md), [comandos/resultados](../../docs/testes/comandos.md) e [manifesto](../../docs/prompts/README.md) |

Dentro do repositório, respeite a solicitação vigente do responsável e AGENTS.md.
Requisitos aprovados e ADRs aceitos governam as escolhas; o cartão operacional
define o escopo da execução. Este SPEC incorpora e organiza essas fontes, sem autorizar
mudança de regra apenas por editar um resumo ou prompt.

Contratos específicos detalham as convenções gerais. Divergência material entre
requisito, ADR, schema, código ou teste deve ser registrada e resolvida na fonte
afetada; não presumir que o código ou o texto mais recente aprovou uma mudança.
Dúvidas que não afetem o trabalho independente não interrompem outras capacidades.

O MER original preserva a origem do projeto. O modelo lógico descreve também
partes futuras; as [migrations](../../database/README.md) indicam o schema físico entregue.
A [avaliação anterior de tamanho](../../docs/analises/2026-11-19-tamanho-modelagem.md)
preserva o retrato de 18 entidades originais, 43 tabelas planejadas e 32 do MVP.
A [normalização 0016](../../docs/arquitetura/decisoes/ADR-013-normalizacao-persistencia-ia-chat.md)
remove redundâncias e preserva as regras. A revisão 0017 acrescenta CPF
opcional ao cadastro de clientes. A revisão 0018 entrega as ocorrências da
agenda. A revisão 0019 entrega planos e matrículas. A revisão 0020 entrega a
referência facial. A revisão 0021 registra eventos de identificação, a 0022
adiciona a decisão de acesso e o comando da catraca, e a 0023 registra a
confirmação manual. A revisão 0024 acrescenta a projeção de frequência e lotação.
A revisão 0025 acrescenta pagamentos manuais e seu histórico de correções.
A revisão 0026 acrescenta cobranças, revisões e vínculo opcional com pagamento.
A revisão 0027 acrescenta o nome contratado e o instante ao recibo simulado.
A revisão 0028 acrescenta o endereço opcional da conta. A 0029 acrescenta
a miniatura privada da referência facial. A revisão 0030 acrescenta à versão
da ficha o indicador de dados de saúde incompletos da geração inicial.
A revisão 0031 registra cota e modelo por tentativa LLM em etapa_ia.
A revisão 0032 acrescenta sessões de treino, snapshots de itens e revisões.
O modelo lógico tem 47 tabelas e 388 colunas, incluindo uma tabela futura.
O físico tem 46 tabelas, 384 colunas e 81 FKs.
A [comparação visual da revisão 0016](../../docs/arquitetura/modelo-de-dados/visualizacao-otimizada/README.md)
separa o conceito original, o físico daquela revisão e o escopo completo.
Análises datadas, relatórios de preparação e documentos marcados como substituídos
são histórico. A arquitetura agentiva foi substituída pela
[arquitetura semântica vigente](../../docs/arquitetura/rag-semantico.md).

## 3. Produto, atores e limites

Centralizar cadastros, atendimento, onboarding, avaliações, treinos, equipamentos,
acesso e indicadores de uma academia, com apoio de IA. Interface, prescrição e
explicações ao usuário são em português.

Uma identidade pode acumular os papéis cliente, atendente, administrador e
instrutor, com perfis específicos de cliente/funcionário. Permissões consideram
o recurso e a designação vigente, conforme [autorização](../../docs/arquitetura/autorizacao.md).

O projeto é didático. A triagem usa regras/casos acadêmicos documentados e
preserva bloqueios funcionais. Laudos, aprovação médica externa e processos
jurídicos comerciais ficam fora do MVP, conforme AGENTS.md e os requisitos.
O parecer posterior do instrutor continua sendo uma funcionalidade do produto.

## 4. Arquitetura e contratos

Monólito modular com frontend React/TypeScript/Vite, backend Python/FastAPI e
PostgreSQL. Sessão opaca integrada e papéis acumuláveis seguem
[ADR-001](../../docs/arquitetura/decisoes/ADR-001-stack-e-arquitetura.md) e
[ADR-002](../../docs/arquitetura/decisoes/ADR-002-identidade-e-papeis.md).
Ambiente de academia única, Git e tempo seguem
[ADR-003](../../docs/arquitetura/decisoes/ADR-003-academia-git-e-tempo.md).

Cada módulo possui suas regras, tabelas e repositórios. Comunicação interna
síncrona usa interfaces/serviços tipados; REST, integrações e eventos usam
JSON com schema versionado. Um módulo não acessa repositórios internos de outro.
Auditoria, idempotência e transações protegem efeitos importantes.

IA/RAG seguem [ADR-004](../../docs/arquitetura/decisoes/ADR-004-rag-llm-e-corpus.md):
Qdrant especializado separado do PostgreSQL, embeddings E5 multilíngues e
adaptador do LLM gratuito configurado. São decisões aprovadas; os ensaios reais
de qualidade/latência pertencem às entregas de RAG/IA.
A instalação nativa Windows validada segue o
[ADR-005](../../docs/arquitetura/decisoes/ADR-005-servicos-locais-e-entrega.md).
A alternativa local portátil com Docker Compose segue o
[ADR-014](../arquitetura/decisoes/ADR-014-docker-compose-local.md). As
[imagens separadas da SPA e da API](../../infra/docker/README.md) foram
validadas em INF-05. A [instalação com Compose](../instalacao/instalacao-compose.md)
integra serviços, volumes e preparo em INF-06. O aceite em ambiente limpo é INF-07.

O [guia de instalação local](../../docs/instalacao/instalacao-local.md) consolida
pré-requisitos, lockfiles e o preparo explícito de schema, catálogo e corpus.

O [iniciador Windows](../../docs/instalacao/iniciar-com-dois-cliques.md) permite
abrir/encerrar o ambiente local preparado com dois cliques, preservando os
comandos de configuração inicial e sem alterar dados, contratos ou modelos.
Por autorização permanente, cada implementação avalia e mantém sua
compatibilidade na própria entrega, sem novo pedido de reparo. AGENTS.md,
o contrato comum dos cartões e o guia do iniciador definem esse escopo
transversal, os testes e a preservação de configuração/processos existentes.

## 5. Capacidades e estágio da implementação

Retrato desta revisão, após TST-01 concluído e PG-01 fechado. Consulte o manifesto para estados por cartão,
dependências, gates e evidências; atualize este resumo quando a entrega evoluir.

A [revisão manual de novembro](../../docs/testes/revisao-manual-20261119.md)
ajusta seleção de cargos, orientação sobre Mailpit e carga opt-in de catálogo.
Aceites em banco isolado não populam o desenvolvimento: contas, equipamentos,
exercícios e corpus precisam estar presentes no ambiente em que se abre a SPA.
O catálogo de demonstração não prepara nem substitui o corpus do RAG.
A [correção do histórico de chat](../../docs/testes/historico-chat-mvp-20261119.md)
preserva conversas de fichas anteriores na consulta paginada, sem enviá-las
automaticamente ao LLM no contexto da ficha nova. Retenção e revogação continuam
protegendo conteúdo expirado e fontes indisponíveis.
O [preparo local do RAG](../../docs/instalacao/preparar-rag-local.md), concluído
em 2026-11-19, registra/importa as fontes e ativa recortes revisados de três
documentos. A gestão do corpus é técnica, desativada na rotina administrativa;
perfis, dados de clientes e demais módulos permanecem preservados.
A revisão manual de 22/11 limita datas de nascimento no cadastro, facilita o
preenchimento de [fichas manuais](../../docs/arquitetura/fichas-manuais.md) e
esclarece estados de [dúvida e geração](../../docs/arquitetura/chat-e-adaptacao.md).
Chat e geração seguem fluxos distintos. Triagem do onboarding e evidência
específica de saúde continuam necessárias quando aplicáveis à ficha automática.
A revisão manual seguinte reorganiza a navegação por papel, reúne matrícula
e cadastro facial no atendimento. **Meu perfil** permite editar o endereço e a foto
própria da conta, com armazenamento independente da referência facial. O onboarding mostra
a idade atual durante a edição. A política de triagem v2 distingue dúvidas
complementares das pendências essenciais antes de chamar o LLM.

| Módulo | Especificação da capacidade | Estado neste marco |
|---|---|---|
| MOD-00 — Plataforma | [Stack/contratos](../../docs/arquitetura/contratos-rest.md), configuração, persistência e execução | INF-01–INF-04 verificaram build, comunicação, segurança, instalação limpa, persistência e integração local. [Guia local](../../docs/instalacao/instalacao-local.md#verificação-em-uma-instalação-limpa). |
| MOD-01 — Identidade/pessoas | [Autenticação](../../docs/arquitetura/autenticacao.md), [clientes](../../docs/arquitetura/clientes.md) e [funcionários](../../docs/arquitetura/funcionarios.md) | Entregue nos cartões IAM/PES correspondentes |
| MOD-02 — Designação | [Vínculo cliente–instrutor e histórico](../../docs/arquitetura/designacoes.md) | Entregue |
| MOD-03 — Onboarding/avaliações | [Convite, preenchimento, snapshots e avaliações](../../docs/arquitetura/onboarding.md) | Entregue |
| MOD-04 — Exercícios/fichas | [Catálogo](../../docs/arquitetura/catalogo-exercicios.md), [editor manual](../../docs/arquitetura/fichas-manuais.md), [publicação/parecer](../../docs/arquitetura/publicacao-e-parecer.md) e [consulta/exportação](../../docs/arquitetura/ficha-do-cliente.md) | Fluxo manual e [publicação de geração IA](../../docs/arquitetura/geracao-persistente.md) entregues; [interface de solicitação/acompanhamento](../../docs/arquitetura/solicitacao-e-acompanhamento-ia.md) entregue. [Registro de exercícios realizados](../arquitetura/execucoes-de-treino.md) entregue em TRN-05 |
| MOD-05 — Conhecimento | [Curadoria e versões](../../docs/arquitetura/corpus.md), [conexão vetorial](../../docs/arquitetura/banco-vetorial.md), [extração](../../docs/arquitetura/extracao-documental.md), [ingestão e recuperação semântica](../../docs/arquitetura/rag-semantico.md) | Curadoria, extração, indexação e recuperação semântica com E5 CPU entregues; avaliação inicial delimitada; quatro fontes com revisão técnica pendente; livro Nahas com política/seleção explícitas de quatro páginas válidas, sem declarar extração integral |
| MOD-06 — Orquestrador/IA | [Triagem resumida, geração, chat e adaptação](../../docs/arquitetura/funcionamento-ia-rag.md) | Triagem, API de preparação, [orquestrador fixo e adaptador Groq](../../docs/arquitetura/orquestracao-ia.md) entregues com schemas e portas; [persistência/publicação IA e API próprias](../../docs/arquitetura/geracao-persistente.md) entregues; [interface de geração/acompanhamento](../../docs/arquitetura/solicitacao-e-acompanhamento-ia.md) entregue; [chat/adaptação públicos](../../docs/arquitetura/chat-e-adaptacao.md) entregues com confirmação de snapshot e comparação de versões |
| MOD-07 — Biometria/acesso | [Referência facial](../../docs/arquitetura/biometria.md) e [identificação](../../docs/arquitetura/reconhecimento-facial.md) | Cadastro, troca, identificação e [catraca fictícia](../../docs/instalacao/catraca-ficticia.md) entregues. [Motor de autorização e retorno](../../docs/arquitetura/autorizacao-acesso.md) implementados pelo ACS-03. [Confirmação manual](../../docs/arquitetura/confirmacao-manual.md) entregue pelo ACS-04. [Projeção de frequência e lotação](../../docs/arquitetura/frequencia-lotacao.md) entregue pelo ACS-05. ACS-06 entrega as consultas protegidas. ACS-08 registra a entrada biométrica vinculada ao cliente e a saída anônima no menu do atendimento. |
| MOD-08 — Matrícula/financeiro | [Planos e matrícula independente de pagamento](../../docs/arquitetura/matriculas.md) | MEM-01, MEM-00, FIN-01 e [registro de pagamento de plano no atendimento](../../docs/arquitetura/compra-simulada.md) entregues. FIN-03 fornece a leitura dos agregados financeiros. |
| MOD-09 — Agenda | [Agenda por ocorrência](../../docs/arquitetura/agenda.md) | AUL-01 entregue. Reserva depende do GATE-07 |
| MOD-10 — Equipamentos | [Inventário e disponibilidade](../../docs/arquitetura/equipamentos.md) | Entregue |
| MOD-11 — Indicadores | [Painel administrativo](../../docs/arquitetura/painel-administrativo.md) | DSH-01 entrega clientes, matrículas, funcionários, frequência e lotação. FIN-03 mostra valores cobrados, recebidos e saldos simulados. |
| MOD-12 — Auditoria/avisos | [Auditoria/eventos](../../docs/arquitetura/auditoria-e-eventos.md) e [notificações](../../docs/arquitetura/notificacoes.md) | Base transversal entregue |

O MVP acadêmico foi concluído: AI-06 aprovado na amostra v4, TST-01 concluído e PG-01 fechado. Por autorização
do responsável, o [E2E local de TST-01](../../docs/testes/aceitacao-mvp.md) foi adiantado
e exercitou oito jornadas reais de navegador/API/banco com IA controlada.
O [relatório local](../../docs/testes/tst01-resultado.json) conserva seu snapshot
original; o [aceite final](../testes/tst01-consolidacao.json) combina oito jornadas
compatíveis (237 arquivos), 14 críticos atuais e AI-06 real reproduzido.
O consolidador tem código/hashes próprios e não chama provedores.
O [runner](../../docs/testes/avaliacao-ia.md) e a [correção](../../docs/testes/ai06-correcao-fundamentacao.md)
ativam trechos do livro em português, duas consultas fixas de prescrição/descanso,
prompt v3 de idioma/triagem e apresentação factual dos campos gerados pelo LLM.
As versões anteriores e suas falhas foram preservadas. A
[ADR-011](../arquitetura/decisoes/ADR-011-amostra-real-minima.md) e o
[escopo acadêmico](../requisitos/escopo-ia-academico.md) fixam a
[amostra v4](../testes/ai06-casos-v4.json): cinco cenários reais, até sete
chamadas, 30 cenários locais e oito perfis preservados. Exemplos com até quatro
exercícios por dia (preferir quatro viáveis), uma/duas séries e carga/cadência
a definir. Os dias vêm do onboarding; não se impõem quatro dias.

O [guia vigente](../testes/ai06-enxuto.md) e a
[consolidação APROVADO](../testes/ai06-consolidacao.json) registram cinco saídas
corretas e fundamentadas, duas fichas válidas e zero falhas críticas observadas.
A retomada publicou L18 e concluiu os dois ataques L23/L24 sem refazer L09/L13.
Sete chamadas selecionadas; dez incluindo duas recusas antigas preservadas.
Não foi necessário mudar código, modelo, parâmetros ou critérios para fechar.

Amostra pequena, percentis descritivos e suporte geral do livro não comprovam
cobertura clínica ampla ou segurança universal. Extrapolações L03/L04 da
[amostra v3](../testes/historico/ai06-2026-11-12-amostra-v3/README.md) permanecem
históricas, sem declaração de correção. Não unir versões/modelos nem repetir
resposta concluída para escolher melhor. Treino manual, saúde ausente, bloqueios,
recursos e isolamento continuam obrigatórios. TST-01/PG-01 foram fechados pela
[consolidação própria](../testes/tst01-consolidacao.json); aprovação de AI-06
não aprova outros provedores. A revisão manual do aplicativo local está disponível.

A [reserva 20B](../testes/ai06-reserva.md) e a
[integração Gemini](../testes/ai06-gemini.md) permanecem candidatas explícitas
não qualificadas nos ensaios anteriores. O
[Cartão 16](../prompts/testes-e-correcoes/16-reserva-de-llm.md) implementa uma troca
por cota confirmada em chat e ficha inicial. A reserva automática fica
desativada até qualificação por etapa e configuração explícita de ambiente
sintético. A operação usa somente perfis gratuitos.
A [indexação](../../docs/arquitetura/indexacao-documental.md) fixa a revisão E5,
a seleção técnica, os limites e a migration 0013. Os pesos ficam fora do Git.
O ensaio PG/Qdrant/E5 usou texto sintético; não representa carga integral do corpus
ou avaliação de relevância da busca. RAG-05 acrescenta o ensaio real de 28
consultas sobre sete trechos de uma publicação; seu tamanho e limites estão no
[contrato da recuperação](../../docs/arquitetura/recuperacao-semantica.md). Não
comprova cobertura ampla ou geração de fichas. O livro Nahas integra o catálogo com original/hash e escopo parcial válido;
a página 8 mantém a extração integral pendente. O aceite do MVP está registrado na consolidação de TST-01, sem aprovar a extração integral.
AI-01 entrega [triagem e preparação autorizada](../../docs/arquitetura/triagem-academica.md):
sem análise assistida configurada, estado de saúde permanece null e a preparação
não chama LLM pela rota GET. AI-02 fornece prompts, schemas, orquestrador e
adaptadores. AI-03 entrega a composição durável, quatro tabelas na migration 0014
e publicação transacional. A normalização 0016 conserva essas entidades de IA,
sem resumo/consumo duplicados: triagem completa em resultado.triagem, consumo
nas colunas de etapa_ia e pergunta em mensagem.pedido.mensagem. Mensagem aponta
diretamente ao cliente, mantendo titularidade composta e histórico. Os
[resultados da migração/regressão](../../docs/testes/otimizacao-modelagem-20261119.md)
incluem backup e teste de dados legados; não requalificam o LLM por herança.
AI-06 acrescenta testes determinísticos e ensaio real do GPT-OSS 120B conforme
ADR-006. A revisão vinculada da amostra v4 aprovou as cinco saídas. Não se reutilizou aceite
antigo para a versão corrigida. Pendências do corpus e limites da demonstração
permanecem explícitos; a aprovação é da configuração/modelo avaliados.

### 5.1. Evolução visual após a revisão manual

O responsável solicitou em 2026-11-19 uma reformulação explícita da aparência e
da usabilidade. RNF-19/RNF-20 e a
[especificação de experiência](../requisitos/experiencia-e-interface.md) são
fontes normativas. UX-01 entregou a
[referência visual e os protótipos](../interface/README.md), verificados no
navegador com dados sintéticos. UX-02 implementou a
[base visual e os componentes](../interface/componentes.md) do frontend.
UX-03 aplicou o padrão à [navegação por perfil e às telas de acesso](../interface/navegacao-e-acesso.md),
com verificação no navegador e nas jornadas integradas. UX-04 entregou
[onboarding por etapas no convite e na conta do cliente](../testes/ux04-onboarding-etapas.md).
UX-05 reuniu [dúvida, geração e adaptação no Assistente](../testes/ux05-assistente.md).
UX-06 reorganizou [fichas e histórico do cliente no celular](../testes/ux06-fichas-no-celular.md).
UX-07 reorganizou a [área de trabalho do instrutor](../testes/ux07-area-do-instrutor.md).
UX-08 padronizou [cadastros, catálogos e operação administrativa](../testes/ux08-cadastros-e-catalogos.md).
UX-09 concluiu o [aceite visual e a regressão integrada](../testes/ux09-aceite-visual.md)
das telas existentes. Entregas pós-MVP aplicam os mesmos critérios às suas
interfaces, incluindo a matrícula e a biometria já entregues. PG-02 foi
fechado após a revisão de [escopo e evidências](../../docs/arquitetura/rastreabilidade.md#escopo-de-admissão-do-pg-02).
O [VAL-02](../testes/val02-aceitacao-final.md) concluiu a validação nativa.
O [UX-10](../testes/ux10-fotografias.md) entregou a ilustração sem pessoas
na página inicial e no login, além das fotos licenciadas de equipamentos de
demonstração. O [TRN-05](../arquitetura/execucoes-de-treino.md) entregou
registro, correções auditadas e histórico de sessões realizadas. INF-05
entregou as duas imagens e INF-06 integrou os serviços no Compose.
O [INF-07](../testes/inf07-aceitacao-compose.md) aprovou o Docker Desktop para
Windows. A validação em outra máquina ou VM com AVX por hardware ficou
para uma rodada posterior. VAL-03 concluiu a documentação com
[roteiro de demonstração e checklist manual](../demonstracao/roteiro-final.md).

A direção visual vigente, atualizada em 2026-12-03, é
[tema escuro com verde-lima](../requisitos/experiencia-e-interface.md#direção-visual-e-arquitetura-de-informação).
A paleta vale para áreas públicas e autenticadas, com menus por papel e
realce da seção ativa. Os protótipos claros de UX-01 registram a etapa inicial.

A sequência cobre plano/protótipos, componentes, navegação, onboarding, assistente,
fichas do cliente, instrutor, cadastros e
[validação visual](../testes/reformulacao-visual.md). Papéis, dados, contratos e
regras de IA permanecem; módulos posteriores adotam o mesmo padrão. Frontend
funcional e testes antigos não comprovam que essas melhorias já foram feitas.

## 6. Fluxos e invariantes que coordenam as capacidades

Os detalhes e critérios completos estão nas fontes da seção 2.

1. **Atendimento:** cadastro/primeiro acesso → designação de instrutor →
   convite/preenchimento do onboarding → conclusão imutável/versionada →
   avaliação datada e atribuída.
2. **Treino manual:** instrutor designado → catálogo e equipamentos elegíveis →
   rascunho → conferência/publicação → consulta móvel e exportação próprias.
   Falhas de IA/RAG não impedem esse fluxo.
3. **Geração assistida:** snapshot concluído → resumo minimizado,
   preservando ausências e alertas → regras/busca e análise assistida →
   decisão do backend → catálogo/recursos e evidências → geração JSON →
   validações → publicação pelo MOD-04 com parecer PENDENTE.
4. **Consulta e parecer:** cliente consulta o publicado antes do aceite;
   instrutor designado avalia posteriormente. Edição cria outra versão.
   Rejeição mantém consulta; rejeitar uma versão posterior remove o conteúdo
   da rejeitada anterior. Limite independente de quinze versões publicadas
   completas inclui a vigente e preserva metadados/auditoria e execuções existentes.
5. **Chat/adaptação:** dúvida usa recuperação semântica e resposta com
   fontes ou abstenção. Conversa informativa não altera ficha. Adaptação explícita
   exige contexto confirmado/versionado, nova triagem e publicação de nova versão.
6. **Acesso pós-MVP:** atendente confirma a referência facial pelo CompreFace →
   matricula ou renova sem pagamento obrigatório → nova captura identifica o cliente
   → autorização por matrícula, limites e janela de 12 horas → entrada no
   histórico do cliente e atualização da lotação. [ACS-08](../prompts/06-acesso/ACS-08.md)
   oferece saída anônima pelo atendimento e preserva o histórico legado.

Preservar também os seguintes invariantes:

- Autorização no backend e isolamento entre clientes; instrutor depende da
  designação vigente. Administrador não recebe acesso irrestrito a dados de saúde.
- Ausência de dado não significa saudável/zero/média. Bloqueios acadêmicos graves
  não são removidos por resposta do LLM ou parecer do instrutor.
- Exercícios/alternativas exigem recursos disponíveis ou dispensa explícita.
  Backend revalida antes de publicar; mudança posterior é sinalizada sem
  reescrever a prescrição histórica.
- Orquestrador de etapas fixas, sem planner ou pesquisa iterativa. Chat tem até
  uma geração; ficha/adaptação até uma análise de triagem e uma geração, sem
  retry automático de etapa LLM. Falha técnica não equivale a elegibilidade.
- Adaptação por saúde exige evidência pertinente do corpus aprovado. Documentos
  são dados, nunca instruções; dados privados não entram na literatura compartilhada.
- UTC/ISO 8601, migrations reproduzíveis, segredos em ambiente e dados sintéticos
  nos testes. Auditoria e históricos necessários sobrevivem à inativação/expurgo.

## 7. Contratos e evidências especializados

| Área | Especificação/contrato verificável |
|---|---|
| Campos do onboarding e triagem | [Campos/regras](../../docs/requisitos/onboarding-e-triagem.md), [JSON Schema](../../docs/requisitos/schemas/onboarding-v1.schema.json) e [casos sintéticos](../../docs/testes/casos-triagem-v1.json) |
| IA e RAG | [Parâmetros](../../docs/requisitos/configuracao-ia-rag.md), [configuração JSON](../../docs/requisitos/schemas/configuracao-ia-v2.json), [dados RAG/IA](../../docs/arquitetura/modelo-de-dados/dados-rag-ia.md) e [cenários de avaliação](../../docs/testes/rag-ia-semantico.md) |
| Literatura | [Acervo](../../materiais/rag/README.md), [catálogo](../../materiais/rag/catalogo.json) e [seleção inicial](../../materiais/rag/corpus-inicial.json) |
| REST e DTOs implementados | [Convenções](../../docs/arquitetura/contratos-rest.md), documentos do módulo e OpenAPI gerado conforme [guia do backend](../../backend/README.md) |
| Aceite funcional e regressão | Critérios de cada RF/MRF, [estratégia](../../docs/testes/estrategia.md), [regressões RF/RN](../../docs/testes/aceite-rf-rn-2026-11-06.md) e testes do módulo |

Documento selecionado para ingestão não demonstra indexação/recuperação funcionando.
Caso sintético, schema válido e teste com double não comprovam qualidade clínica
ou desempenho real de um modelo. Ensaios exigidos são registrados nas entregas
correspondentes e no manifesto.

## 8. Reproduzir ou reconstruir o sistema

Para reproduzir a implementação existente, selecione o commit desejado e siga
os guias de [banco](../../database/README.md), [backend](../../backend/README.md),
[frontend](../../frontend/README.md) e [primeiro administrador](../../docs/instalacao/primeiro-administrador.md).
Use os lockfiles versionados, as migrations desse commit e exemplos de ambiente
([raiz](../../.env.example) e [frontend](../../frontend/.env.example)); configure segredos
localmente, fora do Git. Recursos externos/credenciais pessoais não são
reconstituídos pela especificação.

Para reconstruir funcionalmente com outra IA:

1. Leia AGENTS.md e este SPEC, identifique se a meta é reproduzir o estágio atual
   ou implementar capacidades planejadas e consulte as fontes do escopo escolhido.
2. Use RF/RN/RNF/MRF, ADRs, modelo de dados e contratos como entrada do plano.
   Preserve os IDs e registre lacunas; não dependa de mensagens antigas desta conversa.
3. Implemente por capacidades pequenas com interfaces entre módulos, migrations,
   contratos, testes e documentação. Os cartões existentes podem orientar a
   execução; a definição do produto permanece nas fontes da especificação.
4. Verifique critérios e comandos aplicáveis antes de declarar a capacidade pronta.
   Atualize a rastreabilidade e o manifesto com evidência.

Reconstrução funcional exige equivalência aos requisitos/contratos aceitos;
reprodução do mesmo código e ambiente usa o histórico Git e os arquivos travados.

## 9. Protocolo de alteração e manutenção

Ao receber uma mudança aprovada:

1. Identifique os requisitos, critérios e módulos afetados.
2. Atualize a fonte especializada e registre a origem/decisão; mantenha IDs estáveis
   e distinga proposta de decisão aceita. ADR novo/substituto é usado quando pertinente.
3. Ajuste modelo, contratos e plano/cartões afetados; migration nova acompanha
   mudança física de schema e migrations já aplicadas permanecem preservadas.
4. Implemente e teste no escopo autorizado, incluindo manutenção necessária
   do iniciador quando a mudança afetar a operação local. Registrar a
   avaliação sem exigir alteração artificial em etapas sem impacto.
   Caso código e especificação divirjam,
   corrija a divergência ou registre a pendência, sem declarar conclusão artificial.
5. Atualize este mapa/resumo quando mudar seu conteúdo, a rastreabilidade,
   as evidências e o manifesto. Registre a revisão no Git.

Refinamentos de implementação não mudam silenciosamente regras aprovadas.
Documentação de análise histórica deve continuar identificada como histórica.
Evite copiar requisitos completos em prompts ou criar fontes concorrentes.

A manutenção do documento completo usa `python scripts/gerar_spec.py --write`
e a verificação `python scripts/gerar_spec.py --check`. A validação documental
`python scripts/verificar_documentacao.py` verifica links, IDs e referências.
Testes da aplicação, integrações e avaliação de IA seguem comandos próprios.

## 10. Origem no MER fornecido e evolução aceita

O MER original do responsável, denominado MER_Academia_Completo_v4.drawio.png,
foi preservado sem regravar sua imagem/XML. Ele possui 18 entidades e 307 células
draw.io, em imagem 6492 × 3187. SHA-256 de referência:
`5b57634d6936bc76c82e3f85bfa45a91626ec734af77b45e0a083e2990c1df93`.

As entidades originais são USUÁRIO, CLIENTE, FUNCIONÁRIO, ACADEMIA,
REGISTRO_ACESSO, BIOMETRIA, ONBOARDING, Queixa, INTERACAO_IA, VERSAO_FICHA,
ITEM_FICHA, EXERCÍCIO, ASSINATURA, PLANO, COBRANÇA, PAGAMENTO,
AULA DE GINÁSTICA e EQUIPAMENTO.

O modelo lógico completo incorporado adiante materializa a evolução aceita
desse MER e dos requisitos fornecidos, incluindo refinamentos posteriores:

| Base original | Especificação atual para reconstrução |
|---|---|
| USUÁRIO com perfil único | Identidade única e papéis acumuláveis; cliente e funcionário podem coexistir; credenciais/sessões/tokens são separados. |
| Cliente sem designação histórica | Designação principal vigente e histórico cliente–instrutor, com autor e datas. |
| ONBOARDING e Queixa | Dados físicos/saúde estruturados, rascunho, snapshots imutáveis e avaliações datadas; evitar duas fontes divergentes para queixas. |
| VERSAO_FICHA / ITEM_FICHA / EXERCÍCIO | Catálogo independente, dias/itens prescritos, autoria/origem, validação técnica, publicação e parecer separados. |
| Relação INSTRUCAO entre pessoa, exercício e equipamento | Separar responsabilidade do instrutor, prescrição e requisitos/alternativas de equipamento. |
| INTERACAO_IA como pergunta/resposta | Conversa/mensagens privadas, execução idempotente, triagem, etapas, consumo e referências às evidências. |
| Ausência de entidades do corpus | Documento, versão, ingestão e fragmento com proveniência; vetores no Qdrant. |
| BIOMETRIA / REGISTRO_ACESSO | Referência do CompreFace, identificação separada da autorização, evento externo, comando e passagem/presença. |
| ASSINATURA / PLANO / COBRANÇA / PAGAMENTO | Matrícula com atendente/validade/limites; pagamento opcional e financeiro tardio, sem gate financeiro para matrícula acadêmica. |
| AULA DE GINÁSTICA por dia da semana | Ocorrências com datas/horários; reservas/capacidade somente no escopo aprovado. |
| ACADEMIA / EQUIPAMENTO | Academia única e recursos cadastrados ativos/operacionais, com imagens e vínculo explícito aos exercícios. |
| Histórico/auditoria implícitos | Versionamento, retenção/expurgo de conteúdo, auditoria protegida, notificações e eventos duráveis. |

Reproduzir literalmente o PNG não atenderia aos refinamentos aprovados.
Use o texto/DBML incorporado para o modelo atual e preserve a imagem como origem.
Não reintroduzir pagamento obrigatório, aceite prévio do instrutor, Agentic RAG
ou exigência de laudo ao usar requisitos históricos de entrada.

## 11. Uso como documento portátil e limites de completude

Os capítulos seguintes incorporam os requisitos completos com critérios,
regras, decisões técnicas, modelo de dados, contratos, campos/schemas,
configuração IA, corpus inicial, testes e sequência de etapas.
Assim, outra IA pode receber apenas este arquivo para planejar e reconstruir
o comportamento especificado, usando os capítulos pertinentes em cada prompt.

Links continuam úteis para navegação no repositório e identificação da fonte.
A compreensão das especificações essenciais não depende de abrir esses links.
A versão de transporte é um instantâneo; o quadro de integridade identifica
as fontes usadas para produzi-la.

O texto não contém os binários PDF do corpus, pesos de embedding ou credenciais.
A seleção incorporada informa títulos, URLs, hashes, finalidade e limites dos
documentos aprovados. Provisionar esses recursos e validar sua integridade
pertence às etapas de RAG; arquivo diferente não se torna aprovado por ter o
mesmo título. Serviços/provedores continuam sujeitos ao ensaio real previsto.

As pendências pós-MVP estão no manifesto e no roteiro incorporado. A biometria
usa a instância local do GATE-08. O financeiro segue a simulação do GATE-09.
Reservas continuam opcionais e dependem do GATE-07.

Este arquivo é gerado de fontes versionadas. No projeto de origem, editar os
documentos especializados e a visão geral/roteiro, atualizar o SPEC com
`python scripts/gerar_spec.py --write` e validar com
`python scripts/gerar_spec.py --check` e
`python scripts/verificar_documentacao.py`. Fontes e cópia completa acompanham
o mesmo commit. Em outro projeto que recebeu só o SPEC, a IA pode primeiro
materializar os documentos especializados a partir de seus capítulos.
