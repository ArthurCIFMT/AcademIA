# Planos, matrículas e finanças — MOD-08

Mantém planos, vigência de matrículas, cobranças, recibos e pagamentos
simulados. O módulo de [acesso](acesso.md) consulta validade e limites por
contrato antes de decidir a entrada.

## Vigência e atendimento

- Atendente autorizado registra matrícula ou renovação depois da confirmação
  da referência facial. Plano ativo define duração em dias e entradas
  permitidas, com termos contratados preservados na matrícula.
- Vigência possui fim inclusivo e próximo ciclo no dia seguinte. Renovação
  evita sobrepor períodos. Datas civis e contagem diária seguem o fuso da
  academia. Confirmação de pagamento é operação independente.
- Modalidades não são selecionadas no fluxo acadêmico vigente de matrícula.
  A matrícula permite acesso à academia sujeito às regras de passagem.

## Financeiro simulado

Cobranças e pagamentos têm registros e revisões. Operações monetárias
usam valores decimais, vínculo consistente com o cliente e autoria.
Atendimento registra o pagamento de plano e o cliente consulta o próprio
recibo. Inadimplência acadêmica é informativa. Indicadores administrativos
usam dados registrados, com status e períodos, sem transação em gateway.

## Fontes

| Tema | Fonte |
|---|---|
| Planos, termos e validade | [Matrículas](../arquitetura/matriculas.md), [regras de acesso](../arquitetura/autorizacao-acesso.md) |
| Registros financeiros | [Pagamentos manuais](../arquitetura/pagamentos-manuais.md), [cobranças](../arquitetura/cobrancas.md), [compra simulada](../arquitetura/compra-simulada.md) |
| Responsabilidades de atendimento | [Cartões de revisão](../prompts/testes-e-correcoes/README.md), [identidade](identidade.md) |
| Requisitos | RF-26–29 e RF-31 nos [RFs](../requisitos/requisitos-funcionais.md) e [RNs](../requisitos/regras-de-negocio.md) |

## Aceite

MEM/FIN: plano ativo, matrícula sem pagamento, vigência expirada/futura,
renovação, correção com histórico, recibo do titular, autorização e
integração com indicadores e acesso. Preserve simulação e dados de teste.
[Comandos](../testes/comandos.md).
