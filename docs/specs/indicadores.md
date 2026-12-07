# Indicadores e relatórios — MOD-11

Apresenta dados consolidados aos administradores autorizados. Consome
projeções dos módulos proprietários de identidade, acesso e financeiro.

## Dados e comportamento

- Painel consolida clientes e funcionários, matrículas, frequência,
  pessoas presentes e registros financeiros simulados.
- Frequência consulta dados históricos autorizados. Lotação atual vem da
  projeção de passagens do módulo de acesso, com saída anônima.
- Métricas financeiras refletem registros e períodos documentados.
  Indicadores com falha exibem estado apropriado e preservam isolamento.
- Relatórios e exportações reutilizam autorização do recurso. Biométricos
  e dados médicos ficam fora de relatórios operacionais comuns.

## Fontes e aceite

- [Painel administrativo](../arquitetura/painel-administrativo.md), RF-28/29,
  [frequência e lotação](../arquitetura/frequencia-lotacao.md) e
  [financeiro](financeiro.md).
- [Rastreabilidade](../arquitetura/rastreabilidade.md),
  [comandos](../testes/comandos.md), [VAL-02](../testes/val02-aceitacao-final.md)
  e [teste manual](../demonstracao/roteiro-final.md).

DSH/FIN/E2E cobrem escopo por papel, dados persistidos por período, leitura
dos gráficos, consistência de lotação, falha parcial e legibilidade no
celular.

## Prompts citados

- [Aceitação e regressão dos módulos finais (VAL-02)](../prompts/10-validacao-final/VAL-02.md)
