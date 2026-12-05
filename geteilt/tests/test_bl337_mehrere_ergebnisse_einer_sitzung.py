#!/usr/bin/env python3
"""BL-337: Eine Hintergrundmeldung nach dem Stufenende ersetzte das Ergebnis
im Rollenlog — die CLI haelt die Sitzung bis zu zehn Minuten offen, und das Kit
sah nur ihre letzte Antwort.

WAS IM FELD PASSIERT IST (`Feld G`, 2026-10-17; `Feld H`, 2026-10-29)
    Ralph baute eine Stufe fertig, committete und quittierte. Ein Skript, das
    er per Heredoc gestartet hatte, kam nicht zurueck; das Bash-Werkzeug der
    CLI schob es nach 120 s in den Hintergrund. Die Sitzung wartete trotzdem
    auf den Task, bis die CLI ihn nach zehn Minuten stoppte, und beantwortete
    dessen Meldung als zweite Antwort. `claude -p --output-format json` gibt
    nur das LETZTE Ergebnisobjekt aus (`"result_index": 1`, `"num_turns": 1`):
    Das Promise stand nur im Log, weil die Rolle es zufaellig wiederholte, und
    der Bericht fuehrte die Stufe mit "1 Turns". Ist die spaete Antwort ein
    Fehler (etwa ein 429), galt der ganze Aufruf als gescheitert — und im Abo
    baute der API-Fallback die fertige Stufe ein zweites Mal.

WAS GEBAUT IST (Entscheid des Owners, 2026-12-04: wie empfohlen)
    `--output-format stream-json --verbose`; der Rohstrom liegt als `.jsonl`
    neben dem Log, nie als `*.json`. `kosten.py normalisieren` macht daraus
    das EINE Objekt: kumulative Felder (Kosten, modelUsage) aus dem letzten
    Ergebnis, Turns summiert, jedes Ergebnis in `team_ergebnisse`. Ein Promise
    in irgendeinem Ergebnis zaehlt; eine spaete Fehlerantwort nach einem
    Ergebnis mit Promise loest keinen Fallback aus. Die Praemisse aus BL-41
    ("headless kommt keine Benachrichtigung") ist im selben Bau korrigiert.

DIE ATTRAPPE bildet CLI 2.1.296 nach: bei `json` nur das letzte Ergebnis
    (`result_index` 1, `num_turns` 1, `total_cost_usd` 1.1271), bei
    `json --verbose` das Array, bei `stream-json --verbose` JSONL mit init,
    Ergebnis 0 (`STUFE_7_COMPLETE`, 23 Turns, 0.95) und Ergebnis 1. Sie ist ein
    Python-Skript hinter einem sh- bzw. ps1-Starter: dieselbe Antwort auf
    beiden Bahnen und ein echter Kindprozess. Unter Windows ist der Starter
    der pwsh-Bahn eine `.ps1`, kein `.cmd` — wie in BL-117 entschieden:
    `cmd.exe` zerlegt die Kommandozeile neu und schneidet einen mehrzeiligen
    Prompt an der ersten Zeile ab, samt allen Schaltern dahinter. Ralphs
    Briefing kam so als `-p "# Briefing — Ralph (Bau-Loop)"` an, ohne
    `--output-format` (Windows-Nachweis 2026-12-05, Stand 55ea8d2).
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import Ruf, RufCode, Variable, kit_pfad  # noqa: E402

KOSTEN_PY = kit_pfad("tools", "kosten.py")
for _tools in (Path(__file__).resolve().parents[2] / "geteilt" / "tools",
               kit_pfad("tools")):
    if _tools.is_dir():
        sys.path.insert(0, str(_tools))
        break
import kosten  # noqa: E402

WURZEL = Path(__file__).resolve().parents[2]

ERGEBNIS_0 = {"type": "result", "subtype": "success", "is_error": False,
              "num_turns": 23, "duration_ms": 1380000,
              "duration_api_ms": 900000, "total_cost_usd": 0.95,
              "result": "Stufe 7 gebaut und committet.\n"
                        "<promise>STUFE_7_COMPLETE</promise>",
              "modelUsage": {"claude-sonnet-5-5": {"costUSD": 0.95}}}
ERGEBNIS_1 = {"type": "result", "subtype": "success", "is_error": False,
              "num_turns": 1, "duration_ms": 3500, "duration_api_ms": 903500,
              "total_cost_usd": 1.1271, "result_index": 1,
              "result": "Der Hintergrundlauf wurde nach zehn Minuten "
                        "gestoppt; nichts weiter zu tun.",
              "modelUsage": {"claude-sonnet-5-5": {"costUSD": 1.1271}}}
SPAETER_429 = {"type": "result", "subtype": "success", "is_error": True,
               "num_turns": 1, "total_cost_usd": 1.1271, "result_index": 1,
               "api_error_status": 429,
               "result": "You've hit your session limit · resets 3pm"}
ERFOLG = {"type": "result", "subtype": "success", "is_error": False,
          "num_turns": 5, "total_cost_usd": 0.4,
          "result": "fertig <promise>STUFE_7_COMPLETE</promise>"}

ATTRAPPE = r'''
import json, os, sys
d = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
with open(os.path.join(d, "aufrufe"), "a", encoding="utf-8") as fh:
    fh.write(json.dumps(args) + "\n")
with open(os.path.join(d, "aufrufe"), encoding="utf-8") as fh:
    nummer = len(fh.read().splitlines())
with open(os.path.join(d, "umgebung-%d.json" % nummer), "w", encoding="utf-8") as fh:
    json.dump(dict(os.environ), fh)
modus = "api" if os.environ.get("ANTHROPIC_API_KEY") else "abo"
pfad = os.path.join(d, modus + ".json")
if not os.path.exists(pfad):
    pfad = os.path.join(d, "abo.json")
with open(pfad, encoding="utf-8") as fh:
    ergebnisse = json.load(fh)
def wert(name, vorgabe):
    return args[args.index(name) + 1] if name in args else vorgabe
form, sitzung = wert("--output-format", "text"), wert("--session-id", "?")
strom = [{"type": "system", "subtype": "init", "session_id": sitzung,
          "model": "claude-sonnet-5-5", "tools": ["Bash"]}]
for e in ergebnisse:
    strom.append({"type": "assistant", "session_id": sitzung, "message": {
        "content": [{"type": "text", "text": e.get("result", "")}]}})
    strom.append(dict(e, session_id=sitzung))
if form == "stream-json":
    if "--verbose" not in args:
        print("Error: When using --print, --output-format=stream-json "
              "requires --verbose", file=sys.stderr)
        sys.exit(1)
    for o in strom:
        print(json.dumps(o))
elif form == "json" and "--verbose" in args:
    print(json.dumps(strom))
elif form == "json":
    print(json.dumps(dict(ergebnisse[-1], session_id=sitzung)))
else:
    print(ergebnisse[-1].get("result", ""))
'''


def attrappe(ordner, schale, abo, api=None):
    """Die CLI-Attrappe: `abo` und `api` sind Listen von Ergebnisobjekten —
    die Ergebnisse EINER Sitzung, in ihrer Reihenfolge. Im Fallback (der
    Schluessel ist gesetzt) antwortet sie mit `api`. Sie haelt jeden Aufruf
    und ihre Umgebung fest (`aufrufe`, `umgebung-<n>.json`)."""
    ordner = Path(ordner)
    ordner.mkdir(parents=True, exist_ok=True)
    (ordner / "abo.json").write_text(json.dumps(abo), encoding="utf-8")
    if api is not None:
        (ordner / "api.json").write_text(json.dumps(api), encoding="utf-8")
    (ordner / "attrappe.py").write_text(ATTRAPPE, encoding="utf-8")
    python = Path(sys.executable)
    if not schale.ist_bash and os.name == "nt":
        # `& <pfad.ps1>` bindet die Argumente unveraendert (BL-117); ein
        # `.cmd` schnitte den mehrzeiligen Prompt ab (Modul-Docstring).
        stub = ordner / "claude.ps1"
        python_q = str(python).replace("'", "''")
        stub.write_text(f"& '{python_q}' (Join-Path $PSScriptRoot 'attrappe.py') @args\n"
                        "exit $LASTEXITCODE\n", encoding="utf-8-sig", newline="\n")
        return str(stub)
    stub = ordner / "claude"
    stub.write_text(f'#!/bin/sh\nexec "{python.as_posix()}" '
                    f'"$(dirname "$0")/attrappe.py" "$@"\n',
                    encoding="utf-8", newline="\n")
    stub.chmod(0o755)
    return stub.as_posix()


def aufrufe(ordner):
    """Je Aufruf der Attrappe seine Argumente, mit Leerzeichen verbunden —
    eine JSON-Zeile je Aufruf, auch wenn der Prompt Zeilen umbricht."""
    datei = Path(ordner) / "aufrufe"
    if not datei.is_file():
        return []
    return [" ".join(json.loads(z))
            for z in datei.read_text(encoding="utf-8").splitlines() if z]


def umgebung_des_aufrufs(ordner, nummer=1):
    """Die Umgebung, die die Attrappe bei ihrem <nummer>. Aufruf sah."""
    return json.loads((Path(ordner) / f"umgebung-{nummer}.json")
                      .read_text(encoding="utf-8"))


def repo_mit_bibliothek(tmp_path, schale):
    repo = tmp_path / "repo"
    (repo / "team" / "tools").mkdir(parents=True)
    schale.lib_kopieren(repo)
    shutil.copy(KOSTEN_PY, repo / "team" / "tools" / "kosten.py")
    (repo / ".team-logs").mkdir()
    return repo


def umgebung(tmp_path, cli, schluessel=False, **mehr):
    """Wie test_bl316: HOME und APPDATA zeigen in den Testordner — der echte
    Schluessel einer Maschine darf nie in einen Test geraten."""
    heim, appdata = tmp_path / "heim", tmp_path / "appdata"
    for ablage in (heim / ".config" / "claude-team", appdata / "claude-team"):
        ablage.mkdir(parents=True, exist_ok=True)
        if schluessel:
            (ablage / "api-key").write_text("sk-test-nur-fuer-die-attrappe\n",
                                            encoding="utf-8")
    werte = {"TEAM_CLAUDE_BIN": cli, "HOME": str(heim),
             "USERPROFILE": str(heim), "APPDATA": str(appdata),
             "AUTH_MODE": "abo", "TEAM_AUTH_USER": "abo",
             "TEAM_429_MAX_WARTEN": "0", "TEAM_429_MAX_RETRIES": "0"}
    werte.update(mehr)
    return werte


def team_claude(tmp_path, schale, abo, api=None, schluessel=False,
                danach=None):
    """team_claude mit der Attrappe; `danach(out)` liefert weitere Schritte,
    die nach dem Aufruf in DERSELBEN Shell laufen."""
    repo = repo_mit_bibliothek(tmp_path, schale)
    cli = attrappe(tmp_path / "cli", schale, abo, api)
    out = repo / ".team-logs" / "ralph-7.json"
    schritte = list(danach(out)) if danach else []
    r = schale.lauf([RufCode("team_claude", "ralph", "sonnet", str(out),
                             "prompt"), *schritte],
                    cwd=repo, lib=repo / "team" / schale.lib_name,
                    env=umgebung(tmp_path, cli, schluessel=schluessel))
    return r, out, tmp_path / "cli"


# --- Der Normalisierer, fuer beide Bahnen derselbe ---------------------------

def _normalisieren(tmp_path, roh_text, name="ralph-1"):
    roh = tmp_path / f"{name}.jsonl"
    log = tmp_path / f"{name}.json"
    roh.write_text(roh_text, encoding="utf-8")
    log.write_text('{"team_versuch": "abgebrochen"}', encoding="utf-8")
    r = subprocess.run([sys.executable, str(KOSTEN_PY), "normalisieren",
                        str(roh), str(log), "--rolle", "ralph"],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    return r, roh, log


def _strom(*ergebnisse):
    zeilen = [{"type": "system", "subtype": "init", "session_id": "s"}]
    for e in ergebnisse:
        zeilen += [{"type": "assistant", "message": {"content": []}}, e]
    return "".join(json.dumps(z) + "\n" for z in zeilen)


def test_der_strom_wird_ein_objekt_mit_jedem_ergebnis(tmp_path):
    """Kumulativ aus dem letzten, je Ergebnis summiert — und die Gegenprobe
    gegen Summieren: 0.95 + 1.1271 waere der doppelte Stufendeckel."""
    r, roh, log = _normalisieren(tmp_path, _strom(ERGEBNIS_0, ERGEBNIS_1))
    assert r.returncode == 0, r.stderr
    daten = json.loads(log.read_text(encoding="utf-8"))
    assert daten["total_cost_usd"] == 1.1271, (
        f"Die Kosten sind kumulativ — summiert verdoppeln sie TEAM_LAST_COST: "
        f"{daten['total_cost_usd']}")
    assert daten["modelUsage"] == ERGEBNIS_1["modelUsage"]
    assert daten["duration_api_ms"] == ERGEBNIS_1["duration_api_ms"]
    assert daten["num_turns"] == 24 and daten["duration_ms"] == 1383500
    assert daten["result"] == ERGEBNIS_1["result"], (
        "`result` bleibt das letzte Ergebnis — die Fehlerpruefungen lesen es")
    assert [e["num_turns"] for e in daten["team_ergebnisse"]] == [23, 1]
    assert "STUFE_7_COMPLETE" in daten["team_ergebnisse"][0]["result"]
    assert daten["team_spaete_antwort"] is True
    assert "Späte Antwort" in r.stderr and "Kit-BL-337" in r.stderr
    assert roh.is_file(), "Der Rohstrom bleibt als .jsonl neben dem Log."


def test_auch_das_array_aus_json_verbose(tmp_path):
    zeilen = [json.loads(z) for z in _strom(ERGEBNIS_0, ERGEBNIS_1).splitlines()]
    r, _, log = _normalisieren(tmp_path, json.dumps(zeilen))
    assert r.returncode == 0, r.stderr
    daten = json.loads(log.read_text(encoding="utf-8"))
    assert daten["num_turns"] == 24 and len(daten["team_ergebnisse"]) == 2


def test_das_einzelobjekt_geht_unveraendert_durch(tmp_path):
    """Die alte Form (Attrappen, aeltere CLI): byte-gleich, und keine
    Nebendatei bleibt liegen — wie das Umbenennen aus BL-326."""
    text = json.dumps({"subtype": "success", "is_error": False,
                       "result": "x", "total_cost_usd": 0.1})
    r, roh, log = _normalisieren(tmp_path, text)
    assert r.returncode == 0, r.stderr
    assert log.read_text(encoding="utf-8") == text
    assert not roh.exists()


def test_ein_strom_mit_einem_ergebnis_ist_dieses_ergebnis(tmp_path):
    r, _, log = _normalisieren(tmp_path, _strom(ERFOLG))
    assert r.returncode == 0, r.stderr
    assert json.loads(log.read_text(encoding="utf-8")) == ERFOLG
    assert "Späte Antwort" not in r.stderr


@pytest.mark.parametrize("text", [
    "", "kaputt{",
    json.dumps({"type": "system", "subtype": "init", "session_id": "s"}) + "\n",
    _strom()])
def test_ohne_ergebnis_wird_das_log_geleert(tmp_path, text):
    """Kein Ergebnis: Der Stub darf nicht stehen bleiben — er hiesse
    "abgebrochen". Leer schreibt team_versuch_melden den Ersatzzettel (BL-46).
    Eine einzelne init-Zeile ist auch lesbares JSON; als Log haette sie ohne
    is_error als Erfolg gegolten."""
    r, roh, log = _normalisieren(tmp_path, text)
    assert r.returncode == 3, r.stdout + r.stderr
    assert log.read_text(encoding="utf-8") == ""
    assert roh.is_file()


def test_ablehnungen_aus_jedem_ergebnis(tmp_path):
    """BL-292/BL-319 lesen `permission_denials` — eine Ablehnung aus dem
    ersten Ergebnis darf nicht mit ihm verschwinden."""
    a = dict(ERGEBNIS_0, permission_denials=[{"tool_name": "Write",
                                              "tool_use_id": "t1"}])
    b = dict(ERGEBNIS_1, permission_denials=[{"tool_name": "Read",
                                              "tool_use_id": "t2"}])
    _, _, log = _normalisieren(tmp_path, _strom(a, b))
    daten = json.loads(log.read_text(encoding="utf-8"))
    assert [d["tool_use_id"] for d in daten["permission_denials"]] == ["t1", "t2"]


def test_die_abdeckungszeilen_aus_jedem_ergebnis(tmp_path):
    """BL-299: Ein Sweep, der nach seinen Abdeckungszeilen noch auf eine
    Hintergrundmeldung antwortete, verlor sie sonst aus dem Bericht."""
    logs = tmp_path / ".team-logs"
    logs.mkdir()
    a = dict(ERGEBNIS_0, result="ABDECKUNG 1: geprüft, ohne Befund\n"
                                "<promise>REDTEAM_SWEEP_COMPLETE</promise>")
    _normalisieren(logs, _strom(a, ERGEBNIS_1), name="harry-1")
    r = subprocess.run([sys.executable, str(KOSTEN_PY), "abdeckung",
                        str(logs)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    assert "ABDECKUNG 1: geprüft, ohne Befund" in r.stdout, r.stdout + r.stderr


def test_der_rohstrom_zieht_beim_archivieren_mit(tmp_path):
    logs = tmp_path / ".ralph-logs"
    logs.mkdir()
    _normalisieren(logs, _strom(ERGEBNIS_0, ERGEBNIS_1), name="stufe-7")
    kosten._archiviere_dateien([str(logs / "stufe-7.json")])
    assert sorted(p.name for p in (logs / "archiv").iterdir()) == [
        "stufe-7.json", "stufe-7.jsonl"]
    assert not list(logs.glob("stufe-7*"))


def test_der_normalisierer_steht_in_der_hilfe():
    assert "normalisieren" in kosten.VERBEN


# --- team_claude, auf beiden Bahnen -------------------------------------------

def test_die_cli_bekommt_stream_json(tmp_path, schale):
    r, out, cli = team_claude(tmp_path, schale, [ERGEBNIS_0, ERGEBNIS_1])
    assert r.returncode == 0, r.stdout + r.stderr
    erster = aufrufe(cli)[0]
    assert "--output-format stream-json" in erster and "--verbose" in erster, (
        f"{schale.name}: Der Aufruf liefert nur das letzte Ergebnis: {erster}")


def test_das_promise_im_ersten_ergebnis_zaehlt(tmp_path, schale):
    """(a) Der Feldfall: Das Promise steht im ersten Ergebnis, das letzte ist
    die Antwort auf die Hintergrundmeldung. Vorher: kein Promise."""
    r, out, _ = team_claude(
        tmp_path, schale, [ERGEBNIS_0, ERGEBNIS_1],
        danach=lambda out: [Ruf("team_promise_in", str(out),
                                "STUFE_7_COMPLETE")])
    assert r.returncode == 0, (
        f"{schale.name}: Das Promise aus dem ersten Ergebnis zaehlt nicht:\n"
        f"{r.stdout}{r.stderr}")


def test_die_kosten_bleiben_kumulativ(tmp_path, schale):
    """(b) TEAM_LAST_COST ist 1.1271, nicht 2.0771 — die Gegenprobe gegen
    Summieren. Vorher gruen, bleibt gruen."""
    r, _, _ = team_claude(tmp_path, schale, [ERGEBNIS_0, ERGEBNIS_1],
                          danach=lambda out: [Variable("TEAM_LAST_COST")])
    assert r.returncode == 0, r.stderr
    assert abs(float(r.stdout.strip().splitlines()[-1]) - 1.1271) < 1e-9, r.stdout


def test_das_turn_profil_summiert_und_benennt_die_spaete_antwort(tmp_path,
                                                                 schale):
    """(c) „24 Turns" und der Merker. Vorher: „1 Turns", ohne Hinweis."""
    r, out, _ = team_claude(tmp_path, schale, [ERGEBNIS_0, ERGEBNIS_1])
    assert r.returncode == 0, r.stderr
    profil = subprocess.run([sys.executable, str(KOSTEN_PY), "turns",
                             str(out.parent)], capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    assert "24 Turns" in profil.stdout, profil.stdout
    assert "später Antwort" in profil.stdout and "Kit-BL-337" in profil.stdout
    assert sorted(p.name for p in out.parent.glob("*.json")) == [out.name], (
        "Der Rohstrom liegt als *.json — kosten.py laese ihn als Kostenlog.")
    assert (out.parent / "ralph-7.jsonl").is_file()


def test_eine_spaete_fehlerantwort_nach_dem_promise_loest_keinen_fallback_aus(
        tmp_path, schale):
    """(e) Entscheid des Owners. Vorher: Der Aufruf galt als gescheitert, und
    der API-Fallback baute die fertige Stufe ein zweites Mal (2 Aufrufe)."""
    r, out, cli = team_claude(tmp_path, schale, [ERGEBNIS_0, SPAETER_429],
                              api=[ERFOLG], schluessel=True)
    assert len(aufrufe(cli)) == 1, (
        f"{schale.name}: Der Fallback lief — die quittierte Stufe wird ein "
        f"zweites Mal gebaut:\n{r.stdout}{r.stderr}")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Späte Fehlerantwort" in r.stderr and "Kit-BL-337" in r.stderr


def test_ohne_promise_bleibt_der_fallback(tmp_path, schale):
    """Gegenrichtung: Die Regel gilt nur NACH einem Ergebnis mit Promise."""
    ohne = dict(ERGEBNIS_0, result="Ich warte auf den Hintergrundlauf.")
    r, out, cli = team_claude(tmp_path, schale, [ohne, SPAETER_429],
                              api=[ERFOLG], schluessel=True)
    assert len(aufrufe(cli)) == 2, r.stdout + r.stderr


# --- Ralph, am lebenden Objekt (d) -------------------------------------------

def test_ralph_quittiert_mit_dem_promise_aus_dem_ersten_ergebnis(tmp_path,
                                                                schale):
    """Wie test_bl41: der Entrypoint mit der Attrappe. Exit 0, der Zustand
    rueckt vor, keine Selbstpruefung. Vorher sah Ralph nur die spaete Antwort
    und landete im Pfad ohne Quittung."""
    import test_bl301_stufe_ohne_planblock as h301
    erstes = dict(ERGEBNIS_0, result="Stufe 33 gebaut.\n"
                                     "<promise>STUFE_33_COMPLETE</promise>")
    cli = attrappe(tmp_path / "cli", schale, [erstes, ERGEBNIS_1])
    repo, falle = h301._projekt(tmp_path, schale, 33, cli=cli)
    r = h301._ralph(repo, schale, falle)
    ausgabe = r.stdout + r.stderr
    assert r.returncode == 0, ausgabe
    assert (repo / ".ralph-state").read_text(encoding="utf-8").strip() == "34"
    assert "Promise erhalten" in ausgabe, ausgabe
    assert "QUITTUNG FEHLT" not in ausgabe and "Selbstprüfung" not in ausgabe


# --- Die Praemisse aus BL-41, korrigiert (Entscheid des Owners) ---------------

ALTE_PRAEMISSE = ("es kommt keine Benachrichtigung",
                  "kommt keine Benachrichtigung",
                  "den es headless nicht gibt",
                  "den es im headless-Betrieb nicht gibt",
                  "kommt die Benachrichtigung **nie**")


@pytest.mark.parametrize("baustein", ["SMOKE_ZEILE", "SMOKE_SUFFIX"])
def test_der_laufzeit_baustein_sagt_was_die_cli_tut(tmp_path, schale,
                                                    baustein):
    r = schale.lauf(Variable(baustein), cwd=WURZEL,
                    env={"TEAM_SMOKE_TEST": "pytest -q"})
    assert r.returncode == 0, r.stderr
    text = r.stdout
    assert not [s for s in ALTE_PRAEMISSE if s in text], (
        f"{baustein} traegt noch die Praemisse aus BL-41:\n{text}")
    assert "zehn Minuten" in text and "Kit-BL-337" in text, text


@pytest.mark.parametrize("rolle", ["ralph", "harry", "marv", "axel"])
def test_das_briefing_sagt_was_die_cli_tut(rolle):
    pfad = kit_pfad("prompts", f"rolle-{rolle}.md")
    if not pfad.is_file():
        pytest.skip("Briefings liegen hier nicht")
    text = pfad.read_text(encoding="utf-8")
    absatz = text[text.index("**Lange Befehle laufen im VORDERGRUND**"):]
    absatz = absatz[:absatz.index("\n\n")]
    assert not [s for s in ALTE_PRAEMISSE if s in absatz], absatz
    assert "zehn Minuten" in absatz and "`Kit-BL-337`" in absatz, absatz


def test_die_meldung_des_vierten_ausgangs_sagt_was_die_cli_tut(schale):
    text = schale.kit_lib.read_text(encoding="utf-8-sig")
    rumpf = text[text.index("STUFE FERTIG, QUITTUNG FEHLT"):][:900]
    assert "den es headless nicht gibt" not in rumpf, rumpf
    assert "zehn Minuten" in rumpf, rumpf


@pytest.mark.parametrize("datei", ["README.md", "bootstrap/CLAUDE.md.vorlage",
                                   "doku/faq.md", "doku/anhang-a.md"])
def test_die_doku_sagt_was_die_cli_tut(datei):
    # Nur im Kit: In einer Installation laege hier die README des PROJEKTS
    # (BL-307) — die Vorlage ist das Kennzeichen der Kit-Ablage.
    if not (WURZEL / "bootstrap" / "CLAUDE.md.vorlage").is_file():
        pytest.skip("Die Doku des Kits liegt nur im Kit.")
    pfad = WURZEL / datei
    if not pfad.is_file():
        pytest.skip(f"{datei} liegt nur im Kit")
    text = re.sub(r"\s+", " ", pfad.read_text(encoding="utf-8-sig"))
    alt = [s for s in ALTE_PRAEMISSE + ("headless kommt die Benachrichtigung nie",)
           if s in text]
    assert not alt, f"{datei} traegt noch die Praemisse aus BL-41: {alt}"


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
