---
name: python-methods
description: Verbindliche Regeln für Methoden und Funktionen in Python in diesem Repo (PEP 8). IMMER laden, bevor eine Python-Funktion oder -Methode geschrieben, geändert, umbenannt oder reviewt wird, auch bei Properties, Signaturen und Docstrings oder wenn die Funktion nur ein Teilschritt einer größeren Aufgabe ist.
---

# Python: Methoden und Funktionen

Quelle: https://peps.python.org/pep-0008/ (PEP 8), hier sinngemäß zusammengefasst. Für Variablen und Konstanten gilt der Skill `python-variables`.

## Benennung

- `lower_case_with_underscores` für Funktionen und Methoden: `load_server_config`, nicht `loadServerConfig`.
- Bezeichner auf Englisch, nur ASCII.
- Öffentliche Namen beschreiben die Verwendung, nicht die Implementierung.
- Instanzmethoden: erstes Argument immer `self`. Klassenmethoden: immer `cls`.
- Nicht öffentliche Methoden: ein führender Unterstrich (`_reload`).
- Zwei führende Unterstriche (Name Mangling) nur, um Namenskonflikte mit Unterklassen zu vermeiden.
- Keine eigenen `__dunder__`-Namen erfinden, nur die dokumentierten verwenden.
- Kollidiert ein Argument mit einem Schlüsselwort, einen Unterstrich anhängen (`class_`, nicht `clss`) oder ein Synonym wählen.

## Öffentlich oder intern

- Im Zweifel nicht öffentlich. Öffentlich machen geht später leichter als zurücknehmen.
- Die öffentliche API eines Moduls mit `__all__` deklarieren.

## Signatur und Leerzeichen

- Ohne Annotation kein Leerzeichen um `=`: `def connect(timeout=5.0):`, Aufruf `connect(timeout=10.0)`.
- Mit Annotation Leerzeichen um `=`: `def connect(timeout: float = 5.0):`.
- Leerzeichen um `->`: `def is_enabled(name: str) -> bool:`.
- Passt die Signatur nicht in eine Zeile, in Klammern umbrechen (kein Backslash): an der öffnenden Klammer ausrichten oder hängend einrücken.

```python
def register_server(
        name: str, category: str,
        enabled: bool = True) -> None:
    ...
```

## Aufbau

- Zwei Leerzeilen um Funktionen und Klassen auf oberster Ebene, eine zwischen Methoden.
- Leerzeilen in einer Funktion sparsam, nur zum Trennen logischer Abschnitte.
- Zeilen höchstens 79 Zeichen, Docstrings und Kommentare höchstens 72.

## Rückgabewerte

- Einheitlich: Gibt ein `return` einen Wert zurück, tun es alle. Sonst `return None` ausschreiben, auch am Ende.

```python
def find_tool(name):
    if name in TOOLS:
        return TOOLS[name]
    return None
```

## Funktionen definieren

- Mit `def`, keinem Namen ein `lambda` zuweisen.

## Properties

- Einfache öffentliche Daten als Attribut anbieten, ohne Getter und Setter. Wird später Logik nötig, eine `@property` daraus machen.
- Properties ohne Seiteneffekte (Caching ist in Ordnung) und nicht für teure Operationen.

## Docstrings

- Für alle öffentlichen Module, Klassen, Funktionen und Methoden, immer mit `"""`.
- Einzeiler schließen in derselben Zeile. Bei mehrzeiligen steht das schließende `"""` auf eigener Zeile.
- Nicht öffentliche Methoden brauchen keinen Docstring, aber einen Kommentar nach der `def`-Zeile, der ihren Zweck beschreibt.

## Abweichungen

Abweichen ist erlaubt, wenn die Regel den Code schlechter lesbar macht, der umgebende Code anders aussieht oder eine Schnittstelle sonst brechen würde. Einheitlichkeit innerhalb eines Moduls geht vor.

Tests unter `tests/` brauchen keine Docstrings und keinen Kommentar nach der `def`-Zeile: Der Testname beschreibt den Zweck.
