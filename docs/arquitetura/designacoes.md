# Designação do instrutor responsável

[PES-03](../prompts/02-identidade-pessoas/PES-03.md "Designação de instrutor responsável") monta o router e a dependência de autorização em
`backend/app/main.py`. O adaptador `backend/app/modules/people/assignment_directory.py`
oferece nomes, elegibilidade e bloqueio de identidades do MOD-01 por contrato.
O MOD-02 mantém a relação histórica em sua própria tabela. A SPA conecta as
telas em `frontend/src/app/AppRoutes.tsx` e oferece a entrada no detalhe de
cliente em `frontend/src/features/clients/ClientDirectory.tsx`.

## API e autorização

| Rota | Operação |
|---|---|
| GET /api/v1/designacoes/instrutores | Administrador pesquisa candidatos ativos por nome ou e-mail. |
| GET /api/v1/designacoes/clientes/{client_id} | Administrador consulta vínculo atual e histórico paginado, com início, fim e autor. |
| PUT /api/v1/designacoes/clientes/{client_id} | Administrador cria ou substitui o vínculo, enviando `instrutor_id` e `vigente_id`. |
| GET /api/v1/designacoes/minhas | Instrutor consulta a lista paginada dos clientes elegíveis designados à própria sessão. |
| GET /api/v1/designacoes/transferencias/clientes | Instrutor ativo pesquisa clientes elegíveis por nome. A projeção contém ID, nome e vínculo vigente com responsável. |
| GET /api/v1/designacoes/transferencias/instrutores | Instrutor ativo pesquisa candidatos ativos, com ID e nome na resposta. |
| PUT /api/v1/designacoes/transferencias/{client_id} | Instrutor ativo transfere mesmo quando o cliente pertence a outro responsável. Usa o mesmo DTO de troca e retorna 204. |

A primeira designação usa `vigente_id: null`. Uma troca informa o UUID do
vínculo que o administrador consultou. Se outro operador já o substituiu,
a API retorna 409. Selecionar o mesmo instrutor com o vínculo vigente correto
preserva o registro existente. O backend exige a política de administrador,
origem e CSRF para a alteração. A lista do instrutor usa o ator autenticado
e retorna somente o identificador, nome do cliente e início da designação.

A migration 0005 cria o índice parcial único por cliente com `fim IS NULL`.
A transação bloqueia as identidades envolvidas, verifica elegibilidade, fecha
o vínculo anterior no mesmo instante em que abre o novo e grava auditoria.
O autor e as datas do vínculo anterior ficam disponíveis no histórico.
Perfil cliente ativo com conta convidada pode receber designação. O instrutor
precisa de conta ativa, perfil funcionário ativo e papel efetivo de instrutor.

## Leitura profissional

Na administração, a [UX-08](../prompts/11-experiencia-interface/UX-08.md "Cadastros, catálogos e operação administrativa") identifica o cliente e seu responsável atual
antes da seleção, com pesquisa por nome ou e-mail e paginação dos instrutores
e do histórico. A troca usa o identificador do vínculo vigente consultado.

O adaptador `PostgresAssignmentReader` implementa `AssignmentReader`.
Rotas que protegem informações por designação podem receber
`assignments: AssignmentAccess` e chamar `require_permission` com a operação
e o identificador do cliente obtido do recurso. Serviços transacionais podem
instanciar o leitor com a sessão da própria operação. A verificação considera
vínculo sem fim e elegibilidade dos dois perfis. Desativação de perfil ou troca
de instrutor retira a autorização mesmo quando a sessão antiga permanece aberta.

Se o instrutor ficar inativo, a designação administrativa fica registrada
como indisponível. O administrador pode substituí-la. O registro permanece
como referência histórica e fica fora da consulta profissional enquanto o
perfil estiver inativo. O módulo de avaliação usa esse contrato nas
[rotas profissionais](onboarding.md#avaliação-pelo-instrutor-designado).

## Distribuição automática e transferência

O cadastro e a reativação de cliente distribuem as pendências elegíveis.
O primeiro acesso que ativa um instrutor, o vínculo de papel a uma conta ativa
e a reativação de instrutor também executam a distribuição. Cada cliente sem
vínculo recebe o instrutor ativo com menos vínculos vigentes, com desempate por
UUID. Clientes já designados conservam o vínculo e, se faltarem instrutores,
cadastro e convite seguem normalmente.

Cadastro, ativação e edição das designações usam um bloqueio transacional
comum da academia. Na transferência, confirma-se a vigência esperada antes
de encerrar e criar vínculos. O índice parcial existente continua garantindo
um vínculo vigente por cliente. A operação usa os mesmos controles de sessão,
origem e CSRF das demais escritas.

Em **Instrutor → Meus clientes → Transferir cliente**, qualquer instrutor ativo
pesquisa cliente e destino pelo nome. A confirmação mostra responsável atual
e novo responsável. A operação grava `assignment.replaced` com o autor e
vincula a auditoria ao novo registro. O responsável anterior e a data da
troca ficam no histórico de vínculos. Para distribuição automática, o evento
`assignment.automatic` tem ator nulo, e a designação preserva a identidade
do usuário cuja operação disparou a distribuição, quando o disparo vem da API.
