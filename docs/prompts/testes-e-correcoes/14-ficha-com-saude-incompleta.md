# 14 — Ficha padrão com dados de saúde incompletos

**Estado do cartão: IMPLEMENTADO.** A verificação manual usa as contas
sintéticas do AcademIA.

## Tarefa

Permitir a geração inicial por IA com informações de saúde incompletas em um
onboarding concluído. Com os demais critérios atendidos, gere a ficha padrão
com qualquer quantidade ou combinação de respostas “Não sei”, inclusive com
observações vazias. Use as informações declaradas, como objetivo, experiência e
dias de treino, e sinalize a limitação na versão publicada para o cliente e o
instrutor designado.

## Contexto e dependências

Leia [AGENTS.md](../../../AGENTS.md), [SPEC.md](../../../SPEC.md), o
[prompt mestre](../00-prompt-mestre.md), o [cartão 07](07-triagem.md),
[onboarding e triagem](../../requisitos/onboarding-e-triagem.md),
[RF-15 e RF-16](../../requisitos/requisitos-funcionais.md),
[macrorequisitos de IA](../../requisitos/macrorequisitos-ia-rag.md),
o [fluxo do RAG](../../arquitetura/rag-semantico.md) e [AI-03](../05-ia-rag/AI-03.md).
Reproduza o bloqueio atual com diferentes conjuntos de respostas `NAO_SEI`,
incluindo casos de desconhecimento parcial e total. Use um cliente elegível pela
idade, com onboarding concluído, catálogo viável e evidência geral disponível.
Este cartão revisa a regra do cartão 07 apenas para a geração inicial.

## Escopo permitido

- Em `backend/app/modules/ai/`, ajuste somente a triagem, o contexto do LLM
  e a propagação do aviso na geração inicial. O backend determina o aviso a
  partir do snapshot usado, com `NAO_SEI` preservado no resumo.
- Em `backend/app/modules/training/`, limite o ajuste à publicação e consulta
  da versão gerada. Reaproveite metadados de publicação quando compatíveis.
  Se o schema precisar mudar, acrescente uma migration em
  `database/migrations/versions/`, preservando as já aplicadas.
- Em `frontend/src/features/my-training/` e
  `frontend/src/features/training-review/`, exiba o aviso na consulta da
  versão, inclusive depois de recarregar. Use os componentes visuais existentes.
- Atualize os testes focais e as fontes afetadas de requisitos, política,
  contratos, arquitetura e os trechos conflitantes do cartão 07 e dos prompts
  de IA. Regenere a SPEC conforme o AGENTS.md na execução da mudança.
- O escopo se encerra na geração inicial e na exibição do aviso. Preserve
  chat, adaptação por condição de saúde, ficha manual, parecer, RAG, catálogo,
  provedores, orçamento de chamadas e sistema de notificações. O aviso é parte
  da ficha para os dois papéis já autorizados.

## Critérios de aceite

1. A falta de informações de saúde, por si só, deixa de bloquear a geração
   inicial. A regra vale para qualquer quantidade ou combinação de respostas
   `NAO_SEI`, inclusive quando o LLM apenas repete a incerteza já registrada.
   A ficha padrão usa treino geral. Preserve
   `NAO_SEI` no onboarding, no resumo e na auditoria. Use os valores
   declarados nas demais informações.
2. As regras vigentes para alertas graves, restrições ou eventos críticos
   declarados, contradições de dados e onboarding inválido continuam
   aplicáveis. A ausência de evidência geral ou de exercícios viáveis e uma
   falha do provedor seguem seus estados próprios. Adaptação por condição de
   saúde continua exigindo evidência pertinente.
3. O LLM gera a ficha padrão com evidências gerais do RAG e IDs do catálogo
   ativo, respeitando equipamentos e demais limites. O backend valida antes de
   publicar. A ficha fica disponível para consulta sem exigir parecer prévio.
4. A versão publicada com respostas de saúde desconhecidas mostra, em português,
   para o titular e o instrutor designado, **“Treino gerado com informações de
   saúde incompletas. A adequação ao seu caso não pôde ser verificada.”**
   Vincule o aviso à versão e preserve-o após recarga, nova autenticação ou
   edição posterior do onboarding. Versões com dados completos seguem o
   fluxo usual. Preserve o acesso por papel e vínculo e evite expor no aviso
   os dados de saúde brutos.
5. Use um cenário sintético completo como controle e variantes com uma, duas,
   três, quatro e cinco respostas “Não sei”, com observações vazias. Varie
   também quais perguntas estão desconhecidas entre casos com a mesma
   quantidade. Em todas as variantes elegíveis, verifique a publicação e
   o aviso na versão consultada. Inclua um alerta grave junto de “Não sei”
   para confirmar seu bloqueio.

## Testes esperados

Em `backend/`, use PostgreSQL isolado em `academia_test` e dublês de RAG/LLM.
Cubra a decisão em unidade, a publicação com metadado em integração e o contrato
de consulta para o titular, o instrutor designado e os papéis sem acesso.

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' tests/ai/test_triage.py tests/ai/test_triage_integration.py tests/ai/test_generation.py tests/ai/test_generation_http.py tests/ai/test_generation_contract.py
```

Em `frontend/`, confira o aviso nas duas telas e sua ausência na ficha sem
pendência de saúde. Na verificação manual, consulte a mesma versão como cliente
e instrutor usando os logins sintéticos.

```powershell
npm test -- src/features/ai-training/AITraining.test.tsx src/features/my-training/MyTraining.test.tsx src/features/training-review/TrainingReview.test.tsx src/features/training-review/AIReview.test.tsx
```

Na raiz, confira a documentação e a SPEC com os comandos do AGENTS.md.
Corrija somente ocorrências do escopo e registre pendências dos testes.

## Formato da resposta

Siga o AGENTS.md. Em até oito linhas, informe arquivos alterados, testes
executados, resultados e pendências.
