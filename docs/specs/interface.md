# Interface e experiência de uso

Esta sub-spec orienta alterações de frontend que atravessam módulos.
A SPA é responsiva, em português, com menus por papel e estado de sessão.

## Navegação e apresentação

- A página inicial pública oferece login, equipamentos e agenda. Após
  autenticar, a navegação mostra o papel vigente e suas ações.
- O escopo visual atual usa tema escuro com verde-lima, arte sem pessoas
  na entrada/login e imagens de equipamentos com origem registrada.
  Placeholders leves e rótulos claros mantêm a leitura no celular.
- Dentro de cada área, preserve estado pertinente, foco e retorno às
  telas após recarga, consulta ou ação. Menus móveis e teclado continuam
  utilizáveis em larguras pequenas.
- Meus treinos, Assistente, perfil e histórico distinguem seus estados.
  Ficha vigente, parecer e dados realizados têm apresentação própria.
- Seleção e upload de foto preservam rota, prévia e estado quando o
  navegador retorna ao foco. Fotos de perfil e biometria são fluxos
  separados. Confirme persistência e rejeição no navegador.

## Fontes e aceite

- [Requisitos de experiência](../requisitos/experiencia-e-interface.md),
  [UX-09](../testes/ux09-aceite-visual.md) e
  [UX-10](../testes/ux10-fotografias.md).
- [Créditos das imagens](../interface/creditos-de-imagens.md),
  [frontend](../../frontend/README.md) e
  [checklist final](../demonstracao/roteiro-final.md).
- [Comandos](../testes/comandos.md) para FE, E2E e regressões de upload.
  Teste estados vazio/carregando/erro/sucesso, mobile, foco, teclado e
  autorização na API. Use as evidências visuais e limites da revisão.

## Prompts citados

- [Aceitação visual, acessibilidade e regressão integrada (UX-09)](../prompts/11-experiencia-interface/UX-09.md)
- [Identidade visual com fotografias e catálogo de demonstração (UX-10)](../prompts/11-experiencia-interface/UX-10.md)
