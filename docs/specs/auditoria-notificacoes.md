# Auditoria e notificações — MOD-12

Registra autoria, ações e eventos duráveis. Entrega avisos por canal
aprovado e conserva trilhas operacionais. O módulo de origem mantém os
dados e o estado decisório do seu fluxo.

## Invariantes

- Eventos críticos guardam ator, recurso, instante e correlação. Mudanças
  de permissão, biometria e configuração geram os avisos previstos.
- Auditoria e outbox são duráveis. Repetições da mesma operação realizam
  efeitos externos uma vez; falha fica registrada com estado próprio.
- E-mails acadêmicos passam pelo Mailpit no ambiente de demonstração.
  Convites, primeiro acesso e recuperação usam finalidades distintas.
- Parecer/revisão gera aviso em seus próprios termos. Falha de aviso
  conserva publicação válida e permite acompanhar reenvio.
- Dados sensíveis ficam restritos à necessidade funcional. Prazos de
  retenção preservam metadados e registros históricos aplicáveis.

## Fontes e aceite

- [Auditoria e eventos](../arquitetura/auditoria-e-eventos.md),
  [notificações](../arquitetura/notificacoes.md),
  [autenticação](../arquitetura/autenticacao.md) e [publicação](treinos.md).
- RN-09, RN-23, RN-26–28, RN-32–34 nos [RNs](../requisitos/regras-de-negocio.md).
- [Comandos](../testes/comandos.md) para NTF, integração SMTP e fluxo E2E.

Cubra duplicatas, reenvio, falha parcial, autorização sobre os avisos,
persistência, histórico, autoria e exposição mínima.
