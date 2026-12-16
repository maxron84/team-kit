"""Welle S41 (Kit-BL-480, Kit-BL-481): Was Kaskade 7 in `Feld K` zeigte. Der Owner hielt sie zweimal an, am Abend
des 2026-12-15 („Ich habe das Projekt jetzt angehalten, du darfst analysieren und entsprechend handeln.“) und am
Morgen danach („Ein neuer Versuch ist jetzt beendet, analysieren und handeln.“).

(1) BL-480: Sechsmal hielt plan an, mit der Ursache aus Kit-BL-475: Zwei grüne Tests legen eine Datei im
    Projektordner an, sobald der Fix das Skript bis zum Schreiben kommen lässt, und zwei andere lesen sie. Einen Weg,
    die zwei anzupassen, gab es nicht; plan passte nur rote Tests an. Nennt der Auftrag sie jetzt (Geänderte Datei),
    passt plan sie mit dem Testschreiber an, damit sie unter tmp_path schreiben, und prüft den ganzen Lauf noch einmal.
(2) BL-481: Der Berater gab werkbank.py fahren die Zeile mit und bekam Exit 2; fahren nimmt sie jetzt hin und fährt
    die Zeile von stand.
"""
import contextlib
import json
import subprocess
from pathlib import Path

import pytest

import consultant
import planer
import wege
import werkbank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
PRODUKT = ("import os\nfrom pathlib import Path\n\n\ndef wert():\n    return 2\n\n\ndef schreibe():\n"
           "    Path(os.environ.get('PROBE_KONFIG', '.konfig')).write_text('x=1\\n')\n")
TAETER = ("from probe import schreibe\n\n\ndef test_schreibt():\n    schreibe()\n    assert True\n")
OPFER = 'from pathlib import Path\n\n\ndef test_liest():\n    assert not Path(".konfig").exists()\n'
EHRLICH = "from probe import wert\n\n\ndef test_wert():\n    assert wert() == 2\n"
TESTS = ["tests/test_a_taeter.py", "tests/test_b_opfer.py", "tests/test_c_ehrlich.py"]
GUT = ("```python\nfrom probe import schreibe\n\n\ndef test_schreibt(tmp_path, monkeypatch):\n"
       "    monkeypatch.setenv('PROBE_KONFIG', str(tmp_path / 'k'))\n    schreibe()\n    assert True\n```")
PLAN = "plans/team-kaskade-2-x.md"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _schreibe(repo, name, text):
    pfad = Path(repo) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8", newline="\n")


def _projekt(repo):
    _schreibe(repo, "pyproject.toml", PYPROJECT)
    _schreibe(repo, "src/probe.py", PRODUKT)
    for name, text in zip(TESTS, (TAETER, OPFER, EHRLICH)):
        _schreibe(repo, name, text)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "projekt")


def _stufe():
    schnitt = [{"nr": 1, "titel": "Wert", "datei": "src/probe.py", "neu": False, "funktionen": ["wert"],
                "inhalt": "x"}]
    texte = ["wert bleibt.\n\n```python\ndef wert():\n    return 2\n```"]
    return schnitt, texte, [("src/probe.py", "def wert():\n    return 2\n", False)]


# --- spur_lesen: was eine Fassung erfüllen muss ----------------------------------------------------------------

def test_spur_lesen_nimmt_die_gute_fassung(git_repo, monkeypatch):
    _projekt(git_repo)
    monkeypatch.chdir(git_repo)
    _, _, stufen = _stufe()
    neu = planer.spur_lesen(GUT, git_repo, stufen, TESTS[0], TAETER, {}, [".konfig"])
    assert "monkeypatch.setenv('PROBE_KONFIG'" in neu


@pytest.mark.parametrize("antwort, grund", [
    ("ohne Zaun", "genau ein Zaun"),
    ("```python\nfrom probe import schreibe\n\n\ndef test_schreibt():\n    schreibe()\n    assert True\n```",
     "der Test legt im Projektordner noch an: .konfig"),
    ("```python\nfrom probe import schreibe\n\n\ndef test_anders(tmp_path, monkeypatch):\n"
     "    monkeypatch.setenv('PROBE_KONFIG', str(tmp_path / 'k'))\n    schreibe()\n    assert True\n```",
     "jeder Fall bleibt mit seinem Namen"),
    ("```python\nfrom probe import schreibe\n\n\ndef test_schreibt(tmp_path, monkeypatch):\n"
     "    monkeypatch.setenv('PROBE_KONFIG', str(tmp_path / 'k'))\n    schreibe()\n```", "weniger assert"),
    ("```python\nimport pytest\nfrom probe import schreibe\n\n\n@pytest.mark.skip\ndef test_schreibt():\n"
     "    assert True\n```", "kein skip"),
])
def test_spur_lesen_lehnt_ab(git_repo, monkeypatch, antwort, grund):
    _projekt(git_repo)
    monkeypatch.chdir(git_repo)
    _, _, stufen = _stufe()
    with pytest.raises(planer.NichtInForm) as fehler:
        planer.spur_lesen(antwort, git_repo, stufen, TESTS[0], TAETER, {}, [".konfig"])
    assert grund in str(fehler.value), fehler.value


def test_die_anfrage_nennt_die_zeilen_mit_dem_pfad(git_repo):
    _projekt(git_repo)
    schnitt, texte, _ = _stufe()
    a = {"rumpf": "## Lage\n\n- x\n"}
    anfrage = planer.anfrage_spur(a, schnitt, texte, schnitt[0], TESTS[0], TAETER, [".konfig"], git_repo)
    assert anfrage.startswith(planer.SPUR) and "=== ER LEGT IM PROJEKTORDNER AN ===\n.konfig" in anfrage
    assert "Path(os.environ.get('PROBE_KONFIG', '.konfig')).write_text('x=1\\n')" in anfrage, anfrage


# --- bestand_pruefen: der Weg im Plan ---------------------------------------------------------------------------

@contextlib.contextmanager
def _sitzung(url, wurzel):
    yield type("S", (), {"modell": lambda self, name: 0.0})()


def _plan_lauf(git_repo, monkeypatch, auftrag_text, antwort=GUT):
    _projekt(git_repo)
    monkeypatch.chdir(git_repo)
    monkeypatch.setattr(planer, "bestand_tests", lambda wurzel, a, schnitt, nr: TESTS)
    monkeypatch.setattr(planer.openrouter, "sitzung", _sitzung)
    gefragt = []

    def fragen(url, anfrage, lesen, notizen, quelle):
        gefragt.append(quelle)
        try:
            return lesen(antwort), []
        except planer.NichtInForm as fehler:
            return None, [str(fehler)]

    monkeypatch.setattr(planer, "fragen", fragen)
    schnitt, texte, _ = _stufe()
    a = {"plan": PLAN, "text": auftrag_text, "rumpf": "## Lage\n", "sprache": wege.SPRACHEN["python"]}
    angepasst = {}
    code, satz = planer.bestand_pruefen(git_repo, a, "http://127.0.0.1:9", git_repo / "notizen", schnitt, texte,
                                        schnitt[0], angepasst)
    return code, satz, schnitt[0], angepasst, gefragt


def test_nennt_der_auftrag_den_taeter_passt_plan_ihn_an(git_repo, monkeypatch):
    code, satz, stufe, angepasst, gefragt = _plan_lauf(
        git_repo, monkeypatch, "## Schnittstelle\n\n- Geänderte Datei: tests/test_a_taeter.py\n")
    assert (code, satz) == (0, "Stufe 1 bringt angepasste Tests mit, die nicht mehr ins Projekt schreiben: "
                               "tests/test_a_taeter.py (der Auftrag nennt sie; Kit-BL-480)")
    assert gefragt == [f"{PLAN}#spur-1"] and stufe["bestand"] == ["tests/test_a_taeter.py"]
    assert (git_repo / PLAN[:-3] / "stufe-1" / "tests" / "test_a_taeter.py").read_text(encoding="utf-8") == \
        angepasst["tests/test_a_taeter.py"]
    assert (git_repo / "tests" / "test_a_taeter.py").read_text(encoding="utf-8") == TAETER, "das Projekt bleibt"
    assert not (git_repo / ".konfig").exists()


def test_ohne_den_taeter_im_auftrag_nennt_der_halt_die_zeile(git_repo, monkeypatch):
    code, satz, _, _, gefragt = _plan_lauf(git_repo, monkeypatch, "## Schnittstelle\n\n- nichts\n")
    assert code == 7 and gefragt == [], satz
    assert "je in einer Zeile (Geänderte Datei: tests/test_a_taeter.py), passt plan sie an" in satz, satz
    assert satz.endswith(f"erst werkbank.py verwerfen {PLAN} (Kit-BL-475)"), satz


def test_gelingt_die_fassung_nicht_haelt_plan_rot(git_repo, monkeypatch):
    schlecht = "```python\nfrom probe import schreibe\n\n\ndef test_schreibt():\n    schreibe()\n    assert True\n```"
    code, satz, _, _, _ = _plan_lauf(git_repo, monkeypatch,
                                     "## Schnittstelle\n\n- Geänderte Datei: tests/test_a_taeter.py\n", schlecht)
    assert code == 6 and "der Test tests/test_a_taeter.py, der im Projektordner .konfig anlegt" in satz, satz
    assert "der Test legt im Projektordner noch an: .konfig" in satz and satz.endswith("(Kit-BL-480)"), satz


# --- BL-481: fahren mit einer Zeile ------------------------------------------------------------------------------

def test_fahren_nimmt_eine_zeile_hin(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert werkbank.main(["fahren", "env -u OPENROUTER_API_KEY ./architekt.sh plan x"]) == 4
    aus = capsys.readouterr().out
    assert aus.startswith("fahren nimmt keine Zeile: Es fährt die Zeile, die stand nennt; die Angabe zählt nicht "
                          "(Kit-BL-481).\n") and consultant.OHNE_BERATER in aus, aus
    consultant.fahren_datei().write_text(json.dumps({"port": 9, "schluessel": "x", "wurzel": str(tmp_path)}),
                                         encoding="utf-8")
    assert werkbank.main(["fahren"]) == 4, "ohne Zeile wie bisher"


def test_das_briefing_sagt_es():
    briefing = Path(__file__).resolve().parents[3] / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("Du nennst die Tests, die anlegen, im Auftrag je in einer Zeile wie `plan` sie nennt (`Geänderte Datei: "
            "<Pfad>`), committest und fährst `plan` neu; die roten Tests nennst du nicht. `plan` passt die Tests, die "
            "anlegen, selbst an.") in text
