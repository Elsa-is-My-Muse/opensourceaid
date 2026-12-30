<p align="center">
  <img src="docs/assets/banner.svg" alt="OpenSourceAid — Prêtez main-forte, ou une GPU, aux projets open source qui en ont besoin" width="100%">
</p>

# OpenSourceAid

**Prêtez main-forte — ou une GPU — aux projets open source qui en ont besoin.**

OpenSourceAid est un hub d'entraide bénévole pour l'open source. Certains projets restent des années bloqués sur un bug que personne n'a le temps de traquer, une suite de tests que personne ne parvient à lancer, ou une documentation que personne n'a rédigée. Certains étudiants et mainteneurs ont une expérience bien précise à mener, mais aucune machine disponible. En face, des développeurs ont une heure, une compétence ou une machine qui ne sert pas.

Ce dépôt est l'endroit où ces deux mondes se rencontrent — et où chaque contribution est enregistrée, vérifiée et mise à l'honneur.

[![Validation des données](../../actions/workflows/validate.yml/badge.svg)](../../actions/workflows/validate.yml)
[![Licence : MIT](https://img.shields.io/badge/license-MIT-2f6f4e.svg)](LICENSE)
[![PR bienvenues](https://img.shields.io/badge/PRs-welcome-b45309.svg)](CONTRIBUTING.md)
[![Langues](https://img.shields.io/badge/README-9%20languages-1f2933.svg)](#languages)

**Lire dans votre langue :**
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

## Choisissez votre voie

| Je suis ici pour… | Commencer ici |
| --- | --- |
| **Trouver de l'aide** pour un projet bloqué | [Ouvrir une demande de projet](../../issues/new?template=project-help.yml) |
| **Donner un coup de main** — code, revue, tests, doc, traduction | [Parcourir les demandes ouvertes](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) |
| **Enregistrer une contribution** que vous avez déjà livrée | [Soumettre une contribution](../../issues/new?template=contribution.yml) |
| **Vous inscrire comme bénévole** pour qu'on puisse vous trouver | [Rejoindre la liste des bénévoles](../../issues/new?template=join-volunteer.yml) |
| **Partager un projet, une expérience ou trouver un partenaire** | [Lancer un fil communautaire](../../issues/new?template=community.yml) |

Aucun compte, aucune carte bancaire et aucun engagement sur le long terme ne sont nécessaires pour aider. Dix minutes passées à reproduire un bug sont une vraie contribution.

---

## Comment ça marche

### Si votre projet est bloqué

1. **Ouvrez une demande** avec le [formulaire d'aide au projet](../../issues/new?template=project-help.yml). Mettez le lien du dépôt public (ou une reproduction minimale), décrivez précisément où vous bloquez, ce que vous avez déjà essayé et à quoi ressemble un bon résultat.
2. **Échangez avec les bénévoles** dans le fil de l'issue. Répondez aux questions, partagez ce que vous avez, gardez le périmètre restreint.
3. **Bouclez la boucle.** Quand quelque chose est corrigé ou relu, dites ce qui a été livré et mettez le lien du commit ou de la PR. Votre bénévole l'enregistre, ou vous pouvez le faire vous-même.

Les demandes qui portent sur du calcul doivent préciser **la tâche, l'usage prévu et ce qui compte comme exécution réussie**. Les demandes sans projet public sont aussi acceptées — utilisez [Communauté](../../issues/new?template=community.yml) pour cadrer le sujet d'abord.

### Si vous voulez aider

1. **Choisissez une demande** dans la [liste des besoins d'aide](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) — ou n'importe quel projet public que vous connaissez déjà.
2. **Dites « Je jette un œil »** dans le fil et précisez ce que vous comptez examiner, pour que deux personnes ne fassent pas le même travail.
3. **Livrez en public.** Reproduisez le problème, expliquez l'erreur, relisez une PR, améliorez le README, ajoutez un test ou envoyez un correctif au projet amont selon ses propres règles. Publiez le résultat dans le fil avec **ce qui a changé, comment vous l'avez vérifié et ce qui reste non vérifié**.

### Ce qui compte comme contribution

| Contribution | Exemples |
| --- | --- |
| Pull request | Correction de bug, fonctionnalité, refactorisation, mise à jour de dépendance ou correctif de sécurité |
| Patch | Un correctif livré via une issue quand l'amont n'accepte pas les PR |
| Revue de code | Analyse d'une version, d'une PR ou d'un design avec des constats concrets |
| Reproduction / vérification | Reproduire un bug sur votre plateforme, vérifier un correctif sur votre propre appareil |
| Documentation | README, tutoriels, guides de dépannage, traductions |
| Tests | Tests de régression, corrections de CI, vérifications multiplateformes |
| Calcul | Lancer une expérience bornée sur votre matériel disponible et publier les résultats |

---

## Contributions vérifiées

*Les chiffres en direct se trouvent dans le [registre des contributions](CONTRIBUTIONS.md), le [Hall of Fame](HALL_OF_FAME.md) et le [tableau de bord en direct](docs/index.html).*

Le [registre des contributions](CONTRIBUTIONS.md), le [Hall of Fame](HALL_OF_FAME.md) et le [tableau de bord en direct](docs/index.html) sont générés à partir de [`data/contributions.json`](data/contributions.json) et [`data/volunteers.json`](data/volunteers.json). Rien n'est compté sur simple déclaration : chaque entrée renvoie à une PR, une issue ou un commit public en amont.

### Comment le décompte fonctionne

- **Fusionnée** — GitHub indique que la PR amont est fusionnée.
- **Acceptée manuellement** — la PR n'a pas été fusionnée directement, mais il existe une confirmation d'un mainteneur ou un commit amont traçable.
- **Ouverte** — la PR amont est encore ouverte.
- **Fermée, non acceptée** — la PR a été fermée sans preuve d'adoption.
- **Acceptée = Fusionnée + Acceptée manuellement.** Un test qui passe, une approbation et une fusion réelle sont vérifiés séparément.
- Les entrées sont dédoublonnées par dépôt amont et numéro de PR. Les co-auteurs sont crédités sur chaque entrée qu'ils partagent ; chaque PR n'est comptée qu'une fois sur l'ensemble du site.
- Consultez les [règles de décompte complètes](CONTRIBUTING.md#how-records-are-verified) et le [manuel du mainteneur](docs/guides/maintainer-handbook.md).

---

## Reconnaissance : le Hall of Fame

Toute personne ayant une contribution vérifiée a sa place dans le [Hall of Fame](HALL_OF_FAME.md), avec des niveaux qui progressent au rythme du travail accepté :

| Niveau | Ce qu'il faut |
| --- | --- |
| **Core Hand** (main de cœur) | 10 PR amont acceptées ou plus |
| **Skilled Hand** (main habile) | 3 PR amont acceptées ou plus |
| **Rising Hand** (main montante) | 1 PR amont acceptée ou plus |
| **Newcomer** (nouveau venu) | Une revue, une reproduction, de la doc, un test ou une traduction vérifiés |
| **Bénévole inscrit** | Inscrit pour aider ; première contribution en route |

La reconnaissance récompense celles et ceux qui se présentent, pas le nombre d'abonnés. Une revue minutieuse ou une reproduction propre compte comme un travail de premier ordre.

---

## Langues

Ce hub est conçu pour une communauté mondiale :

- READMEs : English, 简体中文, 日本語, 한국어, Español, Deutsch, Français, Português (BR), Русский.
- Les formulaires d'issue acceptent toutes les langues — écrivez dans celle avec laquelle vous êtes le plus à l'aise.
- Les traductions des guides et du README sont bienvenues et comptent comme des contributions. Voir le [guide de traduction](docs/guides/translations.md).

---

## Sécurité et règles de base

- **Liens publics uniquement.** Ne publiez jamais de clés d'API, de mots de passe, de journaux de discussion privés ou de code confidentiel d'entreprise. Voir [SECURITY.md](SECURITY.md).
- **Le consentement d'abord.** Avant de citer quelqu'un comme co-auteur ou de publier son histoire, demandez-lui.
- **De l'entraide bénévole, pas un contrat.** Personne ne promet de délai ni de correctif. Gardez les demandes modestes et soyez bienveillants avec le temps des autres.
- **Soyez une personne décente.** Lisez le [Code de conduite](CODE_OF_CONDUCT.md).
- Ce hub enregistre les contributions et aide les gens à se rencontrer. Le code des projets reste dans chaque dépôt amont et suit ses règles et sa licence.

---

## Feuille de route

- **Du calcul pour les étudiants** — mettre en relation les projets portés par des étudiants avec des bénévoles capables de lancer une expérience bornée ou d'aider à rendre le design moins coûteux à faire tourner. Pas encore ouvert ; dites-nous ce que vous construisez dans [Communauté](../../issues/new?template=community.yml).
- **Tableau des demandes ouvertes généré automatiquement** — le [tableau de bord](docs/index.html) synchronise automatiquement les issues `help wanted` ouvertes.
- **Profils des bénévoles** — une page de profil que vous entretenez dans [`profiles/`](profiles/), avec compétences, fuseau horaire et centres d'intérêt actuels.
- **Plus de langues** — des traductions communautaires, créditées sur le mur.

---

## Soutenir le hub

- **Ajoutez une étoile à ce dépôt** si vous voulez que davantage de projets open source bloqués trouvent une main secourable — les étoiles sont ce qui permet aux nouveaux mainteneurs de découvrir le hub.
- **Partagez-le** avec un projet ou une personne qui en profiterait. Une publication dans votre langue aide plus que vous ne le pensez.
- **Apportez une contribution** — la première entrée du registre rend l'idée réelle.

<p align="center">
  <a href="../../issues/new?template=project-help.yml"><b>Demander de l'aide</b></a> ·
  <a href="../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22"><b>Donner un coup de main</b></a> ·
  <a href="../../issues/new?template=contribution.yml"><b>Enregistrer une contribution</b></a>
</p>
