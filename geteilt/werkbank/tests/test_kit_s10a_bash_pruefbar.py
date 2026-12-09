"""Skizze H, Welle S10a (BL-400, BL-401, BL-402): Bash prüfbar — was der erste Plan in Bash in `Feld J` zeigte.

DER ANLASS (2026-12-09)
    Der erste Plan in Bash (Kaskade 1, lokal, Exit 0) ließ sich nicht bauen. Die Tests der Stufen 2 und 3 luden
    status.sh mit source, um eine Funktion zu rufen, und ab Stufe 4 lief dabei der ganze Startblock mit; die Tests
    lasen teils die echte Maschine. Die Vorgabe des apt-Befehls stand samt Umleitung in einer Zeichenkette
    (APT_UPDATES_CMD="...apt list --upgradable 2>/dev/null", gerufen als $APT_UPDATES_CMD), und apt endete mit
    Exit 100. Der Owner, wörtlich: „Kit verbessern, neu planen (Recommended)“.

WAS HIER GEPRUEFT WIRD
    (1) Der Startblock im Wächter: Jedes Beispiel der Karten mit Funktionen und Startblock trägt ihn, die Vorgabe der
        Vorlage verlangt ihn, und ein geladenes Skript läuft nicht, ein gestartetes schon.
    (2) Keine Befehle in Zeichenketten: vorlage_lesen weist eine ungequotete Variable als Befehl ab (auch hinter
        LC_ALL=C, in $(…), nach | und &&) und lässt "$APT" list … und den Text eines Heredocs durch; die Vorgabe
        nennt die Regel.
    (3) Der Testschreiber: Die Vorgabe für Bash sagt, wie ein Baustein (laden, Funktion rufen) und der Ablauf (als
        Prozess) geprüft werden, jede Quelle als Attrappe; seine Anfrage trägt die Karte „Tests mit pytest“ und
        passende weitere, in Python ebenso.
"""
import shutil
import subprocess
from pathlib import Path

import pytest

import abnahmetest
import bashteile
import planer
import wege
import wissen

BASH = wege.SPRACHEN["bash"]
Z = "`" * 3
MIT_BASH = pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")


def _bash_beispiele():
    for k in wissen.index("bash"):
        for i, (zaun, code) in enumerate(wissen.codebloecke(wissen.lesen("bash", k)), 1):
            if zaun == "bash":
                yield f"{k.datei}#{i}", code


# --- (1) der Startblock im Wächter ------------------------------------------------------------------------------

@pytest.mark.parametrize("name, code", [pytest.param(n, c, id=n) for n, c in _bash_beispiele()])
def test_jedes_beispiel_mit_funktionen_hat_den_startblock_im_waechter(name, code):
    teile = bashteile.teile(code)
    if not any(t.art == "funktion" for t in teile):
        pytest.skip("ein Ausschnitt ohne Funktion")
    start = [t for t in teile if t.art == "start"]
    if not start:
        pytest.skip("ohne Startblock")
    erste = next(z for z in start[0].zeilen if z.strip())
    assert erste == bashteile.WAECHTER, f"{name}: {erste}"


def test_die_vorgabe_der_vorlage_verlangt_den_waechter_und_nur_das_programm_in_der_variable():
    vorgabe = planer.vorgaben(BASH)["vorlage"]
    assert bashteile.WAECHTER in vorgabe
    assert "nur das Programm" in vorgabe and '"$APT" list --upgradable 2>/dev/null' in vorgabe


@MIT_BASH
def test_ein_geladenes_skript_laeuft_nicht_ein_gestartetes_schon(tmp_path):
    (code,) = [c for n, c in _bash_beispiele() if n.startswith("geruest.md")]
    skript = tmp_path / "werkzeug.sh"
    skript.write_text(code, encoding="utf-8")
    geladen = subprocess.run(["bash", "-c", 'source "$1" && declare -F version', "_", str(skript)],
                             capture_output=True, text=True, timeout=30)
    assert (geladen.returncode, geladen.stdout.strip()) == (0, "version"), geladen.stderr
    gestartet = subprocess.run(["bash", str(skript), "--hilfe"], capture_output=True, text=True, timeout=30)
    assert gestartet.returncode == 0 and "Aufruf:" in gestartet.stdout, gestartet.stderr


# --- (2) keine Befehle in Zeichenketten -------------------------------------------------------------------------

def _vorlage(code):
    return f"**Umsetzung:** neu.\n\n{Z}bash\n#!/usr/bin/env bash\nset -euo pipefail\n\n{code}{Z}\n"


@MIT_BASH
@pytest.mark.parametrize("zeile", ['    $CMD\n', '    LC_ALL=C $CMD 2>/dev/null\n', '    x="$($CMD)"\n',
                                   '    echo a | ${CMD}\n', '    true && $CMD --version\n'])
def test_eine_ungequotete_variable_als_befehl_ist_nicht_in_form(zeile):
    code = f'CMD="${{WERKZEUG_CMD:-apt list --upgradable 2>/dev/null}}"\n\nf() {{\n{zeile}}}\n'
    with pytest.raises(planer.NichtInForm, match=r"\$CMD steht ungequotet als Befehl"):
        planer.vorlage_lesen(_vorlage(code), True, BASH)


@MIT_BASH
def test_das_programm_gequotet_ein_argument_und_ein_heredoc_sind_in_form():
    code = ('APT="${WERKZEUG_APT:-apt}"\n\nf() {\n    LC_ALL=C "$APT" list --upgradable 2>/dev/null\n'
            '    echo $APT\n    cat <<EOF\n$APT\nEOF\n}\n')
    assert planer.vorlage_lesen(_vorlage(code), True, BASH).startswith("**Umsetzung:**")
    assert bashteile.befehle_in_variablen(code) == []


# --- (3) der Testschreiber --------------------------------------------------------------------------------------

def test_die_vorgabe_des_testschreibers_sagt_wie_baustein_und_ablauf_geprueft_werden():
    vorgabe = abnahmetest.AUFTRAG_TEST_BASH
    assert 'source "$1"' in vorgabe and "der Startblock läuft dabei nicht" in vorgabe
    assert "jede Quelle, die das Skript liest oder ruft" in vorgabe and "nie die echte Maschine" in vorgabe


class _Sitzung:
    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, name):
        return 0.0


def _schreiber(tmp_path, monkeypatch, stack, datei, aufgabe):
    w = tmp_path / "w"
    (w / "plans").mkdir(parents=True)
    (w / "werkbank.toml").write_text(f'[techstack]\nstack = "{stack}"\n', encoding="utf-8")
    plan = "plans/team-kaskade-9-probe.md"
    (w / plan).write_text(f"# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n\n---\n\n## Stufe 1 — Eins\n\n"
                          f"{aufgabe}\n\n{Z}bauauftrag\nneu: {datei}\nabnahme: tests/test_eins.py\n{Z}\n",
                          encoding="utf-8")
    gesehen = {}

    def schreiben(url, modell, anfrage, **kw):
        gesehen["anfrage"] = anfrage
        return {"text": "def test_eins():\n    assert True\n", "fehler": [], "versuche": 1, "prompt_token": 1,
                "ausgabe_token": 1, "denk_token": 0, "einlesen_s": 0.0, "erzeugen_s": 0.0}

    monkeypatch.setattr(abnahmetest.lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(abnahmetest, "test_schreiben", schreiben)
    erg = abnahmetest.abnahme_lokal(w, plan, 1, zusatz="=== ZUSATZ ===\n")
    assert erg["code"] == 0, erg
    return gesehen["anfrage"]


def test_der_testschreiber_bekommt_die_karte_zu_den_tests_und_passende(tmp_path, monkeypatch):
    anfrage = _schreiber(tmp_path, monkeypatch, "bash", "src/status.sh",
                         "status.sh zählt die Updates über apt; die Quelle über eine Umgebungsvariable.")
    assert "\n=== WISSEN ===\n" in anfrage and "--- wissen/bash/tests.md ---" in anfrage
    assert "--- wissen/bash/umgebung.md ---" in anfrage
    assert anfrage.index("=== WISSEN ===") < anfrage.index("=== ZUSATZ ===") < anfrage.index("=== TESTDATEI ===")
    assert len([z for z in anfrage.split("\n") if z.startswith("--- wissen/")]) <= wissen.HOECHSTENS


def test_in_python_ebenso(tmp_path, monkeypatch):
    anfrage = _schreiber(tmp_path, monkeypatch, "python", "src/pakete.py", "fehlende(namen) fragt dpkg.")
    assert "--- wissen/python/tests.md ---" in anfrage


# --- (4) das Briefing des Beraters (BL-402) ---------------------------------------------------------------------

def test_das_briefing_gibt_befehle_ohne_schluessel_und_mit_exit():
    briefing = Path(__file__).resolve().parents[3] / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Die Vorlage des Briefings liegt nur im Kit.")
    flach = " ".join(briefing.read_text(encoding="utf-8").split())
    assert "Ein Befehl, der das Modell lädt, läuft ohne `OPENROUTER_API_KEY`" in flach
    assert "bash: `env -u OPENROUTER_API_KEY` davor" in flach and '(bash: `; echo "Exit $?"`' in flach
