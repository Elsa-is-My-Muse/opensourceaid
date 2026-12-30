<p align="center">
  <img src="docs/assets/banner.svg" alt="OpenSourceAid — Dê uma mão, ou uma GPU, a projetos de código aberto que precisam" width="100%">
</p>

# OpenSourceAid

**Dê uma mão — ou uma GPU — a projetos de código aberto que precisam.**

OpenSourceAid é um hub de ajuda mútua voluntária para código aberto. Alguns projetos ficam parados por anos com um bug que ninguém tem tempo de investigar, uma suíte de testes que ninguém consegue rodar ou uma documentação que ninguém escreveu. Alguns estudantes e mantenedores têm um experimento claro para fazer, mas não têm capacidade de computação sobrando. Do outro lado, há desenvolvedores com uma hora livre, uma habilidade ou uma máquina ociosa.

Este repositório é onde os dois lados se encontram — e onde cada contribuição é registrada, verificada e celebrada.

[![Validar dados](../../actions/workflows/validate.yml/badge.svg)](../../actions/workflows/validate.yml)
[![Licença: MIT](https://img.shields.io/badge/license-MIT-2f6f4e.svg)](LICENSE)
[![PRs bem-vindos](https://img.shields.io/badge/PRs-welcome-b45309.svg)](CONTRIBUTING.md)
[![Idiomas](https://img.shields.io/badge/README-9%20languages-1f2933.svg)](#idiomas)

**Leia no seu idioma:**
[English](README.md) ·
[简体中文](README.zh-CN.md) ·
[日本語](README.ja.md) ·
[한국어](README.ko.md) ·
[Español](README.es.md) ·
[Deutsch](README.de.md) ·
[Français](README.fr.md) ·
[Português (BR)](README.pt-BR.md) ·
[Русский](README.ru.md)

---

## Escolha o seu caminho

| Estou aqui para… | Comece aqui |
| --- | --- |
| **Conseguir ajuda** para um projeto travado | [Abrir uma solicitação de projeto](../../issues/new?template=project-help.yml) |
| **Dar uma mão** — código, revisão, testes, documentação, tradução | [Ver solicitações abertas](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) |
| **Registrar uma contribuição** que você já entregou | [Enviar um registro de contribuição](../../issues/new?template=contribution.yml) |
| **Se cadastrar como voluntário** para que as pessoas possam encontrar você | [Entrar na lista de voluntários](../../issues/new?template=join-volunteer.yml) |
| **Compartilhar um projeto, uma experiência ou encontrar um parceiro** | [Iniciar um tópico na comunidade](../../issues/new?template=community.yml) |

Não é preciso conta, cartão de crédito nem compromisso de longo prazo para ajudar. Dez minutos reproduzindo um bug já são uma contribuição de verdade.

---

## Como funciona

### Se o seu projeto está travado

1. **Abra uma solicitação** com o [formulário de ajuda para projetos](../../issues/new?template=project-help.yml). Link o repositório público (ou uma reprodução mínima), descreva exatamente onde você está travado, o que já tentou e como é um bom resultado.
2. **Converse com quem vai ajudar** no tópico da issue. Responda às perguntas, compartilhe o que tiver e mantenha o escopo pequeno.
3. **Feche o ciclo.** Quando algo for corrigido ou revisado, diga o que foi entregue e link o commit ou PR. Quem ajudou registra, ou você mesmo pode registrar.

Solicitações que pedem computação devem informar **a tarefa, o uso esperado e o que conta como uma execução bem-sucedida**. Solicitações sem projeto público também valem — use [comunidade](../../issues/new?template=community.yml) para delimitar um primeiro.

### Se você quer ajudar

1. **Escolha uma solicitação** na [lista de ajuda procurada](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) — ou qualquer projeto público que você já conheça.
2. **Diga "vou dar uma olhada"** no tópico e indique o que pretende analisar, para que duas pessoas não façam o mesmo trabalho.
3. **Entregue em aberto.** Reproduza o problema, explique o erro, revise um PR, melhore o README, adicione um teste ou envie uma correção ao projeto upstream seguindo as regras dele. Publique o resultado de volta no tópico com **o que mudou, como você verificou e o que ainda está sem verificação**.

### O que conta como contribuição

| Contribuição | Exemplos |
| --- | --- |
| Pull request | Correção de bug, funcionalidade, refatoração, correção de dependência ou de segurança |
| Patch | Uma correção entregue por meio de uma issue quando o upstream não aceita PRs |
| Revisão de código | Análise de uma release, PR ou design com achados concretos |
| Reprodução / verificação | Reproduzir um bug na sua plataforma, verificar uma correção em um dispositivo seu |
| Documentação | README, tutoriais, guias de solução de problemas, traduções |
| Testes | Testes de regressão, correções de CI, verificações multiplataforma |
| Computação | Rodar um experimento delimitado no seu hardware ocioso e publicar os resultados |

---

## Contribuições verificadas

*Os números ao vivo estão em [CONTRIBUTIONS.md](CONTRIBUTIONS.md), [HALL_OF_FAME.md](HALL_OF_FAME.md) e [docs/index.html](docs/index.html).*

O [registro de contribuições](CONTRIBUTIONS.md), o [Hall da Fama](HALL_OF_FAME.md) e o [painel ao vivo](docs/index.html) são gerados a partir de [`data/contributions.json`](data/contributions.json) e [`data/volunteers.json`](data/volunteers.json). Nada é contado apenas por uma declaração: cada registro leva a um PR, issue ou commit público no upstream.

### Como a contagem funciona

- **Mesclado (Merged)** — o GitHub mostra que o PR upstream foi mesclado.
- **Aceito manualmente (Accepted manually)** — o PR não foi mesclado diretamente, mas há confirmação do mantenedor ou um commit upstream rastreável.
- **Aberto (Open)** — o PR upstream ainda está aberto.
- **Fechado, não aceito (Closed, not accepted)** — o PR foi fechado sem evidência de adoção.
- **Aceito = Mesclado + Aceito manualmente.** Um teste que passa, uma aprovação e uma mesclagem de fato são verificados separadamente.
- Os registros são deduplicados por repositório upstream e número de PR. Coautores recebem crédito em cada registro que compartilham; cada PR conta uma única vez no site inteiro.
- Leia as [regras completas de contagem](CONTRIBUTING.md#how-records-are-verified) e o [manual do mantenedor](docs/guides/maintainer-handbook.md).

---

## Reconhecimento: o Hall da Fama

Todo mundo com uma contribuição verificada ganha um lugar no [Hall da Fama](HALL_OF_FAME.md), com níveis que crescem conforme o trabalho aceito:

| Nível | O que é preciso |
| --- | --- |
| **Core Hand** (Mão fundamental) | 10 ou mais PRs upstream aceitos |
| **Skilled Hand** (Mão experiente) | 3 ou mais PRs upstream aceitos |
| **Rising Hand** (Mão em ascensão) | 1 ou mais PRs upstream aceitos |
| **Newcomer** (Recém-chegado) | Uma revisão, reprodução, documentação, teste ou tradução verificada |
| **Voluntário registrado** | Se cadastrou para ajudar; a primeira contribuição está a caminho |

Reconhecimento é para quem aparece, não para número de seguidores. Uma revisão cuidadosa ou uma reprodução limpa são tratadas como trabalho de primeira classe.

---

## Idiomas

Este hub foi feito para uma comunidade mundial:

- READMEs: English, 简体中文, 日本語, 한국어, Español, Deutsch, Français, Português (BR), Русский.
- Os formulários de issue aceitam qualquer idioma — escreva no idioma em que você se sentir mais confortável.
- Traduções dos guias e do README são bem-vindas e contam como contribuições. Veja o [guia de tradução](docs/guides/translations.md).

---

## Segurança e regras básicas

- **Apenas links públicos.** Nunca publique chaves de API, senhas, registros de chats privados ou código confidencial de empresas. Veja [SECURITY.md](SECURITY.md).
- **Consentimento primeiro.** Antes de nomear alguém como coautor ou publicar a história da pessoa, pergunte.
- **Ajuda voluntária, não um contrato.** Ninguém promete prazo nem correção. Delimite bem os pedidos e seja gentil com o tempo dos outros.
- **Seja uma pessoa decente.** Leia o [Código de Conduta](CODE_OF_CONDUCT.md).
- Este hub registra contribuições e ajuda as pessoas a se encontrarem. O código do projeto fica em cada repositório upstream e segue as regras e a licença dele.

---

## Roadmap

- **Computação para estudantes** — conectar projetos liderados por estudantes a voluntários que possam rodar um experimento delimitado ou ajudar a tornar o design mais barato de rodar. Ainda não está aberto; conte para nós o que você está construindo em [comunidade](../../issues/new?template=community.yml).
- **Painel automático de solicitações abertas** — o [painel](docs/index.html) sincroniza automaticamente issues abertas com a label `help wanted`.
- **Perfis de voluntários** — uma página de perfil mantida pela própria pessoa em [`profiles/`](profiles/), com habilidades, fuso horário e interesses atuais.
- **Mais idiomas** — traduções da comunidade com crédito na parede.

---

## Apoie o hub

- **Dê uma estrela neste repositório** se quiser que mais projetos de código aberto travados encontrem uma mão amiga — estrelas são como novos mantenedores descobrem o hub.
- **Compartilhe** com um projeto ou uma pessoa que possa usar. Um post no seu idioma ajuda mais do que você imagina.
- **Traga uma contribuição** — o primeiro registro no livro faz a ideia ser real.

<p align="center">
  <a href="../../issues/new?template=project-help.yml"><b>Pedir ajuda</b></a> ·
  <a href="../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22"><b>Dar uma mão</b></a> ·
  <a href="../../issues/new?template=contribution.yml"><b>Registrar uma contribuição</b></a>
</p>
