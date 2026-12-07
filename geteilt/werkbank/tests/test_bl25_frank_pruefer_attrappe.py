"""Abnahme K30, Stufe 12 (Lücke aus K29, Entscheid des Owners Nr. 4): Franks Testschreiber erfährt die Attrappe: Ersetzt
sein Test die Funktion aus dem Fund, nennt _pruefer das als Grund, ohne Lauf; auftrag_anlegen gibt dem Testschreiber
diese Prüfung mit dem Block des Funds. Testschreiber als Attrappe, unter tmp_path."""
import subprocess

import pytest

import abnahmetest
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
ATTRAPPE = ("import rechner\n\n\ndef test_add(monkeypatch):\n"
            "    monkeypatch.setattr(rechner, 'add', lambda a, b: 0)\n    assert rechner.add(2, 3) == 5\n")
ECHT = "import rechner\n\n\ndef test_add():\n    assert rechner.add(2, 3) == 5\n"
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Frank übergeben\n"
        "- **Erwartung**: 5.\n- **Ort des Fixes**: `src/rechner.py` (`add`)\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
ZIEL = "tests/test_hm7_add.py"


@pytest.fixture
def projekt(git_repo):
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a - b\n",
                         "plans/beutebuch.md": BUCH}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    return git_repo


def test_pruefer_nennt_die_attrappe(projekt):
    pruefen = frank._pruefer(projekt, ZIEL, frank.fund(BUCH, "HM-7")["block"])
    assert pruefen(ATTRAPPE) == [f"{frank.ATTRAPPE}: rechner.add"]
    assert pruefen(ECHT) == []
    assert not (projekt / ZIEL).exists()


def test_auftrag_anlegen_gibt_den_block_mit(projekt, monkeypatch):
    gesehen = []

    def schreibe(wurzel, plan, stufe, **kw):
        gesehen.append(kw["pruefen"](ATTRAPPE))
        return {"code": 6, "geschrieben": [], "uebersprungen": [], "fehler": ["kein Test"]}

    monkeypatch.setattr(abnahmetest, "abnahme_lokal", schreibe)
    f = frank.fund(BUCH, "HM-7")
    code, _ = frank.auftrag_anlegen(projekt, f, *frank.pruefe(f, projekt))
    assert code == 6 and gesehen == [[f"{frank.ATTRAPPE}: rechner.add"]]
