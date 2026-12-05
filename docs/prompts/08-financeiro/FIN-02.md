# FIN-02 — Registro local de pagamento de plano

## Metadados

- Fase: Financeiro tardio.
- Estado de execução: consulte o manifesto.
- Dependências: FIN-01, GATE-09.
- Requisitos: RF-31; RN-22, RN-24, RN-35; RNF-17.
- Módulos: MOD-08.

## Objetivo e contexto

Entregar registro local de pagamento pelo atendente e leitura pelo titular,
conforme o [cartão 19](../testes-e-correcoes/19-planos-pagos-no-atendimento.md).
Leia o [contexto de execução](../00-contexto-de-execucao.md) e o
[contrato operacional](../00-contrato-operacional.md), que integram este prompt.
Consulte também requisitos citados, modelo lógico e ADRs aceitos.
A redação deste cartão não fecha gates nem autoriza escolher tecnologia pendente.

## Escopo permitido

- `backend/app/modules/billing/payments/**`
- `backend/tests/billing/**`
- `frontend/src/features/checkout/**`
- `database/**`
- Contrato de plano e cadastro administrativo para expor o preço simulado já
  previsto no banco. Composição da API e navegação para a ficha do atendimento
  e **Minhas cobranças**.

Documentação, migrations e caminhos equivalentes seguem o contrato comum.

## Implementação e entregáveis

1. Em Matrícula e acesso, permitir ao atendente registrar plano ativo, valor
   recebido e data. Confirmar com comprovante local, autor e auditoria.
2. Preservar nome do plano e valor na operação idempotente. Manter recibos
   anteriores de todos os estados e consulta das cobranças administrativas.
3. Exibir recibos próprios em Minhas cobranças e encaminhar a URL antiga para
   essa consulta. Manter matrícula e renovação independentes do pagamento.

## Critérios de aceite

- Cobrir CA-31.7–CA-31.9. Plano inativo fica indisponível e cada cliente consulta
  somente os próprios recibos, pela sessão autenticada.
- Reenvio idêntico devolve o resultado salvo. Reutilizar o ID com outros dados
  é rejeitado sem alterar o registro.
- Recibos históricos pendentes ou recusados permanecem no histórico sem
  compor recebimentos. O novo registro confirmado atualiza o financeiro.

## Testes obrigatórios

BE; INT; API; FE. Usar PostgreSQL de teste e cenários sintéticos locais.

Resolva as suites em [comandos reais](../../testes/comandos.md) antes de executá-las.
A [estratégia de testes](../../testes/estrategia.md) define ambiente, dados e evidências.
Execute também lint/tipos/build afetados e `git diff --check`.

## Fora do escopo e interrupção

Cobrança real, gateway, webhook, cartão, chave Pix e dados bancários.
Dependência/gate aberto ou contrato material ausente impede executar a parte afetada.
Informe a informação que falta; não improvise dados para obter aceite.

## Git e relatório

Siga GATE-05 e autorização vigente; registre evidência em
[manifesto](../README.md). Informe arquivos, comandos reais, resultados, pendências
e próximo ID liberado. Texto criado não significa código implementado.
