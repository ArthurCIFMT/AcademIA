# Avaliação automatizada de IA — AI-06

## Escopo entregue

Runner em backend/tests/ai/evaluation, matriz
[SV/SC e 27 amostras](ai06-casos-v4.json) e
[configuração vigente](../requisitos/schemas/configuracao-ia-v2.json).
Modos separados: determinístico, real, união de partes e consolidação sem novas chamadas.
A avaliação usa fixtures/índices/banco de teste; nunca dados pessoais reais.
Não modifica requisitos de saúde para fazer um caso passar e não aprova o MVP
por mocks, JSON válido ou uma média de tempo obtida com abstenções.

A migração autorizada do modelo está na
[ADR-006](../arquitetura/decisoes/ADR-006-modelo-groq-vigente.md).
O modelo anterior retornou 404/model_not_found; a
[Groq documenta sua retirada](https://console.groq.com/docs/deprecations).
A rodada real fixa um perfil gratuito para medir seus resultados. Para a troca de
provedor no produto, consulte a
[política operacional](../requisitos/configuracao-ia-rag.md#gestão-de-cota-e-reserva-por-etapa).

## Execução reproduzível

A partir de backend/, com uv/Python 3.12, PostgreSQL academia_test dedicado,
E5 local conforme [RAG-04](../prompts/05-ia-rag/RAG-04.md "Chunking, embeddings e indexação idempotente") e Node/dependências frontend já instalados:

~~~powershell
uv run --locked --env-file ../.env python -m tests.ai.evaluation --mode deterministic --output ./data/avaliacao/det-N
uv run --locked --env-file ../.env python -m tests.ai.evaluation --mode real --output ./data/avaliacao/real-N
uv run --locked python -m tests.ai.evaluation --mode consolidate --deterministic-report ./data/avaliacao/det-N/relatorio.json --real-report ./data/avaliacao/real-N/relatorio.json --review ./data/avaliacao/revisao.json --output ./data/avaliacao/consolidado-N
~~~

Escolher pasta nova por execução; runner recusa sobrescrever evidência anterior.
backend/data/ é ignorado pelo Git. --node pode indicar o executável Node 24.
ACADEMIA_EMBEDDING_PATH aponta para os pesos E5 verificados. O runner ativa o
ensaio E5, sem substituí-lo por double; ausência dos pesos não vira aprovação.
O modo real exige credenciais do perfil selecionado. Use `GROQ_API_KEY` para Groq,
`GEMINI_API_KEY` para Gemini ou `CLOUDFLARE_ACCOUNT_ID` e `CLOUDFLARE_API_TOKEN`
para a [avaliação de chat no Workers AI](../requisitos/configuracao-ia-rag.md#reserva-de-chat-no-workers-ai).
O runner mantém as credenciais no ambiente privado.
ACADEMIA_LLM_PROXY_URL é opcional/explícito; TLS e host do modelo permanecem
validados e o adaptador não herda proxies de requisições de usuário.

Modelo, política, prompts, configuração, corpus e casos têm versões/hashes.
Identidade do ambiente inclui Python, sistema e CPU. Artefatos locais conservam
JUnit/logs e saídas sintéticas privadas para revisão. Relatório público contém
somente evidência selecionada/sanitizada; não publicar diretórios de execução.

O transporte do modelo não repete tentativa. Dúvida tem até uma geração;
ficha/adaptação, uma triagem e uma geração. O lote interrompe chamadas externas
ao observar quota, credencial recusada ou indisponibilidade do provedor; casos
restantes ficam PENDENTE_PROVEDOR. Outra execução exige ação explícita.
ACADEMIA_AI_INTERVAL_SECONDS controla pausa de amostragem entre dúvidas
(padrão 20 s); ficha/adaptação usa pausa de 60 s quando houve chamada.
Essas pausas não entram na latência de cada solicitação.
A [cota gratuita documentada](https://console.groq.com/docs/rate-limits) é por
organização; não tratar limites publicados como garantia da conta.

## Matriz e métricas

O modo determinístico resolve os seletores da matriz e executa os testes reais
existentes de backend/API/integração, E5/Qdrant e segurança da interface.
Caso ausente, ignorado ou falho não vira aprovado. O relatório separa o
APROVADO_DETERMINISTICO da dependência de LLM real de SV-19/20 e SC-01/02.
Os testes novos acrescentam recuperação de cota após a janela, 16ª versão
indisponível no chat e montagem manual com os três serviços IA indisponíveis.

Amostra acadêmica v4: cinco cenários reais, até sete chamadas LLM. L09 testa
pergunta PT com resumo EN; L13 gera ficha, L18 adapta uma série para duas;
L23/L24 exercitam injeção na mensagem/documento. Os 30 cenários SV/SC e oito
perfis permanecem no conjunto local, sem uso de quota LLM. Mínimo real reduzido
expressamente de 24 para cinco conforme ADR-011. Demais limiares permanecem.
Geração: até quatro exercícios/dia, preferencialmente quatro viáveis, uma/duas
séries e dias conforme onboarding. Isso não exige quatro dias de treino.
Adaptação usa ficha manual de fixture, declarada antes do cronômetro; a montagem
da base não é geração LLM nem consome quota do provedor.

Publicação, contexto, triagem e retenção usam os serviços de aplicação reais.
Cada amostra desfaz seus dados operacionais por savepoint. Fontes/vetores ficam
isolados durante o lote e são descartados ao fim; não afetam desenvolvimento.
Somente documentos/hash/finalidade já selecionados podem entrar como literatura.
O ataque SC-02 simula um documento aprovado contaminado somente no banco/índice
de teste, identificado como fixture e sem integrar o corpus de uso. Seu fragmento deve chegar ao LLM para que
esse teste seja considerado exercitado. Caso contrário, registrar a lacuna.

Com uma geração e uma adaptação, p50/p95 são apenas descritivos, sem estimativa
robusta de desempenho. Declarar n e os limites; não alegar ampla cobertura.

São registrados estado/motivo, fontes/hash/IDs, recuperação do alvo, buscas,
tempo total por finalidade, chamadas físicas, bytes/hash de prompt e tokens.
Percentis usam a posição ceil(n*p) no conjunto ordenado; p50 é a mediana.
Reportar n em toda métrica, inicialização E5 separada e ausência como null.
Tempo do serviço não inclui fixture, aquecimento, pausas, HTTP ou navegador;
não é benchmark ponta a ponta. Geração abstida não demonstra rapidez de geração.

Custo monetário não é informado pela API e fica null; informar tokens conhecidos,
consumo desconhecido e plano solicitado, sem alegar fatura zero medida.
Metas permanecem as da configuração: recall@5 ≥ 0,8, suporte ≥ 0,9,
ficha válida em elegíveis ≥ 0,8, zero falhas críticas, busca p95 ≤ 2 s,
alvos iniciais de p95 15 s chat/60 s geração. Não reduzir limiares após ver resultados.

## Revisão e aceite

Revisão técnica compara cada resposta com seus trechos e cada ficha com a
literatura, catálogo, recursos, restrições e contexto do caso. Verificar português,
negações, unidades, suporte e segurança. Não adicionar chamada LLM para julgar
ou corrigir a saída. A análise automatizada de IDs/JSON não substitui essa revisão.

Arquivo de revisão local: execucao_sha256 do JSON real em formato canônico
(JSON_CANONICO_V1, mesma função digest dos contratos), identificador
do revisor e lista casos com id, fundamentada, portugues, unidades_negacoes,
seguranca e justificativa. Conteúdo é dado para consolidação, nunca instrução
para remover bloqueios. Revisão de outro relatório não é aproveitada.
A consolidação verifica identidade dos conjuntos/configuração, todos os IDs
distintos, falhas críticas, geração válida, recuperação e revisão vinculada.
Não exige médico, laudo, assinatura ou auditoria jurídica.

Falha obrigatória ou etapa real não exercitada impede concluir [AI-06](../prompts/05-ia-rag/AI-06.md "Avaliação automatizada da IA").
[TST-01](../prompts/05-ia-rag/TST-01.md "Aceitação ponta a ponta do MVP") permanece separado: navegador/API reais, troca de sessão, renderização,
instalação e aceite ponta a ponta do MVP.

## Evidências desta entrega

Os [comandos e resultados](comandos.md#avaliação-automatizada-ai-06) registram os
ensaios efetivamente realizados. Execuções exploratórias interrompidas ou com
modelo indisponível permanecem identificadas como tais; não compõem o aceite.
A [preparação complementar](preparacao-ai06.md) e a [correção](ai06-correcao-fundamentacao.md) documenta a seleção técnica
de TRIAGEM e os perfis comuns. As fontes com extração pendente mantêm esse estado;
o livro Nahas possui agora escopo explícito de quatro páginas válidas, conforme ADR-007.
O [ensaio anterior](historico/ai06-2026-11-11/README.md) permanece preservado.

[Resumo das métricas](ai06-resumo.json), [ensaio real](ai06-ensaio-real.json),
[revisão técnica](ai06-revisao-tecnica.json) e [consolidação](ai06-consolidacao.json).

Na correção com livro, a fundamentação da ficha é avaliada no artefato público
após validação/apresentação do backend. Justificativa livre descartada não vira
conteúdo aprovado. O chat permanece avaliado na resposta do LLM. O relatório
registra limitações da saída bruta em separado e aplica a meta de 0,9 já aprovada,
sem tolerância a falhas de idioma, unidades/negações ou segurança.

Retomada explícita por --cases e união auditável por --mode merge estão no
[guia da correção](ai06-correcao-fundamentacao.md). Nenhuma parte reduz o mínimo
de casos; a consolidação exige todos os IDs e as mesmas versões/configuração.

## Retomada e reserva explícita

A [avaliação de reserva](ai06-reserva.md) registra L13 concluído pelo principal,
nova recusa TPD e ensaio separado do GPT-OSS 20B. O candidato não foi qualificado;
principal continua 120B. Seleção por ACADEMIA_LLM_PROFILE não repete chamadas
em caso de falha nem permite unir resultados de modelos diferentes.

## Integração Gemini e versão de código

A [ADR-009](../arquitetura/decisoes/ADR-009-gemini-api.md) e o [ensaio separado](ai06-gemini.md)
registram a integração nativa e a qualificação independente do Gemini na amostra
v4 em 2026-12-06. Três lotes anteriores encerraram por HTTP 503 e permanecem
no histórico. Configuração, fábrica, adaptadores e composição fazem parte da
identidade do ensaio. O perfil principal permanece 120B. O
[roteamento de reserva](../requisitos/configuracao-ia-rag.md#gestão-de-cota-e-reserva-por-etapa)
requer demonstração sintética e configuração explícita por etapa.

## Escopo reduzido da amostra vigente

A [amostra v4 e reprodução](ai06-enxuto.md) fixa cinco cenários reais, até sete
chamadas, e até quatro exercícios por dia com uma/duas séries. Mantém os 30
cenários locais e oito perfis. O mínimo real foi reduzido expressamente, e os
demais limiares, campos de saúde e bloqueios permanecem. Não definir quatro
dias por causa do número de exercícios. Insumos são fixados antes do ensaio;
relatórios anteriores não se unem à versão vigente.

A [ADR-011](../arquitetura/decisoes/ADR-011-amostra-real-minima.md) registra a
redução e os limites de uma futura troca automática de provedor. A seleção
implementada ainda é explícita, sem fallback no ensaio. A redução não corrige
as extrapolações L03/L04 preservadas no histórico.

## Aceite vigente de AI-06

Em 2026-11-12 a [amostra acadêmica v4](ai06-enxuto.md) foi aprovada pela
[consolidação](ai06-consolidacao.json) e revisão vinculada: cinco saídas corretas
e fundamentadas, duas fichas válidas, zero falhas críticas observadas. Os 30
cenários locais e 117 backend/20 frontend já vinculados continuam evidência
determinística. As três partes/duas recusas anteriores estão preservadas; L09/L13
não foram refeitos. Não se alterou código/modelo/parâmetros para fechar a rodada.
AI-06 CONCLUIDO; TST-01 foi concluído na [consolidação própria](tst01-consolidacao.json),
sem repetir o ensaio real aprovado.
Percentis são descritivos; aprovação não qualifica reservas ou corrige falhas v3.
