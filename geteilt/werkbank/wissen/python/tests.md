# Tests mit pytest

## Regel

- Die Tests liegen unter `tests/` und importieren die Module unter `src/` direkt (`import status`); den Pfad setzt
  `pyproject.toml` mit `pythonpath = ["src"]` unter `[tool.pytest.ini_options]`. Fehlt der Eintrag, setzt ihn jeder
  Test oben selbst: `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))` vor `import status`.
- Geprüft wird, was die Schnittstelle zusagt: Rückgaben, Ausgaben (ganze Zeilen über `capsys`), Exit-Codes von
  `main([...])` und Ausnahmen mit `pytest.raises(StatusFalsch, match="…")`.
- `main([...])` bekommt nur Texte, wie von der Kommandozeile: `str(tmp_path / "liga.db")`, nie einen `Path`. Ein
  Test, der dem Programm etwas anderes gibt, zwingt den Fix, den Code dafür zu verbiegen.
- Jede Quelle ist eine Attrappe unter `tmp_path`: eine Datei statt `/etc/os-release`, ein kleines Skript statt
  `apt`, gesetzt mit `monkeypatch.setattr(modul, "KONSTANTE", ...)` oder `monkeypatch.setenv`. Kein Test liest die
  echte Maschine, ruft das echte `apt` oder `sudo` oder geht ins Netz.
- Eine Attrappe schreibt ihren Aufruf in eine Spur; was nicht laufen darf, prüft der Test an der fehlenden Spur.
- Fixtures, die mehrere Tests brauchen, stehen in `tests/conftest.py`.
- Ein Test, ein Fall; der Name sagt ihn: `test_version_ohne_version_id_ist_statusfalsch`. Fälle gleicher Form fasst
  `pytest.mark.parametrize` zusammen.

## Beispiel

```python
import pytest

import status


def test_version_ohne_anfuehrungszeichen(tmp_path):
    datei = tmp_path / "os-release"
    datei.write_text('NAME="Debian GNU/Linux"\nVERSION_ID="13"\n', encoding="utf-8")
    assert status.version(datei) == "13"


def test_version_ohne_version_id_ist_statusfalsch(tmp_path):
    datei = tmp_path / "os-release"
    datei.write_text("NAME=Debian\n", encoding="utf-8")
    with pytest.raises(status.StatusFalsch, match="keine VERSION_ID"):
        status.version(datei)


def test_main_zeigt_die_version(tmp_path, monkeypatch, capsys):
    (tmp_path / "os-release").write_text("VERSION_ID=13\n", encoding="utf-8")
    monkeypatch.setattr(status, "OS_RELEASE", tmp_path / "os-release")
    assert status.main(["version"]) == 0
    assert capsys.readouterr().out.splitlines() == ["Version: 13"]


def test_main_ohne_datei_endet_mit_exit_1(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(status, "OS_RELEASE", tmp_path / "fehlt")
    assert status.main(["version"]) == 1
    aus = capsys.readouterr()
    assert aus.out == "" and aus.err.startswith("status: ")


@pytest.mark.parametrize("angaben", [[], ["gibt-es-nicht"]])
def test_falscher_aufruf_endet_mit_exit_2(angaben):
    with pytest.raises(SystemExit) as ende:
        status.main(angaben)
    assert ende.value.code == 2
```

## Nicht so

- `main(["stand", "--datenbank", tmp_path / "x.db"])`: ein `Path` statt Text; auf der Kommandozeile kommen nur
  Texte an, also `str(tmp_path / "x.db")`.
- `assert "13" in aus.out`: trifft auch `113`; vergleiche ganze Zeilen.
- Ein Test ohne Attrappe für Dateien des Systems, Programme oder das Netz.
- Einen Abnahmetest ändern, damit er grün wird: Er ist der Vertrag; geändert wird der Code.
- `time.sleep` statt einer Bedingung, und Tests, die voneinander abhängen.
- Dateien außerhalb von `tmp_path` schreiben.
