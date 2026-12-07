# AcademIA

O AcademIA é um site acadêmico para gerenciar uma academia e acompanhar
treinos. Clientes consultam fichas, registram exercícios realizados e tiram
dúvidas com IA. Instrutores montam e revisam treinos. A equipe gerencia
cadastros, matrículas, agenda e frequência.

## Instalar pela primeira vez

1. Em um computador Windows com Docker Desktop, clique em **Code → Download ZIP**
   no GitHub e extraia a pasta. Se já clonou o projeto, abra a pasta do clone.
2. Na pasta que contém `compose.yaml`, dê dois cliques em **Instalar AcademIA.cmd**.
3. Informe o e-mail e a senha do primeiro administrador quando o instalador
   pedir. Você pode carregar equipamentos e exercícios de exemplo.
4. Quando o site abrir, entre com a conta criada. Nas próximas vezes, use
   **Iniciar AcademIA.cmd** e **Encerrar AcademIA.cmd**.

O guia apresenta os pré-requisitos, o preparo da biometria e da IA e a opção
de instalação nativa no Windows. [Instalação guiada no Docker Desktop](docs/instalacao/instalacao-compose.md#instalação-guiada-no-windows) ·
[Instalação nativa](docs/instalacao/instalacao-local.md)

## Entrar e usar o site

Se a academia já está configurada, abra o endereço informado por quem
instalou e entre com sua conta. Para ativar uma conta de cliente ou funcionário,
abra o link de primeiro acesso. No ambiente acadêmico, os convites ficam
na caixa de e-mails de teste.

**[Abra o Manual de operação](docs/operacao/README.md)** e escolha seu perfil entre
cliente, instrutor, atendente e administrador. O manual mostra os nomes
dos menus, as etapas de cada tarefa e onde encontrar os e-mails.

## Demonstrar ou contribuir

- **Demonstrar** · O roteiro percorre os principais fluxos com contas e
  dados fictícios. Pagamentos e passagens da catraca são simulados. O reconhecimento
  facial usa o CompreFace quando configurado. [Roteiro de demonstração](docs/demonstracao/roteiro-final.md)
- **Desenvolver ou recriar** · O índice reúne arquitetura, requisitos,
  prompts, testes e evidências. [Documentação técnica](docs/README.md) · [Especificação do sistema](SPEC.md)
