# 11 — Corrigir o teste de matrícula sem módulo financeiro

**Estado da entrega: CONCLUÍDO.** Três variantes de matrícula e regressão de acesso e compra aprovadas no commit `cfb069e`.

Ao reusar o cartão, execute primeiro a verificação focal. A correção fica limitada aos caminhos abaixo e depende de uma regressão reproduzida.

## Tarefa

Corrigir a montagem de `test_attendant_enrolls_and_renews_without_financial_dependency` para testar a independência da matrícula com o schema atual de identidade e pessoas, inclusive quando as tabelas financeiras estiverem ausentes.

## Escopo permitido

- Teste de integração e fixtures estritamente necessárias em `backend/tests/memberships/test_memberships.py`.
- Registro da nova execução em `docs/testes/comandos.md` e recompilação da SPEC pelas fontes, se o registro mudar.

As migrations, o backend da aplicação, as regras de matrícula e cobrança, a interface, os iniciadores e o banco de uso ficam fora do escopo.

## Contexto e execução

Depende da [auditoria de 27/11](auditoria-2026-11-27.md). Leia RF-31,
especialmente CA-31.1 e CA-31.5, RN-22, RN-24, MEM-01, FIN-02 e VAL-02.
Na auditoria, a variante sem financeiro montava a revisão `0024`. O login
esperava a coluna `usuario.endereco`, introduzida em `0028`, e retornava
HTTP 500 antes da matrícula. A
[fixture vigente](../../../backend/tests/memberships/test_memberships.py)
aplica o head e isola a ausência das tabelas financeiras somente no banco de teste.

1. Use a reprodução publicada como referência histórica. Execute a fixture vigente no head atual para as três variantes. Mantenha o login real da API e os papéis diferentes.
2. Na variante sem módulo financeiro, isole a ausência na fixture de teste. Verifique que a fixture aplica o head, confirma o destino com `check_database` e remove somente as tabelas financeiras de `academia` dentro da transação que será revertida. Confira as dependências declaradas e remova dependentes antes da tabela referenciada. No schema auditado, são `pagamento`, `cobranca_revisao` e `cobranca`. Use nomes explícitos, sem `CASCADE`, e confirme a ausência por inspeção.
3. Mantenha as variantes com pagamento pendente e recusado usando as tabelas financeiras reais no schema atual. Se a montagem sem tabelas encontrar dependência inesperada, registre a falha e o vínculo em vez de suprimir a exceção ou alterar migrations. Um cenário com zero pagamentos complementa a prova, mas não substitui o cenário sem tabelas financeiras.

## Critérios de aceite

- Com as tabelas financeiras ausentes, o login funciona e o atendente cria e
  renova pela API quando a foto de referência está confirmada conforme o
  [cartão 18](18-biometria-antes-da-matricula.md). A consulta confirma a
  matrícula, o responsável, as datas e o histórico.
- Pagamento pendente ou recusado não bloqueia criação ou renovação. Mantêm-se as verificações de replay, sobreposição, plano inativo e revisões.
- Cliente, instrutor e administrador sem permissão de matrícula continuam recebendo a negativa prevista. Mutações mantêm sessão, origem e CSRF.
- A manipulação de schema afeta apenas o PostgreSQL de teste, com rollback confirmado. As três variantes executam sem `skip` ou `xfail` novos.

## Testes esperados

A partir de `backend/`, configure `ACADEMIA_TEST_DATABASE_URL` para o PostgreSQL isolado conforme `docs/testes/comandos.md`. Execute os testes relacionados com dados sintéticos.

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' --tb=short tests/memberships/test_memberships.py
$env:ACADEMIA_AUTH_ALLOW_LOCAL_HTTP = 'true'
uv run --locked --env-file ../.env pytest -o addopts='' --tb=short tests/access/test_authorization.py tests/billing/test_checkout.py
```

Rode `git diff --check` e a verificação documental se registrar evidência. Corrija somente o que estiver no escopo. O aceite de VAL-02 continua uma verificação própria após as duas correções.

## Formato da resposta

Siga o `AGENTS.md`. Em até oito linhas, informe arquivos alterados, testes executados, resultados e pendências.
