# Biometria, frequência e lotação — MOD-07

Mantém captura e referência facial, decisão de acesso, registros de
passagem, projeção de frequência e lotação. [Identidade](identidade.md) e
[matrícula](financeiro.md) fornecem informações por contrato.

## Fluxo da catraca acadêmica

| Ação | Resultado |
|---|---|
| Referência | Atendente seleciona ou captura foto, confere uma única prévia e confirma referência no fluxo Matrícula e acesso. |
| Reconhecimento | CompreFace 1.2.0/FaceNet compara captura com referências ativas. A configuração vigente exige similaridade mínima de 0,95. |
| Autorização | A aplicação verifica identificação, matrícula vigente e limites. O reconhecimento favorável é insumo da decisão. |
| Entrada | Confirma passagem vinculada ao cliente e incrementa lotação. Nova entrada do mesmo cliente deve respeitar 12 horas e os limites diários. |
| Saída | Operação anônima reduz lotação em um. Lotação zero recusa a saída e o histórico individual conserva entradas confirmadas. |
| Alternativa operacional | Identificação manual pelo atendente, com validação das regras de acesso e auditoria de autoria/motivo quando aplicável. |

Fotos de perfil e fotos biométricas têm permissões e armazenamento próprios.
A substituição conserva o histórico auditável, com uma referência ativa.
Integrações e eventos são correlacionados e idempotentes. A API externa
fictícia continua disponível para ensaios legados; a demonstração usa a
tela Biometria catraca.

## Fontes

| Tema | Fonte |
|---|---|
| Preparação e reconhecimento | [GATE-08](../arquitetura/preparacao-gate-08.md), [biometria](../arquitetura/biometria.md), [reconhecimento facial](../arquitetura/reconhecimento-facial.md) |
| Decisão e confirmação | [Autorização](../arquitetura/autorizacao-acesso.md), [ajuste manual](../arquitetura/confirmacao-manual.md), [catraca fictícia](../instalacao/catraca-ficticia.md) |
| Frequência e lotação | [Projeções e registros](../arquitetura/frequencia-lotacao.md), [ACS-08](../prompts/06-acesso/ACS-08.md) |
| Requisitos | RF-20–25 e RF-36–37 nos [RFs](../requisitos/requisitos-funcionais.md), [RNs](../requisitos/regras-de-negocio.md) |

## Aceite

ACS/MEM/E2E: JPEG/PNG conforme cada contrato, reconhecimento positivo e
negativo, referência pendente, matrícula inválida, duplicata, intervalo de
12 horas, concorrência, saída em zero e recuperação de volumes. Registre
dublê ou provedor real; preserve fotos sintéticas fora do Git.
[Aceite real](../testes/inf07-aceitacao-compose.md).
