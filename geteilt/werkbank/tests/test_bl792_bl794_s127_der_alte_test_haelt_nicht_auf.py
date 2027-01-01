"""BL-792 bis BL-794 (Skizze H, Welle S127): Ein alter Test, der das Alte verlangt, hält eine Kaskade nicht mehr auf.

WAS PASSIERT IST (`Feld Q`, 2026-12-31, 23:35 bis 2027-01-01, 00:42)
    Stufe 2 einer Kaskade brachte neue Farben. Ihr Abnahmetest war in allen neun Versuchen grün, aber zwei alte Tests
    verlangten die vorigen. Der Plan hatte sie nicht gesehen: Zu einem Stil suchte er nur die Tests, die die Seite
    nennen, und diese lasen nur den Stil. Neu planen ging nicht, weil Stufe 1 gebaut war. `stand` erkannte den Halt
    nicht und nannte denselben Befehl noch einmal; mit angepassten Tests lehnte bau den roten Bestand ab; Frank stellte
    sie auf das Alte zurück. Nach 67 Minuten stand die Kaskade, wo sie am Anfang stand.

GEPRÜFT
    plan findet auch die Tests, die nur den Stil lesen. Nennt der Auftrag einen alten Test als geändert, passt ihn der
    Bau vor der Stufe an und committet ihn mit ihr, und die Quittung nimmt den Commit an. Verlangen rote Tests schon,
    was die Stufe bringt, baut bau sie; sonst lehnt es ab wie bisher. stand nennt nach dem Halt einen Weg, der
    weiterführt, auch wenn schon Stufen gebaut sind.
"""
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import bauauftrag
import nachtrag
import planer
import stand
import wege
from attrappe_server import Attrappe, stueck

WERKBANK = Path(planer.__file__).resolve().parent
LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
PLAN = "plans/team-kaskade-2-farbe.md"
STAMM = PLAN[:-3]
AUFTRAG = f"{STAMM}/auftrag.md"
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
VORHER = "def farbe():\n    return 'blau'\n\n\ndef form():\n    return 'rund'\n"
VORLAGE = "def farbe():\n    return 'rot'\n"
NEUER_TEST = "from seite import farbe\n\n\ndef test_neu():\n    assert farbe() == 'rot'\n"
ALTER_TEST = ("from seite import farbe, form\n\n\ndef test_farbe():\n    assert farbe() == 'blau'\n\n\n"
              "def test_form():\n    assert form() == 'rund'\n")
ANGEPASST = ALTER_TEST.replace("== 'blau'", "in ('blau', 'rot')")
FIX = "datei: src/seite.py\n<<<<<<< SEARCH\n    return 'blau'\n=======\n    return 'rot'\n>>>>>>> REPLACE\n"
NENNT = "- Geänderte Datei: `tests/test_alt.py` — ab jetzt gilt die neue Farbe.\n"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _schreibe(repo, name, text):
    pfad = Path(repo) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_bytes(text.encode("utf-8"))


def _commit(repo, nachricht):
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", nachricht)


def _projekt(repo, nennt=True, alter_test=ALTER_TEST, von_hand=False):
    """Ein Plan des Kits mit zwei Stufen; Stufe 1 ist gebaut, Stufe 2 ändert die Farbe."""
    _schreibe(repo, "pyproject.toml", PYPROJECT)
    _schreibe(repo, ".gitignore", "notizen/\n__pycache__/\n")
    _schreibe(repo, "src/seite.py", "def farbe():\n    return 'blau'\n")
    _schreibe(repo, "tests/test_alt.py", alter_test)
    rumpf = "## Schnittstelle\n\n- farbe() liefert rot.\n" + (NENNT if nennt else "")
    _schreibe(repo, AUFTRAG, "**Plan:** Kaskade 2 — Farbe\n**Typ:** Bau\n**Auftrag:** Eine neue Farbe\n**Vorbild:** keins\n"
              "\n---\n" + rumpf)
    schnitt = [{"nr": nr, "titel": titel, "datei": "src/seite.py", "neu": False, "funktionen": [name], "inhalt": titel}
               for nr, titel, name in ((1, "Die Form", "form"), (2, "Die Farbe", "farbe"))]
    texte = ["**Umsetzung:** Form.\n\n```python\ndef form():\n    return 'rund'\n```",
             f"**Umsetzung:** Farbe.\n\n```python\n{VORLAGE}```"]
    a = {"plan": PLAN, "pfad": AUFTRAG, "rumpf": rumpf, "sprache": wege.SPRACHEN["python"],
         "kopf": {"Plan": "Kaskade 2 — Farbe", "Typ": "Bau", "Auftrag": "Eine neue Farbe", "Vorbild": "keins"}}
    plan = planer.plan_text(a, schnitt, texte, ["naht: seite.farbe: liefert rot"])
    _schreibe(repo, PLAN, plan.replace("Geschrieben von werkbank.py plan mit", "Von Hand, nicht mit") if von_hand else plan)
    _schreibe(repo, f"{STAMM}/stufe-1/tests/test_k2_stufe1.py", "from seite import form\n\n\ndef test_eins():\n"
              "    assert form() == 'rund'\n")
    _schreibe(repo, f"{STAMM}/stufe-2/tests/test_k2_stufe2.py", NEUER_TEST)
    _schreibe(repo, f"{STAMM}/sequenz.md", "# Sequenz\n")
    _schreibe(repo, f"{STAMM}/sequenz.sh", "true\n")
    _schreibe(repo, ".ralph-plan", PLAN + "\n")
    _commit(repo, "docs(plan): Kaskade 2")
    _schreibe(repo, "src/seite.py", VORHER)
    _schreibe(repo, "tests/test_k2_stufe1.py", (Path(repo) / f"{STAMM}/stufe-1/tests/test_k2_stufe1.py").read_text("utf-8"))
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", f"feat(stufe1): Die Form\n\nWerkbank-Plan: {PLAN}, Stufe 1")


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}), b"data: [DONE]\n\n"]


def _umgebung(tmp_path, url):
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    return {**{k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}, "WERKBANK_URL": url,
            "WERKBANK_LMS": str(LMS), "ATTRAPPE_LMS_ZUSTAND": str(zustand), "WERKBANK_NOTIZEN": "notizen"}


def _bau(tmp_path, repo, *antworten):
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in antworten]) as a:
        r = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "bau", PLAN, "2"], cwd=repo,
                           env=_umgebung(tmp_path, a.url), capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        return r, len(a.anfragen)


def _test(text):
    return f"```python\n{text}```"


def _geaendert(repo):
    return sorted(_git(repo, "show", "--format=", "--name-only", "HEAD").split())


# --- BL-792: plan sieht die Tests, die nur den Stil lesen --------------------------------------------------------------

def test_plan_findet_die_tests_die_nur_den_stil_lesen(tmp_path):
    _schreibe(tmp_path, "src/index.html", '<link rel="stylesheet" href="stil/style.css">\n')
    _schreibe(tmp_path, "src/stil/style.css", ":root { --grund: blau; }\n")
    _schreibe(tmp_path, "tests/test_stil.py", 'PFAD = W / "src" / "stil" / "style.css"\n')
    _schreibe(tmp_path, "tests/test_seite.py", 'PFAD = "src/index.html"\n')
    _schreibe(tmp_path, "tests/test_fremd.py", 'PFAD = "src/mystyle.css"\n')
    a = {"sprache": wege.SPRACHEN["js"]}
    stufe = {"nr": 1, "datei": "src/stil/style.css"}
    assert planer.bestand_tests(tmp_path, a, [stufe], 1) == ["tests/test_seite.py", "tests/test_stil.py"]
    assert planer.bestand_tests(tmp_path, a, [{"nr": 1, "datei": "src/index.html"}], 1) == ["tests/test_seite.py"]


# --- BL-793: der Bau passt an, was der Auftrag nennt --------------------------------------------------------------------

def test_der_bau_passt_den_genannten_test_an_und_committet_ihn(git_repo, tmp_path):
    _projekt(git_repo)
    r, anfragen = _bau(tmp_path, git_repo, _test(ANGEPASST), FIX)
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-1500:]
    assert anfragen == 2
    assert "tests/test_alt.py verlangt noch, was diese Stufe ändert" in r.stdout
    assert _geaendert(git_repo) == ["src/seite.py", "tests/test_alt.py", "tests/test_k2_stufe2.py"]
    assert (git_repo / "tests/test_alt.py").read_text(encoding="utf-8") == ANGEPASST
    assert _git(git_repo, "status", "--short") == ""


def test_auch_der_zweite_versuch_hat_den_angepassten_test(git_repo, tmp_path):
    _projekt(git_repo)
    r, _ = _bau(tmp_path, git_repo, _test(ANGEPASST), FIX.replace("'rot'", "'gelb'"), FIX)
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-1500:]
    assert (git_repo / "tests/test_alt.py").read_text(encoding="utf-8") == ANGEPASST


def test_gelingt_die_fassung_nicht_bleibt_alles_wie_es_war(git_repo, tmp_path):
    """Ein Test, der nichts mehr prüft, gilt nicht; die Stufe wird dann nicht gebaut."""
    _projekt(git_repo)
    stumm = _test(ALTER_TEST.replace("assert farbe() == 'blau'", "pass"))
    vorher = _git(git_repo, "rev-parse", "HEAD")
    r, _ = _bau(tmp_path, git_repo, *[stumm] * planer.VERSUCHE)
    assert r.returncode == 6, r.stdout[-1500:] + r.stderr[-1500:]
    assert "der alte Test tests/test_alt.py ließ sich" in r.stdout + r.stderr
    assert _git(git_repo, "rev-parse", "HEAD") == vorher and _git(git_repo, "status", "--short") == ""


def test_ohne_den_auftrag_aendert_der_bau_keinen_alten_test(git_repo, tmp_path):
    _projekt(git_repo, nennt=False)
    r, _ = _bau(tmp_path, git_repo, FIX, FIX, FIX)
    assert r.returncode == 6
    assert "aber die Tests der geänderten Dateien sind rot" in r.stdout + r.stderr
    assert (git_repo / "tests/test_alt.py").read_text(encoding="utf-8") == ALTER_TEST


def test_ein_genannter_test_der_gruen_bleibt_kostet_keine_anfrage(git_repo, tmp_path):
    _projekt(git_repo, alter_test=ANGEPASST)
    r, anfragen = _bau(tmp_path, git_repo, FIX)
    assert r.returncode == 0 and anfragen == 1, r.stdout[-1500:] + r.stderr[-1500:]


@pytest.mark.parametrize("satz", ["- `tests/test_alt.py` bleibt, wie er ist.\n", "- tests/test_gibtsnicht.py ändert sich.\n"])
def test_nur_eine_vorhandene_und_als_geaendert_genannte_datei_zaehlt(git_repo, satz):
    _projekt(git_repo, nennt=False)
    _schreibe(git_repo, AUFTRAG, (git_repo / AUFTRAG).read_text(encoding="utf-8") + satz)
    assert nachtrag.genannte(git_repo, bauauftrag.lies(git_repo, PLAN, 2))[1] == []


def test_die_quittung_nimmt_den_commit_mit_dem_alten_test_an(git_repo, tmp_path, monkeypatch, capsys):
    """Die Abnahmequellen des Plans bleiben unberührt; ein Nachtrag dort hätte die Stufe nicht quittiert (Exit 47)."""
    datei = next((o / "tools/programmstufe.py" for o in (WERKBANK.parent, WERKBANK.parent.parent)
                  if (o / "tools/programmstufe.py").is_file()), None)
    if datei is None:
        pytest.skip("programmstufe.py liegt hier nicht")
    spec = importlib.util.spec_from_file_location("programmstufe_s127", datei)
    ps = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ps)
    _projekt(git_repo)
    monkeypatch.chdir(git_repo)
    befehl = f'"{sys.executable}" "{WERKBANK / "werkbank.py"}" bau {{plan}} {{stufe}}'
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in (_test(ANGEPASST), FIX)]) as a:
        assert ps.fahren(PLAN, 2, befehl, str(tmp_path / "stufe.json"), 120,
                         umgebung=_umgebung(tmp_path, a.url)) == 0, capsys.readouterr()


# --- BL-794: rote Tests, die schon das Neue verlangen --------------------------------------------------------------------

def _umgestellt(repo, text="'rot'"):
    _schreibe(repo, "tests/test_alt.py", ALTER_TEST.replace("'blau'", text))
    _commit(repo, "docs(tests): auf das Neue gestellt")


def test_rote_tests_die_das_neue_verlangen_halten_den_bau_nicht_auf(git_repo, tmp_path):
    _projekt(git_repo)
    _umgestellt(git_repo)
    r, anfragen = _bau(tmp_path, git_repo, FIX)
    assert r.returncode == 0 and anfragen == 1, r.stdout[-1500:] + r.stderr[-1500:]
    assert "Rote Tests verlangen schon, was diese Stufe bringt" in r.stdout
    assert _geaendert(git_repo) == ["src/seite.py", "tests/test_k2_stufe2.py"]


@pytest.mark.parametrize("text, von_hand", [("'gelb'", False), ("'rot'", True)])
def test_sonst_lehnt_bau_einen_roten_bestand_ab_wie_bisher(git_repo, tmp_path, text, von_hand):
    """Ein Test, den auch die Stufe nicht grün macht, und ein Plan von Hand."""
    _projekt(git_repo, von_hand=von_hand)
    _umgestellt(git_repo, text)
    r, anfragen = _bau(tmp_path, git_repo, FIX)
    assert r.returncode == 3 and anfragen == 0
    assert "Bestand rot" in r.stdout + r.stderr


# --- stand nennt den Weg ----------------------------------------------------------------------------------------------

def _stand(repo, monkeypatch, capsys, grund, ergebnis="fehler"):
    _schreibe(repo, "notizen/protokoll.jsonl", json.dumps({
        "zeit": "2026-12-31T23:35:22+01:00", "quelle": f"{PLAN}#stufe-2", "art": "bau", "ergebnis": ergebnis,
        "grund": grund, "exit": 6}) + "\n")
    _schreibe(repo, ".ralph-state", "2\n")
    _git(repo, "add", "-f", ".ralph-state")
    _git(repo, "commit", "-qm", "chore: Zeiger")
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(Path(repo) / "notizen"))
    monkeypatch.chdir(repo)
    stand.stand(repo)
    return capsys.readouterr().out


GANZE_SUITE = ("Versuch 3: Abnahme grün, aber andere Tests des Projekts sind jetzt rot (Code 1); was sie prüfen, gilt "
               "weiter. 1 rot: tests/test_alt.py::test_farbe")


def test_stand_erkennt_den_halt_und_fragt_den_menschen(git_repo, monkeypatch, capsys):
    _projekt(git_repo, nennt=False)
    aus = _stand(git_repo, monkeypatch, capsys, GANZE_SUITE)
    assert "Stufe 2: bau scheiterte an vorhandenen Tests (tests/test_alt.py)" in aus, aus
    assert "Stufe 2 ändert, was ein alter Test verlangt" in aus and "Geänderte Datei: `<Pfad>`" in aus
    assert "verwerfen" not in aus.split("Nächster Schritt", 1)[1].split("\n", 1)[0]


def test_stand_nennt_die_sequenz_wenn_der_auftrag_den_test_nennt(git_repo, monkeypatch, capsys):
    _projekt(git_repo)
    aus = _stand(git_repo, monkeypatch, capsys, GANZE_SUITE)
    assert "der nächste Lauf sie an (Kit-BL-793)" in aus, aus
    assert "Derselbe Befehl fährt ab Stufe 2 weiter" in aus


def test_stand_fragt_nicht_nach_tests_die_die_stufe_gruen_macht(git_repo, monkeypatch, capsys):
    _projekt(git_repo)
    _umgestellt(git_repo)
    rot = "Bestand rot (Code 1):\n1 rot: tests/test_alt.py::test_farbe"
    aus = _stand(git_repo, monkeypatch, capsys, rot, "abgelehnt")
    assert "Die roten Tests verlangen schon, was Stufe 2 bringt" in aus, aus
    assert stand.ROTE_TESTS not in aus and "Derselbe Befehl fährt ab Stufe 2 weiter" in aus
    _umgestellt(git_repo, "'gelb'")
    stand.stand(git_repo)
    assert stand.ROTE_TESTS in capsys.readouterr().out
