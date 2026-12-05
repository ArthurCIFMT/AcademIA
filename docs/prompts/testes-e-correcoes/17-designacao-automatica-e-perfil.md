# 17 — Designação automática, transferência e Meu perfil

**Estado: CONCLUÍDO.** Depende de PES-03 e das bases de endereço e foto
privada entregues pelos cartões 03 e 08. Trata a falha M06 e
melhora a apresentação do perfil próprio.

[Evidências da execução](../../testes/comandos.md#revisão-17--designação-automática-e-perfil).

## Tarefa e referências

Vincular automaticamente clientes elegíveis a instrutores ativos. Permitir
transferências auditadas na área do instrutor e melhorar a apresentação de
**Meu perfil** para os quatro papéis. Leia [AGENTS.md](../../../AGENTS.md),
[SPEC](../../../SPEC.md), o [contrato operacional](../00-contrato-operacional.md),
[RF-34](../../requisitos/requisitos-funcionais.md#rf-34--designar-instrutor-responsável-ao-cliente),
[designações](../../arquitetura/designacoes.md),
[autorização](../../arquitetura/autorizacao.md),
[perfil próprio](../../arquitetura/clientes.md#perfil-próprio),
[interface](../../requisitos/experiencia-e-interface.md) e
[checklist manual](../../testes/checklist-manual-final.md#jornada-principal).
As referências descrevem a situação inicial. Atualize RF-34 e a política de
designação ao entregar o comportamento deste cartão.

## Escopo e restrições

- Backend em `backend/app/modules/assignments/`, integração com cadastro e
  ativação em `backend/app/modules/people/` e permissões/registro de rotas
  diretamente afetados. Reuse o serviço de designações e a auditoria. Mantenha
  a constraint de um vínculo vigente por cliente e os controles de vigência.
- Frontend em `frontend/src/features/{assignments,clients,profile}/` e nas
  rotas e navegação relacionadas. Use estilos e componentes do tema no perfil,
  com campos agrupados, foto privada ou iniciais e ação de salvar endereço.
  Preserve os contratos de perfil próprio, edição pelo titular e foto privada.
- Limite testes e documentação às operações acima. Preserve o acesso
  administrativo vigente e a criação/consulta de fichas, o onboarding, a IA
  e as regras de matrícula. Instrutores fora da designação só recebem os
  dados mínimos para realizar a troca.

## Critérios de aceite

| Cenário | Resultado esperado |
|---|---|
| Novo cliente com instrutores ativos | O cadastro vincula ao instrutor com menos vínculos vigentes, com desempate estável. Exibe o responsável após gravar e o cliente aparece em **Meus clientes** para ele. |
| Cliente elegível sem vínculo | A mesma regra vale para clientes já cadastrados sem instrutor. Se não houver instrutor ativo, cadastro e convite funcionam, e os pendentes são atribuídos quando um instrutor se torna disponível. Vínculos existentes não são redistribuídos automaticamente. |
| Transferência por instrutor ativo | **Transferir cliente** permite selecionar cliente e novo responsável ativo, inclusive quando o autor da troca não é o instrutor atual. A confirmação identifica responsável atual e destino. A API valida sessão, papel, elegibilidade e vínculo esperado. Cliente, atendente sem papel de instrutor e instrutor inativo não adquirem permissão de transferência. |
| Troca simultânea ou repetida | A troca encerra o vínculo anterior e abre o novo na mesma transação. Um pedido concorrente com vínculo superado recebe conflito. Repetição para o mesmo responsável preserva o vínculo. O banco mantém no máximo um vínculo vigente. |
| Histórico e acesso profissional | O registro identifica cliente, instrutor anterior quando houver, destino, data e autor ou origem automática. Após transferir, o antigo responsável perde acesso profissional e o novo passa a tê-lo. A consulta de transferência não retorna ficha, endereço ou dados de saúde. |
| Perfil no computador e no celular | Cliente, atendente, instrutor e administrador abrem o perfil próprio. Dados pertinentes são legíveis, foto mantém proporção ou mostra iniciais, o endereço persiste após recarga, e a página funciona por teclado e em largura de 390 px. |

## Testes e entrega

Em `backend/`, com PostgreSQL de teste:

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' tests/assignments/test_assignments.py tests/people/test_clients.py tests/authorization/test_access.py
```

Em `frontend/`:

```powershell
npm test -- src/features/assignments/AssignmentPages.test.tsx tests/auth/session.test.tsx
npm run typecheck
```

Acrescente regressões para cadastro, elegibilidade, fila sem instrutor,
transferência concorrente, auditoria e permissões. Refaça M04, M06 e a parte
de perfil de M10 no navegador com contas sintéticas e duas sessões. Confira
que o novo responsável pode publicar ficha manual e o cliente pode consultá-la.
Atualize a arquitetura de designações, RF-34, a matriz de autorização, o
checklist e a SPEC. Registre comandos, evidências e pendências no índice,
conforme AGENTS.md.
