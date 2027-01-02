#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (die Freigaben laufen auf beiden Bahnen, der Rest prueft die Bash-Bahn)
"""Welle S100 (Kit-BL-424, 706, 707): wie das Kit die Agenten-CLI ruft und den Smoke-Test faehrt.

DER ANLASS (2026-12-28, Durchsicht des Teams mit Claude Code)
    BL-706: Ein Testlauf im Hintergrund war den Rollen in dreizehn Eintraegen verboten, die CLI kann ihn abschalten.
        Das Kit zerlegte den Smoke-Test am Leerzeichen, die Rolle fuehrt ihn als Zeile der Shell aus: `cd app &&
        ./test.sh` war bei ihr gruen und beim Kit rot. Die Ausgabe eines roten Laufs warf es weg. Und auf denselben
        Befehl in einem fremden Projekt wartete es bis zu zehn Minuten.
    BL-707: Wer nur lesen darf, konnte ueber `smoke_warten.py start --befehl …` jeden Befehl starten.
    BL-424: Ein Aufruf von pytest ohne Ordner faehrt aus der Wurzel jedes Mal auch die Tests des Kits mit, und ein
        Tippfehler im Ordner (`tests#`) macht jeden Lauf rot. Der Installer nahm beides still hin.
    BL-386: Als „fremdes Eigentum“ nannte er den Rollen auch `__pycache__`.

GEPRUEFT
    Der Befehl laeuft wie bei der Rolle, seine Ausgabe liegt danach da. Ein Lauf in einem anderen Ordner zaehlt nicht,
    einer im eigenen schon. Frei sind der Smoke-Test, der schnelle Befehl und das Warten, woertlich wie im Auftrag. Und
    zu welchem Aufruf von pytest das Werkzeug etwas sagt und zu welchem nicht. Im Kit dazu, was der Installer damit
    macht: Er schlaegt den richtigen Befehl vor und nimmt, wobei der Mensch bleibt.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest
from conftest import BASH, Ausgabe, kit_pfad, verlange_bash

SMOKE = "python3 -m pytest -q tests"
INSTALLER = Path(__file__).resolve().parents[2] / "bash" / "install.sh"
NUR_IM_KIT = pytest.mark.skipif(not INSTALLER.is_file(), reason="der Installer liegt nur im Kit")


def _bash(ordner, befehl, **umgebung):
    verlange_bash()
    ohne = {k: v for k, v in os.environ.items() if not k.startswith("TEAM_")}
    return subprocess.run([BASH, "-c", f'set -euo pipefail\n. "{kit_pfad("lib.sh")}"\n{befehl}'], cwd=ordner,
                          capture_output=True, text=True, encoding="utf-8", timeout=60,
                          env={**ohne, "TEAM_KOSTEN_TOOL": "python3 x", "TEAM_BEUTEBUCH_TOOL": "python3 y", **umgebung})


@pytest.mark.parametrize("befehl, gut", [("cd app && ./ok.sh", True), ("GRUSS=hallo app/ok.sh", True),
                                         ("app/ok.sh 'zwei Worte'", True), ("cd app && ./ok.sh && false", False)])
def test_der_smoke_test_ist_eine_zeile_der_shell(tmp_path, befehl, gut):
    (tmp_path / "app").mkdir()
    skript = tmp_path / "app" / "ok.sh"
    skript.write_text('#!/bin/sh\necho "${GRUSS:-ohne} $# lief"\n', encoding="utf-8")
    skript.chmod(0o755)
    r = _bash(tmp_path, 'team_smoke_fahren "$TEAM_SMOKE_TEST" aus.log && echo gut || echo rot', TEAM_SMOKE_TEST=befehl)
    assert r.stdout.endswith("gut\n" if gut else "rot\n"), r.stdout + r.stderr
    text = (tmp_path / "aus.log").read_text(encoding="utf-8")
    assert "lief" in text and ("GRUSS" not in befehl or "hallo" in text) and ("zwei" not in befehl or "1 lief" in text)


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="der Ordner eines Laufs steht in /proc")
@pytest.mark.parametrize("wo, zaehlt", [("hier", True), ("hier/app", True), ("dort", False)])
def test_auf_einen_lauf_im_fremden_projekt_wartet_niemand(tmp_path, wo, zaehlt):
    for ordner in ("hier/app", "dort"):
        (tmp_path / ordner).mkdir(parents=True)
    # mit der eigenen Nummer: Zugleich läuft derselbe Test auch anderswo, und einer, der gerade endet, hat keinen Ordner mehr
    befehl = f"{sys.executable} -c __import__('time').sleep(20) {tmp_path.name}-{os.getpid()}"
    lauf = subprocess.Popen(befehl.split(), cwd=tmp_path / wo)
    try:
        time.sleep(0.3)
        r = _bash(tmp_path / "hier", 'team_smoke_parallel_lauf && echo "da: $TEAM_SMOKE_PARALLEL_ZEILE" || echo keiner',
                  TEAM_SMOKE_TEST=befehl)
    finally:
        lauf.kill()
        lauf.wait()
    assert r.stdout == (f"da: {befehl}\n" if zaehlt else "keiner\n"), r.stdout + r.stderr


def test_ein_roter_lauf_laesst_seine_ausgabe_liegen():
    text = kit_pfad("lib.sh").read_text(encoding="utf-8")
    assert 'if ! team_smoke_fahren "$smoke" "$ausgabe"; then' in text
    assert "Seine Ausgabe: ${ausgabe%.log}-zweiter-lauf.log" in text
    assert "$smoke >/dev/null" not in text, "weggeworfen musste der Mensch die Suite noch einmal fahren"


def test_die_cli_wartet_auf_keine_eingabe_und_kennt_keinen_wecker():
    text = kit_pfad("lib.sh").read_text(encoding="utf-8")
    aufruf = text[text.index("team_claude_schreiben() {"):text.index("team_claude_abschluss \"$out\" \"$neben\"")]
    assert '--disallowedTools "Monitor,ScheduleWakeup,CronCreate"' in aufruf and '"$@" < /dev/null' in aufruf


@pytest.mark.parametrize("rolle", ["redteam", "axel"])
def test_eine_lesende_rolle_startet_ueber_das_wartewerkzeug_nur_den_smoke_test(tmp_path, schale, rolle):
    lib = schale.lib_kopieren(tmp_path)
    schale.config_schreiben(tmp_path, {"TEAM_PLAN_ORDNER": "plans/", "TEAM_TEST_ORDNER": "tests/",
                                       "TEAM_BEUTEBUCH_TOOL": "x"})
    r = schale.lauf([Ausgabe("team_allowed_tools", rolle)], cwd=tmp_path, lib=lib,
                    env={"TEAM_SMOKE_TEST": SMOKE, "TEAM_SMOKE_TEST_SCHNELL": f"{SMOKE} -x"})
    assert r.returncode == 0, r.stderr
    assert "smoke_warten.py:*" not in r.stdout and "start:*" not in r.stdout and "--befehl:*" not in r.stdout, r.stdout
    for rest in ("warten:*", "start", f'start --befehl "{SMOKE}"', f'start --befehl "{SMOKE} -x"'):
        for werkzeug in ("Bash", "PowerShell"):
            assert f"team/tools/smoke_warten.py {rest})" in r.stdout, (werkzeug, rest, r.stdout)


@pytest.mark.parametrize("befehl, code, satz", [
    (SMOKE, 0, ""), ("python3 -m pytest tests/test_x.py::test_y", 0, ""), ("npm test", 0, ""), ("", 0, ""),
    ("cd app && pytest", 0, ""), ("python3 -m pytest -q", 3, "Besser: python3 -m pytest -q tests"),
    ("pytest -k 'a or b' -n 4", 3, "auch die Tests des Kits unter team/"),
    ("python3 -m pytest -q tests#", 3, "Gemeint ist wohl: python3 -m pytest -q tests"),
    ("pytest && npm test", 3, "nennt keinen Ordner")])
def test_was_das_werkzeug_zum_pruefbefehl_sagt(tmp_path, befehl, code, satz):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_x.py").write_text("", encoding="utf-8")
    r = subprocess.run([sys.executable, str(kit_pfad("tools", "smoke_warten.py")), "ordner", "--befehl", befehl,
                        "--projekt", str(tmp_path), "--test-ordner", "tests/"], capture_output=True, text=True,
                       encoding="utf-8")
    assert r.returncode == code and satz in r.stdout and bool(r.stdout) == bool(code), (r.stdout, r.stderr)
    assert "&& npm test tests" not in r.stdout, "ein Vorschlag nur, wo er stimmt"


def test_mit_testpaths_ist_der_ordner_genannt(tmp_path):
    (tmp_path / "pyproject.toml").write_text('[tool.pytest.ini_options]\ntestpaths = ["tests"]\n', encoding="utf-8")
    r = subprocess.run([sys.executable, str(kit_pfad("tools", "smoke_warten.py")), "ordner", "--befehl", "pytest -q",
                        "--projekt", str(tmp_path)], capture_output=True, text=True, encoding="utf-8")
    assert (r.returncode, r.stdout) == (0, ""), r.stdout + r.stderr


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))


def _installer(ordner, funktion, davor, danach, eingabe=""):
    """Eine Funktion des Installers, woertlich aus install.sh."""
    verlange_bash()
    text = INSTALLER.read_text(encoding="utf-8")
    anfang = text.index(f"\n{funktion}() {{") + 1
    quelle = text[anfang:text.index("\n}\n", anfang) + 3]
    skript = (f'set -euo pipefail\ngelb() {{ printf "%s\\n" "$*"; }}\nKIT="{INSTALLER.parents[1]}"\n'
              f'PYTHON="{sys.executable}"\nZIEL="{ordner}"\nTEST_ORDNER=tests/\n{quelle}\n{davor}\n{danach}')
    # als Bytes: Unter Windows käme \n als \r\n an, und Enter wäre keine leere Antwort mehr
    return subprocess.run([BASH, "-c", skript], input=eingabe.encode("utf-8"), capture_output=True,
                          timeout=30).stdout.decode("utf-8").replace("\r\n", "\n")


@NUR_IM_KIT
@pytest.mark.parametrize("befehl, eingabe, gilt", [
    ("python3 -m pytest -q", "\n", SMOKE),                                      # Enter nimmt den Vorschlag
    ("python3 -m pytest -q tests#", "\n", SMOKE),
    ("python3 -m pytest -q", "python3 -m pytest -q\n", "python3 -m pytest -q"),   # noch einmal getippt: gilt
    ("python3 -m pytest -q", "npm test\n", "npm test"),
    ("python3 -m pytest -q", "", "python3 -m pytest -q"),                         # Strg+D
    (SMOKE, "", SMOKE), ("", "", "")])
def test_der_installer_schlaegt_den_richtigen_pruefbefehl_vor(tmp_path, befehl, eingabe, gilt):
    aus = _installer(tmp_path, "pruefbefehl_klaeren", f"INTERAKTIV=1; SMOKE_TEST='{befehl}'",
                     'pruefbefehl_klaeren; printf "GILT=%s\\n" "$SMOKE_TEST"', eingabe)
    assert f"GILT={gilt}\n" in aus, aus


@NUR_IM_KIT
def test_ohne_mensch_bleibt_es_beim_hinweis(tmp_path):
    aus = _installer(tmp_path, "pruefbefehl_klaeren", "INTERAKTIV=0; SMOKE_TEST='pytest -q'",
                     'pruefbefehl_klaeren; printf "GILT=%s\\n" "$SMOKE_TEST"')
    assert "GILT=pytest -q\n" in aus and "Besser wäre: pytest -q tests\n" in aus, aus


@NUR_IM_KIT
def test_ein_zwischenspeicher_ist_niemandes_eigentum(tmp_path):
    for name in ("tests/__pycache__", "tests/.pytest_cache", "leer/__pycache__"):
        (tmp_path / name).mkdir(parents=True)
    for name in ("tests/.gitkeep", "tests/test_a.py", "tests/.geheim"):
        (tmp_path / name).write_text("", encoding="utf-8")
    aus = _installer(tmp_path, "bestand_eintraege", "", 'printf "[%s] [%s]" "$(bestand_eintraege tests/)" '
                                                        '"$(bestand_eintraege leer/)"')
    assert aus == "[test_a.py .geheim] []", aus
