# UX-10 — Arte de fundo e fotos de equipamentos

Verificação em 06/12/2026 no Microsoft Edge 158.0.4370.61, com dados e contas sintéticos.
Os ativos são dois recortes da mesma ilustração original de academia vazia
e dez fotos licenciadas que mostram apenas equipamentos. Em seis dos
dezesseis itens do seed permanece o estado de foto ausente até cadastro.
O conjunto ocupa 424.986 bytes, antes da contagem dos créditos. Confira
[origens, licenças, adaptações e instrução de geração](../interface/creditos-de-imagens.md).

| Verificação | Resultado |
|---|---|
| Matriz visual | 19 rotas em 320, 390, 768 e 1440 px. Revisados teclado, toque, reflow e texto a 200% em 320 e 390 px. Entrada e login permanecem utilizáveis com a arte indisponível. |
| Contraste | Relação mínima medida nos textos sobre o fundo da entrada, com limiar de 4,5:1. 320 px (9,14:1) · 390 px (9,47:1) · 768 px (4,76:1) · 1440 px (9,69:1). No mostruário, textos, controles e foco cumpriram seus limiares. |
| Catálogo | Foto cadastrada carregada da API, foto de exemplo com rótulo, foto ausente e aviso de indisponibilidade exercitados também na área do cliente. Fixtures HTTP na matriz visual. |
| Envio e persistência | E2E-01 abriu o seletor da tela, cancelou, selecionou PNG sintético com revalidação de sessão pendente, confirmou a rota e salvou. Após recarregar, conferiu a imagem persistida no inventário e no catálogo. JPG inválido retornou 422 e preservou os bytes da foto anterior. |
| Regressão integrada | Oito jornadas E2E passaram com PostgreSQL, API e Mailpit reais, IA controlada e rollback do banco de teste confirmado. A verificação do cabeçalho em E2E-04 voltou ao topo antes de medir a visibilidade após a seleção de um dia. |
| Regressão do frontend | 173 testes em 33 arquivos passaram. Lint, tipos e build passaram. O Vite avisou que o pacote JavaScript principal tem 506,42 kB antes da compressão. |
| Iniciador local | O frontend continua usando os mesmos serviços, portas, caminhos de execução e healthchecks. Nenhum ajuste necessário. |

Capturas do build com fixtures:
[entrada em 390 px](../interface/evidencias-ux10/inicio-390.png),
[login em 1440 px](../interface/evidencias-ux10/entrada-1440.png) e
[catálogo em 390 px](../interface/evidencias-ux10/catalogo-publico-390.png).

Para reproduzir a matriz, execute a partir da raiz:

    node docs/interface/verificar-ux02.cjs <build> <capturas>

Em frontend/, use os comandos de teste, lint, tipos e build do
[guia de testes](comandos.md). No ensaio local, foram chamados os binários
das dependências instaladas pelo Node 24. Para repetir o envio integrado,
use a [suíte E2E](aceitacao-mvp.md), com banco de teste vazio e uma pasta
isolada para os arquivos indicada por ACADEMIA_EQUIPMENT_IMAGES_DIR.
