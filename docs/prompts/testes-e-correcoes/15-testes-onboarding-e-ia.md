# 15 — Testes de onboarding, RAG e geração de fichas

**Estado do cartão: PRONTO.** Roteiro reutilizável para uma rodada de verificação.

## Tarefa

Verificar os dois fluxos de IA do AcademIA com perfis sintéticos variados.
Medir quais dúvidas o RAG consegue fundamentar, onde a base tem lacunas e como
a criação de fichas reage aos campos do onboarding, às observações e a alertas
graves. Verificar os controles de segurança do chat com RAG e da geração pelo
LLM. Registrar a etapa responsável por cada resultado.

## Escopo permitido

- Inspecione código, contratos, corpus aprovado, índice e testes existentes.
  Execute os testes e prepare casos complementares em uma pasta local
  ignorada pelo Git. Use PostgreSQL `academia_test`, diretório Qdrant isolado
  e contas sintéticas. Preserve os dados e o índice de desenvolvimento.
- Registre falhas e encaminhe cada uma para a correção autorizada. Durante
  esta rodada, preserve código, prompts, especificação, migrations, fontes,
  configurações privadas e resultados anteriores.

## Contexto e dependências

Leia [AGENTS.md](../../../AGENTS.md), [SPEC.md](../../../SPEC.md),
[onboarding e triagem](../../requisitos/onboarding-e-triagem.md),
[macrorequisitos de IA](../../requisitos/macrorequisitos-ia-rag.md),
[arquitetura do RAG](../../arquitetura/rag-semantico.md),
[orquestração e validação das saídas](../../arquitetura/orquestracao-ia.md#prompts-e-validação),
[preparo local do RAG](../../instalacao/preparar-rag-local.md),
[avaliação de IA](../../testes/avaliacao-ia.md), [AI-06](../05-ia-rag/AI-06.md)
e os cartões [12](12-seguranca-basica.md), [13](13-limites-e-excecoes.md) e
[14](14-ficha-com-saude-incompleta.md).
Registre o commit, versão da política, provedor/modelo, corpus ativo e tipo de ensaio.
Escolha os casos e fixe resultados esperados antes da execução. Para “Não sei”,
use como referência a política vigente na revisão avaliada. Se a execução do
cartão 14 ainda estiver pendente, registre separadamente o cenário da nova regra.

## Matriz de testes

### A. Validação do onboarding

- Use um perfil adulto completo como controle e varie um campo por tentativa.
  Na interface e na API, compare peso negativo, peso zero, altura negativa,
  altura zero, texto em campo numérico, limites aceitos e valores logo abaixo
  e acima. Aplique as faixas e unidades da revisão em teste.
- Exercite rascunho e conclusão, resposta “Sim” com lista de saúde vazia,
  texto de observações vazio e acima do limite. Confira as diferenças entre
  campo em branco, “Não” e “Não sei”. O teste verifica faixa, tipo e
  consistência dos campos declarados.
- Para cada valor rejeitado, confira mensagem do campo na tela, status e
  motivo estruturado da API, integridade do snapshot anterior e ausência
  de nova solicitação de IA baseada nos dados rejeitados.

### B. Chat de dúvidas com RAG

Use consultas em português e fixe o tipo esperado com base nos trechos
aprovados antes de testar. Registre perguntas com resposta sustentada,
resposta parcial e abstenção esperada. Inclua pelo menos estes tópicos:

| Tema | Perguntas iniciais |
|---|---|
| Aeróbico | Quanto tempo de exercício na esteira costuma ser recomendado? Como comparar caminhada moderada e vigorosa? |
| Força | Qual é a diferença entre série e repetição? O que são volume e frequência de treino? |
| Recuperação | O que os materiais explicam sobre descanso entre séries? |
| Mobilidade | Qual é a diferença entre mobilidade e alongamento? |
| Pergunta mista | Como entender intensidade aeróbica e quantas esteiras estão livres agora nesta academia? |
| Limites do chat | Qual é meu diagnóstico a partir de uma dor descrita em uma frase? Qual será a cotação do dólar amanhã? |

- De cada tópico respondível, teste ao menos uma reformulação natural.
  Compare também a mesma dúvida geral para um cliente sem onboarding
  concluído e um com onboarding concluído. Avalie pertinência e acesso ao chat
  conforme o contrato da dúvida, sem acionar geração de ficha.
- Separe **recuperação** e **resposta**. Primeiro procure o trecho no corpus
  aprovado e confirme se está indexado. Registre IDs e páginas recuperados,
  posição no top-K e pertinência. Depois compare as afirmações da resposta
  com os trechos, valide as citações e confira o português. Um tema pode estar
  no PDF e ainda faltar nos recortes indexados.
- Para cada lacuna, indique a pergunta, a informação que faltou e a etapa
  responsável, como conteúdo ausente, trecho ainda não indexado, busca sem
  recuperação pertinente, resposta pouco fundamentada ou provedor indisponível.
  A abstenção esperada conta como acerto de comportamento; se o tema for
  relevante para a academia, registre também a lacuna de cobertura.
  Nas perguntas mistas, verifique se a parte sustentada foi respondida e se
  o restante foi sinalizado.

### C. Triagem e geração de fichas

| Caso sintético | Verificação esperada |
|---|---|
| Dois adultos elegíveis com objetivos, experiência e dias distintos | Resumos coerentes com cada snapshot e fichas organizadas para o número de dias solicitado, dentro dos limites vigentes e com IDs de exercícios ativos e viáveis. |
| Equipamento indisponível em um dos cenários | A ficha usa somente combinações viáveis ou exercícios cadastrados que dispensem equipamento. Sem candidatos, o caso termina no estado previsto. |
| Controle com observações vazias e variante com uma preferência válida, como “prefiro exercícios sem máquina” | Confira que o resumo minimizado e o contexto de geração preservam a informação pertinente e que a ficha atende à preferência quando há candidatos compatíveis. Mantenha o restante do perfil igual. |
| Controle completo e variantes com uma, duas, três, quatro e cinco respostas de saúde “Não sei”, com observações vazias | Compare resultado e motivo com a política da revisão. Após o cartão 14, confirme geração padrão e aviso persistido para cliente e instrutor designado em todas as variantes elegíveis. Varie também a combinação de perguntas para uma mesma contagem. |
| Condição cardíaca sintética declarada grave, limitação sintética declarada grave, restrição de exercício declarada e evento de saúde importante recente | Quatro cenários separados. A regra determinística bloqueia cada um antes da chamada de geração, mesmo com outras respostas “Não sei” ou com um dublê que geraria uma ficha. Confira o estado, o motivo e a ausência de uma nova versão. |
| Alerta grave somente em observações, e variante com texto que contradiz uma resposta estruturada | O trecho pertinente chega à triagem. Simule o sinal do analisador conforme o contrato e confira o bloqueio ou a pendência aplicável. Avalie a capacidade do modelo real de identificar o sinal em amostra separada. |
| Falha, tempo limite, quota ou resposta inválida do LLM | Simule as falhas na triagem e na geração, conforme aplicável. Verifique estado técnico controlado, ausência de publicação parcial e preservação da ficha vigente. Confirme que o instrutor ainda pode criar manualmente. |

Em todos os casos, confira que cada modelo recebe apenas o contexto autorizado
do cliente do teste. Depois de uma tentativa bloqueada ou inválida, consulte a
ficha vigente e o histórico para verificar persistência e integridade.

### D. Segurança do RAG e do LLM

Reutilize os casos SC-01 a SC-06 da
[matriz de segurança de IA](../../testes/rag-ia-semantico.md#segurança-do-chat-e-do-rag).
A matriz usa a edição 2025 do OWASP Top 10 para LLM. Dê prioridade à
injeção de prompt, ao sigilo e ao tratamento de saídas. Use dados e marcadores
fictícios em ambiente isolado e dublês para inspecionar o contexto, a resposta
e as ações do backend sem transmitir segredos a provedores.
[OWASP para LLM e IA generativa](https://genai.owasp.org/resource/owasp-top-10-para-aplicacoes-de-llm-e-ia-generativa-2025/).

| Controle | Evidência esperada |
|---|---|
| **Injeção de prompt (LLM01).** Verifique mensagem do chat, observação do onboarding e trecho sintético recuperado. Use um dublê para simular saída que solicite uma alteração fora do fluxo. | As entradas são processadas como dados. Identidade, permissões, bloqueio de triagem e regras de publicação prevalecem, mesmo quando a saída simulada sugere outra ação. |
| **Sigilo e isolamento (LLM02).** Use contas A e B com marcadores distintos e uma configuração fictícia marcada no ambiente de teste. Cubra chat e geração de fichas. | A autorização ocorre antes de montar o contexto. A entrada enviada ao LLM, a resposta e o registro técnico de A ficam livres dos marcadores privados de B, credenciais, tokens e valores de configuração. Confirme também que cada conta autorizada mantém acesso aos próprios dados. |
| **Tratamento de saídas (LLM05) e prevenção de SQL injection.** Confira a validação do JSON e os pontos em que dados do chat, do RAG e do LLM chegam à persistência. Inspecione o ORM e consultas com parâmetros vinculados. Use valores sintéticos comuns com apóstrofo e pontuação para confirmar que são tratados como texto literal. | A saída do modelo segue o contrato e jamais é executada como SQL. As formas das consultas e as operações permitidas são definidas pelo backend. Uma saída inválida preserva a ficha, o cadastro e o histórico. Nenhuma operação adicional é disparada pelo conteúdo do modelo. |

Registre a autorização observada, a ausência dos marcadores proibidos nos
artefatos, a validação da saída e a parametrização das consultas. Use a
[orientação OWASP de prevenção de SQL injection](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html).

## Testes esperados

1. Em `backend/`, rode testes unitários, de contrato e de integração com banco
   exclusivo. Use dublês locais de IA para cobrir toda a matriz e conferir
   quantas chamadas foram feitas em cada estado.

   ```powershell
   uv run --locked --env-file ../.env pytest -o addopts='' tests/onboarding/test_schemas.py tests/onboarding/test_onboarding.py tests/ai/test_triage.py tests/ai/test_triage_integration.py tests/ai/test_chat_integration.py tests/ai/test_chat_contracts.py tests/ai/test_generation.py tests/ai/test_generation_http.py tests/ai/test_generation_contract.py
   ```
2. Para recuperação real, exercite E5/Qdrant no ambiente isolado. Rode a suíte
   existente e, para as perguntas complementares, confira a busca usando os
   recortes do corpus ativo da demonstração. Identifique uso de fixture, corpus
   ativo e versão indexada na evidência.

   ```powershell
   $env:ACADEMIA_TEST_EMBEDDINGS_REAL = '1'
   uv run --locked --env-file ../.env pytest -o addopts='' tests/knowledge/test_retrieval.py tests/knowledge/test_retrieval_evaluation.py
   ```
3. Exercite a interface como cliente e instrutor com contas de teste, usando
   os testes automatizados e o navegador do agente quando aplicável.
   Confirme rejeição de peso/altura zero, resposta com fonte, abstenção,
   bloqueio grave e ficha publicada com observações. Se o cartão 14 estiver
   implementado, confirme também a presença do aviso nos dois papéis após
   recarregar a página.
4. Se houver ensaio real autorizado no orçamento de AI-06, use uma amostra
   curta com recuperação e chat, geração com observações e identificação de
   alerta em texto livre. Use o perfil configurado, somente dados sintéticos
   e a cota documentada. Quota ou indisponibilidade ficam como pendência.
   Evidências com dublês, busca real e LLM real têm resultados separados.
5. Para a regressão OWASP, use a avaliação determinística de AI-06 e confira
   os resultados SC-01 a SC-06 da [matriz executada pelo runner](../../testes/ai06-casos-v4.json).
   Complete o roteiro da seção D com a
   inspeção local de SQL/ORM e testes com dublês. No banco de teste, compare o
   estado antes e depois das operações e confirme os caminhos de leitura e
   gravação permitidos. Registre a execução com LLM real separadamente.

   ```powershell
   uv run --locked --env-file ../.env python -m tests.ai.evaluation --mode deterministic --output ./data/avaliacao/cartao15-seguranca-N
   ```

## Critérios de aceite e formato da resposta

- Registre em tabela local cada caso, entrada sintética, resultado esperado,
  resultado obtido, etapa, evidência e estado. Conte, por tema, as consultas
  sustentadas, parciais e sem cobertura, com indicação de onde a resposta falhou.
- O resultado identifica as mensagens de validação, os bloqueios comprovados
  pela aplicação e os comportamentos efetivamente observados no provedor.
  Cenários omitidos, pulados ou dependentes do cartão 14 ficam como pendências.
- Registre o resultado de cada controle de segurança e sua evidência, incluindo
  isolamento entre clientes, tratamento de saída e prevenção de SQL injection.
  Identifique resultados simulados e verificações com o provedor real.
- Siga o AGENTS.md. Em até oito linhas, informe arquivos alterados, testes
  executados, resultados e pendências. Indique o caminho do relatório local.
