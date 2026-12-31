---
name: documentation
description: Verbindliche Regeln für die Dokumentation in diesem Repo (README.md und docs/, nach den GitHub-Docs-Konventionen). IMMER laden, bevor Dokumentation geschrieben, geändert oder reviewt wird, auch bei "dokumentiere das", "README anpassen" oder wenn die Doku nur ein Teilschritt einer größeren Aufgabe ist.
---

# Dokumentation

Gilt für `README.md` und `docs/`. Nicht für `openspec/`, `CLAUDE.md`, `.claude/` und `.agents/`.

Quelle: https://docs.github.com/en/contributing (Writing for GitHub Docs, Style guide, Content model), Auszug sinngemäß zusammengefasst und auf dieses Projekt angepasst. GitHub-interne Regeln (Liquid, Reusables, Versionierung) entfallen.

## Grundsätze

- Dokumentation auf Englisch.
- Sachlich richtig, ohne Rechtschreib- und Formatfehler.
- Vorrang: Klarheit, Bedeutung, Korrektheit, Einheitlichkeit. Im Zweifel zählt, was dem Leser hilft.
- Nur so viel wie nötig. Nichts dokumentieren, das bald veraltet.
- Einen Sachverhalt an einer Stelle beschreiben und dorthin verlinken.
- Vor dem Schreiben Zielgruppe und Zweck der Seite festlegen und einen Seitentyp wählen.

## Seitentypen

| Typ | Inhalt und Aufbau | Titel |
|---|---|---|
| Concept | Was ist es, wozu, Anwendungsfälle. Endet mit einem nächsten Schritt. Abschnitte beginnen mit „About …“. | kurze Nominalphrase |
| How-to | 1–2 Sätze Einleitung mit Ziel, dann nummerierte Schritte für eine Aufgabe | Gerundium: „Configuring …“ |
| Reference | Zum Nachschlagen: ein Einleitungssatz, dann Listen und Tabellen | beginnt mit einem Nomen |
| Troubleshooting | Möglichst direkt in der betroffenen Anleitung | „Troubleshooting …“, „Error: …“, „Known issues for …“ |
| Quickstart | Erstes Ergebnis in etwa 5 Minuten bzw. 600 Wörtern. Zielgruppe, Voraussetzungen, Ziel, am Ende 2–3 nächste Schritte, darunter ein Link zum Konzept. | wie How-to, ggf. „Quickstart for …“ |
| Tutorial | Kompletter Ablauf für Kundige, setzt einen Quickstart voraus. Zielgruppe, Vorwissen, Ergebnis mit Beispiel, häufige Probleme, Rückblick, 2–3 nächste Schritte. Keine Zeitangabe. | ohne „Tutorial“ oder „Guide“ |

Reihenfolge in der Doku: Konzept, Referenz, Anleitungen (einrichten, nutzen, verwalten, abschalten, löschen), Troubleshooting.

## Titel und Überschriften

- Sentence case. Titel höchstens 80 Zeichen, möglichst 60.
- Einleitung möglichst ein Satz.
- Abkürzungen beim ersten Vorkommen ausschreiben, außer in Titeln und Überschriften.
- Überschriften beginnen bei H2 und überspringen keine Ebene.
- Zwischen Überschrift und Unterüberschrift steht Text.
- Überschriften einer Ebene sind auf der Seite eindeutig.

## Sprache

- Einfach, knapp und aktiv. Passiv ist erlaubt, wenn das Objekt der Handlung betont werden soll.
- Amerikanische Zeichensetzung.
- Ein Gedanke pro Satz und Absatz, das Wichtigste zuerst.
- Kein Jargon, keine Redewendungen. Begriffe durchgehend gleich verwenden.
- Ausschreiben: „repository“, nicht „repo“. „sign in“, nicht „log in“. „email“, nicht „e-mail“.
- Pflichtschritte ohne „may“, „might“, „ought“, „should“, „could“, „would“ und „can“. Für Optionales sind sie erlaubt, wenn klar ist, dass es optional ist.
- Keine Nominalisierungen, Substantivketten, unklaren Pronomen oder mehrdeutigen Plurale („file retrieval“).
- Sätze möglichst nicht mit einer Präposition beenden.
- „allowlist“, „denylist“, „main branch“ statt „whitelist“, „blacklist“, „master branch“.

### Wortwahl

| Verwenden | Vermeiden |
|---|---|
| person | user, customer |
| terminal | shell |
| username | login |
| sign in | log in, login |
| sign up | signup |
| email | e-mail |
| recommended limit | soft limit |
| frontmatter | front matter |
| press (Taste) | hit, tap |
| type (in der UI) | enter (in der UI) |
| enter (im Terminal) | type (im Terminal) |

### Berechtigungen

- „permission“ ist die Fähigkeit zu einer einzelnen Aktion, „role“ ein Bündel von Berechtigungen, „access“ alles, was jemand darf.
- Standard ist „access“. „permission“ und „role“ nur, wenn der Unterschied zählt.
- Nur die Rolle der Ebene nennen, auf der die Aktion stattfindet.

### Audit-Log-Ereignisse

- Beschreibung in Vergangenheit und Passiv: „The server was disabled.“
- Ohne Einleitung wie „Triggered by“.

## UI-Elemente

- Bedienbare Elemente fett, ohne „button“ oder „checkbox“: „Click **Save**.“
- Anderen UI-Text exakt wiedergeben und in Anführungszeichen setzen, Kommas außerhalb.
- „click“ für Buttons und Listeneinträge, „select“ für Checkboxen, Radiobuttons und Dropdowns.
- Elemente beim Namen nennen, nicht nur nach Aussehen oder Lage.
- Panels möglichst nicht erwähnen, sondern die Handlung beschreiben.
- Keine Symbolpfade wie `File > Edit`.
- Veränderliche Teile in Großbuchstaben: „Click **Remove SERVER-NAME**.“

## Namen

- Produktnamen ausschreiben, immer im Singular, nie im Genitiv. Funktionen klein schreiben.
- Branch- und Repository-Namen in Backticks.

## Formatierung

- Ungeordnete Listen mit `*`, alphabetisch oder nach Wichtigkeit für den Leser. Einträge beginnen groß, Punkt nur bei ganzen Sätzen.
- Begriff und Erklärung mit Doppelpunkt trennen.
- Listen mit einem aussagekräftigen Satz einleiten, nicht mit „the following“ oder „these“.
- Anleitungen: nummerierte Liste, Voraussetzungen vor den Schritten, eine Aktion pro Schritt.
- Aufbau eines Schritts: „Optional“, Grund, Ort, Aktion (soweit nötig).
- Codeblöcke mit Sprache, ohne `$`-Prompt, Zeilen möglichst bis 60 Zeichen. Erklärung steht vor dem Block, Ausgaben sind auskommentiert.
- Platzhalter in Großbuchstaben, mehrteilige mit Bindestrich (`SERVER-NAME`), nicht in spitzen Klammern. Erklären, womit sie ersetzt werden.
- Kurze Befehle inline, lange oder komplexe als Codeblock. Keine Links in Befehlsnamen.
- Codebeispiele mit so viel Umgebung zeigen, dass klar ist, wohin sie gehören. YAML mit zwei Leerzeichen einrücken.
- Datei- und Verzeichnisnamen in Backticks.
- Fehlermeldungen aus Terminal, Logs oder API wörtlich in Backticks. Meldungen aus der Weboberfläche wie UI-Text behandeln.
- Fett nur für höchstens fünf zusammenhängende Wörter, z. B. UI-Beschriftungen. Hervorhebungen und Links zusammen unter 10 % des Textes.
- Hinweise (`> [!NOTE]`, `TIP`, `IMPORTANT`, `WARNING`, `CAUTION`) sparsam: höchstens einer pro Abschnitt. `CAUTION` für Aktionen, die etwas zerstören.
- Tabellen nur für tabellarische Daten, linksbündig, mit `|` am Anfang und Ende jeder Zeile. Ist die erste Spalte keine Datenspalte, Zeilenköpfe auszeichnen.
- Jede Zelle gefüllt („None“ oder „Not applicable“, nicht „N/A“). Den Tabelleninhalt nicht im Text nacherzählen.
- Tasten als `<kbd>Ctrl</kbd>+<kbd>B</kbd>`. Keine Fußnoten. Keine Emojis als Statuszeichen.

## Links

- Nur nötige Links, jeden höchstens einmal pro Seite.
- Mit „see“ oder „For more information, see“ einleiten, keine Wörter mitten im Satz verlinken.
- Linktext ist der Titel der Zielseite, ohne Formatierung, Anführungszeichen oder Satzzeichen. Innerhalb des Repos relative Pfade.
- Bei externen Seiten zusätzlich die Website nennen: „See [PAGE-TITLE](URL) in the XYZ documentation.“

## Bilder

- Screenshot nur, wenn Text nicht reicht (kleines, verstecktes oder verwechselbares Element). Nie für Befehle oder Ausgaben.
- PNG, keine GIFs, höchstens 250 KB, 750–1000 px bei voller Breite, 144 dpi, ohne Mauszeiger.
- Dateiname beschreibend in kebab-case.
- Alt-Text ist Pflicht: 40–150 Zeichen, beginnt mit der Art („Screenshot of …“), endet mit Punkt.
- Alles Wichtige steht auch im Text, nichts nur über Farbe oder Fettdruck vermitteln.

## Release Notes

Wenige Sätze je Eintrag, der die Fragen des Lesers der Reihe nach beantwortet. Aktiv formulieren, „now“ weglassen.

| Art | Inhalt | Zeitform |
|---|---|---|
| Features | Wen betrifft es, welcher Bedarf, was ist neu, Link | Präsens |
| Security fixes | Schweregrad, möglicher Angriff, Art der Lücke, CVE und Meldeweg, soweit vorhanden | Vergangenheit oder Präsens |
| Bug fixes | Wen betraf es, welches Verhalten. Ohne „fixed a bug“ | Vergangenheit |
| Changes | Wen betrifft es, gelöstes Problem, neues und ggf. altes Verhalten | Präsens |
| Known issues | Wen betrifft es, erkennbare Meldungen, was zu tun ist | Präsens |
| Closing down | Was läuft aus, Ersatz, Link, ggf. ab welchem Release | Präsens oder Futur |
| Retired | Was wurde entfernt, Ersatz, Link | Präsens |
| Errata | Betroffene Stelle, Zielgruppe, falsche Angabe, Datum | Vergangenheit |

- Nachträglich ergänzte oder geänderte Einträge erhalten `[Updated: YYYY-MM-DD]`.
- Wird ein Eintrag entfernt, das unter „Errata“ vermerken.
- Versionsbereiche mit „or later“, nicht „or above“.
