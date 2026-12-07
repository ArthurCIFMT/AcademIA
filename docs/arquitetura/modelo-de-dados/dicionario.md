# Dicionário do modelo lógico v1

Fonte: [JSON](modelo-logico.json), [DBML](modelo-logico.dbml),
[invariantes e estados](invariantes-e-estados.md). Cada módulo possui seus dados;
FK entre módulos não permite acessar repositório alheio. Migrations de domínio
são criadas somente pelos respectivos prompts, não todas no scaffold.

## academia — MOD-00

Singleton id=1

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | integer | pk | — |
| nome | varchar(120) | required | — |
| endereco | text | opcional | — |
| descricao | text | opcional | — |

## usuario — MOD-01

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| email | varchar(254) | required unique | — |
| senha_hash | text | required | — |
| estado | varchar(20) | required | — |
| criado_em | timestamptz | required | — |
| revision | integer | required | — |
| endereco | varchar(300) | opcional, alterável somente pelo próprio usuário | — |

## usuario_papel — MOD-01

Unicidade usuario_id+papel; enum fechado de quatro papéis

Unicidades: usuario_id+papel.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| usuario_id | uuid | required | usuario.id |
| papel | varchar(30) | required | — |

## cliente — MOD-01

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| usuario_id | uuid | pk | usuario.id |
| nome | varchar(120) | required | — |
| data_nascimento | date | required | — |
| telefone | varchar(25) | opcional | — |
| cpf | varchar(11) | opcional, único quando preenchido, onze dígitos de 0 a 9 | — |
| ativo | boolean | required | — |

## funcionario — MOD-01

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| usuario_id | uuid | pk | usuario.id |
| nome | varchar(120) | required | — |
| cargo | varchar(80) | required | — |
| data_admissao | date | required | — |
| ativo | boolean | required | — |

## sessao — MOD-01

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| usuario_id | uuid | required | usuario.id |
| token_hash | char(64) | required unique | — |
| csrf_hash | char(64) | required | — |
| criado_em | timestamptz | required | — |
| ultimo_uso_em | timestamptz | required | — |
| expira_em | timestamptz | required | — |
| revogada_em | timestamptz | opcional | — |

## token_acesso — MOD-01

Finalidades de credencial separadas do convite/sessão restrita de onboarding

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| usuario_id | uuid | required | usuario.id |
| hash | char(64) | required unique | — |
| finalidade | varchar(30) | required | — |
| expira_em | timestamptz | required | — |
| consumido_em | timestamptz | opcional | — |

## designacao — MOD-02

Um vínculo principal sem fim por cliente

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| cliente_id | uuid | required | cliente.usuario_id |
| instrutor_id | uuid | required | funcionario.usuario_id |
| inicio | timestamptz | required | — |
| fim | timestamptz | opcional | — |
| atribuido_por | uuid | required | usuario.id |

## onboarding_versao — MOD-03

Dados validados pelo schema v1; versões concluídas imutáveis; contexto não é índice público

Unicidades: cliente_id+numero, cliente_id+id.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| cliente_id | uuid | required | cliente.usuario_id |
| numero | integer | required | — |
| estado | varchar(20) | required | — |
| schema_version | integer | required | — |
| idade_snapshot | integer | obrigatório na conclusão | — |
| dados | jsonb | required | — |
| criado_por | uuid | required | usuario.id |
| concluido_em | timestamptz | obrigatório na conclusão | — |
| concluido_por | uuid | obrigatório na conclusão | usuario.id |
| revision | integer | required | — |

## convite_onboarding — MOD-03

Token é trocado por sessão restrita de edição com expiração, não login geral

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| onboarding_id | uuid | required | onboarding_versao.id |
| token_hash | char(64) | required unique | — |
| expira_em | timestamptz | required | — |
| revogado_em | timestamptz | opcional | — |
| consumido_em | timestamptz | opcional | — |
| sessao_restrita_hash | char(64) | opcional unique | — |
| sessao_expira_em | timestamptz | opcional | — |

## avaliacao — MOD-03

Avaliação imutável vinculada ao snapshot do próprio cliente pela FK física composta

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| cliente_id | uuid | required | cliente.usuario_id |
| instrutor_id | uuid | required | funcionario.usuario_id |
| onboarding_id | uuid | required | onboarding_versao.id |
| registrado_em | timestamptz | required | — |
| dados | jsonb | required | — |

## equipamento — MOD-10

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| nome | varchar(120) | required | — |
| descricao | text | opcional | — |
| categoria | varchar(80) | opcional | — |
| imagem_ref | text | opcional | — |
| ativo | boolean | required | — |
| operacional | boolean | required | — |
| revision | integer | required | — |

## exercicio — MOD-04

Cada variação pode ter ID próprio; catálogo não é prescrição

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| nome | varchar(120) | required | — |
| nome_normalizado | varchar(120) | required unique | — |
| descricao | text | required | — |
| grupo_muscular | varchar(80) | required | — |
| dispensa_equipamento | boolean | required | — |
| ativo | boolean | required | — |
| revision | integer | required | — |

## exercicio_recurso_grupo — MOD-04

Grupos são alternativas OR; todos os recursos de um grupo são obrigatórios

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| exercicio_id | uuid | required | exercicio.id |

## exercicio_recurso — MOD-04

Unicidade grupo+equipamento; grupo vazio não libera prescrição

Unicidades: grupo_id+equipamento_id.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| grupo_id | uuid | required | exercicio_recurso_grupo.id |
| equipamento_id | uuid | required | equipamento.id |

## versao_ficha — MOD-04

Origem IA pode não ter autor humano; modificação manual exige instrutor designado; metadados sobrevivem ao expurgo

Unicidades: cliente_id+numero.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| cliente_id | uuid | required | cliente.usuario_id |
| numero | integer | required | — |
| origem | varchar(20) | required | — |
| autor_id | uuid | opcional | usuario.id |
| onboarding_id | uuid | required | onboarding_versao.id |
| avaliacao_id | uuid | opcional | avaliacao.id |
| versao_base_id | uuid | opcional | versao_ficha.id |
| estado_publicacao | varchar(25) | required | — |
| vigente | boolean | required | — |
| publicada_em | timestamptz | opcional | — |
| conteudo_excluido_em | timestamptz | opcional | — |
| motivo_exclusao | varchar(40) | opcional | — |
| revision | integer | required | — |
| explicacao | text | opcional | — |
| dados_saude_incompletos | boolean | required; falso por padrão | — |


## dia_ficha — MOD-04

Unicidades: versao_id+ordem.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| versao_id | uuid | required | versao_ficha.id |
| ordem | integer | required | — |
| titulo | varchar(60) | required | — |

## item_ficha — MOD-04

Nome/descrição do exercício usados são snapshot do item, preservados contra edição do catálogo

Unicidades: dia_id+ordem.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| dia_id | uuid | required | dia_ficha.id |
| exercicio_id | uuid | required | exercicio.id |
| ordem | integer | required | — |
| series | integer | required | — |
| repeticoes | varchar(40) | required | — |
| carga_kg | numeric(8,2) | opcional | — |
| intervalo_segundos | integer | required | — |
| cadencia | varchar(40) | opcional | — |
| observacoes | text | opcional | — |
| exercicio_snapshot | jsonb | required | — |

## validacao_ficha — MOD-04

Validação técnica da publicação manual por revisão, imutável e separada do parecer.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| versao_id | uuid | pk | versao_ficha.id |
| solicitacao_id | uuid | required | — |
| validado_por | uuid | required | usuario.id |
| revisao | integer | required, >= 1 | — |
| restricoes_conferidas | boolean | required, true | — |
| validado_em | timestamptz | required, UTC | — |

## parecer — MOD-04

Parecer conclusivo imutável por versão. Índice parcial único em versao_id quando
estado difere de PENDENTE. Rejeição exige motivo; nova versão não herda aceite.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| versao_id | uuid | required | versao_ficha.id |
| instrutor_id | uuid | required | funcionario.usuario_id |
| estado | varchar(20) | required | — |
| motivo | text | opcional | — |
| criado_em | timestamptz | required | — |

## documento — MOD-05

Curadoria [RAG-01](../../prompts/05-ia-rag/RAG-01.md "Corpus, versões e aprovação documental"); identidade e origem iniciais imutáveis; edições possuem snapshot bibliográfico próprio

Unicidades: ambiente+catalogo_id; id+ambiente.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| ambiente | varchar(15) | required | — |
| catalogo_id | varchar(40) | required | — |
| titulo | text | required | — |
| origem_url | text | required | — |
| licenca | text | required | — |

## documento_versao — MOD-05

Curadoria RAG-01; FK composta documento_id+ambiente; snapshot imutável, estados PENDENTE/APROVADO/REVOGADO, responsáveis e revisão

Unicidades: documento_id+numero; ambiente+sha256.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| documento_id | uuid | required | documento.id |
| ambiente | varchar(15) | required | — |
| numero | integer | required | — |
| sha256 | varchar(64) | required | — |
| idioma | varchar(12) | required | — |
| arquivo_ref | text | required | — |
| formato | varchar(3) | required | — |
| tamanho_bytes | integer | required | — |
| metadados | jsonb | required | — |
| criado_por | uuid | required | usuario.id |
| criado_em | timestamptz | required | — |
| estado | varchar(25) | required | — |
| aprovado_por | uuid | opcional | usuario.id |
| aprovado_em | timestamptz | opcional | — |
| revogado_por | uuid | opcional | usuario.id |
| revogado_em | timestamptz | opcional | — |
| motivo_revogacao | text | opcional | — |
| revision | integer | required | — |

## ingestao — MOD-05

Migration 0013: plano e proveniência imutáveis; ativação exige todos os checkpoints e aprovação vigente

Unicidades: documento_versao_id+config_hash.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| documento_versao_id | uuid | required | documento_versao.id |
| aprovacao_revisao | integer | required | — |
| extracao_id | uuid | required | — |
| config_hash | varchar(64) | required | — |
| configuracao | jsonb | required | — |
| plano_hash | varchar(64) | required | — |
| colecao | varchar(100) | required | — |
| estado | varchar(25) | required | — |
| total | integer | required | — |
| erro_codigo | varchar(80) | opcional | — |
| criado_por | uuid | required | usuario.id |
| iniciada_em | timestamptz | required | — |
| concluida_em | timestamptz | opcional | — |
| revision | integer | required | — |

## fragmento — MOD-05

Migration 0013: texto/vetor no Qdrant; offsets e página PDF ou linhas TXT; checkpoint indexado_em

Unicidades: ingestao_id+ordem.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| ingestao_id | uuid | required | ingestao.id |
| ordem | integer | required | — |
| pagina_inicio | integer | opcional | — |
| pagina_fim | integer | opcional | — |
| linha_inicio | integer | opcional | — |
| linha_fim | integer | opcional | — |
| secao | text | opcional | — |
| inicio | integer | required | — |
| fim | integer | required | — |
| texto_hash | varchar(64) | required | — |
| tokens | integer | required | — |
| input_tokens | integer | required | — |
| vetor_id | uuid | required unique | — |
| colecao | varchar(100) | required | — |
| indexado_em | timestamptz | opcional | — |

## mensagem — MOD-06

Migration 0016 remove o marcador conversa e vincula o turno diretamente ao cliente,
sem alterar a API, a autorização ou o histórico. Resposta em execucao_ia, sem
duplicar conteúdo de ficha. Expurgar conteúdo privado após 90 dias.
FK composta cliente_id+versao_contexto_id referencia versao_ficha.cliente_id+id;
não há FK simples redundante para o contexto. Índice cliente_id+criada_em.
Pedido JSON objeto congelado pelo servidor: a chave mensagem é obrigatória,
deve ser string com 1 a 1.000 caracteres após btrim. A propriedade de leitura
pergunta e o DTO vêm desse campo; não há coluna pergunta nem reconstrução do
pedido usando contexto novo. Estado reserva/preparação/recibo.

Unicidades: cliente_id+solicitacao_id.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| cliente_id | uuid | required | cliente.usuario_id |
| solicitacao_id | uuid | required | — |
| estado | text | required | — |
| erro_codigo | text | opcional | — |
| pedido | jsonb | required | — |
| versao_contexto_id | uuid | opcional | versao_ficha(cliente_id,id), FK composta com o titular |
| criada_em | timestamptz | required | — |

## execucao_ia — MOD-06

Única por cliente+chave; sem duplicar conteúdo de ficha excluída.
Na revisão 0016, resultado.triagem é a fonte canônica do resumo de triagem.
Resultado não persiste cópia de consumo: o DTO o hidrata das colunas de etapa_ia.
FKs de onboarding/base/publicação incluem cliente_id conforme as migrations
e invariantes de titularidade; as referências de campo abaixo são conceituais.

Unicidades: cliente_id+idempotency_key.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| cliente_id | uuid | required | cliente.usuario_id |
| idempotency_key | varchar(100) | required | — |
| entrada_hash | char(64) | required | — |
| finalidade | varchar(25) | required | — |
| estado | varchar(35) | required | — |
| onboarding_id | uuid | opcional | onboarding_versao.id |
| versao_base_id | uuid | opcional | versao_ficha.id |
| versao_publicada_id | uuid | opcional | versao_ficha.id |
| config_version | integer | required | — |
| modelo | varchar(100) | required | — |
| prompt_version | varchar(60) | required | — |
| iniciada_em | timestamptz | required | — |
| terminada_em | timestamptz | opcional | — |
| ator_id | uuid | required | usuario.id |
| request_hash | char(64) | required | — |
| worker_id | uuid | required | — |
| prazo_em | timestamptz | required | — |
| resultado | jsonb | required | — |


## triagem — MOD-06

Metadados de triagem: snapshot, política, estado e códigos de motivo. A revisão
0016 remove a coluna resumo duplicada; o resumo completo possui uma única fonte,
execucao_ia.resultado.triagem, sujeita à retenção privada de 90 dias. Três estados
de domínio; falhas técnicas pertencem à execução. Não remover metadados de auditoria.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| execucao_id | uuid | required unique | execucao_ia.id |
| onboarding_id | uuid | required | onboarding_versao.id |
| regra_version | integer | required | — |
| estado | varchar(35) | opcional | — |
| motivos | jsonb | required | — |


## etapa_ia — MOD-06

Na revisão 0016, as colunas são a fonte canônica do consumo por etapa; não há
JSON dados nem cópia de consumo em execucao_ia.resultado. O DTO é hidratado dessas
colunas e total_tokens é a soma de entrada/saída. Ambos os campos de tokens
devem ser nulos (uso não informado) ou ambos conhecidos e não negativos;
não converter consumo desconhecido em zero. Reserva e número de chamadas
persistem independentemente de uma resposta válida. Sem chain-of-thought.

A revisão 0031 preserva tentativas anteriores como número 1. Cota contém
somente janela, saldos e prazos saneados. O índice provedor+quota_observada_em
permite consultar o último sinal de cota disponível.

Unicidades: execucao_id+tipo+tentativa.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| execucao_id | uuid | required | execucao_ia.id |
| tipo | varchar(25) | required | — |
| estado | varchar(25) | required | — |
| chamadas | integer | required | — |
| tokens_entrada | integer | opcional | — |
| tokens_saida | integer | opcional | — |
| duracao_ms | integer | opcional | — |
| limite_saida_tokens | integer | required | — |
| prompt_bytes | integer | required | — |
| prompt_sha256 | char(64) | required | — |
| enviada_em | timestamptz | opcional | — |
| tentativa | integer | obrigatória, 1 ou 2; padrão 1 | — |
| provedor | varchar(16) | opcional; desconhecido em registros legados | — |
| modelo | varchar(100) | opcional; desconhecido em registros legados | — |
| quota | jsonb | metadados saneados opcionais | — |
| quota_observada_em | timestamptz | opcional | — |


## evidencia_execucao — MOD-06

IDs de fontes reais, sem copiar dados privados na literatura

Unicidades: execucao_id+fragmento_id.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| execucao_id | uuid | required | execucao_ia.id |
| fragmento_id | uuid | required | fragmento.id |
| finalidade | varchar(25) | required | — |
| metadados | jsonb | required | — |


## plano — MOD-08

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| nome | varchar(100) | required | — |
| duracao_dias | integer | required | — |
| modalidade | varchar(80) | compatibilidade histórica; novas operações gravam Academia internamente | — |
| limite_acessos | integer | opcional | — |
| janela_limite | varchar(25) | opcional | — |
| preco_base | numeric(12,2) | opcional | — |
| ativo | boolean | required | — |
| revision | integer | required, maior ou igual a 1 | — |

## matricula — MOD-08

Fim civil inclusive no fuso da academia; sem FK obrigatória para pagamento

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| cliente_id | uuid | required | cliente.usuario_id |
| plano_id | uuid | required | plano.id |
| atendente_id | uuid | required | funcionario.usuario_id |
| inicio | date | required | — |
| fim | date | required | — |
| estado | varchar(20) | required | — |
| modalidade_contratada | varchar(80) | compatibilidade histórica; fora dos DTOs e das regras de entrada | — |
| limites_snapshot | jsonb | required | — |

## biometria — MOD-07

Unicidade parcial por cliente para referência ATIVA e para candidata PREPARANDO/PRONTA; descarte antes de publicar

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| cliente_id | uuid | required, unicidade parcial por estado | cliente.usuario_id |
| subject_externo | varchar(120) | required unique | — |
| image_id | varchar(120) | unique, nulo somente em PREPARANDO | — |
| estado | varchar(25) | required | — |
| cadastrada_por | uuid | required | funcionario.usuario_id |
| criada_em | timestamptz | required | — |
| foto_perfil | bytea | miniatura privada opcional da referência facial | — |

## evento_acesso — MOD-07

Unicidade origem+event_id. Em identificações, somente IDENTIFICADO tem cliente

Unicidades: origem+event_id_externo.

A origem `CATRACA_LOCAL` registra as passagens acadêmicas. A entrada guarda o
cliente resolvido pelo reconhecimento ou pela contingência auditada. A saída
anônima deixa `cliente_id` nulo. O esquema de armazenamento é o mesmo.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| origem | varchar(80) | required | — |
| event_id_externo | varchar(120) | required | — |
| cliente_id | uuid | opcional | cliente.usuario_id |
| tipo | varchar(25) | required | — |
| ocorrido_em | timestamptz | required | — |
| payload_hash | char(64) | required | — |
| direcao | varchar(10) | ENTRADA ou SAIDA | — |
| resultado_identificacao | varchar(24) | exigido para IDENTIFICACAO | — |
| resultado_presenca | varchar(24) | classificação derivada de passagem confirmada | — |
| similaridade | double | opcional, escala 0–1 | — |

## decisao_acesso — MOD-07

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| evento_id | uuid | required unique | evento_acesso.id |
| matricula_id | uuid | opcional | matricula.id |
| resultado | varchar(15) | required | — |
| motivo | varchar(80) | required | — |
| criada_em | timestamptz | required | — |
| regra_json | jsonb | required | — |

## catraca_comando — MOD-07

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| decisao_id | uuid | required unique | decisao_acesso.id |
| request_id | uuid | required unique | — |
| direcao | varchar(15) | required | — |
| expira_em | timestamptz | required | — |
| estado | varchar(25) | required | — |
| passagem_evento_id | uuid | unique | evento_acesso.id |
| falha_envio | varchar(25) | opcional | — |

## identificacao_manual — MOD-07

Uma confirmação auditada por tentativa facial não identificada.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| evento_id | uuid | pk | evento_acesso.id |
| evento_falha_id | uuid | required unique | evento_acesso.id |
| atendente_id | uuid | required | funcionario.usuario_id |
| motivo | varchar(240) | required | — |

## presenca — MOD-07

Uma presença aberta por cliente. Mudanças na lotação derivam de [passagens simuladas confirmadas](../frequencia-lotacao.md).

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk, igual ao ID da entrada | — |
| cliente_id | uuid | required | cliente.usuario_id |
| entrada_evento_id | uuid | required unique | evento_acesso.id |
| saida_evento_id | uuid | unique | evento_acesso.id |

## cobranca — MOD-08

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| cliente_id | uuid | required | cliente.usuario_id |
| matricula_id | uuid | opcional, mesmo cliente | matricula.id |
| competencia | date | primeiro dia do mês | — |
| valor | numeric(12,2) | maior ou igual a zero | — |
| vencimento | date | required | — |
| estado | varchar(25) | ABERTA ou CANCELADA | — |
| revisao | integer | maior ou igual a um | — |

## cobranca_revisao — MOD-08

Histórico append-only. A combinação de cobrança e número de revisão é única.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| cobranca_id | uuid | required | cobranca.id |
| revisao | integer | maior ou igual a um | — |
| autor_id | uuid | required | funcionario.usuario_id |
| registrado_em | timestamptz | required | — |
| dados | jsonb | campos da cobrança na revisão | — |

## pagamento — MOD-08

Registro manual e compra simulada. A compra exige plano_id, nome contratado e instante.
Correções manuais preservam o vínculo com o cliente.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| cobranca_id | uuid | opcional, mesmo cliente | cobranca.id |
| cliente_id | uuid | required | cliente.usuario_id |
| plano_id | uuid | opcional | plano.id |
| plano_nome_snapshot | varchar(100) | exigido para compra simulada | — |
| simulado_em | timestamptz | exigido para compra simulada | — |
| origem | varchar(25) | required | — |
| referencia_externa | varchar(150) | opcional | — |
| valor | numeric(12,2) | required | — |
| estado | varchar(25) | required | — |
| confirmado_em | timestamptz | exigido para registro manual | — |
| metodo | varchar(25) | exigido para registro manual | — |
| pago_em | date | exigido para registro manual | — |
| registrado_por_id | uuid | exigido para registro manual | funcionario.usuario_id |
| substitui_id | uuid | opcional, único, mesmo cliente | pagamento.id |
| anulado_por_id | uuid | exigido na anulação manual | funcionario.usuario_id |
| anulado_em | timestamptz | exigido na anulação manual | — |
| motivo_anulacao | varchar(240) | exigido na anulação manual | — |

## aula_ocorrencia — MOD-09

Reserva/capacidade não entra no primeiro escopo sem GATE-07

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| nome | varchar(120) | required | — |
| inicio | timestamptz | required | — |
| fim | timestamptz | required | — |
| descricao | text | opcional | — |
| estado | varchar(25) | AGENDADA ou CANCELADA | — |
| revision | integer | required, maior ou igual a 1 | — |

## notificacao — MOD-12

Unique destinatario+evento+canal; sem anamnese no payload

Unicidades: destinatario_id+evento_id+canal.

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| destinatario_id | uuid | required | usuario.id |
| evento_id | uuid | required | — |
| canal | varchar(25) | required | — |
| tipo | varchar(25) | required | — |
| estado | varchar(25) | required | — |
| tentativas | integer | required | — |
| criada_em | timestamptz | required | — |
| atualizada_em | timestamptz | required | — |
| lida_em | timestamptz | opcional | — |

## auditoria — MOD-12

Sem exclusão pelo autor; metadados mínimos, não cópia de ficha/foto

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| ator_id | uuid | opcional | usuario.id |
| acao | varchar(80) | required | — |
| recurso_tipo | varchar(60) | required | — |
| recurso_id | uuid | opcional | — |
| motivo | text | opcional | — |
| correlation_id | uuid | required | — |
| ocorrido_em | timestamptz | required | — |

## outbox — MOD-12

Publicação de domínio e evento na mesma transação; consumidor idempotente

| Campo | Tipo | Regras | Referência |
|---|---|---|---|
| id | uuid | pk | — |
| evento_tipo | varchar(80) | required | — |
| schema_version | integer | required | — |
| payload | jsonb | required | — |
| estado | varchar(25) | required | — |
| criado_em | timestamptz | required | — |
| entregue_em | timestamptz | opcional | — |

## Sessões realizadas e correções

| Tabela | Dado persistido | Invariantes |
|---|---|---|
| sessao_treino | Cliente, versão, dia (ordem e título da época), início UTC, autor e solicitação | FK composta para a versão do cliente e unicidade da solicitação por cliente. |
| item_sessao_treino | Nome histórico do exercício e posição na sessão | Posição positiva, única na sessão. O item não referencia a linha expurgável da prescrição. |
| revisao_item_sessao_treino | Carga decimal opcional, repetições inteiras opcionais, feito e revisão | Carga de 0 a 999999,99 e repetições de 1 a 10000 quando informadas. Uma revisão por número e solicitação em cada item. |

A revisão inicial é virtual, de número 0, sem valores ou marcação. Cada
gravação aceita cria uma revisão e um evento de auditoria com o mesmo UUID.
Os valores anteriores permanecem nas revisões, sem armazená-los nos logs.
