---
name: pull-request
description: Verbindliche Regeln für jeden Pull Request in diesem Repo (Conventional Pull Requests 1.0.0-beta.1). IMMER laden, bevor "gh pr create" oder "gh pr edit" ausgeführt oder ein PR-Titel bzw. eine PR-Beschreibung formuliert wird, auch bei "erstelle einen PR", "pull request", "mach einen PR auf" oder wenn der PR nur ein Teilschritt einer größeren Aufgabe ist.
---

# Pull Request

## Ablauf

1. `git status`, `git fetch origin`, dann `git log origin/main..HEAD` und `git diff origin/main...HEAD` ansehen. Titel und Beschreibung beziehen sich auf alle Änderungen des Branches, nicht nur auf den letzten Commit.
2. Gibt es nicht committete Änderungen, nachfragen, ob sie dazugehören. Ist der Branch `main`, zuerst einen Branch anlegen (Skill `branch`).
3. Mit `gh pr list --head <branch>` prüfen, ob es schon einen PR gibt. Dann diesen mit `gh pr edit` aktualisieren statt einen zweiten anzulegen.
4. Enthält der Branch mehrere unabhängige Themen, eine Aufteilung vorschlagen.
5. Die Prüfungen aus `CLAUDE.md` ausführen (`ruff format --check`, `ruff check`, `pyright`, `pytest`) und den eigenen Diff auf Fehler und Secrets durchsehen. Vor `gh pr create` außerdem `/code-review` und `/security-review` ausführen und Befunde beheben oder dem Benutzer nennen.
6. Vor `gh pr create` und `gh pr edit` den Subagent `documentation-reviewer` ausführen und auf das Ergebnis warten. Nur bei `BESTANDEN` weitermachen. Sonst die Befunde nennen, beheben, committen (Skill `commit`) und erneut prüfen. Trotz Befunden nur weitermachen, wenn der Benutzer das ausdrücklich verlangt.
7. Titel und Beschreibung nach den Regeln unten schreiben, die Beschreibung in eine temporäre Datei außerhalb des Repos.
8. Pushen und PR anlegen:
   ```
   git push -u origin HEAD
   gh pr create --base main --title "<Titel>" --body-file <Datei>
   ```
   Ist der PR noch nicht bereit für das Review, zusätzlich `--draft`.
9. Die URL des PRs nennen.

Nur einen PR anlegen, wenn der Benutzer darum bittet. Nicht mergen.

## Conventional Pull Requests 1.0.0-beta.1

Quelle: https://conventionalpullrequest.org/en/v1.0.0-beta.1/ (CC BY 4.0), hier sinngemäß zusammengefasst.

### Titel

```
<Typ>[optionaler Gültigkeitsbereich][!]: <Beschreibung>
```

Beim Squash-Merge wird der Titel zur Commit-Nachricht auf `main`. Er MUSS deshalb eine gültige Kopfzeile nach Conventional Commits sein. Typen wie im Skill `commit`.

- `feat` MUSS bei neuer Funktionalität, `fix` bei Fehlerbehebungen verwendet werden. Passen mehrere Typen, gilt der mit der größten Wirkung für Nutzer, `feat` und `fix` haben Vorrang.
- Ein Gültigkeitsbereich KANN angegeben werden: ein Nomen für den Codeteil, z. B. `fix(registry):`.
- Die Beschreibung fasst den ganzen PR zusammen: Englisch, Imperativ, klein beginnend, ohne Punkt am Ende.
- Höchstens 72 Zeichen, möglichst höchstens 50.
- Keine Ticketnummern oder Markierungen wie `[WIP]` oder `PROJ-123`. Verweise gehören in die Fußzeilen.
- Bei einem Breaking Change MUSS `!` direkt vor dem Doppelpunkt stehen.

### Beschreibung

Markdown auf Englisch, Abschnitte mit `##`:

```markdown
## Summary

Was ändert sich und warum. Ohne Öffnen von Links verständlich.

## Testing

Wie die Änderung geprüft wurde.

Closes #12
```

| Abschnitt | Wann |
|---|---|
| `## Summary` | MUSS immer |
| `## Testing` | SOLL; entfällt nur, wenn es nichts zu prüfen gibt (z. B. Tippfehler in der Doku) |
| `## Breaking Changes` | MUSS bei `!` im Titel: was bricht und wie man migriert |
| `## Screenshots` | SOLL bei Änderungen an der Oberfläche (Vorher/Nachher) |
| `## Notes for Reviewers` u. a. | KANN |

Unter `Testing` nur nennen, was wirklich ausgeführt wurde. Wurde nichts getestet, das so hinschreiben.

### Fußzeilen

Nach dem letzten Abschnitt, durch eine Leerzeile getrennt, Format `Schlüsselwort: Wert` oder `Schlüsselwort #Wert`:

- `Closes`, `Fixes` oder `Resolves` für jedes Issue, das der PR erledigt, eine Zeile pro Issue.
- `Refs` für verwandte, nicht erledigte Issues.
- `Co-authored-by: Name <email>` für weitere Autoren.
- `BREAKING CHANGE: <Beschreibung>` KANN den Breaking Change wiederholen, damit er im Squash-Commit landet.

Keine Issue-Nummern erfinden. Vorgeschriebene Attributionszeilen stehen ganz am Ende.

### Umfang

- Ein PR enthält eine logische Änderung. Refactoring und Verhaltensänderungen trennen.
- Richtwert: unter 400 geänderte Zeilen ohne generierte Dateien, Lockfiles und mechanische Änderungen. Ist der PR größer, in `Summary` begründen, warum er nicht geteilt wurde.

### Nach neuen Commits

Titel und Beschreibung MÜSSEN weiter zum Inhalt passen. Bei Bedarf mit `gh pr edit` anpassen.

### Beispiele

```
feat(registry): add server categories
fix(dashboard): keep server toggles visible on small screens
feat(api)!: rename tool permission endpoint
revert: feat(registry): add server categories
```

Ungültig: `Added server categories.` (kein Typ, Vergangenheit, Punkt), `feat: [WIP] add dashboard` (Markierung), `fix(PROJ-123): login bug` (Ticketnummer).

Ein Revert nennt zusätzlich die Fußzeile `Refs: <SHA>`.
