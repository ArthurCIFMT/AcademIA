# VAL-02 — Aceitação e regressão final

Rodada de 06/12/2026 sobre a base `07a9ec8`. Windows, Python 3.12.16,
Node 24 e Microsoft Edge 158.0.4370.61. A validação usa contas e imagens
sintéticas, PostgreSQL de teste e uma cópia isolada dos fontes. As saídas
com sessões, imagens e dados de teste ficam no diretório privado da rodada.

## Escopo e rastreabilidade

| Fluxo | Critérios verificados | Ensaios |
|---|---|---|
| Identidade, pessoas e onboarding | RF-01–RF-14, RF-34, RN-01–RN-05, RN-11 | Sessão, papéis, consulta alheia, CSRF, designação, convite, recuperação, rascunho e idade. |
| Fichas e equipamento | RF-15–RF-17, RF-19, RF-32–RF-33, RF-35, RF-38, RN-37 | Criação manual, retenção, parecer, histórico, exportação, recurso indisponível e continuidade com IA indisponível. |
| Dúvidas, triagem e geração | RF-15, RF-18–RF-19, MRF01–MRF15 | Recuperação com E5 e Qdrant, evidências, isolamento, saúde desconhecida e grave, replay e troca de provedor por cota. |
| Biometria, matrícula e lotação | RF-20–RF-25, RF-31, RF-36–RF-37, RN-06–RN-10, RN-24, RN-35–RN-36 | Seleção da foto, referência, vínculo da entrada ao cliente, saída anônima, janela de 12 horas, concorrência e consistência da lotação. |
| Financeiro, agenda e painel | RF-26–RF-30, RN-22, RN-25, RN-28 | Registros financeiros simulados, correção e histórico, recibo ao titular, indicadores e agenda. |
| Qualidade e operação local | RNF-07, RNF-14, RNF-19, RNF-20, RN-32–RN-33 | Dependências bloqueadas, migrações, restauração, viewport, teclado, contraste e inicialização isolada. |

## Interface e infraestrutura

- A matriz visual usou a SPA real com respostas HTTP sintéticas no Edge.
  Passaram 17 rotas em 320, 390, 768 e 1440 CSS px, ampliação a 200% em
  320 e 390 px, foco e teclado. Os dez pares de cores medidos atingiram seus
  limiares. A inspeção da agenda e da ficha ampliada mostrou que, a 320 px
  com texto a 200%, os atalhos móveis de treino e Assistente quebram palavras
  em várias linhas. Registra-se esse problema de legibilidade em RNF-19/RNF-20,
  mesmo com a ausência de rolagem horizontal.
- Instalação limpa a partir dos lockfiles com `uv sync --locked --offline`
  e `npm ci --offline`. A revisão 0031 foi aplicada duas vezes, mantendo
  43 tabelas e 77 FKs. O dump sintético foi restaurado em um terceiro banco
  e comparado com a origem.
- O primeiro ensaio de infraestrutura ainda consultava o healthcheck do
  simulador legado. Dois ciclos com a configuração de [ACS-08](../prompts/06-acesso/ACS-08.md "Biometria catraca e lotação acadêmica") passaram no
  reteste. Conferiram site, proxy, OpenAPI, Mailpit, sessão protegida,
  persistência e liberação das portas. O iniciador segue compatível.
- Ruff, formato, mypy e os 21 testes do iniciador passaram.

## Comandos da rodada

Os [comandos reais](comandos.md), o [guia de aceitação](aceitacao-mvp.md)
e o [prompt VAL-02](../prompts/10-validacao-final/VAL-02.md) definem os
pré-requisitos e os limites. No Windows, os executáveis dos ambientes
instalados pelos lockfiles substituíram os wrappers equivalentes.


Para a suíte ampla, em `backend/`, com `ACADEMIA_TEST_EMBEDDINGS_REAL=1`
e `ACADEMIA_E2E_ACCESS=1`, usando o banco dedicado de teste:

```powershell
& .venv/Scripts/python.exe -m dotenv -f ../.env run -- .venv/Scripts/python.exe -m pytest -o addopts= -p no:cacheprovider --tb=short -q
```

A execução acima abrange BE, INT, API, DB e recuperação RAG. SMTP, IA real
e CompreFace real têm ensaios próprios, com a caixa e o serviço de ensaio
dedicados. Para o E2E no ambiente limpo, `ACADEMIA_E2E=1` e
`python -m tests.acceptance --output <diretório novo>` exercitam o MVP.
Para a jornada adicional, use `ACADEMIA_E2E_ACCESS=1` e
`pytest -o addopts= -s tests/access/test_browser_access.py`.
A matriz visual usa `node docs/interface/verificar-ux02.cjs <build> <capturas>`.
Os ensaios de IA seguem `python -m tests.ai.evaluation --mode deterministic`
e `--mode real`, cada um com sua pasta de saída nova.

## Resultados das jornadas

| Execução | Resultado |
|---|---|
| MVP no Edge | A primeira rodada passou em 7/8. O roteiro E2E-08 procurava o campo de endereço antes de abrir o formulário. O roteiro atualizado passa em 8/8 com as ações de adicionar e alterar por teclado, endereço persistido nos dois papéis e rollback confirmado. |
| Componentes do frontend | 169/171 na primeira rodada, com dois limites de tempo sob concorrência. Os dois arquivos foram repetidos isoladamente e passaram em 9/9. ESLint, TypeScript e build passaram. |
| Integração focal INF | 94 verificações passaram na primeira rodada. A medição de layout da jornada adicional da catraca falhou e o roteiro passou a medir os dois elementos no mesmo layout. No reteste, a jornada inteira passou no Edge, incluindo a saída por teclado, lotação 0 → 1 → 0, nova entrada recusada e recibo restrito ao titular. |
| Mailpit | As três verificações focais passaram, incluindo recuperação de senha e prevenção de mensagens duplicadas. O navegador também exerceu convites e recuperação. |

As jornadas do Edge usam PostgreSQL e navegador reais. A chave do provedor
é removida do executor do MVP. A jornada adicional usa dublê facial e o
simulador externo de catraca desligado, com imagens JPEG e PNG sintéticas.

## Backend, recuperação e provedores reais

- Suíte ampla BE/INT/API/DB/RAG: 725 aprovados, 12 pulados e duas falhas.
  A asserção antiga do catálogo esperava 19 PDFs. O teste passou a conferir
  os manifestos versionados e o reteste passou com 37 PDFs, sendo 24 no
  corpus inicial e 13 em reserva. A regressão continua verificando
  idempotência e preservação da revogação.
- O benchmark [RAG-05](../prompts/05-ia-rag/RAG-05.md "Recuperação, citações e avaliação vetorial"), com E5 local, Qdrant e PostgreSQL reais, aprovou
  28 consultas em uma amostra de sete trechos, com recall@5 e abstenção de
  100%. A busca teve p95 de 3,47 ms nessa amostra. O teste adicional com
  o acervo ampliado passou as quatro perguntas aeróbicas, mas recuperou
  candidatos para a consulta fora do domínio sobre implementar um compilador
  (`fora-2`). O mesmo falso positivo ocorreu no reteste. A falha é da
  recuperação e o caso não fez uma chamada ao LLM.
- IA determinística: 143 testes de backend e suíte de frontend aprovados
  pelo executor. Este resultado cobre regras, estados, integração e
  recuperação local com cenários sintéticos e respostas LLM controladas.
- IA real com Groq GPT-OSS 120B: cinco casos executados em sete chamadas.
  Foram três dúvidas com referências, uma ficha inicial e uma adaptação.
  Os cinco passaram na verificação automática e na revisão técnica das
  fontes consultadas, vinculada ao hash da execução. A consolidação ficou
  aprovada para a amostra, sem chamadas adicionais. O caso de compiladores
  continua fora desta amostra e falhou no teste de recuperação separadamente.
- CompreFace real: três testes aprovados na coleção de ensaio, com cadastro
  e substituição, reconhecimento e vínculo da entrada ao cliente sintético.
  As referências do ensaio foram removidas após os testes. A API externa
  fictícia e o hardware ficam fora da jornada padrão exercitada.
- Capturas privadas da jornada adicional a 375 px: lotação atual, saída
  da catraca com foco, recibo e painel. Também foi capturado o painel
  a 1280 px. A inspeção visual confirmou a separação entre entrada e saída,
  a indicação de valores simulados e a leitura dos gráficos no celular.

## Pendências da rodada inicial

- MRF02/RF-18: a recuperação com o acervo amplo tratou a consulta sobre
  compiladores como suportada. O limite e a seleção dos candidatos precisam
  de correção no módulo responsável. O teste de regressão permanece ativo.
- RNF-19/RNF-20: a navegação móvel perde legibilidade em 320 px com fonte
  a 200%, dividindo os rótulos “Meus treinos” e “Assistente” em fragmentos.
  O comportamento está registrado na captura `ficha-320-ampliada.png`.
Os dois achados ficaram pendentes na rodada inicial e foram verificados no reteste.

## Reteste do cartão 21

O [cartão 21](../prompts/testes-e-correcoes/21-pertinencia-rag-menu-val02.md)
trata as duas pendências da rodada inicial. Na calibração com PostgreSQL,
Qdrant e E5 local, o acervo de 190 trechos continha 173 para dúvidas.
Foram medidas 50 perguntas e o maior score de cada pergunta teve as
seguintes faixas: 0,766 a 0,832 nas 15 de outros domínios, e 0,858 a 0,929
nas 35 cobertas. O chat passou a aplicar o piso 0,845, preservando limiares
configurados mais altos. As faixas são evidência da amostra usada.
A decisão usa a busca existente, sem chamada externa adicional.

A regressão visual reproduziu a quebra dos atalhos a 320 px no layout
anterior. A grade ajusta o número de colunas à largura e ao tamanho do
texto. No menu aberto, o espaçamento lateral mantém mais área para os
rótulos. O ensaio mede palavras inteiras e confere Tab, foco visível,
Escape e ausência de rolagem horizontal, com texto a 200%.

### Resultados do reteste

- **79 testes de backend e integração passaram**, incluindo o acervo integral,
  a comparação RAG-05, os contratos de chat e a jornada de imagens, matrícula,
  catraca e lotação no Edge com backend real e reconhecimento controlado.
  O seletor de perfil confirmou JPEG/PNG, cancelamento, retorno de foco,
  persistência após recarga e recusa do arquivo inválido.
- O acervo integral forneceu evidência nos 35 casos cobertos e se absteve nos
  15 casos fora do domínio, incluindo três formulações sobre compiladores.
  Rosca bíceps e sua paráfrase, esteira, leg press e as outras dúvidas da amostra
  mantiveram fontes. No benchmark separado de sete trechos, recall@5 e abstenção
  permaneceram em 100%, com p95 de busca de 3,07 ms nessa amostra.
- **17 rotas no Edge 158.0.4370.61** passaram em 320, 390, 768 e 1440 px.
  A verificação do menu ampliado passou em 320 e 390 px, incluindo atalhos,
  rótulos longos, foco e retorno por Escape. A inspeção da captura de 320 px
  confirmou a navegação em uma coluna. As 26 capturas ficaram locais.
- **171 testes de frontend passaram** na repetição em série, após um timeout
  transitório no teste de planos na rodada simultânea com o backend.
  ESLint, TypeScript, build, Ruff, mypy, DOC, SPEC e diff passaram.

A amostra com LLM real e a confirmação com CompreFace real são as evidências
da rodada inicial. O reteste da correção não consumiu cota de LLM.
O iniciador e os serviços seguem compatíveis com a configuração local.
Os critérios pendentes foram atendidos. VAL-02 está concluído e [VAL-03](../prompts/10-validacao-final/VAL-03.md "Documentação e roteiro de demonstração acadêmica")
está pronto segundo o manifesto.
