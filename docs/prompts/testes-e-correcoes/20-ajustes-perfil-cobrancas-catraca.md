# 20 — Correções em Meu perfil, Minhas cobranças e Biometria catraca

**Estado da entrega: CONCLUÍDO.** Depende dos cartões 03, 08 e 19 e do ACS-08.
Use o cartão para repetir as regressões antes de VAL-02. O [registro de testes](../../testes/comandos.md#revisão-20--perfil-recibos-e-saída-da-catraca) descreve a cobertura.

## Tarefa e referências

Corrigir a perda de estado ao escolher a foto de perfil, retirar a exibição
de UUIDs técnicos no histórico de planos do cliente, melhorar a posição da
ação de saída da catraca e separar a consulta da edição do endereço.

Leia [AGENTS.md](../../../AGENTS.md), [SPEC](../../../SPEC.md),
[contrato operacional](../00-contrato-operacional.md),
[RF-05, RF-24, RF-27 e RF-31](../../requisitos/requisitos-funcionais.md),
[RN-04, RN-05 e RN-36](../../requisitos/regras-de-negocio.md),
[perfil próprio](../../arquitetura/clientes.md#perfil-próprio),
[recibos](../../arquitetura/compra-simulada.md),
[ACS-08](../06-acesso/ACS-08.md) e
[checklist M04, M08B e M09](../../testes/checklist-manual-final.md).

## Contexto

`SessionBoundary` já mantém a tela montada durante a revalidação ao voltar
o foco em **Matrícula e acesso**, mas as rotas de **Meu perfil** ficaram fora
desse tratamento. Reproduza o retorno do seletor nativo com revalidação em
andamento. Em **Minhas cobranças**, `PlanPaymentHistory` mostra
`Referência` seguida do UUID do recibo. A catraca e o perfil já dispõem das
operações de saída e de edição de endereço.

## Escopo e restrições

- `frontend/src/app/AppRoutes.tsx` para incluir as rotas de **Meu perfil**
  no tratamento existente de retorno de foco. Ajuste
  `frontend/src/features/auth/useSession.ts` somente se a reprodução mostrar
  que o tratamento da rota é insuficiente. Preserve revalidação, expiração,
  logout, permissões e isolamento quando a sessão ou a conta mudar.
- `frontend/src/features/profile/` para manter a seleção da foto e alternar
  entre consulta e formulário de endereço. Use os endpoints vigentes,
  preserve CSRF e mantenha a foto própria separada da referência facial.
- `frontend/src/features/checkout/Checkout.tsx` para os recibos do titular.
  Confira as telas de **Minhas cobranças** relacionadas e restrinja ajustes
  ao texto apresentado ao cliente. Preserve chaves internas, contratos,
  comprovante do atendente, lançamentos e auditoria.
- `frontend/src/features/biometrics/{AcademicTurnstile.tsx,biometrics.css}`
  para a disposição da saída. Mantenha uma única ação de saída e preserve
  a passagem anônima em um clique, a recusa em lotação zero e as regras de entrada.
- Testes focais em `frontend/tests/auth/session.test.tsx`,
  `frontend/src/features/checkout/Checkout.test.tsx`,
  `frontend/src/features/biometrics/AcademicTurnstile.test.tsx` e
  `frontend/tests/e2e/access.spec.ts`. O fixture Edge correspondente pode
  receber o menor ajuste necessário em `backend/tests/access/test_browser_access.py`.
  Bancos, migrations, código de domínio do backend, iniciador e dependências
  ficam fora desta correção. Atualize somente a documentação diretamente afetada.

## Critérios de aceite

| Caso | Resultado verificável |
|---|---|
| Seleção de foto | Como cliente e como funcionário, abrir e confirmar o seletor de arquivos mantém a rota, o menu e a foto escolhida, inclusive com revalidação da sessão em andamento no retorno do foco. Cancelar o seletor preserva a tela e a seleção anterior. |
| Sessão e salvamento | Uma sessão válida permite salvar e exibir a foto após recarga. Expiração, logout ou troca da identidade descartam os dados locais e aplicam as proteções existentes. Foto inválida mantém a anterior e exibe erro. |
| Recibo do cliente | **Minhas cobranças** mostra plano, valor, data e situação. Um recibo com UUID conhecido no teste apresenta os dados comerciais sem exibir o UUID ou a linha de referência vazia. O comprovante no atendimento mantém suas informações. |
| Saída da catraca | **Registrar saída** tem um bloco próprio identificado e espaço em relação à entrada em desktop e celular. A ação segue acessível por teclado, e uma saída válida reduz o total em um. Em zero, aparece a mensagem de recusa e a lotação continua zero. |
| Endereço | Sem endereço salvo, aparece **Adicionar endereço**. Com endereço salvo, mostre o texto em leitura e a ação **Alterar endereço**. **Salvar endereço** volta à leitura e mantém o dado após recarga. **Cancelar** descarta o rascunho. Falha ao salvar permite corrigir ou tentar de novo. |

## Testes e entrega

Em `frontend/`, rode as suites focais e os comandos do projeto:

```powershell
npm test -- tests/auth/session.test.tsx src/features/checkout/Checkout.test.tsx src/features/biometrics/AcademicTurnstile.test.tsx
npm run lint
npm run typecheck
npm run build
```

No Edge, use a [jornada do ACS-08](../../testes/comandos.md#acs-08--biometria-catraca-e-lotação-acadêmica)
com contas e imagens sintéticas. Abra o seletor real, provoque o retorno de
foco antes de a validação responder e confira a permanência na tela. Rode
também o caso de sessão expirada e confira o layout da saída no celular e
com teclado. Ajuste M04, M08B e M09 com o comportamento entregue.

Corrija falhas dentro do escopo do cartão. Rode `git diff --check`, recompile
o SPEC após atualizar as fontes e valide a documentação. Informe arquivos
alterados, testes, resultados e pendências em até oito linhas.
