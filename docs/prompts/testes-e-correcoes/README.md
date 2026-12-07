# Testes e correções do AcademIA

Esta pasta reúne roteiros para verificar o sistema e corrigir problemas
pontuais. Para testar pelo navegador como cliente, instrutor ou atendente,
comece com o [checklist manual](../../testes/checklist-manual-final.md).
Para uma revisão técnica, encontre o problema na tabela de cartões e abra
o roteiro correspondente.

**Para usar o site** · [Instalação guiada](../../instalacao/instalacao-compose.md#instalação-guiada-no-windows) · [Manual de operação](../../operacao/README.md)

Use estes cartões para o Codex executar testes, diagnosticar regressões e fazer
correções delimitadas. Os cartões 01 a 11 concluídos podem ser reutilizados como
roteiros de regressão. Os cartões 12, 13 e 15 estão prontos para verificações
recorrentes. Use contas sintéticas e aplique cada correção autorizada em rodada
própria.

| Cartão | Fluxo | Estado |
|---|---|---|
| 01 | [Revisão inicial e reprodução](01-revisao-inicial.md) | CONCLUÍDO |
| 02 | [Navegação por papel](02-navegacao.md) | CONCLUÍDO |
| 03 | [Meu perfil e endereço](03-meu-perfil.md) | CONCLUÍDO |
| 04 | [Envio e reconhecimento facial](04-biometria.md) | CONCLUÍDO |
| 05 | [Matrícula e acesso na ficha do cliente](05-matricula-e-acesso.md) | CONCLUÍDO |
| 06 | [Idade durante o onboarding](06-idade-onboarding.md) | CONCLUÍDO |
| 07 | [Triagem e respostas “Não sei”](07-triagem.md) | CONCLUÍDO |
| 08 | [Foto privada no perfil](08-foto-no-perfil.md) | CONCLUÍDO |
| 09 | [Conferência integrada antes do VAL-02](09-revisao-final.md) | CONCLUÍDO |
| 10 | [Verificação da revisão do Alembic](10-revisao-alembic.md) | CONCLUÍDO |
| 11 | [Matrícula sem módulo financeiro](11-matricula-sem-financeiro.md) | CONCLUÍDO |
| 12 | [Segurança básica do site](12-seguranca-basica.md) | PRONTO |
| 13 | [Limites de entrada, exceções e mensagens de erro](13-limites-e-excecoes.md) | PRONTO |
| 14 | [Ficha padrão com dados de saúde incompletos](14-ficha-com-saude-incompleta.md) | IMPLEMENTADO |
| 15 | [Testes de onboarding, RAG e geração de fichas](15-testes-onboarding-e-ia.md) | PRONTO |
| 16 | [Gestão de cota e reserva de LLM](16-reserva-de-llm.md) | IMPLEMENTADO; ativação condicionada à qualificação |
| 17 | [Designação automática, transferência e Meu perfil](17-designacao-automatica-e-perfil.md) | CONCLUÍDO |
| 18 | [Foto de referência antes da matrícula](18-biometria-antes-da-matricula.md) | CONCLUÍDO |
| 19 | [Registro de planos pagos pelo atendimento](19-planos-pagos-no-atendimento.md) | CONCLUÍDO |
| 20 | [Correções em Meu perfil, Minhas cobranças e Biometria catraca](20-ajustes-perfil-cobrancas-catraca.md) | CONCLUÍDO |
| 21 | [Pertinência do RAG e menu móvel no VAL-02](21-pertinencia-rag-menu-val02.md) | CONCLUÍDO |

O registro dos fluxos está em `docs/testes/comandos.md`, nas seções de revisão
após VAL-01, Revisão 10 e Revisão 11. A [nota da auditoria](auditoria-2026-11-27.md)
preserva o diagnóstico inicial. A aceitação integral de VAL-02 segue o
manifesto oficial. O [checklist manual da demonstração](../../testes/checklist-manual-final.md)
fica disponível para o responsável pelo projeto.

A ordem recomendada após o teste manual é 17 → 18 → 19. Execute cada cartão
em sua própria rodada. Depois, repita M06–M10 no checklist e use os resultados
na regressão final de VAL-02. M07 deve ser verificado separadamente porque
o relato manual não registrou o seu resultado específico.

## Fechamento de VAL-02

- [Cartão 21 · Pertinência do RAG e menu móvel](21-pertinencia-rag-menu-val02.md)
  resolveu as pendências. O [reteste](../../testes/val02-aceitacao-final.md#reteste-do-cartão-21)
  fecha o VAL-02 no manifesto operacional.

## Regras comuns de execução

- Leia o AGENTS.md, os trechos do SPEC e o contrato operacional aplicáveis ao
  cartão. Use 01, 09, 12, 13 e 15 para diagnóstico e verificação. Se encontrarem
  uma falha, retorne ao cartão de correção correspondente.
- Rode as verificações nas pastas indicadas, com os ambientes já provisionados.
  As integrações usam a URL de `academia_test`; o teste de convites requer
  Mailpit isolado. Configure apenas as variáveis necessárias no processo de
  teste. Os comandos e pré-requisitos de cada ambiente estão em
  [registro de comandos](../../testes/comandos.md). Um caso obrigatório pulado
  fica pendente na rodada.
- No Windows, se o ambiente `.venv` já estiver provisionado e o `uv` não estiver
  no PATH, execute em `backend/` com `& ./.venv/Scripts/python.exe -m pytest`
  com as variáveis de teste já carregadas no processo. Para o runner, use
  `& ./.venv/Scripts/python.exe -m tests.acceptance` com os mesmos argumentos e
  a configuração do [guia de aceitação do MVP](../../testes/aceitacao-mvp.md#instalação-e-execução).
- Use contas, fotos e dados de saúde sintéticos. Separe evidência de serviço
  real, simulador, dublê e inspeção manual. Compare o cenário observado com o
  resultado esperado, identifique a revisão e preserve as evidências anteriores.
- Para uma correção, limite o diff aos caminhos do cartão e à documentação
  diretamente afetada. Se precisar mudar um contrato fora do escopo, registre a
  dependência. Mantenha o banco de uso, as configurações privadas e as migrations
  já aplicadas preservados. Siga o AGENTS.md para avaliar o iniciador e conferir
  a coerência da documentação.
- Toda operação sobre Git segue GATE-05 e a autorização da conversa. Publique
  evidência sanitizada. Relatórios detalhados, fotos, dados e logs privados
  permanecem no ambiente local.

## Jornadas de navegador

Para os IDs [E2E-01 a E2E-08](../../testes/aceitacao-mvp.md#o-que-as-jornadas-demonstram),
use o runner do MVP em `backend/`, com PostgreSQL de
teste vazio, Mailpit em loopback e Node 24. Dê um nome novo à saída de cada
rodada. O runner executa as oito jornadas em uma única rodada. Nos cartões,
os IDs indicam quais resultados inspecionar no relatório.

```powershell
$env:ACADEMIA_E2E = '1'
uv run --locked --env-file ../.env python -m tests.acceptance --output ./data/e2e/revisao-01
```

Verifique o rollback e a aprovação das jornadas indicadas. Para acesso e
frequência, use o comando Edge do cartão 05. Para CompreFace real, use a
coleção sintética do cartão 04.

O E2E-03 verifica bloqueio grave, onboarding ausente e ficha inicial com aviso
de saúde após recarga e troca de papel. Para diferentes combinações de respostas
desconhecidas, use a regressão do [cartão 14](14-ficha-com-saude-incompleta.md#testes-esperados).

## Relatório ao terminar uma etapa

Siga o AGENTS.md. Em até oito linhas, informe arquivos alterados, testes
executados, resultados e pendências.
