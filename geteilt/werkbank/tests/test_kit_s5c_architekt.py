"""Skizze H, Welle S5c: der Architekt der Werkbank im Kit — plan, aushaertung, abschluss.

Die Entscheide des Owners vor S5c, woertlich: „Die Sequenz des Kits (Recommended)“ — aushaertung schreibt die
Scharfschalt-Sequenz des Kits statt der Bau-Kette aus `Feld H` — und „Ja, wie plan (Recommended)“ — abschluss
laeuft mit dem Schalter WERKBANK_OPENROUTER ueber OpenRouter. Dazu: Ohne Schalter gilt entfernt (wie
TEAM_WEG_ARCHITEKT im Kit), die Pruefung auf TEAM_PLAN_ORDNER_BESTAND faellt (Entscheid vor S4), und die Pfade
kommen aus der Konfiguration. Die Tests aus `Feld H`, die echte Kaskaden (K8 bis K13) aus dessen Geschichte
lasen, sind hier durch eine kuenstliche Kaskade ersetzt.
"""
import contextlib
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import abschluss
import aushaertung
import openrouter
import planer
import protokoll
from attrappe_server import Attrappe, stueck

WERKBANK = Path(__file__).resolve().parent.parent
LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
PLAN = "plans/team-kaskade-10-probe.md"
QUELLE = "plans/team-kaskade-10-probe/stufe-1/tests/test_a.py"
KOPF = ("# Kaskade 10 — Probe\n\n**Plan:** Kaskade 10 — Probe\n**Typ:** Bau\n**Stufen:** 1\n"
        "**Auftrag:** Probe fuer den Abschluss\n**Vorbild:** keins\nRALPH_CAP=1\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")
STUFE = ("\n## Stufe 1 — Probe\n\nBaut die Probe.\n\n```bauauftrag\nneu: src/probe.py\nabnahme: tests/test_a.py\n```\n"
         "\n## Red-Team-Fokus\n\n```fokus\nnaht: probe.wert: wert liefert 1.\nbewusst: kein Commit\n```\n")
TEST = "from probe import wert\n\n\ndef test_wert():\n    assert wert() == 1\n"
GUT = ("Die Frage war, ob die Probe gebaut werden kann. Das Programm hat sie in einem Schritt gebaut. "
       "Der Test war danach gruen. Gekostet hat es nichts.")
ANTWORTEN = {i: f"Antwort {i}" for i in range(1, 6)}


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _schreibe(repo, name, text):
    p = Path(repo) / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")


def _kaskade(repo):
    """Eine kuenstliche Kaskade 10: Plan mit Bauauftrag und Abnahmequelle, Beutebuch, dann der Bau der Stufe 1 mit
    den Trailern der Werkbank — genug fuer die Tabellen des Abschlusses."""
    _schreibe(repo, PLAN, KOPF + STUFE)
    _schreibe(repo, QUELLE, TEST)
    _schreibe(repo, "plans/beutebuch.md", "# Beutebuch\n\n## Funde\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "plan: Kaskade 10")
    _schreibe(repo, "src/probe.py", "def wert():\n    return 1\n")
    _schreibe(repo, "tests/test_a.py", TEST)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "feat(stufe1): Probe\n\nGebaut.\n\nWerkbank-Plan: " + PLAN + ", Stufe 1\n"
         "Werkbank-Modell: lokal/qwen-test\nWerkbank-Versuche: 1 von 5\n"
         "Werkbank-Sekunden: 12.0 (laden 1.0, einlesen 2.0, erzeugen 8.0, pruefen 1.0)\n"
         "Werkbank-Token: prompt 100, ausgabe 20, denken 5\n")
    return repo


def _fragen_beantwortet(repo):
    text = abschluss.fragen(10, "Probe fuer den Abschluss", lokal=True).replace("Antwort:\n", "Antwort:\nja\n")
    _schreibe(repo, "plans/kaskade-10-abschluss-fragen.md", text)


# --- die Sequenz des Kits ------------------------------------------------------------------------

@pytest.mark.parametrize("bahn", ("bash", "pwsh"))
def test_die_sequenz_ist_die_des_kits(bahn):
    text = aushaertung.sequenz(PLAN, "Fokus der Kaskade", bahn=bahn)
    if bahn == "bash":
        assert f"echo {PLAN} > .ralph-plan\necho 1 > .ralph-state\n" in text
        assert ("(export TEAM_REDTEAM_FOCUS='Fokus der Kaskade'; ./vollautomatik.sh --pruefen && ./vollautomatik.sh) "
                "&& ./architekt.sh abschluss\n") in text
        assert "python3 team/werkbank/werkbank.py entladen\n```\n" in text
    else:
        assert f"Set-Content -Path .ralph-plan -Value '{PLAN}'\n" in text
        assert (".\\vollautomatik.cmd --pruefen && .\\vollautomatik.cmd && .\\architekt.cmd abschluss; "
                "Remove-Item Env:TEAM_SMOKE_TEST, Env:TEAM_REDTEAM_FOCUS\n") in text
        assert "python team/werkbank/werkbank.py entladen\n```\n" in text
    for alt in ("werkbank.py bau", "pruefstand", ".ralph-state\n" + "cat"):
        assert alt not in text, alt
    assert "architekt aushaertung " + PLAN in text, "Der Kopf nennt den Lauf davor."


# --- ohne Schalter entfernt ----------------------------------------------------------------------

def test_aushaertung_ohne_schalter_laesst_die_tests_dem_architekten(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _schreibe(git_repo, PLAN, KOPF + STUFE)
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "plan")
    assert aushaertung.verb(PLAN) == aushaertung.EXIT_OFFEN
    assert f"Abnahmetests fehlen: {QUELLE}" in capsys.readouterr().out


# --- abschluss lokal und ueber OpenRouter ----------------------------------------------------------

def test_abschluss_lokal_schreibt_fuer_menschen(git_repo, tmp_path):
    """Durchs Programm, gegen die Attrappe von LM Studio: das Abschluss-Doc neben dem Plan, mit „Für Menschen“."""
    _kaskade(git_repo)
    _fragen_beantwortet(git_repo)
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}), encoding="utf-8")
    strom = [stueck({"content": GUT}), stueck({}, finish="stop"),
             stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                           "completion_tokens_details": {"reasoning_tokens": 5}}), b"data: [DONE]\n\n"]
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    with Attrappe("eigen", stuecke=strom) as a:
        env.update(WERKBANK_URL=a.url, WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand))
        r = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "abschluss", PLAN, "--lokal"],
                           cwd=git_repo, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, r.stdout + r.stderr
    doc = (git_repo / "plans" / "kaskade-10-abschluss.md").read_text(encoding="utf-8")
    assert "## 0. Für Menschen\n\n" + GUT + "\n\n" in doc, doc[:800]
    assert "| 1 Probe | `" in doc and "| lokal | lokal/qwen-test | 1 von 5 |" in doc, (
        "Die Stufen-Tabelle aus den Trailern fehlt.\n" + doc[:1500])


def test_abschluss_mit_dem_schalter_fragt_openrouter(git_repo, monkeypatch):
    """Entscheid des Owners vor S5c: abschluss --lokal mit WERKBANK_OPENROUTER fragt OpenRouter, wie plan — und das
    Protokoll nennt openrouter/…, so sieht das Kit den Weg (Welle S3, S4)."""
    _kaskade(git_repo)
    gefragt = []

    @contextlib.contextmanager
    def sitzung(url, wurzel=None):
        yield SimpleNamespace(modell=lambda name: 0.0)

    def auftrag(url, modell, text, **werte):
        gefragt.append(modell)
        return SimpleNamespace(text=GUT, prompt_token=100, ausgabe_token=20, denk_token=5, einlesen_s=1.0,
                               erzeugen_s=2.0)

    monkeypatch.setattr(openrouter, "sitzung", sitzung)
    monkeypatch.setattr(openrouter, "auftrag", auftrag)
    monkeypatch.setattr(openrouter, "name", lambda modell: "openrouter/anbieter/modell")
    erg = abschluss.lokal_lauf(git_repo, PLAN, ANTWORTEN)
    assert erg["code"] == 0 and erg["text"] == GUT, erg
    assert gefragt, "Der Abschluss fragte nicht ueber openrouter.auftrag."
    zeile = protokoll.lies(Path(os.environ["WERKBANK_NOTIZEN"]))[-1]
    assert zeile["art"] == "abschluss" and zeile["modell"] == "openrouter/anbieter/modell", zeile


# --- die Pfade aus der Konfiguration ---------------------------------------------------------------

def test_der_abschluss_liegt_neben_dem_plan(git_repo, monkeypatch, capsys):
    monkeypatch.setenv("TEAM_PLAN_ORDNER", "plaene/")
    monkeypatch.chdir(git_repo)
    plan = "plaene/ralph-kaskade-10-probe.md"
    _schreibe(git_repo, plan, KOPF)
    assert abschluss.kaskade(plan) == 10
    assert abschluss.verb(plan) == abschluss.EXIT_FRAGEN_OFFEN
    assert (git_repo / "plaene" / "kaskade-10-abschluss-fragen.md").is_file()
    assert not (git_repo / "plans").exists()


def test_der_auftrag_liegt_im_plan_ordner_der_konfiguration(tmp_path, monkeypatch):
    monkeypatch.setenv("TEAM_PLAN_ORDNER", "plaene")
    auftrag = "plaene/team-kaskade-12-probe/auftrag.md"
    with pytest.raises(planer.PlanFalsch, match=r"liegt unter plaene/team-kaskade-<N>-<name>/auftrag\.md"):
        planer.auftrag_lesen(tmp_path, "plans/team-kaskade-12-probe/auftrag.md")
    with pytest.raises(planer.PlanFalsch) as e:
        planer.auftrag_lesen(tmp_path, auftrag)
    assert "nicht lesbar" in str(e.value), "Der Ort passt; es fehlt nur die Datei."


def test_der_schnitt_kennt_den_produktivcode_der_konfiguration(tmp_path, monkeypatch):
    monkeypatch.setenv("TEAM_PRODUKTIVCODE", "app/")
    monkeypatch.setenv("TEAM_TEST_ORDNER", "pruefungen/")
    gut = "## Stufe 1: Probe\nneu: app/probe.py\ninhalt: die Probe\n"
    (stufe,) = planer.schnitt_lesen(gut, tmp_path)
    assert stufe["datei"] == "app/probe.py"
    with pytest.raises(planer.NichtInForm, match=r"src/probe\.py ist keine Datei app/<name>\.py"):
        planer.schnitt_lesen("## Stufe 1: Probe\nneu: src/probe.py\ninhalt: die Probe\n", tmp_path)
    assert planer.abnahme_pfad(12, 1) == "pruefungen/test_k12_stufe1.py"
    assert "genau eine Datei app/<name>.py" in planer._mit_ordnern(planer.SCHNITT)
    assert "src/" not in planer._mit_ordnern(planer.SCHNITT)
