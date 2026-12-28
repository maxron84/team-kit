#!/usr/bin/env python3
"""BL-362 und BL-370: was die Rolle von der Sitzung erbt, die sie startet.

BL-362 — WAS IM FELD PASSIERT IST (`Feld H`, 2026-10-31)
    Der Architekt startete die Vollautomatik aus seiner interaktiven Sitzung
    (die CLI in der IDE gebuendelt). Jede Rolle lief mit gut einem Dutzend
    CLAUDE*-Namen dieser Sitzung: Kennung, Nachrichtenkanal samt Token,
    Denkaufwand, Einstiegspunkt. Was eine verschachtelte CLI daraus macht,
    haengt an ihrer Version — der geerbte Einstiegspunkt allein macht aus
    einem Rollenlauf im Transkript eine IDE-Sitzung (BL-272).
    Entscheid des Owners (2026-12-04): eine FESTE Liste der Sitzungsvariablen,
    nachgemessen an `env` einer echten Sitzung (CLI 2.1.332, 17 Namen;
    CLI 2.1.358, 2026-12-28, vier neue, BL-687),
    entfernt nur fuer den Aufruf der CLI; `team-status` warnt einmal.

BL-370 — WAS IM FELD PASSIERT IST (`Feld I`, 2026-11-06)
    Die CLI laedt den Index ihrer Auto-Memory in jede Sitzung im Projektordner,
    headless wie interaktiv. Ein Fund zitierte eine Notiz des Architekten als
    "Entscheid des Stakeholders", eine andere erlaubte, was der Plan den
    Rollen verbietet. Gebaut: `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` fuer den
    Aufruf beider Bahnen, und der Satz in der Regeldatei. Die Attrappe belegt
    nur, dass die Variable gesetzt ist — dass die CLI sie befolgt, ist einmal
    von Hand an der echten CLI belegt (Archiv, BL-370).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import (BASH, RufCode, entrypoint_pfad, kit_pfad,  # noqa: E402
                      ueberspringe_ohne_bahn, verlange_bash, verlange_pwsh)
import test_bl337_mehrere_ergebnisse_einer_sitzung as h337  # noqa: E402

WURZEL = Path(__file__).resolve().parents[2]

# Gemessen an `env` einer echten Sitzung (CLI 2.1.332 in der IDE, 2026-12-05,
# die Bau-Sitzung dieses Eintrags) — dieselben 17 wie bei der Triage. Mit
# CLI 2.1.358 (2026-12-28, BL-687) kamen vier dazu; die 17 stehen weiter da.
GEMESSEN = ("CLAUDECODE", "CLAUDE_AGENT_SDK_VERSION",
            "CLAUDE_CODE_CHILD_NOTES_DIR", "CLAUDE_CODE_CHILD_SESSION",
            "CLAUDE_CODE_EMIT_STARTUP_TIMING",
            "CLAUDE_CODE_ENABLE_SDK_FILE_CHECKPOINTING",
            "CLAUDE_CODE_ENABLE_TASKS", "CLAUDE_CODE_ENTRYPOINT",
            "CLAUDE_CODE_EXECPATH",
            "CLAUDE_CODE_HOST_HONORS_DEFAULT_TO_NO_IN_CHROME",
            "CLAUDE_CODE_HOST_HONORS_DEFAULT_TO_NO_IN_DIFF",
            "CLAUDE_CODE_MESSAGING_SOCKET", "CLAUDE_CODE_MESSAGING_TOKEN",
            "CLAUDE_CODE_PERSONS_COREDUMP_FILTER",
            "CLAUDE_CODE_QUESTION_PREVIEW_FORMAT",
            "CLAUDE_CODE_SESSION_ATTENDED", "CLAUDE_CODE_SESSION_ID",
            "CLAUDE_CODE_STARTER_READS_FOLDER_SETTINGS",
            "CLAUDE_CODE_STARTUP_FAILURE_RESULTS", "CLAUDE_EFFORT",
            "CLAUDE_PID")
# Die Namen aus der Meldung — mindestens diese stehen auf der Liste.
AUS_DER_MELDUNG = ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT",
                   "CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_CHILD_SESSION",
                   "CLAUDE_CODE_MESSAGING_SOCKET",
                   "CLAUDE_CODE_MESSAGING_TOKEN", "CLAUDE_EFFORT", "CLAUDE_PID")
# Gewollt — sie duerfen NIE auf die Liste.
GEWOLLT = ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_USE_BEDROCK",
           "CLAUDE_CODE_DISABLE_AUTO_MEMORY")


def _liste(lib_text, bash):
    """Die feste Liste, so wie sie in der Bibliothek steht."""
    if bash:
        block = re.search(r"^TEAM_SITZUNGSVARIABLEN=\((.*?)^\)", lib_text,
                          re.S | re.M)
        return block.group(1).split() if block else []
    block = re.search(r"^\$TEAM_SITZUNGSVARIABLEN = @\((.*?)^\)", lib_text,
                      re.S | re.M)
    return re.findall(r"'([A-Z_]+)'", block.group(1)) if block else []


def _listen():
    bash = kit_pfad("lib.sh")
    pwsh = kit_pfad("lib.psm1")
    return (_liste(bash.read_text(encoding="utf-8"), True) if bash.is_file() else None,
            _liste(pwsh.read_text(encoding="utf-8-sig"), False) if pwsh.is_file() else None)


def test_die_liste_steht_in_beiden_bahnen_gleich():
    bash, pwsh = _listen()
    if bash is None or pwsh is None:
        pytest.skip("beide Bibliotheken liegen nur im Kit oder in einer "
                    "zweibahnigen Installation")
    assert bash and bash == pwsh, (bash, pwsh)


def test_die_liste_traegt_die_meldung_und_nichts_gewolltes():
    for liste in _listen():
        if liste is None:
            continue
        assert sorted(liste) == sorted(GEMESSEN), liste
        assert not [n for n in AUS_DER_MELDUNG if n not in liste], liste
        assert not [n for n in GEWOLLT if n in liste], (
            "Eine gewollte Einstellung steht auf der Entfernliste — BL-370 "
            f"setzt CLAUDE_CODE_DISABLE_AUTO_MEMORY selbst: {liste}")


# Kein Wert mit fuehrendem `/`: Git Bash (MSYS) schreibt ihn fuer ein natives
# Windows-Programm in einen Windows-Pfad um (`/gewollt/konfig` kam als
# `C:/Program Files/Git/gewollt/konfig` an — Windows-Nachweis 2026-12-05,
# Stand 55ea8d2). Auf dem Weg zur echten CLI ist das gewollt; der Vergleich
# hier prueft nur, dass der Wert ueberhaupt ankommt.
GEWOLLTES_KONFIG = "gewollt-konfig"


def _sitzung():
    """Eine Umgebung wie die einer IDE-Sitzung: alle 21 Namen, dazu die
    gewollten Einstellungen."""
    liste = GEMESSEN
    werte = {name: f"aus-der-sitzung-{i}" for i, name in enumerate(liste)}
    werte.update(CLAUDE_CONFIG_DIR=GEWOLLTES_KONFIG,
                 CLAUDE_CODE_USE_BEDROCK="1",
                 CLAUDE_CODE_DISABLE_AUTO_MEMORY="0")
    return liste, werte


class _Danach:
    """Druckt nach dem Aufruf, was der AUFRUFER noch traegt — ohne den
    Exit-Code von team_claude zu ueberschreiben."""

    def __init__(self, *namen):
        self.namen = namen

    def bash(self):
        return "".join(f'echo "DANACH {n}=${{{n}-<fehlt>}}"\n'
                       for n in self.namen)

    def pwsh(self):
        return "".join(
            f"$w = [Environment]::GetEnvironmentVariable('{n}'); "
            f"if ($null -eq $w) {{ $w = '<fehlt>' }}; "
            f"[Console]::Out.WriteLine(\"DANACH {n}=$w\")\n"
            for n in self.namen)


def _aufruf(tmp_path, schale, abo, api=None, schluessel=False):
    liste, sitzung = _sitzung()
    repo = h337.repo_mit_bibliothek(tmp_path, schale)
    cli = h337.attrappe(tmp_path / "cli", schale, abo, api)
    out = repo / ".team-logs" / "harry-1.json"
    namen = (*liste, *GEWOLLT)
    r = schale.lauf([RufCode("team_claude", "harry", "sonnet", str(out),
                             "prompt"), _Danach(*namen)],
                    cwd=repo, lib=repo / "team" / schale.lib_name,
                    env=h337.umgebung(tmp_path, cli, schluessel=schluessel,
                                      **sitzung))
    return r, liste, sitzung, tmp_path / "cli"


def test_die_cli_sieht_die_sitzungsvariablen_nicht(tmp_path, schale):
    """Die Namen der Sitzung fehlen im Kind, die gewollten bleiben — und die
    Rolle sieht die geerbte Kennung nicht mehr (aus BL-359: smoke_warten.py
    waehlt in der Rolle nach CLAUDE_CODE_SESSION_ID; die eigene setzt ihr die
    echte CLI). Der AUFRUFER traegt danach wieder alle — pwsh sichert,
    entfernt und setzt im `finally` zurueck, bash laesst ihn in der Subshell
    unberuehrt. Vorher: alle im Kind."""
    r, liste, sitzung, cli = _aufruf(tmp_path, schale, [h337.ERFOLG])
    assert r.returncode == 0, r.stdout + r.stderr
    kind = h337.umgebung_des_aufrufs(cli)
    geerbt = sorted(n for n in liste if n in kind)
    assert not geerbt, (
        f"{schale.name}: Die Rolle erbt die Sitzungsvariablen des Aufrufers: "
        f"{geerbt}")
    assert kind.get("CLAUDE_CONFIG_DIR") == GEWOLLTES_KONFIG
    assert kind.get("CLAUDE_CODE_USE_BEDROCK") == "1"
    danach = dict(z[len("DANACH "):].split("=", 1)
                  for z in r.stdout.splitlines() if z.startswith("DANACH "))
    fehlt = {n: danach.get(n) for n, w in sitzung.items() if danach.get(n) != w}
    assert not fehlt, f"{schale.name}: Der Aufrufer hat verloren: {fehlt}"


def test_die_cli_laeuft_ohne_auto_memory(tmp_path, schale):
    """BL-370: auch gegen eine anderslautende Einstellung des Aufrufers."""
    r, _, _, cli = _aufruf(tmp_path, schale, [h337.ERFOLG])
    assert r.returncode == 0, r.stdout + r.stderr
    kind = h337.umgebung_des_aufrufs(cli)
    assert kind.get("CLAUDE_CODE_DISABLE_AUTO_MEMORY") == "1", (
        f"{schale.name}: Der Rollenlauf laedt die Auto-Memory des "
        f"Architekten: {kind.get('CLAUDE_CODE_DISABLE_AUTO_MEMORY')!r}")
    # BL-706: Kein Testlauf mehr im Hintergrund, die CLI selbst laesst ihn nicht zu.
    assert kind.get("CLAUDE_CODE_DISABLE_BACKGROUND_TASKS") == "1", schale.name
    assert "BASH_MAX_TIMEOUT_MS" not in kind, "erst wenn die Suite laenger als zehn Minuten brauchen darf"


def test_der_api_schluessel_kommt_im_fallback_an(tmp_path, schale):
    """Den Schluessel stellt der Aufrufer voran — die Entfernung darf diesen
    Weg nicht beruehren."""
    fehler = {"type": "result", "subtype": "success", "is_error": True,
              "num_turns": 2, "total_cost_usd": 0.1,
              "result": "Request timed out after 600s"}
    r, liste, _, cli = _aufruf(tmp_path, schale, [fehler], api=[h337.ERFOLG],
                               schluessel=True)
    assert len(h337.aufrufe(cli)) == 2, r.stdout + r.stderr
    kind = h337.umgebung_des_aufrufs(cli, 2)
    assert kind.get("ANTHROPIC_API_KEY") == "sk-test-nur-fuer-die-attrappe"
    assert not [n for n in liste if n in kind], kind


# --- team-status warnt einmal (BL-362) ----------------------------------------

def _status(tmp_path, bahn, claudecode):
    import test_bl143_architekt_bucht_abo as h143
    ueberspringe_ohne_bahn(bahn)
    if bahn == "bash":
        verlange_bash()
    else:
        verlange_pwsh()
    repo = h143._fixture_bahn(tmp_path, bahn)
    import os
    umgebung = dict(os.environ)
    umgebung.pop("CLAUDECODE", None)
    if claudecode:
        umgebung["CLAUDECODE"] = "1"
    befehl = ([BASH, "./team-status.sh"] if bahn == "bash" else
              ["pwsh", "-NoProfile", "-NonInteractive", "-File",
               str(repo / "team-status.ps1")])
    return subprocess.run(befehl, cwd=repo, env=umgebung, capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          stdin=subprocess.DEVNULL, timeout=120)


@pytest.mark.parametrize("bahn", ("bash", "pwsh"))
def test_team_status_nennt_die_sitzung(tmp_path, bahn):
    r = _status(tmp_path, bahn, claudecode=True)
    zeilen = [z for z in r.stdout.splitlines() if "Kit-BL-362" in z]
    assert len(zeilen) == 1, (
        f"{bahn}: team-status sagt nicht, dass es in einer Claude-Code-"
        f"Sitzung laeuft:\n{r.stdout}{r.stderr}")
    assert "CLAUDECODE" in zeilen[0]


@pytest.mark.parametrize("bahn", ("bash", "pwsh"))
def test_team_status_schweigt_ohne_sitzung(tmp_path, bahn):
    r = _status(tmp_path, bahn, claudecode=False)
    assert r.stdout.strip(), r.stderr
    assert "Kit-BL-362" not in r.stdout, r.stdout


# --- BL-370: der Satz der Regeldatei -----------------------------------------

def test_die_regeldatei_sagt_dass_die_auto_memory_keine_quelle_ist():
    pfad = WURZEL / "bootstrap" / "CLAUDE.md.vorlage"
    if not pfad.is_file():
        pytest.skip("Die Regeldatei-VORLAGE liegt nur im Kit.")
    text = pfad.read_text(encoding="utf-8")
    punkt1 = text[text.index("1. **Fund ins Beutebuch**"):
                  text.index("2. **Pflicht: `Reproducer-Test`-Zeile setzen**")]
    punkt1 = re.sub(r"\s+", " ", punkt1)
    for teil in ("**Notizen aus der Auto-Memory sind keine Quelle**",
                 "`Kit-BL-370`", "versionierte Stelle",
                 "eine Erlaubnis gilt nur, wenn sie im Prompt steht"):
        assert teil in punkt1, f"Punkt 1 des Beutezug-Dreisatzes: {teil!r} fehlt"


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
