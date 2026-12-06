# Decisões arquiteturais iniciais

## Como interpretar este documento

- **Confirmada**: decisão expressa pelo responsável do projeto.
- **Recomendada**: hipótese histórica; decisões aceitas nos ADRs prevalecem.
- Em 2026-11-04 o responsável delegou frameworks, campos e regras;
  [ADRs aceitos](decisoes/README.md) e [prontidão](preparacao-implementacao.md)
  fecham escolhas iniciais sem nova confirmação.
- **Aberta**: não implementar o componente dependente antes de registrar ADR.

## Decisões confirmadas

| ID | Decisão | Consequência |
|---|---|---|
| DEC-001 | Trabalho acadêmico didático com MVP incremental. | Dispensar aprovação médica formal, laudos e workflows jurídicos/comerciais; manter regras/testes da demonstração e parecer posterior do instrutor. |
| DEC-002 | React + TypeScript + Vite no frontend. | SPA responsiva e contratos tipados. |
| DEC-003 | Python 3.12 / FastAPI / Pydantic 2, SQLAlchemy/Alembic. | ADR-001 aceito por delegação; versões travadas no scaffold. |
| DEC-004 | PostgreSQL para dados relacionais. | Invariantes por constraints e migrations. |
| DEC-005 | REST + JSON + OpenAPI nas fronteiras. | Contratos documentados e testáveis. |
| DEC-006 | RAG com banco vetorial especializado. | Conhecimento separado dos dados operacionais. |
| DEC-007 | Usuário pode acumular papéis. | Relação usuário–papel N:N e perfis específicos. |
| DEC-008 | Cliente deve ser designado a instrutor. | Vínculo histórico com responsável principal. |
| DEC-009 | Cliente consulta treino e conversa com IA sem aceite prévio. | Parecer posterior do instrutor é separado da publicação tecnicamente validada. |
| DEC-010 | Atendente matricula/renova sem exigir pagamento confirmado. | Financeiro tardio e independente da matrícula e do acesso acadêmico. |
| DEC-011 | Instalação local acadêmica. | Modo Windows nativo validado com CompreFace dedicado. A alternativa Docker Compose segue o [ADR-014](decisoes/ADR-014-docker-compose-local.md). |
| DEC-012 | Repositório remoto é `ArthurCIFMT/AcademIA`. | Entregas autorizadas devem ser sincronizadas. |
| DEC-013 | Reconhecimento facial real e catraca fictícia por API externa. | Não há hardware; mocks isolados não comprovam reconhecimento. |
| DEC-014 | Referência confirmada pelo atendente antes da matrícula ou renovação, conforme [Cartão 18](../prompts/testes-e-correcoes/18-biometria-antes-da-matricula.md). | Referência vinculada ao cliente e ao autor da operação. O Cartão 18 reviu a ordem inicial. |
| DEC-015 | CompreFace é a API de reconhecimento facial escolhida. | Adapter Python. Instância, contratos e ensaio de prontidão registrados no [GATE-08](preparacao-gate-08.md). |
| DEC-016 | Nova ficha rejeitada substitui e exclui o conteúdo da rejeitada anterior. | RF-35 preserva consulta da última rejeitada, auditoria e treinos já executados. |
| DEC-017 | Adaptação à saúde exige evidência pertinente recuperada do corpus aprovado. | Sem suporte suficiente, abster-se de gerar/publicar a adaptação. |
| DEC-018 | Máximo de 15 versões publicadas completas por cliente, incluindo a vigente. | Excedente antigo tem conteúdo excluído; manter auditoria e snapshots de execuções (RF-17). |
| DEC-019 | Equipamentos e vínculo com exercícios fazem parte do MVP. | Administrador mantém recursos; geração/publicação rejeitam exercício inviável no inventário atual (RN-37). |
| DEC-020 | Produto em português; fontes estrangeiras são permitidas. | Recuperação PT/EN avaliada e explicação/tradução em português preservam evidência original (RN-39). |
| DEC-021 | Substituída: orquestrador com RAG vetorial semântico de fluxo fixo. | Dúvidas, triagem de resumo e geração pelo LLM; sem pesquisa agentiva ou cadeia de agentes prescritores. |
| DEC-022 | LLM gera fichas com resumo elegível, catálogo e trechos de conhecimento especializado. | Treinador também cria manualmente e avalia depois; a revisão parcial de autoria exclusivamente humana foi descartada. |

## Recomendações a formalizar em ADR

| ID | Recomendação | Justificativa resumida |
|---|---|---|
| REC-001 | Monólito modular já vigente em AGENTS.md; formalizar em ADR. | Evitar divergência entre regra atual e registro de decisão. |
| REC-002 | FastAPI + Pydantic. | Python, OpenAPI e validação tipada. |
| REC-003 | SQLAlchemy + Alembic. | ORM e migrations explícitas. |
| REC-004 | Substituída por autenticação integrada — ADR-002. | Sessão opaca e Argon2id, menos serviços no MVP. |
| REC-005 | Qdrant. | Banco vetorial especializado e configurável. |
| REC-006 | Confirmada expressamente: academia única — ADR-003. | Sem tenant_id ou seletor de unidade. |
| REC-007 | Incorporada à decisão vigente DEC-008 e RF-34: principal vigente inequívoco. | Não reabrir a regra já especificada; formalizar integridade e histórico no modelo lógico. |
| REC-008 | Separar publicação, validação técnica e parecer por versão. | Não condicionar consulta/chat ao aceite; explicitar tratamento da atualidade e de rejeição. |
| REC-009 | Armazenar timestamps em UTC/ISO 8601. | Consistência e rastreabilidade. |
| REC-010 | Objetos tipados internamente; JSON nas fronteiras. | Evita serialização artificial dentro do monólito. |
| REC-011 | Promovida à decisão confirmada DEC-015: CompreFace. | Escolha do responsável em 2026-11-04, com preparação registrada depois no [GATE-08](preparacao-gate-08.md). |

## Gates iniciais resolvidos

GATE-01 a GATE-06: FECHADO documentalmente por delegação, conforme
[ADRs](decisoes/README.md) e [matriz de prontidão](preparacao-implementacao.md).
Stack, auth, academia única, Git, execução local e RAG/IA foram escolhidos.
Formulário e regras estão em [onboarding/triagem](../requisitos/onboarding-e-triagem.md).
LLM requer chave pessoal durante a integração; serviços/modelos ainda não foram
instalados/testados. Isso não reabre a decisão técnica nem bloqueia scaffold.

O manifesto acompanha GATE-07 (reservas), GATE-08 (biometria e acesso)
e GATE-09 (financeiro simulado).

## Restrições permanentes

Gates complementares no manifesto: GATE-07 (reservas), GATE-08 (API facial real,
matrícula manual independente de pagamento, simulador de catraca, limites e alternativa de acesso), GATE-09 (simulação financeira local). São decisões da fase
correspondente e não precisam bloquear a redação dos prompts.

- A aplicação roda localmente. O modo nativo e o modo portátil em Compose
  preservam as regras e as fronteiras do monólito modular.
- Matrícula pelo atendente não exige pagamento nem registro financeiro, manual ou
  automatizado. O acesso acadêmico verifica matrícula e regras próprias; pagamento
  não é um pré-requisito. Eventual bloqueio financeiro futuro exige decisão explícita.
- Orquestrador coordena etapas fixas e não implica microserviços, pesquisa agentiva ou agentes de prescrição em cadeia.
- Regras críticas não ficam exclusivamente em prompts ou documentos vetoriais.
- A base RAG não recebe literatura inventada pelo agente.
- `EXERCICIO` descreve catálogo; séries, repetições, carga, ordem e descanso
  pertencem ao item prescrito na ficha.
