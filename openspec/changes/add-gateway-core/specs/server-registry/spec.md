# Spec Delta

## Purpose

Benutzer verwalten ihre eigenen MCP-Server und deren Kategorien, ohne Dateien zu bearbeiten.

## ADDED Requirements

### Requirement: Eigene Server verwalten
Das System SHALL es ermöglichen, MCP-Server über die Verwaltungs-API anzulegen, anzuzeigen, zu ändern und zu löschen. Änderungen MUST ohne Neustart wirken. Das System SHALL keine Server vorgeben.

#### Scenario: Erster Start
- **WHEN** der Hub zum ersten Mal startet
- **THEN** ist die Serverliste leer

#### Scenario: Lokalen Server anlegen
- **WHEN** ein Server mit Name, Startbefehl und Argumenten angelegt wird
- **THEN** erscheinen seine Tools ohne Neustart in den MCP-Endpunkten

#### Scenario: Entfernten Server anlegen
- **WHEN** ein Server mit Name und URL angelegt wird
- **THEN** erscheinen seine Tools ohne Neustart in den MCP-Endpunkten

#### Scenario: Server löschen
- **WHEN** ein Server gelöscht wird
- **THEN** verschwinden seine Tools und seine Zugangsdaten werden entfernt

#### Scenario: Neustart des Hubs
- **WHEN** der Hub neu startet
- **THEN** sind alle angelegten Server und Kategorien noch vorhanden

### Requirement: Eindeutige Servernamen
Das System MUST Servernamen ablehnen, die nicht eindeutig sind, länger als 32 Zeichen sind oder anderes als Kleinbuchstaben, Ziffern und Bindestriche enthalten.

#### Scenario: Ungültiger Name
- **WHEN** ein Server namens `My_Server` angelegt wird
- **THEN** wird die Anfrage mit einer Begründung abgelehnt

#### Scenario: Zu langer Name
- **WHEN** ein Name mit 33 Zeichen angegeben wird
- **THEN** wird die Anfrage mit einer Begründung abgelehnt

#### Scenario: Doppelter Name
- **WHEN** ein vorhandener Name erneut vergeben wird
- **THEN** wird die Anfrage abgelehnt und der vorhandene Server bleibt unverändert

### Requirement: Kategorien
Jeder Server SHALL genau einer Kategorie angehören. Kategorien MUST angelegt, umbenannt und gelöscht werden können; ihre Namen folgen den Regeln für Servernamen. Die Kategorie `general` MUST immer vorhanden sein und MUST NOT umbenannt oder gelöscht werden können.

#### Scenario: Server ohne Kategorie angelegt
- **WHEN** beim Anlegen keine Kategorie angegeben wird
- **THEN** wird der Server der Kategorie `general` zugeordnet

#### Scenario: Standardkategorie löschen oder umbenennen
- **WHEN** `general` gelöscht oder umbenannt werden soll
- **THEN** wird die Anfrage abgelehnt

#### Scenario: Belegte Kategorie löschen
- **WHEN** eine Kategorie mit Servern gelöscht werden soll
- **THEN** wird die Anfrage abgelehnt

### Requirement: Server an- und abschalten
Das System SHALL es ermöglichen, einen Server abzuschalten, ohne ihn zu löschen.

#### Scenario: Server abschalten
- **WHEN** ein Server abgeschaltet wird
- **THEN** werden seine Tools nicht mehr angeboten und ein lokaler Serverprozess wird beendet

### Requirement: Zugangsdaten verwahren
Werte von Umgebungsvariablen und HTTP-Headern eines Servers MUST im Schlüsselspeicher des Betriebssystems liegen. Sie MUST NOT in der Datenbank, in API-Antworten oder in Logs erscheinen.

#### Scenario: Server mit API-Schlüssel anzeigen
- **WHEN** ein Server mit einem API-Schlüssel abgerufen wird
- **THEN** enthält die Antwort den Namen der Variable, aber nicht ihren Wert

#### Scenario: Schlüsselspeicher nicht verfügbar
- **WHEN** ein Wert nicht sicher gespeichert werden kann
- **THEN** wird die Anfrage abgelehnt und nichts im Klartext gespeichert

### Requirement: Keine Zugangsdaten in URL und Argumenten
URL und Startargumente gelten als nicht geheim und werden im Klartext gespeichert; Zugangsdaten gehören in Umgebungsvariablen oder Header. Das System MUST URLs mit Benutzername oder Passwort ablehnen und MUST NOT den Query-Teil einer URL oder Startargumente in Logs oder Fehlermeldungen ausgeben.

#### Scenario: Passwort in der URL
- **WHEN** ein Server mit einer URL der Form `https://user:pass@host/mcp` angelegt wird
- **THEN** wird die Anfrage abgelehnt und nichts gespeichert

#### Scenario: Fehler eines Servers mit Query in der URL
- **WHEN** ein Server mit `?key=...` in der URL nicht erreichbar ist
- **THEN** enthalten Fehlermeldung und Log den Wert nicht

### Requirement: Serverstatus
Das System SHALL pro Server einen der Status `starting`, `online`, `error` oder `off` melden, bei `error` mit einer Fehlermeldung ohne Zugangsdaten.

#### Scenario: Noch nicht geprüft
- **WHEN** ein aktiver Server noch nicht geprüft wurde
- **THEN** meldet der Hub `starting`

#### Scenario: Server startet nicht
- **WHEN** der Startbefehl eines aktiven Servers fehlschlägt
- **THEN** meldet der Hub `error` und die anderen Server bleiben nutzbar

#### Scenario: Server erholt sich
- **WHEN** ein Server im Status `error` wieder erreichbar ist
- **THEN** meldet der Hub `online`, ohne neu gestartet zu werden
