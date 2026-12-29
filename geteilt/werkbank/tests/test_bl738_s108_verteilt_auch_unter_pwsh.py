"""Welle S108 (Kit-BL-738): Der Selbsttest läuft auch unter pwsh auf mehrere Prozesse verteilt.

DER ANLASS (2026-12-29)
    Seit S89 und S99 verteilt die Bahn bash ihre Tests, mit einem eigenen Plugin für pytest-xdist. Unter Windows lief
    weiter einer nach dem anderen: Der Selbsttest des Kits brauchte dort 82 bis 97 Minuten, der des Installers mit
    -Lokal rund zwanzig.

GEPRÜFT
    Die Funktionen aus install.ps1 und kit-test.ps1, jede in einer echten pwsh, gegen zwei kleine Suiten: wann sie sich
    verteilen, dass beide Suiten zählen wie sonst, dass ein roter Test rot bleibt und einer, der nur unter Last rot war,
    allein zählt. Das Gegenstück unter bash steht in test_bl620_bl623_s89_kein_fehler_versteckt.py.
"""
import os
import re
import shutil
import subprocess
import sys

import pytest
from test_bl620_bl623_s89_kein_fehler_versteckt import PLUGIN, WERKBANK, XDIST, _schreibe, installiert  # noqa: F401

PWSH_ORDNER = WERKBANK.parents[1] / "pwsh"
pytestmark = pytest.mark.skipif(shutil.which("pwsh") is None or not (PWSH_ORDNER / "install.ps1").is_file(),
                                reason="nur im Kit, mit pwsh")
KERNE = pytest.mark.skipif((os.cpu_count() or 1) < 4, reason="unter vier Kernen verteilt sich nichts")
SCHALTER = "-p kit_verteilt -n {} --dist loadfile -o tmp_path_retention_policy=failed"


def _funktionen(datei, *namen):
    """Die Funktionen der Datei, jede von ihrer Zeile function <Name> { bis zur Zeile }."""
    zeilen, raus = (PWSH_ORDNER / datei).read_text(encoding="utf-8-sig").split("\n"), []
    for name in namen:
        start = next(i for i, z in enumerate(zeilen) if z == f"function {name} {{")
        ende = next(i for i in range(start, len(zeilen)) if zeilen[i] == "}")
        raus.append("\n".join(zeilen[start:ende + 1]))
    return "\n".join(raus)


def _pwsh(ziel, funktionen, rumpf, **umgebung):
    """rumpf mit den Funktionen in einer frischen pwsh, unter 'Stop' wie der Installer; alles auf stdout."""
    skript = ziel / "lauf.ps1"
    skript.write_text("\n".join([
        "$ErrorActionPreference = 'Stop'", "[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)",
        "$OutputEncoding = [System.Text.UTF8Encoding]::new($false)", f"$Ziel = '{ziel}'", f"$KIT = '{ziel / 'kit'}'",
        f"$py = '{sys.executable}'", funktionen, rumpf]), encoding="utf-8-sig")
    ohne = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST") and k != "PYTHONPATH"}
    r = subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-File", str(skript)], cwd=ziel, check=False,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
                       env={**ohne, **umgebung})
    assert r.returncode == 0 and r.stderr == "", r.stdout + r.stderr
    return r.stdout


def _installer(ziel, rumpf, **umgebung):
    return _pwsh(ziel, _funktionen("install.ps1", "Verteilt-Ordner", "Verteilt-Schalter", "Nochmal-Einzeln",
                                   "Pytest-Mitschnitt"), rumpf, **umgebung)


def _log(ziel, name="log"):
    return (ziel / name).read_text(encoding="utf-8-sig")


# --- wann er sich verteilt ----------------------------------------------------------------------------------------

def test_wann_er_sich_verteilt(installiert):  # noqa: F811
    """Nur mit dem Plugin, mit pytest als Modul, mit xdist und mit mindestens vier Kernen; höchstens acht Prozesse."""
    _schreibe(installiert, "gestellt/sitecustomize.py",
              "import os\nimport sys\nimport types\nos.cpu_count = lambda: int(os.environ['KERNE'])\n"
              "sys.modules['xdist'] = types.ModuleType('xdist') if os.environ['XDIST'] == '1' else None\n")
    faelle = [("16", "1"), ("64", "1"), ("4", "1"), ("3", "1"), ("1", "1"), ("16", "0")]
    aus = _installer(installiert, "\n".join(
        [f"$env:KERNE = '{k}'; $env:XDIST = '{x}'\n\"$k [$(@(Verteilt-Schalter @{{ Befehl = $py; Vorab = @('-m', "
         "'pytest') }) -join ' ')]\"" for k, x in faelle]
        + ["$env:KERNE = '16'; $env:XDIST = '1'",
           "\"ohne Modul [$(@(Verteilt-Schalter @{ Befehl = 'pytest'; Vorab = @() }) -join ' ')]\"",
           "\"fehlt [$(@(Verteilt-Schalter @{ Befehl = 'gibt-es-nicht'; Vorab = @('-m', 'pytest') }) -join ' ')]\"",
           "Remove-Item -Recurse -Force (Join-Path $Ziel 'team/werkbank')",
           "\"ohne Plugin [$(@(Verteilt-Schalter @{ Befehl = $py; Vorab = @('-m', 'pytest') }) -join ' ')]\""]),
        PYTHONPATH=str(installiert / "gestellt"))
    assert [z.strip() for z in aus.splitlines()] == [
        f"[{SCHALTER.format(8)}]", f"[{SCHALTER.format(8)}]", f"[{SCHALTER.format(2)}]", "[]", "[]", "[]",
        "ohne Modul []", "fehlt []", "ohne Plugin []"]


def test_ohne_lokal_kommt_das_plugin_aus_dem_kit(installiert):  # noqa: F811
    aus = _installer(installiert, "Verteilt-Ordner\nRemove-Item -Recurse -Force (Join-Path $Ziel 'team/werkbank')\n"
                                  "Verteilt-Ordner").splitlines()
    assert aus == [str(installiert / "team" / "werkbank" / "pytest_plugin"),
                   str(installiert / "kit" / "geteilt" / "werkbank" / "pytest_plugin")]


# --- was die Suiten ergeben ---------------------------------------------------------------------------------------

@XDIST
@KERNE
def test_beide_suiten_laufen_verteilt_und_zaehlen_richtig(installiert):  # noqa: F811
    aus = _installer(installiert, """
$pt = @{ Befehl = $py; Vorab = @('-m', 'pytest', '-p', 'no:cacheprovider') }
$env:PYTHONPATH = 'x'
"Exit $(Pytest-Mitschnitt -Pt $pt -Log (Join-Path $Ziel 'kit.log'))"
"Exit $(Pytest-Mitschnitt -Pt $pt -Log (Join-Path $Ziel 'wb.log') -Ordner 'team/werkbank/tests')"
"danach $env:PYTHONPATH, Puffer [$env:PYTHONUNBUFFERED]"
""")
    assert aus.startswith("  · Die Tests des Kits laufen auf mehrere Prozesse verteilt, ein paar Minuten.\n"), aus
    assert aus.count("auf mehrere Prozesse verteilt") == 1, "ein Satz, vor der ersten Suite"
    assert aus.count("Exit 0\n") == 2 and aus.endswith("danach x, Puffer []\n"), aus
    kit, wb = _log(installiert, "kit.log"), _log(installiert, "wb.log")
    assert "3 passed" in kit and "3 passed" in wb, kit + wb
    assert "NAMEN test_t0 test_t1 test_t2\n" in kit and "JE 3\n" in kit, "die Zähler aller Prozesse zusammen"


@XDIST
@KERNE
@pytest.mark.parametrize("test, gruen", [
    ("def test_t1():\n    assert 1 == 2\n", False),
    ("import os\n\n\ndef test_t1():\n    assert 'PYTEST_XDIST_WORKER' not in os.environ\n", True)])
def test_ein_roter_test_zaehlt_allein(installiert, test, gruen):  # noqa: F811
    """Rot bleibt rot; was nur rot war, während mehrere Prozesse liefen, zählt allein."""
    _schreibe(installiert, "team/tests/test_t1.py", test)
    aus = _installer(installiert, "$pt = @{ Befehl = $py; Vorab = @('-m', 'pytest', '-p', 'no:cacheprovider') }\n"
                                  "\"Exit $(Pytest-Mitschnitt -Pt $pt -Log (Join-Path $Ziel 'log'))\"")
    assert "  · Rot, während mehrere Prozesse zugleich liefen; noch einmal allein: team/tests/test_t1.py\n" in aus, aus
    assert aus.endswith("  · Allein grün; das zählt.\nExit 0\n" if gruen else "Exit 1\n"), aus
    assert ("Allein grün" in aus) is gruen
    log = _log(installiert)
    assert "1 failed, 2 passed" in log and log.rstrip().split("\n")[-1].startswith(
        "1 passed in " if gruen else "1 failed in "), "die zweite Runde steht hinter der ersten"


@pytest.mark.parametrize("code, rote, noch_einmal", [(1, 5, True), (1, 6, False), (2, 1, False), (1, 0, False),
                                                     (0, 0, False)])
def test_wann_es_die_zweite_runde_gibt(installiert, code, rote, noch_einmal):  # noqa: F811
    """Nur bei roten Tests (Exit 1), nicht nach Strg+C (2), und nur für höchstens fünf Dateien."""
    zeilen = "".join(f"FAILED team/tests/test_t{i}.py::test_x[a b - c] - Error: d.py::e\n" for i in range(rote))
    _schreibe(installiert, "falsch.py",
              "import sys\nargumente = sys.argv[1:]\nif 'kit_verteilt' in argumente:\n"
              f"    print({zeilen!r}, end='')\n    sys.exit({code})\nprint('zweite Runde:', *argumente)\n")
    aus = _installer(installiert, """
function Falsch { if ($args[0] -eq '-c') { $global:LASTEXITCODE = 0; '4' } else { & $py (Join-Path $Ziel 'falsch.py') @args } }
"Exit $(Pytest-Mitschnitt -Pt @{ Befehl = 'Falsch'; Vorab = @('-m', 'pytest') } -Log (Join-Path $Ziel 'log'))"
""")
    assert ("noch einmal allein" in aus) is noch_einmal, aus
    dateien = " ".join(f"team/tests/test_t{i}.py" for i in range(rote))
    assert (f"zweite Runde: -m pytest -q {dateien}\n" in aus) is noch_einmal, aus
    assert aus.endswith(f"Exit {0 if noch_einmal else code}\n"), aus


def test_ohne_xdist_sagt_er_was_schneller_waere(installiert):  # noqa: F811
    aus = _installer(installiert, """
function Falsch { if ($args[0] -eq '-c') { $global:LASTEXITCODE = 1 } else { $global:LASTEXITCODE = 0; "$args" } }
"Exit $(Pytest-Mitschnitt -Pt @{ Befehl = 'Falsch'; Vorab = @('-m', 'pytest') } -Log (Join-Path $Ziel 'log'))"
""")
    assert aus == ("  · Die Tests des Kits laufen einer nach dem anderen; schneller mit pytest-xdist (python -m pip "
                   "install pytest-xdist).\n      -m pytest -q team/tests\nExit 0\n"), aus


# --- der Selbsttest des Kits --------------------------------------------------------------------------------------

@XDIST
@KERNE
@pytest.mark.parametrize("gesetzt", [False, True])
def test_der_selbsttest_des_kits_verteilt_sich(installiert, gesetzt):  # noqa: F811
    """kit-test.ps1: jeder Durchgang über Suite-Mitschnitt. Wer PYTEST_ADDOPTS selbst setzt, verteilt selbst."""
    aus = _pwsh(installiert, "function Zeile($t) { Write-Host \"       $t\" }\n$script:Verteilt = @()\n"
                f"$script:Plugin = '{PLUGIN}'\n" + _funktionen("kit-test.ps1", "Verteilung-Bestimmen", "Suite-Mitschnitt"),
                "Verteilung-Bestimmen $py\n\"Schalter [$($script:Verteilt -join ' ')]\"\n"
                "\"Exit $(Suite-Mitschnitt $Ziel (Join-Path $Ziel 'log') $py @('-m', 'pytest', '-p', "
                "'no:cacheprovider'))\"\n\"danach [$env:PYTHONPATH]\"", **({"PYTEST_ADDOPTS": "-x"} if gesetzt else {}))
    assert ("Schalter []" in aus) is gesetzt and aus.endswith("Exit 0\ndanach []\n"), aus
    assert "3 passed" in _log(installiert)
    assert ("NAMEN test_t0 test_t1 test_t2" in aus) is not gesetzt, "die Zähler gibt es nur aus den Prozessen von xdist"


def test_jeder_durchgang_des_selbsttests_geht_diesen_weg():
    text = (PWSH_ORDNER / "kit-test.ps1").read_text(encoding="utf-8-sig")
    laeufe = [z.strip() for z in text.splitlines() if re.match(r"\s*(?:\$\w+ = )?& ", z) and re.search(r"\s-q\s", z)
              and "git " not in z and "--collect-only" not in z]
    assert laeufe == ["& $Befehl @Vorab @verteilt -q $Ordner 2>&1 |"], laeufe
    assert text.count("Suite-Mitschnitt $") == 6
