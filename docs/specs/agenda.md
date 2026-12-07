# Agenda acadêmica — MOD-09

Mantém ocorrências de aulas, horários e visualizações conforme papel.
A entrega atual oferece agenda; reservas e ação excepcional de capacidade
dependem do escopo aprovado de GATE-07.

## Contrato de ocorrência

- Administração cria, altera e cancela ocorrências. O intervalo deve ter
  fim posterior ao início. Revisão e autoria permitem rastrear mudanças.
- Cancelar retira a ocorrência da agenda pública e preserva o registro
  operacional. Dados expostos usam a apresentação temporal da academia.
- Visitantes e clientes consultam a listagem disponível. Permissões de
  edição e consultas administrativas são verificadas no backend.

## Fontes e aceite

- [Arquitetura e endpoints](../arquitetura/agenda.md).
- RF-30 e RN-25 nos [requisitos](../requisitos/requisitos-funcionais.md) e
  [regras de negócio](../requisitos/regras-de-negocio.md).
- [Manifesto](../prompts/README.md) para [AUL-01](../prompts/07-complementares/AUL-01.md "Agenda de aulas por ocorrências") e GATE-07;
  [testes](../testes/comandos.md) e [checklist](../demonstracao/roteiro-final.md).

Valide criação, intervalo inválido, edição concorrente, cancelamento e
permissões. Confira agenda pública/móvel, fuso e preservação de registros
quando uma ocorrência sai da listagem.
