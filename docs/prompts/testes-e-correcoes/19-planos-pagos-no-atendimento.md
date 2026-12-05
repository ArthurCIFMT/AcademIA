# 19 — Registro de planos pagos pelo atendimento

**Estado da entrega: CONCLUÍDO.** O [cartão 18](18-biometria-antes-da-matricula.md) está concluído.
Depende da base de MEM-00, FIN-01 e FIN-02. A entrega usa a ficha do cliente no
atendimento e mantém a regra de biometria para efetivar a matrícula.

## Tarefa e referências

Retire da área do cliente a ação **Simular compra de plano**. Permita ao
atendente registrar na ficha do cliente um pagamento de plano já recebido
pela academia. A operação acadêmica registra o pagamento localmente.
Leia [AGENTS.md](../../../AGENTS.md), [SPEC](../../../SPEC.md), o
[contrato operacional](../00-contrato-operacional.md),
[RF-26/27/31](../../requisitos/requisitos-funcionais.md),
[RN-24](../../requisitos/regras-de-negocio.md),
[pagamentos manuais](../../arquitetura/pagamentos-manuais.md),
[contrato de pagamento e recibos](../../arquitetura/compra-simulada.md),
[matrículas](../../arquitetura/matriculas.md) e
[testes de FIN-02](../../testes/comandos.md#fin-02--compra-simulada-de-plano).
RF-31 e o contrato documentam o registro pelo atendente e a consulta pelo titular.

## Escopo e restrições

- `backend/app/modules/billing/payments/` para o registro do atendente, a
  retirada da escrita pelo cliente e a leitura de recibos existentes. Ajuste
  somente as permissões e a composição de rotas diretamente relacionadas.
  Use as regras de pagamento manual, auditabilidade, idempotência e validação
  de valor e data existentes, com os snapshots de plano que se aplicarem.
  Se precisar estender o schema, crie migration de pagamento nova e atualize
  o modelo lógico. Preserve recibos e migrations anteriores.
- Frontend em `frontend/src/features/{billing,checkout,clients,memberships}/`
  e menu/rotas relacionados em `frontend/src/app/`. Mostre **Registrar pagamento
  do plano** dentro do cliente selecionado. Preserve **Minhas cobranças** e a
  consulta ao histórico próprio. Remova também atalhos e formulários antigos.
- Preserve o catálogo e preços sob administração, gestão de cobranças,
  correções já autorizadas, recibos e indicadores históricos. A mudança
  não cria gateway, checkout externo, cobrança automática ou etapa de
  pagamento obrigatório. Matrícula não é criada ou renovada pelo pagamento.

## Critérios de aceite

| Cenário | Resultado esperado |
|---|---|
| Atendente registra pagamento | Seleciona cliente e plano ativo cadastrado, confirma os dados e recebe o comprovante de registro local. A gravação associa plano, cliente, valor, data e responsável com os dados mínimos previstos pelo contrato. |
| Validação, repetição e auditoria | Plano inativo, valor inválido e cliente inelegível são recusados sem gravar. Reenvio da mesma solicitação não duplica pagamento. Auditoria identifica o atendente e o registro criado, sem credenciais ou dados bancários sensíveis. |
| Cliente consulta o próprio histórico | O menu não oferece compra ou simulação. O endereço antigo da tela abre uma página sem ação de compra ou redireciona para **Minhas cobranças**. A API antiga deixa de aceitar a escrita do cliente. Recibo antigo continua visível somente pelos acessos autorizados. |
| Permissões | Sessão sem autorização para o atendimento não registra pagamento por essa via. Permissões administrativas existentes e isolamento entre clientes continuam validados no backend. |
| Independência e legado | Registrar pagamento não grava matrícula, referência facial nem autorização de entrada. Cliente com foto confirmada pode ser matriculado sem pagamento. Histórico e totais financeiros existentes permanecem íntegros. |

## Testes e entrega

Em `backend/`, com PostgreSQL de teste:

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' tests/billing/test_checkout.py tests/billing/test_manual_payments.py tests/memberships/test_memberships.py
```

Em `frontend/`, ajuste a suíte do checkout ao novo fluxo ou substitua-a
por teste equivalente em caso de remoção do componente antigo:

```powershell
npm test -- src/features/billing/Billing.test.tsx src/features/checkout/Checkout.test.tsx src/features/memberships/Memberships.test.tsx
npm run typecheck
```

No navegador, entre como atendente e cliente sintéticos. Confira registro,
consulta pelo titular, indisponibilidade do formulário antigo e matrícula
com referência válida sem depender de pagamento. Atualize RF-31, FIN-02,
contratos, checklist e referências diretamente afetadas. Recompile a SPEC.
Registre os resultados e retome M06–M10 antes do VAL-02. Confirme M07
separadamente, pois o teste manual anterior não detalhou esse resultado.
