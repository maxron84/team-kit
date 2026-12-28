#!/usr/bin/env python3
"""BL-354 Ebene 3 (Welle S3 von Skizze H): der Zuruf fuer einen Lauf, und was
"entfernt" im local kit heisst — dazu BL-377, BL-380 und BL-381.

DIE LAGE (Uebergabe, S3)
    Den Weg einer Rolle stellte nur die Konfiguration, oder die Umgebung,
    solange team.config.* die Vorgabeform traegt. ralph.sh nahm kein
    Argument (BL-223). "Entfernt" hiess die Agenten-CLI; im local kit soll
    entfernt nur OpenRouter sein, nur in Ausnahmefaellen.

DER ENTSCHEID DES OWNERS (2026-12-06, wie empfohlen)
    * Ein eigener Weg `openrouter`: dasselbe Programm ueber OpenRouter, der
      Betrag unter `api`. `entfernt` bleibt die CLI, im local kit nur auf
      ausdruecklichen Zuruf; nach Exit 47 nennt das Kit `--openrouter`.
    * Mit S3 gebaut werden BL-377, BL-380 und BL-381.

WAS GEBAUT IST
    * --lokal, --openrouter, --entfernt an ralph, harry, marv, frank, axel,
      halbautomatik, vollautomatik, fixphase und team-status; zwei Zurufe
      enden mit 2, ein Programm-Weg ohne Programm auch. Die Orchestratoren
      reichen den Zuruf als Option weiter.
    * Die Herkunft je Weg (Zuruf, Umgebung, Konfiguration) nennen die
      Startpruefung ("Wege beim Start: …"), die Kopfzeilen und team-status.
    * programmstufe.py --weg: der Schalter fuer OpenRouter wird gesetzt bzw.
      herausgenommen; lokal bestellt und ueber OpenRouter gelaufen ist nicht
      quittiert (47).
    * kosten.py: Laeufe ueber OpenRouter buchen `api`, auch ohne Betrag
      (Welle S3); akteur-abschluss nimmt `lokal` mit 0 USD (BL-380, 1);
      ledger-pruefen --kaskade N prueft nur N (BL-380, 2).
    * beutebuch.py count je Merkwort, die CLI-Zeile nur, wenn ein Weg die
      CLI ruft (BL-381). Die Startpruefung prueft die Platzhalter des Baus
      und nennt eine offene Klammer (BL-377).
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conftest  # noqa: E402
from conftest import kit_pfad  # noqa: E402
import test_bl352_die_programmstufe_im_bau as h352  # noqa: E402
import test_bl354_die_pruefrollen_lokal as h354  # noqa: E402

WERKZEUG = kit_pfad("tools", "programmstufe.py")
STARTPRUEFUNG = kit_pfad("tools", "startpruefung.py")
KOSTEN = kit_pfad("tools", "kosten.py")
BEUTEBUCH = kit_pfad("tools", "beutebuch.py")
BAHNEN = ("bash", "pwsh")
SCHLUESSEL = {"OPENROUTER_API_KEY": "sk-or-attrappe"}

# Ein Programm, das seine Umgebung festhaelt — unter .ralph-logs/, das als
# Laufzeitordner nicht zum Baum zaehlt — und dann das eigentliche ruft.
UMGEBUNG_PY = r'''import json, os, sys
os.makedirs(".ralph-logs", exist_ok=True)
with open(os.path.join(".ralph-logs", "umgebung.json"), "w", encoding="utf-8") as fh:
    json.dump({n: os.environ.get(n) for n in ("WERKBANK_OPENROUTER", "OPENROUTER_API_KEY")}, fh)
'''


def _ohne_team(env=None):
    umgebung = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    for name in list(umgebung):
        if (name.startswith("TEAM_") and name != "TEAM_PYTHON") or name in (
                "WERKBANK_OPENROUTER", "OPENROUTER_API_KEY", "ANTHROPIC_API_KEY"):
            umgebung.pop(name)
    umgebung.update(env or {})
    return umgebung


# --- (1) Die Startpruefung ---------------------------------------------------

def _startpruefung(repo, *argumente, **werte):
    env = _ohne_team(h354.UMGEBUNG)
    env.update(werte)
    r = subprocess.run([sys.executable, str(STARTPRUEFUNG), *argumente], cwd=repo,
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=env)
    return r.returncode, r.stdout + r.stderr


ALLE_LOKAL = dict(h354.ALLE_LOKAL, TEAM_WEG_RALPH="lokal",
                  TEAM_PROGRAMM_BAU="w bau {plan} {stufe}")
ALS_ZURUF = {f"TEAM_WEG_QUELLE_{r}": "zuruf" for r in ("RALPH", "HARRY", "MARV", "FRANK", "AXEL")}


def test_wege_beim_start_nennen_weg_und_herkunft(tmp_path):
    repo = h354._grundrepo(tmp_path / "repo")
    rc, aus = _startpruefung(repo, "vollautomatik", "--ab-phase", "1",
                             TEAM_WEG_ZURUF="lokal", **ALLE_LOKAL, **ALS_ZURUF)
    assert rc == 0, aus
    assert ("Wege beim Start: alle lokal (Zuruf --lokal) — Bau, Harry, Marv, Frank, "
            "Axel") in aus, aus
    # Gemischt: je Rolle mit ihrer Herkunft; ab Phase 4 nur Frank und Axel.
    rc, aus = _startpruefung(repo, "vollautomatik", "--ab-phase", "4",
                             TEAM_WEG_FRANK="lokal", TEAM_PROGRAMM_FRANK="w frank {hm}",
                             TEAM_WEG_QUELLE_AXEL="umgebung")
    assert ("Wege beim Start: Frank lokal (Konfiguration), Axel entfernt "
            "(Umgebung, TEAM_WEG_AXEL)") in aus, aus
    # Der Normalfall sagt nichts Neues (BL-14).
    rc, aus = _startpruefung(repo, "vollautomatik", "--ab-phase", "1",
                             TEAM_REDTEAM_FOCUS="Naht A")
    assert "Wege beim Start" not in aus, aus


def test_openrouter_ist_ein_weg_und_braucht_schluessel_und_zuweisung(tmp_path):
    repo = h354._grundrepo(tmp_path / "repo")
    werte = dict(TEAM_WEG_RALPH="openrouter", TEAM_PROGRAMM_BAU="w bau {plan} {stufe}",
                 TEAM_REDTEAM_FOCUS="Naht A")
    rc, aus = _startpruefung(repo, "vollautomatik", "--ab-phase", "1", **werte)
    assert rc == 2 and "OPENROUTER_API_KEY fehlt" in aus, aus
    rc, aus = _startpruefung(repo, "vollautomatik", "--ab-phase", "1", **werte,
                             **SCHLUESSEL)
    assert rc == 0 and "ist unbekannt" not in aus, aus
    rc, aus = _startpruefung(repo, "vollautomatik", "--ab-phase", "1", **werte,
                             **SCHLUESSEL, TEAM_PROGRAMM_OPENROUTER="WERKBANK OPENROUTER")
    assert rc == 2 and "keine Zuweisung NAME=WERT" in aus, aus
    # Ralph allein (ralph.sh ruft den Modus `plan`): derselbe Schluessel.
    rc, aus = _startpruefung(repo, "plan", **werte)
    assert rc == 2 and "OPENROUTER_API_KEY fehlt" in aus, aus


def test_pruefrollen_ueber_openrouter_warnen_vor_dem_unbekannten_betrag(tmp_path):
    repo = h354._grundrepo(tmp_path / "repo")
    rc, aus = _startpruefung(repo, "vollautomatik", "--ab-phase", "4",
                             TEAM_WEG_FRANK="openrouter", TEAM_PROGRAMM_FRANK="w frank {hm}",
                             **SCHLUESSEL)
    assert rc == 3 and "ihren Betrag nennt das Programm nicht" in aus, aus


def test_ein_stehengebliebener_schalter_wird_gewarnt(tmp_path):
    repo = h354._grundrepo(tmp_path / "repo")
    rc, aus = _startpruefung(repo, "vollautomatik", "--ab-phase", "4",
                             TEAM_WEG_FRANK="lokal", TEAM_PROGRAMM_FRANK="w frank {hm}",
                             WERKBANK_OPENROUTER="1")
    assert rc == 3 and "das Kit nimmt den Schalter dem Programm heraus" in aus, aus


@pytest.mark.parametrize("werte,grund", [
    # BL-377: die Vorgabeform von team.config.sh zerbricht die Klammern.
    ({"TEAM_WEG_RALPH": "lokal",
      "TEAM_PROGRAMM_BAU": "python3 src/werkbank.py bau {plan {stufe}}"},
     "TEAM_PROGRAMM_BAU traegt eine offene Klammer ({plan ohne '}')"),
    ({"TEAM_WEG_HARRY": "lokal",
      "TEAM_PROGRAMM_HARRY": "python3 src/werkbank.py harry --plan {plan --von {von}}"},
     "TEAM_PROGRAMM_HARRY traegt eine offene Klammer ({plan ohne '}')"),
    # Bisher pruefte die Startpruefung beim Bau nur, ob der Befehl leer ist.
    ({"TEAM_WEG_RALPH": "lokal", "TEAM_PROGRAMM_BAU": "w bau {plan}"},
     "TEAM_PROGRAMM_BAU traegt {stufe} nicht"),
])
def test_die_platzhalter_des_baus_und_die_offene_klammer(tmp_path, werte, grund):
    repo = h354._grundrepo(tmp_path / "repo")
    rc, aus = _startpruefung(repo, "vollautomatik", "--ab-phase", "1",
                             TEAM_REDTEAM_FOCUS="Naht A", **werte)
    assert rc == 2 and grund in aus, aus
    if "offene Klammer" in grund:
        assert "Kit-BL-377" in aus and "einfache" in aus, aus


def test_die_vorlagen_nennen_die_einfache_zuweisung():
    """BL-377 (1): ueber den Befehlen in beiden Vorlagen der Satz. Gelesen
    wird die VORLAGE im Kit — die team.config.* eines Projekts fasst das
    Update nicht an; in einer Installation ueberspringt quelle() sichtbar
    (Kit-BL-307, gefunden im Selbsttest des Updates eines gealterten
    Projekts)."""
    for vorlage in ("bash/entry/team.config.sh", "pwsh/entry/team.config.ps1"):
        text = conftest.quelle(vorlage).read_text(encoding="utf-8-sig")
        assert text.count("Kit-BL-377") >= 2, f"{vorlage}: der Satz zu BL-377 fehlt"
        assert "TEAM_PROGRAMM_OPENROUTER" in text and "openrouter" in text, vorlage


# --- (2) Das Werkzeug: der Weg an das Programm --------------------------------

def _fahre(repo, art, *zusatz, befehl=None, umgebung=None):
    (repo / ".ralph-logs").mkdir(exist_ok=True)
    return subprocess.run(
        [sys.executable, str(WERKZEUG), "fahren", "--plan", h352.PLAN, "--stufe", "1",
         "--befehl", befehl or h352._befehl(art), "--log", ".ralph-logs/stufe-1-a.json",
         *zusatz], cwd=repo, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=300, env=_ohne_team(umgebung))


def test_lokal_bestellt_und_ueber_openrouter_gebaut_ist_nicht_quittiert(tmp_path):
    repo = h352._grundrepo(tmp_path / "repo")
    r = _fahre(repo, "entfernt")
    assert r.returncode == 47, r.stdout + r.stderr
    assert "Bestellt war lokal, das Programm lief aber ueber OpenRouter" in r.stderr, r.stderr
    assert "--openrouter" in r.stderr, r.stderr
    d = json.loads((repo / ".ralph-logs" / "stufe-1-a.json").read_text(encoding="utf-8"))
    assert d["team_programm"]["fern_belegt"] == ["ein Trailer *-USD"], d


def test_der_schalter_wird_gesetzt_und_herausgenommen(tmp_path):
    repo = h352._grundrepo(tmp_path / "repo")
    (repo / "werkzeug" / "umgebung.py").write_text(UMGEBUNG_PY, encoding="utf-8")
    h352._git(repo, "add", "-A")
    h352._git(repo, "commit", "-qm", "umgebung")
    befehl = (f"{conftest.PYTHON_BEFEHL} werkzeug/umgebung.py && "
              + h352._befehl("entfernt"))
    r = _fahre(repo, None, "--weg", "openrouter", befehl=befehl, umgebung=SCHLUESSEL)
    assert r.returncode == 0, r.stdout + r.stderr
    gesehen = json.loads((repo / ".ralph-logs" / "umgebung.json").read_text(encoding="utf-8"))
    assert gesehen == {"WERKBANK_OPENROUTER": "1", "OPENROUTER_API_KEY": "sk-or-attrappe"}
    d = json.loads((repo / ".ralph-logs" / "stufe-1-a.json").read_text(encoding="utf-8"))
    assert d["team_weg"] == "openrouter" and abs(d["total_cost_usd"] - 0.0421) < 1e-9, d
    # Lokal nimmt das Kit Schalter und Schluessel heraus, auch wenn die
    # Umgebung sie traegt — kein Weg wechselt von selbst.
    h352._git(repo, "reset", "-q", "--hard", "HEAD~1")
    r = _fahre(repo, None, befehl=f"{conftest.PYTHON_BEFEHL} werkzeug/umgebung.py && "
               + h352._befehl("ok"),
               umgebung=dict(SCHLUESSEL, WERKBANK_OPENROUTER="1"))
    assert r.returncode == 0, r.stdout + r.stderr
    gesehen = json.loads((repo / ".ralph-logs" / "umgebung.json").read_text(encoding="utf-8"))
    assert gesehen == {"WERKBANK_OPENROUTER": None, "OPENROUTER_API_KEY": None}, gesehen


def test_openrouter_ohne_schluessel_laeuft_nicht(tmp_path):
    repo = h352._grundrepo(tmp_path / "repo")
    r = _fahre(repo, "entfernt", "--weg", "openrouter")
    assert r.returncode == 2 and "OPENROUTER_API_KEY fehlt" in r.stderr, r.stderr
    assert not (repo / ".attrappe-lief").exists(), "Das Programm lief."


def test_eine_rolle_lokal_bestellt_mit_openrouter_im_protokoll_haelt_an(tmp_path):
    repo = h354._grundrepo(tmp_path / "repo", fund_status="an Axel übergeben")
    r = h354._rolle(repo, "axel", "ok",
                    umgebung={"ATTRAPPE_MODELL": "openrouter/qwen/qwen3.8-27b"})
    assert r.returncode == 47, r.stdout + r.stderr
    assert "das Modell openrouter/qwen/qwen3.8-27b" in r.stderr, r.stderr
    assert h354._git(repo, "log", "-1", "--format=%s").startswith("docs(akte)"), (
        "Nichts zurueckrollen: Die Akte des Programms bleibt, der Mensch entscheidet.")


def test_eine_rolle_ueber_openrouter_kennt_ihren_betrag_nicht(tmp_path):
    repo = h354._grundrepo(tmp_path / "repo", fund_status="an Axel übergeben")
    r = h354._rolle(repo, "axel", "ok", "--weg", "openrouter",
                    umgebung=dict(SCHLUESSEL, ATTRAPPE_MODELL="openrouter/qwen/qwen3.8-27b"))
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Axel über OpenRouter:" in r.stdout and "Betrag unbekannt" in r.stdout, r.stdout
    d = h354._log(repo, "axel-20261206-120000.json")
    assert d["team_weg"] == "openrouter" and d["team_programm"]["usd_unbekannt"], d


# --- (3) kosten.py und beutebuch.py --------------------------------------------

def test_der_closeout_bucht_openrouter_unter_api_auch_ohne_betrag(tmp_path):
    repo = h354._grundrepo(tmp_path / "repo", fund_status="an Axel übergeben")
    assert h354._rolle(repo, "harry", "ohne").returncode == 0
    assert h354._rolle(repo, "axel", "ok", "--weg", "openrouter",
                       log=".team-logs/axel-HM-1-20261206-130000.json",
                       umgebung=dict(SCHLUESSEL, ATTRAPPE_MODELL="openrouter/q")
                       ).returncode == 0
    r = subprocess.run([sys.executable, str(KOSTEN), "rollen-abschluss", "--kaskade", "7",
                        "--domaene", "produkt"], cwd=repo, capture_output=True,
                       text=True, encoding="utf-8", errors="replace",
                       env=_ohne_team({"TEAM_DOMAENEN": "produkt"}))
    assert r.returncode == 0, r.stdout + r.stderr
    zeile = (repo / ".budget-ledger").read_text(encoding="utf-8").strip().splitlines()[-1]
    felder = [f.strip() for f in zeile.split("|")]
    assert felder[1:6] == ["7", "0.0000", "api", "produkt", "roles"], zeile
    assert "davon 1 Lauf/Laeufe über OpenRouter (Betrag von 1 unbekannt)" in felder[6], zeile
    laeufe = json.loads(felder[7])["quellen"][0]["laeufe"]
    assert {(l["rolle"], l["weg"], l.get("usd_unbekannt", False)) for l in laeufe} == {
        ("axel", "openrouter", True), ("harry", "lokal", False)}, laeufe


def _kosten(repo, *argumente):
    r = subprocess.run([sys.executable, str(KOSTEN), *argumente], cwd=repo,
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=_ohne_team({"TEAM_DOMAENEN": "produkt"}))
    return r.returncode, r.stdout + r.stderr


def test_ein_lokaler_bau_ohne_log_laesst_sich_nachtragen(tmp_path):
    """BL-380 (1): `akteur-abschluss --auth lokal` mit 0 USD."""
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / ".budget-ledger").write_text(
        "2026-10-01 | 3 | 0.0000 | abo | produkt | roles | Rollen\n"
        "2026-10-01 | 3 | 1.0000 | api | produkt | architekt | Plan\n", encoding="utf-8")
    rc, aus = _kosten(repo, "ledger-pruefen", "--pfad", ".budget-ledger")
    assert rc == 4 and "Kaskade 3: keine ralph-Zeile" in aus, aus
    assert "--akteur-abschluss ralph lokal 0" in aus, (
        f"Der Hinweis nennt den Nachtrag fuer einen lokalen Bau nicht.\n{aus}")
    rc, aus = _kosten(repo, "akteur-abschluss", "--rolle", "ralph", "--auth", "lokal",
                      "--usd", "1", "--domaene", "produkt", "--kaskade", "3")
    assert rc == 1 and "0 USD" in aus, aus
    rc, aus = _kosten(repo, "akteur-abschluss", "--rolle", "ralph", "--auth", "lokal",
                      "--usd", "0", "--domaene", "produkt", "--kaskade", "3",
                      "--notiz", "Kaskade 3 in Feld H")
    assert rc == 0 and "(lokal)" in aus, aus
    zeile = (repo / ".budget-ledger").read_text(encoding="utf-8").strip().splitlines()[-1]
    felder = [f.strip() for f in zeile.split("|")]
    assert felder[1:6] == ["3", "0.0000", "lokal", "produkt", "ralph"], zeile
    assert "lokal, ohne Rohlog nachgetragen (Kit-BL-380)" in felder[6], zeile
    rc, aus = _kosten(repo, "ledger-pruefen", "--pfad", ".budget-ledger")
    assert "keine ralph-Zeile" not in aus, aus


def test_ledger_pruefen_mit_kaskade_prueft_nur_diese(tmp_path):
    """BL-380 (2): `--kaskade N` heisst: diese Kaskade."""
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / ".budget-ledger").write_text(
        "2026-10-01 | 3 | 0.0000 | abo | produkt | roles | Rollen\n"
        "2026-10-01 | 3 | 1.0000 | api | produkt | architekt | Plan\n"
        "2026-12-06 | 44 | 0.0000 | lokal | produkt | ralph | Bau\n"
        "2026-12-06 | 44 | 0.0000 | lokal | produkt | roles | Rollen\n"
        "2026-12-06 | 44 | 2.0000 | abo | produkt | architekt | Plan\n", encoding="utf-8")
    rc, aus = _kosten(repo, "ledger-pruefen", "--pfad", ".budget-ledger")
    assert rc == 4 and "Kaskade 3: keine ralph-Zeile" in aus, aus
    rc, aus = _kosten(repo, "ledger-pruefen", "--pfad", ".budget-ledger", "--kaskade", "44")
    assert rc == 0 and "Kaskade 3" not in aus, aus
    assert "geprueft fuer Kaskade 44" in aus, aus


def test_count_zaehlt_je_merkwort(tmp_path):
    """BL-381 (1): `erledigt (Frank-Fix, <hash>)` ist ein Merkwort, kein Status
    je Hash."""
    buch = tmp_path / "beutebuch.md"
    bloecke = ["# Beutebuch\n\n## Funde\n"]
    for nr, status in enumerate(("erledigt (Frank-Fix, abc1234)",
                                 "erledigt (Frank-Fix, def5678)",
                                 "überholt (Doppel von HM-9, AX-3)",
                                 "an Frank übergeben"), start=1):
        bloecke.append(f"\n### HM-{nr} — Fund {nr}\n- **Status**: {status}\n")
    buch.write_text("".join(bloecke), encoding="utf-8")
    r = subprocess.run([sys.executable, str(BEUTEBUCH), "--pfad", str(buch), "count"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines() == ["an Frank übergeben\t1", "erledigt\t2",
                                     "überholt\t1"], r.stdout


# --- (4) Die Einstiege, auf beiden Bahnen -------------------------------------

def _lauf(repo, bahn, name, *argumente, **env):
    if bahn == "bash":
        befehl = [conftest.BASH or "bash", str(repo / f"{name}.sh"), *argumente]
    else:
        befehl = ["pwsh", "-NoProfile", "-NonInteractive", "-File",
                  str(repo / f"{name}.ps1"), *argumente]
    umgebung = _ohne_team()
    umgebung.update(AUTH_MODE="abo", TEAM_LOCK_HELD="1", TEAM_BENACHRICHTIGUNG="0", **env)
    r = subprocess.run(befehl, cwd=repo, env=umgebung, capture_output=True,
                       text=True, encoding="utf-8", errors="replace",
                       stdin=subprocess.DEVNULL, timeout=600)
    return r.returncode, r.stdout + r.stderr


def _ralph_mit(tmp_path, bahn, werte):
    repo = h352._ralph_projekt(tmp_path, bahn, werte)
    (repo / "werkzeug" / "umgebung.py").write_text(UMGEBUNG_PY, encoding="utf-8")
    h352._git(repo, "add", "-A")
    h352._git(repo, "commit", "-qm", "umgebung")
    return repo


def _bau(art):
    return f"{conftest.PYTHON_BEFEHL} werkzeug/umgebung.py && {h352._befehl(art)}"


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ralph_nimmt_den_zuruf_lokal(tmp_path, bahn):
    repo = _ralph_mit(tmp_path, bahn, {"TEAM_PROGRAMM_BAU": _bau("ok")})
    rc, aus = _lauf(repo, bahn, "ralph", "--lokal")
    assert rc == 0, f"{bahn}: Exit {rc}\n{aus}"
    assert (repo / ".attrappe-lief").exists(), f"{bahn}: Das Programm lief nicht.\n{aus}"
    assert not (repo / ".cli-lief").exists(), f"{bahn}: Die CLI lief trotz --lokal."
    assert "Stufe 1 lokal (Zuruf --lokal;" in aus, aus
    assert h352._stand(repo) == "2"


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ralph_openrouter_setzt_den_schalter(tmp_path, bahn):
    repo = _ralph_mit(tmp_path, bahn, {"TEAM_PROGRAMM_BAU": _bau("entfernt")})
    rc, aus = _lauf(repo, bahn, "ralph", "--openrouter", **SCHLUESSEL)
    assert rc == 0, f"{bahn}: Exit {rc}\n{aus}"
    assert not (repo / ".cli-lief").exists(), f"{bahn}: Die CLI lief."
    gesehen = json.loads((repo / ".ralph-logs" / "umgebung.json").read_text(encoding="utf-8"))
    assert gesehen["WERKBANK_OPENROUTER"] == "1", gesehen
    assert "über OpenRouter (Zuruf --openrouter;" in aus, aus
    logs = [json.loads(p.read_text(encoding="utf-8"))
            for p in (repo / ".ralph-logs").glob("stufe-*.json")]
    assert {d.get("team_weg") for d in logs} == {"openrouter"}, logs


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ralph_entfernt_ruft_die_cli_trotz_lokal(tmp_path, bahn):
    repo = _ralph_mit(tmp_path, bahn, {"TEAM_WEG_RALPH": "lokal",
                                       "TEAM_PROGRAMM_BAU": _bau("ok")})
    rc, aus = _lauf(repo, bahn, "ralph", "--entfernt")
    assert rc == 0, f"{bahn}: Exit {rc}\n{aus}"
    assert (repo / ".cli-lief").exists(), f"{bahn}: Die CLI lief nicht.\n{aus}"
    assert not (repo / ".attrappe-lief").exists(), f"{bahn}: Das Programm lief."
    assert "über die Agenten-CLI (Zuruf --entfernt;" in aus, aus


@pytest.mark.parametrize("argumente,grund", [
    (("--lokal",), "TEAM_PROGRAMM_BAU ist leer"),
    (("--lokal", "--openrouter"), "zwei Wege zugerufen"),
    (("--schnell",), "nur den Zuruf eines Wegs"),
])
@pytest.mark.parametrize("bahn", BAHNEN)
def test_ralph_ohne_programm_oder_mit_falschem_zuruf_endet_mit_2(tmp_path, bahn,
                                                                argumente, grund):
    repo = _ralph_mit(tmp_path, bahn, {})
    rc, aus = _lauf(repo, bahn, "ralph", *argumente)
    assert rc == 2 and grund in aus, f"{bahn}: Exit {rc}\n{aus}"
    assert not (repo / ".cli-lief").exists() and not (repo / ".attrappe-lief").exists()


@pytest.mark.parametrize("bahn", BAHNEN)
def test_nach_47_nennt_das_kit_openrouter(tmp_path, bahn):
    repo = _ralph_mit(tmp_path, bahn, {"TEAM_WEG_RALPH": "lokal",
                                       "TEAM_PROGRAMM_BAU": _bau("exit6")})
    rc, aus = _lauf(repo, bahn, "ralph")
    assert rc == 47, f"{bahn}: Exit {rc}\n{aus}"
    erwartet = "./ralph.sh --openrouter" if bahn == "bash" else r".\ralph.cmd --openrouter"
    assert erwartet in aus, aus
    assert "TEAM_WEG_RALPH=entfernt" not in aus and "'entfernt'" not in aus, (
        f"{bahn}: Nach 47 schlaegt das Kit die CLI vor statt OpenRouter.\n{aus}")


@pytest.mark.parametrize("rolle,status", [("harry", None), ("frank", "an Frank übergeben"),
                                          ("axel", "an Axel übergeben")])
@pytest.mark.parametrize("bahn", BAHNEN)
def test_die_rollen_nehmen_den_zuruf(tmp_path, bahn, rolle, status):
    art = {"harry": "ohne", "frank": "ok", "axel": "ok"}[rolle]
    werte = {f"TEAM_PROGRAMM_{rolle.upper()}": h354._befehl(rolle, art)}
    repo = h354._projekt(tmp_path, bahn, [rolle], werte, fund_status=status)
    rc, aus = _lauf(repo, bahn, rolle, "--lokal")
    assert rc == 0, f"{bahn}/{rolle}: Exit {rc}\n{aus}"
    assert (repo / f".attrappe-{rolle}").exists(), f"{bahn}/{rolle}: Programm lief nicht.\n{aus}"
    assert not (repo / ".cli-lief").exists(), f"{bahn}/{rolle}: Die CLI lief trotz --lokal."
    assert "(Zuruf --lokal;" in aus, aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ein_vertippter_weg_faellt_nicht_auf_die_cli(tmp_path, bahn):
    repo = h354._projekt(tmp_path, bahn, ["harry"], {"TEAM_WEG_HARRY": "lokla"})
    rc, aus = _lauf(repo, bahn, "harry")
    assert rc == 2 and "TEAM_WEG_HARRY='lokla'" in aus, f"{bahn}: Exit {rc}\n{aus}"
    assert not (repo / ".cli-lief").exists(), f"{bahn}: Ein vertippter Weg rief die CLI."


ALLE_PROGRAMME = {"TEAM_PROGRAMM_BAU": f"{conftest.PYTHON_BEFEHL} werkzeug/attrappe.py "
                                       f"{{plan}} {{stufe}} ok",
                  "TEAM_PROGRAMM_HARRY": h354._befehl("harry", "fund"),
                  "TEAM_PROGRAMM_MARV": h354._befehl("marv", "ohne"),
                  "TEAM_PROGRAMM_FRANK": h354._befehl("frank", "status"),
                  "TEAM_PROGRAMM_AXEL": h354._befehl("axel", "ok")}


def _ganzes_projekt(tmp_path, bahn, werte):
    repo = h354._projekt(tmp_path, bahn, ["ralph", "harry", "marv", "frank", "axel",
                                          "vollautomatik", "fixphase", "halbautomatik",
                                          "team-status"], werte)
    h354._git(repo, "reset", "-q", "--hard", "HEAD~1")
    (repo / ".ralph-state").write_bytes(b"1\n")
    (repo / "werkzeug" / "attrappe.py").write_text(h352.ATTRAPPE, encoding="utf-8",
                                                   newline="\n")
    h354._git(repo, "add", "-A")
    h354._git(repo, "commit", "-qm", "attrappe des baus")
    return repo


@pytest.mark.parametrize("bahn", BAHNEN)
def test_die_vollautomatik_reicht_den_zuruf_weiter(tmp_path, bahn):
    """Die Konfiguration sagt ueberall `entfernt` (die CLI); der Zuruf --lokal
    faehrt den ganzen Lauf ueber die Programme — die CLI laeuft nie."""
    repo = _ganzes_projekt(tmp_path, bahn, ALLE_PROGRAMME)
    rc, aus = _lauf(repo, bahn, "vollautomatik", "--lokal", "--pruefen")
    assert rc == 0, f"{bahn}: --pruefen Exit {rc}\n{aus}"
    assert ("Wege beim Start: alle lokal (Zuruf --lokal) — Bau, Harry, Marv, Frank, "
            "Axel") in aus, aus
    assert "der Bau lokal (Zuruf --lokal), je Stufe:" in aus, aus
    rc, aus = _lauf(repo, bahn, "vollautomatik", "--lokal")
    assert rc == 0, f"{bahn}: Exit {rc}\n{aus}"
    assert not (repo / ".cli-lief").exists(), f"{bahn}: Die CLI lief.\n{aus}"
    assert "PHASE 1: Ralph (Bau der Kaskade, lokal, Zuruf --lokal:" in aus, aus
    assert "Frank hat einen Fund gefixt" in aus, aus
    logs = [json.loads(p.read_text(encoding="utf-8"))
            for p in list((repo / ".team-logs").glob("*.json"))
            + list((repo / ".ralph-logs").glob("*.json"))]
    wege = {d.get("team_weg") for d in logs if isinstance(d, dict) and d.get("team_rolle")}
    assert wege == {"lokal"}, logs
    # Der Abschlussbericht nennt die Wege dieses Laufs und keine CLI (BL-381).
    assert "Bau (Ralph): lokal (Zuruf --lokal)" in aus, aus
    assert "Architekt: lokal (Zuruf --lokal)" in aus, aus  # Kit-BL-384
    assert "Agenten-CLI: von keinem Weg gerufen" in aus, aus
    assert "Agenten-CLI des Loops" not in aus, aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_die_vollautomatik_lokal_ohne_programm_startet_nicht(tmp_path, bahn):
    repo = _ganzes_projekt(tmp_path, bahn, {})
    rc, aus = _lauf(repo, bahn, "vollautomatik", "--lokal")
    assert rc == 2 and "TEAM_PROGRAMM_BAU ist leer" in aus, f"{bahn}: Exit {rc}\n{aus}"
    assert "(Zuruf --lokal)" in aus, aus
    assert not (repo / ".cli-lief").exists() and not (repo / ".attrappe-lief").exists()


@pytest.mark.parametrize("bahn", BAHNEN)
def test_halbautomatik_und_fixphase_reichen_den_zuruf_weiter(tmp_path, bahn):
    repo = _ganzes_projekt(tmp_path, bahn, ALLE_PROGRAMME)
    rc, aus = _lauf(repo, bahn, "halbautomatik", "--lokal", "ralph")
    assert rc == 0, f"{bahn}: Halbautomatik Exit {rc}\n{aus}"
    # Exit 0 allein belegt nichts: Unter pwsh verschluckte die Halbautomatik
    # die Ausgabe der Rolle, und aus jedem Exit-Code wurde 0.
    assert "[ralph]" in aus and "ralph hat gearbeitet (Exit 0)" in aus, aus
    assert (repo / ".attrappe-lief").exists() and not (repo / ".cli-lief").exists(), aus
    rc, aus = _lauf(repo, bahn, "halbautomatik", "ralph", "--lokal", "--entfernt")
    assert rc == 2 and "zwei Wege zugerufen" in aus, aus
    # Die Fix-Phase allein: ein Fund an Frank, Frank lokal auf Zuruf.
    (repo / "plans" / "beutebuch.md").write_text(
        h354.BEUTEBUCH + h354.FUND.format(status="an Frank übergeben"), encoding="utf-8")
    h354._git(repo, "commit", "-qam", "ein Fund")
    rc, aus = _lauf(repo, bahn, "fixphase", "--lokal")
    assert rc == 0, f"{bahn}: fixphase Exit {rc}\n{aus}"
    assert (repo / ".attrappe-frank").exists() and not (repo / ".cli-lief").exists(), aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_team_status_nennt_wege_und_herkunft(tmp_path, bahn):
    werte = dict(ALLE_PROGRAMME, TEAM_WEG_HARRY="lokal")
    repo = _ganzes_projekt(tmp_path, bahn, werte)
    rc, aus = _lauf(repo, bahn, "team-status", TEAM_WEG_MARV="lokal")
    assert rc == 0, f"{bahn}: Exit {rc}\n{aus}"
    assert "Harry: lokal (Konfiguration)" in aus, aus
    assert "Marv: lokal (Umgebung, TEAM_WEG_MARV)" in aus, aus
    assert "Bau (Ralph): über die Agenten-CLI (Konfiguration)" in aus, aus
    assert "Architekt: Claude in deiner Sitzung (Konfiguration)" in aus, aus  # Kit-BL-384
    assert "Agenten-CLI des Loops" in aus, f"{bahn}: Die CLI wird gerufen — ihre Zeile fehlt.\n{aus}"
    rc, aus = _lauf(repo, bahn, "team-status", "--openrouter")
    assert rc == 0 and "Frank: über OpenRouter (Zuruf --openrouter)" in aus, aus
    assert "Agenten-CLI: von keinem Weg gerufen" in aus, aus
    rc, aus = _lauf(repo, bahn, "team-status", "--lokal", "--budget")
    assert rc == 2 and "gilt nur für die Momentaufnahme" in aus, aus


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
