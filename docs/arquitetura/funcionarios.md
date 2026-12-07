# Cadastro e manutenção de funcionários

[PES-01](../prompts/02-identidade-pessoas/PES-01.md "Cadastro e manutenção de funcionários") monta o router no ponto de composição `backend/app/main.py` e
integra a tela à área administrativa em `frontend/src/app/AppRoutes.tsx`.
A tela reaproveita o cliente HTTP de `frontend/src/lib/api/auth.ts` e a
confirmação de senha em `frontend/src/features/auth/RecoveryPages.tsx`.
A identidade fornece emissão e cancelamento do convite e o bloqueio
transacional de alterações de administrador. Notificações fornece a
consulta do estado de entrega. Esses pontos de ligação complementam os
diretórios de implementação do cartão.

## API e autorização

| Rota | Operação |
|---|---|
| GET /api/v1/funcionarios | Lista com `pagina` e `limite`. Página inicial 1 e tamanho padrão 20, com máximo 100. |
| GET /api/v1/funcionarios/{user_id} | Consulta dados, papéis, estado do perfil e estado do último convite. |
| POST /api/v1/funcionarios | Cria identidade e perfil na mesma transação, ou vincula uma identidade existente quando indicado expressamente. |
| PUT /api/v1/funcionarios/{user_id} | Atualiza nome, data de admissão, cargos/papéis e estado do perfil. Exige a `revisao` da consulta. |
| POST /api/v1/funcionarios/{user_id}/convite | Emite novo convite para funcionário ativo com conta convidada. Exige a `revisao` da consulta. |

O backend verifica o papel de administrador em todas as rotas. Mutações usam
origem da SPA e CSRF da sessão. Os papéis administrativos disponíveis são
administrador, atendente e instrutor. Nome, admissão e pelo menos um
papel operacional são obrigatórios. A interface apresenta uma única seleção
de cargos, acumuláveis conforme ADR-002. O backend deriva `cargo` dos papéis
selecionados; o campo legado de entrada é opcional/depreciado e não controla
permissões nem substitui essa derivação. O campo de saída e a coluna física são
mantidos para compatibilidade. Registros preexistentes não são reescritos em lote.
O vínculo explícito usa o e-mail da conta
de cliente existente. Conta ativa mantém as credenciais. Conta convidada
recebe um convite de primeiro acesso. Duplicidade incompatível, revisão antiga
ou tentativa de remover o último administrador ativo recebem 409.

A inativação altera o perfil de funcionário. A conta e eventual perfil de
cliente ativo continuam independentes. A política de autorização recalcula
os papéis efetivos a cada requisição. As mudanças preservam o perfil histórico
e geram auditoria com ator e instante. Atribuição de papéis e mudanças de
papel ou estado também avisam os administradores ativos. O bloqueio
transacional de administradores é compartilhado com o bootstrap inicial.
A entrega reutiliza as tabelas instaladas nas revisões 0003 e 0004.

## Convite e primeiro acesso

A [UX-08](../prompts/11-experiencia-interface/UX-08.md "Cadastros, catálogos e operação administrativa") agrupa dados do funcionário e cargos. Cada cargo é uma opção
selecionável de papel do sistema. O estado do convite fica separado da
confirmação de cadastro e inclui a validade e o reenvio autorizado.

O envio ocorre após o commit do cadastro. O detalhe mostra validade e estado
da entrega. Falha de SMTP preserva a conta convidada e o perfil criado.
O botão **Reenviar convite** emite novo link e invalida o anterior. São
permitidas até três emissões em 24 horas por conta convidada. A mesma revisão
usada novamente recebe 409, evitando reenvio duplicado. O envio de teste usa
o [Mailpit local](notificacoes.md#ensaio-local-com-mailpit).
O formulário informa explicitamente que Gmail/Outlook não recebem mensagens
neste ambiente e oferece a caixa local quando configurada no frontend.

O link abre `/primeiro-acesso` no frontend com o token no fragmento. A SPA
remove o fragmento e envia o token e a senha no JSON ao endpoint já existente
`POST /api/v1/auth/first-access`. O token expira em 24 horas e é consumido ao
definir a senha. A autenticação usa a mesma identidade criada ou vinculada.
Se o perfil for inativado enquanto a conta estiver convidada, os links
pendentes são invalidados quando não há outro perfil ativo de cliente.
