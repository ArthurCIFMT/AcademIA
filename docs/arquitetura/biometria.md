# Referência facial — ACS-01

O cadastro fica em **Clientes e convites → Matrícula e acesso**. O botão
**Escolher foto** abre um único seletor do dispositivo. A interface mostra a
imagem e o nome do arquivo antes do envio, depois o estado da confirmação.
Quando o seletor devolve o foco ao navegador, a sessão é revalidada de forma
que o cliente selecionado e a foto permaneçam na ficha enquanto o acesso for válido.
A consulta exibe a data registrada
na API. A referência exige JPG ou PNG de até 4 MB, com lado de até 4096 px.
CompreFace configurado indica que o adaptador está habilitado. Uma falha de
comunicação durante o envio exibe o aviso de serviço indisponível.

O atendente autorizado seleciona **Matrícula e acesso** nos dados do cliente,
na área **Atendimento → Clientes e convites**,
e envia ou captura a foto. O backend exige perfil de cliente habilitado.
A [matrícula](matriculas.md) usa a confirmação local da mesma referência em
sua transação. Para entrada ou saída, o atendente usa outra captura na tela
de reconhecimento. A vigência é avaliada pelo motor de acesso.

## Validação e privacidade

O AcademIA aceita JPG ou PNG estático de até 4 MiB e 4096 px por lado. A foto
é decodificada, orientada e recodificada sem metadados no backend. O CompreFace
valida exatamente um rosto com confiança inicial de detecção de 0,8, sem
limitar a quantidade devolvida pelo detector. A similaridade inicial de 0,95
pertence ao reconhecimento de uma nova captura.
[Contrato do CompreFace 1.2.0](https://github.com/exadel-inc/CompreFace/blob/v1.2.0/docs/Rest-API-description.md).

Os bytes da foto original transitam somente em memória no backend. A instância local
segue a configuração do GATE-08 e conserva a representação facial necessária,
com armazenamento da imagem bruta desativado no provedor. O banco da aplicação
guarda um identificador opaco por foto, o identificador do exemplo no provedor,
estado, atendente e horário. A resposta de cadastro contém apenas o status.
Auditoria e aviso interno para administradores registram a operação, sem
armazenar foto, imagem codificada, credenciais ou IDs do provedor.

Ao confirmar um novo cadastro, o AcademIA guarda uma miniatura JPEG com lado
máximo de 192 px no próprio registro facial. A API do perfil pode mostrar a
miniatura da referência ativa ao titular autenticado que ainda não cadastrou
uma foto própria. Alteração ou remoção da referência atualiza essa opção de
exibição. A [foto própria](clientes.md#perfil-próprio) segue um fluxo separado.
Uma recuperação de
envio ambíguo pode ativar a referência sem miniatura quando os bytes originais
já tiverem sido descartados. Esses casos, assim como cadastros anteriores à
migration, mostram as iniciais quando não houver uma foto própria.

## Troca e recuperação

1. O backend valida a foto e grava uma reserva `PREPARANDO` com identificador
   próprio antes de enviar o exemplo ao CompreFace.
2. Após o provedor confirmar o cadastro, a candidata fica `PRONTA`. Se houver
   referência ativa anterior, o backend exige confirmação da remoção daquele
   exemplo antes de concluir.
3. A transação publica a nova referência `ATIVA`, remove o vínculo anterior
   e grava auditoria e aviso. Uma referência pendente fica indisponível
   para identificação. O PostgreSQL permite uma ativa e uma pendente por cliente,
   e as escritas são serializadas pelo serviço de pessoas.
4. Se houver falha do provedor, a API informa que a troca está pendente e
   registra a falha. A referência anterior segue registrada. Se a exclusão
   tiver ocorrido sem resposta, o retry confirma a ausência antes de publicar.
   A ação **Verificar pendência** consulta o identificador reservado. Pode
   encerrar um envio ausente ou concluir com o exemplo confirmado, sem pedir
   novamente a foto. Se a resposta do provedor continuar incerta, a pendência
   continua registrada.

`active_client_for_subject` devolve apenas o cliente associado ao identificador
de uma referência `ATIVA`. O [ACS-02](reconhecimento-facial.md) usa essa leitura
na captura de reconhecimento. A autorização de acesso pertence a outra etapa.
Confiança de detecção e similaridade são medidas diferentes.

A porta `has_confirmed_reference` retorna verdadeiro para uma referência
`ATIVA` do cliente. `PREPARANDO` e `PRONTA` não liberam a nova matrícula.
Se houver substituição pendente e a referência anterior seguir confirmada,
ela continua válida para o cadastro. A consulta não chama o provedor.

## Rotas e configuração

Com sessão e papel ATENDENTE, sob `/api/v1/atendimento/clientes/{client_id}/biometria`:

| Método | Entrada | Saída |
|---|---|---|
| GET | Identificador de cliente | `cadastrada`, `elegivel`, `disponivel`, `atualizada_em` e `pendencia` |
| POST | JSON com `imagem_base64` e cabeçalho CSRF | Status atualizado (200) |
| POST em `/pendencia` | Cabeçalho CSRF, sem foto | Status após consultar e recuperar a tentativa pendente (200) |

`disponivel` informa configuração local do adapter. Foto inválida retorna 422,
conflito de elegibilidade ou pendência retorna 409 e falha de configuração ou
operação externa retorna 503. A API não expõe fotos ou retorno bruto do provedor.

Defina em `.env` local `ACADEMIA_COMPREFACE_URL`,
`ACADEMIA_COMPREFACE_DETECTION_KEY` e `ACADEMIA_COMPREFACE_RECOGNITION_KEY`.
Use chaves distintas de uma aplicação local de desenvolvimento e mantenha
a coleção de testes separada. A URL aceita HTTPS ou HTTP de loopback.
`ACADEMIA_COMPREFACE_TIMEOUT_SECONDS`, `ACADEMIA_COMPREFACE_DETECTION_THRESHOLD`
e `ACADEMIA_COMPREFACE_MAX_IMAGE_BYTES` têm os valores iniciais em `.env.example`.
O iniciador lê essas variáveis. A instância já provisionada do CompreFace é
ligada separadamente conforme o [GATE-08](preparacao-gate-08.md#execução-local-da-instância-dedicada).

## Prompts citados

- [Cadastro e substituição da referência biométrica (ACS-01)](../prompts/06-acesso/ACS-01.md)
- [Captura facial e integração real de reconhecimento (ACS-02)](../prompts/06-acesso/ACS-02.md)
