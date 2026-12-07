# Contratos de API e integração

Esta sub-spec serve às mudanças de rota, DTO, evento e adaptador.
As fronteiras REST/JSON/OpenAPI e os contratos externos são públicos
para consumidores autorizados. Serviços síncronos internos usam tipos.

## Convenções

- A documentação OpenAPI é servida em `/openapi.json` pela API e em
  `/api/openapi.json` através do proxy da SPA.
- Rotas protegidas verificam sessão, papel e autorização do recurso
  além de CSRF e origem quando o contrato exigir. Respostas de erro têm
  códigos previsíveis, sem stack traces ou material sensível.
- Relógio, datas, UUIDs, paginação, revisionamento e chaves idempotentes
  seguem as convenções e as regras específicas do módulo. Tipos e
  validação continuam no backend, inclusive para a chamada direta.
- Eventos de acesso, notificações e integrações de IA têm schema
  versionado. Replays seguem o estado persistido e não duplicam efeitos.
- Mudança de contrato cobre compatibilidade de consumidores, frontend,
  respostas de erro, dados existentes e testes de autorização.

## Fontes e testes

- [Convenções REST](../arquitetura/contratos-rest.md) e
  [schemas JSON](../requisitos/schemas/).
- [Identidade](identidade.md), [onboarding](onboarding.md),
  [treinos](treinos.md), [IA](ia.md), [acesso](acesso.md) e
  [demais módulos](../../SPEC.md#6-sub-specs-por-módulo).
- [Segurança e qualidade](../requisitos/requisitos-nao-funcionais.md),
  [comandos de contrato](../testes/comandos.md) e
  [card de regressão de segurança](../prompts/testes-e-correcoes/README.md).

Teste esquema, sucesso, validação, isolamento, sessão, permissões, erro
externo e retransmissão quando aplicável. Use dados sintéticos e responda
pela API real em integração.
