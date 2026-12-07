"""Abnahme K25, Stufe 17 (BL-34): frank.zusagen teilt die Erwartung je Satz (nach der Zusicherung und ihrem
Doppelpunkt, ohne sie den ganzen Text samt Folgezeilen); teile_der_zusagen macht daraus höchstens TEILE Texte für den
Testschreiber, unter zwei keinen; auftrag_anlegen reicht sie an abnahme_lokal. Unter tmp_path."""
import subprocess

import abnahmetest
import frank

ERWARTUNG = ('- **Erwartung**: Zusicherung "zwei Versuche": `suche` fragt zweimal. Die Liste hat zwei Einträge; '
             'der zweite ist low.\n  `versuche` endet mit dem Grund. Erst dann kommt der Rest.\n- **Realität**: x')
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'


def test_zusagen_je_satz():
    assert frank.zusagen({"block": ERWARTUNG}) == ["`suche` fragt zweimal.", "Die Liste hat zwei Einträge; der "
                                                   "zweite ist low.", "`versuche` endet mit dem Grund.",
                                                   "Erst dann kommt der Rest."]


def test_ohne_zusicherung_der_ganze_text():
    assert frank.zusagen({"block": "- **Erwartung**: Eins gilt. Zwei gilt.\n"}) == ["Eins gilt.", "Zwei gilt."]
    assert frank.zusagen({"block": "- **Status**: offen\n"}) == []


def test_teile_je_gruppe_hoechstens_vier():
    texte = frank.teile_der_zusagen({"block": ERWARTUNG})
    assert len(texte) == 4 and texte[0] == frank.TEIL_ZUSAGE.format(k=1, n=4, liste="- `suche` fragt zweimal.")
    assert frank.teile_der_zusagen({"block": "- **Erwartung**: Nur eins.\n"}) == []


def test_auftrag_anlegen_reicht_die_teile_weiter(git_repo, monkeypatch):
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a - b\n"}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    block = ("### HM-7 — add\n- **Status**: an Frank übergeben\n" + ERWARTUNG
             + "\n- **Ort des Fixes**: `src/rechner.py`\n- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
    f = frank.fund("# Beutebuch\n\n## Funde\n\n" + block, "HM-7")
    gesehen = {}

    def schreibe(wurzel, plan, stufe, **kw):
        gesehen.update(kw)
        return {"code": 6, "geschrieben": [], "uebersprungen": [], "fehler": ["Syntax"]}

    monkeypatch.setattr(abnahmetest, "abnahme_lokal", schreibe)
    assert frank.auftrag_anlegen(git_repo, f, ["src/rechner.py"], [])[0] == 6
    assert gesehen["teile"] == frank.teile_der_zusagen(f) and len(gesehen["teile"]) == 4
