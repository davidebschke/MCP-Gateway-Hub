---
name: python-variables
description: Verbindliche Regeln für Variablen, Attribute und Konstanten in Python in diesem Repo (PEP 8). IMMER laden, bevor Python-Variablen, Instanzattribute, Konstanten oder Typvariablen angelegt, umbenannt oder reviewt werden, auch wenn sie nur ein Teilschritt einer größeren Aufgabe sind.
---

# Python: Variablen und Konstanten

Quelle: https://peps.python.org/pep-0008/ (PEP 8), hier sinngemäß zusammengefasst. Für Funktionen und Methoden gilt der Skill `python-methods`.

## Benennung

| Art | Schreibweise | Beispiel |
|---|---|---|
| lokale und globale Variable, Instanzattribut | `lower_case_with_underscores` | `server_count` |
| nicht öffentliches Attribut oder Modul-Global | führender Unterstrich | `_cache` |
| Konstante (auf Modulebene) | `UPPER_CASE_WITH_UNDERSCORES` | `MAX_RETRIES` |
| Typvariable | `CapWords`, kurz | `T`, `VT_co` |

- Bezeichner auf Englisch, nur ASCII.
- Nie `l`, `O` oder `I` als Namen aus einem Zeichen (verwechselbar mit `1` und `0`).
- Kollision mit einem Schlüsselwort: Unterstrich anhängen (`class_`) oder ein Synonym wählen.
- Variablen, die eine Klasse enthalten, heißen bevorzugt `cls`.
- Zwei führende Unterstriche (Name Mangling) nur, um Namenskonflikte mit Unterklassen zu vermeiden.
- Keine eigenen `__dunder__`-Namen erfinden.

## Modul-Dunder

`__all__`, `__version__` usw. stehen nach dem Modul-Docstring und vor den Imports. Nur `from __future__`-Imports stehen davor.

## Zuweisungen und Annotationen

- Je ein Leerzeichen um `=`, `+=` usw.
- Zuweisungen nicht mit zusätzlichen Leerzeichen untereinander ausrichten.
- Annotationen: kein Leerzeichen vor `:`, eines danach.

```python
retries: int = 0
retries += 1
```

## Vergleiche

- Mit `None` immer `is` bzw. `is not`, nicht `==` und nicht `not ... is`.
- `if value is not None:` schreiben, wenn genau das gemeint ist. `if value:` schließt auch `0` und `""` aus.
- Booleans nicht vergleichen: `if enabled:`, nicht `if enabled == True:`.
- Leere Sequenzen über den Wahrheitswert prüfen: `if not servers:`, nicht `if len(servers) == 0:`.

## Kommentare

- Mit dem Code aktuell halten. Ein widersprechender Kommentar ist schlimmer als keiner.
- Inline-Kommentare sparsam, mit mindestens zwei Leerzeichen Abstand, und nichts Offensichtliches beschreiben.

## Abweichungen

Abweichen ist erlaubt, wenn die Regel den Code schlechter lesbar macht, der umgebende Code anders aussieht oder eine Schnittstelle sonst brechen würde. Einheitlichkeit innerhalb eines Moduls geht vor.
