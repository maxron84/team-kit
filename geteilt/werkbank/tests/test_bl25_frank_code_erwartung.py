"""Abnahme K24, Stufe 4 (BL-25): Der Auftrag des Testschreibers zeigt den Code, den die Erwartung als modul.name
nennt (Funktion, Klasse oder Konstante aus src/<modul>.py), ohne Dateien, die er schon ganz zeigt; auftrag_anlegen
reicht ihn als Zusatz an abnahme_lokal. Unter tmp_path."""
import subprocess

import pytest

import abnahmetest
import frank

PROTOKOLL = ('FELDER = ("zeit", "art")\n\n\ndef anhaengen(ordner, **werte):\n    return werte\n\n\n'
             'def lies(ordner):\n    return []\n\n\nclass Zeile:\n    pass\n')
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'


def _fund(erwartung, weiter=""):
    block = ("### HM-7 — `rechner`: add zieht ab\n- **Status**: an Frank übergeben\n"
             f"- **Erwartung**: {erwartung}\n{weiter}- **Realität**: `protokoll.lies` liefert nichts.\n"
             "- **Ort des Fixes**: `src/rechner.py`\n- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
    return frank.fund("# Beutebuch\n\n## Funde\n\n" + block, "HM-7")


@pytest.fixture
def wurzel(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "protokoll.py").write_text(PROTOKOLL, encoding="utf-8")
    (tmp_path / "src" / "rechner.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
    return tmp_path


def test_funktion_und_konstante_in_der_folge_der_erwartung(wurzel):
    f = _fund("Zusicherung: `protokoll.anhaengen` schreibt eine Zeile mit den Schlüsseln aus `protokoll.FELDER`.")
    text = frank.code_aus_erwartung(wurzel, f, ["src/rechner.py"])
    assert text.startswith("=== CODE AUS DER ERWARTUNG ===\n--- src/protokoll.py: anhaengen ---\n```python\n"
                           "def anhaengen(ordner, **werte):\n    return werte\n```\n")
    assert '--- src/protokoll.py: FELDER ---\n```python\nFELDER = ("zeit", "art")\n```\n' in text
    assert text.index(": anhaengen ---") < text.index(": FELDER ---")
    assert text.endswith("```\n\n")


def test_klasse_und_aufruf_mit_argumenten(wurzel):
    f = _fund("`protokoll.Zeile` und `protokoll.anhaengen(ordner, art=1)` gelten.")
    text = frank.code_aus_erwartung(wurzel, f, [])
    assert "--- src/protokoll.py: Zeile ---\n```python\nclass Zeile:\n    pass\n```\n" in text
    assert "--- src/protokoll.py: anhaengen ---" in text


def test_gezeigte_fehlende_und_unbekannte_fallen_weg(wurzel):
    f = _fund("`rechner.add`, `fehlt.nichts`, `protokoll.gibtsnicht` und `protokoll.anhaengen` gelten.")
    text = frank.code_aus_erwartung(wurzel, f, ["src/rechner.py"])
    assert "rechner" not in text and "fehlt" not in text and "gibtsnicht" not in text
    assert text.count("--- src/") == 1


def test_nur_die_erwartung_mit_ihren_folgezeilen_zaehlt(wurzel):
    assert frank.code_aus_erwartung(wurzel, _fund("5."), []) == ""
    f = _fund("5.", weiter="  und `protokoll.lies` liefert den Eintrag.\n")
    assert "--- src/protokoll.py: lies ---" in frank.code_aus_erwartung(wurzel, f, [])


def test_auftrag_anlegen_reicht_den_code_an_den_testschreiber(git_repo, monkeypatch):
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a - b\n",
                         "src/protokoll.py": PROTOKOLL}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    f = _fund("`protokoll.anhaengen` schreibt.")
    gesehen = {}

    def schreibe(wurzel, plan, stufe, **kw):
        gesehen.update(kw)
        return {"code": 6, "geschrieben": [], "uebersprungen": [], "fehler": ["Syntax"]}

    monkeypatch.setattr(abnahmetest, "abnahme_lokal", schreibe)
    code, _ = frank.auftrag_anlegen(git_repo, f, ["src/rechner.py"], [])
    assert code == 6
    assert gesehen["zusatz"] == frank.code_aus_erwartung(git_repo, f, ["src/rechner.py"])
    assert "--- src/protokoll.py: anhaengen ---" in gesehen["zusatz"]
