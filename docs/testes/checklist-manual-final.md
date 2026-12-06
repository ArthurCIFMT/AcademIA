# Checklist da revisão manual final do AcademIA

## Preparação

- Abra [Iniciar AcademIA.cmd](../../Iniciar%20AcademIA.cmd) com dois cliques e aguarde **Sistema pronto**. O [guia do iniciador](../instalacao/iniciar-com-dois-cliques.md) mostra como abrir o site, o Mailpit e encerrar os serviços.
- Use contas de teste para administrador, atendente, instrutor e dois clientes. Faça os cadastros, fichas e simulações com dados fictícios. Para o teste facial, use as amostras sintéticas preparadas no ambiente de teste.
- Separe as sessões com perfis de navegador diferentes ou use uma janela normal e outra anônima. Janelas normais do mesmo perfil compartilham a sessão.
- Marque cada item como **Passou**, **Falhou** ou **Pendente**. Se houver falha, anote papel, tela, passos, resultado observado e horário. Use capturas sem senha, cookie, token, foto ou dado de saúde.

## Jornada principal

| Item | Ação no site | Resultado esperado | Resultado |
|---|---|---|---|
| M01 · Sessão | Em janela anônima, abra `/area/administracao/clientes`. Teste uma senha incorreta, entre com uma conta de teste, saia e reabra a URL. | A rota protegida pede login sem sessão válida. A senha errada não abre a área. Depois de sair, a URL continua protegida. | ☐ |
| M02 · Papéis | Entre como administrador e abra **Painel**. Entre como cliente em outra janela e tente abrir a mesma área administrativa pela URL. | O administrador vê o painel. O cliente recebe acesso não permitido e os dados administrativos não aparecem. | ☐ |
| M03 · Cadastro e e-mail | Como atendente, em **Clientes e convites**, cadastre um cliente de teste. Use **Abrir e-mails de teste** no iniciador, abra o link de primeiro acesso e defina a senha. | O cliente consegue entrar. A mensagem chega ao Mailpit local, e o link consumido não permite repetir a ativação. | ☐ |
| M04 · Meu perfil | Como cliente e como funcionário, escolha uma foto sintética pelo seletor de arquivos, volte à tela, salve e recarregue. Adicione um endereço, abra **Alterar endereço**, edite e cancele. | O menu e a seleção permanecem no retorno de foco. A foto persiste após recarga e cada pessoa vê a sua. O endereço aparece em leitura após salvar e o cancelamento preserva o valor registrado. | ☐ |
| M05 · Onboarding | Envie o convite de onboarding ao cliente de teste. Abra o link do Mailpit, confira a idade antes de concluir e salve um rascunho. Reabra e tente finalizar com campos obrigatórios faltando. Depois complete e consulte a versão concluída. | A idade vem do cadastro. O rascunho reaparece, campos obrigatórios são validados e a idade na conclusão fica registrada. | ☐ |
| M06 · Designação, ficha manual e parecer | Cadastre um cliente, confira o instrutor automático e publique uma ficha manual como responsável. Confira em **Meus treinos**. Em outra sessão de instrutor ativo, use **Meus clientes → Transferir cliente** e tente reabrir a ficha com os dois instrutores. | A ficha aparece antes do parecer. Só o novo responsável mantém o acesso profissional após a troca, e a administração consegue consultar o histórico. | ☐ |
| M07 · Assistente e geração | Como cliente, abra **Assistente**, faça uma dúvida simples sobre exercício e confira a resposta e a fonte. Em **Gerar ficha**, use um onboarding concluído e elegível. | O chat responde em português com fonte ou informa falta de suporte. A ficha gerada usa exercícios elegíveis da academia. Quota ou indisponibilidade deve aparecer como erro controlado. | ☐ |
| M08 · Foto e matrícula | Como atendente, abra **Clientes e convites → Matrícula e acesso** para um cliente sem referência. Confira que registrar fica desabilitado. Use **Escolher foto**, confira a imagem e o nome antes de enviar, confirme o cadastro, recarregue e matricule sem pagamento. Abra **Meu perfil** como o próprio cliente. | Seleção e confirmação são distintas. A matrícula exige a foto confirmada. A miniatura disponível só aparece ao titular. Se o CompreFace estiver indisponível, registre a mensagem e marque a confirmação real como pendente. | ☐ |
| M08B · Pagamento de plano | Como atendente, registre um pagamento simulado na ficha de um cliente. Confira o comprovante e abra **Minhas cobranças** como titular. | O titular vê plano, data, valor e situação. O UUID fica fora da tela do cliente. O endereço antigo leva ao histórico e a matrícula continua uma ação separada. | ☐ |
| M09 · Entrada e frequência | Como atendente, abra **Biometria catraca**, envie nova foto sintética e registre a entrada. Confira a lotação e use **Registrar saída** na seção **Saída da academia**. Tente nova entrada do mesmo cliente. | A matrícula vigente permite a entrada durante seu período, respeitando os limites. A entrada aparece no histórico do cliente e soma uma pessoa. A saída reduz a lotação sem atribuir um horário individual no histórico. O mesmo cliente não entra novamente antes de 12 horas e a saída com lotação zero é recusada. | ☐ |
| M10 · Celular e teclado | Em janela estreita ou no modo responsivo do navegador, navegue por **Meus treinos**, **Assistente** e **Equipamentos disponíveis**. Use Tab e Enter para acessar ações. | Texto e botões são legíveis, o foco fica visível e as ações cabem na tela. No painel administrativo, confira a leitura dos gráficos semanal, diário e financeiro no celular. | ☐ |

## Limites e exceções

- [ ] Em cada formulário, compare os valores permitidos com entradas vazias, fora da faixa ou acima do tamanho esperado. Confira a mensagem e se o dado inválido deixou de ser gravado. Use o [cartão 13](../prompts/testes-e-correcoes/13-limites-e-excecoes.md) para a matriz completa da API e do banco de teste.

## Conferências de segurança

- [ ] Na aba **Rede** do navegador, confira apenas os nomes dos campos das respostas de login e perfil. Senha, hash de senha e chave de provedor ficam ausentes do corpo. Evite copiar cabeçalhos, cookies ou valores.
- [ ] Abra um recurso de B enquanto estiver autenticado como A, usando apenas os dois cadastros de teste. A tela deve negar o acesso ou indicar que o recurso não existe, sem exibir detalhes de B.
- [ ] Verifique que mensagens de erro na interface são compreensíveis e não mostram caminhos, SQL ou stack trace. A falha controlada de banco e o Git são verificados no [cartão 12](../prompts/testes-e-correcoes/12-seguranca-basica.md).

Se o resultado de IA ou CompreFace depender de um serviço indisponível, registre
qual serviço e a mensagem exibida. Na geração inicial, use um perfil sintético
com onboarding válido, respostas “Não sei” e sem alerta grave. Com os demais
critérios atendidos, confira a publicação e o aviso na ficha para o cliente e o
instrutor designado. Em um caso separado com alerta grave, confirme o bloqueio
e a preservação da ficha vigente. Veja os [cenários do cartão 14](../prompts/testes-e-correcoes/14-ficha-com-saude-incompleta.md).

Ao terminar, use **Encerrar sistema** no painel ou
[Encerrar AcademIA.cmd](../../Encerrar%20AcademIA.cmd).
