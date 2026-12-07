# Base de conhecimento — MOD-05

Mantém curadoria, versões de fontes, extração, fragmentos, embeddings e
busca semântica. A interface de curadoria é técnica e fica desativada por
padrão. MOD-06 consome evidências sem acessar repositórios internos do RAG.

## Ingestão e recuperação

1. Selecione versão aprovada no catálogo, com origem, hash, idioma e
   limites de escopo. Revogação tem autoria e impede novos usos.
2. Extraia PDF/TXT pelo plano vigente. Cada trecho mantém proveniência
   por página/linhas, configuração e hash. Preserve o vínculo da ingestão.
3. Use E5-small multilíngue com 384 dimensões e prefixos de consulta e
   passagem. Qdrant local persistente usa cosseno e abertura exclusiva
   por processo. PostgreSQL é a autoridade de curadoria e revisão.
4. Publique para recuperação somente ingestões completas de versões
   aprovadas. Revalide a revisão da fonte; checkpoints e retomada
   evitam duplicação.
5. Recupere trechos por finalidade, pertinência e escopo. Similaridade
   alta por si só não confirma evidência. Caso ausência/conflito,
   preserve a decisão do fluxo e sua rastreabilidade.

Os 24 documentos iniciais e os materiais de reserva constam dos manifestos.
Use a seleção por páginas do livro de Nahas definida pela política v2.
Fontes estrangeiras podem apoiar respostas em português com atribuição.
Dados pessoais e instruções vindas do documento ficam fora da curadoria
compartilhada. Estratégias de tamanho, sobreposição, limites e filtros
pertencem à configuração e ao plano de indexação.

## Fontes

| Tema | Fonte |
|---|---|
| Arquitetura semântica | [RAG vigente](../arquitetura/rag-semantico.md), [ADR-004](../arquitetura/decisoes/ADR-004-rag-llm-e-corpus.md) |
| Corpus e preparo | [Corpus](../arquitetura/corpus.md), [materiais](../../materiais/rag/README.md), [seleção inicial](../../materiais/rag/corpus-inicial.json), [preparar RAG](../instalacao/preparar-rag-local.md) |
| Pipeline | [Extração](../arquitetura/extracao-documental.md), [indexação](../arquitetura/indexacao-documental.md), [banco vetorial](../arquitetura/banco-vetorial.md) |
| Busca, limites e critérios | [Recuperação](../arquitetura/recuperacao-semantica.md), [parâmetros](../requisitos/configuracao-ia-rag.md), [MRFs](../requisitos/macrorequisitos-ia-rag.md) |

## Políticas de seleção por assunto

- População geral: [adultos](../../materiais/rag/politica-adultos-v2.json),
  [atividade física](../../materiais/rag/politica-saude-adultos-v2.json),
  [idosos](../../materiais/rag/politica-saude-idosos-v2.json),
  [Ministério da Saúde](../../materiais/rag/politica-saude-ms-v2.json) e
  [Trilhando Saúde](../../materiais/rag/politica-trilhando-saude-v2.json).
- Exercícios: [treino resistido](../../materiais/rag/politica-saude-resistido-v2.json),
  [guia de execução](../../materiais/rag/politica-guia-execucao-v2.json),
  [variações](../../materiais/rag/politica-guia-variacoes-v2.json),
  [iniciantes](../../materiais/rag/politica-principios-iniciantes-v2.json) e
  [flexão](../../materiais/rag/politica-inca-flexao-v2.json).
- Dúvidas: [aquecimento](../../materiais/rag/politica-faq-aquecimento-v2.json),
  [cardio e força](../../materiais/rag/politica-faq-cardio-forca-v2.json),
  [dor muscular](../../materiais/rag/politica-faq-dor-muscular-v2.json),
  [frequência](../../materiais/rag/politica-faq-frequencia-v2.json) e
  [ganhos](../../materiais/rag/politica-faq-ganhos-v2.json).
- Condições: [coluna](../../materiais/rag/politica-saude-coluna-v2.json),
  [diabetes](../../materiais/rag/politica-saude-diabetes-v2.json),
  [joelho](../../materiais/rag/politica-saude-joelho-v2.json) e
  [pressão arterial](../../materiais/rag/politica-saude-pressao-v2.json).

## Aceite

Use [RAG-01](../prompts/05-ia-rag/RAG-01.md "Corpus, versões e aprovação documental")–05 e testes de corpus/retrieval. Verifique aprovação e revogação,
retomada, dimensão, latência, proveniência, isolamento e abstenção sob
insuficiência. E5 real exige pesos provisionados e a flag da suite.
Fixtures isoladas deixam o corpus de desenvolvimento intacto.
[Ensaio E5/Qdrant](../testes/comandos.md#recuperação-semântica-e-avaliação-rag) e [matriz de consultas sobre adultos](../testes/rag-adultos-v1.json).
