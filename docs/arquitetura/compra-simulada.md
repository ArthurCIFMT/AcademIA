# Pagamento de plano no atendimento — FIN-02 e cartão 19

Em **Administração → Gerenciar planos**, o administrador pode informar o preço
simulado em reais. Planos ativos com preço cadastrado aparecem no registro de
pagamento. O preço sugere o valor inicial do formulário.

Em **Atendimento → Clientes e convites → Matrícula e acesso**, o atendente
seleciona **Registrar pagamento do plano**, escolhe um plano ativo e confirma
valor recebido e data. O sistema grava comprovante local e auditoria, com
identificadores do plano, cliente e responsável. O valor recebido deve ser
positivo, com até duas casas decimais. A data não pode ser futura no horário de
São Paulo. O nome do plano e o valor recebido ficam no histórico.

**Minhas cobranças** mostra ao titular plano, valor, datas e situação dos
próprios recibos. O UUID permanece nos contratos internos e no comprovante
do atendimento. O endereço antigo
da compra aponta para essa tela. Os recibos anteriores, inclusive pendentes
e recusados, continuam consultáveis. A matrícula ou renovação exige referência
facial confirmada e é registrada separadamente pelo atendente.

## Contratos REST

As sessões protegem as rotas, a escrita exige CSRF e as respostas usam
`Cache-Control: no-store` para dados do cliente.

| Método e rota (prefixo `/api/v1`) | Operação |
|---|---|
| `GET /atendimento/clientes/{client_id}/pagamentos-plano/planos` | Planos ativos com preço para o formulário do atendimento. |
| `POST /atendimento/clientes/{client_id}/pagamentos-plano` | Registra `solicitacao_id`, `plano_id`, `valor` e `pago_em`. |
| `GET /atendimento/clientes/{client_id}/ultima-compra-simulada` | Resumo do último registro simulado na ficha. |
| `GET /cliente/compra-simulada` | Histórico paginado do titular. |
| `GET /cliente/compra-simulada/{purchase_id}` | Recibo próprio. ID ausente ou de terceiro retorna 404. |

A criação devolve 201. Reenvio idêntico pelo mesmo atendente devolve 200 com
o recibo original. ID reutilizado com dados divergentes, plano indisponível ou
cliente inelegível retornam 409. A rota antiga de escrita do cliente retorna 405.

O registro usa `pagamento` com origem `SIMULACAO`, estado `CONFIRMADO`, instantâneo
do nome do plano e vínculo `registrado_por_id` existente. `pago_em` é a data civil
do recebimento; `simulado_em` e `confirmado_em` registram o instante UTC da inclusão.
A tabela e a revisão `0027` comportam o registro. Os totais usam a data do recebimento.

## Prompts citados

- [Registro local de pagamento de plano (FIN-02)](../prompts/08-financeiro/FIN-02.md)
- [19 — Registro de planos pagos pelo atendimento (cartão 19)](../prompts/testes-e-correcoes/19-planos-pagos-no-atendimento.md)
