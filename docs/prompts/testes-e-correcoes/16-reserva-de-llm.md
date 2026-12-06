# 16 — Gestão de cota e reserva de LLM

**Estado do cartão: IMPLEMENTADO.** A reserva automática permanece desativada
até qualificação por etapa. A seleção explícita continua disponível para ensaios.

## Tarefa

Gerenciar a cota compartilhada, dar prioridade à geração de fichas e permitir
que o orquestrador do AcademIA escolha entre perfis gratuitos qualificados
para chat e geração inicial. Quando o provedor recusar uma chamada por cota,
tentar a mesma etapa uma única vez com o próximo perfil elegível, dentro do
prazo e do orçamento do pedido. O sistema informa a troca e registra qual
modelo produziu cada resultado.

## Contexto e dependências

Leia [AGENTS.md](../../../AGENTS.md), [SPEC.md](../../../SPEC.md), o
[prompt mestre](../00-prompt-mestre.md), a
[configuração vigente](../../requisitos/configuracao-ia-rag.md),
[orquestração](../../arquitetura/orquestracao-ia.md),
[geração persistente](../../arquitetura/geracao-persistente.md),
[AI-02](../05-ia-rag/AI-02.md), [AI-03](../05-ia-rag/AI-03.md),
[AI-06](../05-ia-rag/AI-06.md) e o [cartão 15](15-testes-onboarding-e-ia.md).
A [ADR-011](../../arquitetura/decisoes/ADR-011-amostra-real-minima.md) prevê a
troca por cota como evolução. As reservas documentadas na
[ADR-008](../../arquitetura/decisoes/ADR-008-reserva-llm-explicita.md) e na
[ADR-009](../../arquitetura/decisoes/ADR-009-gemini-api.md) são candidatas à
qualificação individual conforme AI-06.

No cartão 15, três dúvidas reais foram respondidas antes de a tentativa de
geração retornar `QUOTA_EXCEDIDA`, sem identificação da janela. Uma
[rodada histórica de AI-06](../../testes/ai06-reserva.md) confirmou limite
diário de tokens em outra execução. Use esses resultados para orientar a
instrumentação. Os [limites e cabeçalhos da Groq](https://console.groq.com/docs/rate-limits)
e as [cotas do Gemini](https://ai.google.dev/gemini-api/docs/rate-limits)
definem o que é observável de cada provedor.

## Escopo permitido

- `backend/app/modules/ai/`, contratos e testes afetados. Ajuste seleção de
  perfil, adaptadores, orçamento compartilhado, estados de execução, registro
  por tentativa e DTOs de acompanhamento. Se for necessário alterar o schema,
  crie migration nova em `database/migrations/versions/`, com teste de avanço
  sobre o esquema existente.
- Nos fluxos `DUVIDA` e `GERACAO` do frontend, ajuste somente o aviso de troca
  ou indisponibilidade e os testes relacionados. Preserve o contrato da
  adaptação, o RAG local, as regras de triagem, a validação da ficha, as
  permissões, o catálogo e o treino manual.
- Na implementação, sincronize RF-15/18 (em especial CA-15.13), MRF04/15,
  configuração de IA, ADRs,
  contratos, prompts afetados e AGENTS.md. Recompile a SPEC a partir das fontes.
  A política atual de uma tentativa ganha somente a exceção por cota deste cartão.

A [reserva Cloudflare para chat](../../requisitos/configuracao-ia-rag.md#reserva-de-chat-no-workers-ai)
foi preparada em complemento ao cartão. Teste Groq com cota recusada, Gemini
já em cota e despacho único ao Workers AI. Diferencie a cota diária de
indisponibilidade temporária. O aceite real da Cloudflare cobre apenas CHAT.

## Diagnóstico, prioridade e economia de cota

- Quando o provedor informar limites, registre por tentativa o modelo, a etapa,
  o saldo de chamadas ou tokens, a janela, o horário de renovação e o
  `Retry-After`. Distinga limite por minuto e diário apenas com evidência.
  Registre o limite como desconhecido se o 429 não indicar a causa. Use o
  prazo conhecido para espaçar chamadas; quando a cota diária acabar, aguarde
  a renovação ou use um perfil elegível com cota independente. Registre apenas
  os metadados necessários ao diagnóstico, sem credenciais ou conteúdo privado.
- Use **Groq GPT-OSS 120B para triagem e fichas** como configuração inicial.
  Após qualificar o Gemini Flash-Lite para dúvidas, use-o no chat da
  demonstração sintética para poupar a cota da Groq. Quando os dois fluxos
  dependerem do mesmo provedor, preserve o orçamento estimado para triagem
  e geração de fichas antes de admitir novas dúvidas perto do limite. A
  disponibilidade do GPT-OSS 20B como reserva depende da qualificação e da
  cota efetiva; trocar de modelo no mesmo provedor não garante outra janela.
- Mantenha um orquestrador de etapas fixas. O RAG e os embeddings continuam
  locais. Uma dúvida usa até uma etapa LLM e uma ficha inicial passa por até
  duas, triagem e geração. A chamada adicional é reservada à troca por cota. Envie
  candidatos e trechos pertinentes dentro dos tetos do perfil principal,
  preserve alertas e restrições no resumo e limite a extensão da resposta
  de acordo com a ficha acadêmica. Meça consumo por etapa antes de reduzir
  limites e verifique que a ficha ainda atende aos critérios.

## Comportamento esperado

1. Configure uma lista ordenada de perfis autorizados por etapa
   (`CHAT`, `TRIAGEM`, `GERACAO`), com provedor e modelo definidos pelo backend.
   Uma reserva entra na lista ativa depois de passar seu AI-06 na etapa
   correspondente, usando o mesmo contrato de saída e critérios de segurança.
   Comece com Groq GPT-OSS 120B como principal e qualifique uma reserva por vez.
   A configuração distingue escopo de dados de demonstração sintética e escopo
   de uso real. Use Gemini gratuito somente no escopo sintético. Credenciais
   ficam em variáveis de ambiente, separadas por provedor. Autorize somente
   perfis gratuitos e endpoints previstos no projeto.
2. Se o adaptador classificar um HTTP 429 do **provedor** como
   `QUOTA_EXCEDIDA` antes de uma resposta válida, registre a tentativa e
   selecione a próxima reserva elegível com cota disponível. Use o prazo de
   liberação informado pelo provedor quando disponível. Se faltar esse dado,
   use um intervalo configurável e registre a incerteza. A cota do próprio
   aplicativo permanece independente e não inicia troca. Perfis que compartilham
   o limite atingido ficam inelegíveis durante a mesma janela.
3. Permita **uma troca por pedido**, com até duas chamadas físicas para chat
   e até três para ficha inicial. O limite inclui chamadas recusadas. Preserve
   uma triagem concluída na mesma execução quando snapshot, política, evidências,
   autorização e catálogo seguirem válidos. Após a troca, mantenha a reserva nas
   etapas seguintes do mesmo pedido quando ela estiver qualificada para elas.
   Havendo incompatibilidade, termine a execução com o estado apropriado.
4. Antes de despachar a reserva, revalide orçamento, prazo, cancelamento,
   autorização, snapshot e fontes. Reaproveite a busca e o contexto
   minimizado da etapa quando ainda válidos. Preserve os tetos de
   contexto e de saída da demonstração. Um timeout, erro de credencial,
   JSON inválido ou outra falha técnica segue seu fluxo de erro. Bloqueio de
   saúde, ausência de evidência e catálogo inválido seguem seus estados de
   domínio. Quando a reserva também estiver indisponível, retorne erro
   controlado e mantenha a ficha vigente.
5. Congele a lista de perfis e a política de seleção com o pedido idempotente.
   Use o último saldo observado e a validade da janela para escolher o
   perfil. Reserve cada tentativa
   atomicamente, com identidade própria dentro da etapa. Registre ordem,
   provedor, modelo, limite informado e consumo observado ou desconhecido em
   cada chamada. Preserve a leitura das execuções anteriores. Replay, concorrência,
   cancelamento e reinício preservam os limites e evitam outra publicação.
   Pedidos em execução mantêm o prazo original. O acompanhamento mostra o
   modelo usado e o aviso de troca sem detalhes sensíveis da configuração.

## Critérios de aceite

| Caso | Resultado verificável |
|---|---|
| Principal disponível e qualificado | Segue por ele com os mesmos contratos e sem custo adicional de chamada. |
| Cota curta, diária ou sem causa identificada | O registro distingue o limite com evidência, mostra a espera conhecida e mantém a causa desconhecida quando os metadados forem insuficientes. |
| Chat e fichas dividem orçamento | Solicitações de dúvida próximas ao limite preservam o orçamento de triagem e geração. No perfil de demonstração com Gemini qualificado para chat, dúvidas usam sua cota e fichas usam a Groq. |
| Cota na resposta de chat | Próximo perfil elegível responde uma vez com o mesmo contexto autorizado. Tentativas e modelo final aparecem no acompanhamento. |
| Cota na triagem inicial | Uma reserva qualificada executa a triagem. Caso grave continua bloqueado. Se a triagem for elegível, a geração usa uma reserva qualificada sem nova troca. |
| Cota após triagem já concluída | Reexecuta somente a etapa de geração com contexto vigente. Publica, no máximo, uma ficha validada com parecer PENDENTE. |
| Cota local, reserva ausente ou ambas as cotas atingidas | Cota local é aplicada antes de chamar provedores. Sem reserva elegível ou após a segunda recusa, o pedido termina com estado previsível, sem afetar a ficha vigente. |
| Prazo, saída inválida, evidência ou segurança | Preserve limites e motivos vigentes. Uma falha que não seja cota do provedor não consome a reserva. Um perfil inelegível para o tipo de dado não recebe o contexto. |
| Replay, concorrência, cancelamento e retomada | A mesma chave preserva o estado e as tentativas gravadas. A reserva atômica impede despacho repetido. Cancelamento, expiração ou revogação entre o 429 e a troca impedem novo despacho. Migração preserva execuções anteriores. |
| Qualificação e consumo | Qualifique perfis em ensaios separados. Registre tentativas e modelos sem atribuir ao principal resultados da reserva. O total cabe no orçamento explícito do pedido. |

## Testes esperados

1. Use dublês nas regressões rotineiras, incluindo o cartão 15, para cobrir a
   matriz, o estado do banco e o contrato REST sem consumir cota externa.
   Simule o 429 do provedor e o 429 do aplicativo separadamente. Cubra limite
   por minuto e diário, resposta sem `Retry-After`, cota compartilhada, proteção
   do orçamento das fichas, duas recusas, concorrência, cancelamento e replay.
2. Em `backend/`, use o PostgreSQL dedicado a testes e a estratégia de
   [comandos do projeto](../../testes/comandos.md).

   ```powershell
   uv run --locked --env-file ../.env pytest -o addopts='' tests/ai/test_groq.py tests/ai/test_gemini.py tests/ai/test_execution.py tests/ai/test_execution_contracts.py tests/ai/test_generation.py tests/ai/test_generation_concurrency.py tests/ai/test_chat_concurrency.py tests/ai/test_persistence_projection.py
   ```
3. Execute os testes de acompanhamento e de chat do frontend. Verifique aviso
   de troca, modelo final, indisponibilidade e preservação da ficha. Se houver
   migration, rode também a suíte DB. Valide a SPEC e a documentação.
4. Para ativar uma reserva, use o [roteiro de AI-06](../../testes/avaliacao-ia.md)
   com um provedor fixado por ensaio, dados sintéticos e o orçamento da ADR-011.
   Depois da renovação da cota, comece o diagnóstico real pela ficha isolada,
   antes de enviar dúvidas de teste. Registre chamadas, tokens e latência.
   Essa tentativa focal complementa a qualificação de AI-06. A prova de troca
   usa 429 simulado. Registre qualidade e latência de cada provedor separadamente
   da aprovação do roteamento determinístico.

Os casos retomados e o estado da validação constam no
[registro de execução](../../testes/revisao-cota-llm-20261205.md).

## Formato da resposta

Siga o AGENTS.md. Informe arquivos alterados, testes executados, resultados
e pendências, incluindo quais reservas foram qualificadas e ativadas.
