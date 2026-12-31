# Tasks

## 1. Projektgerüst

- [ ] 1.1 Paket `src/mcp_gateway_hub` anlegen, `pyproject.toml` auf installierbares Paket umstellen, Abhängigkeiten mit `uv add` ergänzen; `uv sync` und ein Import des Pakets laufen fehlerfrei
- [ ] 1.2 Ersten Test unter `tests/` anlegen und den Exit-Code-5-Sonderfall aus CI, `CLAUDE.md` und `README.md` entfernen; `uv run pytest` endet mit Exit-Code 0

## 2. Speicherung

- [ ] 2.1 Datenmodell für Server und Kategorien mit Namensregeln (höchstens 32 Zeichen) und fester Kategorie `general`; Tests decken ungültige, zu lange und doppelte Namen, das Löschen belegter Kategorien und den Schutz von `general` ab
- [ ] 2.2 Konfiguration mit Schlüssel aus `keyring` ver- und entschlüsseln; Tests belegen, dass kein Token in der Datenbankdatei steht, ohne Schlüsselspeicher nichts gespeichert wird und ein verlorener Schlüssel zu `error` führt

## 3. Schutz und Verwaltungs-API

- [ ] 3.1 Admin-Token erzeugen, verwahren und per Befehl anzeigen; Test belegt HTTP 401 ohne gültiges Token
- [ ] 3.2 Bindung an Loopback und Prüfung von `Host` und `Origin`; Tests belegen HTTP 403 für fremde Herkunft auf `/api` und `/mcp`
- [ ] 3.3 REST-API für Server und Kategorien; Tests decken Anlegen, Ändern, Abschalten, Löschen und Neustart ab, Antworten sind maskiert und nur der eigene Aufruf liefert URL und Argumente

## 4. Gateway

- [ ] 4.1 Registry-Provider und `/mcp` mit HTTP-Servern; Tests belegen Präfixe, Weiterleitung von Ergebnis und Fehler sowie Änderungen ohne Neustart
- [ ] 4.2 stdio-Server als dauerhafte Prozesse mit Start und Stopp; Test belegt, dass zwei Aufrufe denselben Prozess nutzen und Abschalten ihn beendet
- [ ] 4.3 Endpunkte `/mcp/<kategorie>`; Tests decken Filtern, Ablehnen fremder Aufrufe und HTTP 404 ab
- [ ] 4.4 Statusprüfung im Hintergrund; Tests belegen `starting`, `online`, `error`, `off`, Erholung und dass ein hängender Server die Tool-Liste nicht blockiert und ein Testgeheimnis weder in Logs, Status noch Client-Fehlern erscheint, auch nicht über die Fehlerausgabe eines Prozesses

## 5. Abschluss

- [ ] 5.1 Anleitung in `README.md` zum Starten, Anlegen eines Servers und Verbinden eines Clients; die Schritte laufen wie beschrieben
- [ ] 5.2 Durchgängige Prüfung mit einem echten MCP-Client und je einem stdio- und HTTP-Server unter Windows; alle Prüfbefehle aus `CLAUDE.md` laufen fehlerfrei
