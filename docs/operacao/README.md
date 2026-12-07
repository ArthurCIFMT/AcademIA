# Manual de operação

Este manual mostra como entrar e usar o AcademIA. Se alguém já instalou
o site, abra o endereço que essa pessoa informou. Se você instalou o sistema
no seu PC, dê dois cliques em **Iniciar AcademIA.cmd** e aguarde o navegador.
[Instalação guiada](../instalacao/instalacao-compose.md#instalação-guiada-no-windows) ·
[Apresentação do AcademIA](../../README.md)

Vá direto para seu perfil. [Cliente](#cliente) · [Instrutor](#instrutor) ·
[Atendente](#atendente) · [Administrador](#administrador)

## Primeiro acesso

Quem já tem senha pode clicar em **Entrar** e usar o e-mail da conta.
A ativação de uma conta nova segue os passos abaixo.

1. Peça ao atendimento ou à administração para cadastrar sua conta. O
   responsável pela instalação informa o e-mail e escolhe a senha do
   primeiro administrador.
   [Primeiro administrador](../instalacao/primeiro-administrador.md)
2. Localize o convite na caixa de e-mails de teste, chamada **Mailpit**.
   As mensagens ficam nessa caixa mesmo que a conta use Gmail ou Outlook.
   No modo nativo, use **Abrir e-mails de teste** no painel. Para Docker,
   veja como abrir a [caixa de e-mails](../instalacao/instalacao-compose.md#abrir-caixa-de-e-mail-e-provisionar-biometria).
3. Abra o link do convite, escolha sua senha e entre no site. Se precisar
   recuperar a senha, solicite um novo link na tela de login e consulte a
   mesma caixa.

Em **Meu perfil**, você pode consultar seus dados, adicionar ou alterar
seu endereço e trocar sua foto pessoal. O atendimento cadastra a foto
usada para a entrada pela catraca.

## Cliente

- Em **Meus dados de treino**, informe seus dados físicos, objetivos e saúde.
  O sistema calcula a idade pelo cadastro. Salve o rascunho ou conclua o
  formulário para disponibilizar a versão confirmada à geração assistida.
- Em **Assistente → Tirar dúvida**, envie uma pergunta sobre atividade e
  exercícios. A resposta em português aponta as evidências usadas ou informa
  quando a base deixa a pergunta sem suporte.
- Em **Assistente → Gerar ficha**, use o onboarding concluído. A triagem bloqueia
  os casos graves previstos. Na geração inicial, respostas “Não sei” com os
  demais critérios atendidos podem gerar uma ficha com aviso de incerteza.
  Catálogo e equipamentos disponíveis limitam os exercícios sugeridos.
- Abra **Meus treinos** para ver a ficha publicada e suas versões disponíveis.
  A ficha fica visível desde a publicação, inclusive com parecer pendente.
  Inicie uma sessão do dia escolhido, informe carga e repetições realizadas e
  marque os exercícios feitos. Reveja os registros em **Histórico de sessões**.
- **Equipamentos disponíveis**, **Agenda de aulas**, **Lotação atual**,
  **Minha frequência** e **Minhas cobranças** reúnem as consultas da academia
  e do próprio cliente. As cobranças e os recibos são registros acadêmicos.

## Instrutor

- Use **Meus clientes** para abrir o contexto autorizado e editar e publicar
  uma ficha manual. A criação manual segue disponível sem provedor de IA.
- Use **Revisões pendentes** para avaliar fichas publicadas, registrar parecer
  e indicar o motivo de uma rejeição. O cliente consulta o parecer e a última
  ficha rejeitada conforme as [regras de versões](../specs/treinos.md).
- Consulte as sessões realizadas do cliente designado. **Transferir cliente**
  altera o responsável em uma operação auditada. Há um instrutor responsável
  por vez e a designação inicial ocorre automaticamente se houver instrutor ativo.

## Atendente

1. Em **Clientes e convites**, cadastre o cliente. Para preparar seu acesso
   físico, abra **Matrícula e acesso**.
2. Selecione ou capture a foto facial no mesmo campo, confira a prévia e
   pressione **Cadastrar foto**. Aguarde a confirmação do CompreFace.
3. Selecione um plano ativo. Registre ou renove a matrícula com a referência
   confirmada. Consulte vigência, próximo ciclo e histórico no mesmo fluxo.
   **Registrar pagamento do plano** registra um valor simulado e gera um
   recibo separado. A matrícula pode ser registrada sem confirmar pagamento.
4. Em **Biometria catraca**, selecione a imagem para reconhecimento e use
   **Registrar entrada**. A passagem autorizada fica vinculada ao cliente
   reconhecido. A matrícula precisa estar vigente. Valem o limite diário e
   o intervalo de 12 horas para o mesmo cliente.
5. Use **Registrar saída** para reduzir a lotação em uma pessoa. A saída é
   anônima e é recusada se a lotação estiver em zero. A frequência individual
   conta entradas confirmadas.

O [fluxo de acesso](../specs/acesso.md) descreve o atendimento manual quando
o reconhecimento falha e as condições de auditoria. O
[roteiro de demonstração](../demonstracao/roteiro-final.md) indica como preparar
as duas imagens sintéticas da mesma identidade para o ensaio.

## Administrador

- Use **Gerenciar clientes**, **Gerenciar funcionários** e **Designações** para
  manter as contas e acompanhar responsabilidades.
- Use **Gerenciar equipamentos**, **Catálogo de exercícios**, **Gerenciar aulas**
  e **Gerenciar planos**. A disponibilidade do catálogo afeta novas fichas.
- No **Painel**, consulte clientes, funcionários, lotação, frequência e
  finanças. A tela de frequência consolida as últimas quatro semanas civis e
  detalha por hora os últimos sete dias. Em finanças, **Cobranças lançadas**
  totaliza valores registrados a receber e **Pagamentos recebidos** totaliza
  os valores já registrados como pagos. Veja os
  [períodos e indicadores](../arquitetura/painel-administrativo.md).

## Se um serviço estiver indisponível

| Sintoma | Conferência |
|---|---|
| Convite ausente | Abra a caixa do mesmo ambiente e confira o cadastro do destinatário. Solicite novo link se o anterior expirou. |
| Assistente sem suporte para uma pergunta | Consulte as evidências apresentadas e reformule com o nome do exercício ou tema. A [base semântica](../instalacao/preparar-rag-local.md) tem cobertura delimitada. |
| IA em cota ou indisponível | Consulte o estado salvo da solicitação. A equipe técnica pode conferir a [configuração do provedor e da reserva](../requisitos/configuracao-ia-rag.md#gestão-de-cota-e-reserva-por-etapa). O instrutor pode publicar uma ficha manual. |
| Referência facial sem confirmação | Confira a prévia e o estado do CompreFace antes de reenviar. Consulte a [preparação nativa](../arquitetura/preparacao-gate-08.md) ou a [manutenção Compose](../instalacao/instalacao-compose.md#abrir-caixa-de-e-mail-e-provisionar-biometria). |
| Site fechado ou porta ocupada | Consulte os [registros e diagnósticos do iniciador](../instalacao/iniciar-com-dois-cliques.md#se-não-abrir) ou a seção de abertura do [guia Compose](../instalacao/instalacao-compose.md#configurar-e-iniciar). |

A curadoria e a indexação do RAG são tarefas técnicas. Para a demonstração,
use pessoas fictícias e fotos sintéticas. Guarde fora do Git credenciais,
registros locais e capturas com dados privados.
