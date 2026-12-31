# Proposal

## Why

Wer mehrere MCP-Server nutzt, muss sie heute in jedem Client einzeln eintragen und kann sie nicht zentral steuern. Der Hub bündelt sie hinter einem Endpunkt. Dieser Change baut den Kern, auf dem Rechte, Dashboard und Statistik aufsetzen (Gesamtbild: `docs/concept.md`, Stufe 1 von 4).

## What Changes

- Benutzer tragen eigene MCP-Server (stdio und HTTP) über eine REST-API ein, ändern und löschen sie. Der Hub gibt keine Server vor.
- Jeder Server gehört zu genau einer Kategorie und lässt sich an- und abschalten.
- Der Hub bietet die Tools aller aktiven Server unter `/mcp` an und die einer Kategorie unter `/mcp/<kategorie>`.
- Der Hub meldet pro Server einen Status.
- Die Verwaltungs-API ist durch ein Admin-Token geschützt, der Hub lauscht nur auf `localhost`.
- URL, Startargumente, Variablen und Header werden verschlüsselt gespeichert und in Antworten maskiert; der Schlüssel liegt im Schlüsselspeicher des Betriebssystems.

Nicht enthalten (spätere Changes): Client-Identitäten, Rechte pro Tool, Sperre neuer Tools, Audit-Log, Dashboard, Statistik, MCP-Resources und -Prompts, OAuth zu entfernten Servern, Teambetrieb.

Bis zur Stufe 2 sind die MCP-Endpunkte ohne Anmeldung nutzbar und zeigen alle Tools aktiver Server.

## Capabilities

### New Capabilities

- `server-registry`: MCP-Server und Kategorien verwalten, Zugangsdaten verwahren, Status melden.
- `mcp-gateway`: Tools der Server gebündelt über MCP anbieten und Aufrufe weiterleiten.
- `access-protection`: Schutz von Verwaltungs-API und Endpunkten auf dem lokalen Rechner.

### Modified Capabilities

Keine. Es gibt noch keine Specs.

## Impact

- Neues Python-Paket `mcp_gateway_hub` unter `src/`, neue Tests unter `tests/`.
- Neue Abhängigkeiten: `fastmcp` 4.2, `fastapi`, `uvicorn`, `sqlalchemy`, `keyring`, `cryptography`.
- `pyproject.toml` wird zu einem installierbaren Paket, der pytest-Sonderfall für Exit-Code 5 in der CI entfällt.
