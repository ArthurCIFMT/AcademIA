# Materiais para o RAG do AcademIA

Esta pasta reúne as fontes que o Assistente consulta para fundamentar
dúvidas e apoiar a geração de treinos. A tabela identifica cada arquivo,
sua finalidade e sua licença. Para preparar as fontes no sistema, use a
opção de base de conhecimento no instalador ou siga o guia de preparo.

**Para usar o site** · [Instalação guiada](../../docs/instalacao/instalacao-compose.md#instalação-guiada-no-windows) · [Manual de operação](../../docs/operacao/README.md)

O acervo reúne **37 PDFs e 1.332 páginas físicas**. O manifesto separa
24 fontes selecionadas para preparo e 13 em reserva. No fluxo de RAG, sigla
de *geração aumentada por recuperação*, o sistema transforma recortes em
um índice pesquisável e consulta esse índice ao responder. Os modelos de
IA usados pelo sistema já vêm treinados.
[Guia de preparo](../../docs/instalacao/preparar-rag-local.md) ·
[Como a IA usa as fontes](../../docs/arquitetura/funcionamento-ia-rag.md).

## Arquivos

| ID | Material e edição | Papel na coleção | Licença identificada |
|---|---|---|---|
| BR-ACADEMIA-FAQ-CARDIO-FORCA | [Cardio e musculação na mesma sessão](documentos/academia-musculacao-cardio-forca-ptbr-v1.pdf) | Síntese de INT-SPMED-002 para dúvidas. | CC-BY-4.0 |
| BR-ACADEMIA-FAQ-DOR-MUSCULAR | [Dor muscular após o treino](documentos/academia-musculacao-dor-muscular-ptbr-v1.pdf) | Síntese de INT-JFMK-001 para dúvidas. | CC-BY-4.0 |
| BR-ACADEMIA-FAQ-GANHOS | [Como acompanhar ganhos de força e músculo](documentos/academia-musculacao-ganhos-ptbr-v1.pdf) | Síntese de INT-CELLS-001 para dúvidas. | CC-BY-4.0 |
| BR-ACADEMIA-FAQ-AQUECIMENTO | [Aquecimento e escolhas do treino](documentos/academia-musculacao-aquecimento-ptbr-v1.pdf) | Síntese de INT-SPMED-001 para dúvidas. | CC-BY-4.0 |
| INT-SPMED-002 | [The Role of Intra-Session Exercise Sequence in the Interference Effect: A Systematic Review with Meta-Analysis](documentos/sportsmed-ordem-cardio-musculacao-2018.pdf) | Original de referência das sínteses. | CC-BY-4.0 |
| INT-JFMK-001 | [Eccentric Exercise and Muscle Damage: An Introductory Guide](documentos/jfmk-dor-e-exercicio-excentrico-2026.pdf) | Original de referência das sínteses. | CC-BY-4.0 |
| INT-CELLS-001 | [From Mechanical Loading to Human Skeletal Muscle Hypertrophy: Biosynthetic Scaling as an Integrative Model of Protein Accretion](documentos/cells-hipertrofia-e-adaptacao-2026.pdf) | Original de referência das sínteses. | CC-BY-4.0 |
| BR-ACADEMIA-SAUDE-PRESSAO | [Exercício e hipertensão arterial](documentos/academia-saude-pressao-ptbr-v1.pdf) | Síntese em português do documento BR-SBC-001. | CC-BY-4.0 |
| BR-ACADEMIA-SAUDE-COLUNA | [Exercício e lombalgia crônica primária](documentos/academia-saude-coluna-ptbr-v1.pdf) | Síntese em português do documento INT-WHO-001. | CC-BY-NC-SA-3.0-IGO |
| BR-ACADEMIA-SAUDE-JOELHO | [Exercício e dor patelofemoral](documentos/academia-saude-joelho-ptbr-v1.pdf) | Síntese em português do documento INT-FRONT-001. | CC-BY-4.0 |
| BR-ACADEMIA-SAUDE-DIABETES | [Exercício e diabetes tipo 2](documentos/academia-saude-diabetes-ptbr-v1.pdf) | Síntese em português do documento INT-IJERPH-001. | CC-BY-4.0 |
| BR-ACADEMIA-SAUDE-ADULTOS | [Atividade física para adultos](documentos/academia-saude-adultos-ptbr-v1.pdf) | Síntese em português do documento BR-RBAFS-001. | CC-BY-4.0 |
| BR-ACADEMIA-SAUDE-IDOSOS | [Fortalecimento e equilíbrio em idosos](documentos/academia-saude-idosos-ptbr-v1.pdf) | Síntese em português do documento BR-RBAFS-002. | CC-BY-4.0 |
| BR-ACADEMIA-EX-001 | [Execução dos exercícios do catálogo](documentos/academia-guia-execucao-catalogo-ptbr-v1.pdf) | Técnica dos 30 movimentos do catálogo de demonstração. | CC-BY-SA-4.0 |
| BR-ACADEMIA-EX-002 | [Variações de exercícios](documentos/academia-guia-variacoes-ptbr-v1.pdf) | Técnica de 58 variações e complementos. | CC-BY-SA-4.0 |
| BR-ACADEMIA-FUND-001 | [Princípios de treino para iniciantes](documentos/academia-leitura-treino-iniciantes-ptbr-v1.pdf) | Síntese de Silva e Abreu sobre sobrecarga, especificidade e ordem. | CC-BY-NC-4.0 |
| BR-EDUCAPES-EX-001 | [Trilhando Saúde](documentos/educapes-trilhando-saude-2020.pdf) (2020) | Técnica inicial de quatro exercícios no chat. | CC-BY-NC-SA-3.0-BR |
| BR-INCA-EX-001 | [Atividade física](documentos/inca-atividade-fisica-2025.pdf) (2025) | Mecânica da flexão na parede. | CC-BY-NC-SA-4.0 |
| BR-MS-001 | [Guia de Atividade Física para a População Brasileira](documentos/ms-guia-atividade-fisica-2021.pdf) (2021) | Recomendações populacionais e contexto brasileiro. | CC-BY-NC-SA-4.0 |
| BR-MS-002 | [Guia de Atividade Física para a População Brasileira: recomendações para gestores e profissionais de saúde](documentos/ms-recomendacoes-gestores-profissionais-2021.pdf) (2021) | Apoio à comunicação e promoção de atividade física. | CC-BY-NC-SA-4.0 |
| BR-RBAFS-001 | [Atividade física para adultos: Guia de Atividade Física para a População Brasileira](documentos/rbafs-atividade-fisica-adultos-2021.pdf) (2021) | Fundamentação e metodologia das recomendações para adultos. | CC-BY-4.0 |
| BR-RBAFS-002 | [Atividade física para idosos: Guia de Atividade Física para a População Brasileira](documentos/rbafs-atividade-fisica-idosos-2021.pdf) (2021) | Contexto populacional e fundamentação das recomendações para idosos. | CC-BY-4.0 |
| BR-RBCM-001 | [Variáveis da prescrição de treinamento resistido aplicadas a hipertrofia muscular: uma revisão narrativa](documentos/rbcm-variaveis-treinamento-resistido-2022.pdf) (2022; publicação online em 2023) | Material complementar em português sobre variáveis da prescrição. | CC-BY-NC-4.0 |
| BR-SBC-001 | [Diretriz Brasileira de Hipertensão Arterial – 2025](documentos/sbc-hipertensao-arterial-2025.pdf) (2025) | Referência clínica para futura seleção de trechos sobre exercício e risco. | CC-BY-4.0 |
| BR-SBC-002 | [Diretriz Brasileira de Reabilitação Cardiovascular – 2020](documentos/sbc-reabilitacao-cardiovascular-2020.pdf) (2020) | Referência de avaliação e limites em contexto de reabilitação. | CC-BY-4.0 |
| INT-ACSM-001 | [Posicionamento ACSM: prescrição de treino resistido](documentos/acsm-prescricao-treino-resistido-2026.pdf) (2026, inglês) | Overview de revisões para adultos saudáveis; 22 páginas. | CC-BY-NC-ND-4.0 |
| INT-BJSM-001 | [Prescrição de força e hipertrofia](documentos/bjsm-prescricao-forca-hipertrofia-2023.pdf) (2023, inglês) | Revisão sistemática/metanálise em rede; 12 páginas. | CC-BY-NC-4.0 |
| INT-SPMED-001 | [No Time to Lift?](documentos/sportsmed-treino-eficiente-2021.pdf) (2021, inglês) | Revisão narrativa sobre organização e tempo de treino; 17 páginas. | CC-BY-4.0 |
| INT-WHO-001 | [Diretriz OMS: lombalgia crônica primária](documentos/who-lombalgia-cronica-2023.pdf) (2023, inglês) | Contexto específico de adultos e cuidados primários/comunitários; 274 páginas PDF. | CC-BY-NC-SA-3.0-IGO |
| INT-FRONT-001 | [Exercícios extensores e dor patelofemoral](documentos/frontiers-dor-patelofemoral-2025.pdf) (2025, inglês) | Revisão sistemática e síntese; 11 páginas. | CC-BY-4.0 |
| INT-MEDICINA-001 | [Manejo conservador do manguito rotador](documentos/medicina-manguito-rotador-2026.pdf) (2026, inglês) | Revisão narrativa/proposta de protocolo; 16 páginas. | CC-BY-4.0 |
| INT-IJSPT-001 | [Revisão biomecânica do agachamento](documentos/ijspt-biomecanica-agachamento-2024.pdf) (2024, inglês) | Comentário clínico; nível de evidência 5 declarado; 12 páginas. | CC-BY-NC-4.0 |
| INT-HEALTH-001 | [Triagem pré-participação e Get Active Questionnaire](documentos/healthcare-triagem-preparticipacao-2024.pdf) (2024, inglês) | Revisão contextual de Singapura; 11 páginas. | CC-BY-4.0 |
| BR-SBC-003 | [Cardiologia do esporte e exercício](documentos/sbc-cardiologia-esporte-2019.pdf) (2019, português) | Diretriz com avaliação pré-participação; 43 páginas. Conferir atualizações. | CC-BY-4.0 |
| INT-FRONT-002 | [Prescrição em diferentes populações clínicas](documentos/frontiers-prescricao-populacoes-clinicas-2026.pdf) (2026, inglês) | Revisão narrativa, incluindo diabetes; 25 páginas. | CC-BY-4.0 |
| INT-IJERPH-001 | [Exercício comunitário em adultos com DM2](documentos/ijerph-exercicio-diabetes-tipo2-2024.pdf) (2024, inglês) | Revisão sistemática/metanálise; 14 páginas. | CC-BY-4.0 |

[Catálogo completo](catalogo.json): autoria, edição, DOI/ISBN, URLs de origem e de
download, licença/evidência, idioma, tamanho, número de páginas, SHA-256 e limitações.
[Referências complementares e lacunas](referencias-complementares.md): outras fontes
localizadas e temas que ainda precisam ser cobertos.

## Técnica de exercícios para dúvidas

- *Trilhando Saúde* (UNCISAL, 2020) sustenta os recortes de rosca de bíceps com pesos
  de mão improvisados, agachamento com cadeira como referência, flexão na parede
  e elevação de panturrilhas. [Obra e licença no eduCAPES](https://educapes.capes.gov.br/handle/capes/568343)
- A cartilha *Atividade física* (INCA, 2ª edição, 2025) complementa a descrição da
  flexão de braços na parede. [PDF oficial](https://ninho.inca.gov.br/jspui/bitstream/123456789/17735/1/Cartilha_Atividades_Fisicas_web_300925.pdf)

O [registro dos cinco recortes](../../docs/testes/rag-tecnica-exercicios-v1.json)
informa páginas físicas, offsets e hashes. Veja o
[preparo e o ensaio de recuperação](../../docs/instalacao/preparar-rag-local.md#ensaio-de-dúvidas-sobre-execução).

A ampliação reuniu dois guias em português brasileiro com referências por exercício.
Eles usam [Exercícios Físicos BD PT-BR e free-exercise-db](https://github.com/gugeldev/exercicios-bd-ptbr/)
e [Tamadu e wger](https://tamadu.app/pt/usar-os-dados-de-exercicios/), com identificadores
e créditos nas fichas. O terceiro guia adapta a
[revisão de Silva e Abreu para iniciantes](https://www.rbpfex.com.br/index.php/rbpfex/pt_BR/article/view/2083).
A [seleção da ampliação](../../docs/testes/rag-acervo-exercicios-v2.json) registra as
páginas, os recortes e os hashes usados na ingestão.

## Proveniência e reprodução

Os PDFs estão completos, sem tradução, edição, recorte ou conversão. O nome local
foi simplificado; direitos e avisos dos autores/editoras permanecem nos arquivos.
As cópias vêm da BVS do Ministério da Saúde, dos periódicos, da SciELO, da OMS/IRIS
e do serviço oficial PMC Cloud. [Metadados originais de distribuição](metadados/)
registram licença, versão e estado observado dos cinco itens obtidos por PMC Cloud.

Cada obra mantém sua própria licença. Os dois guias do Ministério da Saúde usam
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/);
a revisão da RBCM usa [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
As demais licenças e uma divergência de rotulagem no portal SciELO da diretriz de
reabilitação estão registradas no catálogo. Esta coleção é acadêmica e não comercial.
A organização da pasta não altera a licença de nenhuma obra nem atribui endosso
dos autores ao sistema.

O posicionamento ACSM tem cláusula ND: foi arquivado integralmente, sem alterações.
Seu futuro uso, tradução ou adaptação no pipeline exige avaliação das condições
da licença; presença no acervo não concede autorização automática para qualquer
transformação. A OMS usa licença IGO própria. O catálogo identifica esses casos.

## O que foi conferido nesta coleta

- A coleta original reuniu dezoito PDFs e a inclusão inicial do livro levou a dezenove.
  Assinatura PDF válida e abertura pelo leitor conferidas.
- Contagem de páginas, tamanho e SHA-256 de cada arquivo.
- Títulos e capas renderizadas, além de amostras de texto/expediente/licenças.
- Texto extraível: a ampliação conferiu todas as páginas quanto a extração vazia,
  sem certificar ordem de leitura ou fidelidade de todas as tabelas/unidades.
- Links bibliográficos e indicação expressa de licença nas fontes consultadas.
- MD5 dos cinco downloads PMC Cloud conferidos contra o metadado do distribuidor;
  SHA-256 de todos os arquivos registrado no catálogo.

Os guias do Ministério possuem contagem física diferente da ficha catalográfica:
52 versus 54 e 20 versus 18 páginas. O catálogo registra as contagens reais dos
arquivos recebidos; isso não foi tratado como autorização para editar os PDFs.
A RBCM usa fascículo de 2022 e registra publicação online em 2023.
Na OMS, o arquivo tem 274 páginas físicas; a indicação editorial de 242 páginas
não inclui todos os elementos pré-textuais. Páginas PDF 19, 29 e 273 possuem pouco
ou nenhum texto extraível e foram conferidas visualmente, sem editar o original.

## Limites desta seleção

A seleção técnica do protótipo foi delegada pelo responsável; não exige revisão
médica externa. Não houve revisão científica integral de todas as obras.
Os documentos têm públicos e níveis de evidência diferentes.
Uma revisão narrativa não tem o mesmo papel de uma diretriz. Os artigos da RBAFS
fundamentam o guia brasileiro e não são evidências totalmente independentes dele.

Há cobertura bibliográfica inicial de atividade física, força/hipertrofia,
organização do treino, lombalgia crônica primária, dor patelofemoral, manguito
rotador, biomecânica do agachamento, triagem e diabetes tipo 2. Isso não constitui
cobertura suficiente para toda patologia ou exercício. Catálogo e ensaios possuem entregas próprias no manifesto; a coleta bibliográfica
isolada não os substitui. Regras de triagem e casos esperados
foram definidos documentalmente na preparação,
além da revisão de atualizações, conflitos e adequação ao público. As diretrizes
clínicas incluem temas de diagnóstico/medicação que não se confundem com orientação
de treino de academia.

O título de um artigo, número de páginas e similaridade vetorial não comprovam
uma adaptação. Cada adaptação por saúde precisa de suporte pertinente efetivamente
recuperado do corpus aprovado, conforme RF-15/RF-19 e MRF11. Revisões narrativas,
comentários e diretrizes têm papéis distintos; fontes podem compartilhar estudos.

O catálogo atual registra 24 documentos selecionados tecnicamente para ingestão
e 13 em reserva; conferir [manifesto inicial](corpus-inicial.json). A seleção
não significa chunks/índice prontos nem qualidade de geração comprovada.

## Saúde e musculação para dúvidas

A seleção acrescenta 17 recortes do Guia do Ministério da Saúde e sete da
revisão de treinamento resistido. As seis sínteses em português acrescentam 25 recortes de fontes locais. A
[seleção rastreável](../../docs/testes/rag-saude-musculacao-v1.json) registra
os intervalos extraídos e as páginas dos PDFs originais das sínteses. A página
citada pelo chat é a da versão indexada e o link abre a referência original.
As sínteses se destinam a dúvidas gerais, com o escopo da população e a certeza
da evidência de cada fonte. Triagem e adaptação mantêm as regras existentes.

## Aquecimento, cardio e resposta ao treino

A [seleção para perguntas de musculação](../../docs/testes/rag-duvidas-musculacao-v1.json)
liga recortes sobre aquecimento, ordem do cardio, dor muscular tardia, progresso
e escolhas de exercícios às páginas das fontes originais. O catálogo preserva
três artigos abertos novos e quatro sínteses em português, uma das quais usa
uma revisão já no acervo. A seleção também reaproveita um trecho brasileiro
sobre frequência. O teste de recuperação usa perguntas em português.

## Uso no fluxo vigente de IA

O acervo apoia dúvidas, triagem de onboarding resumido e geração com conhecimento
especializado; a abordagem atual é [RAG semântico](../../docs/arquitetura/rag-semantico.md).
Não remover automaticamente referências de saúde ou exercícios: avaliar trechos
pertinentes por finalidade e manter pendentes fora do índice ativo. Livro/material
de exercícios segue a seleção registrada abaixo. O catálogo em PostgreSQL identifica
os exercícios e equipamentos. Os recortes de execução para dúvidas têm escopo
limitado aos movimentos e variantes descritos em suas fontes.

## Corpus inicial definido

A seleção vigente está em [corpus-inicial.json](corpus-inicial.json) e no catálogo:
24 documentos aprovados tecnicamente para ingestão do protótipo. Outros 13 seguem
em quarentena. Não confundir seleção com chunks/índice pronto
ou qualidade de geração comprovada. O material especializado inicial é esse
conjunto. A referência em livro foi escolhida posteriormente, conforme abaixo.
[RAG-01](../../docs/prompts/05-ia-rag/RAG-01.md "Corpus, versões e aprovação documental") importa aprovação/proveniência;
[RAG-03](../../docs/prompts/05-ia-rag/RAG-03.md "Extração PDF e TXT com proveniência")/04 validam extração/indexação e [RAG-05](../../docs/prompts/05-ia-rag/RAG-05.md "Recuperação, citações e avaliação vetorial") mede recuperação.

## Livro de apoio escolhido

Por delegação expressa do responsável, foi selecionado o livro de Markus Vinicius
Nahas, Atividade Física, Saúde e Qualidade de Vida: Conceitos e Sugestões para um
Estilo de Vida Ativo, 7ª edição (2017), em português. O autor o disponibiliza
[gratuitamente via SBAFS](https://markusnahas.blogspot.com/2017/11/esta-disponivel-setima-edicao-2017.html).
[Referência e SHA-256](livro-de-apoio.json) registram o download oficial, capítulos
prioritários (4: força/mobilidade; 6: orientações de exercícios) e limitações.

É apoio geral, complementado pelos artigos especializados. IDs e recursos vêm
do catálogo, e adaptação por saúde exige evidência pertinente. Na preparação inicial, avisos de fontes CFF impediram a ativação.
A correção usa fontTools e uma política explícita para as páginas físicas
83, 85, 132 e 133, conferidas visualmente; a numeração impressa é distinta.
O arquivo oficial possui 354 páginas físicas, embora a ficha catalográfica declare 362.
O Git guarda agora o PDF original completo, referência, hash, política e seleção;
a extração integral permanece pendente por ilegibilidade da página 8 (sumário).
O catálogo preserva os PDFs originais e suas referências bibliográficas.

A seleção técnica de 2026-11-12 acrescentou INT-HEALTH-001 apenas para TRIAGEM.
Os recortes revisados e os limites estão na [preparação do AI-06](../../docs/testes/preparacao-ai06.md).
Essa preparação não resolveu as demais extrações pendentes; o escopo parcial
do livro é explicitado a seguir.

O livro Nahas agora integra o catálogo como BR-NAHAS-001: preservado integralmente,
com extração/indexação apenas das páginas explicitamente revisadas, conforme
[correção do AI-06](../../docs/testes/ai06-correcao-fundamentacao.md). A página 8
continua pendente na extração integral. A seleção vigente tem 24 documentos
e 13 em reserva; seleção não significa indexação integral ou validação clínica.

## Prompts citados

- [Avaliação automatizada da IA (AI-06)](../../docs/prompts/05-ia-rag/AI-06.md)
