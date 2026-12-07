# Requisitos não funcionais e restrições técnicas

## Situação

Este documento consolida tecnologias e requisitos transversais. Escolhas iniciais
foram fechadas por delegação nos [ADRs](../arquitetura/decisoes/README.md);
recursos/serviços e ensaios reais são configurados nas implementações.

| ID | Requisito |
|---|---|
| RNF-01 | O frontend deve usar React, TypeScript e Vite. |
| RNF-02 | O backend deve ser implementado em Python com arquitetura modular. |
| RNF-03 | A persistência relacional deve usar PostgreSQL. |
| RNF-04 | A API deve usar REST, JSON e documentação OpenAPI. |
| RNF-05 | O RAG deve utilizar banco vetorial especializado e adaptadores que evitem acoplamento desnecessário a um provedor. |
| RNF-06 | JSON é obrigatório nas fronteiras REST, eventos e integrações; chamadas internas usam tipos adequados da linguagem. |
| RNF-07 | O sistema deve possuir testes unitários, de integração e de contrato da API, com atenção especial à IA e ao evento facial externo. |
| RNF-08 | Configurações e segredos devem vir de ambiente, sem valores sensíveis versionados. |
| RNF-09 | Convites e recuperação devem usar adaptador de SMTP ou API de provedor de e-mail. |
| RNF-10 | A aplicação acadêmica deve ser instalável e executável localmente no Windows. |
| RNF-11 | Preservar a instalação nativa no Windows com CompreFace dedicado e oferecer instalação local portátil com Docker Compose para os módulos entregues e seus serviços locais. A preparação e a execução devem ser reproduzíveis a partir do repositório nas plataformas validadas em [INF-07](../prompts/09-infraestrutura/INF-07.md "Aceite da instalação Docker em ambiente limpo"). |
| RNF-12 | A fase final de infraestrutura deve definir firewall/restrição de rede, exposição mínima de portas e isolamento dos serviços internos. |
| RNF-13 | A busca vetorial deve alcançar latência p95 de até dois segundos no ambiente e volume de teste documentados. |
| RNF-14 | Interfaces destinadas ao cliente devem ser responsivas para uso em celular. |
| RNF-15 | Logs não devem expor credenciais, onboarding completo, informações médicas ou dados biométricos desnecessários. |
| RNF-16 | Timestamps devem ser armazenados em UTC e expostos em ISO 8601, com conversão de apresentação configurável. |
| RNF-17 | Integrações e eventos repetíveis devem possuir estratégia de idempotência. |
| RNF-18 | Orquestrador usa busca semântica fixa e contexto limitado. Chat tem uma etapa LLM, ficha tem até duas e adaptação segue uma tentativa por etapa. Apenas cota confirmada do provedor permite uma troca em chat/ficha inicial para perfil gratuito qualificado, até duas/três chamadas físicas, respectivamente. Ingestão/busca mantêm tentativas limitadas. Medir p50/p95 total por rota, chamadas/tokens e busca separada. Metas, limites e provedor estão definidos em configuracao-ia-rag.md/ADR-004 e exigem ensaio real. |
| RNF-19 | Interfaces devem seguir uma referência visual única, com hierarquia legível, componentes consistentes, navegação por papel e linguagem em português. A reformulação do MVP ocorre por [UX-01](../prompts/11-experiencia-interface/UX-01.md "Plano visual, mapa de navegação e protótipos")–[UX-09](../prompts/11-experiencia-interface/UX-09.md "Aceitação visual, acessibilidade e regressão integrada"); telas de módulos futuros adotam o mesmo padrão. |
| RNF-20 | Fluxos entregues devem atender aos critérios selecionados de acessibilidade e usabilidade definidos em experiencia-e-interface.md: contraste, teclado/foco, alvos de toque, ampliação, responsividade, estados e erros compreensíveis. O aceite requer evidência no navegador com dados sintéticos, além dos testes funcionais; não equivale a certificação integral WCAG. |


## Firewall

“Adicionar firewall” é tratado como requisito de infraestrutura, não como
responsabilidade exclusiva do backend. A solução concreta será decidida na fase
final e deve cobrir, no mínimo:

- serviços da aplicação acessíveis apenas em loopback;
- PostgreSQL em loopback e Qdrant em diretório persistente local;
- administração de identidade restrita;
- limites de origem, tamanho de requisição e taxa quando aplicáveis;
- documentação das regras para o ambiente acadêmico.

## Experiência e apresentação

RNF-19/RNF-20 foram acrescentados por solicitação do responsável em 2026-11-19.
A [especificação de experiência](experiencia-e-interface.md) define o escopo e
os critérios mensuráveis; a [validação visual](../testes/reformulacao-visual.md)
explica os ensaios futuros. A criação dos prompts não implementa nem aprova telas.
