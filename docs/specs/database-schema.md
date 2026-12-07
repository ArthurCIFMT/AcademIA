# Esquema de dados e evolução do MER

Use esta sub-spec quando o escopo tocar schema, migrations, índices,
relacionamentos, fixtures ou restauração. Os módulos mantêm a propriedade
das tabelas e interagem por contratos de aplicação.

## Modelo e revisão física

| Artefato | Uso |
|---|---|
| [MER fornecido](../arquitetura/modelo-de-dados/original/README.md) | Referência conceitual original de 18 entidades, imagem preservada por hash. |
| [Modelo lógico DBML](../arquitetura/modelo-de-dados/modelo-logico.dbml) e [JSON](../arquitetura/modelo-de-dados/modelo-logico.json) | Tabelas, propriedades e relações do escopo aprovado. |
| [Dicionário](../arquitetura/modelo-de-dados/dicionario.md) e [invariantes/estados](../arquitetura/modelo-de-dados/invariantes-e-estados.md) | Semântica por entidade, regras de integridade e máquinas de estado. |
| [Migrations](../../database/README.md) e [versões](../../database/migrations/versions/) | Schema físico de cada revisão e procedimento de evolução. |
| [Revisão do MER](../arquitetura/revisao-mer.md) e [visualização 0016](../arquitetura/modelo-de-dados/visualizacao-otimizada/README.md) | Comparativos históricos e normalização da persistência. |
| [Qdrant](../arquitetura/banco-vetorial.md) e [dados de IA/RAG](../arquitetura/modelo-de-dados/dados-rag-ia.md) | Vetores separados do domínio relacional e seus metadados de curadoria. |

A auditoria do modelo lógico desta entrega contou 47 tabelas e 388
colunas. O modelo inclui planejamento; a revisão física de aceite é 0032,
com sessões de treino. Para números atuais do banco, confira o schema da
migration e a [rastreabilidade](../arquitetura/rastreabilidade.md).

## Alterações e testes

- Crie migration incremental, preserve o histórico e atualize as
  representações lógicas e dicionário afetados. Use constraints para o
  que o banco pode garantir. Use revisões e transações em operações
  concorrentes. As chaves estrangeiras preservam titularidade e histórico.
- [ADR-013](../arquitetura/decisoes/ADR-013-normalizacao-persistencia-ia-chat.md)
  descreve a normalização de chat/IA. [TRN-05](treinos.md) separa execução
  real de conteúdo prescrito e preserva snapshots após expurgo.
- Use seeds sintéticos, banco de teste e comandos de migration/integração.
  Restaure backup em volumes separados para testar recuperação.
  [Comandos](../testes/comandos.md) e [restauração INF-07](../testes/inf07-aceitacao-compose.md).

## Prompts citados

- [Aceite da instalação Docker em ambiente limpo (INF-07)](../prompts/09-infraestrutura/INF-07.md)
- [Registrar exercícios realizados e consultar histórico (TRN-05)](../prompts/04-treinos/TRN-05.md)
