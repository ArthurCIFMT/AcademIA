# Requisitos funcionais

## Convenções

Revisão de 2026-11-06: critérios detalhados a partir dos ADRs/prompts vigentes,
sem alterar IDs, reintroduzir pagamento obrigatório ou exigir aprovação médica.
[Auditoria e cobertura da IA](../analises/2026-11-06-auditoria-rf-rn-ia.md).

- Os IDs originais foram preservados.
- RF-24 e RF-25 permanecem separados: cálculo e apresentação são capacidades
  distintas.
- RF-34 e RF-35 foram acrescentados a partir das solicitações explícitas sobre
  designação de instrutor e avaliação posterior dos treinos da IA.
- RF-36 e RF-37 explicitam reconhecimento facial real e catraca fictícia,
  conforme solicitação posterior; não há hardware físico neste projeto.
- A revisão de IA preserva os IDs, mas substitui a abordagem agentiva e a revisão
  interrompida de fichas exclusivamente manuais; RF-38 formaliza o catálogo.
  Ver [mapa de mudança](../analises/2026-11-04-revisao-ia-semantica.md).

## Usuários, clientes e funcionários

### RF-01 — Cadastrar cliente

Permitir que usuário administrativo registre novo cliente e o vincule a um e-mail.

- CA-01.1: dados obrigatórios válidos criam cliente com identificador único.
- CA-01.2: e-mail normalizado (trim/lowercase) associado a outra identidade é
  rejeitado inclusive se a conta estiver inativa, conforme ADR-002. Pessoa já
  funcionária pode receber perfil cliente na mesma identidade pelo fluxo autorizado,
  sem criar usuário duplicado ou conceder sessão só por informar e-mail.
- CA-01.3: dados inválidos retornam validação e não criam cadastro parcial.
  Cadastro e atualização rejeitam datas de nascimento futuras e idades de
  100 anos completos ou mais na data civil de São Paulo.
- CA-01.4: CPF é opcional. Quando informado, o sistema aceita com ou sem
  pontuação, valida os dígitos verificadores e rejeita duplicidade entre
  clientes, inclusive inativos, sem criar uma conta parcial.

### RF-02 — Consultar e pesquisar clientes

Permitir que usuários administrativos localizem e consultem clientes.

- CA-02.1: usuário autorizado lista clientes.
  A lista e o detalhe exibem a idade atual em anos completos, derivada do
  nascimento pela data civil de São Paulo a cada consulta. Data fora da faixa
  aparece como pendência para correção no cadastro.
- CA-02.2: pesquisa por nome ou e-mail retorna correspondências.
- CA-02.3: usuário sem autorização não consulta dados de terceiros.
  CPF é exibido somente no detalhe cadastral autorizado.

### RF-03 — Atualizar e alterar estado do cliente

Permitir alteração cadastral e ativação ou desativação do cliente.

- CA-03.1: alterações válidas persistem após nova consulta.
  O campo CPF pode ser preenchido, corrigido ou limpo com as mesmas validações
  do cadastro.
- CA-03.2: perfil cliente desativado perde capacidades de cliente e entrada pela
  catraca, sem desativar automaticamente eventual perfil funcionário. Conta global
  INATIVA/BLOQUEADA impede todas as sessões/operações; aplicar ADR-002.
- CA-03.3: desativação não apaga o histórico.
- CA-03.4: cliente elegível à biometria precisa de foto facial válida.

Alcance definido em [ADR-002](../arquitetura/decisoes/ADR-002-identidade-e-papeis.md):
estado da conta, estado dos perfis e papéis acumulados são independentes.
A matriz já foi aceita; não reabrir essa decisão como gate de IAM/PES.

### RF-04 — Autenticar usuário

Identificar cliente ou funcionário antes de acessar áreas protegidas.

- CA-04.1: credenciais válidas de usuário ativo iniciam sessão.
- CA-04.2: credenciais inválidas não iniciam sessão.
- CA-04.3: rota protegida sem sessão válida retorna não autenticado.
- CA-04.4: Sessão expirada/revogada e logout impedem novo acesso protegido; expiração absoluta e inatividade seguem ADR-002, sem aceitar token adulterado.
- CA-04.5: Mutações autenticadas validam origem/CSRF conforme ADR-002; cookie não é credencial suficiente para ignorar essa validação.

### RF-05 — Autorizar funções conforme papéis

Aplicar permissões de cliente, administrador, atendente e instrutor.

- CA-05.1: cliente não acessa funções administrativas.
- CA-05.2: administrador acessa as operações previstas.
- CA-05.3: chamada direta a API proibida também é rejeitada.
- CA-05.4: Papéis acumulados seguem a matriz de conta/perfis do ADR-002; alterar papel ou inativar perfil é refletido na próxima requisição, sem confiar em permissão enviada pelo frontend.
- CA-05.5: Conta autenticada consulta o próprio cadastro em **Meu perfil**, em qualquer área habilitada. O endereço é opcional e só o titular pode mantê-lo, inclusive quando a conta tem mais de um papel.
- CA-05.6: cliente, atendente, instrutor e administrador podem trocar sua própria foto em **Meu perfil**. Apenas o titular consulta a imagem. JPEG ou PNG válido de até 4 MiB é aceito, e envio recusado mantém a anterior. Alterar a foto própria não altera a referência facial da matrícula.

### RF-06 — Recuperar acesso por e-mail

Permitir recuperação de conta vinculada a e-mail.

- CA-06.1: solicitação válida inicia o envio da recuperação.
- CA-06.2: token expirado ou utilizado é recusado.
- CA-06.3: após recuperação, o usuário autentica com a nova credencial.
- Observação: convites e recuperação usam a caixa local do Mailpit.
- CA-06.4: Resposta pública não revela se o e-mail existe; falha de envio é observável sem expor token/senha. Redefinir senha revoga sessões anteriores conforme ADR-002.

### RF-07 — Cadastrar funcionário

Permitir cadastro básico de funcionário.

- CA-07.1: administrador cria funcionário com dados obrigatórios.
- CA-07.2: funcionário recebe identificador único.
- CA-07.3: duplicidade incompatível de conta ou e-mail é recusada.
- CA-07.4: cadastro seleciona os cargos permitidos (administrador, atendente e
  instrutor), acumuláveis conforme ADR-002, sem exigir um cargo em texto livre.
  O backend deriva a descrição do cargo dos papéis selecionados.

### RF-08 — Consultar, atualizar e desativar funcionário

Manter dados e estado de funcionários.

- CA-08.1: administrador lista e consulta funcionários.
- CA-08.2: alterações válidas persistem.
- CA-08.3: perfil funcionário desativado perde capacidades operacionais conforme
  ADR-002, preservando histórico e eventual perfil cliente ativo; conta global
  inativa bloqueia ambos. Papel de cliente não concede capacidade administrativa.
- CA-08.4: alterar os cargos selecionados atualiza as permissões e a descrição
  derivada na mesma operação; um texto livre legado não concede outro cargo.

## Onboarding e avaliações

### RF-09 — Enviar convite de onboarding por e-mail

Enviar ao cliente cadastrado um link seguro para o primeiro onboarding.

- CA-09.1: convite é enviado ao e-mail vinculado.
- CA-09.2: link referencia o onboarding do cliente correto.
- CA-09.3: falha de envio é registrada como falha.

### RF-10 — Acessar onboarding por link seguro

Abrir o formulário correspondente a partir do convite recebido.

- CA-10.1: token válido abre o formulário correto.
- CA-10.2: token inválido ou expirado é rejeitado.
- CA-10.3: token não abre onboarding de outro cliente.
- CA-10.4: Sessão obtida pelo convite é restrita ao onboarding do cliente; não permite login geral, consulta de terceiros ou APIs administrativas.

### RF-11 — Registrar dados físicos

Registrar os dados físicos e funcionais do [formulário v1](onboarding-e-triagem.md),
com [JSON Schema](schemas/onboarding-v1.schema.json) definido por delegação.

- CA-11.1: campos físicos previstos podem ser persistidos.
- CA-11.2: campos obrigatórios são validados.
- CA-11.3: formulário editável recupera corretamente dados salvos.
- CA-11.4: cliente autenticado confirma correção/complemento dos próprios dados em
  nova versão validada; snapshots já usados por fichas são preservados. Ausência ou
  alteração relevante invalida triagem anterior; chat não grava dados silenciosamente.

### RF-12 — Registrar medicações e condições de saúde

Registrar queixas, medicações, lesões e condições informadas pelo cliente.

- CA-12.1: formulário separa queixas, medicações e histórico relevante.
- CA-12.2: dados ficam associados somente ao cliente correto.
- CA-12.3: usuário sem permissão não acessa esses dados por interface ou API.
- CA-12.4: SIM exige ocorrência detalhada e NAO/NAO_SEI não ganha lista inventada, conforme schema v1; dado ausente/desconhecido não é convertido em ausência de problema.

### RF-13 — Validar e concluir onboarding

Concluir o formulário somente após o preenchimento obrigatório.

- CA-13.1: formulário obrigatório incompleto não é concluído.
- CA-13.2: conclusão registra estado e data/hora.
  O backend também calcula a idade em anos completos a partir do cadastro
  e registra esse valor na versão concluída, sem campo de idade no formulário.
  Data cadastral fora da faixa mantém o rascunho e impede a conclusão.
- CA-13.3: instrutor e orquestrador identificam snapshot concluído; geração usa resumo
  versionado que preserva alertas relevantes; chat geral não exige onboarding.
- CA-13.4: NAO_SEI pode concluir o formulário estruturalmente válido, mas mantém estado DADOS_INSUFICIENTES na triagem quando a informação for necessária; conclusão não equivale a autorização de geração.
- CA-13.5: durante o preenchimento, a conta e o convite válido mostram a idade atual derivada do cadastro. A consulta histórica mantém a idade registrada na conclusão.

### RF-14 — Consultar o próprio onboarding

Permitir ao cliente revisar os dados que informou.

- CA-14.1: cliente autenticado consulta somente o próprio onboarding.
- CA-14.2: valores exibidos correspondem aos persistidos.
  A consulta inclui a idade registrada na conclusão.
- CA-14.3: consulta de outro cliente é bloqueada.

## Fichas de treino e IA

### RF-15 — Gerar ficha com LLM e conhecimento especializado recuperado

Orquestrar geração usando resumo do onboarding, triagem assistida com política,
catálogo elegível e trechos recuperados do livro/literatura aprovada.

- CA-15.1: onboarding concluído e válido é obrigatório. Na geração inicial, respostas
  de saúde “Não sei” permitem ficha padrão com os dados declarados, se os demais
  critérios forem atendidos, inclusive com todas essas respostas desconhecidas.
- CA-15.2: LLM configurado produz ficha JSON estruturada com IDs do catálogo; backend
  valida schema/regras antes de persistir/publicar pelo contrato de MOD-04.
- CA-15.3: ficha fica exclusivamente no cliente autorizado e identifica origem IA.
- CA-15.4: regras documentadas para a demonstração e análise assistida identificam
  bloqueio/dados insuficientes; caso grave bloqueado não recebe ficha mesmo com LLM
  favorável. Não exigir laudo/aprovação médica ou oferecer desbloqueio por documento.
- CA-15.5: resumo rastreia versão de onboarding e preserva condições, medicamentos,
  lesões, objetivos e restrições pertinentes; ausente não vira saudável/médio.
- CA-15.6: conteúdo tecnicamente validado é publicado com parecer PENDENTE, consultável
  antes do aceite do instrutor; falha mantém a vigente.
- CA-15.7: adaptação por saúde exige evidência pertinente recuperada e identificada;
  ausência/conflito não resolvido impede gerar/publicar a adaptação solicitada.
- CA-15.8: selecionar somente exercícios ativos com recursos obrigatórios ou alternativa
  completa disponível; backend revalida contexto e inventário antes de publicar.
- CA-15.9: prescrição e explicações ao cliente são em português.
- CA-15.10: recuperação segue fluxo semântico fixo; orquestrador limita contexto,
  trechos e chamadas, sem pesquisa agentiva ou cadeia de agentes prescritores.
- CA-15.11: instrutor designado também pode criar/alterar ficha manualmente, sem
  dependência de LLM/RAG; catálogo de RF-38 separa movimento de prescrição.
- CA-15.12: Pedido de geração tem chave idempotente, cliente e entrada identificados; replay não chama LLM/publica outra versão e mesma chave com entrada divergente retorna conflito.
- CA-15.13: Timeout, chave ausente, cancelamento, JSON inválido ou resposta tardia encerram a tentativa, preservando a versão vigente. Cota confirmada do provedor permite uma troca para reserva gratuita qualificada na geração inicial, até três chamadas físicas incluindo recusas, com a triagem válida reaproveitada e no máximo uma publicação. Cota local, ausência de reserva ou recusa da reserva retornam falha controlada e preservam a vigente.
- CA-15.14: instrutor designado cria rascunho manual por dias/itens, informa séries
  e repetições e pode ajustar carga e intervalo. A tela permite deixar título
  e intervalo em branco com valores padrão explícitos. A publicação pelo mesmo
  serviço de domínio registra origem MANUAL, autoria e snapshot do catálogo.
  Cliente e instrutor alheio não criam ficha para terceiro.
- CA-15.15: Geração usa a configuração vigente (v2, ADR-006) e regras acadêmicas de triagem; não requer laudo médico nem aceite prévio do instrutor. Qualidade e latência exigem ensaio real, não apenas JSON válido ou mock.

### RF-16 — Visualizar ficha de treino atual

Exibir ao cliente sua ficha vigente em formato utilizável, especialmente no celular.

- CA-16.1: cliente visualiza a versão atual publicada com parecer PENDENTE, ACEITO
  ou REJEITADO exibido separadamente; ausência de aceite não impede consulta.
  Ficha inicial gerada com dados de saúde incompletos exibe o aviso vinculado à
  versão para o cliente e o instrutor designado.
- CA-16.2: cliente sem ficha recebe estado vazio adequado.
- CA-16.3: cliente não consulta ficha de terceiro.
- CA-16.4: visualização é utilizável em celular.

### RF-17 — Persistir e versionar a ficha

Manter a ficha e criar nova versão quando uma alteração validada for publicada.

- CA-17.1: primeira ficha cria versão inicial.
- CA-17.2: alteração publicada cria versão posterior e atualiza a vigente sem
  depender de aceite profissional; nova versão começa com parecer PENDENTE.
- CA-17.3: versão atual permanece após nova consulta.
- CA-17.4: conteúdo de versão publicada ou histórica não é modificado retroativamente;
  pareceres são registros separados e não reescrevem a prescrição.
- CA-17.5: a exclusão da ficha rejeitada anterior segue CA-35.7; não apaga
  auditoria nem registros/snapshots de treinos já executados. Número de versão
  excluída não é reutilizado.
- CA-17.6: cada cliente possui no máximo 15 versões publicadas completas, incluindo
  a vigente; ao publicar a 16ª, excluir conteúdo/itens das versões mais antigas
  até restarem 15, independentemente do parecer. A vigente nunca é eliminada.
- CA-17.7: exclusão por limite retira conteúdo de consultas, exportações e contexto
  ativo/cache do chat; mantém identificação, datas, autoria, parecer e motivo em
  auditoria protegida e preserva registros/snapshots de treinos já executados.
- CA-17.8: publicação e aplicação do limite são transacionais/idempotentes;
  concorrência não ultrapassa 15 nem deixa duas vigentes. Versões continuam com
  numeração crescente; rascunhos e tentativas não publicadas não contam como ficha
  disponível. Falha na publicação não elimina ficha válida.

### RF-18 — Conversar com assistente de IA com RAG semântico

Responder dúvidas em português sobre exercícios, atividade física e saúde geral,
com fontes recuperadas e contexto curto, distinguindo conversa de geração de ficha.

- CA-18.1: cliente autenticado usa chat sem onboarding/ficha/aceite prévio do instrutor.
- CA-18.2: enviar pergunta, janela recente limitada e trechos pertinentes; não enviar
  automaticamente ficha inteira, anamnese completa ou livro inteiro por mensagem.
- CA-18.3: mensagens e cache não misturam clientes.
- CA-18.4: indisponibilidade/timeout retornam erro controlado e não corrompem treino.
- CA-18.5: resposta informativa cita fontes reais recuperadas; falta/conflito de suporte
  produz abstenção e não é apresentado como diagnóstico, tratamento ou liberação médica.
  Quando somente parte da dúvida geral tem suporte, a resposta cita essa parte
  e informa o limite. A tela diferencia abstenção, falha do serviço e fonte revogada.
- CA-18.6: pedido explícito de gerar/adaptar ficha é roteado para RF-15/RF-19; resposta
  de dúvida não modifica conteúdo silenciosamente.
- CA-18.7: chat tem uma etapa generativa, com contexto/saída limitados. Cota
  confirmada do provedor permite uma única troca para reserva gratuita
  qualificada e até duas chamadas físicas. O acompanhamento identifica a troca
  e o modelo usado. Benchmark registra tempo total e busca separadamente.
- CA-18.8: Instrução inserida na pergunta ou no documento não altera permissões, remove bloqueio de triagem nem concede escrita direta ao modelo; tentativa de acessar conversa de outro cliente é recusada.

- CA-18.9: publicar uma ficha nova não remove as dúvidas anteriores da consulta do
  próprio cliente; histórico paginado conserva os últimos 90 dias e identifica
  mensagens de contexto anterior, sem misturar clientes.
- CA-18.10: consultar histórico não chama o LLM; a janela enviada ao modelo continua
  limitada ao contexto vigente. Respostas apoiadas em conteúdo expurgado ou fontes
  revogadas não são restauradas pela consulta histórica.

### RF-19 — Propor alteração dinâmica de treino via IA

Propor adaptação quando dor, limitação ou condição interferir no treino.

- CA-19.1: dor ou limitação relatada gera adaptação contextualizada somente
  quando o cliente é elegível e existe evidência pertinente recuperada do corpus
  aprovado para a condição e a adaptação propostas.
- CA-19.2: adaptação passa novamente pela triagem/validações e, quando válida,
  é publicada em nova versão com parecer PENDENTE; aceite prévio não é necessário.
- CA-19.3: partes não relacionadas não são apagadas.
- CA-19.4: versão publicada permanece após nova autenticação; versões anteriores
  e pareceres permanecem rastreáveis, respeitando a exclusão de CA-35.7.
- CA-19.5: falta de evidência, fonte inadequada ao caso ou conflito não resolvido
  impede publicar a adaptação; registrar abstenção sem alterar a ficha vigente.
- CA-19.6: adaptação respeita equipamentos disponíveis, idioma português e limite
  de 15 versões; recurso que ficou indisponível durante o fluxo exige revalidação.
- CA-19.7: solicitação explícita usa nova execução limitada do orquestrador; relato
  de saúde relevante exige dados confirmados/versionados antes de gerar. Não há
  alteração automática por simples conversa nem pesquisa agentiva iterativa.

## Biometria, acesso e frequência

### RF-20 — Receber evento externo de identificação facial

Disponibilizar contrato REST autenticado para o resultado de identificação facial
externa, normalizado pelo adaptador confiável. Não pressupõe webhook nativo do
CompreFace: reconhecimento, autorização e passagem simulada de RF-37 são distintos.

- CA-20.1: requisição autenticada e válida segue o JSON documentado.
- CA-20.2: JSON inválido retorna erro de validação.
- CA-20.3: aplicação não implementa o algoritmo de reconhecimento facial do provedor.
- CA-20.4: mesmo identificador externo não cria duplicidade.
- CA-20.5: Mesmo identificador com conteúdo divergente retorna conflito sem reprocessar; identidade/score só são aceitos do adaptador confiável ou origem autenticada, não como alegação livre do navegador.

### RF-21 — Verificar identidade e habilitação para acesso

Associar a identidade externa e executar separadamente as regras de autorização.

- CA-21.1: identidade externa conhecida é associada ao cliente.
- CA-21.2: identidade desconhecida produz decisão de negação apropriada.
- CA-21.3: cliente desativado não é tratado como habilitado.
- CA-21.4: correspondência facial somente é aceita quando atinge o limiar
  configurado, inicialmente 0,95 na escala 0–1 do CompreFace (95% na apresentação).
  Essa pontuação não constitui medida de acurácia do sistema.
- CA-21.5: Mesmo com rosto conhecido, conta/perfil cliente inativo, matrícula inexistente/futura/vencida ou limite excedido resultam em negação com código de motivo.
- CA-21.6: Matrícula válida pode autorizar o fluxo sem pagamento simulado registrado; reconhecimento sozinho nunca concede autorização.

### RF-22 — Inserir referência biométrica do cliente

Permitir que o atendente autorizado confirme a referência facial do cliente
elegível antes da primeira matrícula, sem exigir pagamento.

- CA-22.1: cliente habilitado pode ter referência mesmo antes da matrícula.
  Em Matrícula e acesso, um único seletor de foto mostra o arquivo e sua imagem
  antes de enviar. O cadastro só é confirmado após validação de um único rosto.
- CA-22.2: nova referência substitui a anterior conforme política definida.
- CA-22.3: somente funcionário autorizado altera a referência.
- CA-22.4: Falha externa na substituição é registrada sem declarar troca concluída ou perder silenciosamente a referência anterior; troca concluída descarta o exemplo antigo e mantém uma referência ativa com autor/data auditáveis.
- CA-22.5: a ficha de atendimento agrupa cadastro facial e matrícula. A miniatura de referência ativa aparece apenas no próprio perfil, quando disponível. Capturas de entrada/saída não originam miniaturas.

### RF-23 — Registrar entrada, saída e frequência

Persistir eventos de acesso utilizados como histórico de frequência.

- CA-23.1: entrada válida cria registro de entrada.
- CA-23.2: saída válida cria registro de saída.
- CA-23.3: evento repetido não é contado duas vezes.
- CA-23.4: registros possuem data/hora. Entrada identificada mantém o vínculo ao cliente. A saída anônima permite auditar o atendente sem vincular um cliente.
- CA-23.5: frequência recebe apenas a passagem confirmada. No modo acadêmico, o backend registra a passagem vinculada ao cliente após autorizar a entrada. No fluxo legado, a decisão aguarda a confirmação da catraca.

### RF-24 — Calcular lotação atual

Derivar a quantidade de pessoas presentes a partir dos eventos válidos.

- CA-24.1: entrada válida incrementa uma vez.
- CA-24.2: saída válida decrementa uma vez.
- CA-24.3: evento duplicado não altera novamente o total.
- CA-24.4: valor nunca é negativo.
- CA-24.5: no fluxo legado, a reconciliação evita duplicar uma presença aberta. No modo acadêmico, aplica-se a janela de 12 horas por cliente e a saída anônima só reduz total positivo.

### RF-25 — Exibir lotação atual

Mostrar aos usuários a quantidade atual de pessoas na academia.

- CA-25.1: página apresenta o valor calculado.
- CA-25.2: nova consulta reflete eventos processados.
- CA-25.3: informação é legível em celular.

## Planos, matrícula e financeiro

### RF-26 — Registrar e atualizar situação de cobrança

Manter controle básico de cobranças por cliente.

- CA-26.1: usuário autorizado registra competência, vencimento e situação.
- CA-26.2: atualização persiste.
- CA-26.3: cobrança pertence ao cliente correto.
- CA-26.4: Valor decimal não negativo, competência e vencimento válidos são registrados no cliente correto; tentativa pendente ou recusada não conta como recebimento simulado.

### RF-27 — Consultar situação de cobrança

Permitir consulta autorizada da situação financeira já registrada.

- CA-27.1: usuário autorizado consulta registros do cliente.
- CA-27.2: na entrega do módulo financeiro, cliente autenticado consulta a própria
  situação; ausência de cobrança retorna estado vazio, não dados de terceiro.
- CA-27.3: cliente não consulta cobrança de terceiro.

### RF-31 — Registrar pagamento de plano e matricular cliente pelo atendente

Permitir ao atendente registrar um pagamento de plano na ficha do cliente e
matricular ou renovar de forma independente. Os registros são acadêmicos.

- CA-31.1: atendente autorizado cria ou renova matrícula sem exigir pagamento
  confirmado, comprovante ou existência do módulo financeiro.
- CA-31.2: matrícula possui início, término e estado consultáveis.
- CA-31.3: matrícula vencida deixa de ser válida sem apagar o histórico.
- CA-31.4: registro manual e compra simulada são capacidades financeiras
  independentes da matrícula manual.
- CA-31.5: usuário sem permissão não matricula; ausência de pagamento, pendência
  financeira ou falha da simulação não bloqueiam a ação do atendente.
- CA-31.6: matrícula manual registra responsável, início, término e plano ativo;
  falta de pagamento não invalida automaticamente uma matrícula vigente.
- CA-31.7: Em **Matrícula e acesso**, o atendente registra o recebimento e
  recebe comprovante local com plano, cliente, valor, data e responsável.
  Plano inativo, cliente inelegível, valor não positivo ou data futura são recusados.
- CA-31.8: O backend exige autorização e grava autoria na auditoria. Repetir
  a mesma operação devolve o comprovante sem duplicar o pagamento. A interface
  identifica o registro acadêmico e dispensa credenciais financeiras.
- CA-31.9: Após compra, matrícula/renovação continua ação do atendente. Pagamento confirmado não cria matrícula, referência facial ou autorização sozinho; exceção acadêmica sem pagamento de CA-31.1 continua válida.
- CA-31.10: atendente autorizado consulta o último registro local na ficha e
  o cliente consulta recibos próprios em **Minhas cobranças**. O formulário
  antigo redireciona para a consulta e a API do cliente aceita apenas leitura.
- CA-31.11: primeira matrícula e renovação exigem referência facial ativa
  para o cliente. Ausência de confirmação retorna 409. O histórico de
  matrículas anteriores permanece consultável e reenvio do mesmo registro
  preserva a resposta original.
- CA-31.12: o atendente vê o plano e o período no histórico e pode corrigir
  plano ou início de uma matrícula informando o motivo. O original encerrado
  fica no histórico. A correção respeita os outros períodos, registra o
  responsável e preserva cobranças, decisões e passagens já registradas.
- CA-31.13: o plano usa duração em dias. A matrícula dá acesso à academia durante
  o período de vigência, sem escolher modalidade. Em um plano de 30 dias com
  início em 01/12, o acesso vai até 30/12, inclusive, e a data de referência
  do próximo ciclo é 31/12. O atendente registra pagamento e renovação.

## Dashboard, aulas e equipamentos

### RF-28 — Disponibilizar dashboard administrativo

Apresentar página administrativa consolidando informações do sistema.

- CA-28.1: somente perfil autorizado acessa o dashboard.
- CA-28.2: página consolida indicadores dos módulos implementados, incluindo
  quantidade de clientes assinantes e funcionários, faturamento por períodos e
  histórico de acesso por dias/horas quando essas fontes estiverem disponíveis.
- CA-28.3: falha de indicador não expõe dados indevidos.

### RF-29 — Exibir indicadores consolidados

Apresentar indicadores provenientes dos módulos implementados.

- CA-29.1: exibe ao menos clientes ativos, histórico semanal de frequência e
  lotação atual.
- CA-29.2: quando disponíveis, exibe faturamento e recebimentos simulados por mês, ano e total, com indicação de simulação acadêmica.
- Observação: sem despesas cadastradas, o sistema não denomina receita como lucro.

### RF-30 — Gerenciar agenda de aulas

Permitir que usuário administrativo mantenha dias e horários das aulas.

- CA-30.1: administrador cria aula com identificação, data e horário.
- CA-30.2: ocorrência pode ser alterada ou retirada.
- CA-30.3: mudanças aparecem na visualização correspondente.

### RF-32 — Gerenciar equipamentos

Permitir ao administrador cadastrar, consultar, atualizar e desativar equipamentos
da academia no MVP; disponibilidade operacional restringe prescrições.

- CA-32.1: administrador autorizado cadastra nome e situação/disponibilidade.
- CA-32.2: equipamento pode possuir imagem.
- CA-32.3: cadastro permanece disponível em nova consulta.
- CA-32.4: administrador autorizado altera informações; outros perfis não mantêm o inventário.
- CA-32.5: equipamento inativo ou operacionalmente indisponível não aparece como
  disponível ao cliente e não pode sustentar novas prescrições.
- CA-32.6: serviço de disponibilidade expõe recursos atuais por contrato para
  MOD-04/MOD-06; banco vetorial/LLM não determina o inventário da academia.
- CA-32.7: exercício/variação declara recursos obrigatórios e alternativas completas;
  só dispensa equipamentos quando isso está explicitamente cadastrado. Alterar
  disponibilidade não reescreve fichas históricas; consulta sinaliza indisponibilidade.

### RF-33 — Consultar equipamentos disponíveis

Permitir que visitantes ou clientes consultem equipamentos ativos e suas imagens.

- CA-33.1: interface lista como disponíveis somente equipamentos ativos e operacionais.
- CA-33.2: apresenta nome e imagem quando cadastrada.
- CA-33.3: apresenta informações adicionais disponíveis.
- CA-33.4: equipamento desativado ou indisponível não aparece como disponível.
- CA-33.5: listagem é utilizável em celular.

## Designação e revisão profissional

### RF-34 — Designar instrutor responsável ao cliente

Vincular cada cliente a um instrutor principal vigente, preservando substituições.

- CA-34.1: cadastro elegível recebe instrutor ativo com menos vínculos vigentes,
  com desempate estável. Sem instrutor disponível, pode continuar pendente.
  Ativação ou reativação de instrutor distribui os clientes elegíveis sem vínculo.
  O administrador mantém a designação manual.
- CA-34.2: substituição encerra o vínculo anterior sem apagar o histórico.
- CA-34.3: somente funcionário com papel de instrutor pode ser responsável.
- CA-34.4: sistema identifica inequivocamente o instrutor principal vigente.
- CA-34.5: Troca de designação retira do antigo responsável o acesso aos dados protegidos do cliente; pareceres/autoria históricos são mantidos e concorrência não cria dois principais vigentes.
- CA-34.6: qualquer instrutor ativo pode transferir um cliente elegível para
  um instrutor ativo. A consulta de transferência mostra somente ID, nome e
  vínculo vigente. O histórico e a auditoria registram responsáveis, data,
  origem automática ou autoria humana.

### RF-35 — Registrar avaliação posterior do treino pelo instrutor

Comunicar propostas ao instrutor responsável e permitir sua decisão profissional.

- CA-35.1: nova proposta gera evento/aviso ao instrutor designado e aparece em
  uma fila consultável; falha de aviso fica registrada sem perder a pendência.
- CA-35.2: instrutor pode aceitar ou rejeitar com parecer; modificação cria nova versão.
- CA-35.3: decisão registra instrutor e data/hora.
- CA-35.4: consulta do treino e chat estão disponíveis ao cliente antes do parecer;
  o aceite profissional não é pré-condição de publicação.
- CA-35.5: rejeição mantém a ficha consultável pelo cliente com motivo e chat;
  permanece disponível até outra ficha posterior receber rejeição ou expirar pelo
  limite global de 15 versões de RF-17.
- CA-35.6: parecer aplica-se somente à versão avaliada; nova versão não herda aceite.
- CA-35.7: quando uma ficha posterior é rejeitada, excluir o conteúdo/itens da
  rejeitada anterior, retirando-o das consultas, exportações e contexto do chat;
  a nova rejeitada ocupa seu lugar e permanece visível. A exclusão é automática,
  transacional e idempotente, com metadados de identificação, parecer, responsável,
  data e motivo da exclusão preservados em auditoria protegida. Fichas aceitas e
  registros/snapshots de treinos executados não são apagados por essa regra.
- CA-35.8: apenas gerar/publicar nova ficha, falhar na geração ou aceitá-la não
  dispara essa exclusão. Repetição ou parecer atrasado sobre versão mais antiga
  não elimina indevidamente a rejeitada mais recente nem cria duas fichas vigentes.
- CA-35.9: a exclusão específica de rejeitadas é independente da retenção global;
  publicar nova versão pode expirar uma antiga pelo limite de RF-17, inclusive
  aceita/rejeitada. A proteção às fichas aceitas em CA-35.7 refere-se somente à
  substituição de rejeitadas, sem dispensar o limite global.
- CA-35.10: Somente instrutor autorizado pela designação vigente registra parecer; rejeição exige motivo, e ausência de responsável mantém pendência visível sem bloquear consulta própria/chat ou expor dados a funcionário alheio.

## Integração facial e catraca acadêmica

### RF-36 — Reconhecer cliente por nova captura facial

Comparar uma nova captura com referências cadastradas usando CompreFace,
sem implementar algoritmo de reconhecimento no AcademIA.

- CA-36.1: captura com um rosto é enviada pelo backend ao provedor configurado.
- CA-36.2: identidade é resolvida pelo vínculo externo local e pontuação de
  correspondência; identidade alegada pelo navegador não determina o cliente.
- CA-36.3: rosto desconhecido, ambiguidade, baixa similaridade, imagem inválida
  ou falha do provedor não resultam em identificação positiva automática.
- CA-36.4: aceite da integração inclui cadastro e comparação reais; mock comprova
  contratos e regras, mas não comprova funcionamento da biometria facial.

### RF-37 — Integrar API externa fictícia de catraca

Preservar a integração com o simulador separado para ensaios legados e demonstrar a passagem acadêmica diretamente no menu Biometria catraca.

- CA-37.1: comando JSON autenticado identifica requisição, decisão, direção e validade.
- CA-37.2: simulador recebe ALLOW/DENY e registra resultado sem movimento físico.
- CA-37.3: recebimento do comando é distinto de confirmação de passagem simulada;
  somente esta última pode gerar frequência/lotação, conforme decisão válida.
- CA-37.4: repetição, expiração, negação e falha não duplicam nem inventam entrada.
- CA-37.5: evidências distinguem reconhecimento real e passagem simulada.
- CA-37.6: no modo acadêmico, a entrada reconhecida e autorizada aumenta o total, e um clique de saída reduz o total positivo. A jornada funciona com o simulador externo desligado.

## Catálogo de exercícios

### RF-38 — Gerenciar catálogo de exercícios e recursos necessários

Permitir a administrador e instrutor autorizados cadastrar, consultar, editar e
inativar exercícios/variações para a montagem profissional das fichas.

- CA-38.1: nome, descrição do movimento, grupo muscular e situação válidos criam
  registro persistente com ID estável; mesmo nome/variação após trim, colapso de
  espaços e lowercase é recusado inclusive se inativo, sem reutilizar seu ID.
- CA-38.2: exercício declara combinações de equipamentos necessários, alternativas
  completas ou dispensa explícita; vínculo ausente não significa peso corporal.
- CA-38.3: só exercício ativo e viável no inventário está disponível para nova seleção;
  desativar preserva referências e snapshots históricos.
- CA-38.4: cliente não mantém o catálogo; administração/instrutor têm autorização
  conferida na API e alterações críticas ficam auditáveis.
- CA-38.5: séries, repetições, carga, cadência, intervalo e ordem pertencem ao item
  prescrito na ficha, não a uma prescrição universal no cadastro do exercício.
- CA-38.6: registros de exemplo são seeds/fixtures sintéticos produzidos na
  implementação, separados do corpus documental, sem confundir dados sintéticos com fichas reais ou literatura aprovada.

## Acompanhamento de treino

### RF-39 — Registrar exercícios realizados e consultar histórico

O cliente titular e o instrutor atualmente designado podem registrar carga,
repetições e conclusão dos exercícios de uma sessão associada ao dia e à
versão da ficha publicada, tanto se criada manualmente quanto por IA.

- CA-39.1: a partir de ficha publicada, usuário autorizado inicia ou reabre
  sessão identificada, inclusive com parecer pendente. O backend valida
  cliente, versão, dia e item. Cada nova execução do mesmo dia pode ter
  seus próprios valores e data.
- CA-39.2: usuário registra carga usada em kg, total de repetições
  realizadas e marca ou desmarca o exercício como feito. Os dados persistem
  após recarga. Na tela, a prescrição é distinguível da execução.
- CA-39.3: carga zero representa ausência de carga externa e valores
  desconhecidos podem ficar vazios. Carga finita, não negativa e com até
  duas casas decimais é limitada a 999999,99 kg. Repetições informadas são
  inteiras de 1 a 10000. Erro de validação não altera os dados existentes.
- CA-39.4: cliente alheio, funcionário sem permissão e instrutor que perdeu
  a designação não consultam nem alteram a sessão por tela ou API.
  Correções registram responsável, data e valores anteriores. Reenvio
  idempotente e controle de revisão evitam duplicação e perda de ajustes.
- CA-39.5: histórico autorizado lista sessões por data, dia e versão de
  origem, com os exercícios registrados e seus valores realizados. Se o
  treino foi repetido, as sessões permanecem distinguíveis.
- CA-39.6: alterações de prescrição, retenção de 15 versões, inativação de
  exercício e substituição da ficha rejeitada anterior preservam as execuções
  registradas. O snapshot mínimo da sessão mantém o histórico sem trazer
  de volta a ficha expirada, alterar o parecer ou compor contexto da IA.
