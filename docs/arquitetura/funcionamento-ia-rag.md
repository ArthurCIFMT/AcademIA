# Funcionamento da IA e do RAG

A IA tem três usos: dúvidas dos clientes, triagem assistida do onboarding resumido
e geração/adaptação de fichas pelo LLM. Instrutor também cria manualmente e avalia
fichas posteriormente. Não restringir IA ao chat nem implementar pesquisa agentiva.

A [tabela completa dos 15 macrorequisitos](../requisitos/macrorequisitos-ia-rag.md)
contém 67 critérios identificados, com atores e módulos. O [orquestrador](rag-semantico.md)
coordena etapas fixas; [MOD-05](modulos.md) recupera conhecimento e MOD-06 usa LLM.
O livro/literatura fornece fundamentação, o catálogo fornece exercícios existentes,
e MOD-10 informa equipamentos atuais. Recuperar poucos trechos reduz contexto
comparado ao livro inteiro; desempenho depende de ensaio, não é garantido pelo RAG.

Chat: pergunta + janela curta + evidências → uma resposta com fontes.
Ficha: snapshot → resumo sem omitir alertas → regras/busca/análise de triagem →
candidatos e conhecimento especializado → uma geração → validações → publicação.
Até uma análise e uma geração no pedido de ficha, sem revisores em cadeia.
Caso bloqueado, incompleto ou adaptação sem evidência não publica; não diagnosticar.
Cliente consulta treino e conversa antes do parecer profissional. Modificações
publicadas geram versão; manter até 15 completas e a regra de rejeitadas.
Falha da IA não impede o instrutor de criar/alterar treino manualmente.

O [modelo de dados](modelo-de-dados/dados-rag-ia.md) é proposta para implementação,
derivada do MER original. O [acervo](../../materiais/rag/README.md) tem 24 documentos
selecionados para ingestão. O [preparo local](../instalacao/preparar-rag-local.md)
registra os recortes indexados e os resultados dos testes de recuperação e chat.
Na ficha, as duas buscas de geração consultam GERACAO_GERAL sobre prescrição e
descanso. Até cinco evidências fundamentam a proposta escrita pelo LLM. O chat
consulta DUVIDAS, incluindo a curadoria educacional de saúde. Essa curadoria
não serve de evidência automática para adaptar fichas por condições de saúde.
