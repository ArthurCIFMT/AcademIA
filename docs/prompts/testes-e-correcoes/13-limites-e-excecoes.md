# 13 — Revisão reutilizável de limites e exceções

**Estado do cartão: PRONTO.** Abra uma rodada de verificação para a revisão Git
e o ambiente em uso.

## Tarefa

Verificar os limites dos campos que podem gerar ou alterar dados persistidos no
AcademIA. Execute antes da demonstração ou após mudanças em formulários, DTOs,
regras de negócio, integrações ou schema. Confirme a aceitação dos valores
válidos, a mensagem exibida em cada rejeição e a integridade da gravação.

## Escopo permitido

- Leitura de formulários, contratos REST, OpenAPI, schemas Pydantic, serviços,
  migrations, modelos do banco e testes do código entregue.
- Execução de testes existentes e de uma matriz complementar criada fora do
  repositório. Use ambiente local, dados sintéticos e banco dedicado
  `academia_test`. Use simulador ou dublê local quando a validação não depender
  de um provedor real.
- Preserve código, prompts, documentos de requisitos, schema, configurações
  privadas e dados de desenvolvimento durante a rodada. Mantenha matriz,
  scripts temporários, logs e capturas no PC. Encaminhe correções ao cartão do
  módulo responsável quando forem autorizadas separadamente.

## Contexto e preparação

Leia [AGENTS.md](../../../AGENTS.md), [SPEC.md](../../../SPEC.md),
[requisitos funcionais](../../requisitos/requisitos-funcionais.md),
[regras de negócio](../../requisitos/regras-de-negocio.md),
[convenções REST](../../arquitetura/contratos-rest.md),
[estratégia](../../testes/estrategia.md) e [comandos](../../testes/comandos.md).
Use os documentos específicos do módulo para definir o resultado esperado.

1. Registre o commit, os módulos habilitados e a revisão de migrations. Confira
   que o PostgreSQL dedicado está vazio e aponta para o banco de teste antes
   de migrar. Configure o processo com valores sintéticos e diretórios próprios
   para uploads, corpus e dados do simulador.
2. Gere o inventário a partir do OpenAPI atual, dos formulários e dos contratos
   de integração. Inclua operações de escrita com e sem corpo, campos
   aninhados em objetos e listas, parâmetros e cabeçalhos que influenciam a
   gravação, arquivos, e as rotas técnicas implementadas atrás de configuração.
   Confira as entradas do simulador de catraca e os DTOs persistidos de IA/RAG,
   incluindo saídas estruturadas que chegam à gravação. Marque portas ou campos
   inacessíveis com motivo e evidência.
3. Percorra identidade e convites, clientes, funcionários, perfil, onboarding e
   avaliações, designações, aulas, equipamentos, catálogo de exercícios,
   fichas e pareceres, IA/RAG, planos, matrículas, cobranças e pagamentos
   simulados, biometria e eventos de acesso. Acrescente qualquer entrada de
   escrita encontrada no código. Vincule cada campo a rota ou origem, papel,
   regra, operação e destino esperado.
4. Prepare um controle válido para cada operação com papel e estado corretos.
   Use dados novos ou reverta o cenário entre tentativas. Edite um campo por
   vez e reserve casos próprios para dependências entre campos. Quando
   permissão, estado, idempotência ou provedor impedir a operação antes da
   checagem desejada, ajuste a fixture ou marque o caso como pendente.

## Matriz e critérios de aceite

| ID | Caso mínimo por tipo de campo | Evidência esperada |
| --- | --- | --- |
| LIM-01 | Números e dinheiro: teste negativo, zero, mínimo e máximo inclusivos e um passo abaixo/acima. Inclua 1 bilhão, tipo incorreto, casas decimais excedentes e formato monetário previsto. | Valores válidos persistem com unidade e precisão corretas. Fora da faixa contratual, a rejeição é controlada. Um número aceito por falta de teto de negócio fica registrado como lacuna. |
| LIM-02 | Textos: ausente, nulo, vazio, só espaços, tamanho exato, um caractere a mais, acentos e formato incorreto quando houver regra, como CPF, e-mail ou telefone. | Campos obrigatórios e opcionais seguem seus contratos. Confira normalização, possibilidade de limpar dado opcional e ausência de truncamento silencioso. |
| LIM-03 | Datas, horas, enums, booleanos e identificadores: use formato inválido e valores de fronteira. Inclua data impossível, fuso, idade, revisão desatualizada, enum desconhecido e referência inexistente. | A API distingue dados incompatíveis de conflitos ou falta de contexto conforme o contrato. Dados válidos são gravados e lidos na representação prevista. |
| LIM-04 | Listas, objetos e arquivos: teste vazio, tipo errado, item inválido, duplicata, máximo e máximo mais um. Inclua JSON malformado, chave adicional, arquivo válido, formato incompatível e tamanho excedido. | Limites também se aplicam aos campos internos. A resposta distingue sintaxe inválida, campo inválido e excesso de tamanho segundo o contrato da rota. Crie volumes limitados aos casos previstos no contrato. |
| LIM-05 | Regras entre campos e etapas: compare início/fim, plano/matrícula, estado da ficha/publicação, vínculos de equipamento, declaração de saúde/lista e campos de adaptação do chat. | Um valor aceito no cadastro não inviabiliza o uso previsto do registro. Registre divergências entre etapas, com controles válidos comparáveis. |
| LIM-06 | Repita entradas equivalentes, coteje validação do navegador, DTO, resposta HTTP e persistência. Em cada rejeição que possa gravar dados, compare o estado antes e depois. | A mesma classe de erro preserva status, código e mensagem do contrato. O ID de correlação pode variar. Não há erro 500 provocado por entrada inválida, detalhes internos na resposta ou gravação parcial do domínio. Distinga auditoria prevista de alteração indevida. |

### Casos de regressão da rodada anterior

- Compare plano de duração comum com um de 1 bilhão de dias no cadastro e na
  matrícula. Separe estouro de data de uma regra de limite explicitamente aprovada.
- Na ficha manual, confira séries e intervalo nos limites. Teste repetições
  válidas, negativas e de 1 bilhão ao salvar, publicar e consultar a ficha.
- Confira texto só de espaços em campos obrigatórios de saúde no onboarding
  autenticado e por convite. Compare com texto válido e campos opcionais vazios.
- Verifique que cobranças e pagamentos simulados distinguem a faixa técnica
  da regra de negócio. Registre a falta de teto aprovado quando for o caso.

## Testes esperados

1. Em `backend/`, use os comandos BE, API, DB e INT do
   [registro de comandos](../../testes/comandos.md) para rodar os testes
   relacionados. Use o ambiente e a seleção de testes da rodada.
2. Complete os casos sem teste existente com uma matriz local de DTOs e chamadas
   HTTP contra a aplicação com PostgreSQL isolado. Para gravações aceitas,
   releia via API ou banco. Para erros, compare a versão ou os dados antes e
   depois da requisição, antes de reverter o cenário. Ao final, confirme a
   limpeza dos dados de teste e encerre apenas os serviços iniciados na rodada.
3. Em `frontend/`, execute `npm test` ou os seletores dos formulários avaliados.
   No navegador, confira cada formulário de escrita e suas mensagens,
   inclusive bloqueios nativos antes do envio e manutenção do valor digitado.
   Registre separadamente os casos cobertos pela API e pela interface.
4. Use as fixtures de IA, CompreFace, SMTP e catraca dos módulos quando
   aplicável. Identifique em que camada o caso foi exercitado. Siga o
   [cartão 12](12-seguranca-basica.md) para a revisão específica de segurança.

## Evidência e formato da resposta

Produza uma matriz local com rota, campo, cenário sintético, requisito ou
faixa esperada, camada testada, resposta real, mensagem exibida e efeito na
persistência. Para dados sensíveis, registre a classe do valor, sem reproduzir
a entrada. Classifique cada caso como **Passou**, **Falhou** ou **Pendente**.
Informe o total inventariado e o que foi testado por camada. Ausência de
controle válido, caso pulado ou diferença sem explicação permanece pendente.
Ao terminar, use o relatório de até oito linhas do AGENTS.md.
