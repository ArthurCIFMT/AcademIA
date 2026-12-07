# Onboarding e avaliações — MOD-03

Mantém convites, rascunhos, versões concluídas e avaliações autorizadas.
É a fonte dos dados resumidos que a [IA](ia.md) usa por contrato.

## Fluxo e dados

1. O cliente autenticado abre Meus dados de treino ou recebe link de
   convite específico pelo Mailpit. O primeiro acesso à conta é outro fluxo.
2. O editor registra rotina, dados físicos e respostas de saúde, com
   idade calculada do cadastro. Valide unidades, faixas, respostas e
   rascunho; estado desconhecido é um valor explícito.
3. A conclusão cria snapshot imutável. Atualizações geram versões novas.
   Concorrência e reuso do convite seguem revisão e tokens restritos.
4. Titular revisa o próprio conteúdo. Instrutor designado consulta apenas
   o contexto necessário e pode registrar avaliação datada com autoria.
5. A geração referencia a versão concluída. Alertas relevantes chegam
   ao resumo de triagem, com minimização e preservação de titularidade.

## Fontes por tarefa

| Assunto | Fonte |
|---|---|
| Campos, faixas e critérios de bloqueio | [Onboarding e triagem](../requisitos/onboarding-e-triagem.md), [schemas](../requisitos/schemas/) |
| Convite, sessão restrita, API e snapshots | [Contrato de onboarding](../arquitetura/onboarding.md) |
| Comportamento e autorização | RF-09–14, RN-05, RN-11 e RN-21 nas [fontes](../requisitos/requisitos-funcionais.md) e [regras](../requisitos/regras-de-negocio.md) |
| Consumo pelo orquestrador | [Triagem acadêmica](../arquitetura/triagem-academica.md) e [IA](ia.md) |

## Aceite

ONB e jornadas [TST-01](../prompts/05-ia-rag/TST-01.md "Aceitação ponta a ponta do MVP")/[VAL-03](../prompts/10-validacao-final/VAL-03.md "Documentação e roteiro de demonstração acadêmica"). Cubra convite válido, expirado e de outro
cliente, dados físicos inválidos, retomada do rascunho, conclusão e
versões anteriores. Exercite autorização do instrutor, idade derivada e
bloqueio determinístico no cenário sintético rotulado.
[Checklist final](../demonstracao/roteiro-final.md).
