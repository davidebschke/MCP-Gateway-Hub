# Spec Delta

## Purpose

Niemand außer dem Besitzer des Rechners kann über den Hub Server verwalten und damit Programme starten.

## ADDED Requirements

### Requirement: Nur lokal erreichbar
Das System MUST standardmäßig ausschließlich auf der Loopback-Adresse lauschen.

#### Scenario: Zugriff aus dem Netzwerk
- **WHEN** ein anderer Rechner den Hub ansprechen will
- **THEN** kommt keine Verbindung zustande

### Requirement: Herkunft prüfen
Das System MUST Anfragen mit fremdem `Host`- oder `Origin`-Header auf allen Endpunkten ablehnen.

#### Scenario: Fremde Webseite
- **WHEN** eine Anfrage mit dem `Origin` einer fremden Webseite eintrifft
- **THEN** wird sie mit HTTP 403 abgelehnt

### Requirement: Admin-Token
Die Verwaltungs-API MUST ein Admin-Token verlangen. Das System SHALL das Token beim ersten Start zufällig erzeugen, sicher verwahren und dem Besitzer über die Kommandozeile anzeigen.

#### Scenario: Anfrage ohne gültiges Token
- **WHEN** eine Verwaltungsanfrage ohne gültiges Token eintrifft
- **THEN** wird sie mit HTTP 401 abgelehnt und nichts geändert
