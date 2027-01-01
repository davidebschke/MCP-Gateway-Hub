# Design

## Context

Es gibt noch keinen Code. Motivation und Umfang stehen in `proposal.md`, das Gesamtbild in `docs/concept.md`.

Ein Versuch mit FastMCP 4.2.12 hat bestätigt: zur Laufzeit wechselnde Proxy-Provider, Umschreiben von `/mcp/<kategorie>` auf einen Endpunkt, Filtern per Middleware und Ablehnen fremder `Origin`-Header. Nicht geprüft sind stdio-Server als Unterprozesse.

## Goals / Non-Goals

**Goals:**

- Server zur Laufzeit hinzufügen und entfernen.
- Eine Stelle, die später Rechte und Audit-Log aufnimmt.

**Non-Goals:**

- Alles, was `proposal.md` späteren Changes zuweist.

## Decisions

### Ein Prozess
FastAPI ist die äußere Anwendung. Sie enthält die REST-API unter `/api` und die HTTP-App von FastMCP unter `/mcp`. Alternative: getrennte Prozesse für Gateway und API; verworfen, weil sie Zustand abgleichen müssten.

### FastMCP mit eigenem Registry-Provider
Eine eigene Unterklasse von `AggregateProvider` liefert bei jeder Anfrage die Proxy-Provider der aktiven Server, jeweils mit dem Servernamen als Namespace. Alternativen: `mount()` kennt kein Entfernen; das offizielle SDK ohne FastMCP hieße, Proxy und Zusammenführung selbst zu bauen.

### Ein MCP-Endpunkt, Kategorie als Kontext
Eine ASGI-Schicht schreibt `/mcp/<kategorie>` auf `/mcp` um und merkt sich die Kategorie im Request. Eine Middleware filtert Liste und Aufruf. Alternative: eine App pro Kategorie, die bei jeder Änderung neu aufgebaut werden müsste. In Stufe 2 nimmt dieselbe Middleware die Rechte pro Client auf.

### Zustandsloses Streamable HTTP
Keine Sitzungen im Hub. Änderungen wirken beim nächsten `tools/list`. Benachrichtigungen an Clients über geänderte Listen entfallen vorerst.

### Lebensdauer der stdio-Server
Ein lokaler Server läuft als ein dauerhafter Prozess, nicht als neuer Prozess pro Aufruf. Beim Ändern, Abschalten, Löschen und Beenden des Hubs wird er gestoppt. Der Unterprozess erbt nicht die Umgebung des Hubs, sondern nur die Standardvariablen und die eingetragenen Werte.

### Status
Eine Hintergrundaufgabe fragt jeden aktiven Server regelmäßig mit kurzem Zeitlimit ab. Ein hängender Server darf `tools/list` nicht blockieren.

### Speicherung
SQLite über SQLAlchemy, Datenbankdatei im Datenverzeichnis des Benutzers. Die Konfiguration steht in einer eigenen Tabelle `server_configs`, auf die der Server mit Name und Kategorie verweist. Alternative: eine gemeinsame Tabelle; verworfen, damit die Verschlüsselung für sich testbar bleibt.

### Alles aus der Konfiguration ist geheim
URL, Argumente, Variablen und Header werden mit `cryptography` (Fernet) verschlüsselt gespeichert. Ein zufälliger Schlüssel liegt über `keyring` im Schlüsselspeicher; eine Sperrdatei verhindert, dass zwei Hubs ihn gleichzeitig anlegen. Befehl, Servername sowie Namen von Variablen und Headern bleiben lesbar. Alternativen: Geheimnisse automatisch erkennen oder Platzhalter; verworfen, weil beides Fälle übersieht. Ein Eintrag pro Wert im Schlüsselspeicher; verworfen wegen der Größengrenze unter Windows.

### Keine rohen Fehlertexte
Der Hub meldet nur die Art eines Fehlers, verwirft die Fehlerausgabe der Serverprozesse und drosselt oder filtert Logs der Bibliotheken, die URLs ausgeben. Alternative: bekannte Werte in Texten ersetzen; verworfen, weil umkodierte oder gekürzte Werte durchrutschen. Der Aufruf, der URL und Argumente anzeigt, antwortet mit `Cache-Control: no-store`.

### Schutz
Bindung an `127.0.0.1`, Prüfung von `Host` und `Origin` auch für `/api`, Admin-Token als Bearer-Token. Das Token liegt im Schlüsselspeicher, ein Befehl der Kommandozeile zeigt es an. Das Dashboard (Stufe 3) baut darauf auf.

## Risks / Trade-offs

- [Die MCP-Endpunkte sind bis Stufe 2 ohne Anmeldung] → jedes lokale Programm kann Tools aufrufen; nur Loopback, Stufe 2 folgt direkt.
- [stdio-Server sind beliebige Programme mit den Rechten des Benutzers] → nur mit Admin-Token anlegbar; der Hub isoliert sie nicht.
- [Argumente eines laufenden Prozesses stehen in der Prozessliste] → andere Programme desselben Benutzers können sie lesen; die Anleitung empfiehlt Umgebungsvariablen.
- [Schlüssel in der URL können beim entfernten Server geloggt werden] → nicht durch den Hub lösbar; die Anleitung empfiehlt Header.
- [Ohne rohe Fehlertexte ist die Fehlersuche schwerer] → Art des Fehlers und Exit-Code melden.
- [Der Schlüssel geht verloren] → Server neu eingeben.
- [Präfix macht Tool-Namen lang, manche Clients begrenzen die Länge] → Servernamen auf 32 Zeichen begrenzen.
- [CI läuft unter Linux ohne Schlüsselspeicher] → Tests nutzen einen Speicher im Arbeitsspeicher.
- [FastMCP ändert sich schnell] → Version auf `>=4.2,<4.3` begrenzen.
