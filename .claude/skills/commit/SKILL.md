---
name: commit
description: Verbindliche Regeln für jeden Git-Commit in diesem Repo (kurz, Conventional Commits 1.0.0). IMMER laden, bevor "git commit" ausgeführt oder eine Commit-Nachricht formuliert wird, auch bei "committe das", "commit", "einchecken" oder wenn ein Commit nur ein Teilschritt einer größeren Aufgabe ist.
---

# Commit

## Ablauf

1. `git status` und `git diff` (bzw. `git diff --staged`) ansehen.
2. Nur Dateien stagen, die zur Änderung gehören. Keine Secrets (`.env`, Tokens, Zugangsdaten).
3. Betrifft der Diff mehrere unabhängige Themen, in mehrere Commits aufteilen.
4. Die Prüfungen ausführen, die `CLAUDE.md` vor jedem Commit verlangt (`ruff format --check`, `ruff check`, `pyright`, `pytest`). Nur committen, wenn sie fehlerfrei laufen.
5. Sind `.py`- oder `.pyi`-Dateien gestagt: vor jedem Commit den Subagent `python-convention-reviewer` ausführen und auf das Ergebnis warten. Nur bei `BESTANDEN` committen. Sonst die Verstöße nennen, beheben, neu stagen und erneut prüfen. Trotz Verstößen nur committen, wenn der Benutzer das ausdrücklich verlangt.
6. Nachricht nach den Regeln unten schreiben und committen.

Nur committen, wenn der Benutzer darum bittet. Pushen ist nicht Teil dieses Skills.

## Kurz halten

- Kopfzeile höchstens 72 Zeichen, möglichst unter 50.
- Im Normalfall nur die Kopfzeile.
- Textkörper nur, wenn das *Warum* nicht offensichtlich ist, dann höchstens 3 Zeilen.
- Keine Aufzählung der geänderten Dateien.
- Beschreibung auf Englisch, im Imperativ, klein beginnend, ohne Punkt am Ende.
- Vorgeschriebene Attributions-Fußzeilen (z. B. `Co-Authored-By:`) bleiben erhalten.

## Conventional Commits 1.0.0

Quelle: https://www.conventionalcommits.org/de/v1.0.0/ (CC BY 3.0), hier sinngemäß zusammengefasst.

### Aufbau

```
<Typ>[optionaler Gültigkeitsbereich][!]: <Beschreibung>

[optionaler Textkörper]

[optionale Fußzeilen]
```

### Regeln

1. Jeder Commit MUSS mit einem Typ (Nomen wie `feat`, `fix`) beginnen, gefolgt von optionalem Gültigkeitsbereich, optionalem `!` und zwingend Doppelpunkt plus Leerzeichen.
2. `feat` MUSS verwendet werden, wenn neue Funktionalität hinzukommt.
3. `fix` MUSS verwendet werden, wenn ein Fehler behoben wird.
4. Ein Gültigkeitsbereich KANN angegeben werden: ein Nomen in Klammern für den betroffenen Codeteil, z. B. `fix(parser):`.
5. Nach Doppelpunkt und Leerzeichen MUSS eine kurze Beschreibung der Änderung folgen.
6. Ein Textkörper KANN folgen; er MUSS durch eine Leerzeile getrennt sein.
7. Der Textkörper ist formlos und kann mehrere Absätze haben.
8. Fußzeilen KÖNNEN nach einer Leerzeile folgen: Schlüsselwort, dann `: ` oder ` #`, dann Wert (wie git-Trailer).
9. Schlüsselwörter MÜSSEN Bindestriche statt Leerzeichen nutzen (`Reviewed-by`). Ausnahme: `BREAKING CHANGE`.
10. Werte dürfen Leerzeichen und Zeilenumbrüche enthalten; sie enden beim nächsten gültigen Schlüsselwort.
11. Breaking Changes MÜSSEN im Präfix oder in einer Fußzeile angegeben werden.
12. Als Fußzeile: `BREAKING CHANGE: <Beschreibung>`, in Großbuchstaben.
13. Im Präfix: `!` direkt vor dem Doppelpunkt. Dann KANN die Fußzeile entfallen, und die Beschreibung erklärt den Breaking Change.
14. Andere Typen als `feat` und `fix` sind erlaubt.
15. Groß-/Kleinschreibung ist egal, außer bei `BREAKING CHANGE`.
16. `BREAKING-CHANGE` ist in Fußzeilen gleichbedeutend mit `BREAKING CHANGE`.

### Typen

| Typ | Verwendung | SemVer |
|---|---|---|
| `feat` | neue Funktion | MINOR |
| `fix` | Fehlerbehebung | PATCH |
| `docs` | nur Dokumentation | - |
| `style` | Formatierung ohne Logikänderung | - |
| `refactor` | Umbau ohne neue Funktion oder Fix | - |
| `perf` | Performance | - |
| `test` | Tests | - |
| `build` | Build, Abhängigkeiten | - |
| `ci` | CI-Konfiguration | - |
| `chore` | Wartung, Tooling, Konfiguration | - |
| `revert` | Rücknahme, mit Fußzeile `Refs: <SHA>` | - |

Ein Breaking Change (`!` oder `BREAKING CHANGE`) bedeutet bei jedem Typ MAJOR.

### Beispiele

```
feat(registry): add server categories
fix: prevent duplicate audit entries
docs: describe permission model
chore: set up OpenSpec and Claude config
feat(api)!: rename tool permission endpoint
```

```
refactor: drop legacy config loader

BREAKING CHANGE: config files must now use the YAML format
```
