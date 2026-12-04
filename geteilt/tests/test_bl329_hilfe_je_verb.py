#!/usr/bin/env python3
"""BL-329: `kosten.py` beantwortete `--help`, `-h` und `--hilfe` bei keinem
seiner 17 Verben mit der Nutzungszeile — und `kit-melden --hilfe` fehlte.

DER FELDBEFUND (`Feld G`, 2026-10-12; zweiter Feldfall `Feld H`, 2026-10-30)
    Der Architekt wollte vor der Scharfschalt-Sequenz die Schalter von
    `sitzung-messen` nachlesen: `--help` wurde als Transkriptpfad gelesen und
    endete mit `FileNotFoundError`, ebenso `-h`, eine vertippte Option
    (`--bsi`) und ein Transkript, das es nicht gibt. Bei der Triage alle 17
    Verben mit allen drei Schaltern gefahren: Keins druckte seine
    Nutzungszeile; `summe` und `ledger -h` antworteten `0.0000`,
    `sitzung-messen --projekt . --help` mass sogar voll und druckte eine
    Buchungszeile. `./kit-melden.sh --hilfe` endete mit "the following
    arguments are required: verb".

WAS GEBAUT IST (Entscheid des Owners, 2026-12-04: wie empfohlen)
    `kosten.py --hilfe` (oder `--help`, `-h`) druckt alle Verben, Exit 0;
    hinter einem Verb druckt derselbe Schalter dessen Nutzungszeile aus
    `VERBEN` (`BL-253`), Exit 0, und tut sonst nichts. Exit 0, nicht 2: Bei
    `sitzung-messen` heisst 2 "ungeeicht, nicht buchen". Ein Bedienfehler
    endet mit 1: eine unbekannte Option bei `sitzung-messen` und
    `architekt-schaetzung`, ein Transkript, das es nicht gibt. `kit-melden`
    nimmt seine Hilfe aus dem Dateikopf wie die Entrypoints (`BL-223`). Die
    uebrigen Werkzeuge unter `team/tools/` sind ein Folgepunkt.
"""
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import entrypoint_pfad, kit_pfad

for _tools in (Path(__file__).resolve().parents[2] / "geteilt" / "tools",
               kit_pfad("tools")):
    if _tools.is_dir():
        sys.path.insert(0, str(_tools))
        break
import kosten  # noqa: E402

KOSTEN_PY = kit_pfad("tools", "kosten.py")
SCHALTER = ("--hilfe", "--help", "-h")


def _kosten(cwd, *args):
    return subprocess.run([sys.executable, str(KOSTEN_PY), *args], cwd=cwd,
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


def _bestand(ordner):
    return sorted(p.relative_to(ordner).as_posix() for p in ordner.rglob("*"))


@pytest.mark.parametrize("schalter", SCHALTER)
@pytest.mark.parametrize("verb", sorted(kosten.VERBEN))
def test_jedes_verb_nennt_seine_nutzungszeile(tmp_path, verb, schalter):
    """Exit 0, die Nutzungszeile des Verbs auf stdout, kein Traceback — und
    NICHTS geschrieben: Die buchenden Verben fassen das Ledger nicht an.
    Vorher: 51 von 51 rot."""
    vorher = _bestand(tmp_path)
    r = _kosten(tmp_path, verb, schalter)
    assert r.returncode == 0, (
        f"kosten.py {verb} {schalter}: Exit {r.returncode}\n"
        f"{r.stdout}{r.stderr}")
    assert f"Nutzung: kosten.py {kosten.VERBEN[verb]}" in r.stdout, r.stdout
    assert "Traceback" not in r.stderr, r.stderr
    assert _bestand(tmp_path) == vorher, (
        f"kosten.py {verb} {schalter} hat geschrieben: "
        f"{sorted(set(_bestand(tmp_path)) - set(vorher))}")


def test_der_schalter_hinter_weiteren_argumenten_misst_nicht(tmp_path):
    """Der schwerste Fall der Triage: `sitzung-messen --projekt . --help`
    mass voll und druckte eine Buchungszeile."""
    r = _kosten(tmp_path, "sitzung-messen", "--projekt", ".", "--help")
    assert r.returncode == 0 and "Buchen:" not in r.stdout, (
        r.stdout + r.stderr)
    assert "Nutzung: kosten.py sitzung-messen" in r.stdout, r.stdout


@pytest.mark.parametrize("schalter", SCHALTER)
def test_ohne_verb_druckt_die_hilfe_alle_verben(tmp_path, schalter):
    """Auf stdout und mit Exit 0 — ein Aufruf OHNE Argumente bleibt dagegen
    ein Bedienfehler mit Exit 1 (`test_bl253`)."""
    r = _kosten(tmp_path, schalter)
    assert r.returncode == 0, r.stdout + r.stderr
    for verb in kosten.VERBEN:
        assert f"kosten.py {kosten.VERBEN[verb]}" in r.stdout, verb


@pytest.mark.parametrize("args, erwartet", [
    (("sitzung-messen", "--gibts-nicht"), "unbekanntes Argument '--gibts-nicht'"),
    (("sitzung-messen", "--bsi"), "unbekanntes Argument '--bsi'"),
    (("sitzung-messen", "gibt-es-nicht.jsonl"),
     "Transkript nicht gefunden: gibt-es-nicht.jsonl"),
    (("architekt-schaetzung", "--since", "HEAD", "--bsi"),
     "unbekanntes Argument '--bsi'"),
], ids=["option", "vertippt", "fehlendes-transkript", "schaetzung"])
def test_ein_bedienfehler_endet_mit_1_ohne_traceback(tmp_path, args,
                                                     erwartet):
    """Vorher: `FileNotFoundError` mit Traceback, bei `architekt-schaetzung`
    landete die Option still in der Pfadliste."""
    r = _kosten(tmp_path, *args)
    assert r.returncode == 1, (
        f"kosten.py {' '.join(args)}: Exit {r.returncode}\n{r.stdout}"
        f"{r.stderr}")
    assert erwartet in r.stderr, r.stderr
    assert "Traceback" not in r.stderr, r.stderr


def test_kit_melden_nimmt_seine_hilfe_aus_dem_dateikopf():
    """Beide Bahnen, am Text: die bash-Bahn ueber die Weiche der
    Bibliothek, die pwsh-Bahn ueber `Team-HilfeKopf`. Gefahren wird die
    bash-Bahn in `test_bl223` an einer echten Installation."""
    for name, muster in (("kit-melden.sh", 'team_hilfe_wenn_gefragt "$@"'),
                         ("kit-melden.ps1", "Team-HilfeKopf $PSCommandPath")):
        datei = entrypoint_pfad(name)
        if not datei.is_file():
            continue
        text = datei.read_text(encoding="utf-8-sig")
        assert muster in text, (
            f"{name} beantwortet --hilfe nicht aus dem Dateikopf (BL-329).")
        kopf = (text.split("\n#>")[0] if name.endswith(".ps1")
                else text.split("\nset -uo pipefail")[0])
        assert "--hilfe" in kopf, f"{name}: der Kopf nennt --hilfe nicht"
