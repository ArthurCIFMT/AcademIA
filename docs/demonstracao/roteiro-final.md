# Teste manual final do AcademIA

Use contas de demonstração, dados fictícios e fotos sintéticas. Abra sessões
separadas para administrador, atendente, instrutor e cliente. Use endereços
distintos em `example.test` e acompanhe os convites no Mailpit local.
Para uso diário, consulte o [manual por papel](../operacao/README.md).

## Do clone ao primeiro acesso

| Modo | Preparação | Abrir e encerrar |
|---|---|---|
| Windows nativo | Siga a [instalação nativa](../instalacao/instalacao-local.md), com Python 3.12, Node 24, PostgreSQL 17, Mailpit e configuração local. Prepare o [CompreFace dedicado](../arquitetura/preparacao-gate-08.md) em Docker. | Na raiz do projeto, dê dois cliques em `Iniciar AcademIA.cmd`. Abra o endereço indicado no painel e finalize com `Encerrar AcademIA.cmd`. |
| Docker Compose | Abra **Instalar AcademIA.cmd** e siga a [instalação guiada](../instalacao/instalacao-compose.md#instalação-guiada-no-windows). O ambiente foi validado no Docker Desktop para Windows com contêineres Linux/amd64, Engine 29.10.1, Compose v5.8.1 e AVX para o FaceNet. Use arquivo de ambiente e volumes próprios desse modo. | Após o preparo, use [Iniciar AcademIA.cmd e Encerrar AcademIA.cmd](../instalacao/iniciar-com-dois-cliques.md#uso-diário-no-docker-desktop). O navegador abre na porta configurada. |

Na instalação manual, aplique as migrations, crie o [primeiro administrador](../instalacao/primeiro-administrador.md)
e carregue o [catálogo de demonstração](../../database/seeds/README.md).
Prepare os [pesos E5 e o corpus Qdrant](../instalacao/preparar-rag-local.md).
O instalador guiado aplica migrations e cria o administrador. Nele você pode
carregar o catálogo e preparar os pesos com o índice em volumes Compose. A interface de manutenção do Compose
abre o Mailpit e o cadastro de serviços faciais em loopback durante a preparação.
Configure chaves diferentes para detecção e reconhecimento no CompreFace.

Para chat e geração reais, configure uma chave própria de um
[perfil gratuito qualificado](../requisitos/configuracao-ia-rag.md)
no arquivo privado do ambiente. Sem chave, marque a resposta e a geração por
LLM como indisponíveis e continue pela ficha manual. O ensaio externo
[de avaliação das respostas da IA (AI-06)](../prompts/05-ia-rag/AI-06.md) mede qualidade, referências e cota
separadamente. Para a catraca, separe duas imagens sintéticas distintas da
mesma identidade, uma para matrícula e outra para reconhecimento.

## Checklist de demonstração

| Etapa | Ação | Resultado a conferir |
|---|---|---|
| 1. Papéis | No painel administrativo, use **Gerenciar funcionários** para criar um atendente e um instrutor. Cadastre dois clientes fictícios em **Gerenciar clientes** ou **Clientes e convites**. Abra os links de primeiro acesso no Mailpit e defina as senhas. | Cada sessão mostra os menus do seu papel. Confira a designação automática e quem é o instrutor responsável. |
| 2. Onboarding | Como o primeiro cliente, abra **Meus dados de treino**. Preencha altura, peso, experiência e disponibilidade, com respostas sintéticas de saúde. Salve, recarregue e conclua. | A idade vem do cadastro e o rascunho mantém os valores. O cliente consulta o próprio formulário. |
| 3. Catálogo e agenda | Abra **Equipamentos disponíveis** e **Agenda de aulas**. Mostre um equipamento com foto e uma aula cadastrada para um dia futuro. Repita em uma janela estreita. | Fotos e ilustrações carregam, o catálogo lista os equipamentos ativos e a agenda exibe os horários no fuso de São Paulo. |
| 4. Ficha e chat | Com chave qualificada, tente **Assistente → Gerar ficha**. Alternativamente, como instrutor designado, abra o cliente em **Meus clientes**, crie um rascunho com um dia e um exercício disponível e publique. Antes de registrar parecer, abra **Meus treinos** como cliente e pergunte “Como faço a rosca bíceps?” em **Assistente → Tirar dúvida**. | A ficha aparece com parecer pendente. Com o provedor disponível, a resposta sustentada deve citar suas fontes. A indisponibilidade deve aparecer de forma controlada e preservar a ficha publicada. |
| 5. Sessão e histórico | Em **Meus treinos**, inicie uma sessão, informe, por exemplo, 12,50 kg e 8 repetições no cenário fictício e marque o exercício como feito. Recarregue e abra **Histórico de sessões**. Como instrutor designado, consulte a ficha do cliente e abra o histórico. | Carga, repetições e exercício feito persistem nos dois perfis. O cliente e o instrutor autorizado veem a mesma execução. |
| 6. Parecer | O instrutor designado abre a revisão da ficha e registra uma decisão com motivo. O cliente volta a consultar a versão. | Versão, decisão, responsável e data são rastreáveis. A última ficha rejeitada permanece consultável conforme RF-35. |
| 7. Triagem bloqueante | No segundo cliente fictício, conclua o onboarding marcando **Sim** para “Já recebeu alguma orientação para restringir exercícios?”. Solicite a geração no Assistente. | A tela mostra **Geração bloqueada pela triagem**. Nenhuma ficha nova é publicada para esse caso. |
| 8. Matrícula | Na administração, crie um plano ativo com duração e limite diário. No atendimento, abra **Matrícula e acesso** do primeiro cliente, selecione a foto sintética, confira a prévia e clique em **Cadastrar foto**. Selecione o plano e registre a matrícula sem confirmar pagamento. | A referência facial é confirmada para o cliente. O cadastro mostra vigência e próximo ciclo sem cobrança real. |
| 9. Catraca | Em **Biometria catraca**, com lotação inicial zero e sem entrada recente para o cliente, selecione a outra imagem sintética e clique em **Registrar entrada**. Registre a saída, tente outra saída com lotação zero e repita a entrada dentro de 12 horas. | O reconhecimento positivo vincula a entrada ao cliente. A lotação passa de 0 para 1 e volta a 0 com a saída anônima. As tentativas adicionais são recusadas. |
| 10. Painel e permissões | Como administrador, confira lotação, frequência, finanças simuladas e agenda. Como cliente, tente abrir uma rota administrativa. | As métricas refletem os registros. O cliente recebe bloqueio de acesso à área administrativa. |

O primeiro onboarding também pode ser ensaiado pelo convite específico.
Com uma sessão administrativa, envie o convite pelo
[contrato de onboarding](../arquitetura/onboarding.md#convite-inicial-e-sessão-restrita) em
`POST /api/v1/onboarding/clientes/{client_id}/convite`, com um
`solicitacao_id` UUID novo e o CSRF da sessão. Abra o link recebido no
Mailpit. Esse convite é separado do e-mail de primeiro acesso.

## Arquitetura e limites da entrega

- O [monólito modular](../arquitetura/modulos.md) usa serviços de aplicação
  tipados entre módulos. A SPA e as integrações externas passam pela fronteira
  REST, JSON e OpenAPI.
- O [orquestrador de etapas fixas](../arquitetura/funcionamento-ia-rag.md)
  coordena busca semântica, triagem e geração. O Qdrant armazena os trechos
  curados e o PostgreSQL preserva o domínio. Catálogo e equipamentos
  disponíveis restringem a seleção de exercícios antes da publicação.
- O [reconhecimento facial](../arquitetura/reconhecimento-facial.md) usa
  CompreFace real. A simulação de passagem e as regras de acesso ocorrem na
  catraca acadêmica da aplicação. A
  [catraca externa fictícia](../instalacao/catraca-ficticia.md) é opcional.
- A entrega cobre uma única academia. Reservas de aulas, pagamentos reais e
  hardware físico de catraca ficam fora do escopo demonstrado.
  Provedores gratuitos têm cota. O
  [reteste posterior em VM WSLc com AVX](../testes/inf07-aceitacao-compose.md#validação-posterior-em-vm-wslc-com-avx)
  passou com uma ponte em loopback para o navegador.
- Consulte o [modelo lógico vigente](../arquitetura/modelo-de-dados/modelo-logico.dbml),
  o [MER original](../arquitetura/modelo-de-dados/original/README.md), a
  [matriz de rastreabilidade](../arquitetura/rastreabilidade.md) e os
  [créditos e licenças das imagens](../interface/creditos-de-imagens.md).

## Evidência do VAL-03

Esta etapa registrou a demonstração final no navegador.
[Prompt do roteiro e do teste manual (VAL-03)](../prompts/10-validacao-final/VAL-03.md).

Em 07/12/2026 foi reaberto o ambiente de teste restaurado na validação
da instalação Docker, com imagens da revisão `9b9366b`. O
[prompt da validação Docker (INF-07)](../prompts/09-infraestrutura/INF-07.md)
descreve o preparo desse ambiente.

A inspeção no navegador integrado percorreu
a página inicial, o catálogo com fotos/ilustrações e a agenda. No Edge, a
execução guiada com Playwright passou pelo cadastro, convite no Mailpit,
rascunho persistido, ficha manual visível antes do parecer, chat nesse
estado, carga e repetições persistidas para cliente e instrutor, parecer
posterior, triagem bloqueante e isolamento entre clientes.

O chat devolveu indisponibilidade controlada por ausência de chave,
depois da recuperação local com o corpus preparado. O resultado de uma
resposta com LLM real está no relatório da regressão final.
[Prompt da regressão do sistema (VAL-02)](../prompts/10-validacao-final/VAL-02.md) ·
[Relatório da regressão final](../testes/val02-aceitacao-final.md).
A rechecagem dos volumes restaurados confirmou o índice, o Mailpit,
as fotos e o reconhecimento sintético acima de 0,95 com CompreFace real.
A matrícula sem pagamento e a lotação 0 → 1 → 0 foram exercitadas em Edge
no [teste da instalação Docker](../testes/inf07-aceitacao-compose.md#checkout-e-execução-local).
O modo nativo tem resultados próprios no relatório da regressão final.

Para o seu teste manual, anote revisão, modo, navegador, data, resultado por
etapa e diferenças observadas. Use capturas com dados de demonstração e guarde
fora do Git telas que contenham sessão, senhas, links privados ou fotos.
