# INF-07 — Aceite da instalação Docker em ambiente limpo

## Metadados

- Fase: Validação da instalação portátil antes de VAL-03.
- Estado de execução inicial: BLOQUEADO até concluir dependências.
- Dependências: INF-06, VAL-02.
- Requisitos: RNF-04, RNF-07, RNF-08, RNF-10, RNF-11, RNF-12, RNF-14, RNF-15, RNF-17, RNF-19, RNF-20.
- Módulos: MOD-00–MOD-12 conforme escopo entregue.

## Tarefa e referências

Reproduzir o sistema completo a partir de um clone ou arquivo limpo no
Docker Desktop para Windows, em projetos e volumes Compose dedicados.
Em 07/12/2026, o responsável aprovou esse ambiente para o aceite acadêmico
e transferiu a validação em outra máquina ou VM com AVX por hardware
para depois de VAL-03. Leia
[AGENTS.md](../../../AGENTS.md), [SPEC](../../../SPEC.md), o
[contexto](../00-contexto-de-execucao.md), o [contrato](../00-contrato-operacional.md),
[ADR-014](../../arquitetura/decisoes/ADR-014-docker-compose-local.md),
[aceitação de VAL-02](../../testes/val02-aceitacao-final.md), a
[estratégia de testes](../../testes/estrategia.md) e os
[comandos](../../testes/comandos.md). Preserve a identificação da revisão nativa
testada em VAL-01 e VAL-02. A evidência em Compose é desta rodada.

## Escopo e restrições

- Guias de instalação, documentação de evidências, testes em
  `backend/tests/`, `frontend/tests/e2e/` e configuração Compose de teste.
  Ajustes de empacotamento/Compose só quando indispensáveis à reprodução e
  dentro do que INF-05/06 definiram. Defeitos de domínio retornam ao cartão
  responsável.
- Usar exclusivamente contas, fotos, chaves de teste e volumes identificados
  da rodada. Não usar dados/credenciais preexistentes, gateway real nem
  instalar a aplicação por fora do Compose para contornar a validação.
- Distinguir serviços reais, dublês, simulador e LLM externo em cada evidência.
  Não refazer AI-06 integral por empacotamento. Se credencial gratuita estiver
  disponível, fazer ensaio curto de chat e ficha e registrar modelo/cota sem
  segredos. A instalação deve passar também sem credenciais externas, com
  limitação de IA explícita. Biometria usa CompreFace real para o aceite.
  Plataformas sem ensaio ficam identificadas como não verificadas.

## Entregáveis e critérios de aceite

1. Uma pessoa segue o README a partir de clone ou arquivo da revisão no
   GitHub, com navegador, Docker Desktop e dados de teste isolados. Confirme
   passos executados, revisão, versões de Docker e Compose, arquitetura,
   pré-requisitos, plataforma e resultado do primeiro acesso.
2. Smoke e jornada integrada exercitam login/permissões, convites no Mailpit,
   onboarding, equipamentos/imagens, ficha manual, Assistente/RAG, geração
   controlada, consulta antes do parecer, exercício feito e histórico de
   sessão de TRN-05, revisão do instrutor, matrícula,
   referência e reconhecimento sintéticos no CompreFace, entrada/saída e
   lotação, agenda e painel/financeiro simulado. Conferir isolamento, falha
   de provedor, REST/OpenAPI e caminhos móveis afetados.
3. Recriar serviços preserva volumes, schema, registros, índice e fotos.
   Repetir migrations/seeds quando aplicável e verificar recuperação a partir
   de backup sintético em volumes novos. Rotas privadas e portas internas
   continuam restritas. Encerrar preserva o modo nativo e seus dados.
4. Documentar comandos de início/encerramento, preparação, backup/restauração,
   configuração e credenciais fornecidas pela própria instalação. Informar
   resultados efetivos, limites de plataforma e defeitos remanescentes.
   Liberar VAL-03 somente quando os critérios obrigatórios passarem.

## Testes e registro

INF, BE/INT/API/FE afetados, E2E apontado para serviços Compose de teste,
Qdrant/E5 e CompreFace reais, mais DOC/SPEC/diff. Validar os mecanismos
atuais de envio de foto no navegador com dados sintéticos e registrar
formatos, persistência e rejeição. Não contar suíte nativa como teste
do Compose. Seguir GATE-05 e responder em até oito linhas.
