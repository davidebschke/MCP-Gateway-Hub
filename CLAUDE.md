# MCP-Gateway-Hub

Lokaler MCP-Gateway-Hub in Python: gruppiert MCP-Server in Kategorien, mit Berechtigungen pro Tool, An/Aus-Schaltern, Live-Health-Status und Audit-Logging über ein Web-Dashboard.

Stand: Work in Progress, noch kein Code. Idee, Rechtemodell, Stufenplan und Designstil stehen in `docs/concept.md`.

## Techstack

| Bereich | Wahl |
|---|---|
| MCP | FastMCP 4.2 |
| Backend | Python, FastAPI, Uvicorn |
| Oberfläche | React mit TypeScript, gebaut mit Vite |
| Diagramme | Recharts |
| Speicherung | SQLite mit SQLAlchemy |
| Zugangsdaten | verschlüsselt (cryptography), Schlüssel in keyring |

Das Frontend entsteht erst mit dem Dashboard (Stufe 3); seine Befehle werden dann unter „Werkzeuge“ ergänzt.

## Werkzeuge

Paketmanager ist `uv` (Abhängigkeiten mit `uv add`, Konfiguration in `pyproject.toml`). CI: `.github/workflows/ci.yml`.

| Zweck | Befehl |
|---|---|
| Einrichten | `uv sync` |
| Formatieren | `uv run ruff format .` |
| Linten | `uv run ruff check .` |
| Typprüfung | `uv run pyright` |
| Tests | `uv run pytest` |

## Arbeitsweise (OpenSpec)

- Neue Features und Verhaltensänderungen beginnen mit einem Vorschlag: `/openspec-propose`.
- Umsetzen erst nach Freigabe: `/openspec-apply-change`, danach `/openspec-archive-change`.
- `openspec/specs/` beschreibt den Ist-Stand, `openspec/changes/` die geplanten Änderungen.
- Kleine Korrekturen (Tippfehler, offensichtliche Bugs) brauchen keinen Vorschlag.

## Konventionen

- Vor jedem neuen oder geänderten GitHub-Issue den Skill `issue` laden und befolgen (Titel nach Conventional Commits, Epics mit Sub-Issues).
- Vor jedem neuen Branch den Skill `branch` laden und befolgen (Conventional Branch, z. B. `feat/`, `fix/`).
- Vor jedem Commit den Skill `commit` laden und befolgen (kurz, Conventional Commits).
- Vor jedem Pull Request den Skill `pull-request` laden und befolgen (Conventional Pull Requests).
- Vor dem Schreiben oder Reviewen von Python-Code die Skills `python-methods` und `python-variables` laden und befolgen (PEP 8).
- Vor jedem Commit müssen `uv run ruff format --check .`, `uv run ruff check .`, `uv run pyright` und `uv run pytest` fehlerfrei laufen.
- Vor jedem Commit mit Python-Dateien prüft der Subagent `python-convention-reviewer`, ob diese Regeln eingehalten sind. Damit ist der Subagent ausdrücklich angefordert.
- Vor dem Schreiben oder Reviewen von Dokumentation (`README.md`, `docs/`) den Skill `documentation` laden und befolgen (GitHub-Docs-Konventionen).
- Vor jedem Pull Request prüft der Subagent `documentation-reviewer` die Dokumentation. Damit ist der Subagent ausdrücklich angefordert.
- Vor jedem Pull Request `/code-review` (Bugs) und `/security-review` (Berechtigungen, Zugangsdaten) ausführen und Befunde beheben oder dem Benutzer nennen. Wurden Befunde aus `/code-review` behoben, den Review auf dem korrigierten Stand wiederholen, bis keine neuen Befunde mehr kommen.
- Der Hook `.githooks/commit-msg` prüft das Format. Nach jedem Klonen einmal aktivieren: `git config core.hooksPath .githooks`. Nicht mit `--no-verify` umgehen.
- OpenSpec-Artefakte auf Deutsch; Strukturüberschriften und SHALL/MUST bleiben Englisch.
- Keine Secrets oder Zugangsdaten von MCP-Servern committen.
