# Roteiro para reconstrução por prompts

Em uma reconstrução nova, use o [mapa](../../SPEC.md), os
[prompts operacionais](../prompts/README.md) e as fontes da fase em execução.
Os estados do repositório de origem descrevem a origem. Na reconstrução,
confirme cada entrega por critérios e testes próprios. Para continuar o
repositório atual, preserve as entregas existentes e use o estado do manifesto.

## Preparar a nova execução

- Definir o objetivo: reproduzir o estágio manual já entregue ou executar todo
  o MVP/escopo final especificado.
- Reutilizar [AGENTS.md](../../AGENTS.md) e estabelecer repositório e ambiente.
  Registrar decisões abertas antes da tarefa que depender delas.
- Reutilizar RF/RN/RNF/MRF e IDs de etapas. Não transformar recomendações antigas
  do MER em regras que contrariem decisões posteriores aprovadas.
- Usar uma entrega pequena por prompt. Cada entrega tem dados, serviço, API,
  tela quando prevista, testes proporcionais e documentação.
- Entregar o clone ou um arquivo da revisão pelo Git. Para uma fase, fornecer
  AGENTS, SPEC, sub-spec, cartão e as seções vinculadas de requisitos, contratos
  e testes. Incluir módulos vizinhos só quando o fluxo depender deles.
- Preservar caminhos, IDs e revisões das fontes. Usar o [SPEC compilado histórico](
  https://github.com/ArthurCIFMT/AcademIA/blob/671b7ebca3468bbd57dbacebfb0516bed08b81d6/SPEC.md)
  apenas para conferir o estado da rodada anterior à modularização.
- Separar corpus e dados sintéticos de teste. Download de literatura e pesos,
  credenciais de serviços e serviços locais devem ser provisionados no ambiente.

## Modelo de prompt mestre de planejamento

```text
Tarefa: elaborar o plano de desenvolvimento do AcademIA a partir do SPEC e das fontes da fase.
Não implementar código nesta execução.
Meta: [reproduzir estágio atual / construir MVP / implementar fase explicitada].
Leia a visão geral, fontes/precedência, módulos, fluxos e decisões técnicas.
Identifique requisitos e critérios, dependências, contratos, dados e pendências.
Mantenha backend Python, frontend React/TypeScript, PostgreSQL e fronteiras JSON.
Respeite o escopo acadêmico e as regras de IA, equipamentos, retenção e matrícula.
Saída: arquitetura, módulos, sequência de prompts pequenos com IDs estáveis,
dependências/gates, aceite e testes por etapa, dúvidas materiais e próxima etapa.
```

## Modelo de prompt operacional

```text
Tarefa: implementar [ID — capacidade].
Contexto: SPEC, sub-spec [arquivo], requisitos [IDs], ADRs e contratos pertinentes.
Dependências concluídas: [IDs e evidências].
Escopo permitido: [arquivos/pastas ou equivalentes justificados].
Fora de escopo: [capacidades/áreas que não pertencem à entrega].
Entregáveis: [dados/migration, serviço, API/JSON, tela, testes, documentação].
Critérios de aceite: [cenários observáveis derivados dos critérios aprovados].
Testes: [comandos reais do ambiente e cenários de sucesso, falha e autorização].
Se houver falha, corrigir no escopo; registrar impedimento externo objetivamente.
Não inventar requisito, fonte RAG, resultado de teste ou credencial.
Atualizar especificação afetada/rastreabilidade e registrar evidências.
Git: seguir autorização do responsável para commit/publicação.
Resposta: resultado, arquivos, testes/resultados, pendências e próximo passo.
```

O prompt operacional remete à especificação. A nova IA deve propor refinamento
quando faltar informação material, distinguindo proposta, decisão aceita e teste
executado. A redução de uma tarefa por contexto não elimina seus critérios.

## Decisões e pré-condições do escopo posterior

| Tema | Definido | Falta fechar antes da capacidade dependente |
|---|---|---|
| Reserva de aulas | Agenda básica; capacidade só se reservas forem oferecidas | GATE-07: escopo opcional e regras de reserva/exceção |
| Biometria | [GATE-08](../arquitetura/preparacao-gate-08.md) fechado com CompreFace 1.2.0 e FaceNet. Limiar inicial de similaridade 0,95 | Integração e ensaio do fluxo completo em [ACS-01](../prompts/06-acesso/ACS-01.md "Cadastro e substituição da referência biométrica")/02 |
| Matrícula/acesso | Matrícula pelo atendente sem pagamento obrigatório, limite diário, renovação sem sobreposição e identificação manual sob as mesmas regras | [MEM-01](../prompts/06-acesso/MEM-01.md "Planos e matrícula manual mínima") implementa os planos e as matrículas. [ACS-03](../prompts/06-acesso/ACS-03.md "Motor de autorização de entrada")/04 implementam autorização e alternativa manual |
| Catraca | Entrada biométrica local, janela de 12 horas e saída anônima | [ACS-08](../prompts/06-acesso/ACS-08.md "Biometria catraca e lotação acadêmica"), com legado ACS-03/05/07 |
| Financeiro simulado | GATE-09: simulação local independente da matrícula | Implementar compra simulada e indicadores em [FIN-02](../prompts/08-financeiro/FIN-02.md "Registro local de pagamento de plano")/03 |
| IA/RAG real | Modelos/configuração/corpus iniciais definidos | Provisionar recursos e executar avaliação de relevância, qualidade e latência nos cartões próprios |

Essas pendências não impedem a reconstrução do fluxo manual nem as etapas
independentes do MVP. Não declarar integração real aprovada só por usar mocks.

## Critério de equivalência da reconstrução

A nova implementação deve satisfazer os mesmos critérios de comportamento,
autorização, integridade, retenção e contratos. Não precisa repetir decisões
incidentais do código linha a linha. A reprodução exata de dependências/código
usa o commit e os lockfiles do projeto original.

Rascunho manual aceita até 7 dias e 30 itens/dia, com séries 1–100; o contrato
inicial de geração por IA é mais restrito, conforme a configuração vinculada pela sub-spec de [IA](../specs/ia.md):
até 6 dias, 6 itens/dia e séries 1–10. Os dois limites têm finalidades diferentes.
Uma geração válida precisa passar também pelo contrato de publicação; não ampliar
silenciosamente o limite do gerador para o limite de armazenamento/editor.

Use dados sintéticos para testar instalação, cadastro, designação, onboarding,
prescrição manual, publicação PENDENTE, consulta/exportação, parecer/expurgo,
recursos indisponíveis e isolamento. Para o MVP completo, executar também os
cenários de RAG/IA e [TST-01](../prompts/05-ia-rag/TST-01.md "Aceitação ponta a ponta do MVP") antes de declarar sua conclusão.

## Reformulação visual incremental

Após reproduzir o MVP funcional, executar [UX-01](../prompts/11-experiencia-interface/UX-01.md "Plano visual, mapa de navegação e protótipos")–[UX-09](../prompts/11-experiencia-interface/UX-09.md "Aceitação visual, acessibilidade e regressão integrada") conforme o manifesto e os
cartões versionados. Não tratar CSS/acabamento como consequência automática de
outros prompts. A especificação de experiência traz RNF-19/RNF-20, jornadas,
limites e critérios mensuráveis; UX-01 materializa a referência visual antes da
migração das telas. No repositório atual, UX-09 já concluiu a trilha e o
manifesto indica os próximos cartões elegíveis. Para reproduzir [UX-10](../prompts/11-experiencia-interface/UX-10.md "Identidade visual com fotografias e catálogo de demonstração"), use a
[arte de fundo e as fotos licenciadas](../interface/creditos-de-imagens.md) incluídas
com o frontend. As ilustrações de fundo não trazem pessoas nem texto. As fotos
e ilustrações do catálogo mostram os aparelhos e servem como exemplo para
os 16 itens sintéticos reconhecidos. Priorize sempre a foto cadastrada.

Cada entrega mantém componentes comuns, contratos, autorizações e estados reais.
UX-09 comprova as telas existentes em navegador; telas de módulos posteriores
devem aplicar o mesmo padrão com evidência própria antes da validação final.
Não confundir representação gráfica, implementação e aprovação: reportar quais
foram feitas, com fixtures sintéticas, resultados e limitações. Nenhuma mudança
de MER, banco, políticas clínicas ou fornecedor de IA é exigida pelo redesenho.

## Instalação portátil antes da documentação final

A ordem após a validação nativa é UX-10 → [TRN-05](../prompts/04-treinos/TRN-05.md "Registrar exercícios realizados e consultar histórico") → [INF-05](../prompts/09-infraestrutura/INF-05.md "Imagens portáteis do frontend e backend") → [INF-06](../prompts/09-infraestrutura/INF-06.md "Orquestração local de todos os serviços com Compose") → [INF-07](../prompts/09-infraestrutura/INF-07.md "Aceite da instalação Docker em ambiente limpo") → [VAL-03](../prompts/10-validacao-final/VAL-03.md "Documentação e roteiro de demonstração acadêmica").
TRN-05 acrescenta registro de sessões de treino para o titular e o instrutor
designado. Reproduzir o histórico de execução separado da prescrição e testar
preservação dos registros após a retenção de fichas.
O [ADR-014](../arquitetura/decisoes/ADR-014-docker-compose-local.md) define
imagens separadas para entrega web e monólito Python, serviços/volumes privados,
preparo explícito e aceite em projeto limpo no Docker Desktop para Windows.
O [ensaio pós-VAL-03 em VM WSLc com AVX](../testes/inf07-aceitacao-compose.md#validação-posterior-em-vm-wslc-com-avx)
passou com uma ponte local. Para reproduzir uma entrega anterior, o
manifesto e suas evidências identificam a revisão e as plataformas examinadas.

## Operação local reproduzível durante a evolução

Reproduzir também o início/encerramento local com dois cliques descrito no
[guia do iniciador](../instalacao/iniciar-com-dois-cliques.md). No Windows,
**Instalar AcademIA.cmd** prepara o Compose, e **Iniciar AcademIA.cmd** e
**Encerrar AcademIA.cmd** controlam o uso diário. Os caminhos privados ficam
fora do Git. Reproduza a criação das credenciais de banco, as migrations e
o bootstrap explícito conforme o
[guia de instalação](../instalacao/instalacao-compose.md#instalação-guiada-no-windows).

Manter a compatibilidade desse caminho em cada implementação que afetar a
execução. AGENTS.md e o contrato comum autorizam os ajustes estritamente
necessários ao iniciador, configurações de exemplo, testes e documentação,
sem exigir novo pedido do responsável. Não antecipar serviços de cartões
futuros nem colocar reset/migration/seed silencioso no ato de abrir o sistema.
Alteração do ciclo exige sua verificação; documentação ou etapa sem impacto
registra essa situação sem reexecutar serviços/LLM desnecessariamente.
