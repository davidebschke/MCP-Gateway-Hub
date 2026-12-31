# Spec Delta

## Purpose

MCP-Clients nutzen die Tools aller eingetragenen Server über den Hub, gesamt oder je Kategorie.

## ADDED Requirements

### Requirement: Gesamtendpunkt
Das System SHALL unter `/mcp` per Streamable HTTP die Tools aller aktiven Server anbieten.

#### Scenario: Zwei aktive Server
- **WHEN** ein Client unter `/mcp` die Tools abfragt
- **THEN** erhält er die Tools beider Server

### Requirement: Kategorie-Endpunkte
Das System SHALL unter `/mcp/<kategorie>` nur die Tools der aktiven Server dieser Kategorie anbieten. Aufrufe von Tools anderer Kategorien MUST abgelehnt werden.

#### Scenario: Tool-Liste einer Kategorie
- **WHEN** ein Client unter `/mcp/<kategorie>` die Tools abfragt
- **THEN** erhält er nur die Tools dieser Kategorie

#### Scenario: Aufruf über die falsche Kategorie
- **WHEN** ein Client ein Tool einer anderen Kategorie aufruft
- **THEN** wird der Aufruf abgelehnt und nicht weitergeleitet

#### Scenario: Unbekannte Kategorie
- **WHEN** ein Client eine nicht vorhandene Kategorie anspricht
- **THEN** antwortet der Hub mit HTTP 404

### Requirement: Eindeutige Tool-Namen
Das System SHALL jeden Tool-Namen als `<servername>_<toolname>` anbieten.

#### Scenario: Gleichnamige Tools
- **WHEN** die Server `github` und `git` beide ein Tool `status` haben
- **THEN** bietet der Hub `github_status` und `git_status` an

### Requirement: Aufrufe weiterleiten
Das System SHALL Aufrufe mit ihren Argumenten an den zugehörigen Server weiterleiten und dessen Ergebnis oder Fehler zurückgeben.

#### Scenario: Erfolgreicher Aufruf
- **WHEN** ein Client ein angebotenes Tool aufruft
- **THEN** erhält er das Ergebnis des zugehörigen Servers

#### Scenario: Server nicht erreichbar
- **WHEN** der zugehörige Server beim Aufruf nicht antwortet
- **THEN** erhält der Client einen Tool-Fehler und der Hub läuft weiter
