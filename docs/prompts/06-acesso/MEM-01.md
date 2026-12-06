# MEM-01 — Planos e matrícula manual mínima

## Metadados

- Fase: Pós-MVP / base do acesso.
- Estado de execução inicial: BLOQUEADO até concluir dependências.
- Dependências: FND-05, PES-02, IAM-04, GATE-08.
- Requisitos: RF-31 parcialmente; RN-22, RN-35, RN-36.
- Módulos: MOD-08.

## Objetivo e contexto

Entregar planos e matrícula manual mínima, respeitando os critérios abaixo.
Leia o [contexto de execução](../00-contexto-de-execucao.md) e o
[contrato operacional](../00-contrato-operacional.md), que integram este prompt.
Consulte também requisitos citados, modelo lógico e ADRs aceitos.
A redação deste cartão não fecha gates nem autoriza escolher tecnologia pendente.

## Escopo permitido

- `backend/app/modules/memberships/**`
- `backend/tests/memberships/**`
- `frontend/src/features/memberships/**`
- `database/**`

Documentação, migrations e caminhos equivalentes seguem o contrato comum.

## Implementação e entregáveis

1. Criar plano ativo/inativo e matrícula pelo atendente com início, término,
   limites e atendente responsável. A duração em dias define a vigência e o
   próximo ciclo de cobrança começa no dia seguinte ao término inclusivo.
2. Aplicar as [regras aprovadas de validade, renovação e janela de acesso](../../arquitetura/preparacao-gate-08.md#regras-aprovadas-para-os-cartões-de-implementação).
3. Expor consulta de validade por contrato ao módulo de acesso.
4. Cobrir compra confirmada seguida de matrícula pelo atendente na fase financeira,
   mantendo o cenário de matrícula válida sem pagamento. O cliente não se matricula
   sozinho e a confirmação financeira não cria referência facial.

## Critérios de aceite

- Plano inativo não origina matrícula nova.
- Matrícula inexistente, futura ou vencida não é retornada como válida. Os
  planos concedem acesso à academia sem classificação por modalidade.
- Renovação preserva os períodos anteriores e não sobrepõe matrículas do
  cliente. A matrícula conserva o limite diário contratado.
- Matrícula/renovação registra atendente e preserva histórico sem exigir pagamento,
  comprovante, MEM-00 ou serviço financeiro disponível.
- Ausência de pagamento e estados pendente/recusado não impedem matrícula manual.
- O [Cartão 18](../testes-e-correcoes/18-biometria-antes-da-matricula.md)
  aplica a referência facial confirmada como pré-condição de inscrição ou
  renovação, após integrar ACS-01. O cadastro da foto fica na ficha do cliente,
  em **Matrícula e acesso**, por um único seletor com prévia da imagem. A rota
  antiga de matrículas encaminha para a lista de clientes. O histórico
  anterior continua consultável.
- O atendente pode corrigir plano ou início no histórico (CA-31.12), com
  motivo e auditoria. Encerre o original e preserve seus vínculos. Uma
  matrícula vencida só pode ser corrigida para um período passado.
- Cliente errado ou funcionário sem permissão impede matrícula; cliente não se
  matricula sozinho. Validade e regras do plano continuam obrigatórias.

## Testes obrigatórios

BE com relógio controlado; INT; API; FE; DB. Incluir matrícula/renovação sem registro
financeiro, com pagamento pendente/recusado e serviço financeiro indisponível.

Resolva as suites em [comandos reais](../../testes/comandos.md) antes de executá-las.
A [estratégia de testes](../../testes/estrategia.md) define ambiente, dados e evidências.
Execute também lint/tipos/build afetados e `git diff --check`.

## Fora do escopo e interrupção

Checkout, webhook financeiro e exigência de cartão.
Dependência/gate aberto ou contrato material ausente impede executar a parte afetada.
Informe a informação que falta; não improvise dados para obter aceite.

## Git e relatório

Siga GATE-05 e autorização vigente; registre evidência em
[manifesto](../README.md). Informe arquivos, comandos reais, resultados, pendências
e próximo ID liberado. Texto criado não significa código implementado.
