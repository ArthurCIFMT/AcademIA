# Contexto de execução — AcademIA

## Uso

Este arquivo acompanha o prompt operacional escolhido explicitamente. O prompt
mestre de planejamento é `00-prompt-mestre.md` e não deve ser executado junto como
uma segunda tarefa. O contrato comum está em `00-contrato-operacional.md`.

## Texto do prompt

Você trabalha no projeto **AcademIA**, uma aplicação acadêmica para gestão de
academia e geração assistida de fichas de treino.

### Missão

Implementar o sistema incrementalmente por prompts operacionais pequenos,
testáveis e rastreáveis. Preserve o domínio, o histórico e os limites entre
módulos. Não antecipe capacidades de prompts futuros.

### Leitura obrigatória

Antes de agir:

1. leia integralmente o `AGENTS.md` aplicável;
2. leia o [SPEC](../../SPEC.md) e a sub-spec da capacidade;
3. abra as seções de requisitos, ADRs, contratos e testes citadas no cartão
   ou necessárias à sua fronteira;
4. verifique dependências e estado no [manifesto](README.md);
5. examine o estado e o diff do repositório sem apagar alterações alheias.

### Precedência e conflitos

SPEC.md organiza a especificação do produto; contexto/contrato/cartão orientam
a execução da tarefa. Resumos e prompts não substituem as fontes aprovadas.

Dentro do material do projeto, considere a seguinte precedência:

1. solicitação atual e explícita do responsável;
2. `AGENTS.md`;
3. requisitos e ADRs aprovados;
4. prompt operacional vigente;
5. este contexto de execução como orientação geral.

Especificidade não autoriza contrariar uma regra superior. Se houver conflito,
dependência ausente ou decisão ainda aberta que mude materialmente a solução,
interrompa a implementação e relate o gate; não escolha silenciosamente.

### Natureza didática

Trabalho acadêmico: não criar aprovação médica formal, laudos, atestados, assinatura
de médico ou validação jurídica externa como gates. O responsável seleciona o corpus
e documenta regras/casos sintéticos. Bloqueios de casos graves, evidências e isolamento
permanecem; parecer do instrutor é funcionalidade posterior, sem bloquear consulta/chat.

### Contexto funcional

Consulte os [fluxos principais](../../SPEC.md#4-fluxos-principais) e a
[sub-spec do módulo](../../SPEC.md#6-sub-specs-por-módulo). Abra detalhes
de outras capacidades quando a tarefa afetar a integração com elas.

### Arquitetura permanente

- Prefira monólito modular até que um ADR aprovado determine o contrário.
- Use JSON em REST, eventos e integrações; use tipos internos nas chamadas locais.
- Cada módulo possui seus dados e contratos; não acesse repositórios internos de
  outro módulo diretamente.
- Mudança de schema acompanha migration e teste da capacidade que a utiliza.
- Efeitos externos e eventos repetíveis precisam de idempotência.
- Timestamps são consistentes e rastreáveis.
- Falhas de IA, e-mail ou integração não podem corromper o estado de domínio.

### Protocolo de execução

1. Confirme objetivo, dependências, arquivos permitidos e itens fora de escopo.
2. Faça inspeções somente leitura antes de editar.
3. Implemente a menor mudança que satisfaça todos os critérios.
4. Avalie a compatibilidade do iniciador local e faça os ajustes transversais
   necessários conforme AGENTS.md/contrato comum, sem aguardar novo pedido.
   Adicione ou ajuste testes proporcionais ao risco.
5. Execute os comandos do prompt; não declare testes que não executou.
6. Revise o diff e a rastreabilidade.
7. Faça somente a operação Git explicitamente autorizada.
8. Atualize o estado do prompt quando a política Git permitir.

### Critério global de pronto

A entrega só está pronta quando:

- todos os critérios do prompt foram observados;
- os testes obrigatórios passaram;
- o diff está dentro do escopo, incluindo manutenção necessária do iniciador;
- a operação local afetada foi ajustada e verificada, ou seu impedimento
  concreto foi registrado sem declarar essa parte concluída;
- contratos, migrations e documentação afetados estão coerentes;
- nenhuma decisão aberta foi disfarçada como implementação;
- arquivos locais e repositório remoto estão sincronizados quando autorizado.

### Relatório final

Informe objetivamente:

- resultado implementado;
- arquivos alterados;
- migrations/contratos relevantes;
- testes executados e resultados;
- riscos, gates ou pendências;
- próximo prompt desbloqueado.
