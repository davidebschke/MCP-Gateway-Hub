---
name: issue
description: Verbindliche Regeln für GitHub-Issues und Epics in diesem Repo (Titel nach Conventional Commits, Vorlagen je Typ, Labels, Sub-Issues). IMMER laden, bevor "gh issue create" oder "gh issue edit" ausgeführt oder ein Issue formuliert wird, auch bei "erstelle ein Issue", "Ticket anlegen", "Bug melden", "Epic", wenn eine tasks.md in Issues umgesetzt werden soll oder das Issue nur ein Teilschritt einer größeren Aufgabe ist.
---

# Issue

## Ablauf

1. Mit `gh issue list --state all --search "<Stichworte>"` nach vorhandenen Issues suchen. Gibt es schon ein passendes, dieses nennen oder ergänzen statt ein zweites anzulegen.
2. Zuschnitt, Titel, Beschreibung und Labels nach den Regeln unten festlegen. Fehlt bei einem Bug eine Angabe, nachfragen oder „unbekannt“ schreiben, nichts erfinden.
3. Die Beschreibung in eine temporäre Datei außerhalb des Repos schreiben (UTF-8).
4. Anlegen:
   ```
   gh issue create --title "<Titel>" --body-file <Datei> --label <Label>
   ```
   Je nach Bedarf zusätzlich `--parent <Epic>` und `--blocked-by <Nummern>`.
5. Die URL nennen.

Nur Issues anlegen, wenn der Benutzer darum bittet. Das Repo ist öffentlich: keine Secrets, Zugangsdaten oder persönlichen Pfade, auch nicht in Logs und Screenshots. Sicherheitslücken nicht als Issue veröffentlichen, sondern dem Benutzer nennen.

## Titel

```
<Typ>(<Bereich>): <Beschreibung im Imperativ>
```

- Typen wie im Skill `commit`. Der Bereich ist ein kurzes englisches Nomen für den Codeteil, z. B. `registry`, `api`, `gateway`. Er entfällt nur, wenn keiner passt.
- Beschreibung auf Deutsch, Verb im Infinitiv am Ende, ohne Punkt, möglichst höchstens 72 Zeichen. Commits und Pull Requests bleiben Englisch.
- Der Titel ist ohne die Beschreibung verständlich. Keine Ticketnummern, keine Markierungen wie `[WIP]`.
- Ein Epic heißt `Epic: <Ergebnis>`, ohne Typ und Bereich.

```
feat(auth): Passwort-Reset per E-Mail hinzufügen
fix(cart): Absturz bei leerem Warenkorb beheben
docs(api): Endpunkte für Benutzerprofil dokumentieren
chore(deps): React auf Version 19 aktualisieren
```

Ungültig: `Login kaputt` (kein Typ, unklar), `feat: Server und Kategorien verwalten und Status anzeigen` (mehrere Aufgaben).

## Zuschnitt

- Ein Issue = eine Aufgabe, die sich in einem Pull Request umsetzen, testen und mergen lässt. Tests gehören zum Issue der Funktion, nicht in ein eigenes.
- Aufteilen, wenn Teile unabhängig voneinander nutzbar oder prüfbar sind. Nicht so weit aufteilen, dass ein Teil für sich kein prüfbares Ergebnis hat.
- Ein Epic bündelt mehrere Issues mit gemeinsamem Ergebnis. Die Issues hängen als native Sub-Issues daran (`--parent`), nicht als handgepflegte Liste.

## Beschreibung

Die Vorlagen gibt es auch unter `.github/ISSUE_TEMPLATE/` für Issues, die direkt auf GitHub entstehen. Änderungen immer an beiden Stellen vornehmen.

Deutsch, Abschnitte mit `##`. Kurz halten und aus sich heraus verständlich schreiben. Abschnitte ohne Inhalt weglassen, sofern sie nicht als Pflicht markiert sind.

### Feature (`feat`)

```markdown
## Ziel

Als <Rolle> möchte ich <Funktion>, damit <Nutzen>.

## Akzeptanzkriterien

- [ ] <beobachtbares Ergebnis>
- [ ] Tests decken <Fälle> ab.

## Mockups / Designs

<Links oder Skizzen, nur bei Änderungen an der Oberfläche>

## Verweise

- <Spec, Aufgabe, verwandte Issues>
```

Pflicht: `Ziel` und `Akzeptanzkriterien`. Jedes Kriterium ist mit Ja oder Nein prüfbar und beschreibt das Ergebnis, nicht den Lösungsweg.

### Bug (`fix`)

```markdown
## Beschreibung

<Problem in 1 bis 2 Sätzen>

## Schritte zur Reproduktion

1. <Schritt>

## Erwartetes Verhalten

<Was hätte passieren sollen>

## Tatsächliches Verhalten

<Was passiert, mit Fehlermeldung oder Log>

## Umgebung

<Betriebssystem, Version des Hubs, Python, MCP-Client, bei der Oberfläche Browser>

## Screenshots

<falls hilfreich>
```

Pflicht: alles außer `Screenshots`.

### Andere Typen (`docs`, `chore`, `build`, `test`, `ci`, `refactor`)

Wie Feature, aber `Ziel` beschreibt in 1 bis 2 Sätzen Zweck und Nutzen statt einer User Story.

### Epic

```markdown
## Ziel

<Ergebnis und Nutzen in 1 bis 3 Sätzen>

## Akzeptanzkriterien

- [ ] Alle Sub-Issues sind erledigt.
- [ ] <Ergebnis, das erst das Zusammenspiel zeigt>

## Nicht enthalten

<Abgrenzung, falls nötig>

## Verweise

- <Change, Specs>
```

## Metadaten

| Label | Wann |
|---|---|
| `enhancement` | `feat`, `perf` |
| `bug` | `fix` |
| `documentation` | `docs` |
| `chore` | `build`, `chore`, `ci`, `refactor`, `style`, `test` |
| `epic` | Epics, statt eines Typ-Labels |

- Jedes Issue trägt genau eines dieser Labels. `good first issue` und `help wanted` nur zusätzlich, wenn es passt.
- Priorität (`priority: high`, `priority: medium`, `priority: low`) nur vergeben, wenn der Benutzer sie nennt.
- Vor dem Anlegen mit `gh label list` prüfen, ob das Label existiert. Fehlt eines aus dieser Liste, mit `gh label create` anlegen. Keine weiteren Labels erfinden.
- Echte Reihenfolgen mit `--blocked-by` setzen, nicht im Text. Verwandte Issues unter `Verweise` als `Related to #<Nummer>`.
- `Closes #<Nummer>` gehört in den Pull Request (Skill `pull-request`), nicht ins Issue.
- Keine Issue-Nummern erfinden.

## Aus einer OpenSpec-`tasks.md`

1. `tasks.md`, `proposal.md`, `design.md` und die Specs des Changes lesen.
2. Jeder nummerierte Abschnitt wird ein Epic, jede Aufgabe ein oder mehrere Sub-Issues nach `Zuschnitt`.
3. Akzeptanzkriterien aus der Aufgabe und den passenden Szenarien der Specs ableiten. Nichts verlangen, was dort nicht steht, und nichts weglassen: am Ende jede Aufgabe und jedes Szenario einem Issue zuordnen.
4. Unter `Verweise` die Aufgabe (z. B. „Aufgabe 2.1“) und die Spec nennen, verlinkt auf `main`. Ist der Change dort noch nicht, den Benutzer darauf hinweisen.
5. Zuerst die Epics, dann die Issues in Reihenfolge der Abhängigkeiten anlegen, damit die Nummern für `--parent` und `--blocked-by` bekannt sind.
6. Zum Schluss prüfen, dass Anzahl, Eltern und Abhängigkeiten stimmen, und eine Übersicht mit Links ausgeben.

`tasks.md` bleibt die Quelle für `/openspec-apply-change`. Ein Haken dort kommt erst, wenn alle Issues der Aufgabe erledigt sind.
