# Planos e matrículas — MEM-01

O atendente trabalha em **Clientes e convites → Matrícula e acesso**, com o
cliente selecionado. **Registrar pagamento do plano** grava localmente um
recebimento. O resumo do último registro simulado retorna plano,
estado e instante pelo contrato de cobrança próprio. A seção **Foto de
referência** vem antes da inscrição. Ao confirmar a referência, o atendente
pode efetivar a matrícula mesmo na ausência de compra. Cadastros antigos
sem referência exibem **Biometria pendente** e mantêm o histórico. A nova
captura na chegada permanece na tela de reconhecimento. Frequência muda
após confirmação da passagem.

O plano pode ter um preço fictício em reais para a
[registro de pagamento de plano](compra-simulada.md). O preço é opcional na API e no cadastro
administrativo. Uma edição que omite o campo preserva o preço atual.

MOD-08 mantém os planos da academia e os períodos contratados pelo cliente.
Na área administrativa, **Gerenciar planos** permite criar, editar e desativar
planos. No atendimento, **Clientes e convites → Matrícula e acesso** permite
consultar o histórico e registrar o próximo período.
Administrador e atendente usam seus respectivos papéis. Uma conta com ambos
os papéis pode operar nas duas áreas.

## Regras aplicadas

- Plano possui nome, duração positiva em dias, estado ativo/inativo
  e limite diário opcional. Limite ausente representa entradas sem teto diário.
  Ao cadastrar ou editar um plano, a duração deve permitir calcular uma data final
  até 31/12/9999 para uma matrícula iniciada na data civil atual de São Paulo.
- Somente o atendente ativo pode matricular cliente com perfil habilitado e
  conta ativa ou convidada. A autenticação do aluno segue os estados da conta.
- O término é calculado como início mais duração menos um dia. Os dois extremos
  são inclusivos, no dia civil de São Paulo. A renovação cria outro registro e
  pode começar a partir do dia seguinte ao último término, inclusive de uma
  matrícula futura. As datas podem ser consultadas no histórico. Para um início
  escolhido que exceda a faixa ao somar a duração, a API retorna 422 e a tela
  explica o bloqueio ao atendente, inclusive em planos cadastrados anteriormente.
- Vigência, janela e limite ficam congelados em cada matrícula. Editar ou
  inativar o plano preserva seus efeitos nos períodos já registrados.
- Matrícula e renovação independem de pagamento, comprovante e serviço financeiro.
  O formulário do atendente registra o período com a revisão do plano exibido.
- A transação valida a referência facial `ATIVA` do mesmo cliente pela porta
  de biometria. A mesma referência confirmada pode ser reutilizada na renovação.
  Sem referência confirmada, devolve 409 com `referencia_facial` em `details`.
  A verificação não afeta consulta ou replay de períodos já gravados.
- A transação serializa inscrições concorrentes pelo cliente por meio do serviço
  de pessoas e mantém a revisão do plano estável durante a contratação. A escrita
  e a auditoria do responsável são atômicas. Repetir o UUID de solicitação do
  mesmo atendente, cliente, plano e início devolve a matrícula registrada.
- O histórico expõe estado persistido (`ATIVA` ou `ENCERRADA`) e situação
  calculada (`FUTURA`, `VIGENTE`, `VENCIDA` ou `ENCERRADA`). O calendário
  deriva a situação sem atualizar cada registro na virada do dia. A lista
  exibe o nome do plano e a vigência. O início do próximo ciclo de cobrança é
  o dia seguinte ao término inclusivo. A data orienta o atendente a registrar
  o pagamento e a renovação. Cobranças continuam com lançamento manual.
- **Corrigir matrícula** permite ajustar o plano ou o início, com término
  derivado da duração. Mantendo o plano, a correção preserva a duração e
  as condições registradas. O atendente seleciona um motivo. A operação
  encerra o original e inclui o período corrigido, preservando o original,
  seus vínculos de cobrança, decisões e passagens. A auditoria identifica
  o responsável, a matrícula original e o motivo.
- A correção verifica sobreposição com os outros períodos do cliente. Uma
  matrícula vencida só admite substituição por outro período passado. Para
  período vigente ou futuro, a referência facial confirmada continua exigida.
  Renovações usam o último fim dos períodos que ainda não foram encerrados.

## REST e JSON

Rotas sob `/api/v1`. Operações de escrita exigem sessão e CSRF. Listas usam
`itens`, `pagina`, `limite` e `total`. Datas são ISO 8601 `AAAA-MM-DD`.

| Método e rota | Permissão | Operação |
|---|---|---|
| `GET /admin/planos` | Administrador | Lista planos ativos e inativos |
| `POST /admin/planos` | Administrador | Cria plano (201) |
| `PUT /admin/planos/{plan_id}` | Administrador | Edita os dados e o estado do plano |
| `GET /atendimento/planos` | Atendente | Lista planos ativos |
| `GET /atendimento/clientes/{client_id}/matriculas` | Atendente | Lista histórico, começando pelo último período |
| `POST /atendimento/clientes/{client_id}/matriculas` | Atendente | Matricula ou renova (201) |
| `POST /atendimento/clientes/{client_id}/matriculas/{membership_id}/correcao` | Atendente | Encerra o original e devolve a matrícula corrigida (200) |

Planos recebem `nome`, `duracao_dias`, `limite_acessos` e
`ativo`, com `solicitacao_id` UUID na criação e `revisao` na edição.
Matrículas recebem `solicitacao_id`, `plano_id`, `plano_revisao` e `inicio`.
O backend obtém o responsável da sessão e devolve a vigência, `proxima_cobranca_em` e o objeto `limites_snapshot` com `limite_acessos` e `janela_limite`. Quando
limitada, a janela é `DIA_CIVIL`. Sem teto, os dois campos são nulos. Plano
inativo, revisão superada e período conflitante retornam 409.

O histórico também retorna `ultimo_fim` para a próxima renovação. A correção
recebe `solicitacao_id`, `inicio` e `motivo`. Para mudar o plano, informe
juntos `plano_id` e `plano_revisao` de um plano ativo. O mesmo registro é
recuperado no reenvio da correção com os mesmos dados e responsável.

## Porta para acesso

`app.modules.memberships.service.valid_membership(db, client_id, at=instante)`
recebe um instante com fuso e devolve `ValidMembership` com ID e
limites contratados, ou `None` quando não há matrícula ativa no dia consultado.
A autorização de entrada combina essa consulta com conta, identidade
e uso diário no motor do [ACS-03](../prompts/06-acesso/ACS-03.md "Motor de autorização de entrada"). A contagem das passagens confirmadas
pertence ao módulo de acesso e continua por cliente e dia civil, inclusive em
caso de renovação. [Decisões do GATE-08](preparacao-gate-08.md).

## Prompts citados

- [Planos e matrícula manual mínima (MEM-01)](../prompts/06-acesso/MEM-01.md)
