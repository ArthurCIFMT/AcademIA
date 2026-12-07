# Contrato comum dos prompts operacionais

Cada cartão operacional incorpora este contrato por referência. Ele evita repetir
as mesmas instruções em dezenas de arquivos. Sua leitura é obrigatória.

## Leitura e pré-condições

Leia AGENTS.md, o mapa [SPEC](../../SPEC.md), a sub-spec da capacidade,
o contexto e o cartão. Consulte as seções de requisitos, ADRs, contratos
e testes pertinentes. Leia o modelo lógico quando afetado. FND-01/FND-02
antecedem sua criação em FND-03. Confirme dependências e gates no
[manifesto](README.md). Cartões futuros ficam BLOQUEADOS até terem
dependências concluídas.

## Escopo e entregáveis

Altere os caminhos indicados pelo cartão e, quando necessário, os do escopo
transversal do iniciador autorizado abaixo. Em cada capacidade de domínio,
entregue migration pertinente, contratos REST/JSON, serviço de aplicação, testes e
documentação. Inclua a tela quando indicada; API pronta não comprova tela pronta.
Use as convenções e caminhos definidos no scaffold/ADRs; registre ajuste equivalente
de caminho antes de editar se a estrutura adotada diferir da prevista.

São permitidas também atualizações diretamente afetadas em docs/arquitetura/,
docs/testes/ e no manifesto. Lockfiles, configuração e dependências podem mudar
somente se essenciais à entrega e com justificativa. Não antecipe outro módulo.
Quando o cartão configurar ou ampliar comandos de teste, é permitida a atualização
restrita da seção Comandos de AGENTS.md; isso não autoriza mudar outras regras.

## Escopo transversal: compatibilidade do iniciador

Toda implementação avalia a compatibilidade de Iniciar AcademIA.cmd e
Encerrar AcademIA.cmd com a entrega. Quando afetados, sua manutenção, script,
configuração de exemplo, testes e fontes diretamente relacionadas estão incluídos
na tarefa por autorização permanente em AGENTS.md, mesmo sem listagem no cartão.
Não aguardar outro pedido para corrigir um comando ou serviço que a etapa tornou
incompatível. Aplicar o [contrato completo](../instalacao/iniciar-com-dois-cliques.md#manutenção-permanente-entre-implementações).

A exceção é restrita à operação local necessária: não amplia o escopo de domínio,
instala serviços futuros, substitui configuração privada ou altera gates/ADRs.
Cartões exclusivamente documentais não exigem mudar código ou iniciar serviços.

## Critérios e testes

Os cenários do cartão são mínimos e complementam os critérios completos dos RF/RN.
Consulte a [estratégia](../testes/estrategia.md) para os códigos dos conjuntos
e os [comandos vigentes](../testes/execucao.md) para executá-los. Os cartões
indicam os comandos específicos e o registro conserva as evidências por etapa.
Código de conjunto de testes não é comando de terminal. Não declare
sucesso se um comando estiver pendente ou se faltou serviço externo necessário.

Acrescente testes aos comportamentos alterados. Execute somente suites pertinentes,
lint/tipos/build afetados e git diff --check. Integração usa PostgreSQL real de teste
quando há persistência; testes unitários de portas usam doubles controlados.
Métricas da IA requerem dados de avaliação rotulados; um JSON válido não comprova
que o treino é adequado. Use dados sintéticos e não publique credenciais.

## Proporcionalidade acadêmica

Não exigir laudo, aprovação médica profissional ou validação jurídica externa para
implementar ou demonstrar o MVP. Corpus/casos são revisados tecnicamente pelo
responsável do projeto, sem comitê externo. Regras funcionais de bloqueio/evidência
e permissões permanecem; parecer do instrutor não equivale a autorização médica.

## Interrupção e decisões

Suspenda apenas a parte dependente de gate aberto, contrato ausente ou conflito
material. Informe a informação exata que falta. Adaptação rotineira já autorizada
não requer novo aceite. Não substitua serviço obrigatório por mock no aceite real.
Não invente regras clínicas, fontes ou parâmetros financeiros para destravar o fluxo.

## Atualização de dados

Mudança aprovada de comportamento atualiza a fonte da especificação, seus
critérios/contratos e a rastreabilidade, conforme o
[protocolo do SPEC](../../SPEC.md#9-protocolo-de-alteração-e-manutenção).
Mantenha a sub-spec e os cartões afetados coerentes. Ajuste o mapa
quando mudarem navegação, decisões gerais ou estágio. Rode a verificação
documental.

Respeite ownership entre módulos. Inclua migration para novos invariantes, sem
alterar migrations aplicadas. Atualize também o modelo textual e dicionário quando
o requisito mudar. Não apague o MER original. Conteúdo publicado/histórico é
imutável; exclusões seguem retenção de RF-17/RF-35 sem perder auditoria ou execuções.
Parecer profissional não condiciona consulta/chat das versões retidas. Equipamentos
disponíveis restringem novas prescrições e saída ao usuário deve ser em português.

## Git e relatório

Siga GATE-05 e a autorização da conversa vigente. Um prompt não concede permissão
genérica para merge, force-push ou apagar trabalho alheio. Use commit coeso por
entrega e confirme a sincronização local/remota quando autorizada.
Registre ID, arquivos, comandos reais, resultados, pendências e commit/evidência
no manifesto. Não marque CONCLUIDO quando um critério obrigatório não foi testado.
O relatório final segue AGENTS.md e registra a avaliação do iniciador quando
a implementação impactar a execução local. Testes do ciclo de abertura e
encerramento acompanham mudanças desse ciclo; falhas não são omitidas.
