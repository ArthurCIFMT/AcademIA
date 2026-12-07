# Preparar o RAG para revisão manual

Esta é uma operação do responsável técnico pelo sistema. O administrador da
academia recebe a base preparada e não precisa gerenciar PDFs ou indexação.
Requer PostgreSQL/migrations, identidade administrativa ativa para autoria,
arquivos de materiais/rag e pesos E5 locais verificados. Nenhum LLM é chamado.

## Execução reproduzível

Pare a API antes de abrir o mesmo diretório Qdrant. Preserve um backup local
do PostgreSQL e do armazenamento privado antes de manutenção de um ambiente
já usado. Não apague bancos, uploads ou índices para repetir a preparação.

Em backend/, usando o UUID do administrador técnico:

```powershell
uv run --locked --env-file ../.env python -m scripts.prepare_knowledge --actor UUID_DO_RESPONSAVEL
```

O comando:

1. Valida o [plano local versionado](../../materiais/rag/preparacao-local-v1.json)
   e os hashes/finalidades da seleção técnica já aprovada.
2. Importa os 37 PDFs locais, com 24 selecionados e 13 em quarentena.
   Não baixa materiais nem reaprova versões revogadas.
3. Extrai somente fontes e páginas escolhidas no plano. Nahas usa a política v2
   das páginas físicas 83, 85, 132 e 133. O Guia do Ministério da Saúde tem
   duas seleções parciais, com páginas para dúvidas aeróbicas e saúde geral.
4. Compara os recortes com hashes, páginas e offsets revisados antes de indexar.
5. Indexa por E5 local/Qdrant, com checkpoints e validação de completude.
6. Repete sem duplicar versões/ingestões/vetores. Seleção antiga gerenciada por
   este preparo e retirada do plano fica REVOGADA, com auditoria e vetores
   históricos preservados. Ingestões externas ao preparo não são alteradas.

O plano reaproveita as seleções de trechos verificadas nos ensaios de busca
e de resposta da IA. O texto dos PDFs e a origem bibliográfica permanecem
inalterados. Os dados sintéticos ficam nas suítes de teste.
[Prompt do teste de busca semântica (RAG-05)](../prompts/05-ia-rag/RAG-05.md) ·
[Prompt de avaliação da IA (AI-06)](../prompts/05-ia-rag/AI-06.md).

## Conteúdo ativo e limites

| Fonte | Finalidades indexadas | Recortes por finalidade |
|---|---|---|
| BR-RBCM-001 | Dúvidas; geração geral | 15 trechos para dúvidas e dez para geração |
| BR-NAHAS-001 | Geração geral | Cinco recortes do livro |
| INT-HEALTH-001 | Triagem | Dois recortes contextuais |
| BR-MS-001 | Dúvidas | 21 recortes sobre atividade aeróbica, saúde, início gradual e envelhecimento ativo |
| BR-EDUCAPES-EX-001 | Dúvidas | Quatro recortes de execução: flexão na parede, agachamento com cadeira como referência, rosca com pesos de mão improvisados e elevação de panturrilhas |
| BR-INCA-EX-001 | Dúvidas | Um recorte da mecânica da flexão de braços na parede |
| BR-ACADEMIA-EX-001 | Dúvidas | 30 fichas de execução do catálogo de demonstração |
| BR-ACADEMIA-EX-002 | Dúvidas | 58 fichas sobre variações, acessórios e mobilidade |
| BR-ACADEMIA-FUND-001 | Dúvidas | Três fichas sobre princípios do treino para iniciantes |
| Sínteses de saúde | Dúvidas | 25 recortes de seis referências, com páginas dos originais |
| Dúvidas de musculação | Dúvidas | 16 trechos sobre ordem do cardio, aquecimento, dor tardia, evolução e escolhas do treino |

O plano reúne 24 ingestões e 190 fragmentos ativos. O chat consulta 173;
15 são para geração geral e dois para triagem. Cada consulta recupera até
cinco trechos.
Documentos aprovados sem seleção/indexação completa continuam fora da busca.
A extração integral de parte do acervo ainda está pendente. As seleções
do guia brasileiro passaram por revisão parcial e usam páginas específicas.
[Prompt de extração dos documentos (RAG-03)](../prompts/05-ia-rag/RAG-03.md).
O livro apoia a geração; o catálogo relacional fornece exercícios/equipamentos.
Este preparo não adiciona cobertura para adaptação clínica por condição.
Ausência de evidência pertinente continua exigindo abstenção.

Depois do término bem-sucedido, reinicie a API com um worker e o frontend pelos
guias existentes. A primeira consulta pode levar mais tempo para carregar E5
em CPU; os pesos não são baixados durante uma pergunta.

## Ensaio de dúvidas sobre execução

Os [recortes de técnica](../testes/rag-tecnica-exercicios-v1.json) são limitados à
finalidade DÚVIDAS. As seleções excluem regras e duração do jogo, progressões
de séries e recomendações clínicas. As páginas físicas conferidas foram
6, 7, 10 e 11 de *Trilhando Saúde*, e 19 da cartilha do INCA.

Em 6 de dezembro de 2026, PostgreSQL de teste, E5 local e Qdrant temporário
preservaram as seis ingestões anteriores e elevaram o total de 28 para 33
fragmentos. O limite permaneceu em cinco trechos por consulta. Cinco perguntas
de técnica e três controles (volume, frequência e esteira) recuperaram o trecho
esperado. A latência p95 da recuperação na amostra (n=8) foi de 274 ms.

Em quatro chamadas com dados sintéticos, o Gemini respondeu em português a
perguntas sobre rosca, agachamento, flexão na parede e panturrilhas. A resposta
sobre rosca incluiu um lembrete de onboarding desnecessário para a pergunta.
Os resultados dizem respeito aos movimentos e variantes conferidos neste ensaio.

Após backup privado do PostgreSQL, do índice e do armazenamento RAG, a seleção
foi aplicada ao ambiente local. O índice ficou com oito ingestões e 33 trechos
ativos. As oito consultas de conferência localizaram a evidência esperada, com
p95 de 117 ms nesta amostra local.

## Ampliação do acervo de dúvidas

A [seleção de 91 novos recortes](../testes/rag-acervo-exercicios-v2.json)
cobre os 30 exercícios do catálogo de demonstração, 58 variações e três
princípios de treino. As fichas das variações explicam os movimentos. A consulta
de disponibilidade do inventário pertence ao módulo de equipamentos.

No ensaio com dados sintéticos, E5 e Qdrant locais, a recuperação retornou o
trecho esperado para os 30 exercícios da lista. Encontrou também
9 de 9 consultas com variações de nome ou conceitos e
manteve os 4 controles de volume, frequência, esteira e descanso.
O p95 da recuperação nessa amostra foi de 147 ms, com meta de 2000 ms.
Na primeira rodada com Gemini, 5 de 6 consultas sintéticas tiveram resposta
válida com citação. A consulta sobre a cadeira extensora recuperou a fonte
esperada, mas retornou indisponibilidade do provedor no chat. Uma repetição isolada dessa pergunta respondeu com citação.

A aplicação do acervo ao ambiente local foi precedida por backup do banco e do
RAG. As oito ingestões anteriores foram preservadas e três foram adicionadas.
Na conferência local, as 43 consultas encontraram o trecho esperado com
p95 de 232 ms. Uma conferência extra do rótulo Abdominais
retornou quatro variações no top-5. A suíte de preparo e recuperação passou com 21 testes.

## Ampliação das dúvidas sobre saúde e musculação

A [seleção ampliada](../testes/rag-saude-musculacao-v1.json) acrescenta 49
recortes à finalidade DUVIDAS. As seis sínteses tratam de hipertensão, lombalgia
crônica primária, dor patelofemoral, diabetes tipo 2, atividade física para
adultos e fortalecimento e equilíbrio em idosos. Os testes usam E5/Qdrant
locais e perguntas sintéticas. Nos cinco primeiros resultados apareceram as
evidências esperadas em 43 controles anteriores e 18 novas perguntas.
Os três perfis avaliados de geração recuperaram a mesma evidência de prescrição
e descanso. O p95 de recuperação do chat na amostra foi de 466 ms.
Esse ensaio mede recuperação e escopo. A resposta final do LLM não foi exercitada.

A ampliação foi aplicada ao ambiente de desenvolvimento após backup do banco e
do RAG. O índice local preservou os 124 trechos existentes e as 61 consultas
encontraram os recortes esperados. O p95 local foi de 192 ms.
A suíte oficial de preparo e recuperação passou com 21 testes.

## Perguntas frequentes sobre musculação

A [seleção de perguntas frequentes](../testes/rag-duvidas-musculacao-v1.json)
acrescenta 17 trechos para DUVIDAS. Um trecho complementa o tema de frequência
da revisão brasileira. As quatro sínteses em português tratam de sequência
entre aeróbico e musculação, aquecimento, alternativas de treino, dor muscular
tardia e evolução, com referência à página dos originais. As sínteses descrevem
evidência geral e os limites das populações estudadas.

Na comparação com embeddings reais, o trecho esperado apareceu nos cinco
primeiros resultados nas 61 consultas de regressão e nas 12 novas perguntas.
As duas buscas de geração conservaram as evidências nos três perfis sintéticos.
O ensaio verificou recuperação, sem chamada externa ao LLM.

Após backup privado, a aplicação preservou os 173 recortes anteriores e
confirmou as 73 buscas no índice de desenvolvimento. O p95 local das buscas foi de 341 ms.
A suíte de preparo e recuperação passou com 21 testes.

## Ensaio real do chat de dúvidas

Em 6 de dezembro de 2026, quatro consultas sintéticas ao acervo de 190 trechos
retornaram respostas informativas com citações aceitas pelo backend. A busca de
conferência recuperou a fonte esperada para aquecimento no agachamento, troca
do leg press, ordem da esteira e dor muscular tardia. Na pergunta sobre esteira, a resposta
generalizou uma vantagem observada na força dinâmica das pernas em adultos
saudáveis. A precisão dessa resposta fica registrada para a regressão.

O ensaio usou duas chamadas à Groq, uma ao Gemini e uma à Cloudflare. No perfil
sintético, a Cloudflare respondeu após uma recusa HTTP 429 simulada da Groq e
cota do Gemini marcada como esgotada. O replay recuperou o resultado sem novo
despacho. Passaram 54 testes unitários e cinco de integração separados das chamadas reais.

## Área técnica opcional

Na execução comum, mantenha `ACADEMIA_CORPUS_HTTP_ENABLED=false` no backend e
`VITE_CORPUS_MAINTENANCE_ENABLED=false` no frontend. Não há menu RAG na rotina
administrativa; a API de curadoria responde 404 e não aparece no OpenAPI.
Essas opções não desabilitam recuperação, chat ou geração.

Somente para manutenção, o desenvolvedor pode ativar ambas e reiniciar os
processos. A tela fica em /tecnico/corpus; ainda exige administrador ativo,
origem e CSRF. O endereço administrativo antigo redireciona para a área técnica.
Não é criado um novo cargo nem concedida curadoria automática a instrutores.
Importar pela tela continua sendo distinto de extrair e indexar offline.

## Roteiro de teste manual

1. Abra a conta do cliente pelo convite do Mailpit e entre com sua senha.
2. No assistente, pergunte sobre volume, frequência, intervalo, cadência ou
   duração de caminhada/corrida/esteira como atividade aeróbica geral para adultos.
   Confira a explicação em português e as fontes/páginas oferecidas.
3. Complete o onboarding e confira que dados ausentes/desconhecidos não viram
   respostas saudáveis automaticamente. Caso grave continua bloqueado.
4. Solicite uma ficha uma única vez; confira equipamentos, persistência e parecer
   pendente. A consulta não depende de aceite prévio do instrutor.
5. Em caso de quota/erro, observe a mensagem e evite reenvios repetidos.
   A criação manual pelo instrutor permanece disponível.

O [registro do preparo local](../testes/preparacao-rag-local-20261119.md)
separa busca real, testes controlados e eventual chamada ao provedor.
