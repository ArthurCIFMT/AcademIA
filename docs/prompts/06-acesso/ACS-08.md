# ACS-08 — Biometria catraca e lotação acadêmica

## Metadados

- Fase: Pós-MVP / demonstração acadêmica do acesso.
- Estado de execução: CONCLUIDO.
- Dependências: ACS-06, ACS-07, MEM-01, IAM-04.
- Requisitos: RF-20, RF-21, RF-23, RF-24, RF-25, RF-36, RF-37; RN-04, RN-06, RN-07, RN-08, RN-09, RN-10, RN-24, RN-32, RN-34, RN-35, RN-36; RNF-14, RNF-17.
- Módulos: MOD-07, MOD-08.

## Tarefa e contexto

Trocar o fluxo padrão do atendimento para **Biometria catraca**. Uma entrada
autorizada pela biometria já confirma a passagem acadêmica no backend. A saída
é uma ação de um clique sem foto, credencial do cliente ou identificação da
pessoa. A demonstração funciona com o AcademIA e o CompreFace local.

Leia [AGENTS.md](../../../AGENTS.md), [SPEC](../../../SPEC.md),
[contexto de execução](../00-contexto-de-execucao.md),
[contrato operacional](../00-contrato-operacional.md),
[autorização](../../arquitetura/autorizacao-acesso.md),
[reconhecimento](../../arquitetura/reconhecimento-facial.md),
[frequência e lotação](../../arquitetura/frequencia-lotacao.md) e
[matrículas](../../arquitetura/matriculas.md). ACS-08 redefine o fluxo padrão
da demonstração. Comandos, callbacks e eventos anteriores de ACS-03/05/07
continuam registrados no histórico.

## Escopo e restrições

- `backend/app/modules/access/**` para autorização, registro da passagem local,
  frequência e projeção de lotação. Use as portas de matrícula e identidade
  existentes. Mude `backend/app/main.py` ou composição equivalente somente
  para ligar os contratos necessários.
- `frontend/src/features/{biometrics,attendance,occupancy}/` e a navegação
  relacionada em `frontend/src/app/`. Preserve a URL anterior de reconhecimento
  como destino equivalente.
- Testes em `backend/tests/access/`, testes focais de contrato, componentes e
  `frontend/tests/e2e/access.spec.ts`. Se houver alteração de persistência,
  crie migration reversível e atualize o modelo lógico derivado.
- A demonstração exige reconhecimento real pelo CompreFace. Hardware, processo
  separado da catraca, comandos PowerShell e callback HTTP ficam fora da jornada
  do atendente. Preserve a configuração autorizada do CompreFace dedicado.
- Preserve registros biométricos, permissões, matrículas e recibos. A janela de
  12 horas vale para toda matrícula válida, inclusive a registrada sem
  confirmação financeira conforme RN-24. Mantenha a vigência e os limites
  de acesso. Toda matrícula vigente habilita a avaliação da entrada. Preserve a contingência auditada e aplique a mesma
  janela a qualquer entrada alternativa confirmada no modo acadêmico.

## Implementação e entregáveis

1. Em **Atendimento → Biometria catraca**, disponibilize **Registrar entrada**
   com a foto da tentativa e **Registrar saída** com um clique. O backend
   reconhece, autoriza e, se aprovado, confirma a entrada na mesma operação
   de negócio. Recusa ou indisponibilidade do CompreFace não produz passagem.
2. Conte a janela móvel de **12 horas completas** a partir da última entrada
   confirmada do cliente, com relógio do servidor e registros em UTC. Antes
   do fim da janela, recuse nova entrada, inclusive depois de uma saída. Ao
   completar 12 horas, permita nova tentativa sujeita às demais regras do
   acesso. Use o histórico confirmado como referência quando disponível.
3. Uma entrada válida soma uma pessoa. Uma saída anônima subtrai uma pessoa
   somente se o total for maior que zero. Audite a saída com horário,
   identificador da operação e atendente. Frequência individual mantém entradas
   identificadas e saídas historicamente comprovadas. Para saídas anônimas,
   não atribua pessoa, horário de saída individual ou presença atual presumida.
4. Use a mesma fonte de verdade para a tela, `Lotação atual` e o painel
   administrativo. Preserve o total existente na transição, de modo
   reproduzível e idempotente. Defina o tratamento de comandos legados ainda
   pendentes para evitar dupla contagem. Serialize a validação da janela por
   cliente e a atualização do total. Use idempotência nas duas operações.
5. Exponha REST + JSON + OpenAPI com sessão, perfil, CSRF e respostas claras
   para janela ativa, lotação zero, foto recusada e serviço indisponível. Após
   uma operação bem-sucedida, mostre o total atualizado na mesma tela. Preserve
   a atualização explícita da página de lotação já existente.

## Critérios de aceite

| Caso | Resultado esperado |
|---|---|
| Entrada direta | Nova foto válida, cliente habilitado e matrícula elegível geram uma entrada confirmada e total +1. O teste roda com o simulador externo desligado. |
| Limite de 12 horas | O mesmo cliente falha após sair e em 11h59m59s. Em 12h exatas pode entrar se as demais regras permitirem. Outro cliente elegível não compartilha a janela. |
| Saída em um clique | Com total positivo, registra uma saída anônima e diminui o total em um. Nenhuma imagem ou identidade do cliente é solicitada. |
| Saída com lotação zero | A API recusa a saída com mensagem clara. O total continua zero e nenhuma passagem bem-sucedida é criada. |
| Concorrência e repetição | Dois pedidos simultâneos do mesmo cliente só podem produzir uma entrada. Duas saídas simultâneas com total um só podem produzir uma saída. Reenvio da mesma operação não conta de novo. |
| Segurança e falhas | Papel sem permissão, sessão/CSRF inválidos, rosto desconhecido, matrícula inválida ou provedor indisponível não alteram lotação nem iniciam janela. |
| Consistência e legado | Tela, consulta e painel refletem os eventos confirmados. Recarga preserva o total. Histórico anterior permanece consultável e uma saída anônima não encerra a frequência de uma pessoa escolhida por suposição. |
| Ambiente local | O iniciador continua operável com os serviços habituais. O fluxo manual ocorre no navegador e o ensaio comprova o cadastro/reconhecimento sintético com CompreFace real. |

## Testes, registro e resposta

- Execute testes unitários com relógio controlado para a janela e o limite de
  zero. Execute integração com PostgreSQL de teste para autorização, replay,
  concorrência, transição e preservação do histórico. Valide OpenAPI e DTO JSON.
- Execute testes de componentes e uma jornada no Edge. Demonstre a entrada, a
  saída e a consulta da lotação pelo navegador com o simulador externo parado.
  Separe o ensaio com dublês do ensaio real do CompreFace, em coleção de teste
  com fotos sintéticas. Use os [comandos reais](../../testes/comandos.md) e
  rode lint, tipos, build e `git diff --check`.
- Ao implementar, sincronize os RF/RN afetados, fluxo, contratos, checklist
  M09, prompt mestre e iniciador se necessário. Recompile e confira o SPEC.
  Em caso de falha, corrija apenas o que pertence ao cartão.
- Ao final, siga o AGENTS.md e informe em até oito linhas os arquivos
  alterados, os testes executados, os resultados e as pendências.
