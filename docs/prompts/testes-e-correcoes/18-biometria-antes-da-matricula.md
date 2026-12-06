# 18 — Foto de referência antes de efetivar a matrícula

**Estado inicial: PRONTO.** Depende de MEM-01, ACS-01/02/03/04/06 e das bases
de foto, matrícula, perfil e independência financeira dos cartões 04/05/08/11.
Trata a falha de imagem e a mudança de ordem nos itens M08–M09.

## Tarefa e referências

Em **Atendimento → Clientes e convites → Matrícula e acesso**, permita confirmar
a foto de referência do cliente antes de efetivar a matrícula. Use um único
seletor de foto do dispositivo e mostre a imagem antes de enviar.
Mantenha a **nova captura para reconhecimento** na área de entrada e saída.
Leia [AGENTS.md](../../../AGENTS.md), [SPEC](../../../SPEC.md), o
[contrato operacional](../00-contrato-operacional.md),
[RF-22, RF-31 e RF-36](../../requisitos/requisitos-funcionais.md),
[RN-06–10, RN-24 e RN-35/36](../../requisitos/regras-de-negocio.md),
[biometria](../../arquitetura/biometria.md),
[matrículas](../../arquitetura/matriculas.md),
[reconhecimento](../../arquitetura/reconhecimento-facial.md),
[catraca fictícia](../../instalacao/catraca-ficticia.md) e
[checklist manual](../../testes/checklist-manual-final.md#jornada-principal).
Este cartão muda a regra anterior de cadastrar a referência depois da matrícula.

## Escopo e restrições

- `frontend/src/features/{biometrics,memberships,clients}/`, nos componentes
  relacionados, e `frontend/src/app/AppRoutes.tsx` para encaminhar a rota
  anterior de matrículas à lista de clientes. Mostre nome e prévia proporcional,
  envio e resultado. Ajuste mensagens para foto
  selecionada, enviando, confirmada, rejeitada e serviço indisponível. Preserve
  o arquivo selecionado em falha recuperável durante a jornada.
- `backend/app/modules/memberships/` e `backend/app/modules/access/biometrics/`
  para remover a dependência circular e validar referência confirmada para o
  cliente correto. Faça a comunicação por serviço ou porta tipada. Preserve
  sessão, autorização, idempotência, privacidade e recuperação de pendências.
- Em `backend/app/modules/access/events/`, só ajuste o necessário para
  processar a captura de reconhecimento. Preserve limiares, decisão de
  entrada, contingência auditada e contagem por passagem confirmada. Preserve
  matrículas e históricos anteriores e a independência do módulo financeiro.
  Use somente fotos sintéticas e a instância autorizada do CompreFace.

## Critérios de aceite

| Cenário | Resultado esperado |
|---|---|
| Seletor de foto | Há um único local para cadastrar a referência e um único seletor, que mostra o nome do arquivo e a imagem legível no computador e no celular. O retorno do foco preserva a ficha e a prévia durante a revalidação da sessão. O envio só mostra confirmação após a resposta da API e a referência continua confirmada depois de recarregar. Cancelar a seleção ou receber erro de formato, tamanho ou rosto produz estado claro. |
| Primeira matrícula | O atendente confirma a referência do cliente elegível ainda sem matrícula. Após essa confirmação, registra a matrícula no plano ativo. O backend rejeita a criação sem referência confirmada, inclusive por chamada direta à API. |
| Falha ou indisponibilidade | Rejeição, pendência ou falha do CompreFace ao cadastrar a primeira referência impede efetivar a matrícula. Retomar a operação não duplica foto nem matrícula. Uma substituição malsucedida preserva a referência válida anterior. |
| Renovação e cadastros antigos | Renova com referência válida já registrada. Matrículas anteriores sem foto e seus históricos continuam consultáveis, com pendência de regularização visível. Uma nova matrícula ou renovação desse cliente exige regularizar a referência. |
| Entrada, lotação e privacidade | Com matrícula e referência válidas, uma nova captura de teste identifica o cliente. Reconhecimento, autorização e passagem são verificáveis separadamente. Só a passagem confirmada altera a frequência. A miniatura no perfil continua privada ao titular. |
| Pagamento | Ausência do módulo financeiro ou de pagamento confirmado continua permitindo matricular, quando a referência e os demais requisitos da matrícula estiverem válidos. |

## Testes e entrega

Em `backend/`, com PostgreSQL de teste e dublê de reconhecimento:

```powershell
uv run --locked --env-file ../.env pytest -o addopts='' tests/memberships/test_memberships.py tests/access/test_facial_reference.py tests/access/test_identification.py tests/access/test_authorization.py -k 'not real'
```

Em `frontend/`:

```powershell
npm test -- src/features/memberships/Memberships.test.tsx src/features/biometrics/ClientBiometrics.test.tsx src/features/biometrics/FacialRecognition.test.tsx
npm run typecheck
```

Use as coleções isoladas de [ACS-01](../../testes/comandos.md#acs-01--referência-facial)
e [ACS-02](../../testes/comandos.md#acs-02--reconhecimento-facial-e-eventos)
para cadastro e reconhecimento no CompreFace real. Use
`tests/access/test_browser_access.py::test_edge_access_journey` com
`ACADEMIA_E2E_ACCESS=1` para M08–M09 no Edge e na catraca simulada,
incluindo confirmação após recarga e matrícula sem financeiro com foto válida.
Registre separadamente a prova real, os dublês e as indisponibilidades.
Atualize RF-22/31, arquitetura, checklist e roteiro dos cartões 04/05/11
diretamente afetados. Recompile a SPEC e registre evidências conforme AGENTS.md.
