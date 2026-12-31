---
name: branch
description: Verbindliche Regeln für neue Git-Branches in diesem Repo (Conventional Branch, Kurzformen wie feat und fix). IMMER laden, bevor ein Branch angelegt oder umbenannt wird ("git switch -c", "git checkout -b", "git branch", "git worktree add -b") oder ein Branchname vorgeschlagen wird, auch bei "neuer Branch", "branch erstellen" oder wenn der Branch nur ein Teilschritt einer größeren Aufgabe ist.
---

# Branch

## Ablauf

1. `git status` und `git branch -a` ansehen. Gibt es schon einen passenden Branch, diesen nennen statt einen zweiten anzulegen.
2. Typ und Beschreibung nach den Regeln unten wählen.
3. Basis ist der aktuelle Stand von `main`: erst `git fetch origin`, dann `git switch -c <name> --no-track origin/main`.
4. Soll der Branch auf einem anderen Stand aufbauen (z. B. auf noch nicht gemergten Commits), vorher nachfragen.
5. Nicht committete Änderungen nicht verwerfen oder stashen, ohne zu fragen.

Pushen ist nicht Teil dieses Skills.

## Conventional Branch

Quelle: https://conventionalbranch.org/de/ (Version 1.1.0), hier sinngemäß zusammengefasst.

### Aufbau

```
<Typ>/<Beschreibung>
```

Ausnahme sind die Trunk-Branches `main`, `master` und `develop`: ohne Präfix.

### Typen

Wo es eine Kurzform gibt, MUSS in diesem Repo die Kurzform verwendet werden.

| Typ | Verwendung | Nicht verwenden |
|---|---|---|
| `feat/` | neue Funktion | `feature/` |
| `fix/` | Fehlerbehebung | `bugfix/` |
| `hotfix/` | dringende Fehlerbehebung | |
| `release/` | Release vorbereiten, z. B. `release/v1.2.0` | |
| `chore/` | alles ohne neue Funktion oder Fix: Doku, Abhängigkeiten, Konfiguration, Refactoring, Tests, CI | |

Commit-Typen wie `docs/`, `refactor/` oder `test/` sind keine Branch-Typen.

Die Spezifikation kennt außerdem Präfixe für KI-Agenten (`ai/`, `claude/`, `codex/`, `copilot/`, `cursor/`). Hier zählt der Zweck: auch Agenten nutzen die Typen aus der Tabelle, außer der Benutzer verlangt ein Agenten-Präfix.

### Regeln für die Beschreibung

1. Nur `a-z`, `0-9`, `-` (trennt Wörter) und `.` (z. B. in Versionsnummern). Keine Großbuchstaben, Umlaute, Unterstriche, Leerzeichen oder weiteren Schrägstriche.
2. `-` und `.` nicht am Anfang oder Ende, nicht doppelt und nicht nebeneinander.
3. Kurz und klar, auf Englisch (wie die Commits), möglichst 2 bis 5 Wörter.
4. Gibt es ein Ticket, gehört die Nummer klein geschrieben an den Anfang: `PROJ-123` wird zu `feat/proj-123-tool-permissions`. Keine Nummer erfinden.

### Prüfen

Der Name MUSS auf diesen Ausdruck passen:

```
^(main|master|develop|(feat|fix|hotfix|release|chore)/[a-z0-9]+([.-][a-z0-9]+)*)$
```

### Beispiele

```
feat/server-categories
fix/duplicate-audit-entries
hotfix/token-leak
release/v0.1.0
chore/update-dependencies
```

Ungültig: `feature/add-login` (Langform), `feat/Add-Login` (Großbuchstaben), `fix/header_bug` (Unterstrich), `feat/new--login` (doppelter Bindestrich), `docs/readme` (unbekannter Typ).
