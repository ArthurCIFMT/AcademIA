# UX-10 — Arte de fundo e fotos de equipamentos

Verificação em 06/12/2026 no Microsoft Edge 158.0.4370.61, com dados e contas sintéticos.
Os ativos são dois recortes da arte da academia, dez fotos licenciadas e
seis ilustrações de aparelhos. Os 16 equipamentos do seed têm uma imagem
de exemplo, com prioridade à foto cadastrada. Os casos de foto ausente e
indisponível usam dados exclusivos do teste.
O conjunto ocupa 500.150 bytes, antes da contagem dos créditos. Confira
[origens, licenças, adaptações e instrução de geração](../interface/creditos-de-imagens.md).

| Verificação | Resultado |
|---|---|
| Matriz visual | 19 rotas em 320, 390, 768 e 1440 px. Revisados teclado, toque, reflow e texto a 200% em 320 e 390 px. Entrada e login permanecem utilizáveis com a arte indisponível. |
| Contraste | Relação mínima medida nos textos sobre o fundo da entrada, com limiar de 4,5:1. 320 px (9,14:1) · 390 px (9,47:1) · 768 px (4,76:1) · 1440 px (9,69:1). No mostruário, textos, controles e foco cumpriram seus limiares. |
| Catálogo | Foto cadastrada, foto de exemplo, ausência e falha exercitadas também na área do cliente. Uma captura separada usa só o seed, com os 16 nomes e imagens carregados em 390 e 1440 px. |
| Envio e persistência | E2E-01 abriu o seletor da tela, cancelou, selecionou PNG sintético com revalidação de sessão pendente, confirmou a rota e salvou. Após recarregar, conferiu a imagem persistida no inventário e no catálogo. JPG inválido retornou 422 e preservou os bytes da foto anterior. |
| Regressão integrada | Oito jornadas E2E passaram com PostgreSQL, API e Mailpit reais, IA controlada e rollback do banco de teste confirmado. A verificação do cabeçalho em E2E-04 voltou ao topo antes de medir a visibilidade após a seleção de um dia. |
| Regressão do frontend | 173 testes em 33 arquivos passaram. Lint, tipos e build passaram. O Vite avisou que o pacote JavaScript principal tem 506,42 kB antes da compressão. |
| Iniciador local | O frontend continua usando os mesmos serviços, portas, caminhos de execução e healthchecks. Nenhum ajuste necessário. |

Capturas do build com fixtures:
[entrada em 390 px](../interface/evidencias-ux10/inicio-390.png),
[login em 1440 px](../interface/evidencias-ux10/entrada-1440.png) e
[catálogo em 390 px](../interface/evidencias-ux10/catalogo-publico-390.png) e
[catálogo completo em 1440 px](../interface/evidencias-ux10/catalogo-publico-1440.png).

No complemento das seis ilustrações, passaram 7 testes do catálogo, lint,
tipos e build. Repetimos a matriz visual e as 8 jornadas E2E, incluindo o
envio válido e inválido no Edge e o rollback do banco. O build manteve o
aviso de tamanho do pacote JavaScript principal.

Para reproduzir a matriz, execute a partir da raiz:

    node docs/interface/verificar-ux02.cjs <build> <capturas>

Em frontend/, use os comandos de teste, lint, tipos e build do
[guia de testes](comandos.md). No ensaio local, foram chamados os binários
das dependências instaladas pelo Node 24. Para repetir o envio integrado,
use a [suíte E2E](aceitacao-mvp.md), com banco de teste vazio e uma pasta
isolada para os arquivos indicada por ACADEMIA_EQUIPMENT_IMAGES_DIR.

## Prompts citados

- [Identidade visual com fotografias e catálogo de demonstração (UX-10)](../prompts/11-experiencia-interface/UX-10.md)
