# ADR-005 — Serviços locais e entrega incremental

Status: ACEITA
Data: 2026-11-04
Origem: responsável delegou a seleção de frameworks, campos e regras técnicas;
academia única foi escolhida expressamente. Escolhas registradas sem exigir nova aprovação.

Esta decisão continua aplicável ao modo nativo Windows. O
[ADR-014](ADR-014-docker-compose-local.md) acrescenta o modo Compose em
uma etapa posterior, sem substituir esta instalação.

Decisão: execução local nativa no Windows. PostgreSQL 17, host
127.0.0.1:5432, bancos separados academia_dev e academia_test; usuário da aplicação
não-superusuário e configuração por ambiente. [FND-05](../../prompts/01-fundacao/FND-05.md "PostgreSQL de teste, ORM e migrations") cria/aplica migrations e
verifica banco real; não substituir integração por SQLite.
FastAPI/Uvicorn em 127.0.0.1:8000, um worker. Vite em 127.0.0.1:5173, proxy /api.
Qdrant local persistente só é aberto pelo backend (comandos de ingestão offline
exigem backend parado ou exclusão mútua). Banco de teste em diretório temporário.
Mailpit binário nativo Windows: SMTP 127.0.0.1:1025 e interface 127.0.0.1:8025,
sem relay externo.
Cargas/pesos, fotos e uploads são privados, via armazenamento local protegido;
imagens públicas de equipamentos são expostas por rota controlada, sem caminho livre.

Instalar/configurar esses recursos pertence aos prompts de implementação, não foi
feito por estes ADRs. [FND-04](../../prompts/01-fundacao/FND-04.md "Scaffold do backend Python")/FND-05 registram comandos reais e versões travadas.
GATE-06 fechado documentalmente significa estratégia local definida, não serviços
já instalados ou testes aprovados. Ausência de recurso impede só seu ensaio dependente.

CompreFace e catraca são pós-MVP. O [GATE-08](../preparacao-gate-08.md) registra
a instância dedicada do CompreFace em Docker, autorizada em 22/11/2026, e o
ensaio de prontidão. A API da catraca é executada nativamente.
Reservas de aulas ficam dispensadas no MVP e pendentes de escopo futuro
(GATE-07). O GATE-09 define financeiro simulado e sem gateway.
Os cartões INF validam a instalação local e o CompreFace conserva seu Docker dedicado.
O [guia de segurança local](../../instalacao/instalacao-local.md#segurança-e-persistência-locais)
registra as regras do firewall do Windows, os diretórios persistentes e a
verificação de prontidão do iniciador.

Fontes: [PostgreSQL Windows](https://www.postgresql.org/download/windows/),
[Mailpit nativo](https://mailpit.axllent.org/docs/install/).

## Conveniência para revisão manual — 2026-11-20

O [iniciador Windows](../../instalacao/iniciar-com-dois-cliques.md) reúne os
comandos existentes num painel de dois cliques, com configuração local privada.
Não antecipa Docker, muda a arquitetura ou aplica migrations/seeds. Inicia
serviços de forma controlada, espera healthchecks e encerra apenas o que criou;
PostgreSQL já ligado é preservado. Chaves ficam no backend e o Mailpit não herda
relay externo. As verificações atuais estão no [relatório](../../testes/iniciador-local-20261120.md).

## Manutenção incremental autorizada — 2026-11-20

O responsável autorizou manter o iniciador compatível em cada implementação
que altere a operação local, sem precisar solicitar um reparo separado. Esse
ajuste integra a entrega operacional segundo AGENTS.md/contrato comum e o
[procedimento permanente](../../instalacao/iniciar-com-dois-cliques.md#manutenção-permanente-entre-implementações).
Isso mantém o ciclo de dois cliques, sem antecipar Docker/serviços futuros,
substituir configurações privadas ou executar preparação de dados implicitamente.
