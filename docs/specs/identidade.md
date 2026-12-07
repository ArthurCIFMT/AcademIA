# Identidade e pessoas — MOD-01

Mantém identidade única, credenciais, sessão, papéis, cadastro e perfis
específicos de cliente e funcionário. Outros módulos recebem identidade
e permissões via contrato, conforme [API](api-contracts.md).

## Invariantes de acesso

- Papéis acumuláveis: cliente, administrador, atendente e instrutor.
  Estado da conta e estado dos perfis são dimensões próprias. Inativação
  encerra acesso e preserva histórico e vínculos de autoria.
- Senhas em Argon2id, sessão opaca e validação de CSRF/origem conforme o
  contrato de autenticação. Rotas protegidas exigem sessão válida e
  autorização de papel, recurso, titularidade ou designação.
- Bootstrap cria o primeiro administrador pelo ambiente local.
  Ativação de primeiro acesso e recuperação de senha usam token de
  finalidade, validade e uso único. Convite de onboarding tem ciclo próprio.
- Cadastro usa e-mail normalizado. Dados civis, CPF opcional, telefone,
  endereço e imagem do perfil seguem o contrato da conta. Idade é
  calculada da data de nascimento e usada no onboarding.
- Foto do perfil é atualização do titular. Foto biométrica é do módulo
  de [acesso](acesso.md) e depende de permissão operacional.

## Fontes por fluxo

| Fluxo | Fonte |
|---|---|
| Identidade, papéis e ciclo | [ADR-002](../arquitetura/decisoes/ADR-002-identidade-e-papeis.md), [autenticação](../arquitetura/autenticacao.md) e [autorização](../arquitetura/autorizacao.md) |
| Cadastro e manutenção | [Clientes](../arquitetura/clientes.md), [funcionários](../arquitetura/funcionarios.md), [RF-01–08 e RF-34](../requisitos/requisitos-funcionais.md) |
| Acesso inicial | [Primeiro administrador](../instalacao/primeiro-administrador.md) e [notificações](auditoria-notificacoes.md) |
| Designação após cadastro | [Designações](designacoes.md) |

## Aceite

IAM/PES cobrem login e desativação, sessão, recuperação, acesso diretamente
pela API, permissões e isolamento entre clientes. Alterações de upload
incluem navegador, foco, cancelamento, arquivo inválido e persistência.
[Comandos](../testes/comandos.md) e
[cartões de revisão](../prompts/testes-e-correcoes/README.md).
