# Execuções de treino e histórico de sessões

Estado: especificação aceita pelo pedido do responsável em 06/12/2026.
A implementação aguarda [TRN-05](../prompts/04-treinos/TRN-05.md).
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
  Ausência de valor permanece explícita. A proposta técnica define os
  DTOs versionados em JSON e a identidade estável na implementação.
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

O MER entregue e o esquema físico atuais preservam o recorte anterior.
TRN-05 define e testa a nova migration, o modelo lógico derivado e os
contratos específicos de sessão no mesmo diff de implementação.
