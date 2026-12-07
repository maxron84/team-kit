"""Schalter WERKBANK_OPENROUTER (Owner 2026-11-20, BL-13: Zusatz für eine Maschine ohne GPU, nicht Ersatz): gesetzt
(nicht leer, nicht 0) fragen plan, bau, der Testschreiber, harry, marv, axel und der Consultant OpenRouter statt
LM Studio; ohne ihn bleibt alles wie bisher. openrouter.sitzung öffnet dann eine Sitzung von OpenRouter (Fehler als
LmStudioFehler mit „OpenRouter: “), openrouter.auftrag schickt an OpenRouter mit Modell aus werkbank.toml, Schlüssel
und nur Anbietern ohne Speichern und Training, das Protokoll nennt openrouter/<Modell>, bau nimmt den entfernten Weg,
der Consultant lauf_entfernt. Attrappen für Sitzung, Konto und Anfrage, kein Netz."""
import inspect
import subprocess
from types import SimpleNamespace

import pytest

import abnahmetest
import axel
import bau
import consultant
import lmrest
import lmsteuerung
import openrouter
import planer
import protokoll
import sweep
import werkbank
from modellwahl import MODELL_GROSS

TOML = '[openrouter]\nmodell = "qwen/probe"\n'


@pytest.fixture
def schalter(monkeypatch, tmp_path):
    """Schalter an, Schlüssel gesetzt, werkbank.toml mit Modell im aktuellen Ordner."""
    (tmp_path / "werkbank.toml").write_text(TOML, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("WERKBANK_OPENROUTER", "1")
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-probe")


def _anfragen(monkeypatch):
    gesehen = []

    def auftrag(*args, **werte):
        gesehen.append((args, werte))
        return SimpleNamespace(text="ok")

    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    return gesehen


@pytest.mark.parametrize("wert, an", [(None, False), ("", False), ("0", False), (" 0 ", False), ("1", True),
                                      ("ja", True)])
def test_an(wert, an):
    assert openrouter.an({} if wert is None else {"WERKBANK_OPENROUTER": wert}) is an


def test_ohne_schalter_wie_bisher(monkeypatch):
    sitzungen = []
    monkeypatch.setattr(lmsteuerung, "Sitzung", lambda url=None: sitzungen.append(url) or "lokal")
    gesehen = _anfragen(monkeypatch)
    assert openrouter.sitzung("http://lokal") == "lokal" and sitzungen == ["http://lokal"]
    openrouter.auftrag("http://lokal", "lokal/m", "text", max_tokens=5, denkstufe="medium")
    assert gesehen == [(("http://lokal", "lokal/m", "text"), {"max_tokens": 5, "denkstufe": "medium"})]
    assert openrouter.name("lokal/m") == "lokal/m"


def test_mit_schalter_sitzung_von_openrouter(schalter, monkeypatch, tmp_path):
    monkeypatch.setattr(lmsteuerung, "Sitzung", lambda *a, **k: pytest.fail("LM Studio benutzt"))
    monkeypatch.setattr(openrouter, "konto", lambda schluessel, holen=None: (20.0, 9.0, 11.0))
    monkeypatch.setattr(openrouter, "modell_da", lambda modell_id, schluessel, holen=None: None)
    with openrouter.sitzung("http://lokal", tmp_path) as s:
        assert isinstance(s, openrouter.Sitzung) and s.modell_id == "qwen/probe" and s.schluessel == "sk-probe"
        assert s.modell(MODELL_GROSS) == 0.0 and s.abbruch() is None


def test_mit_schalter_fehler_wie_lm_studio(schalter, monkeypatch, tmp_path):
    monkeypatch.delenv("OPENROUTER_API_KEY")
    with pytest.raises(lmsteuerung.LmStudioFehler, match="^OpenRouter: OPENROUTER_API_KEY fehlt"):
        with openrouter.sitzung("http://lokal", tmp_path):
            pass


def test_mit_schalter_auftrag_an_openrouter(schalter, monkeypatch):
    gesehen = _anfragen(monkeypatch)
    openrouter.auftrag("http://lokal", MODELL_GROSS, "text", max_tokens=5, denkstufe="medium")
    assert gesehen == [((openrouter.URL, "qwen/probe", "text"),
                        {"schluessel": "sk-probe", "zusatz": openrouter.zusatz("medium"), "max_tokens": 5,
                         "denkstufe": "medium"})]


def test_suche_von_harry_marv_und_axel_fragt_openrouter(schalter, monkeypatch):
    gesehen = _anfragen(monkeypatch)
    versuche = sweep.suche("http://lokal", MODELL_GROSS, "Punkt prüfen")
    assert versuche[0][0].text == "ok" and gesehen[0][0][:2] == (openrouter.URL, "qwen/probe")
    assert gesehen[0][1]["schluessel"] == "sk-probe"


def test_protokoll_nennt_openrouter(schalter, tmp_path):
    eintrag = protokoll.anhaengen(tmp_path / "n", art="plan", quelle="q", modell=MODELL_GROSS, ergebnis="ok")
    assert eintrag["modell"] == "openrouter/qwen/probe"
    assert protokoll.anhaengen(tmp_path / "n", art="bau", quelle="q", modell="openrouter/x",
                               ergebnis="ok")["modell"] == "openrouter/x"
    assert protokoll.anhaengen(tmp_path / "n", art="axel", quelle="q", modell=None, ergebnis="ok")["modell"] is None


def test_protokoll_ohne_schalter_wie_bisher(tmp_path):
    eintrag = protokoll.anhaengen(tmp_path / "n", art="plan", quelle="q", modell=MODELL_GROSS, ergebnis="ok")
    assert eintrag["modell"] == MODELL_GROSS


@pytest.mark.parametrize("modul", [planer, abnahmetest, sweep, axel])
def test_kein_fester_weg_zu_lm_studio(modul):
    """Sitzung und Anfrage dieser Module gehen über den Schalter, nie fest an LM Studio."""
    quelle = inspect.getsource(modul)
    assert "lmsteuerung.Sitzung(" not in quelle and "lmrest.auftrag(" not in quelle
    assert "openrouter.sitzung(" in quelle


def test_consultant_mit_schalter_entfernt(schalter, monkeypatch, tmp_path):
    gesehen = []
    monkeypatch.setattr(consultant, "lauf", lambda wurzel: gesehen.append("lokal") or (0, "lokal"))
    monkeypatch.setattr(consultant, "lauf_entfernt", lambda wurzel: gesehen.append("entfernt") or (0, "entfernt"))
    assert werkbank.main(["consultant"]) == 0 and gesehen == ["entfernt"]


PLAN = ("# Plan\n\n## Stufe 1 — Addieren\n\nAdd soll addieren.\n\n"
        "```bauauftrag\naendern: src/rechner.py\nabnahme: tests/test_neu.py\n```\n")


def _git(wurzel, *args):
    return subprocess.run(["git", "-C", str(wurzel), *args], check=True,
                          capture_output=True).stdout.decode("utf-8", "replace")


def test_bau_mit_schalter_nimmt_den_entfernten_weg(git_repo, monkeypatch, capsys):
    for name, inhalt in {
        "pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n',
        "src/rechner.py": "def add(a, b):\n    return a - b\n",
        "tests/test_alt.py": "def test_alt():\n    assert True\n",
        "plans/plan.md": PLAN,
        "plans/plan/stufe-1/tests/test_neu.py": ("from rechner import add\n\n\n"
                                                 "def test_add():\n    assert add(2, 3) == 5\n"),
    }.items():
        pfad = git_repo / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(inhalt, encoding="utf-8")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")
    monkeypatch.chdir(git_repo)
    monkeypatch.setenv("WERKBANK_OPENROUTER", "1")
    vorher = _git(git_repo, "rev-parse", "HEAD")

    class _Entfernt:
        def __init__(self, wurzel, *a, **k):
            pass

        def __enter__(self):
            raise openrouter.OpenRouterFalsch("OPENROUTER_API_KEY fehlt")

        def __exit__(self, *a):
            return False

    monkeypatch.setattr(bau.lmsteuerung, "Sitzung", lambda *a, **k: pytest.fail("LM Studio benutzt"))
    monkeypatch.setattr(bau.openrouter, "Sitzung", _Entfernt)
    assert bau.baue_stufe("plans/plan.md", 1, wurzel=git_repo) == 3
    assert "abgelehnt: OPENROUTER_API_KEY fehlt" in capsys.readouterr().err
    assert _git(git_repo, "rev-parse", "HEAD") == vorher and _git(git_repo, "status", "--porcelain") == ""


@pytest.mark.parametrize("an, code", [(True, 0), (False, 4)])
def test_entladen_ohne_lm_studio(monkeypatch, capsys, an, code):
    def schluss():
        raise lmsteuerung.LmStudioFehler("lms nicht gefunden")

    monkeypatch.setattr(lmsteuerung, "schluss", schluss)
    if an:
        monkeypatch.setenv("WERKBANK_OPENROUTER", "1")
    assert werkbank.main(["entladen"]) == code
    aus = capsys.readouterr()
    assert ("entladen: nichts (WERKBANK_OPENROUTER" in aus.out) is an
