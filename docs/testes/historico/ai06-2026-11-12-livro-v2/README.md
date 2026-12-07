# Ensaio com o livro e explicação ainda livre

Esta rodada histórica testou a geração de fichas usando o livro de
educação física. Use os relatórios para verificar a origem do resumo
automático que hoje acompanha a ficha.
[Decisão sobre livro e fundamentação](../../../arquitetura/decisoes/ADR-007-livro-e-fundamentacao.md) ·
[Avaliação acadêmica aprovada](../../ai06-enxuto.md).

**Para usar o site** · [Instalação guiada](../../../instalacao/instalacao-compose.md#instalação-guiada-no-windows) · [Manual de operação](../../../operacao/README.md)

Rodada real-01 desta correção: 27 casos tecnicamente atendidos.
O livro foi recuperado e títulos vieram em português, mas a revisão detectou
justificativas inventadas no texto livre, incluindo confusão entre séries e
sessões em L18. Esta rodada não aprovou [AI-06](../../../prompts/05-ia-rag/AI-06.md "Avaliação automatizada da IA").
A correção posterior apresenta resumo factual produzido pelo backend a partir
da ficha validada. O plano continua proposto pelo LLM. A rodada posterior
precisa ser avaliada novamente, sem aproveitar esta como aceite.

A rodada com apresentação factual foi interrompida pela cota gratuita em L14,
conforme [relatório](interrompido-com-apresentacao.json). A [retomada explícita](retomada-com-apresentacao.json)
produziu duas recusas indevidas de perfis completos (L15/L17): 6/8 fichas elegíveis,
abaixo da meta 0,8. Não compõe aceite. O prompt v3 esclarece a regra de lacunas
sem mudar os casos ou suprimir alertas; seus resultados são avaliados novamente.
