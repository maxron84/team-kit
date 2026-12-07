#!/usr/bin/env python3
"""BL-354, Welle S4 von Skizze H: der Architekt im Loop — `plan`, `aushaertung`
und `abschluss` als Einstieg des Kits; dazu BL-379.

DIE LAGE (Uebergabe, S4)
    In `Feld H` plante die Werkbank lokal (`werkbank.py plan`, Kaskade 38),
    `aushaertung` und `abschluss` liefen per Vorgabe entfernt — alles von
    Hand, neben dem Kit, und nichts davon stand im Ledger. Die Startpruefung
    suchte die Planungssitzung nur im Transkriptordner des Projekts (BL-379):
    Plante Claude aus einem anderen Ordner, nannte sie eine Sitzung, die unter
    der vorigen Kaskade gebucht war, und schlug vor, deren Rest unter der
    neuen zu buchen.

DER ENTSCHEID DES OWNERS (2026-12-07, wie empfohlen)
    * Ein Einstieg `architekt` mit drei Verben: `plan <auftrag>`,
      `aushaertung <plan>`, `abschluss [<plan>]`. Der Weg steht in
      `TEAM_WEG_ARCHITEKT`: `entfernt` ist Claude in der Sitzung des Menschen
      (Vorgabe; der Einstieg lehnt dann ab), dazu `lokal` und `openrouter`.
      Je Verb ein Befehl: `TEAM_PROGRAMM_PLAN` (`{auftrag}`),
      `TEAM_PROGRAMM_AUSHAERTUNG` und `TEAM_PROGRAMM_ABSCHLUSS` (`{plan}`);
      Frist und Protokoll wie bei den Rollen. Die Programme committen nicht.
    * Jeden Programmlauf bucht der Einstieg sofort unter Kaskade N als
      Architektenzeile: `auth` `lokal`, 0 USD, Sekunden und Token (ueber
      OpenRouter `api`, Betrag unbekannt). Die Startpruefung fragt weiter nur
      nach der Sitzung von Claude: Sie gilt als gebucht, wenn unter N eine
      Architektenzeile mit einem Transkript steht, das nach dem Plan-Commit
      endet — gleich aus welchem Ordner. Eine Sitzung, die unter einer
      anderen Kaskade steht, schlaegt sie nie zum Buchen vor.
    * Die Forderung der Werkbank nach dem Plan-Ordner in
      `TEAM_PLAN_ORDNER_BESTAND` faellt mit S5; bis dahin zeigt der Einstieg
      ihre Meldung, und Exit 7 wird 46 (an den Menschen).

WAS GEBAUT IST
    * programmstufe.py architekt: dieselbe Naht wie fuer die Rollen (Stub,
      Frist, Nebendatei, Abbruch, Weg), die Pruefung am Arbeitsbaum (die
      Programme committen nicht) und die Buchung.
    * architekt.sh / architekt.ps1 / architekt.cmd, der Zuruf aus S3 gilt.
    * kosten.py und startpruefung.py: BL-379.
    * Das Plan-Format des local kit als Regel in Vorlage und Briefing, und
      die Scharfschalt-Sequenz nennt bei `lokal` die Befehle des Architekten.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conftest  # noqa: E402
from conftest import entrypoint_pfad, kit_pfad  # noqa: E402
import test_bl247_ledger_traegt_die_messung as h247  # noqa: E402
import test_bl330_333_336_startpruefung as h330  # noqa: E402
import test_bl354_die_pruefrollen_lokal as h354  # noqa: E402
import test_bl354_s3_der_zuruf as h3  # noqa: E402

kosten = h247.kosten
WERKZEUG = kit_pfad("tools", "programmstufe.py")
KOSTEN = kit_pfad("tools", "kosten.py")
STARTPRUEFUNG = kit_pfad("tools", "startpruefung.py")
BAHNEN = ("bash", "pwsh")
SCHLUESSEL = {"OPENROUTER_API_KEY": "sk-or-attrappe"}

AUFTRAG = "plans/team-kaskade-8-teiler/auftrag.md"
STAMM8 = "plans/team-kaskade-8-teiler"
PLAN8 = f"{STAMM8}.md"
PLAN7, STAMM7 = h354.PLAN, h354.STAMM
AUFTRAG_TEXT = ("**Plan:** Kaskade 8 — Teiler\n**Typ:** Produkt\n"
                "**Auftrag:** teile() gibt die Haelfte\n**Vorbild:** keines\n"
                "---\nBaut `src/teiler.py` mit teile().\n")

# Die Attrappe der drei Verben einer Werkbank: schreibt, was die Werkbank
# schreibt, haengt eine Zeile an ihr Protokoll und endet mit dem Exit, den
# das letzte Argument nennt.
ARCHITEKT_PY = r'''import json, os, re, subprocess, sys
verb, ziel, art = sys.argv[1], sys.argv[2].replace("\\", "/"), sys.argv[3]
with open(".attrappe-architekt", "a", encoding="utf-8") as fh:
    fh.write(f"{verb} {ziel} {art}\n")
print(f"Attrappe architekt: {verb} {ziel} ({art})", flush=True)
modell = os.environ.get("ATTRAPPE_MODELL") or (
    "openrouter/qwen/qwen3.8-27b" if os.environ.get("WERKBANK_OPENROUTER") else "lokal/qwen-72k")
os.makedirs("notizen", exist_ok=True)
with open(os.path.join("notizen", "protokoll.jsonl"), "a", encoding="utf-8") as fh:
    fh.write(json.dumps({"art": verb, "modell": modell, "prompt_token": 1200,
                         "ausgabe_token": 300, "denk_token": 100}) + "\n")
with open(os.path.join("notizen", "umgebung.json"), "w", encoding="utf-8") as fh:
    json.dump({n: os.environ.get(n) for n in ("WERKBANK_OPENROUTER", "OPENROUTER_API_KEY")}, fh)


def schreibe(pfad, text):
    if os.path.dirname(pfad):
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


if art.startswith("exit"):
    print(f"werkbank: {verb}: die Attrappe endet mit {art[4:]}", file=sys.stderr)
    sys.exit(int(art[4:]))
if verb == "plan":
    stamm = os.path.dirname(ziel)
    if art != "nichts":
        schreibe(stamm + ".md", "# Kaskade 8 — Teiler\nRALPH_CAP=1\n\n## Stufe 1 — Teiler\n\n"
                 "```bauauftrag\nneu: src/teiler.py\nfunktion: teile\n"
                 "abnahme: tests/test_teiler.py\n```\n\n```fokus\nnaht: teiler.teile\n```\n")
        schreibe(stamm + "/stufe-1/tests/test_teiler.py",
                 "def test_teiler():\n    assert False\n")
    if art == "aussen":
        schreibe("src/teiler.py", "def teile(x):\n    return x / 2\n")
    if art == "commit":
        subprocess.run(["git", "add", "-A"], check=True, capture_output=True)
        subprocess.run(["git", "commit", "-qm", "plan: von selbst"], check=True,
                       capture_output=True)
    print(f"Plan geschrieben: {stamm}.md, 1 Stufen")
    sys.exit(0)
stamm = ziel[:-3]
if verb == "aushaertung":
    if art == "offen":
        print("Plan-Ordner fehlt in TEAM_PLAN_ORDNER_BESTAND: team.config.sh, team.config.ps1")
        sys.exit(7)
    if art == "quelle":
        with open(stamm + "/stufe-1/tests/test_zaehler.py", "a", encoding="utf-8") as fh:
            fh.write("# leichter gemacht\n")
    if art == "plan":
        with open(ziel, "a", encoding="utf-8") as fh:
            fh.write("\nEine Zeile mehr.\n")
    if art == "ok":
        schreibe(stamm + "/stufe-2/tests/test_zwei.py", "def test_zwei():\n    assert False\n")
    schreibe(stamm + "/sequenz.md", "# Startsequenz\n")
    print(f"Plan bereit: {ziel}")
    sys.exit(0)
if verb == "abschluss":
    n = re.search(r"kaskade-(\d+)-", ziel).group(1)
    ordner = os.path.dirname(ziel)
    if art == "fragen":
        schreibe(f"{ordner}/kaskade-{n}-abschluss-fragen.md", "# Fragen\n")
        print(f"Fragen offen: 1, 2 in {ordner}/kaskade-{n}-abschluss-fragen.md")
        sys.exit(7)
    schreibe(f"{ordner}/kaskade-{n}-abschluss.md", "# Abschluss\n")
    print(f"Abschluss-Doc: {ordner}/kaskade-{n}-abschluss.md")
    sys.exit(0)
sys.exit(1)
'''


@pytest.fixture(autouse=True)
def _saubere_umgebung(monkeypatch):
    """Laeuft die Suite aus einer Agentensitzung oder einem Projekt, kaemen
    deren Kennung und Domaenen mit — jeder Fall setzt sie selbst."""
    for name in ("TEAM_DOMAENEN", "TEAM_PREISE", "CLAUDECODE", "CLAUDE_CODE_SESSION_ID"):
        monkeypatch.delenv(name, raising=False)


def _befehl(verb, art):
    platz = "{auftrag}" if verb == "plan" else "{plan}"
    return f"{conftest.PYTHON_BEFEHL} werkzeug/architekt.py {verb} {platz} {art}"


def _mit_attrappe(repo):
    """Die Attrappe und der Auftrag fuer Kaskade 8, committet — der Plan von
    Kaskade 7 liegt schon (gebaut bis Stufe 1)."""
    (repo / "werkzeug" / "architekt.py").write_text(ARCHITEKT_PY, encoding="utf-8",
                                                    newline="\n")
    (repo / AUFTRAG).parent.mkdir(parents=True, exist_ok=True)
    (repo / AUFTRAG).write_text(AUFTRAG_TEXT, encoding="utf-8", newline="\n")
    h354._git(repo, "add", "-A")
    h354._git(repo, "commit", "-qm", "auftrag: Kaskade 8")
    return repo


def _repo(tmp_path):
    return _mit_attrappe(h354._grundrepo(tmp_path / "repo"))


def _ledger(repo):
    pfad = repo / ".budget-ledger"
    return list(kosten.ledger_zeilen(str(pfad))) if pfad.exists() else []


def _architekten(repo, kaskade):
    return [z for z in _ledger(repo)
            if z["rolle"] == "architekt" and z["kaskade"] == str(kaskade)]


def _ziel(verb):
    return AUFTRAG if verb == "plan" else PLAN7


# --- (1) Das Werkzeug, ohne Bahn ---------------------------------------------

def _architekt(repo, verb, art, *zusatz, ziel=None, befehl=None, umgebung=None,
               log=None, mit_ziel=True):
    if not WERKZEUG.is_file():
        pytest.fail(f"{WERKZEUG.name} fehlt")
    log = log or f".team-logs/architekt/architekt-{verb}-20261207-120000.json"
    argumente = ["architekt", "--verb", verb, "--befehl",
                 befehl if befehl is not None else _befehl(verb, art),
                 "--log", log, "--protokoll", "notizen/protokoll.jsonl",
                 "--ledger", ".budget-ledger"]
    if mit_ziel:
        argumente += ["--auftrag" if verb == "plan" else "--plan", ziel or _ziel(verb)]
    env = h3._ohne_team(dict(h354.UMGEBUNG, TEAM_DOMAENEN="produkt"))
    env.update(umgebung or {})
    return subprocess.run([sys.executable, str(WERKZEUG), *argumente, *zusatz],
                          cwd=repo, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env, timeout=300)


def _log(repo, verb="plan"):
    pfad = repo / ".team-logs" / "architekt" / f"architekt-{verb}-20261207-120000.json"
    return json.loads(pfad.read_text(encoding="utf-8"))


def test_plan_schreibt_plan_und_abnahmetests_und_bucht_sich_selbst(tmp_path):
    repo = _repo(tmp_path)
    vorher = h354._git(repo, "rev-parse", "HEAD")
    r = _architekt(repo, "plan", "ok")
    assert r.returncode == 0, r.stdout + r.stderr
    assert (repo / PLAN8).is_file() and (repo / STAMM8 / "stufe-1/tests/test_teiler.py").is_file()
    assert h354._git(repo, "rev-parse", "HEAD") == vorher, "Das Kit committet nicht."
    assert "nicht committet" in r.stdout and "gegenlesen" in r.stdout, r.stdout
    d = _log(repo)
    assert d["type"] == "result" and d["team_rolle"] == "architekt", d
    assert d["team_weg"] == "lokal" and d["total_cost_usd"] == 0, d
    p = d["team_programm"]
    assert p["verb"] == "plan" and p["kaskade"] == "8" and p["exit"] == 0, p
    assert set(p["geschrieben"]) == {PLAN8, f"{STAMM8}/stufe-1/tests/test_teiler.py"}, p
    assert d["modelUsage"]["lokal/qwen-72k"]["inputTokens"] == 1200, d
    # Die Buchung: eine Architektenzeile unter Kaskade 8, lokal, 0 USD.
    zeilen = _architekten(repo, 8)
    assert len(zeilen) == 1, _ledger(repo)
    z = zeilen[0]
    assert (z["usd"], z["auth"], z["domaene"]) == (0.0, "lokal", "produkt"), z
    assert "plan" in z["notiz"] and "ohne Rohlog" not in z["notiz"], z["notiz"]
    lauf = z["meta"]["quellen"][0]["laeufe"][0]
    assert (lauf["rolle"], lauf["verb"], lauf["weg"]) == ("architekt", "plan", "lokal"), lauf
    assert isinstance(lauf["sekunden"], (int, float)), lauf
    assert lauf["tokens"] == {"lokal/qwen-72k": {"input": 1200, "output": 300}}, lauf
    assert "Gebucht: Kaskade 8" in r.stdout, r.stdout


def test_ein_zweiter_lauf_addiert_und_die_domaene_der_zeile_bleibt(tmp_path):
    """Steht unter N schon eine Architektenzeile (die Sitzung von Claude),
    kommt der Programmlauf hinzu — ihre Domaene und ihr Betrag bleiben."""
    repo = _repo(tmp_path)
    kosten.akteur_abschluss(2.0, "produkt", "8", "architekt", "abo",
                            notiz="Auftrag geschrieben", pfad=str(repo / ".budget-ledger"))
    r = _architekt(repo, "plan", "ok", umgebung={"TEAM_DOMAENEN": "team produkt"})
    assert r.returncode == 0, r.stdout + r.stderr
    zeilen = _architekten(repo, 8)
    assert len(zeilen) == 1, _ledger(repo)
    z = zeilen[0]
    assert (z["usd"], z["auth"], z["domaene"]) == (2.0, "abo", "produkt"), z
    assert len(z["meta"]["quellen"]) == 2, z["meta"]


def test_eine_misslungene_buchung_kostet_das_ergebnis_nicht(tmp_path):
    """Laesst sich der Ledger weder lesen noch schreiben (hier: ein Ordner),
    bleibt der Ausgang des Programms, das Ergebnis steht im Log, und die
    Meldung sagt, wie man von Hand nachtraegt — ueber team-status, das es auf
    beiden Bahnen gibt."""
    repo = _repo(tmp_path)
    (repo / ".budget-ledger").mkdir()
    r = _architekt(repo, "plan", "ok")
    aus = r.stdout + r.stderr
    assert r.returncode == 0, aus
    assert "Traceback" not in aus, aus
    assert "NICHT gebucht" in aus, aus
    assert ("team-status --akteur-abschluss architekt lokal 0 <domaene>" in aus
            and "--kaskade 8 --addieren" in aus), aus
    assert _log(repo)["team_programm"]["gebucht"] is False


@pytest.mark.parametrize("verb,art,ausgang", [
    ("plan", "exit6", 1),      # nicht in Form nach allen Versuchen
    ("plan", "exit3", 2),      # abgelehnt, bevor es das Modell fragte
    ("plan", "exit2", 2),
    ("plan", "exit4", 42),     # das Modell war nicht erreichbar — wie eine Pause
    ("plan", "exit7", 46),     # offen — an den Menschen
    ("plan", "exit130", 130),
    ("plan", "exit1", 1),
    ("abschluss", "exit6", 1),
])
def test_die_ausgaenge_des_programms(tmp_path, verb, art, ausgang):
    repo = _repo(tmp_path)
    r = _architekt(repo, verb, art)
    assert r.returncode == ausgang, r.stdout + r.stderr
    # Auch ein Lauf, der scheitert, steht im Ledger: Das Programm lief.
    zeilen = _architekten(repo, 8 if verb == "plan" else 7)
    assert len(zeilen) == 1 and zeilen[0]["usd"] == 0.0, _ledger(repo)
    assert _log(repo, verb)["team_programm"]["ausgang"] == ausgang


@pytest.mark.parametrize("verb,art,grund", [
    ("plan", "aussen", "ausserhalb"),
    ("plan", "commit", "committet"),
    ("plan", "nichts", "kein Plan"),
    ("aushaertung", "quelle", "Abnahmequelle"),
    ("aushaertung", "plan", "den Plan"),
])
def test_nicht_quittiert_ohne_rollback(tmp_path, verb, art, grund):
    repo = _repo(tmp_path)
    r = _architekt(repo, verb, art)
    assert r.returncode == 47, r.stdout + r.stderr
    assert grund in r.stderr and "nichts zurückgerollt" in r.stderr, r.stderr
    if art == "aussen":
        assert (repo / "src" / "teiler.py").is_file(), "Nichts zurueckrollen."
    assert len(_architekten(repo, 8 if verb == "plan" else 7)) == 1, _ledger(repo)


def test_aushaertung_schreibt_fehlende_tests_und_die_sequenz(tmp_path):
    repo = _repo(tmp_path)
    r = _architekt(repo, "aushaertung", "ok")
    assert r.returncode == 0, r.stdout + r.stderr
    p = _log(repo, "aushaertung")["team_programm"]
    assert set(p["geschrieben"]) == {f"{STAMM7}/sequenz.md",
                                     f"{STAMM7}/stufe-2/tests/test_zwei.py"}, p


def test_aushaertung_mit_exit_7_geht_an_den_menschen_mit_ihrer_meldung(tmp_path):
    """Bis S5: Die Werkbank verlangt den Plan-Ordner in
    TEAM_PLAN_ORDNER_BESTAND; das Kit baut keinen Umweg, es zeigt ihre
    Meldung (Entscheid des Owners 2026-12-07)."""
    repo = _repo(tmp_path)
    r = _architekt(repo, "aushaertung", "offen")
    assert r.returncode == 46, r.stdout + r.stderr
    assert "Plan-Ordner fehlt in TEAM_PLAN_ORDNER_BESTAND" in r.stdout + r.stderr


def test_abschluss_erst_die_fragen_dann_das_doc(tmp_path):
    repo = _repo(tmp_path)
    r = _architekt(repo, "abschluss", "fragen")
    assert r.returncode == 46, r.stdout + r.stderr
    assert "Fragen offen" in r.stdout + r.stderr
    r = _architekt(repo, "abschluss", "ok",
                   log=".team-logs/architekt/architekt-abschluss-20261207-130000.json")
    assert r.returncode == 0, r.stdout + r.stderr
    assert (repo / "plans" / "kaskade-7-abschluss.md").is_file()
    z = _architekten(repo, 7)
    assert len(z) == 1 and len(z[0]["meta"]["quellen"]) == 2, _ledger(repo)


@pytest.mark.parametrize("fall,grund", [
    ("leer", "TEAM_PROGRAMM_PLAN"),
    ("platzhalter", "{auftrag}"),
    ("kein_auftrag", "fehlt"),
    ("falscher_ort", "team-kaskade-<N>-<name>/auftrag.md"),
    ("kein_plan", "fehlt"),
    ("ohne_schluessel", "OPENROUTER_API_KEY fehlt"),
    ("entfernt", "--weg"),
    ("verb", "unbekanntes Verb 'bau'"),
    ("feste_pfade", "TEAM_PLAN_ORDNER='docs/'"),
])
def test_vorab_laeuft_das_programm_nicht(tmp_path, fall, grund):
    repo = _repo(tmp_path)
    verb, zusatz, werte = "plan", [], {}
    befehl, ziel = None, None
    if fall == "leer":
        befehl = ""
    elif fall == "platzhalter":
        befehl = f"{conftest.PYTHON_BEFEHL} werkzeug/architekt.py plan x ok"
    elif fall == "kein_auftrag":
        ziel = "plans/team-kaskade-9-fehlt/auftrag.md"
    elif fall == "falscher_ort":
        (repo / "plans" / "auftrag.md").write_text(AUFTRAG_TEXT, encoding="utf-8")
        ziel = "plans/auftrag.md"
    elif fall == "kein_plan":
        verb, ziel = "aushaertung", "plans/team-kaskade-9-fehlt.md"
    elif fall == "ohne_schluessel":
        zusatz = ["--weg", "openrouter"]
    elif fall == "entfernt":
        zusatz = ["--weg", "entfernt"]
    elif fall == "verb":
        verb = "bau"
        befehl = _befehl("aushaertung", "ok")
    elif fall == "feste_pfade":
        werte = {"TEAM_PLAN_ORDNER": "docs/"}
    r = _architekt(repo, verb, "ok", *zusatz, befehl=befehl, ziel=ziel,
                   umgebung=werte, mit_ziel=verb != "bau")
    assert r.returncode == 2, r.stdout + r.stderr
    assert grund in r.stderr, r.stderr
    assert not (repo / ".attrappe-architekt").exists(), "Das Programm lief."
    assert not _ledger(repo), "Ohne Lauf keine Buchung."


def test_lokal_bestellt_und_ueber_openrouter_gelaufen_ist_nicht_quittiert(tmp_path):
    repo = _repo(tmp_path)
    r = _architekt(repo, "plan", "ok",
                   umgebung={"ATTRAPPE_MODELL": "openrouter/qwen/qwen3.8-27b"})
    assert r.returncode == 47, r.stdout + r.stderr
    assert "Bestellt war lokal, das Programm lief aber ueber OpenRouter" in r.stderr, r.stderr
    assert (repo / PLAN8).is_file(), "Nichts zurueckrollen."


def test_ueber_openrouter_mit_schalter_und_unter_api_gebucht(tmp_path):
    repo = _repo(tmp_path)
    r = _architekt(repo, "plan", "ok", "--weg", "openrouter",
                   umgebung=dict(SCHLUESSEL))
    assert r.returncode == 0, r.stdout + r.stderr
    gesehen = json.loads((repo / "notizen" / "umgebung.json").read_text(encoding="utf-8"))
    assert gesehen == {"WERKBANK_OPENROUTER": "1", "OPENROUTER_API_KEY": "sk-or-attrappe"}
    d = _log(repo)
    assert d["team_weg"] == "openrouter" and d["team_programm"]["usd_unbekannt"], d
    z = _architekten(repo, 8)[0]
    assert (z["usd"], z["auth"]) == (0.0, "api"), z
    assert z["meta"]["quellen"][0]["laeufe"][0]["usd_unbekannt"] is True, z["meta"]
    assert "womöglich lief es lokal" not in r.stderr, r.stderr
    # Lokal nimmt das Kit Schalter und Schluessel heraus.
    r = _architekt(repo, "aushaertung", "ok",
                   umgebung=dict(SCHLUESSEL, WERKBANK_OPENROUTER="1"))
    assert r.returncode == 0, r.stdout + r.stderr
    gesehen = json.loads((repo / "notizen" / "umgebung.json").read_text(encoding="utf-8"))
    assert gesehen == {"WERKBANK_OPENROUTER": None, "OPENROUTER_API_KEY": None}, gesehen



def test_ueber_openrouter_bestellt_und_lokal_gelaufen_gibt_einen_hinweis(tmp_path):
    """In `Feld H` kennt `abschluss` keinen Weg ueber OpenRouter: Mit `--lokal`
    bleibt es lokal, auch unter dem Schalter. Kein Halt (wie beim Bau, Welle
    S3), aber ein Hinweis — gebucht wird nach dem Entscheid unter `api`."""
    repo = _repo(tmp_path)
    r = _architekt(repo, "abschluss", "ok", "--weg", "openrouter",
                   umgebung=dict(SCHLUESSEL, ATTRAPPE_MODELL="lokal/qwen-72k"))
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Bestellt war OpenRouter" in r.stderr and "womöglich lief es lokal" in r.stderr, (
        r.stderr)
    assert _architekten(repo, 7)[0]["auth"] == "api", _ledger(repo)

# --- (2) BL-379: die Planung ist gebucht, gleich aus welchem Ordner -----------

def _bl379(tmp_path):
    """Plan von Kaskade 2 committet; die juengste Sitzung im Ordner des
    Projekts gehoert zur Kaskade 1 und steht dort im Ledger."""
    repo = h330._repo(tmp_path)
    heim = tmp_path / "heim"
    ordner = (heim / ".claude" / "projects"
              / kosten.projekt_ordnername(str(repo.resolve())))
    sitzung = h247._sitzung(ordner / "cccc0003-k1.jsonl", antworten=2)
    h247._alter(sitzung, 5 / 60)
    rc, out, err = h247._buchen(repo, heim, "10.0000", "--transkript", "cccc0003-k1",
                                kaskade="1")
    assert rc == 0, out + err
    return repo, heim, ordner


def _planung_anderswo(repo, heim, bis=None):
    """Die Planung von Kaskade 2 lief aus einem anderen Ordner (im Feld: aus
    dem Kit) und ist mit dem Pfad ihres Transkripts gebucht."""
    fremd = heim / ".claude" / "projects" / "-anderes-projekt" / "dddd0004-planung.jsonl"
    h247._sitzung(fremd, antworten=1)
    extra = ["--bis", bis] if bis else []
    rc, out, err = h247._buchen(repo, heim, "5.0000", "--transkript", str(fremd),
                                *extra, kaskade="2")
    assert rc == 0, out + err


def _start(repo, heim):
    return h330._voll(repo, TEAM_REDTEAM_FOCUS="Naht A", HOME=str(heim),
                      USERPROFILE=str(heim))


def _kaskade_pruefen(repo, heim, n="2"):
    return h247._cli(repo, heim, "sitzungen-pruefen", "--kaskade", n)


def test_die_planung_aus_einem_anderen_ordner_gilt_als_gebucht(tmp_path):
    repo, heim, _ = _bl379(tmp_path)
    _planung_anderswo(repo, heim)
    h330._git(repo, "add", "-A")
    h330._git(repo, "commit", "-qm", "ledger")
    rc, aus = _start(repo, heim)
    assert rc == 0, aus
    rc, out, err = _kaskade_pruefen(repo, heim)
    assert rc == 0, out + err
    assert "dddd0004" in out and "Kit-BL-379" in out, out


def test_eine_sitzung_unter_einer_anderen_kaskade_wird_nie_zum_buchen_vorgeschlagen(tmp_path):
    repo, heim, _ = _bl379(tmp_path)
    h330._git(repo, "add", "-A")
    h330._git(repo, "commit", "-qm", "ledger")
    rc, aus = _start(repo, heim)
    assert rc == 3, aus
    assert "unter Kaskade 1" in aus and "Kit-BL-379" in aus, aus
    assert "cccc0003-k1.jsonl --buchen" not in aus, (
        f"Die Startpruefung schlaegt vor, eine Sitzung der Kaskade 1 unter "
        f"Kaskade 2 zu buchen.\n{aus}")


def test_eine_planung_vor_dem_plan_commit_zaehlt_nicht(tmp_path):
    repo, heim, _ = _bl379(tmp_path)
    _planung_anderswo(repo, heim, bis=h247._zeit(30))
    h330._git(repo, "add", "-A")
    h330._git(repo, "commit", "-qm", "ledger")
    rc, aus = _start(repo, heim)
    assert rc == 3 and "unter Kaskade 1" in aus and "Kit-BL-379" in aus, aus


def test_ein_programmlauf_verdeckt_die_ungebuchte_sitzung_nicht(tmp_path):
    """Die Buchung eines Programmlaufs traegt keine Kennung — sie ist keine
    Architektenzeile ohne Kennung, in der eine Sitzung stecken koennte."""
    repo = h330._repo(tmp_path)
    heim = tmp_path / "heim"
    ordner = (heim / ".claude" / "projects"
              / kosten.projekt_ordnername(str(repo.resolve())))
    sitzung = h247._sitzung(ordner / "eeee0005-aushaertung.jsonl", antworten=2)
    h247._alter(sitzung, 5 / 60)
    kosten.akteur_abschluss(0.0, "produkt", "2", "architekt", "lokal",
                            notiz="Architekt lokal: plan", pfad=str(repo / ".budget-ledger"),
                            quelle={"logs": 1, "laeufe": [{"rolle": "architekt",
                                                           "verb": "plan", "weg": "lokal",
                                                           "sekunden": 12.0}]})
    h330._git(repo, "add", "-A")
    h330._git(repo, "commit", "-qm", "ledger")
    rc, aus = _start(repo, heim)
    assert rc == 3, aus
    assert "eeee0005-aushaertung" in aus and "NICHT gebucht" in aus, aus


# --- (3) Die Einstiege, auf beiden Bahnen -------------------------------------

def _projekt(tmp_path, bahn, werte):
    h354._bahn_bereit(bahn)
    endung = ".sh" if bahn == "bash" else ".ps1"
    if (not entrypoint_pfad(f"architekt{endung}").is_file()
            and entrypoint_pfad(f"ralph{endung}").is_file()):
        pytest.fail(f"architekt{endung} fehlt — der Einstieg des Architekten (Welle S4)")
    return _mit_attrappe(h354._projekt(tmp_path, bahn, ["architekt"], werte))


PROGRAMME = {"TEAM_PROGRAMM_PLAN": _befehl("plan", "ok"),
             "TEAM_PROGRAMM_AUSHAERTUNG": _befehl("aushaertung", "offen"),
             "TEAM_PROGRAMM_ABSCHLUSS": _befehl("abschluss", "ok")}


def _aufruf(bahn):
    return "./architekt.sh" if bahn == "bash" else r".\architekt.cmd"


@pytest.mark.parametrize("bahn", BAHNEN)
def test_entfernt_ist_claude_in_der_sitzung_und_der_einstieg_lehnt_ab(tmp_path, bahn):
    repo = _projekt(tmp_path, bahn, PROGRAMME)
    rc, aus = h3._lauf(repo, bahn, "architekt", "plan", AUFTRAG)
    assert rc == 2, f"{bahn}: Exit {rc}\n{aus}"
    assert "Claude in deiner Sitzung" in aus and "--lokal" in aus, aus
    assert not (repo / ".attrappe-architekt").exists(), f"{bahn}: Das Programm lief."
    assert not _ledger(repo)


@pytest.mark.parametrize("bahn", BAHNEN)
def test_plan_lokal_auf_zuruf(tmp_path, bahn):
    repo = _projekt(tmp_path, bahn, PROGRAMME)
    rc, aus = h3._lauf(repo, bahn, "architekt", "plan", AUFTRAG, "--lokal")
    assert rc == 0, f"{bahn}: Exit {rc}\n{aus}"
    assert (repo / PLAN8).is_file(), f"{bahn}: kein Plan.\n{aus}"
    assert "(Zuruf --lokal;" in aus, aus
    logs = list((repo / ".team-logs" / "architekt").glob("architekt-plan-lokal-*.json"))
    assert len(logs) == 1, aus
    assert not list((repo / ".team-logs").glob("*.json")), (
        "Die Logs des Architekten liegen neben denen der Rollen — der "
        "Rollenabschluss buchte sie ein zweites Mal.")
    z = _architekten(repo, 8)
    assert len(z) == 1 and z[0]["auth"] == "lokal", _ledger(repo)


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ein_programmweg_ohne_programm_endet_mit_2(tmp_path, bahn):
    repo = _projekt(tmp_path, bahn, {"TEAM_WEG_ARCHITEKT": "lokal"})
    rc, aus = h3._lauf(repo, bahn, "architekt", "plan", AUFTRAG)
    assert rc == 2 and "TEAM_PROGRAMM_PLAN ist leer" in aus, f"{bahn}: Exit {rc}\n{aus}"
    assert not (repo / ".attrappe-architekt").exists()


@pytest.mark.parametrize("bahn", BAHNEN)
def test_aushaertung_exit_7_ist_46_mit_der_meldung_der_werkbank(tmp_path, bahn):
    repo = _projekt(tmp_path, bahn, dict(PROGRAMME, TEAM_WEG_ARCHITEKT="lokal"))
    rc, aus = h3._lauf(repo, bahn, "architekt", "aushaertung", PLAN7)
    assert rc == 46, f"{bahn}: Exit {rc}\n{aus}"
    assert "Plan-Ordner fehlt in TEAM_PLAN_ORDNER_BESTAND" in aus, aus
    assert "(Konfiguration;" in aus, aus


@pytest.mark.parametrize("bahn", BAHNEN)
def test_abschluss_nimmt_ohne_plan_den_aktiven(tmp_path, bahn):
    repo = _projekt(tmp_path, bahn, dict(PROGRAMME, TEAM_WEG_ARCHITEKT="lokal"))
    rc, aus = h3._lauf(repo, bahn, "architekt", "abschluss")
    assert rc == 0, f"{bahn}: Exit {rc}\n{aus}"
    gerufen = (repo / ".attrappe-architekt").read_text(encoding="utf-8")
    assert gerufen.strip() == f"abschluss {PLAN7} ok", gerufen
    assert (repo / "plans" / "kaskade-7-abschluss.md").is_file()


@pytest.mark.parametrize("bahn", BAHNEN)
def test_ueber_openrouter_auf_zuruf(tmp_path, bahn):
    repo = _projekt(tmp_path, bahn, PROGRAMME)
    rc, aus = h3._lauf(repo, bahn, "architekt", "--openrouter", "plan", AUFTRAG, **SCHLUESSEL)
    assert rc == 0, f"{bahn}: Exit {rc}\n{aus}"
    gesehen = json.loads((repo / "notizen" / "umgebung.json").read_text(encoding="utf-8"))
    assert gesehen["WERKBANK_OPENROUTER"] == "1", gesehen
    assert _architekten(repo, 8)[0]["auth"] == "api", _ledger(repo)


@pytest.mark.parametrize("argumente,grund", [
    ((), "Aufruf:"),
    (("bauen", AUFTRAG), "unbekanntes Verb 'bauen'"),
    (("plan",), "plan braucht"),
    (("plan", AUFTRAG, "noch-eins"), "'noch-eins'"),
    (("plan", AUFTRAG, "--schnell"), "'--schnell'"),
    (("plan", AUFTRAG, "--lokal", "--openrouter"), "zwei Wege zugerufen"),
])
@pytest.mark.parametrize("bahn", BAHNEN)
def test_die_bedienung(tmp_path, bahn, argumente, grund):
    repo = _projekt(tmp_path, bahn, PROGRAMME)
    rc, aus = h3._lauf(repo, bahn, "architekt", *argumente)
    assert rc == 2 and grund in aus, f"{bahn}: Exit {rc}\n{aus}"
    assert not (repo / ".attrappe-architekt").exists()


@pytest.mark.parametrize("bahn", BAHNEN)
def test_die_hilfe_kommt_aus_dem_dateikopf(tmp_path, bahn):
    repo = _projekt(tmp_path, bahn, PROGRAMME)
    rc, aus = h3._lauf(repo, bahn, "architekt", "--hilfe")
    assert rc == 0, f"{bahn}: Exit {rc}\n{aus}"
    assert "architekt" in aus.splitlines()[0] or "architekt" in aus[:300], aus
    assert "TEAM_WEG_ARCHITEKT" in aus and "abschluss" in aus, aus


# --- (4) Die Regeln: Vorlage, Briefing, Konfiguration --------------------------

# Die Marke zusammengesetzt: Ausgeschrieben meldete Schritt 3 von
# kit-test.sh diese Datei als ungefuellten Platzhalter (Kit-BL-163). In einer
# Installation steht an ihrer Stelle die Endung der Bahn — das Briefing geht
# beim Installieren durch das Fuellen.
ENDUNGEN = ("".join(("{{", "ENDUNG", "}}")), ".sh", ".cmd")


def _planformat_ist_regel(name, text):
    assert "je Stufe genau einen `bauauftrag`-Zaun" in text, (
        f"{name}: Das Plan-Format des local kit ist keine Regel.")
    assert "`fokus`-Zaun" in text, name
    for verb in ("plan", "aushaertung", "abschluss"):
        assert any(f"architekt{e} {verb}" in text for e in ENDUNGEN), (
            f"{name}: Der Befehl architekt {verb} fehlt.")


def test_das_planformat_des_local_kit_ist_regel_im_briefing():
    briefing = kit_pfad("prompts", "rolle-architekt.md").read_text(encoding="utf-8")
    _planformat_ist_regel("Briefing", briefing)
    assert "TEAM_WEG_ARCHITEKT" in briefing and "Scharfschalt-Sequenz" in briefing


def test_das_planformat_des_local_kit_ist_regel_in_der_vorlage():
    vorlage = conftest.quelle("bootstrap/CLAUDE.md.vorlage").read_text(encoding="utf-8")
    _planformat_ist_regel("Vorlage", vorlage)


def test_die_vorlagen_der_konfiguration_tragen_den_weg_des_architekten():
    for vorlage in ("bash/entry/team.config.sh", "pwsh/entry/team.config.ps1"):
        text = conftest.quelle(vorlage).read_text(encoding="utf-8-sig")
        for name in ("TEAM_WEG_ARCHITEKT", "TEAM_PROGRAMM_PLAN",
                     "TEAM_PROGRAMM_AUSHAERTUNG", "TEAM_PROGRAMM_ABSCHLUSS"):
            assert name in text, f"{vorlage}: {name} fehlt"
        assert "plan {auftrag}" in text and "aushaertung {plan}" in text, vorlage


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
