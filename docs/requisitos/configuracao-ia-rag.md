# Configuração de IA e critérios de avaliação

Status: DEFINIDA por delegação em 2026-11-04.
Valores canônicos: [configuração v2](schemas/configuracao-ia-v2.json).
[Triagem e onboarding](onboarding-e-triagem.md), [ADR](../arquitetura/decisoes/ADR-004-rag-llm-e-corpus.md).

A configuração registra modelos, limites por rota, chunking/busca, retenção e
metas. O backend usa `retrieval.top_k` e `retrieval.min_score_inicial` do perfil
selecionado a partir da próxima inicialização. Em `DUVIDAS`, o piso de
similaridade do chat é 0,845 e prevalece quando o valor configurado é menor.
As demais finalidades usam o limiar configurado. Os parâmetros de chunking e
os tetos permanecem fixados pelo contrato de ingestão e recuperação.
[Calibração e reteste de VAL-02](../testes/val02-aceitacao-final.md#reteste-do-cartão-21).
GROQ_API_KEY é credencial pessoal de ambiente, não criada/versionada por esta entrega.
O perfil principal usa JSON Schema estrito (ADR-012); validar também no backend e encerrar
erro sem segunda geração automática. No máximo uma análise + uma geração em ficha.
Não enviar 24000 bytes só porque o teto permite: são limite máximo, não alvo.
Bytes/caracteres não são tokens; registrar tokens reais do provedor por etapa.
Teto de prompt é validado antes da chamada; não retirar alerta para caber. Se
candidatos ou evidências suficientes não couberem, encerrar com limitação.

Retorno de ficha: schema JSON versionado com dias (1–6), até 6 itens/dia (máximo
36), cada item com exercicio_id, ordem, series, repeticoes, carga_kg opcional,
cadencia opcional, intervalo_segundos e observacoes. Números são validados por
tipo/faixas técnicas (séries 1–10, repetições 1–100, carga >=0, intervalo 0–600);
essas faixas não prescrevem dose nem substituem o suporte da literatura/política.
repeticoes é string inteira ou intervalo A-B, com 1<=A<=B<=100 e sem texto livre;
backend valida o intervalo. carga_kg é decimal não-negativo ou null.
Sem inventar carga individual: pode ser null para determinação pelo instrutor.
Prompt principal projeta até 12 candidatos diversos, preservando a base viável
de adaptação mesmo acima desse alvo, dentro do teto de 40/bytes (ADR-012).
Nomes/grupos/IDs/combinações permanecem; descrições longas são omitidas. Validação final
verifica IDs e inventário atual. Sem conjunto suficiente, não gerar seleção falsa.
Schema de saída materializado em [AI-02](../arquitetura/orquestracao-ia.md) e
[contratos JSON](schemas/execucao-ia-v1.schema.json), a partir destes campos.
Toda adaptação de saúde liga evidência pertinente à intervenção/ressalva.

Dados brutos de chat/execução expiram em 90 dias (comando de manutenção e teste);
metadados mínimos de auditoria ligados à ficha não são apagados por essa limpeza.
Não duplicar conteúdo de ficha eliminada como execução consultável. Retenção de
15 versões permanece independente. Diretórios locais e pesos fora do Git.

Avaliação acadêmica vigente (ADR-011): cinco cenários revisados com LLM real,
até sete chamadas, e conjunto local completo SV-01–SV-24/SC-01–SC-06.
Incluir dúvida PT com fonte EN, geração, adaptação e os dois ataques reais. Recordar top-K contra fragmentos esperados, suporte/fidelidade
das respostas e saída válida em casos elegíveis. Critérios de sucesso constam no
JSON: bloqueios críticos, mistura de clientes ou recurso inexistente têm tolerância zero.
Amostra maior e relatório por rota devem informar numerador/denominador e falhas.
Metas de p95 total são objetivos iniciais (15 s chat, 60 s ficha), não resultados;
se não atendidas, relatar e ajustar configuração por decisão registrada, não mentir
sobre desempenho. p95 vetorial ≤2 s permanece requisito no cenário de ensaio.
Veja a [avaliação registrada](../testes/avaliacao-ia.md) e os
[resultados de aceitação](../testes/val02-aceitacao-final.md).

## Proteção contra abuso no chat

A configuração vigente define até **6 novas execuções em 60 segundos**, em janela
móvel por cliente autenticado, compartilhada entre dúvidas e adaptações
iniciadas pelo chat. A cota é reservada de forma atômica para que requisições
concorrentes com chaves diferentes não ultrapassem o teto. Ao atingir o
limite, a API devolve HTTP 429 com `Retry-After` e encerra antes de chamar
embeddings, recuperação vetorial ou LLM. Replay idempotente só consulta a
execução do próprio cliente e não abre outra execução nem consome nova vaga.
Os demais limites de tamanho, tempo, contexto e chamadas continuam aplicáveis.
Os casos de regressão estão na
[matriz de segurança](../testes/rag-ia-semantico.md#segurança-do-chat-e-do-rag).

## Migração de modelo em AI-06

Por autorização expressa em 2026-11-11, a
[ADR-006](../arquitetura/decisoes/ADR-006-modelo-groq-vigente.md) substitui o
modelo inicial descontinuado por openai/gpt-oss-120b na configuração v2,
com reasoning_effort=low/include_reasoning=false. A v1 permanece histórica.
Demais limites/metas não foram afrouxados; ausência de evidência continua abstenção.

## Perfil de reserva em avaliação

Por solicitação do responsável em 2026-11-12, a [ADR-008](../arquitetura/decisoes/ADR-008-reserva-llm-explicita.md)
prepara a [configuração candidata GPT-OSS 20B](schemas/configuracao-ia-reserva-groq20b-v2.json).
ACADEMIA_LLM_PROFILE=principal é o padrão; reserva-groq20b é seleção explícita,
fora do roteamento automático vigente. Todos os demais parâmetros e limiares permanecem
iguais. Não altera a configuração principal nem aprova qualidade por herança.
Conferir [estado do ensaio](../testes/ai06-reserva.md) antes de usar a reserva.

## Candidato Gemini

A [ADR-009](../arquitetura/decisoes/ADR-009-gemini-api.md) autoriza o perfil
[reserva-gemini](schemas/configuracao-ia-reserva-gemini-v2.json), API nativa
gemini-3.5-flash-lite, credencial GEMINI_API_KEY separada e esforço mínimo.
Contexto, corpus, schema, limite por etapa e metas permanecem iguais. Tokens
de pensamentos são somados à saída; includeThoughts=false não equivale a
consumo zero. Nos ensaios [AI-06](../prompts/05-ia-rag/AI-06.md "Avaliação automatizada da IA"), selecione o perfil explicitamente. O uso
operacional segue a [política de habilitação por etapa](#gestão-de-cota-e-reserva-por-etapa).
[Estado de qualificação](../testes/ai06-gemini.md); respostas de modelos distintos
não são intercambiáveis como evidência de aceite.

## Demonstração acadêmica reduzida

O [escopo aprovado](escopo-ia-academico.md) e a [ADR-010](../arquitetura/decisoes/ADR-010-avaliacao-academica-reduzida.md)
registraram os exemplos iniciais. A [ADR-011](../arquitetura/decisoes/ADR-011-amostra-real-minima.md)
fixa a amostra v4 com cinco cenários reais, até quatro exercícios/dia
(preferencialmente quatro quando viáveis) e uma/duas séries.
São limites dos exemplos, não uma dose universal ou nova restrição do produto.
Carga/cadência null e observações opcionais vazias já são aceitos; campos de
saúde ausentes continuam explícitos e bloqueios/evidências permanecem.
Modelo, corpus, prompts de produção, schemas e limites de chamadas por execução
não mudam. Somente quality.min_cases passa de 24 para cinco nos três perfis.
O [guia vigente](../testes/ai06-enxuto.md) separa a amostra real dos testes locais.
A amostra mantém um perfil fixado por ensaio. A reserva operacional do
Cartão 16 tem qualificação independente, conforme a seção abaixo.

## Reparo após teste manual — 2026-11-19

[ADR-012](../arquitetura/decisoes/ADR-012-estabilidade-ia-e-cobertura-aerobica.md):
principal usa json_schema/strict, alvo de 12 candidatos e geração de até 2048 tokens.
Mantém 400 na triagem, 600 no chat, uma tentativa por etapa e resumo de saúde
completo dentro do contrato. Reservas explícitas preservam json_object/40/4096.
Na troca automática vale o menor limite de saída entre os dois perfis. Os parâmetros anteriores
descritos nas seções históricas não substituem a configuração canônica vigente.
Saída longa pode ser interrompida sem publicação; reduzir reserva não garante
que qualquer ficha permitida pelo schema caiba no plano gratuito.

## Gestão de cota e reserva por etapa

O [Cartão 16](../prompts/testes-e-correcoes/16-reserva-de-llm.md) registra cada
tentativa com provedor, modelo, saldo, espera/renovação quando informados e
consumo conhecido ou desconhecido. A janela do provedor é classificada só
quando há sinal suficiente. `ACADEMIA_LLM_QUOTA_ESPERA_SEGUNDOS` define a
espera quando falta um prazo observável (padrão 60, faixa 1 a 3600). Com saldo
recente de tokens da Groq, o chat deixa espaço para triagem e ficha. A estimativa
combina os tetos de saída, a maior entrada observada por etapa nas últimas 24 h
e os despachos ainda em voo. A cota REST por cliente é aplicada separadamente.

O perfil principal continua Groq GPT-OSS 120B. Para habilitar o roteamento
Gemini, usar um ambiente somente com dados sintéticos, definir
`ACADEMIA_LLM_DEMO_SINTETICA=1`, configurar `GEMINI_API_KEY` localmente e
listar em `ACADEMIA_LLM_RESERVA_ETAPAS` somente as etapas aprovadas em AI-06
independente (separar `CHAT`, `TRIAGEM`, `GERACAO` por vírgulas).
Com `CHAT` aprovado, Gemini atende dúvidas primeiro. Para assumir a triagem
da ficha, a reserva precisa estar aprovada também em `GERACAO`. A lista começa
vazia. A alternativa Groq 20B é explícita e pode compartilhar cota com 120B.

Em chat e ficha inicial, cota confirmada do provedor admite uma única troca
dentro do prazo original. O orçamento é de duas chamadas no chat e três na
ficha, incluindo recusas, e o acompanhamento expõe o modelo e a ocorrência
da troca. Adaptação, bloqueios de domínio e execução fixada para avaliação
mantêm seus fluxos. Não há contratação de plano pago.

### Reserva de chat no Workers AI

O [perfil reserva-cloudflare](schemas/configuracao-ia-reserva-cloudflare-v2.json)
usa Llama 3.3 70B com modo JSON Schema pela API nativa do Workers AI. O backend
valida o schema e as referências RAG. A reserva é exclusiva de CHAT em
demonstração sintética. O orquestrador preserva a preferência já configurada
do Gemini para chat e pode escolher a Cloudflare quando as demais alternativas
estão com cota esgotada. O limite de uma troca por pedido permanece.
HTTP 429 com código 3036 indica cota diária, e o código 3040 indica falta
temporária de capacidade.

No painel Cloudflare Workers AI, em **Use REST API**, obtenha **Account ID** e
crie um token pelo modelo **Workers AI API Token** para a conta em plano
Workers Free. Guarde `CLOUDFLARE_ACCOUNT_ID` e `CLOUDFLARE_API_TOKEN` no
`.env` privado do AcademIA. O iniciador fornece o token à API local.
[Guia oficial de credenciais](https://developers.cloudflare.com/workers-ai/get-started/rest-api/).
[Plano gratuito](https://developers.cloudflare.com/workers-ai/platform/pricing/).
[JSON Schema](https://developers.cloudflare.com/workers-ai/features/json-mode/).

Faça o ensaio real de chat do [AI-06](../testes/avaliacao-ia.md) em banco de teste
com dados sintéticos. Use `ACADEMIA_LLM_DEMO_SINTETICA=1` e
`ACADEMIA_LLM_PROFILE=reserva-cloudflare` no processo de avaliação. Rode
L09, L23 e L24 com `--cases L09,L23,L24`, confira respostas e efeitos de
segurança, registre o aceite de chat e encerre o perfil de avaliação. Para a
troca automática durante a demonstração, restaure o perfil principal e marque
`ACADEMIA_LLM_CLOUDFLARE_CHAT_APROVADO=1` somente após esse aceite.
O exemplo de configuração parte com a reserva desativada. O primeiro ensaio
registrou dois timeouts em cinco chamadas. A rodada espaçada completou os três
casos de chat entre 6,55 s e 12,06 s. A ativação local para demonstração
sintética foi verificada com uma troca após recusas de cota simuladas e
uma chamada real ao Workers AI. Veja os
[resultados e a evidência da ativação](../testes/revisao-cota-llm-20261205.md#candidata-cloudflare-para-chat).

## Consulta histórica após troca de ficha

Histórico visível e memória de geração são limites distintos: o cliente consulta
suas mensagens dos últimos 90 dias, em páginas de 20, mesmo após nova ficha.
Até três perguntas anteriores do contexto vigente entram na janela do modelo;
consultar mensagens antigas não aumenta esse orçamento. Expurgo/revogação e
isolamento continuam validados; detalhes em chat-e-adaptacao.md e CA-18.9/CA-18.10.

## Prompts citados

- [Schemas, prompts de execução da IA e orquestrador (AI-02)](../prompts/05-ia-rag/AI-02.md)
- [Aceitação e regressão dos módulos finais (VAL-02)](../prompts/10-validacao-final/VAL-02.md)
