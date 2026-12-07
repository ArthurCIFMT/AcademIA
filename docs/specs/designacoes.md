# Designações — MOD-02

Mantém o instrutor responsável por cada cliente, histórico de atribuição
e autorização decorrente da designação. Ficha, onboarding e identidade
continuam sob seus respectivos módulos.

## Contrato do vínculo

- Cliente tem no máximo um instrutor vigente. A designação automática
  roda quando existe instrutor ativo elegível; havendo pendência, o
  cadastro permanece consultável e pode receber responsável depois.
- Transferir encerra o vínculo anterior e cria o próximo com autor e
  carimbo temporal. Alterações preservam o histórico e auditam a ação.
- A autorização é reavaliada no momento da operação. O instrutor
  designado pode consultar o contexto permitido, montar ficha,
  registrar parecer e acompanhar sessões. A transferência altera o acesso
  futuro, preservando a autoria de ações já registradas.
- A atribuição não confere acesso ao chat privado do cliente.

## Aprofundar por tarefa

- [Modelo e operações de designação](../arquitetura/designacoes.md).
- [Identidades e papéis](identidade.md), [onboarding](onboarding.md) e
  [histórico e parecer de treinos](treinos.md).
- [Rastreabilidade das regras](../arquitetura/rastreabilidade.md) e
  [cartão de atribuição automática](../prompts/testes-e-correcoes/17-designacao-automatica-e-perfil.md).

## Aceite

[PES-03](../prompts/02-identidade-pessoas/PES-03.md "Designação de instrutor responsável") e cartão de revisão 17. Verifique unicidade vigente, distribuição
com e sem instrutor ativo, transferência, autoria, histórico e recusa de
acesso do instrutor anterior. Exercite cliente recém-cadastrado e
consultas simultâneas em contextos diferentes.
[Comandos de teste](../testes/comandos.md).
