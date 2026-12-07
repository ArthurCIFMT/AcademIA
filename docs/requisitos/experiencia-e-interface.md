# Experiência, navegação e qualidade visual

Status: [aceite visual das telas existentes concluído em UX-09](../testes/ux09-aceite-visual.md),
com [referência visual](../interface/README.md) definida em [UX-01](../prompts/11-experiencia-interface/UX-01.md "Plano visual, mapa de navegação e protótipos").
A [base visual foi aplicada em UX-02](../interface/componentes.md) e a
[navegação por perfil e telas de acesso em UX-03](../interface/navegacao-e-acesso.md).
Solicitação do responsável em
2026-11-19, após a revisão manual do MVP. Complementa RNF-14, RNF-19 e RNF-20.

## Objetivo e limites

Entregar um site de academia com aparência consistente, legível e organizada,
adequado a clientes no celular e às operações de instrutores e funcionários.
O fluxo deve explicar o próximo passo e preservar os controles de segurança.
O caráter acadêmico não dispensa qualidade de apresentação ou clareza de uso.

A reformulação é incremental, com React/TypeScript/Vite e contratos existentes.
Não muda schema, backend, permissões, triagem, prompts internos da IA, modelos,
corpus, publicação, parecer posterior, retenção ou quantidade de chamadas.
A edição de endereço e foto própria está disponível em **Meu perfil** para o
titular da conta.
Matrícula, biometria, agenda, dashboard e financeiro só ganham navegação quando
suas funcionalidades existirem. Dados demonstrativos vêm de fixtures sintéticas,
com origem identificável. O [UX-10](../prompts/11-experiencia-interface/UX-10.md)
usa uma arte de academia vazia na página inicial e no acesso. Os 16 itens do
catálogo inicial têm uma foto licenciada ou uma ilustração do aparelho, sem
pessoas. Essas imagens em WebP têm rótulo **Imagem ilustrativa** e dependem
do ID, nome e categoria originais do item sintético. A foto cadastrada tem
prioridade. Sem correspondência, exibir **Foto não cadastrada**. Se a imagem
selecionada falhar, exibir **Foto indisponível**. Os
[créditos e licenças](../interface/creditos-de-imagens.md) acompanham a distribuição.
Essas imagens não alteram a disponibilidade dos equipamentos.

## Direção visual e arquitetura de informação

A interface vigente usa tema escuro único nas áreas públicas e autenticadas.
O fundo é quase preto com tonalidade verde, os painéis são grafite e o verde-lima
destaca ações e navegação. Os mesmos tokens dão cor aos menus, formulários,
avisos, catálogos, indicadores e telas de IA. O navegador usa
`color-scheme: dark` e o verde de marca nos controles nativos.

| Elemento | Especificação visual vigente |
|---|---|
| Fundo e superfícies | Fundo `#0b100d`, cabeçalho e menu `#0e1611`, painéis `#141e17`, superfície elevada `#1b2a20`, campos `#0f1712`. Degradês discretos valorizam a entrada pública, o painel de acesso e os indicadores administrativos. |
| Texto e tipografia | Texto principal `#edf4ee`, secundário `#adbdb0`. Fonte do sistema com base de 16 px, altura de linha 1,55 e títulos responsivos em peso forte. |
| Marca e ações | Verde-lima `#b5f53d`, hover `#cbfb70`, texto sobre o verde `#142008`. Ação principal preenchida, secundária neutra contornada e links de conteúdo sublinhados. |
| Navegação | Seção ativa com texto verde-lima em negrito, faixa lateral de 3 px e fundo `#253818`. Papel ou perfil ativo usa sublinhado interno. Menu móvel recolhível preserva o mesmo destaque e a seção atual aparece no resumo. |
| Campos e foco | Bordas decorativas `#304336`, bordas de controles `#738b78` e foco `#d3ff86` com contorno de 3 px e afastamento de 3 px. |
| Estados | Sucesso usa verde-lima em `#253818`. Aviso e conflito usam `#ffd68a` em `#342815`. Erro e ação destrutiva usam `#ffb9b8` em `#371e22`. Estados incluem rótulos ou mensagens. |

A entrada pública tem título amplo, arte sem texto sobre fundo escuro e
**Entrar** como ação principal. No celular, use o recorte compacto da mesma
ilustração. Na tela de login, mantenha a arte fora do formulário. A área logada usa separação
visual entre navegação e conteúdo, com espaçamento em múltiplos de 4 px,
raios de 0,6–1 rem e largura de conteúdo de até 72 rem.
Os [tokens CSS](../../frontend/src/styles/tokens.css) centralizam a paleta, sem
fontes remotas ou conteúdo de terceiros. A referência clara de UX-01 permanece
como registro do protótipo original.

No desktop, usar estrutura com navegação lateral, cabeçalho discreto e conteúdo
principal; no celular, navegação compacta acessível sem cobrir conteúdo/ações.
A navegação informa seção ativa, rótulos em português e caminho de retorno.
Papéis acumuláveis mantêm suas permissões reais: alternar a área de trabalho não
altera papéis. Links de acesso direto continuam funcionando. Não tratar menu
oculto como autorização. A curadoria técnica RAG permanece oculta por padrão.

| Área | Organização proposta, somente para capacidades existentes |
|---|---|
| Cliente | Meus treinos; Assistente; Meus dados de treino (onboarding); equipamentos; agenda de aulas; conta/sair. |
| Instrutor | Meus clientes; fichas e editor manual; revisões pendentes; avaliações; catálogo autorizado. |
| Atendente | Clientes e convites; outras operações apenas quando seus módulos forem entregues. |
| Administrador | Clientes; funcionários; designações; equipamentos; exercícios; gestão da agenda. Indicadores somente com [DSH-01](../prompts/07-complementares/DSH-01.md "Dashboard administrativo base") entregue. |

Os rótulos podem ficar mais naturais, sem prometer alteração de dados inexistente.
O formulário de convite já pode abrir em página dedicada fora dos menus da conta,
na mesma aplicação. Não migrar dados de saúde para Google Forms ou outro provedor.

## Fluxos prioritários

Onboarding: etapas identificáveis de objetivos/rotina, dados físicos, saúde e
revisão; salvar/retomar e navegar sem descartar campos. Preservar a distinção
entre ausente, null, negativa explícita e desconhecido, os campos condicionais e
a confirmação de atualização. Um passo visual não equivale à conclusão no servidor.
Não salvar dados clínicos em localStorage, URL, analytics ou capturas com dados reais.

Assistente: uma entrada de navegação com ações identificáveis para tirar dúvidas,
gerar treino e solicitar adaptação. A apresentação pode reunir as telas, mas chat
informativo, geração e adaptação continuam usando seus contratos separados.
Chat usa RAG e resposta limitada às evidências; a ficha vem do LLM com validação
do backend. Conversar não dispara treino. Geração/adaptação exigem ação explícita,
onboarding pertinente e confirmação já prevista no fluxo. Não acrescentar chamadas
de LLM por navegação, abertura de tela, atualização, render ou efeito React.

Mostrar mensagem do cliente/resposta, fontes legíveis com título/página, estado
salvo e distinção entre insuficiência, bloqueio, falta de evidência, quota e falha.
Usar somente estados reais: sem progresso percentual ou etapas inventadas.
Consultar estado não é reenviar pedido. Nova tentativa é explícita, com nova chave;
mesma solicitação preserva o resultado anterior. Arquivos, hashes e termos de
infraestrutura ficam fora do fluxo comum, salvo detalhe necessário ao usuário.

Treinos: organização por dia, exercício, recurso, séries, repetições e descanso;
histórico e parecer legíveis no celular. Ficha PENDENTE ou REJEITADA permanece
consultável conforme o domínio; expurgo, recursos indisponíveis e fontes revogadas
não são escondidos nem restaurados visualmente. Instrutor conserva criação manual,
revisão posterior, autoria, confirmação de publicação e tratamento de conflitos.

## Critérios verificáveis de qualidade

| Critério | Aceite esperado |
|---|---|
| Consistência | Mesmos tokens e componentes para botões, campos, avisos, cards e navegação; sem estilos locais contraditórios ou links repetidos substituindo estrutura. |
| Hierarquia | Título e finalidade claros, ação principal identificável e ações destrutivas diferenciadas; rótulos descrevem o efeito da ação. |
| Responsividade | Conferir larguras 320, 390, 768 e 1440 CSS px; sem perda de conteúdo/ações ou rolagem horizontal da página. Tabela genuinamente bidimensional pode usar região própria com acesso por teclado. |
| Ampliação | Texto ampliado a 200% permanece utilizável; verificar também redistribuição a 320 CSS px. A grade móvel empilha atalhos e opções quando a largura é insuficiente para as colunas. Validar palavras inteiras, foco e ausência de rolagem horizontal no menu. Não alegar que zoom 200% sozinho comprova reflow. |
| Contraste | Texto comum pelo menos 4,5:1; texto grande pelo menos 3:1. Estados não dependem só de cor e são identificáveis por texto/ícone acessível. |
| Toque | Ações principais com alvo de pelo menos 44×44 CSS px, meta do projeto; outros controles respeitam 24×24 ou as exceções/espaçamentos da WCAG. Não confundir os dois critérios. |
| Teclado | Ordem coerente, foco visível, rótulos associados, link para conteúdo; menus e diálogos fecham adequadamente e devolvem foco, sem aprisionamento indevido. |
| Formulários | Obrigatoriedade e erros ligados ao campo; resumo de erro quando necessário; erro de rede preserva edição e não comunica gravação sem confirmação. |
| Estados | Carregamento, vazio, sucesso, falha, falta de permissão e conflito são distinguíveis; ações duplicadas não surgem por interação repetida. |
| Privacidade | Detalhes de saúde restritos ao fluxo autorizado; nomes de exemplo nas capturas. Logout/inativação não deixam conteúdo protegido exposto por navegação. |
| Conteúdo | Português consistente, sem IDs técnicos como título principal e sem indicadores ou funcionalidades simulados apresentados como reais. |
| Evidência visual | Capturas reais antes/depois, viewport, rota, perfil e cenário documentados; verificação em navegador com fixtures. Testes de DOM e imagens geradas não substituem inspeção do aplicativo. |

Critérios selecionados com referência à WCAG 2.2; não constituem declaração de
conformidade integral, certificação ou exigência jurídica externa para o projeto.
Fontes: [contraste](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html),
[reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) e
[alvos](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html).

## Execução e manutenção

UX-01 a [UX-09](../prompts/11-experiencia-interface/UX-09.md "Aceitação visual, acessibilidade e regressão integrada") estão no [manifesto](../prompts/README.md). Executar um cartão por
vez, começando por UX-01. Esta evolução pode preceder os demais módulos pós-MVP;
não depende de Docker, biometria, pagamentos ou contratação de ferramenta visual.
Cada novo módulo posteriormente entregue aplica os mesmos componentes e critérios.
UX-09 verifica o conjunto atual; módulos posteriores ainda exigem seus próprios
testes e revisão visual. A validação final do projeto considera esse acabamento.

[Plano de testes](../testes/reformulacao-visual.md). Consulte os
[protótipos e a linha de base de UX-01](../testes/ux01-referencia-visual.md).
Atualizações entram nesta fonte, nos cartões afetados e no SPEC gerado,
preservando RF/RN/MRF e o MER.

## Prompts citados

- [Tokens visuais e componentes comuns acessíveis (UX-02)](../prompts/11-experiencia-interface/UX-02.md)
- [Navegação por perfil e telas de acesso (UX-03)](../prompts/11-experiencia-interface/UX-03.md)
