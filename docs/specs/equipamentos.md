# Equipamentos — MOD-10

Mantém inventário de uma academia, situação operacional e imagens.
O [catálogo de exercícios](treinos.md) é proprietário dos requisitos de
recurso e consulta esta disponibilidade por contrato.

## Fluxos

- Administrador cadastra, consulta, edita e desativa equipamento com
  informações básicas e imagem opcional. A alteração preserva o registro.
- A listagem pública e do cliente expõe equipamentos ativos, descrições,
  fotos ou ilustrações quando existentes. Os créditos acompanham a origem.
- Um exercício dependente de equipamento só é viável quando o grupo
  escolhido atende disponibilidade. Publicação manual e por IA revalidam
  candidatos. Fichas e sessões anteriores conservam histórico.
- Uploads validam formato real, tamanho e permissões. Alterações de imagem
  usam teste no navegador com persistência, cancelamento e entrada inválida.

## Fontes e aceite

- [Contrato de equipamentos](../arquitetura/equipamentos.md), RF-32–33
  nos [requisitos](../requisitos/requisitos-funcionais.md) e
  [catálogo de exercícios](../arquitetura/catalogo-exercicios.md).
- [Fotos e ilustrações UX-10](../testes/ux10-fotografias.md),
  [créditos e licenças](../interface/creditos-de-imagens.md) e
  [preparo de dados de demonstração](../../database/seeds/README.md).
- [Comandos de testes](../testes/comandos.md) para EQP e regressão de imagens.

Exercite cadastro, permissões, disponibilidade após alteração, listagem
pública/móvel e publicação impedida por recurso indisponível. Verifique
imagens antes e depois de recarregar.

## Prompts citados

- [Identidade visual com fotografias e catálogo de demonstração (UX-10)](../prompts/11-experiencia-interface/UX-10.md)
