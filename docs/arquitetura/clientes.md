# Cadastro e manutenção de clientes

## Perfil próprio

`GET /api/v1/meu-perfil` lê a identidade autenticada e os dados cadastrais
dos seus perfis ativos. `PATCH /api/v1/meu-perfil/endereco` recebe apenas
`endereco`, um endereço em texto de até 300 caracteres. O campo é opcional
na conta e pode ser limpo com `null`. A escrita exige sessão e CSRF e
usa o titular da sessão. O mesmo endereço acompanha os papéis acumulados. A tela mostra o endereço
salvo em leitura e oferece **Alterar endereço**. Em uma conta sem endereço,
mostra **Adicionar endereço**. Cancelar descarta o rascunho.
As respostas usam `Cache-Control: no-store`.
`GET /api/v1/meu-perfil/foto` devolve JPEG ao titular, com a foto própria como
primeira opção. Para um cliente sem foto própria, pode exibir a miniatura da
referência facial ativa. Sem imagem disponível, a tela mostra as iniciais.

Em **Meu perfil → Foto do perfil**, clientes, atendentes, instrutores e
administradores atualizam a própria imagem. O `POST /api/v1/meu-perfil/foto`
recebe JSON com apenas `imagem_base64` e retorna 204 após salvar. A sessão
e o CSRF são obrigatórios. O servidor determina a conta, sem receber ID,
caminho, URL externa ou dados do provedor. A foto acompanha a identidade ao
trocar de papel. Ao voltar do seletor de arquivos, a tela mantém a foto
escolhida enquanto a sessão é revalidada. A API usa `Cache-Control: no-store` e serve o conteúdo como
`image/jpeg`.

Aceitam-se JPEG e PNG estáticos de até 4 MiB e até 4096 px por lado. O backend
remove metadados e grava um JPEG de até 192 px por lado no diretório privado
`backend/data/profile-photos`. Um novo envio válido substitui o arquivo anterior
de forma atômica. A imagem está associada à conta pelo UUID e integra o backup
local de arquivos privados. A foto própria não altera a referência de matrícula
nem vai ao CompreFace, aos relatórios ou à IA.

**Meu perfil** agrupa identidade, dados cadastrais dos papéis ativos e
edição de endereço e foto. O layout se ajusta à largura da tela e a foto ou as
iniciais ocupam um espaço fixo no cabeçalho.

[PES-02](../prompts/02-identidade-pessoas/PES-02.md "Cadastro e manutenção de clientes") monta as rotas no ponto de composição `backend/app/main.py` e liga
a tela às áreas administrativa e de atendimento em `frontend/src/app/AppRoutes.tsx`.
O módulo reutiliza o cliente HTTP da SPA e a tela pública de primeiro acesso.
Os serviços de convite de [PES-01](../prompts/02-identidade-pessoas/PES-01.md "Cadastro e manutenção de funcionários") e PES-02 ficam em `backend/app/modules/people/`
e usam as portas de identidade e notificações. A alteração de PES-01 se limita
a essa extração e mantém o contrato de funcionários.

## API e dados cadastrais

| Rota | Operação |
|---|---|
| GET /api/v1/clientes | Lista paginada. `busca` filtra parte do nome ou e-mail e ignora diferenças de maiúsculas. `pagina` começa em 1, com 20 resultados por padrão e máximo de 100. |
| GET /api/v1/clientes/{user_id} | Consulta o cadastro, o estado da conta e do perfil e a entrega do último convite. |
| POST /api/v1/clientes | Cria o cadastro e devolve 201. `vincular_existente` permite anexar o perfil à conta de funcionário identificada pelo e-mail. |
| PUT /api/v1/clientes/{user_id} | Atualiza nome, nascimento, telefone, CPF e estado do perfil. Exige a `revisao` da consulta. |
| POST /api/v1/clientes/{user_id}/convite | Emite outro convite de primeiro acesso. Exige conta convidada, perfil ativo e a `revisao` da consulta. |

O detalhe retornado pelas operações de cadastro expõe o campo opcional
`instrutor_responsavel` com ID e nome. Consulte a
[distribuição automática](designacoes.md#distribuição-automática-e-transferência).

Administrador e atendente ativos acessam as rotas. O backend verifica
permissões da sessão e exige origem e CSRF nas mutações. Nome, e-mail e
data de nascimento são obrigatórios. No cadastro e na atualização, a data civil
de referência é a de São Paulo. A interface e a API rejeitam nascimento futuro
ou idade de 100 anos completos ou mais. A tela informa data inválida quando
necessário, sem lembrete permanente sobre idade. O telefone é opcional. O e-mail é o
identificador da conta e permanece fixo na edição cadastral deste módulo.
A listagem e o detalhe retornam `idade` em anos completos, calculada a cada
consulta pela data civil de São Paulo. A idade muda no aniversário, sem gravação
periódica e sem mudar a revisão do cadastro. Datas antigas fora da faixa têm
idade nula e aviso na interface. A data cadastrada permanece no detalhe para
conferência e correção pelo atendente.
A operação de vínculo exige indicação explícita, conta ativa ou convidada,
perfil de funcionário existente e ausência de perfil de cliente. A criação
normal recusa e-mail em uso em qualquer estado de conta. Duplicidade e
revisão desatualizada retornam 409.

O CPF é opcional e aceita onze dígitos ou a forma pontuada. A API verifica
os dígitos e normaliza o valor para onze caracteres numéricos, incluindo zeros
à esquerda. Valor inválido retorna 422. A unicidade vale inclusive para perfis
inativos, e duplicidade retorna 409 sem criar conta ou emitir convite.
Uma atualização que omite `cpf` preserva o valor. Enviar `null` ou vazio
remove o valor cadastrado. O campo aparece em respostas de detalhe e mutação
destas rotas, com acesso administrativo ou de atendimento e `Cache-Control:
no-store`. Listagem, busca, autenticação, onboarding, IA, e-mails e auditoria
ficam fora desse tratamento.

O cadastro usa as tabelas da revisão 0003, com CPF em `cliente` desde a
revisão 0017. Conta, perfil e papel são escritos
na mesma transação com auditoria. A inativação muda somente o perfil cliente,
preserva histórico e mantém as permissões de eventual perfil de funcionário
ativo. A elegibilidade para acesso físico pertence aos módulos de matrícula e
biometria. O cadastro pode ser iniciado antes da matrícula, foto e onboarding.

## Primeiro acesso

A [UX-08](../prompts/11-experiencia-interface/UX-08.md "Cadastros, catálogos e operação administrativa") organiza resultados por nome, idade, e-mail e situação do perfil.
A busca mantém o filtro ao paginar. Na edição, dados cadastrais, conta e
convite aparecem em áreas próprias. **Convite de primeiro acesso** mostra
o estado retornado pelo servidor e orienta como consultar o Mailpit. As
telas administrativas usam dados cadastrais. O onboarding profissional
continua acessível pelo fluxo de designação.

Uma conta nova recebe o mesmo fluxo de credencial já usado para funcionários.
Ao vincular uma conta ativa, a pessoa mantém a credencial que já possui.
O envio ocorre após o commit e o resultado aparece no cadastro. Falha
de entrega preserva a conta convidada. O reenvio invalida o link anterior
e permite até três emissões por identidade em 24 horas, compartilhadas com
o cadastro de funcionários. O backend armazena apenas o hash do token e o
convite usa o [Mailpit local](notificacoes.md#ensaio-local-com-mailpit).

O convite de credencial abre `/primeiro-acesso` e expira em 24 horas.
O backend exige a finalidade `PRIMEIRO_ACESSO` para definir a senha.
O convite de onboarding pertence a [ONB-01](../prompts/03-onboarding/ONB-01.md "Convite e acesso por link seguro") e tem finalidade e sessão próprias.
