# Execuções de treino e histórico de sessões

Fluxo implementado em [TRN-05](../prompts/04-treinos/TRN-05.md).
O requisito é [RF-39](../requisitos/requisitos-funcionais.md#rf-39--registrar-exercícios-realizados-e-consultar-histórico).

## Prescrição e execução

A versão publicada guarda o treino prescrito e seu parecer. A execução é
um registro próprio de MOD-04, vinculado a um cliente, à versão publicada
usada e ao dia selecionado. Clientes podem registrar a própria execução.
O instrutor responsável pela designação vigente pode consultar e corrigir as
execuções dos seus clientes usando os mesmos contratos públicos de aplicação.
Autoria ou parecer de uma ficha não substituem a designação. A autorização de
RF-39 também se aplica ao acesso direto ao histórico.

- **Sessão** identifica uma ocorrência. É iniciada por ação explícita e
  pode ser reaberta pelo identificador. Repetir o mesmo dia em outra ocasião
  cria outra sessão. Data da ocorrência e da escrituração usam a convenção
  UTC do sistema e a apresentação local já definida.
- **Item da sessão** identifica a posição do exercício na versão/dia de
  origem. O ID do exercício isolado é insuficiente quando ele se repete.
  Registra uma carga em kg opcional, total de repetições realizadas opcional
  e o estado feito/a fazer. Carga zero identifica treino sem carga externa.
  Ausência de valor permanece explícita. A ordem do dia é a da versão
  utilizada e a posição de cada item é identificável pela sessão.
- **Correções** registram responsável, hora e informação alterada na auditoria.
  Atualizações concorrentes usam a revisão do recurso e reenvios não duplicam
  a sessão ou o evento. Alterar a carga, repetições ou marcação registra o
  realizado e preserva a numeração da ficha e seu parecer.

## Retenção e histórico

O histórico próprio lista sessões em ordem cronológica e exibe os itens
registrados com o nome do exercício da época. Referenciar metadados duráveis
da versão e snapshot mínimo do item usado, com posição, nome e valores
realizados. O relacionamento tem de sobreviver à exclusão física de dias
e itens prescritos. Para consultar ou corrigir uma sessão existente após
expurgo, validar o cliente e os itens pelo registro da sessão. Novas sessões
exigem conteúdo publicado disponível. RF-17, RF-35 e RN-18 protegem o histórico e mantêm o
expurgo da prescrição consultável. O histórico de sessões não restaura
a ficha expirada, não entra no limite de 15 e fica fora da exportação
da ficha e do contexto automático da IA.

O MER original permanece como referência conceitual. A revisão 0032 cria
as três tabelas de sessão, item e revisões documentadas no modelo lógico.

## Contrato REST v1

O prefixo é /api/v1/treinos/clientes/{client_id}/sessoes. As respostas
fornecem schema_version 1 e usam Cache-Control no-store.

| Método e caminho relativo | Operação |
|---|---|
| POST no prefixo | Iniciar sessão com versao_id, dia_ordem (começa em 1) e solicitacao_id. A repetição da mesma solicitação pelo mesmo iniciador retorna a sessão já criada. |
| GET no prefixo | Listar sessões da mais recente à mais antiga, com pagina e limite. Cada resumo inclui data UTC, título/ordem do dia, número e origem da ficha. |
| GET /{session_id} | Abrir a sessão com os itens e valores realizados de cada posição. |
| PUT /{session_id}/itens/{position} | Enviar solicitacao_id, revisao esperada, carga_kg, repeticoes e feito. A repetição do mesmo comando pelo mesmo autor não grava de novo e retorna o estado atual. |

Carga em JSON é uma string decimal com ponto e até duas casas ou null.
Zero é válido. Repetições são um inteiro entre 1 e 10000 ou null. A tela
converte a vírgula decimal sem arredondamento. O estado feito é booleano
e independe do preenchimento da carga e das repetições.

A API exige sessão em todas as rotas e origem/CSRF para escritas. Retorna
401 para falta de sessão, 403 para falta de permissão, 404 para contexto
ou item inexistente, 409 para revisão divergente ou colisão de solicitação
e 422 para DTO inválido. O reenvio de uma sessão já criada continua
permitido após expurgo, sujeito à autorização vigente. O histórico abre
cada sessão pelo ID, inclusive se a prescrição foi expurgada.

Para consultar o histórico no cliente, use Meus treinos. No instrutor,
abra a revisão de uma versão do cliente designado. Os registros ficam em
Sessões de treino, após a prescrição, com ações para reabrir, marcar e
desmarcar. Os formulários de sessão não fazem parte da exportação ou do chat.

O MOD-04 valida a designação pelo contrato de MOD-02 na própria transação.
A correção acrescenta uma revisão e envia o evento ao MOD-12, que conserva
autor e data. O ID comum da revisão e do evento liga os dados anteriores
à autoria sem replicar cargas e repetições nos registros técnicos.
