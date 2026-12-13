"""BL-452 bis BL-454 (Skizze H, Welle S29): was Kaskade 3 in `Feld K` zeigte.

WAS DER OWNER SAGTE (2026-12-13)
    „Okay, nach den Suiten fährst du selbständig das Update, du darfst nebenbei das Feldprojekt und den Versuch K3
    analysieren und handeln.“

WAS K3 ZEIGTE
    Die Stufe ändert einen Text, den ein Test aus Kaskade 1 wörtlich prüft. bau scheiterte dreimal daran (die Tests
    der geänderten Dateien rot); die Selbstprüfung von plan fuhr sie nicht. Den Plan, schon committet, schrieb plan
    nicht neu, und verwerfen räumte ihn nicht weg: Die Kaskade stand still.

GEPRÜFT
    BL-452: verwerfen räumt einen committeten Plan samt Abnahmequellen und Sequenz in einem Commit, solange keine
    Stufe gebaut ist, sonst nicht. BL-453: plan fährt die vorhandenen Tests der Datei einer Stufe gegen die Vorlage;
    nennt der Auftrag die Testdatei, passt der Testschreiber ihre roten Fälle an (Attrappe des Modells), sonst hält
    plan mit Exit 7 an; bau legt die Fassung des Plans vor dem Modell hin und committet sie mit (echter Lauf mit
    einer Attrappe des Servers); stand nennt nach so einem Halt den Weg. BL-454: das Briefing.
"""
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import abschluss
import bauauftrag
import lmrest
import lmsteuerung
import planer
import stand
import werkbank
from attrappe_server import Attrappe, stueck

WERKBANK = Path(planer.__file__).resolve().parent
WURZEL = Path(__file__).resolve().parents[3]
LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
Z = "`" * 3

AUFTRAG = "plans/team-kaskade-3-text/auftrag.md"
PLAN = "plans/team-kaskade-3-text.md"
QUELLE = "plans/team-kaskade-3-text/stufe-1/tests/test_k3_stufe1.py"
SEQUENZ = "plans/team-kaskade-3-text/sequenz.md"
KOPF = "**Plan:** Kaskade 3 — Text\n**Typ:** Bau\n**Auftrag:** Der Gruß wird neu.\n**Vorbild:** keins\n---\n\n"
TEXT_ALT = "def gruss():\n    return 'alt'\n\n\ndef rest():\n    return 1\n"
TEST_ALT = ("import sys\nfrom pathlib import Path\n\nsys.path.insert(0, str(Path(__file__).resolve().parents[1] / "
            "'src'))\nimport text  # noqa: E402\n\n\ndef test_gruss():\n    assert text.gruss() == 'alt'\n\n\n"
            "def test_rest():\n    assert text.rest() == 1\n")
ANGEPASST = TEST_ALT.replace("assert text.gruss() == 'alt'", "assert text.gruss() in ('alt', 'neu')")
VORLAGE = f"**Umsetzung:** der neue Gruß.\n\n{Z}python\ndef gruss():\n    return 'neu'\n{Z}\n"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _schreibe(repo, name, inhalt):
    p = Path(repo) / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(inhalt, encoding="utf-8")
    return p


# --- BL-452: verwerfen auch committet, solange nichts gebaut ist ----------------------------------------------------

def _committeter_plan(repo):
    _schreibe(repo, "src/text.py", TEXT_ALT)
    _schreibe(repo, AUFTRAG, KOPF + "## Lage\n\n- Der Gruß wird neu.\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "auftrag")
    _schreibe(repo, PLAN, "# Kaskade 3 — Text\n\n## Stufe 1 — Gruß\n")
    _schreibe(repo, QUELLE, "def test_x():\n    assert False\n")
    _schreibe(repo, SEQUENZ, "# Sequenz\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "docs(plan): Kaskade 3 - Plan")


def test_verwerfen_raeumt_einen_committeten_plan_ohne_gebaute_stufe(git_repo, monkeypatch, capsys):
    _committeter_plan(git_repo)
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["verwerfen", PLAN]) == 0
    aus = capsys.readouterr().out
    assert f"{PLAN}: verworfen, 3 Dateien" in aus and ", committet als " in aus, aus
    assert not (git_repo / PLAN).exists() and not (git_repo / QUELLE).exists() and not (git_repo / SEQUENZ).exists()
    assert (git_repo / AUFTRAG).is_file() and _git(git_repo, "status", "--short") == ""
    assert _git(git_repo, "log", "-1", "--format=%s").strip() == ("docs(plan): Kaskade 3 - Plan verworfen, keine Stufe "
                                                                  "gebaut (Kit-BL-452)")
    assert set(_git(git_repo, "show", "--name-only", "--format=", "HEAD").split()) == {PLAN, QUELLE, SEQUENZ}


def test_verwerfen_laesst_einen_plan_stehen_nach_dem_gebaut_wurde(git_repo, monkeypatch, capsys):
    _committeter_plan(git_repo)
    _schreibe(git_repo, "src/text.py", TEXT_ALT.replace("'alt'", "'neu'"))
    _git(git_repo, "commit", "-qam", "feat(stufe1): Gruß")
    monkeypatch.chdir(git_repo)
    assert werkbank.main(["verwerfen", PLAN]) == 1
    assert "1 Stufe(n) schon gebaut" in capsys.readouterr().err
    assert (git_repo / PLAN).is_file() and (git_repo / QUELLE).is_file()
    assert abschluss.gebaute_stufen(git_repo, PLAN) == 1


def test_plan_nennt_verwerfen_auch_fuer_einen_committeten(git_repo):
    _committeter_plan(git_repo)
    with pytest.raises(planer.PlanFalsch, match="auch committet"):
        planer.auftrag_lesen(git_repo, AUFTRAG)


# --- BL-453: vorhandene Tests der Datei einer Stufe schon im Plan --------------------------------------------------

class _Sitzung:
    def __init__(self, url=None):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        return 0.0


@pytest.fixture
def modell(monkeypatch):
    """Die Antworten des Modells der Reihe nach; jede Anfrage steht in anfragen."""
    m = SimpleNamespace(antworten=[], anfragen=[])

    def auftrag(url, modell_name, text, max_tokens=0, denkstufe=""):
        m.anfragen.append(text)
        return SimpleNamespace(text=m.antworten.pop(0), prompt_token=1, ausgabe_token=1, denk_token=0,
                               einlesen_s=0.0, erzeugen_s=0.0)

    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    return m


def _bestand(repo, nennt=True):
    _schreibe(repo, "src/text.py", TEXT_ALT)
    _schreibe(repo, "tests/test_text.py", TEST_ALT)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "stand")
    rumpf = "## Lage\n\n- Der Gruß wird neu." + ("\n- Geänderte Datei: tests/test_text.py, Test test_gruss." if nennt
                                                 else "") + "\n"
    a = {"plan": PLAN, "text": KOPF + rumpf, "rumpf": rumpf, "sprache": planer.PY}
    s = {"nr": 1, "titel": "Gruß", "datei": "src/text.py", "neu": False, "funktionen": ["gruss"]}
    return a, s


def test_ein_vorhandener_test_den_der_auftrag_nennt_passt_plan_an(git_repo, modell, tmp_path):
    a, s = _bestand(git_repo)
    falsch = ANGEPASST.replace("assert text.rest() == 1", "assert text.rest() >= 0")
    modell.antworten = [f"{Z}python\n{falsch}{Z}\n", f"{Z}python\n{ANGEPASST}{Z}\n"]
    angepasst = {}
    code, satz = planer.bestand_pruefen(git_repo, a, "http://x", tmp_path / "notizen", [s], [VORLAGE], s, angepasst)
    assert code == 0 and "tests/test_text.py" in satz, satz
    assert s["bestand"] == ["tests/test_text.py"] and angepasst == {"tests/test_text.py": ANGEPASST}
    assert (git_repo / "plans/team-kaskade-3-text/stufe-1/tests/test_text.py").read_text(encoding="utf-8") == ANGEPASST
    assert len(modell.anfragen) == 2 and "test_gruss" in modell.anfragen[0]
    assert "nur die roten Fälle ändern (test_gruss); geändert sind auch test_rest" in modell.anfragen[1]
    assert (git_repo / "tests/test_text.py").read_text(encoding="utf-8") == TEST_ALT  # das Repo bleibt


def test_eine_fassung_die_vor_der_stufe_rot_ist_gilt_nicht(git_repo, modell, tmp_path):
    a, s = _bestand(git_repo)
    nur_neu = TEST_ALT.replace("== 'alt'", "== 'neu'")
    modell.antworten = [f"{Z}python\n{nur_neu}{Z}\n"] * 3
    code, satz = planer.bestand_pruefen(git_repo, a, "http://x", tmp_path / "notizen", [s], [VORLAGE], s, {})
    assert code == 6 and "nicht angepasst" in satz and "vor der Stufe rot" in satz, satz


def test_ein_vorhandener_test_den_der_auftrag_nicht_nennt_haelt_plan_an(git_repo, modell, tmp_path):
    a, s = _bestand(git_repo, nennt=False)
    code, satz = planer.bestand_pruefen(git_repo, a, "http://x", tmp_path / "notizen", [s], [VORLAGE], s, {})
    assert code == 7 and modell.anfragen == []
    assert "Die Vorlage macht vorhandene Tests rot: tests/test_text.py::test_gruss" in satz, satz
    assert "Geänderte Datei: tests/test_text.py" in satz and f"werkbank.py verwerfen {PLAN}" in satz


def test_der_plan_traegt_den_bestand_und_der_bauauftrag_liest_ihn(git_repo):
    a = {"kopf": {"Plan": "Kaskade 3 — Text", "Typ": "Bau", "Auftrag": "neu", "Vorbild": "keins"}, "rumpf": "R",
         "pfad": AUFTRAG, "sprache": planer.PY}
    s = {"nr": 1, "titel": "Gruß", "datei": "src/text.py", "neu": False, "funktionen": ["gruss"],
         "bestand": ["tests/test_text.py"]}
    _schreibe(git_repo, PLAN, planer.plan_text(a, [s], [VORLAGE], ["naht: text.gruss: neu."]))
    assert "abnahme: tests/test_k3_stufe1.py\nbestand: tests/test_text.py\n" in (git_repo / PLAN).read_text("utf-8")
    auftrag = bauauftrag.lies(git_repo, PLAN, 1)
    assert [(b.ziel, b.quelle) for b in auftrag.bestand] == [
        ("tests/test_text.py", "plans/team-kaskade-3-text/stufe-1/tests/test_text.py")]


# --- BL-453: bau legt die Fassung des Plans hin (ein echter Lauf mit einer Attrappe des Servers) ---------------------

RECHNER = "def add(a, b):\n    return a - b\n\n\ndef mul(a, b):\n    return a * b\n"
ALT = ("from rechner import add, mul\n\n\ndef test_add_alt():\n    assert add(2, 3) == -1\n\n\n"
       "def test_mul():\n    assert mul(2, 3) == 6\n")
ALT_ANGEPASST = ALT.replace("assert add(2, 3) == -1", "assert add(2, 3) in (-1, 5)")
NEU = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
FIX = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n>>>>>>> REPLACE\n"
BAU_PLAN = "plans/plan.md"


def _bau_projekt(repo, mit_bestand):
    _schreibe(repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n')
    _schreibe(repo, "src/rechner.py", RECHNER)
    _schreibe(repo, "tests/test_alt.py", ALT)
    zaun = "aendern: src/rechner.py\nabnahme: tests/test_neu.py\n" + ("bestand: tests/test_alt.py\n" if mit_bestand
                                                                      else "")
    _schreibe(repo, BAU_PLAN, f"# Plan\n\n## Stufe 1 — Addieren\n\nAdd soll addieren.\n\n{Z}bauauftrag\n{zaun}{Z}\n")
    _schreibe(repo, "plans/plan/stufe-1/tests/test_neu.py", NEU)
    if mit_bestand:
        _schreibe(repo, "plans/plan/stufe-1/tests/test_alt.py", ALT_ANGEPASST)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "projekt")


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}), b"data: [DONE]\n\n"]


def _bau(tmp_path, repo, antworten=(FIX,)):
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in antworten]) as a:
        env.update(WERKBANK_URL=a.url, WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand))
        return subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "bau", BAU_PLAN, "1"], cwd=repo,
                              env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")


def test_bau_legt_den_angepassten_test_hin_und_committet_ihn(git_repo, tmp_path):
    _bau_projekt(git_repo, mit_bestand=True)
    r = _bau(tmp_path, git_repo)
    assert r.returncode == 0, r.stderr[-2000:]
    assert set(_git(git_repo, "show", "--name-only", "--format=", "HEAD").split()) == {
        "src/rechner.py", "tests/test_neu.py", "tests/test_alt.py"}
    assert (git_repo / "tests/test_alt.py").read_text(encoding="utf-8") == ALT_ANGEPASST
    assert _git(git_repo, "status", "--short") == ""


def test_bau_legt_den_angepassten_test_auch_im_zweiten_versuch_hin(git_repo, tmp_path):
    """Jeder Versuch beginnt auf dem Stand davor (neu_beginnen): die Fassung des Plans liegt wieder da."""
    _bau_projekt(git_repo, mit_bestand=True)
    falsch = FIX.replace("    return a - b\n=======", "    return a * a\n=======")
    r = _bau(tmp_path, git_repo, antworten=(falsch, FIX))
    assert r.returncode == 0, r.stderr[-2000:]
    assert (git_repo / "tests/test_alt.py").read_text(encoding="utf-8") == ALT_ANGEPASST
    assert "Werkbank-Versuche: 2 von" in _git(git_repo, "log", "-1", "--format=%B")


def test_ohne_bestand_haelt_der_alte_test_den_bau_auf(git_repo, tmp_path):
    """Die Gegenprobe, wie in `Feld K`: ohne die Fassung aus dem Plan ist der alte Test rot."""
    _bau_projekt(git_repo, mit_bestand=False)
    r = _bau(tmp_path, git_repo, antworten=(FIX, FIX, FIX))
    assert r.returncode == 6, r.stderr[-2000:]
    assert "die Tests der geänderten Dateien sind rot" in r.stderr
    assert (git_repo / "tests/test_alt.py").read_text(encoding="utf-8") == ALT and _git(git_repo, "status",
                                                                                         "--short") == ""


# --- BL-453: stand nennt den Weg nach so einem Halt ----------------------------------------------------------------

def test_stand_nennt_nach_einem_roten_bestand_den_weg(git_repo, monkeypatch, capsys):
    _committeter_plan(git_repo)
    _schreibe(git_repo, PLAN, "# Kaskade 3 — Text\n\n## Stufe 1 — Gruß\n\n" + Z + "bauauftrag\naendern: src/text.py\n"
              "abnahme: tests/test_k3_stufe1.py\n" + Z + "\n")
    _schreibe(git_repo, ".ralph-plan", PLAN + "\n")
    _schreibe(git_repo, ".ralph-state", "1\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "docs(plan): Kaskade 3 - Plan und Zeiger")
    notizen = git_repo / "notizen"
    notizen.mkdir()
    grund = ("Versuch 3: Abnahme grün, aber die Tests der geänderten Dateien sind rot (Code 1)\n..F\n"
             "tests/test_text.py:9: AssertionError")
    eintrag = {"zeit": "2026-12-13T19:22:09+01:00", "quelle": f"{PLAN}#stufe-1", "art": "bau", "ergebnis": "fehler",
               "grund": grund, "exit": 6}
    (notizen / "protokoll.jsonl").write_text(json.dumps(eintrag) + "\n", encoding="utf-8")
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(notizen))
    monkeypatch.chdir(git_repo)
    assert stand.bestand_rot(git_repo, PLAN, 1) == ["tests/test_text.py"]
    stand.stand(git_repo)
    aus = capsys.readouterr().out
    assert "Stufe 1: bau scheiterte an vorhandenen Tests (tests/test_text.py)" in aus, aus
    assert "Schritt 2: dem Menschen in einem Satz sagen, welcher vorhandene Test die Stufe aufhält" in aus, aus
    auftrag = git_repo / AUFTRAG
    auftrag.write_text(auftrag.read_text(encoding="utf-8") + "- Geänderte Datei: tests/test_text.py\n",
                       encoding="utf-8")
    _git(git_repo, "commit", "-qam", "docs(plan): Kaskade 3 - Auftrag nennt den Test")
    stand.stand(git_repo)
    aus = capsys.readouterr().out
    assert ("Schritt 2: Der Auftrag nennt die Testdatei; der Plan ist veraltet, die Sequenz noch einmal zu fahren "
            f"endet wieder so, auch nach einem Update. Den Plan verwerfen (werkbank.py verwerfen {PLAN};") in aus, aus


# --- BL-454: das Briefing --------------------------------------------------------------------------------------

def test_das_briefing_sagt_es():
    briefing = WURZEL / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert "Die Sequenz gibst du wörtlich und ganz" in text
    assert "Fragst du nach A, B oder C, gibst du noch keinen Befehl" in text
    assert "werkbank.py verwerfen" in text and "auch committet" in text
