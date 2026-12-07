"""Abnahme K25, Stufe 13 (BL-34, Entscheid K25 Nr. 7): Der Testschreiber sieht, wie der Code die Ausnahmen wirft,
die der Fund in Backticks nennt: frank.raise_zeilen nennt jede raise-Anweisung unter src/ mit Datei und Zeile, sonst
nichts; TESTSCHREIBER verlangt Attrappen wie im Code; auftrag_anlegen hängt die Zeilen an den Zusatz. Unter
tmp_path."""
import subprocess

import abnahmetest
import frank

LM = ('class Weg(Exception):\n    pass\n\n\ndef f(x):\n    if x:\n        raise Weg("leer", ergebnis=x)\n'
      '    raise ValueError("x")\n\n\ndef g():\n    raise Weg\n')
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'


def _fund(text):
    block = ("### HM-7 — f wirft\n- **Status**: an Frank übergeben\n" + text
             + "\n- **Ort des Fixes**: `src/lm.py`\n- **Reproducer-Test**: `tests/test_hm7_lm.py`\n")
    return frank.fund("# Beutebuch\n\n## Funde\n\n" + block, "HM-7")


def test_raise_zeilen_mit_datei_und_zeile(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "lm.py").write_text(LM, encoding="utf-8")
    text = frank.raise_zeilen(tmp_path, _fund("- **Reproschritte**: `lm.Weg` mit `ergebnis=None`, dann `f(1)`."))
    assert text == ('=== SO WIRFT DER CODE DIE GENANNTEN AUSNAHMEN ===\nsrc/lm.py:7: raise Weg("leer", ergebnis=x)\n'
                    "src/lm.py:12: raise Weg\n\n")


def test_ohne_genannte_ausnahme_leer(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "lm.py").write_text(LM, encoding="utf-8")
    assert frank.raise_zeilen(tmp_path, _fund("- **Erwartung**: `f(1)` gilt.")) == ""


def test_regel_im_testschreiber():
    assert "SO WIRFT DER CODE" in frank.TESTSCHREIBER and "mit denselben Argumenten" in frank.TESTSCHREIBER


def test_auftrag_anlegen_haengt_die_zeilen_an(git_repo, monkeypatch):
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/lm.py": LM}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    f = _fund("- **Reproschritte**: `lm.Weg`.")
    gesehen = {}

    def schreibe(wurzel, plan, stufe, **kw):
        gesehen.update(kw)
        return {"code": 6, "geschrieben": [], "uebersprungen": [], "fehler": ["Syntax"]}

    monkeypatch.setattr(abnahmetest, "abnahme_lokal", schreibe)
    assert frank.auftrag_anlegen(git_repo, f, ["src/lm.py"], [])[0] == 6
    assert gesehen["zusatz"] == (frank.code_aus_erwartung(git_repo, f, ["src/lm.py"])
                                 + frank.raise_zeilen(git_repo, f))
    assert "=== SO WIRFT DER CODE" in gesehen["zusatz"]
