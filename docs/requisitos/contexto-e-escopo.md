# Contexto, escopo e glossário

## Estado do documento

- Versão: 0.8
- Data de consolidação: 2026-11-11
- Origem: descrição, MER e decisões fornecidas pelo responsável do projeto.
- Situação: especificação vigente do produto em implementação incremental.
- Entrada central e retrato das entregas: [SPEC](../../SPEC.md); execução por cartão
  e evidências no [manifesto](../prompts/README.md).

## Contexto

| Item | Definição |
|---|---|
| Problema | Pouca eficiência na criação de treinos específicos para cada cliente e pouco controle das atividades administrativas do estabelecimento. |
| Domínio | Academia fitness. |
| Atores | Clientes, atendentes, administradores e instrutores. |
| Objetivo | Centralizar e automatizar operações administrativas, de atendimento, treinamento, acesso e acompanhamento da academia. |

## Natureza e prioridades

- O projeto é didático, um trabalho acadêmico, sem processos jurídicos/comerciais
  ou aprovação médica formal como pré-requisitos do MVP. O responsável documenta
  regras e casos sintéticos da demonstração; bloqueios de casos graves permanecem.
  A revisão do instrutor é funcionalidade posterior, separada de qualquer laudo médico.
- O MVP deve priorizar usuários, clientes, funcionários, designação de instrutor,
  onboarding, equipamentos disponíveis, exercícios, fichas manuais, IA/RAG, chat
  e avaliação profissional posterior.
- Administradores mantêm os equipamentos no MVP; a disponibilidade restringe o
  catálogo elegível da geração/adaptação. Dados sintéticos ficam para a implementação.
- Cada cliente retém até 15 versões publicadas completas, incluindo vigente,
  conforme RF-17; auditoria e registros de treinos executados são preservados.
- Interface e respostas ao usuário são em português; fontes estrangeiras são
  permitidas com recuperação e explicação/tradução em português avaliadas.
- Cobranças, pagamentos e indicadores financeiros são registros de simulação acadêmica.
- Execução local no Windows validada, com CompreFace dedicado. A instalação
  local portátil com Docker Compose integra a etapa final (ADR-014).
- O Git é usado para versionamento. Publicação no GitHub segue a autorização vigente.

## Identidade e papéis

Uma identidade de usuário pode acumular os papéis:

- `CLIENTE`;
- `ADMINISTRADOR`;
- `ATENDENTE`;
- `INSTRUTOR`.

Cliente e funcionário são perfis de domínio vinculados ao usuário. Administrador,
atendente e instrutor são papéis operacionais. Uma pessoa pode, se necessário,
possuir simultaneamente perfil de cliente e perfil de funcionário.

## Fluxo essencial do MVP

1. Um usuário autorizado cadastra o cliente.
2. Um instrutor responsável é designado ao cliente, preservando o histórico.
3. O cliente recebe convite e conclui o onboarding.
4. Administrador mantém equipamentos disponíveis; instrutor usa catálogo elegível
   para criar ficha manualmente, com recursos necessários explicitamente vinculados.
5. Orquestrador monta resumo do onboarding, preserva alertas/ausências e executa
   regras, busca semântica e análise assistida; bloqueio/insuficiência impedem gerar.
6. Recupera trechos do livro/literatura e catálogo elegível; LLM gera ficha JSON
   em fluxo fixo. Backend valida fontes, regras, recursos e contexto antes de publicar.
   Sem planner de pesquisa ou cadeia de agentes prescritores.
7. O treino validado fica disponível ao cliente com parecer profissional PENDENTE.
8. O cliente consulta o treino e conversa com a IA sem aceite prévio do instrutor.
9. O instrutor designado avalia posteriormente, aceita/rejeita ou cria versão modificada.
10. Alterações explicitamente solicitadas e publicadas, inclusive via chat, geram
    nova versão/parecer; dúvida informativa não altera ficha nem onboarding.
11. Nova publicação aplica o limite de 15 versões e a política de rejeitadas sem
    reescrever registros de execuções ou perder metadados de auditoria.

## Fluxo posterior de matrícula e acesso

Atendente autorizado registra matrícula sem exigir pagamento →
funcionário captura/cadastra foto válida → nova captura usa reconhecimento facial
real → motor verifica conta, vigência da matrícula e limites → API externa
fictícia simula catraca → passagem simulada confirmada gera frequência.
Financeiro permanece tardio e independente: nenhum pagamento/comprovante é
obrigatório para matricular. Acesso depende da matrícula e das regras do plano.
Veja [fluxos e integração](../arquitetura/fluxos-atualizados.md).

## Fora do MVP inicial

- Transação de dinheiro real, gateway, estorno bancário e conciliação financeira.
- Implantação comercial, alta disponibilidade e escalabilidade distribuída.
- Diagnóstico médico realizado pela IA.
- Laudos, atestados, aprovação médica formal, certificados ou validação jurídica externa.
- Fluxos de desbloqueio da triagem por documento médico.
- Reconhecimento facial implementado pela própria aplicação; o reconhecimento é
  responsabilidade de um serviço externo.

## Escopo da entrega acadêmica local

A entrega inclui o MVP, as telas revisadas, planos e matrícula manual,
biometria com CompreFace, catraca fictícia, frequência e lotação, agenda por
ocorrências, painel administrativo e financeiro simulado. A matrícula continua
independente de pagamento. O acompanhamento de exercícios realizados e o
histórico por sessão são a evolução de RF-39/[TRN-05](../prompts/04-treinos/TRN-05.md "Registrar exercícios realizados e consultar histórico"). A instalação nativa no
Windows usa CompreFace em Docker e já foi validada. O modo Docker Compose para uma instalação local
portátil depende de [INF-05](../prompts/09-infraestrutura/INF-05.md "Imagens portáteis do frontend e backend")–[INF-07](../prompts/09-infraestrutura/INF-07.md "Aceite da instalação Docker em ambiente limpo").
[Evidências e rastreabilidade](../arquitetura/rastreabilidade.md) e
[ADR-014](../arquitetura/decisoes/ADR-014-docker-compose-local.md).

Reserva e controle de capacidade ficam dispensados nesta entrega. A agenda de
eventos permanece disponível conforme RF-30 e [AUL-01](../prompts/07-complementares/AUL-01.md "Agenda de aulas por ocorrências"). A condição de RN-25
continua registrada para eventual oferta de aulas com reservas. O cartão
[AUL-02](../prompts/07-complementares/AUL-02.md "Reserva e capacidade de aulas opcionais") mantém seus requisitos de aprovação de escopo pelo GATE-07.
[Decisão sobre extensões opcionais](../arquitetura/decisoes/ADR-005-servicos-locais-e-entrega.md).

## Glossário

| Termo | Significado no projeto |
|---|---|
| Usuário | Identidade autenticável com um ou mais papéis. |
| Cliente/aluno | Perfil que recebe atendimento, onboarding e ficha de treino. |
| Funcionário | Perfil operacional da academia. |
| Instrutor | Funcionário autorizado a prescrever, revisar e aprovar fichas. |
| Onboarding | Coleta inicial de dados físicos, funcionais e de saúde informados. |
| Avaliação | Registro datado e atribuível que acompanha a evolução do cliente. |
| Ficha | Plano de treino versionado composto por itens de exercício. |
| Proposta/treino de IA | Conteúdo gerado sujeito a validações técnicas; publicado sem aceite prévio e com parecer posterior por versão. |
| Parecer profissional | Avaliação PENDENTE, ACEITO ou REJEITADO, separada da publicação e da consulta/chat. |
| RAG | Recuperação de evidências documentais para contextualizar a geração. |
| Orquestrador com RAG semântico | Coordena etapas fixas de dúvidas, triagem resumida e geração com recuperação vetorial, sem pesquisa autônoma iterativa. |
| Suíte / conjunto de testes | Grupo organizado de testes para verificar um comportamento ou integração. |
| Corpus | Conjunto versionado de documentos autorizados para o RAG. |
| Matrícula | Vínculo entre cliente e plano, criado pelo atendente sem exigir pagamento, com validade própria e responsável identificado. |
| Reconhecimento | Associação facial produzida pelo serviço CompreFace. |
| Autorização de acesso | Decisão do sistema após identidade, matrícula e regras de acesso. |

## Decisões iniciais fechadas por delegação

Uma academia, FastAPI/Pydantic/SQLAlchemy/Alembic, autenticação integrada, Qdrant
local persistente, embeddings E5-small e Groq/GPT-OSS 120B estão definidos nos
[ADRs aceitos](../arquitetura/decisoes/README.md).
[Campos/triagem](onboarding-e-triagem.md), [configuração IA](configuracao-ia-rag.md)
e [modelo lógico](../arquitetura/modelo-de-dados/modelo-logico.dbml) são fontes vigentes.
O manifesto identifica entregas e evidências de serviços de IA, acesso e simulação
financeira. Reservas continuam opcionais. Ver [prontidão](../arquitetura/preparacao-implementacao.md).
