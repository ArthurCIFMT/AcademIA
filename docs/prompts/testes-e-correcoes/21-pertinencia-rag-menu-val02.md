# Cartão 21 — Pertinência do RAG e menu móvel no VAL-02

## Tarefa

Resolver as duas pendências do [VAL-02](../../testes/val02-aceitacao-final.md)
sobre a recuperação do Assistente e a legibilidade da navegação móvel.

## Contexto e dependências

Leia [AGENTS.md](../../../AGENTS.md), [SPEC](../../../SPEC.md),
[o contrato operacional](../00-contrato-operacional.md), o
[VAL-02](../10-validacao-final/VAL-02.md) e a
[recuperação semântica](../../arquitetura/recuperacao-semantica.md).
A evidência anterior usa o acervo completo e o Edge. Os requisitos envolvidos
são RF-18, MRF02 e RNF-14, RNF-19 e RNF-20.

## Escopo permitido

- Recuperação de dúvidas em `backend/app/modules/knowledge/retrieval/`, seus
  pontos de configuração e integração direta com o Assistente, se necessários.
- Layout de navegação em `frontend/src/app/frames.css`.
- Regressões de recuperação e de navegação, evidências e documentação afetada.
  Atualize o índice, o manifesto do VAL-02 e a cópia gerada do SPEC.
- Preserve o corpus, a cota, o orquestrador de fichas, triagem, prescrições,
  rotas, perfis, dados locais e contratos vigentes. Nenhuma dependência nova.

## Critérios de aceite

1. Meça a distribuição de scores no corpus vigente com perguntas de treino
   e de outros domínios. Calibre o filtro apenas para dúvidas. Se as faixas
   se sobrepuserem, verifique a pertinência antes de enviar ao LLM.
2. Consultas sobre compiladores e outros assuntos sem apoio não fornecem
   evidências ao Assistente. Rosca bíceps, esteira e outras consultas cobertas
   continuam encontrando fontes pertinentes, inclusive em paráfrases.
3. A recuperação mantém busca vetorial, E5 e Qdrant, sem chamadas adicionais
   a modelos externos. As finalidades de ficha e triagem preservam suas regras.
4. No Edge, a 320 e 390 CSS px com texto a 200%, os rótulos cabem na navegação
   sem partir palavras, esconder conteúdo ou introduzir rolagem horizontal.
   O foco é visível. Menu, atalhos e teclado seguem funcionando.

## Testes esperados

- Em `backend/`, habilite `ACADEMIA_TEST_EMBEDDINGS_REAL=1` com PostgreSQL de
  teste e rode `pytest -o addopts='' tests/knowledge/test_retrieval.py
  tests/knowledge/test_retrieval_evaluation.py tests/ai/test_live_mvp.py
  -k 'not live_generation_publication'`, além dos testes de integração afetados.
- Em `frontend/`, rode os testes de componentes, lint, tipos e build.
  A partir da raiz, use `node docs/interface/verificar-ux02.cjs <build>
  <capturas>` para repetir a matriz visual e seu teste ampliado.
- Rode Ruff, mypy, DOC, SPEC e `git diff --check`. Registre scores,
  cobertura, escopo do reteste e limitações. Corrija falhas dentro do escopo.

## Relatório

Informe arquivos, testes reais, resultados e pendências em até oito linhas.
A entrega e a evidência ficam no mesmo commit de VAL-02.
