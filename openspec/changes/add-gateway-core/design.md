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
SQLite über SQLAlchemy, Datenbankdatei im Datenverzeichnis des Benutzers. Zugangsdaten über `keyring`, ein Eintrag pro Wert; die Datenbank kennt nur die Namen. Alternative: verschlüsselte Spalte; verworfen, weil der Schlüssel wieder irgendwo liegen müsste.

### Schutz
Bindung an `127.0.0.1`, Prüfung von `Host` und `Origin` auch für `/api`, Admin-Token als Bearer-Token. Das Token liegt im Schlüsselspeicher, ein Befehl der Kommandozeile zeigt es an. Das Dashboard (Stufe 3) baut darauf auf.

## Risks / Trade-offs

- [Die MCP-Endpunkte sind bis Stufe 2 ohne Anmeldung] → jedes lokale Programm kann Tools aufrufen; nur Loopback, Stufe 2 folgt direkt.
- [stdio-Server sind beliebige Programme mit den Rechten des Benutzers] → nur mit Admin-Token anlegbar; der Hub isoliert sie nicht.
- [Zugangsdaten in URL-Query oder Startargumenten lassen sich nicht zuverlässig erkennen] → sie stehen im Klartext in Datenbank und API-Antworten; die Anleitung verweist auf Umgebungsvariablen und Header.
- [Präfix macht Tool-Namen lang, manche Clients begrenzen die Länge] → Servernamen auf 32 Zeichen begrenzen.
- [Die Windows-Anmeldeinformationen begrenzen die Größe eines Werts] → zu große Werte mit klarer Meldung ablehnen.
- [CI läuft unter Linux ohne Schlüsselspeicher] → Tests nutzen einen Speicher im Arbeitsspeicher.
- [FastMCP ändert sich schnell] → Version auf `>=4.2,<4.3` begrenzen.
