<p align="center">
  <img src="docs/assets/banner.svg" alt="OpenSourceAid — Hilf Open-Source-Projekten, die Unterstützung brauchen – mit Zeit oder einer GPU" width="100%">
</p>

# OpenSourceAid

**Hilf Open-Source-Projekten, die Unterstützung brauchen – mit Zeit oder einer GPU.**

OpenSourceAid ist ein ehrenamtlicher Hub für gegenseitige Hilfe rund um Open Source. Manche Projekte hängen jahrelang an einem Bug, für den niemand Zeit hat, an einer Testsuite, die niemand zum Laufen bringt, oder an einer Dokumentation, die niemand aufgeschrieben hat. Manche Studierenden und Maintainer haben ein klares Experiment im Kopf, aber keine freie Rechenleistung. Auf der anderen Seite haben Entwicklerinnen und Entwickler eine Stunde Zeit, eine Fähigkeit oder eine Maschine, die nur herumsteht.

Dieses Repository ist der Ort, an dem beide Seiten zueinanderfinden – und an dem jeder Beitrag erfasst, verifiziert und gewürdigt wird.

[![Datenvalidierung](../../actions/workflows/validate.yml/badge.svg)](../../actions/workflows/validate.yml)
[![Lizenz: MIT](https://img.shields.io/badge/license-MIT-2f6f4e.svg)](LICENSE)
[![PRs willkommen](https://img.shields.io/badge/PRs-welcome-b45309.svg)](CONTRIBUTING.md)
[![Sprachen](https://img.shields.io/badge/README-9%20languages-1f2933.svg)](#languages)

**In deiner Sprache lesen:**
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

## Wähle deinen Weg

| Ich bin hier, um … | Hier starten |
| --- | --- |
| **Hilfe zu holen** für ein Projekt, das feststeckt | [Projektanfrage stellen](../../issues/new?template=project-help.yml) |
| **Mit anzupacken** — Code, Review, Tests, Doku, Übersetzung | [Offene Anfragen durchsuchen](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) |
| **Einen Beitrag zu registrieren**, den du schon geliefert hast | [Beitrag einreichen](../../issues/new?template=contribution.yml) |
| **Sich als Freiwillige*r einzutragen**, damit man dich findet | [Freiwilligenliste beitreten](../../issues/new?template=join-volunteer.yml) |
| **Ein Projekt, eine Erfahrung zu teilen oder jemanden zu finden** | [Community-Thread starten](../../issues/new?template=community.yml) |

Zum Helfen brauchst du kein Konto, keine Kreditkarte und keine langfristige Verpflichtung. Zehn Minuten, in denen du einen Bug reproduzierst, sind ein echter Beitrag.

---

## So funktioniert es

### Wenn dein Projekt feststeckt

1. **Stelle eine Anfrage** mit dem [Projekt-Hilfe-Formular](../../issues/new?template=project-help.yml). Verlinke das öffentliche Repository (oder eine minimale Reproduktion), beschreibe genau, wo du feststeckst, was du schon versucht hast und wie ein gutes Ergebnis aussieht.
2. **Sprich mit den Helfenden** im Issue-Thread. Beantworte Fragen, teile, was du hast, und halte den Umfang klein.
3. **Schließe den Kreis.** Wenn etwas behoben oder geprüft ist, sag, was gelandet ist, und verlinke den Commit oder PR. Dein Helfer registriert es, oder du kannst es selbst tun.

Anfragen für Rechenleistung sollten **die Aufgabe, den erwarteten Ressourcenbedarf und was als erfolgreicher Lauf zählt** angeben. Anfragen ohne öffentliches Projekt sind auch in Ordnung — nutze [Community](../../issues/new?template=community.yml), um zuerst den Rahmen abzustecken.

### Wenn du helfen möchtest

1. **Wähle eine Anfrage** aus der [Help-wanted-Liste](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) — oder ein beliebiges öffentliches Projekt, das du bereits kennst.
2. **Sag „Ich schaue mir das an“** im Thread und nenne, was du dir ansehen willst, damit niemand doppelt arbeitet.
3. **Liefere offen.** Reproduziere das Problem, erkläre den Fehler, reviewe einen PR, verbessere die README, füge einen Test hinzu oder reiche einen Fix nach den Regeln des Upstream-Projekts ein. Poste das Ergebnis im Thread mit **was geändert wurde, wie du es verifiziert hast und was noch unverifiziert ist**.

### Was als Beitrag zählt

| Beitrag | Beispiele |
| --- | --- |
| Pull Request | Bugfix, Feature, Refactoring, Abhängigkeits- oder Sicherheitsfix |
| Patch | Ein Fix über ein Issue, wenn Upstream keine PRs annimmt |
| Code-Review | Durchsicht eines Releases, PR oder Designs mit konkreten Befunden |
| Reproduktion / Verifikation | Einen Bug auf deiner Plattform reproduzieren, einen Fix auf deinem eigenen Gerät verifizieren |
| Dokumentation | README, Tutorials, Fehlerbehebungsleitfäden, Übersetzungen |
| Tests | Regressionstests, CI-Fixes, plattformübergreifende Prüfungen |
| Rechenleistung | Ein begrenztes Experiment auf deiner freien Hardware laufen lassen und die Ergebnisse veröffentlichen |

---

## Verifizierte Beiträge

*Die aktuellen Zahlen findest du im [Beitragsregister](CONTRIBUTIONS.md), in der [Hall of Fame](HALL_OF_FAME.md) und im [Live-Dashboard](docs/index.html).*

Das [Beitragsregister](CONTRIBUTIONS.md), die [Hall of Fame](HALL_OF_FAME.md) und das [Live-Dashboard](docs/index.html) werden aus [`data/contributions.json`](data/contributions.json) und [`data/volunteers.json`](data/volunteers.json) generiert. Nichts wird allein aufgrund einer Behauptung gezählt: Jeder Eintrag verlinkt einen öffentlichen Upstream-PR, ein Issue oder einen Commit.

### So wird gezählt

- **Merged** — GitHub zeigt, dass der Upstream-PR gemergt ist.
- **Manuell akzeptiert** — der PR wurde nicht direkt gemergt, aber es gibt eine Bestätigung der Maintainer oder einen nachvollziehbaren Upstream-Commit.
- **Offen** — der Upstream-PR ist noch offen.
- **Geschlossen, nicht akzeptiert** — der PR wurde ohne Nachweis der Übernahme geschlossen.
- **Akzeptiert = Merged + manuell akzeptiert.** Ein bestandener Test, eine Freigabe und ein tatsächlicher Merge werden getrennt verifiziert.
- Einträge werden nach Upstream-Repository und PR-Nummer dedupliziert. Co-Autorinnen und Co-Autoren werden bei jedem Eintrag genannt, den sie teilen; jeder PR zählt projektweit nur einmal.
- Lies die vollständigen [Zählregeln](CONTRIBUTING.md#how-records-are-verified) und das [Maintainer-Handbuch](docs/guides/maintainer-handbook.md).

---

## Anerkennung: die Hall of Fame

Alle mit einem verifizierten Beitrag erhalten einen Platz in der [Hall of Fame](HALL_OF_FAME.md), mit Stufen, die mit akzeptierter Arbeit wachsen:

| Stufe | Voraussetzung |
| --- | --- |
| **Core Hand** (Kernhelfer*in) | 10+ akzeptierte Upstream-PRs |
| **Skilled Hand** (erfahrene*r Helfer*in) | 3+ akzeptierte Upstream-PRs |
| **Rising Hand** (Nachwuchshelfer*in) | 1+ akzeptierter Upstream-PR |
| **Newcomer** (Neuankömmling) | Ein verifiziertes Review, eine Repro, Doku, ein Test oder eine Übersetzung |
| **Registrierte*r Freiwillige*r** | Zum Helfen angemeldet; der erste Beitrag ist unterwegs |

Anerkennung gilt Menschen, die auftauchen, nicht Follower-Zahlen. Ein sorgfältiges Review oder eine saubere Reproduktion zählt als vollwertige Arbeit.

---

## Sprachen

Dieser Hub ist für eine weltweite Community gebaut:

- READMEs: English, 简体中文, 日本語, 한국어, Español, Deutsch, Français, Português (BR), Русский.
- Issue-Formulare akzeptieren jede Sprache — schreib in der Sprache, in der du dich am wohlsten fühlst.
- Übersetzungen von Leitfäden und der README sind willkommen und zählen als Beiträge. Siehe den [Übersetzungsleitfaden](docs/guides/translations.md).

---

## Sicherheit und Grundregeln

- **Nur öffentliche Links.** Poste niemals API-Schlüssel, Passwörter, private Chatprotokolle oder firmenvertraulichen Code. Siehe [SECURITY.md](SECURITY.md).
- **Einwilligung zuerst.** Bevor du jemanden als Co-Autor*in nennst oder seine Geschichte veröffentlichst, frag nach.
- **Freiwilligenhilfe, kein Vertrag.** Niemand verspricht einen Termin oder einen Fix. Halte Anfragen klein und sei rücksichtsvoll mit der Zeit.
- **Sei ein anständiger Mensch.** Lies den [Verhaltenskodex](CODE_OF_CONDUCT.md).
- Dieser Hub erfasst Beiträge und hilft Menschen, sich zu finden. Projektcode liegt in jedem Upstream-Repository und folgt dessen Regeln und Lizenz.

---

## Fahrplan

- **Rechenleistung für Studierende** — Studierendenprojekte mit Freiwilligen zusammenbringen, die ein begrenztes Experiment laufen lassen oder helfen, das Design günstiger im Betrieb zu machen. Noch nicht offen; erzähl uns in [Community](../../issues/new?template=community.yml), was du baust.
- **Automatisch generiertes Board offener Anfragen** — das [Dashboard](docs/index.html) synchronisiert offene `help wanted`-Issues automatisch.
- **Freiwilligenprofile** — eine selbst gepflegte Profilseite in [`profiles/`](profiles/) mit Fähigkeiten, Zeitzone und aktuellen Interessen.
- **Mehr Sprachen** — Community-Übersetzungen mit Namensnennung an der Wand.

---

## Unterstütze den Hub

- **Gib diesem Repository einen Star**, wenn mehr feststeckende Open-Source-Projekte eine helfende Hand finden sollen — Stars sind der Weg, wie neue Maintainer den Hub entdecken.
- **Teile ihn** mit einem Projekt oder einer Person, die ihn gebrauchen kann. Ein Post in deiner Sprache hilft mehr, als du denkst.
- **Bring einen Beitrag** — der erste Eintrag im Register macht die Idee real.

<p align="center">
  <a href="../../issues/new?template=project-help.yml"><b>Hilfe anfragen</b></a> ·
  <a href="../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22"><b>Mit anpacken</b></a> ·
  <a href="../../issues/new?template=contribution.yml"><b>Beitrag registrieren</b></a>
</p>
