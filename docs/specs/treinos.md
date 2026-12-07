# Catálogo, fichas e execução — MOD-04

Mantém catálogo de exercícios, prescrição, publicação, versões, pareceres
e sessões realizadas. Consome [equipamentos](equipamentos.md) por contrato
de disponibilidade e a [designação](designacoes.md) para autorizar ações.

## Catálogo e viabilidade

Cada exercício ativo declara uma dispensa explícita de recursos ou
alternativas em grupos. Um grupo é viável quando todos os seus recursos
estão disponíveis. O catálogo gera IDs e descritores conhecidos. Cadastro
inativo permanece em snapshots históricos e sai das novas prescrições.

## Publicação, versão e parecer

- Instrutor designado pode salvar e publicar ficha manual. Geração por IA
  passa pelo mesmo contrato de publicação. Restrições, autoria, snapshot,
  versão-base e recursos são validados antes da gravação.
- Conteúdo publicado é imutável e fica disponível ao cliente com parecer
  PENDENTE. A avaliação posterior identifica autor, versão, data e motivo
  quando necessário. Editar a prescrição cria nova versão.
- Retém-se até 15 versões publicadas completas por cliente, incluindo a
  vigente. Rejeitar ficha posterior elimina o conteúdo da rejeitada
  anterior conforme RF-35. Metadados, parecer e histórico realizado
  são preservados. A numeração permanece monotônica.
- Exportação usa autorização equivalente à consulta. Treino manual
  continua disponível se IA ou recuperação falhar.

## Sessões de treino

Cliente titular e instrutor designado registram carga usada, repetições
realizadas e conclusão do exercício. Sessão guarda itens e histórico
próprios. A atualização do realizado não modifica a prescrição e tem
revisão auditada quando aplicável. Sessões sobrevivem ao expurgo da versão.

## Fontes

| Capacidade | Fonte |
|---|---|
| Exercícios e recursos | [Catálogo](../arquitetura/catalogo-exercicios.md), [equipamentos](../arquitetura/equipamentos.md) |
| Editor e consulta | [Fichas manuais](../arquitetura/fichas-manuais.md), [ficha do cliente](../arquitetura/ficha-do-cliente.md) |
| Publicação, parecer e retenção | [Publicação e parecer](../arquitetura/publicacao-e-parecer.md), RF-15–19 e RF-35 nos [requisitos](../requisitos/requisitos-funcionais.md) |
| Histórico e execução | [Execuções](../arquitetura/execucoes-de-treino.md), [TRN-05](../prompts/04-treinos/TRN-05.md), RF-39 |

## Aceite

Rode suites TRN/API/INT e o recorte FE. Cubra editor, viabilidade de
alternativas, autoria, consulta antes do parecer, retenção, exportação,
isolamento e histórico depois de recarga ou expurgo. Diferencie
capacidade do editor e limites do gerador conforme seus contratos.
[Comandos](../testes/comandos.md) e [roteiro](../demonstracao/roteiro-final.md).
