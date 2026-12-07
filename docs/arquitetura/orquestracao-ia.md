# Orquestração fixa da IA — AI-02

## Entrega e fronteira

MOD-06 fornece schemas JSON/Pydantic, prompts internos academia-ia-v1, orquestrador,
adaptador HTTP Groq e pontes para a triagem, catálogo e recuperação existentes.
[Contrato JSON](../requisitos/schemas/execucao-ia-v1.schema.json),
[configuração](../requisitos/configuracao-ia-rag.md) e
[triagem](triagem-academica.md) integram esta entrega.

[AI-02](../prompts/05-ia-rag/AI-02.md "Schemas, prompts de execução da IA e orquestrador") não publica fichas, não cria migrations e não ativa uma rota pública de
execução com estado volátil. O construtor Orchestrator exige explicitamente quatro
portas: ContextPort, EvidencePort, LLMPort e StatePort. Não há store de produção
em memória. [AI-03](geracao-persistente.md) implementou estado/consumo durável,
recuperação segura de execuções interrompidas e publicação pelo serviço de
MOD-04. A [interface de geração](../prompts/05-ia-rag/AI-04.md) e o
[chat e adaptação](chat-e-adaptacao.md) completam os fluxos. A rota GET de
preparação é somente leitura e dispensa chamadas ao LLM.

## Fluxo determinístico

| Finalidade | Sequência | Chamadas LLM no fluxo normal |
|---|---|---|
| DUVIDA | contexto próprio → busca DUVIDAS → resposta → validação | 1 CHAT |
| GERACAO | preparação → busca TRIAGEM → análise → busca GERACAO_GERAL → geração → validação | 1 TRIAGEM + 1 GERACAO |
| ADAPTACAO | mesma sequência da geração, com versão-base autorizada e pedido explícito | 1 TRIAGEM + 1 GERACAO |

A [política de cota](#cota-compartilhada-e-troca-por-provedor) admite uma
chamada física adicional, quando a troca é elegível.

Bloqueio determinístico ou dados insuficientes terminam antes de buscar/chamar o
modelo. Casos desconhecidos não se tornam saudáveis por ausência de dados. O
analista LLM pode acrescentar alerta/lacuna; nunca remover a regra acadêmica.
A política v3 admite respostas de saúde desconhecidas na geração inicial,
preserva a triagem de alertas e sinaliza a incerteza na versão publicada.
Relato novo relevante sinaliza atualização confirmada do onboarding, sem alterar
cadastro pelo chat. Adaptação exige leitor autorizado da versão-base; sem ele,
encerra por insuficiência. A [publicação da adaptação](chat-e-adaptacao.md)
segue o contrato de versão de [AI-05](../prompts/05-ia-rag/AI-05.md "Chat e adaptação versionada do treino").

A ponte PostgresContext usa serviços públicos de autorização, triagem e catálogo,
com sessões curtas. Papéis vigentes e designação são conferidos; instrutor
designado pode preparar geração, mas não ler o chat privado do cliente. O resumo
e os candidatos vêm do backend, não de IDs ou sinais fornecidos pelo usuário.
Antes/depois de cada etapa, revalidar permissão, snapshot, regras e recursos.
Mudança relevante interrompe a execução e exige nova solicitação.

RagEvidence chama Retriever de [RAG-05](../prompts/05-ia-rag/RAG-05.md "Recuperação, citações e avaliação vetorial"), separando as finalidades. Revalida ingestões
concluídas, espaço vetorial e versão/revisão documental ainda aprovada por serviços
públicos de MOD-05. Cache não dispensa revalidação. Para condição de saúde declarada,
exigir escopo condição/população/intervenção resolvido pelo backend para o conjunto
completo de restrições (não selecionar somente uma condição favorável) e suporte
PERTINENTE de RAG-05; sem mapeamento/evidência ou com conflito, abster-se.
Similaridade alta isolada não prova suporte. Não há planner, navegação, ferramentas
escolhidas pelo modelo, revisor LLM ou busca iterativa.

## Prompts e validação

Prompts em app/modules/ai/prompts/v1.py separam instruções de sistema e um objeto
dados_nao_confiaveis contendo pergunta, histórico limitado, resumo minimizado,
candidatos e trechos aprovados. Não enviar IDs de cliente/snapshot, livros inteiros,
anamnese fora do resumo ou chats de terceiros. Não registrar corpo, chave ou
raciocínio interno nos logs. Hashes, versões e consumo são metadados de execução;
conteúdo interno deve ficar sob autorização/retenção de [AI-03](../prompts/05-ia-rag/AI-03.md "Geração e persistência de proposta de treino"), não log técnico.

Cada chamada recebe JSON Schema específico. No principal, a ADR-012 usa schema
estrito no transporte; nos perfis de reserva permanece JSON Object Mode.
Em todos os casos o backend rejeita JSON malformado, chaves repetidas, NaN/Infinity,
campos extras, idioma declarado diferente de pt-BR, tipos e faixas inválidas.
Não há remoção de cercas de Markdown, reparo ou segunda chamada para corrigir.
Ficha tem 1–6 dias, até seis itens/dia, ordem sequencial, IDs reais, combinação
completa de equipamentos disponível, séries/repetições/carga/intervalos validados.
Fontes citadas devem estar no pacote recuperado. Recurso ausente, exercício
proibido/inexistente ou evidência inventada impedem resultado pronto.

RESPOSTA_PRONTA é resposta de dúvida; PRONTA_PARA_PUBLICACAO é proposta interna
validada. A [publicação](geracao-persistente.md) por MOD-04 disponibiliza a
ficha com parecer PENDENTE, antes da avaliação do instrutor.
Nenhum schema permite SQL, ferramentas, autor administrativo ou parecer humano.
FALHA, JSON_INVALIDO, SCHEMA_INVALIDO, TIMEOUT, CANCELADA, INTERROMPIDA,
DADOS_INSUFICIENTES, BLOQUEADA, ABSTENCAO e CONFLITO são resultados distintos.

## Orçamentos e contrato de StatePort

Valores vêm da configuração vigente (v2, ADR-006): prompt até 24000 bytes UTF-8, resumo até 2400
caracteres, projeção principal de até 12 candidatos (base de adaptação preservada,
teto 40) e cinco trechos por pacote; pergunta até 1000
caracteres, seis mensagens de histórico/3000 caracteres. Excesso termina sem
truncamento silencioso. Tokens de saída: CHAT 600, TRIAGEM 400 e GERACAO 2048 no principal (reservas 4096);
respectivamente 20/25/60 segundos, execução até 100 segundos. Bytes não são tokens.
Reservas de saída não comprovam consumo real: registrar usage do provedor quando
disponível; em falha/consumo desconhecido, manter reserva e indicação explícita.
Não há preço presumido ou contratação automática de plano.

StatePort deve garantir atomicamente:
- claim exclusivo por ator/solicitação, vinculando titular, finalidade, entrada,
  snapshot/contexto e versões de configuração/prompts;
- mesma chave/entrada retorna execução em andamento ou resultado, sem retomar
  chamadas; entrada/contexto diferente gera ExecutionConflict;
- reserva por etapa e tentativa antes do envio e marca de despacho imediatamente
  antes de cada requisição HTTP física, inclusive 429, erro de rede ou JSON inválido;
  uma segunda tentativa exige recusa por cota na mesma etapa e reserva qualificada;
- consumo recebido após cancelamento pode ser contabilizado, mas nunca reativar
  execução, liberar resposta ou publicar;
- finish/cancel terminais preservam orçamento; nova tentativa explícita usa novo ID;
- cotas persistentes/atômicas de novas execuções por cliente antes de embeddings/
  busca/LLM, conforme janela aprovada de seis em 60 segundos para chat/adaptação;
- não reiniciar execução/orçamento após queda. O deadline monotônico recebido vale
  no processo atual; AI-03 deve convertê-lo em prazo durável UTC e tratar execuções
  órfãs como interrompidas, nunca repetir chamadas automaticamente.

A implementação MemoryState existe somente em tests/ai/execution_fakes.py para
testar esse protocolo; não fornece persistência, cota pública ou recuperação após
reinício. A API foi ativada pelo adaptador durável de AI-03. Retenção de
90 dias e publicação/limite de 15 fichas não foram antecipados nesta etapa.

## Provedor e falhas

GroqAdapter usa HTTPX síncrono, um slot global por processo, redirects/proxy de
ambiente desativados, timeout e tamanho máximo de resposta. Usa o endpoint aprovado,
modelo vigente openai/gpt-oss-120b (ADR-006), json_schema estrito no principal (ADR-012), n=1 e
max_completion_tokens. O adaptador classifica HTTP 429 recebido do provedor e
extrai metadados de cota saneados. Ele realiza uma única requisição. O tempo
em fila consome o orçamento da etapa.
Cancelamento impede despacho ainda pendente e descarta resposta em voo; não promete
interromper instantaneamente um POST síncrono já enviado nem desfazer seu consumo.

GROQ_API_KEY vem do ambiente e é mascarada. Sem chave, falha controlada sem POST.
HTTPX já existia nos testes; foi promovido a dependência de runtime no lockfile,
sem novo SDK, para executar o contrato HTTP. Não há nova versão de dependência.

Referências oficiais consultadas:
[API de chat](https://console.groq.com/docs/api-reference),
[Saídas estruturadas](https://console.groq.com/docs/structured-outputs),
[erros](https://console.groq.com/docs/errors) e
[limites](https://console.groq.com/docs/rate-limits).

## Verificação e limites da evidência

[Comandos e resultados](../testes/comandos.md#orquestrador-e-contratos-ai-02).
Testes controlam o texto do modelo; integração usa PostgreSQL/Qdrant reais.
HTTPX MockTransport valida o contrato do adaptador sem enviar dados/credenciais
à Groq. Harness REST de schemas não é rota do produto. Casos de injeção verificam
separação de dados, permissões e campos rejeitados; não provam imunidade semântica.
Qualidade de português, suporte dos textos gerados, resistência semântica,
latência/cota gratuita real e corpus completo serão medidos em [AI-06](../prompts/05-ia-rag/AI-06.md "Avaliação automatizada da IA").

Em AI-06, a [ADR-007](decisoes/ADR-007-livro-e-fundamentacao.md) acrescentou
duas consultas fixas de geração (prescrição/descanso), reunindo até cinco trechos.
O prompt academia-ia-v6 mantém idioma em todo texto novo e fundamentação explícita;
o modelo recebe texto completo e referências mínimas, com proveniência integral
preservada no backend. Não há nova chamada LLM, planner ou loop de reparo.
Em dúvidas gerais, v5 esclarece que o histórico ajuda a entender a pergunta
atual e que trechos pertinentes podem sustentar uma resposta parcial. O chat
não recebe onboarding ou catálogo. Ensaios anteriores conservam sua versão.

A triagem explicita lacunas do esquema sem exigir exames fora do escopo.
Depois de validar a proposta e o diff, a apresentação pública conta dias/itens e
cargas pendentes a partir dos campos; a explicação livre não é publicada.
Os itens continuam gerados pelo LLM e recebem validação do domínio.

## Reserva explicitamente selecionada

A [ADR-008](decisoes/ADR-008-reserva-llm-explicita.md) permite o perfil candidato
reserva-groq20b com a mesma porta/adaptador, endpoint validado e limites. Principal
continua sendo GPT-OSS 120B. A escolha é de ambiente confiável antes da execução;
Cota da conta do provedor pode acionar a política do Cartão 16. O perfil
explícito de avaliação fica fixo. Configuração e lista autorizada ficam no
fingerprint. O modelo despachado fica registrado por tentativa.
Estado da qualificação em [avaliação de reserva](../testes/ai06-reserva.md).

## Adaptador Gemini

A [ADR-009](decisoes/ADR-009-gemini-api.md) acrescenta seleção explícita de
gemini-3.5-flash-lite pela mesma porta LLM, com API REST nativa, JSON e validação
backend. A fábrica usa a credencial de cada provedor autorizado. Pensamentos mínimos contam no consumo
mas não são devolvidos/armazenados como conteúdo. [Ensaio](../testes/ai06-gemini.md).

## Cota compartilhada e troca por provedor

O [Cartão 16](../prompts/testes-e-correcoes/16-reserva-de-llm.md) usa a
[configuração por etapa](../requisitos/configuracao-ia-rag.md#gestão-de-cota-e-reserva-por-etapa).
O orquestrador usa o saldo recente e o prazo de renovação. A reserva durável
do despacho protege o orçamento compartilhado. Com uma reserva ativa, cota
do provedor permite alternar uma vez em dúvida ou ficha inicial, conservar
triagem pronta e manter o provedor selecionado no restante daquele pedido.
Antes de enviar, revalida prazo, autorização, contexto e evidências.
Repetição idempotente retorna o estado salvo com consumo por tentativa.
Cota HTTP do próprio sistema e outras falhas técnicas seguem seus estados.

Reparo manual: [ADR-012](decisoes/ADR-012-estabilidade-ia-e-cobertura-aerobica.md).
A projeção do catálogo não altera o hash do inventário nem remove alertas do
resumo. Validação usa candidatos efetivamente enviados e publicação revalida o
catálogo atual. Motivos específicos identificam ordem, citação, exercício ou
recurso inválido; resposta bruta do provedor não vira log/mensagem pública.
