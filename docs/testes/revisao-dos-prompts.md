# Revisão antes da implementação — preparação técnica

Data: 2026-11-04. Preparação por delegação do responsável, após a revisão c6d1c82.
Registro histórico. Consulte o [manifesto atual](../prompts/README.md) e o
[SPEC](../../SPEC.md) para stack, escopo e progresso vigentes.
[Prontidão e evidências](../arquitetura/preparacao-implementacao.md) é o índice vigente.

## Resultado

Uma academia. FastAPI/Pydantic/SQLAlchemy/Alembic/uv; React/TS/Vite; sessão integrada;
PostgreSQL nativo e Qdrant local antes do Docker; E5-small e Groq/Llama como defaults.
Campos, validações, estados de perfis, triagem, limites e avaliação foram definidos.
GATE-01–GATE-06 fechados documentalmente. [FND-01](../prompts/01-fundacao/FND-01-fontes-de-verdade.md "Validar fontes de verdade e glossário")–[FND-03](../prompts/01-fundacao/FND-03-modelo-logico.md "Revisar MER e modelo lógico") concluídos; [FND-04](../prompts/01-fundacao/FND-04.md "Scaffold do backend Python")/[FND-07](../prompts/01-fundacao/FND-07.md "Scaffold React, TypeScript e Vite") prontos.
Sem instalação de aplicação ou testes reais de PostgreSQL/LLM/CompreFace nesta fase.

## Contratos e consistência

[ADRs](../arquitetura/decisoes/README.md),
[onboarding/triagem](../requisitos/onboarding-e-triagem.md),
[JSON Schema](../requisitos/schemas/onboarding-v1.schema.json),
[configuração IA](../requisitos/configuracao-ia-rag.md),
[modelo DBML](../arquitetura/modelo-de-dados/modelo-logico.dbml),
[dicionário](../arquitetura/modelo-de-dados/dicionario.md),
[invariantes](../arquitetura/modelo-de-dados/invariantes-e-estados.md).

[TRN-02](../prompts/04-treinos/TRN-02.md "Ficha manual e versões imutáveis") entrega rascunho/editor e estrutura de versões; [TRN-03](../prompts/04-treinos/TRN-03.md "Publicação e avaliação posterior da ficha") publica/retem/revisa,
sem exigir publicação completa no cartão anterior. [AI-03](../prompts/05-ia-rag/AI-03.md "Geração e persistência de proposta de treino") usa TRN-03 e [AI-04](../prompts/05-ia-rag/AI-04.md "Solicitação, acompanhamento e comunicação com instrutor") só
acompanha, sem nova publicação/aviso. [AI-05](../prompts/05-ia-rag/AI-05.md "Chat e adaptação versionada do treino") usa formulário [ONB-03](../prompts/03-onboarding/ONB-03.md "Formulário e consulta responsivos do onboarding") para confirmação.
Dúvida geral sem onboarding; dado ausente não é saudável; sem laudo obrigatório.
Módulos continuam independentes por contrato, não por acesso livre às tabelas.

## Atualização da auditoria de 2026-11-06

[Auditoria e cobertura da IA](../analises/2026-11-06-auditoria-rf-rn-ia.md) revisam
RFs/RNs e as referências vigentes: 187 critérios RF e 67 MRF, com 61 cartões.
O modelo atual possui 42 tabelas, 284 campos e 61 referências.
[Cenários adicionais](aceite-rf-rn-2026-11-06.md) são planos de implementação.
O verificador foi estendido; nenhuma API, IA, biometria ou migration foi implementada.

## Verificação documental/técnica da preparação anterior

Parser @dbml/core: DBML válido com 42 tabelas e 60 referências.
Ajv 2020: contrato e dez casos sintéticos passaram. XML de origem extraído e
parseado (307 células), sem alterar PNG. Auditor geral executado antes de aplicar.
Ferramentas temporárias externas à aplicação; nenhuma dependência do projeto instalada.
Testes de aplicação, recuperação/geração e biometria reais continuam por executar.

## Recursos e fases posteriores

GROQ_API_KEY, pesos locais e PostgreSQL/Mailpit serão configurados nos prompts
dependentes; não bloqueiam a criação dos scaffolds. Não pedir chave em texto/log.
GATE-07/08/09 (reservas, detalhes de acesso/CompreFace e gateway) continuam tardios.
MVP e demais marcos não foram marcados como aplicação concluída.
Sete documentos selecionados para ingestão; outros onze pendentes; PDFs preservados.
