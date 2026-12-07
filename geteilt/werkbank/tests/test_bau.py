import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

import bau
import bauauftrag
import bausteine
from attrappe_server import Attrappe, stueck
from lmsteuerung import FENSTER
from modellwahl import MODELL_TURBO

WURZEL = Path(__file__).resolve().parent.parent
LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
M32 = MODELL_TURBO

REZ = "src/rechner.py"
PLAN = "plans/plan.md"
QUELLE = "plans/plan/stufe-1/tests/test_neu.py"

RECHNER = "def add(a, b):\n    return a - b\n\n\ndef mul(a, b):\n    return a * b\n"
ALT = "from rechner import mul\n\n\ndef test_mul():\n    assert mul(2, 3) == 6\n"
NEU = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
MIT_SKIP = ("import pytest\n" + NEU + "\n\n@pytest.mark.skip(reason='x')\ndef test_s():\n    pass\n")
PYPROJECT ='[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'

FIX = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n>>>>>>> REPLACE\n"


def plan_text(zaun="aendern: src/rechner.py\nabnahme: tests/test_neu.py\n"):
    return f"# Plan\n\n## Stufe 1 — Addieren\n\nAdd soll addieren.\n\n```bauauftrag\n{zaun}```\n"


def _git(wurzel, *args):
    return subprocess.run(["git", "-C", str(wurzel), *args], check=True,
                          capture_output=True).stdout.decode("utf-8", "replace")


def _schreibe(wurzel, name, inhalt):
    p = Path(wurzel) / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(inhalt.encode("utf-8") if isinstance(inhalt, str) else inhalt)


def _commit(wurzel, text="x"):
    _git(wurzel, "add", "-A")
    _git(wurzel, "commit", "-q", "-m", text)


@pytest.fixture
def projekt(git_repo):
    """Kleines Projekt wie hier: src/, tests/, pyproject.toml, ein Plan mit Abnahmequelle."""
    _schreibe(git_repo, "pyproject.toml", PYPROJECT)
    _schreibe(git_repo, REZ, RECHNER)
    _schreibe(git_repo, "tests/test_alt.py", ALT)
    _schreibe(git_repo, PLAN, plan_text())
    _schreibe(git_repo, QUELLE, NEU)
    _commit(git_repo, "projekt")
    return git_repo


def antwort_strom(text, usage=None):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage=usage or {"prompt_tokens": 100, "completion_tokens": 20,
                                   "completion_tokens_details": {"reasoning_tokens": 5}}),
            b"data: [DONE]\n\n"]


class Umg:
    def __init__(self, tmp_path, repo):
        self.repo = repo
        self.zustand = tmp_path / "lms.json"
        self.zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))

    def env(self, url, **extra):
        env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
        env.update(WERKBANK_URL=url, WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(self.zustand))
        env.update(extra)
        return env

    def starte(self, url, *args, cwd=None, **extra):
        return subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), "bau", *map(str, args)],
                              cwd=cwd or self.repo, env=self.env(url, **extra), capture_output=True,
                              text=True, encoding="utf-8", errors="replace")

    def lms(self):
        return json.loads(self.zustand.read_text())

    def zustand_repo(self):
        return bausteine.zustand(self.repo)


@pytest.fixture
def umg(tmp_path, projekt):
    return Umg(tmp_path, projekt)


def eigen(antwort):
    return Attrappe("eigen", stuecke=antwort_strom(antwort))


def _gelesen(repo, name):
    return (Path(repo) / name).read_bytes()


# --- grün -------------------------------------------------------------------------------------

def test_gruen_ein_commit_mit_trailern(umg):
    repo = umg.repo
    vorher = _git(repo, "rev-parse", "HEAD").strip()
    quelle = _gelesen(repo, QUELLE)
    with eigen(FIX) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr
    assert _git(repo, "rev-list", "--count", f"{vorher}..HEAD").strip() == "1"
    assert _git(repo, "log", "-1", "--format=%s").strip() == "feat(stufe1): Addieren"
    trailer = _git(repo, "log", "-1", "--format=%(trailers:only,unfold)")
    assert f"Werkbank-Plan: {PLAN}, Stufe 1" in trailer
    assert f"Werkbank-Modell: {M32}" in trailer
    assert f"Werkbank-Versuche: 1 von {bau.VERSUCHE}" in trailer
    assert re.search(r"Werkbank-Sekunden: \d+\.\d \(laden \d+\.\d, einlesen \d+\.\d, "
                     r"erzeugen \d+\.\d, pruefen \d+\.\d\)", trailer)
    assert "Werkbank-Token: prompt 100, ausgabe 20, denken 5" in trailer
    assert "lokal — nicht in USD" in _git(repo, "log", "-1", "--format=%B")
    geaendert = set(_git(repo, "show", "--name-only", "--format=", "HEAD").split())
    assert geaendert == {REZ, "tests/test_neu.py"}
    assert _gelesen(repo, "tests/test_neu.py") == quelle
    assert b"a + b" in _gelesen(repo, REZ)
    assert bausteine.unsauber(repo) == []
    assert len(umg.lms()["geladen"]) == 1  # K26 (BL-33): bleibt geladen
    assert "[bau] zustand ok" in r.stderr and "[bau] commit gemacht" in r.stderr


def test_anfrage_traegt_modell_denkstufe_grenze_und_auftrag(umg):
    with eigen(FIX) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr
    (anfrage,) = a.anfragen
    k = anfrage["koerper"]
    assert k["model"] == M32 and k["reasoning_effort"] == "medium"
    rest = FENSTER[M32] - bauauftrag.schaetze(k["messages"][0]["content"][0]["text"])
    assert k["max_tokens"] == rest  # K25 (BL-34): der ganze Rest des Fensters
    (teil,) = k["messages"][0]["content"]
    text = teil["text"]
    assert text.startswith(bauauftrag.AUFTRAG.split("{aendern}")[0])
    assert "- Ändern darfst du nur: src/rechner.py\n- Neu anlegen darfst du nur: keine\n" in text
    assert "=== AUFGABE ===\n## Stufe 1 — Addieren\n\nAdd soll addieren.\n\n=== DATEIEN ===\n" in text
    assert text.index("--- tests/test_neu.py (Abnahmetest, nicht ändern) ---") < text.index(
        "--- src/rechner.py (ändern) ---")
    assert "=== AUSGABE DER ABNAHMETESTS ===\n" in text and "assert -1 == 5" in text


def test_hm22_grosser_auftrag_geht_mit_dem_rest_des_fensters_als_max_tokens(umg):
    # knapp unter der Grenze des Turbo; seit K11 Stufe 7 ist der Rest des Fensters dort nie unter 16.384
    g32 = bauauftrag.GRENZE[M32]
    _schreibe(umg.repo, "src/gross.py", "x = 1\n" * ((g32 - 4000) // 2))
    _schreibe(umg.repo, PLAN, plan_text("aendern: src/rechner.py\nlesen: src/gross.py\nabnahme: tests/test_neu.py\n"))
    _commit(umg.repo, "gross")
    with drehbuch(KAPUTT, FIX) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr
    erste, zweite = (a.anfragen[i]["koerper"]["max_tokens"] for i in (0, 1))
    t1, t2 = (bauauftrag.schaetze(_anfrage_text(a, i)) for i in (0, 1))
    assert g32 - 4000 < t1 < t2 <= g32
    assert erste == FENSTER[M32] - t1  # K25 (BL-34): Rest des Fensters
    assert zweite == FENSTER[M32] - t2
    assert zweite <= erste
    assert f"max_tokens={erste}" in r.stderr and f"max_tokens={zweite}" in r.stderr


def test_neue_datei_und_lesen_im_commit(umg):
    repo = umg.repo
    _schreibe(repo, PLAN, plan_text("aendern: src/rechner.py\nneu: src/hilfe.py\nlesen: tests/test_alt.py\n"
                                    "abnahme: tests/test_neu.py\n"))
    _schreibe(repo, QUELLE, "from rechner import add\nfrom hilfe import ZWEI\n\n\n"
                            "def test_add():\n    assert add(ZWEI, 3) == 5\n")
    _commit(repo, "plan")
    antwort = FIX + "datei: src/hilfe.py\n<<<<<<< SEARCH\n=======\nZWEI = 2\n>>>>>>> REPLACE\n"
    with eigen(antwort) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr
    assert set(_git(repo, "show", "--name-only", "--format=", "HEAD").split()) == {
        REZ, "src/hilfe.py", "tests/test_neu.py"}
    assert "--- tests/test_alt.py (nur lesen) ---" in a.anfragen[0]["koerper"]["messages"][0]["content"][0]["text"]


def test_crlf_datei_bleibt_crlf_und_steht_im_commit(umg):
    repo = umg.repo
    _schreibe(repo, REZ, RECHNER.replace("\n", "\r\n"))
    _commit(repo, "crlf")
    with eigen(FIX) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr
    inhalt = _gelesen(repo, REZ)
    assert inhalt == RECHNER.replace("a - b", "a + b").replace("\n", "\r\n").encode()
    assert REZ in _git(repo, "show", "--name-only", "--format=", "HEAD")


def test_testdatei_im_lauf_bleibt_aus_dem_commit_und_wird_genannt(umg):
    repo = umg.repo
    # K30: Die Abnahme läuft in der Wegwerf-Kopie; über den absoluten Pfad landet verirrt.txt wie vorher im Baum.
    ort = (repo / "verirrt.txt").as_posix()
    _schreibe(repo, QUELLE, "from rechner import add\n\n\ndef test_add():\n"
                            f"    open({ort!r}, 'w').write('x')\n    assert add(2, 3) == 5\n")
    _commit(repo, "quelle")
    with eigen(FIX) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr
    assert "verirrt.txt" not in _git(repo, "show", "--name-only", "--format=", "HEAD")
    assert "verirrt.txt" in r.stderr


# --- Exit 6: Baum und Index wie vorher ----------------------------------------------------------

def _hook_lehnt_ab(repo):
    hook = repo / ".git" / "hooks" / "pre-commit"
    hook.write_bytes(b"#!/bin/sh\necho abgelehnt >&2\nexit 1\n")
    hook.chmod(0o755)


KAPUTT = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a * b\n>>>>>>> REPLACE\n"
SMOKE_ROT = ("datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n"
             ">>>>>>> REPLACE\ndatei: src/rechner.py\n<<<<<<< SEARCH\n    return a * b\n=======\n"
             "    return a + b\n>>>>>>> REPLACE\n")

FAELLE = {
    "format_kaputt": ("Ich weiß es nicht.", None),
    "search_passt_nicht": ("datei: src/rechner.py\n<<<<<<< SEARCH\n    return a // b\n=======\n"
                           "    return 1\n>>>>>>> REPLACE\n", None),
    "abnahme_bleibt_rot": (KAPUTT, None),
    "smoke_danach_rot": (SMOKE_ROT, "rechner_test"),
    "test_uebersprungen": (FIX, "skip"),
    "hook_lehnt_ab": (FIX, "hook"),
}


@pytest.mark.parametrize("fall", sorted(FAELLE))
def test_exit_6_setzt_alles_zurueck(umg, fall):
    antwort, besonders = FAELLE[fall]
    repo = umg.repo
    if besonders == "skip":
        _schreibe(repo, QUELLE, MIT_SKIP)
        _commit(repo, "skip")
    if besonders == "hook":
        _hook_lehnt_ab(repo)
    if besonders == "rechner_test":
        # K7: der rote Test liegt auch in tests/test_rechner.py — den prüft bau ab K7 Stufe 2 je Versuch
        _schreibe(repo, "tests/test_rechner.py", ALT)
        _commit(repo, "rechner-test")
    vorher = umg.zustand_repo()
    rechner = _gelesen(repo, REZ)
    with eigen(antwort) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr
    assert r.stderr.strip()
    assert umg.zustand_repo() == vorher and vorher[1] == []
    assert _git(repo, "diff", "--cached", "--name-only") == ""
    assert _gelesen(repo, REZ) == rechner
    assert not (repo / "tests" / "test_neu.py").exists()
    assert len(a.anfragen) == (1 if fall == "hook_lehnt_ab" else 3)
    assert len(umg.lms()["geladen"]) == 1  # K26 (BL-33): nach Exit 6 bleibt es geladen


def test_exit_6_raeumt_auch_verirrte_dateien_weg(umg):
    # HM-21: weggeräumt heißt jetzt abgelegt (Details: test_hm21_fremde_unversionierte.py). K30: Die Abnahme läuft
    # in der Wegwerf-Kopie; über den absoluten Pfad landet verirrt.txt wie vorher im Baum.
    repo = umg.repo
    ort = (repo / "verirrt.txt").as_posix()
    _schreibe(repo, QUELLE, "from rechner import add\n\n\ndef test_add():\n"
                            f"    open({ort!r}, 'w').write('x')\n    assert add(2, 3) == 5\n")
    _commit(repo, "quelle")
    vorher = umg.zustand_repo()
    with eigen(KAPUTT) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr
    assert umg.zustand_repo() == vorher
    assert not (repo / "verirrt.txt").exists()


def test_exit_6_bei_unbrauchbarer_antwort(umg):
    vorher = umg.zustand_repo()
    with Attrappe("length") as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr
    assert "unbrauchbar" in r.stderr
    assert umg.zustand_repo() == vorher


# --- Exit 4 -------------------------------------------------------------------------------------

def test_exit_4_wenn_lm_studio_nicht_erreichbar(umg):
    with Attrappe() as a:
        url = a.url
    vorher = umg.zustand_repo()
    r = umg.starte(url, PLAN, 1)
    assert r.returncode == 4, r.stderr
    assert umg.zustand_repo() == vorher


def test_exit_4_bei_zu_kleinem_fenster(umg):
    umg.zustand.write_text(json.dumps({"server": True, "geladen": [M32], "aufrufe": [],
                                       "fenster": {M32: 4096}}))
    vorher = umg.zustand_repo()
    with eigen(FIX) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 4 and "Fenster" in r.stderr
    assert a.anfragen == []
    assert umg.zustand_repo() == vorher


# --- Exit 3: vor dem Modell -----------------------------------------------------------------------

def _unsauber(repo):
    _schreibe(repo, "wilde.txt", "x")


def _quelle_geaendert(repo):
    _schreibe(repo, QUELLE, NEU + "# geaendert\n")


def _quelle_unversioniert(repo):
    _git(repo, "rm", "-q", "--cached", QUELLE)


def _ziel_existiert(repo):
    _schreibe(repo, "tests/test_neu.py", NEU)
    _commit(repo, "ziel")


def _neu_existiert(repo):
    _schreibe(repo, PLAN, plan_text("aendern: src/rechner.py\nneu: src/hilfe.py\nabnahme: tests/test_neu.py\n"))
    _schreibe(repo, "src/hilfe.py", "ZWEI = 2\n")
    _commit(repo, "hilfe")


def _bestand_rot(repo):
    _schreibe(repo, "tests/test_kaputt.py", "def test_kaputt():\n    assert False\n")
    _commit(repo, "kaputt")


def _abnahme_gruen(repo):
    _schreibe(repo, QUELLE, "def test_immer():\n    assert True\n")
    _commit(repo, "gruen")


def _zu_gross(repo):
    # rund 61.000 geschätzte Token: für das Turbo und das 64K-Modell zu groß (BL-20)
    _schreibe(repo, "src/gross.py", "x = 1\n" * 30000)
    _schreibe(repo, PLAN, plan_text("aendern: src/rechner.py\nlesen: src/gross.py\nabnahme: tests/test_neu.py\n"))
    _commit(repo, "gross")


def _aendern_unversioniert(repo):
    _schreibe(repo, PLAN, plan_text("aendern: src/gibt_es_nicht.py\nabnahme: tests/test_neu.py\n"))
    _commit(repo, "fehlt")


def _neu_ignoriert(repo):
    _schreibe(repo, ".gitignore", "__pycache__/\nbuild/\n")
    _schreibe(repo, PLAN, plan_text("aendern: src/rechner.py\nneu: build/x.py\nabnahme: tests/test_neu.py\n"))
    _commit(repo, "ignoriert")


def _ziel_ignoriert(repo):
    _schreibe(repo, ".gitignore", "__pycache__/\ntests/test_neu.py\n")
    _commit(repo, "ziel ignoriert")


def _gpgsign(repo):
    # Ab K6 Stufe 3 probiert bau das Signieren (BL-6): ein fehlendes Programm, nicht das gpg der Maschine.
    _git(repo, "config", "commit.gpgsign", "true")
    _git(repo, "config", "gpg.program", str(Path(repo).parent / "gibt-es-nicht-gpg.exe"))


ABLEHNUNGEN = {
    "neu_ignoriert": _neu_ignoriert,
    "abnahmeziel_ignoriert": _ziel_ignoriert,
    "gpgsign": _gpgsign,
    "baum_unsauber": _unsauber,
    "abnahmequelle_geaendert": _quelle_geaendert,
    "abnahmequelle_unversioniert": _quelle_unversioniert,
    "ziel_existiert": _ziel_existiert,
    "datei_aus_neu_existiert": _neu_existiert,
    "bestand_rot": _bestand_rot,
    "abnahme_ohne_aenderung_gruen": _abnahme_gruen,
    "auftrag_ueber_der_grenze": _zu_gross,
    "aendern_fehlt": _aendern_unversioniert,
}


GRUND = {"neu_ignoriert": ".gitignore", "abnahmeziel_ignoriert": ".gitignore", "gpgsign": "gpgsign",
         "bestand_rot": "Bestand rot", "abnahme_ohne_aenderung_gruen": "Abnahmetests ohne",
         "auftrag_ueber_der_grenze": "Auftrag zu gro", "baum_unsauber": "wilde.txt"}


@pytest.mark.parametrize("fall", sorted(ABLEHNUNGEN))
@pytest.mark.parametrize("trocken", [False, True])
def test_exit_3_ohne_anfrage_und_ohne_aenderung(umg, fall, trocken):
    ABLEHNUNGEN[fall](umg.repo)
    vorher = umg.zustand_repo()
    args = [PLAN, 1] + (["--trocken"] if trocken else [])
    with eigen(FIX) as a:
        r = umg.starte(a.url, *args)
    assert r.returncode == 3, r.stderr
    assert GRUND.get(fall, "") in r.stderr
    assert a.anfragen == []
    assert umg.zustand_repo() == vorher
    assert _git(umg.repo, "diff", "--cached", "--name-only") == (
        "" if fall != "abnahmequelle_unversioniert" else f"{QUELLE}\n")
    assert not (umg.repo / "tests" / "test_neu.py").exists() or fall == "ziel_existiert"
    assert umg.lms()["aufrufe"] == []


def test_exit_3_ohne_commit_kennung_vor_dem_modell(umg, tmp_path):
    _git(umg.repo, "config", "--unset", "user.name")
    _git(umg.repo, "config", "--unset", "user.email")
    _git(umg.repo, "config", "user.useConfigOnly", "true")
    leer = tmp_path / "leer.gitconfig"
    leer.write_text("")
    vorher = umg.zustand_repo()
    with eigen(FIX) as a:
        r = umg.starte(a.url, PLAN, 1, GIT_CONFIG_GLOBAL=str(leer), GIT_CONFIG_NOSYSTEM="1")
    assert r.returncode == 3, r.stderr
    assert "Kennung" in r.stderr
    assert a.anfragen == []
    assert umg.zustand_repo() == vorher


def test_commit_hat_eine_frist(projekt, monkeypatch):
    hook = projekt / ".git" / "hooks" / "pre-commit"
    hook.write_text("#!/bin/sh\nsleep 30\n")
    hook.chmod(0o755)
    _schreibe(projekt, "neu.txt", "x")
    monkeypatch.setattr(bausteine, "FRIST_GIT_S", 1)
    with pytest.raises(bausteine.BausteinFehler, match="keine Antwort"):
        bausteine.committe(projekt, ["neu.txt"], "x")
    assert _git(projekt, "diff", "--cached", "--name-only") == ""


# --- Exit 2 ---------------------------------------------------------------------------------------

AUFRUF_FALSCH = {
    "plan_fehlt": lambda repo: ("plans/gibt-es-nicht.md", 1),
    "stufe_fehlt": lambda repo: (PLAN, 7),
    "zaun_kaputt": lambda repo: (_schreibe(repo, PLAN, plan_text("quatsch: x\n")) or _commit(repo, "z") or PLAN, 1),
    "verbotener_pfad": lambda repo: (
        _schreibe(repo, PLAN, plan_text("aendern: team/lib.sh\nabnahme: tests/test_neu.py\n"))
        or _commit(repo, "v") or PLAN, 1),
}


@pytest.mark.parametrize("fall", sorted(AUFRUF_FALSCH))
def test_exit_2_auch_im_schmutzigen_baum_ohne_aenderung(umg, fall):
    plan, stufe = AUFRUF_FALSCH[fall](umg.repo)
    _schreibe(umg.repo, "wilde.txt", "x")
    vorher = umg.zustand_repo()
    with eigen(FIX) as a:
        r = umg.starte(a.url, plan, stufe)
    assert r.returncode == 2, r.stderr
    assert a.anfragen == [] and umg.zustand_repo() == vorher


def test_exit_2_arbeitsordner_unterhalb_der_wurzel(umg):
    vorher = umg.zustand_repo()
    with eigen(FIX) as a:
        r = umg.starte(a.url, "../plans/plan.md", 1, cwd=umg.repo / "src")
    assert r.returncode == 2, r.stderr
    assert a.anfragen == [] and umg.zustand_repo() == vorher


def test_exit_2_arbeitsordner_ohne_git(tmp_path):
    ordner = tmp_path / "ohne-git"
    ordner.mkdir()
    umg = Umg(tmp_path, ordner)
    r = umg.starte("http://127.0.0.1:9", PLAN, 1)
    assert r.returncode == 2, r.stderr


def test_exit_2_aus_der_projektwurzel_aendert_das_projekt_nicht(tmp_path):
    vorher = bausteine.zustand(WURZEL)
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    r = subprocess.run([sys.executable, "werkbank.py", "bau", "plans/gibt-es-nicht.md", "1"],
                       cwd=WURZEL, env=env, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    assert r.returncode == 2 and r.stderr.strip()
    assert bausteine.zustand(WURZEL) == vorher


def test_stufe_keine_zahl_ist_exit_2(umg):
    r = umg.starte("http://127.0.0.1:9", PLAN, "x")
    assert r.returncode == 2


# --- --trocken -------------------------------------------------------------------------------------

def test_trocken_zeigt_schaetzung_und_auftrag_ohne_anfrage(umg):
    vorher = umg.zustand_repo()
    with eigen(FIX) as a:
        r = umg.starte(a.url, PLAN, 1, "--trocken")
    assert r.returncode == 0, r.stderr
    kopf, leer, auftrag = r.stdout.split("\n", 2)
    m = re.fullmatch(rf"Auftrag: (\d+) Byte, geschätzt (\d+) Token, Grenze {bauauftrag.GRENZE[M32]} — passt", kopf)
    assert m, kopf
    assert leer == ""
    assert int(m.group(1)) == len(auftrag.encode("utf-8"))
    assert int(m.group(2)) == bauauftrag.schaetze(auftrag)
    assert auftrag.startswith("Du setzt einen Bauschritt") and "--- src/rechner.py (ändern) ---" in auftrag
    assert a.anfragen == [] and umg.zustand_repo() == vorher
    assert not (umg.repo / "tests" / "test_neu.py").exists()
    assert umg.lms()["aufrufe"] == []


def test_trocken_ueber_der_grenze_sagt_zu_gross(umg):
    _zu_gross(umg.repo)
    r = umg.starte("http://127.0.0.1:9", PLAN, 1, "--trocken")
    assert r.returncode == 3, r.stderr
    assert re.match(r"Auftrag: \d+ Byte, geschätzt \d+ Token, Grenze \d+ — zu groß\n", r.stdout)


# --- Strg+C, in-process ----------------------------------------------------------------------------

@pytest.fixture
def inproc(umg, monkeypatch):
    monkeypatch.chdir(umg.repo)
    monkeypatch.setenv("WERKBANK_LMS", str(LMS))
    monkeypatch.setenv("ATTRAPPE_LMS_ZUSTAND", str(umg.zustand))
    return umg


def _unterbrich(*_a, **_k):
    raise KeyboardInterrupt


@pytest.mark.parametrize("stelle", ["anfrage", "pruefung_des_versuchs", "committe"])
def test_strg_c_vor_dem_commit_setzt_zurueck(inproc, monkeypatch, stelle):
    umg = inproc
    vorher = umg.zustand_repo()
    rechner = _gelesen(umg.repo, REZ)
    if stelle == "anfrage":
        monkeypatch.setattr(bau.lmrest, "auftrag", _unterbrich)
    elif stelle == "committe":
        monkeypatch.setattr(bau.bausteine, "committe", _unterbrich)
    else:
        # K7: Der dritte Testlauf ist die Abnahme nach der Änderung (davor Bestand und Abnahme rot), in
        # jeder Fassung von bau; den Smoke-Test im Versuch gibt es ab K7 Stufe 2 nicht mehr.
        echt = bausteine.pruefe
        zaehler = []

        def pruefe(*a, **k):
            zaehler.append(1)
            if len(zaehler) > 2:
                raise KeyboardInterrupt
            return echt(*a, **k)
        monkeypatch.setattr(bau.bausteine, "pruefe", pruefe)
    with eigen(FIX) as a:
        monkeypatch.setenv("WERKBANK_URL", a.url)
        code = bau.baue_stufe(PLAN, 1)
    assert code == 130
    assert umg.zustand_repo() == vorher
    assert _git(umg.repo, "diff", "--cached", "--name-only") == ""
    assert _gelesen(umg.repo, REZ) == rechner
    assert umg.lms()["geladen"] == []
    assert "load" in [x[0] for x in umg.lms()["aufrufe"]] and "unload" in [x[0] for x in umg.lms()["aufrufe"]]


def test_strg_c_nach_dem_commit_setzt_nichts_zurueck(inproc, monkeypatch):
    umg = inproc
    vorher = umg.zustand_repo()
    echt = bausteine.committe

    def committe(*a, **k):
        hash_ = echt(*a, **k)
        monkeypatch.setattr(bau.bausteine, "unsauber", _unterbrich)
        return hash_
    monkeypatch.setattr(bau.bausteine, "committe", committe)
    with eigen(FIX) as a:
        monkeypatch.setenv("WERKBANK_URL", a.url)
        code = bau.baue_stufe(PLAN, 1)
    assert code == 130
    assert _git(umg.repo, "rev-parse", "HEAD").strip() != vorher[0]
    assert b"a + b" in _gelesen(umg.repo, REZ)
    assert (umg.repo / "tests" / "test_neu.py").is_file()
    assert umg.lms()["geladen"] == []


# --- Hilfe -----------------------------------------------------------------------------------------

def test_hilfe_nennt_beide_formen_ziel_und_exit_6():
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    r = subprocess.run([sys.executable, "werkbank.py", "--hilfe"], cwd=WURZEL, env=env,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0
    assert "bau <plan> <stufe>" in r.stdout and "bau <plan> <stufe> --trocken" in r.stdout
    assert "Git-Repo des aktuellen Ordners" in r.stdout and "Exit 6" in r.stdout


# --- Protokoll (Stufe 6) ----------------------------------------------------------------------------

import protokoll  # noqa: E402

FIXTURE = Path(__file__).resolve().parent / "daten"


def _zeilen(tmp_path):
    return protokoll.lies(tmp_path / "protokoll-notizen")


def test_gruen_eine_zeile_ok_mit_versuch_commit_quelle_und_token(umg, tmp_path):
    repo = umg.repo
    with eigen(FIX) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr
    (z,) = _zeilen(tmp_path)
    assert z["art"] == "bau" and z["ergebnis"] == "ok" and z["exit"] == 0 and z["grund"] is None
    assert z["versuch"] == 1 and z["modell"] == M32 and z["quelle"] == f"{PLAN}#stufe-1"
    assert z["commit"] == _git(repo, "rev-parse", "HEAD").strip()
    trailer = _git(repo, "log", "-1", "--format=%(trailers:only,unfold)")
    assert (f"Werkbank-Token: prompt {z['prompt_token']}, ausgabe {z['ausgabe_token']}, "
            f"denken {z['denk_token']}") in trailer
    assert (z["prompt_token"], z["ausgabe_token"], z["denk_token"]) == (100, 20, 5)
    assert z["laden_s"] is not None and z["sekunden"] > 0
    assert "[bau] protokoll ergebnis=ok exit=0 versuch=1" in r.stderr
    assert bausteine.unsauber(repo) == []


def test_gescheitert_eine_zeile_fehler_exit_6_ohne_commit(umg, tmp_path):
    with eigen("kein Block") as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr
    zeilen = _zeilen(tmp_path)
    assert [(z["ergebnis"], z["exit"], z["versuch"], z["commit"]) for z in zeilen] == [
        ("fehler", 6, n, None) for n in (1, 2, 3)]
    assert all(z["grund"].startswith(f"Versuch {n}:") for n, z in enumerate(zeilen, 1))
    assert "Bericht:" in zeilen[-1]["grund"]


def test_exit_3_eine_zeile_abgelehnt_ohne_versuch(umg, tmp_path):
    _schreibe(umg.repo, "stoerer.txt", "x")
    r = umg.starte("http://127.0.0.1:9", PLAN, 1)
    assert r.returncode == 3, r.stderr
    (z,) = _zeilen(tmp_path)
    assert (z["ergebnis"], z["exit"], z["versuch"], z["commit"]) == ("abgelehnt", 3, None, None)
    assert "Baum nicht sauber" in z["grund"]


def test_exit_4_eine_zeile_fehler_ohne_versuch(umg, tmp_path):
    r = umg.starte("http://127.0.0.1:9", PLAN, 1)
    assert r.returncode == 4, r.stderr
    (z,) = _zeilen(tmp_path)
    assert (z["ergebnis"], z["exit"], z["versuch"], z["commit"]) == ("fehler", 4, None, None)


def test_exit_2_und_trocken_schreiben_keine_zeile(umg, tmp_path):
    assert umg.starte("http://127.0.0.1:9", "plans/gibt-es-nicht.md", 1).returncode == 2
    assert umg.starte("http://127.0.0.1:9", PLAN, 1, "--trocken").returncode == 0
    _schreibe(umg.repo, "stoerer.txt", "x")
    assert umg.starte("http://127.0.0.1:9", PLAN, 1, "--trocken").returncode == 3
    assert _zeilen(tmp_path) == []
    assert not (tmp_path / "protokoll-notizen" / protokoll.DATEINAME).exists()


def test_strg_c_eine_zeile_fehler_exit_130(inproc, monkeypatch, tmp_path):
    monkeypatch.setattr(bau.lmrest, "auftrag", _unterbrich)
    with eigen(FIX) as a:
        monkeypatch.setenv("WERKBANK_URL", a.url)
        assert bau.baue_stufe(PLAN, 1) == 130
    (z,) = _zeilen(tmp_path)
    assert (z["ergebnis"], z["exit"], z["versuch"], z["commit"]) == ("fehler", 130, 1, None)


def test_echte_bau_zeile_gleicht_der_testdatei(umg, tmp_path):
    with eigen(FIX) as a:
        assert umg.starte(a.url, PLAN, 1).returncode == 0
    (echt,) = _zeilen(tmp_path)
    datei = {z["art"]: z for z in protokoll.lies(FIXTURE)}["bau"]
    assert list(datei) == list(echt) == list(protokoll.FELDER)
    for feld in protokoll.FELDER:
        if feld in ("zeit", "commit", "quelle", "modell"):
            assert type(datei[feld]) is str and type(echt[feld]) is str, feld
        elif feld in ("sekunden", "laden_s", "einlesen_s", "erzeugen_s"):
            assert isinstance(datei[feld], float) and isinstance(echt[feld], float), feld
        else:
            assert type(datei[feld]) is type(echt[feld]), feld
    assert len(datei["commit"]) == len(echt["commit"]) == 40
    for feld in ("art", "modell", "ergebnis", "exit", "versuch"):
        assert datei[feld] == echt[feld], feld


# --- Wiederholung und Übergabe-Bericht (Stufe 7) ----------------------------------------------------

def drehbuch(*antworten):
    """Eine Antwort je Anfrage; ist das Drehbuch zu Ende, antwortet die Attrappe mit HTTP 500."""
    return Attrappe("drehbuch", drehbuch=[antwort_strom(t) for t in antworten])


def _anfrage_text(a, n):
    return a.anfragen[n]["koerper"]["messages"][0]["content"][0]["text"]


def _berichte(tmp_path):
    return sorted((tmp_path / "protokoll-notizen" / "bau").glob("*.md"))


def test_format_kaputt_dann_rot_dann_gruen_ist_ein_commit_nach_drei_versuchen(umg, tmp_path):
    repo = umg.repo
    vorher = _git(repo, "rev-parse", "HEAD").strip()
    with drehbuch("Ich weiß es nicht.", KAPUTT, FIX) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr
    assert len(a.anfragen) == 3
    assert _git(repo, "rev-list", "--count", f"{vorher}..HEAD").strip() == "1"
    trailer = _git(repo, "log", "-1", "--format=%(trailers:only,unfold)")
    assert f"Werkbank-Versuche: 3 von {bau.VERSUCHE}" in trailer
    zeilen = _zeilen(tmp_path)
    assert [z["versuch"] for z in zeilen] == [1, 2, 3]
    assert [z["commit"] is None for z in zeilen] == [True, True, False]
    assert [(z["ergebnis"], z["exit"]) for z in zeilen] == [("fehler", 6), ("fehler", 6), ("ok", 0)]
    assert zeilen[2]["commit"] == _git(repo, "rev-parse", "HEAD").strip()
    assert [z["laden_s"] is not None for z in zeilen] == [True, False, False]
    summe = tuple(sum(z[f] for z in zeilen) for f in ("prompt_token", "ausgabe_token", "denk_token"))
    assert summe == (300, 60, 15)
    assert f"Werkbank-Token: prompt {summe[0]}, ausgabe {summe[1]}, denken {summe[2]}" in trailer
    # Der zweite Auftrag trägt die erste Antwort und ihren Grund wörtlich, der dritte die zweite.
    zwei = _anfrage_text(a, 1)
    assert zwei.startswith(_anfrage_text(a, 0))
    assert "=== DEIN VORIGER VERSUCH ===\nIch weiß es nicht.\n" in zwei
    assert "=== WAS DARAUS WURDE ===\nVersuch 1: " in zwei and zeilen[0]["grund"] in zwei
    drei = _anfrage_text(a, 2)
    assert drei.startswith(_anfrage_text(a, 0)) and "Ich weiß es nicht." not in drei
    assert KAPUTT.strip() in drei and "Abnahme bleibt rot" in drei
    # Jeder Versuch begann auf dem Stand nach Schritt 4: Der dritte findet seinen SEARCH-Teil,
    # obwohl der zweite die Zeile schon geändert hatte.
    assert b"a + b" in _gelesen(repo, REZ) and b"a * b\n\n\ndef mul" not in _gelesen(repo, REZ)
    assert _berichte(tmp_path) == []


def test_drei_fehlschlaege_exit_6_mit_bericht_und_sauberem_baum(umg, tmp_path):
    vorher = umg.zustand_repo()
    with drehbuch(KAPUTT, "Kein Block.", KAPUTT) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr
    assert len(a.anfragen) == 3
    assert umg.zustand_repo() == vorher and _git(umg.repo, "diff", "--cached", "--name-only") == ""
    (bericht,) = _berichte(tmp_path)
    assert re.fullmatch(r"plan-stufe-1-\d{8}-\d{6}\.md", bericht.name)
    text = bericht.read_text(encoding="utf-8")
    for n in (1, 2, 3):
        assert f"## Versuch {n}\n" in text
    assert text.count("-    return a - b\n+    return a * b\n") == 2
    assert "Kein Block." in text and "(nichts angewendet)" in text
    assert "Abnahme bleibt rot" in text and "assert" in text
    assert "--trocken" in text and "von hand bauen" in text.lower()
    assert "Denkstufe: medium" in text and re.search(r"max_tokens: \d+ \(Versuch 1\)", text)
    assert f"Commit, auf den der Baum zurückgesetzt ist: {vorher[0]}" in text
    assert re.search(r"Auftragsgröße: geschätzt \d+ Token \(\d+ Byte\), gemessen 100 Token", text)
    # der erste Auftrag steht wörtlich am Ende, in einem Zaun, der länger ist als seine längste
    erster = _anfrage_text(a, 0)
    assert text.endswith("\n````text\n" + erster + "````\n")
    assert f"Bericht: {bericht}" in r.stderr
    letzte = _zeilen(tmp_path)[-1]
    assert letzte["exit"] == 6 and f"Bericht: {bericht}" in letzte["grund"]


def test_hm24_bericht_nennt_das_gesendete_max_tokens_des_ersten_versuchs(umg, tmp_path):
    _schreibe(umg.repo, "src/gross.py", "x = 1\n" * 10000)
    _schreibe(umg.repo, PLAN, plan_text("aendern: src/rechner.py\nlesen: src/gross.py\nabnahme: tests/test_neu.py\n"))
    _commit(umg.repo, "gross")
    with drehbuch(KAPUTT, KAPUTT, KAPUTT) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr
    gesendet = a.anfragen[0]["koerper"]["max_tokens"]
    # seit K11 Stufe 7 in beiden Modellen 16.384; der Bericht nennt trotzdem das Gesendete
    assert gesendet == bauauftrag.max_tokens(_anfrage_text(a, 0), a.anfragen[0]["koerper"]["model"])
    (bericht,) = _berichte(tmp_path)
    assert f"\n- max_tokens: {gesendet} (Versuch 1)\n" in bericht.read_text(encoding="utf-8")


def test_abgelehnter_commit_ist_exit_6_mit_bericht_der_den_gruenen_diff_enthaelt(umg, tmp_path):
    _hook_lehnt_ab(umg.repo)
    vorher = umg.zustand_repo()
    with drehbuch(FIX) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr
    assert len(a.anfragen) == 1
    assert umg.zustand_repo() == vorher
    (bericht,) = _berichte(tmp_path)
    text = bericht.read_text(encoding="utf-8")
    assert "-    return a - b\n+    return a + b\n" in text and "Commit abgelehnt" in text
    assert _zeilen(tmp_path)[-1]["exit"] == 6


def test_wiederholung_ueber_der_grenze_endet_ohne_weitere_anfrage(umg, tmp_path):
    repo = umg.repo
    _schreibe(repo, "src/gross.py", "x = 1\n" * 10000)
    _schreibe(repo, PLAN, plan_text("aendern: src/rechner.py\nlesen: src/gross.py\n"
                                    "abnahme: tests/test_neu.py\n"))
    _commit(repo, "gross")
    vorher = umg.zustand_repo()
    # rund 40.000 Token Antwort: die Wiederholung passt auch nicht ins 64K-Modell (BL-20)
    with drehbuch("Ich weiß es nicht. " * 6000, FIX) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr
    assert len(a.anfragen) == 1
    assert umg.zustand_repo() == vorher
    (bericht,) = _berichte(tmp_path)
    assert "Wiederholung zu groß" in bericht.read_text(encoding="utf-8")
    assert "Wiederholung zu gro" in r.stderr
    (z,) = _zeilen(tmp_path)
    assert (z["versuch"], z["exit"]) == (1, 6)


def test_strg_c_im_zweiten_versuch_eine_zeile_je_versuch(inproc, monkeypatch, tmp_path):
    umg = inproc
    vorher = umg.zustand_repo()
    echt = bau.lmrest.auftrag
    zaehler = []

    def auftrag(*a, **k):
        zaehler.append(1)
        if len(zaehler) == 2:
            raise KeyboardInterrupt
        return echt(*a, **k)
    monkeypatch.setattr(bau.lmrest, "auftrag", auftrag)
    with drehbuch(KAPUTT, FIX) as a:
        monkeypatch.setenv("WERKBANK_URL", a.url)
        assert bau.baue_stufe(PLAN, 1) == 130
    assert umg.zustand_repo() == vorher
    assert [(z["versuch"], z["exit"], z["ergebnis"]) for z in _zeilen(tmp_path)] == [
        (1, 6, "fehler"), (2, 130, "fehler")]
    assert _berichte(tmp_path) == []


@pytest.mark.parametrize("rot_code, rot_n, nach_n, gescheitert", [
    (2, 3, 1, True),
    (2, 3, 3, False),
    (2, 1, 4, False),
    (1, 3, 1, True),
])
def test_sammelzaehler_gilt_bei_rot_code_1_und_2(monkeypatch, rot_code, rot_n, nach_n, gescheitert):
    """HM-14: Der Zähler schützt auch gegen Hooks, die nach einem Sammelfehler Tests verschlucken."""
    from types import SimpleNamespace
    ergebnis = SimpleNamespace(text="", ausgabe_token=1, stopgrund="stop")
    monkeypatch.setattr(bau.lmrest, "auftrag", lambda *a, **k: ergebnis)
    monkeypatch.setattr(bau.aenderung, "lies", lambda t: [])
    monkeypatch.setattr(bau.aenderung, "wende_an", lambda *a: None)
    monkeypatch.setattr(bau.bausteine, "abnahme", lambda w, z, *_, **__: {
        "code": 0, "ausgabe": "", "gesammelt": nach_n, "bestanden": nach_n, "gescheitert": 0,
        "fehler": 0, "uebersprungen": 0})
    monkeypatch.setattr(bau.bausteine, "smoke_test", lambda w: (0, "", 0.0))
    lauf = SimpleNamespace(wurzel=".", aendern=[], neu=[], ziele=[], diff=lambda: "", modell=M32, modelle=[M32])
    rot = {"code": rot_code, "gesammelt": rot_n}
    if gescheitert:
        with pytest.raises(bau._Gescheitert, match="sammelt"):
            bau._versuch(lauf, bau._Versuch(1, None), "t", rot, "u")
    else:
        try:
            bau._versuch(lauf, bau._Versuch(1, None), "t", rot, "u")
        except bau._Gescheitert as f:
            assert "sammelt" not in str(f)
        except Exception:
            pass  # Commit-Schritt ohne Repo: hier zählt nur, dass der Zähler nicht anschlägt
