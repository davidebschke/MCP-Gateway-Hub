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

#### Scenario: Startbefehl und URL
- **WHEN** ein Server mit Startbefehl und URL oder ohne beides angelegt oder geändert wird
- **THEN** wird die Anfrage mit einer Begründung abgelehnt und nichts gespeichert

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

### Requirement: Konfiguration verschlüsselt speichern
URL, Startargumente sowie Werte von Umgebungsvariablen und HTTP-Headern MUST ausnahmslos als geheim gelten und nur verschlüsselt gespeichert werden. Der Schlüssel MUST im Schlüsselspeicher des Betriebssystems liegen.

#### Scenario: Token an beliebiger Stelle
- **WHEN** ein Server mit einem Token in URL, Argument, Variable oder Header gespeichert wird
- **THEN** steht das Token nirgends im Klartext in der Datenbankdatei

#### Scenario: Schlüsselspeicher nicht verfügbar
- **WHEN** der Schlüssel nicht gelesen oder angelegt werden kann
- **THEN** wird das Speichern abgelehnt und nichts im Klartext geschrieben

#### Scenario: Schlüssel verloren
- **WHEN** gespeicherte Werte nicht mehr entschlüsselt werden können
- **THEN** meldet der betroffene Server `error` und lässt sich neu eingeben

### Requirement: Antworten maskieren
Antworten der Verwaltungs-API MUST von einer URL nur Schema, Host und Port zeigen, von Startargumenten nur die Anzahl und von Variablen und Headern nur die Namen.

#### Scenario: Server mit Token anzeigen
- **WHEN** ein Server mit `https://host/s/TOKEN/mcp?key=KEY` abgerufen wird
- **THEN** enthält die Antwort `https://host` und weder `TOKEN` noch `KEY`

### Requirement: URL und Argumente gezielt anzeigen
Das System SHALL URL und Startargumente eines Servers zum Bearbeiten über einen eigenen Aufruf mit Admin-Token im Klartext liefern. Werte von Variablen und Headern MUST nur überschreibbar sein.

#### Scenario: Zum Bearbeiten anzeigen
- **WHEN** der Aufruf mit gültigem Admin-Token erfolgt
- **THEN** enthält die Antwort URL und Argumente, aber keine Werte von Variablen oder Headern

### Requirement: Keine Zugangsdaten in Logs und Meldungen
Logs, Statusmeldungen und vom Hub erzeugte Fehler MUST NOT URL, Startargumente, Werte von Variablen und Headern, rohe Fehlertexte der Verbindung oder die Fehlerausgabe eines Serverprozesses enthalten. Antworten, die ein Server selbst auf einen Tool-Aufruf gibt, reicht der Hub unverändert weiter.

#### Scenario: Verbindung schlägt fehl
- **WHEN** ein Server mit Token in der URL nicht erreichbar ist
- **THEN** nennen Status, Client-Fehler und Log den Server und die Art des Fehlers, aber nicht das Token

#### Scenario: Server schreibt Geheimnis in die Fehlerausgabe
- **WHEN** ein lokaler Server ein Argument in seine Fehlerausgabe schreibt
- **THEN** erscheint es nicht in den Logs des Hubs

### Requirement: Serverstatus
Das System SHALL pro Server einen der Status `starting`, `online`, `error` oder `off` melden, bei `error` mit der Art des Fehlers.

#### Scenario: Noch nicht geprüft
- **WHEN** ein aktiver Server noch nicht geprüft wurde
- **THEN** meldet der Hub `starting`

#### Scenario: Server startet nicht
- **WHEN** der Startbefehl eines aktiven Servers fehlschlägt
- **THEN** meldet der Hub `error` und die anderen Server bleiben nutzbar

#### Scenario: Server erholt sich
- **WHEN** ein Server im Status `error` wieder erreichbar ist
- **THEN** meldet der Hub `online`, ohne neu gestartet zu werden
