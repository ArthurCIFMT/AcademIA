# TRN-05 — Registrar exercícios realizados e consultar histórico

## Metadados

- Fase: Evolução funcional após UX-10, antes da instalação portátil.
- Estado de execução inicial: BLOQUEADO até concluir dependências.
- Dependências: TRN-04, PES-03, UX-10.
- Requisitos: RF-16, RF-17, RF-34, RF-35, RF-39; RN-04, RN-05, RN-18, RN-27, RN-32, RN-33, RN-38; RNF-04, RNF-06, RNF-07, RNF-14, RNF-20.
- Módulos: MOD-02, MOD-04, MOD-12.

## Tarefa e referências

Permitir ao cliente e ao instrutor designado registrar a carga efetiva, as
repetições realizadas e quais exercícios foram feitos em uma sessão.
Funciona a partir de ficha publicada, manual ou por IA. A ficha fornece
a prescrição. A sessão guarda os valores realizados, com histórico próprio.

Leia [AGENTS.md](../../../AGENTS.md), [SPEC](../../../SPEC.md), o
[contexto](../00-contexto-de-execucao.md), o [contrato](../00-contrato-operacional.md),
[RF-39](../../requisitos/requisitos-funcionais.md#rf-39--registrar-exercícios-realizados-e-consultar-histórico),
o [fluxo previsto](../../arquitetura/execucoes-de-treino.md),
[consulta da ficha](../../arquitetura/ficha-do-cliente.md),
[publicação e retenção](../../arquitetura/publicacao-e-parecer.md) e
[designação de instrutor](../../arquitetura/designacoes.md).

## Escopo e restrições

- Implementar em `backend/app/modules/training/` e nos pontos mínimos de
  composição dos contratos existentes de designação e auditoria. MOD-04
  mantém a propriedade. Consultar MOD-02 pela fronteira de autorização e
  usar a trilha do MOD-12, sem ler os repositórios de outros módulos.
- Alterar `frontend/src/features/my-training/`,
  `frontend/src/features/training-review/`, componentes das sessões e os pontos
  mínimos de navegação/DTO para acesso pela ficha existente. Incluir testes
  e documentação afetados.
- Persistência nova exige migration incremental e atualização do
  [modelo lógico derivado](../../arquitetura/modelo-de-dados/modelo-logico.dbml)
  e do dicionário aplicável. Preservar o MER original e migrations aplicadas.
- Preservar a prescrição publicada, o parecer, o histórico de versões e os
  contratos de treino/IA. Sem novas análises de saúde, geração ou adaptação
  automática, timers, registro por série ou alterações em financeiro/acesso.

## Entregáveis e critérios de aceite

1. Na ficha publicada, o cliente ou o instrutor designado escolhe o dia e
   inicia ou reabre uma sessão identificada. Cada item tem **Carga usada
   (kg)**, **Total de repetições realizadas** e a ação **Marcar como feito**,
   com opção de desfazer. Prescrição e execução são distinguíveis na tela.
   Exibir salvamento, estado vazio, falha e conflito em português.
2. Uma sessão registra uma carga e um total de repetições por item. Permitir
   valores ausentes e registrar carga zero quando não há carga externa.
   Validar no servidor decimal finito não negativo até 999999,99 kg e
   total inteiro de 1 a 10000 quando informado. Valores inválidos recebem
   erro previsível sem alterar o registro válido. Na UI, permitir separador
   local e converter com precisão para o DTO JSON.
3. Conferir sessão, titularidade, designação vigente, versão, dia e item
   diretamente na API. O mesmo exercício em dias ou posições diferentes
   tem registros separados. Tratar repetição da requisição de criação e
   alterações simultâneas com idempotência, controle de revisão e auditoria
   de ator, data e correção. Ficha manual e de IA seguem o mesmo contrato,
   inclusive com parecer pendente. A marcação do item é independente do parecer.
4. Histórico de sessões por data, dia e versão usada mostra exercícios,
   valores realizados e feitos. Repetições do mesmo dia em sessões
   diferentes preservam sua identidade e seus valores. A autorização
   é aplicada também ao histórico e à sua leitura direta por ID.
5. Publicar nova ficha, atingir 15 versões, inativar exercício ou substituir
   rejeitada preserva execuções existentes e sua auditoria. Registrar apenas
   o snapshot mínimo necessário. Expurgo continua removendo o conteúdo
   prescritivo das vias de consulta, exportação e chat vigentes.

## Testes e registro

- Em `backend/`, rodar BE e INT/APIs afetadas com PostgreSQL de teste,
  migrations de ida/volta, testes de publicação, concorrência/replay,
  autorização e snapshots após expurgo. Cobrir zero de carga, ausência,
  negativos, decimais em repetições e valores acima dos limites.
- Em `frontend/`, rodar `npm test -- --maxWorkers=1`, lint, typecheck e build.
  Exercitar no Edge móvel a edição do próprio treino, alteração pelo
  instrutor designado, recarga, marcação/desmarcação, histórico e
  tentativa de acesso por instrutor desligado. Usar fichas sintéticas com
  origens MANUAL e IA pelo fluxo real do backend. O ensaio de armazenamento
  e interface dispensa novas chamadas a LLM.
- Resolver comandos no [registro](../../testes/comandos.md). Validar DOC,
  SPEC e diff, registrar cenário de falha e reteste. Manter iniciador
  local compatível e informar o próximo cartão em até oito linhas.
  Commit coeso com TRN-05 conforme GATE-05.
