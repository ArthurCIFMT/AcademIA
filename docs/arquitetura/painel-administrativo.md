# Painel administrativo — DSH-01 e FIN-03

O início da **Área administrativa** apresenta os indicadores da academia e
mantém os avisos pendentes. O botão **Atualizar indicadores** faz uma nova
consulta. As visitas semanais e diárias aparecem em gráficos de colunas
com contagens explícitas. O seletor de dia mostra as faixas de uma hora em
barras horizontais. Os gráficos se ajustam a telas pequenas.

| Indicador | Definição e origem |
|---|---|
| Clientes ativos | Conta e perfil ativos com papel efetivo de cliente, conforme MOD-01. |
| Clientes com matrícula vigente | Pessoas distintas com matrícula ativa, no período contratado inclusivo, conforme MOD-08. A contagem inclui contas convidadas com matrícula vigente e independe do pagamento. |
| Funcionários cadastrados | Total de perfis de funcionário mantidos pelo MOD-01, incluindo cadastros inativos. |
| Pessoas presentes agora | Saldo de entradas e saídas confirmadas pelo MOD-07. |
| Frequência semanal | Entradas de visitas confirmadas nas quatro semanas civis mais recentes, incluindo a atual. Cada semana começa na segunda-feira. |
| Frequência por dia e hora | Totais dos últimos sete dias civis, incluindo hoje. Para cada dia, detalha a quantidade de visitas por hora de entrada. |

A academia usa o fuso `America/Sao_Paulo`. A frequência inclui uma visita
quando seu instante de entrada está no recorte e é igual ou anterior ao instante
da consulta. Datas civis são ISO 8601 e o instante de consulta é informado em UTC.
Entradas repetidas, reconhecimento sem passagem e saídas sem entrada não criam
visitas. Dias e semanas sem visitas retornam zero. O detalhamento horário lista
somente as horas com visitas.

## Contrato REST

`GET /api/v1/admin/dashboard` usa a sessão do navegador e exige o papel
administrativo efetivo. Uma sessão ausente recebe HTTP 401 e um perfil sem
permissão recebe HTTP 403. A resposta válida usa `Cache-Control: no-store`.
Cada indicador tem `estado: DISPONIVEL` e `valor`, ou
`estado: INDISPONIVEL` quando a leitura falha. As leituras são isoladas em
transações e os demais indicadores continuam disponíveis numa falha parcial.
A resposta e os logs usam somente agregados e o nome técnico do indicador em
falha. Identidades, referências faciais e conteúdo de exceções ficam fora
do contrato.

O MOD-11 calcula os indicadores sob demanda pelas portas de leitura do MOD-01,
MOD-07 e MOD-08. O painel financeiro recebe somente os agregados do MOD-08.

## Financeiro simulado

O seletor alterna o gráfico entre mês atual, ano atual e total registrado,
com calendário de São Paulo. As barras mostram valores exatos e comparam
cobranças lançadas, pagamentos recebidos e os dois saldos. O financeiro mede
receita recebida; o sistema não cadastra despesas para calcular lucro. O total de cobrados e saldos inclui competências futuras já
registradas. O mês e o ano comparam a competência da cobrança e a data civil
do pagamento com o respectivo período.

| Indicador | Regra |
|---|---|
| Cobranças lançadas | Valor das cobranças administrativas vigentes, pelo mês de competência. |
| Pagamentos recebidos | Lançamentos manuais e compras simuladas confirmadas e vigentes, pela data de pagamento. Inclui confirmações sem cobrança vinculada e pagamentos preservados após cancelamento de cobrança. |
| Saldo a vencer | Saldo das cobranças abertas com vencimento hoje ou depois, pela competência da cobrança. |
| Saldo vencido | Saldo das cobranças abertas com vencimento anterior a hoje, pela competência da cobrança. |

O saldo de cada cobrança desconta os pagamentos confirmados vinculados a ela
e tem piso de zero. Pagamentos anulados, substituídos, pendentes, recusados ou
com confirmação posterior à consulta ficam fora das somas. Uma simulação
pendente fica no histórico da compra. Ela não gera saldo de cobrança.

Em `GET /api/v1/admin/dashboard`, o indicador `financeiro` retorna
`competencia_atual` e os blocos `mes`, `ano` e `total` quando disponível.
Cada bloco tem `cobrado`, `recebido`, `pendente` e `vencido` em strings
decimais. Sem lançamentos, o resultado ativo retorna valores zero. Se a leitura
financeira falhar, os demais indicadores permanecem disponíveis.

## Prompts citados

- [Dashboard administrativo base (DSH-01)](../prompts/07-complementares/DSH-01.md)
- [Indicadores financeiros (FIN-03)](../prompts/08-financeiro/FIN-03.md)
