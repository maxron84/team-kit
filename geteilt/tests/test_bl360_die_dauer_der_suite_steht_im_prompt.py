#!/usr/bin/env python3
"""BL-360 (3): Die Dauer der letzten Suite erreichte den Prompt nicht.

WAS GEMELDET WURDE (`Feld H`, 2026-10-29, Fall 3 der Meldung)
    Die Suite wuchs in einer Kaskade von 3 auf bis zu 45 Minuten,
    `TEAM_SMOKE_TEST_TIMEOUT` stand auf 600 s. In vier von fuenf Fixen
    startete Frank die Suite zuerst im Vordergrund — zweimal mit
    `timeout 590`, wie der Prompt es verlangt — und nahm den Zwei-Schritt-Weg
    erst nach zehn verlorenen Minuten. Vorher waehlen konnte er nicht: Der
    Prompt nannte die Frist, nicht die Dauer des letzten Laufs.

WAS GEBAUT IST
    `smoke_warten.py dauer` druckt die Sekunden des juengsten
    abgeschlossenen eigenen Laufs (Start aus der Kennung, Ende aus der
    Aenderungszeit der `.rc`); ohne Lauf nichts. Die Bibliotheken setzen die
    Zahl in `SMOKE_ZEILE` und `SMOKE_SUFFIX` ein. Liegt sie ueber der Frist,
    steht der Zwei-Schritt-Weg VORN, nicht erst nach dem Vordergrund-Satz.
    Ohne Messung steht "unbekannt" da, kein Schaetzwert. Ralph laedt die
    Bibliothek einmal fuer alle Stufen; `team_smoke_auffrischen` baut die
    Zeilen deshalb je Stufe neu, auch bei bekanntem Smoke-Test.

    Teil (4) — die Warnung im Abschlussbericht — gehoert zu `BL-341` und ist
    hier nicht gebaut.
"""
import os
import shutil
import subprocess
import sys
from datetime import datetime

import pytest

from conftest import Ruf, Variable, kit_pfad

SMOKE_WARTEN = kit_pfad("tools", "smoke_warten.py")
FORMAT = "%Y%m%d-%H%M%S-%f"
VORDERGRUND = "Führe ihn im VORDERGRUND aus"
ZWEI_SCHRITT = "gilt der Zwei-Schritt-Weg"


def _werkzeug(ordner, *argv):
    if not SMOKE_WARTEN.is_file():
        pytest.skip("smoke_warten.py liegt hier nicht")
    return subprocess.run([sys.executable, str(SMOKE_WARTEN), *argv],
                          cwd=ordner, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=60)


def _lauf(ordner, kennung, sekunden=None, rc=0):
    """Ein Lauf, wie `start` und `_lauf` ihn hinterlassen. Mit `sekunden`
    abgeschlossen: Die `.rc` traegt als Aenderungszeit Start plus Dauer."""
    logs = ordner / ".team-logs"
    logs.mkdir(parents=True, exist_ok=True)
    (logs / f"smoke-{kennung}.log").write_text("", encoding="utf-8")
    if sekunden is not None:
        rc_datei = logs / f"smoke-{kennung}.rc"
        rc_datei.write_text(f"{rc}\n", encoding="utf-8")
        ende = datetime.strptime(kennung, FORMAT).timestamp() + sekunden
        os.utime(rc_datei, (ende, ende))


# --- Das Werkzeug ---------------------------------------------------------------

def test_dauer_nennt_den_juengsten_abgeschlossenen_lauf(tmp_path):
    _lauf(tmp_path, "20261204-080000-000000", 1548, rc=1)
    _lauf(tmp_path, "20261204-090000-000000", 1144)
    _lauf(tmp_path, "20261204-100000-000000")          # laeuft noch
    (tmp_path / ".team-logs" / "smoke-stufe9-1.rc").write_text("0\n")
    r = _werkzeug(tmp_path, "dauer")
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == "1144", (
        f"Erwartet die Dauer des juengsten ABGESCHLOSSENEN eigenen Laufs: "
        f"{r.stdout!r} {r.stderr}")


def test_ohne_abgeschlossenen_lauf_druckt_dauer_nichts(tmp_path):
    _lauf(tmp_path, "20261204-100000-000000")          # laeuft noch
    r = _werkzeug(tmp_path, "dauer")
    assert r.returncode == 0 and r.stdout == "", (r.returncode, r.stdout,
                                                  r.stderr)


# --- Die Bausteine, beide Bahnen --------------------------------------------------

def _bausteine(tmp_path, schale, schritte=None, **env):
    lib = schale.lib_kopieren(tmp_path)
    (tmp_path / "team" / "tools").mkdir(exist_ok=True)
    shutil.copy(SMOKE_WARTEN, tmp_path / "team" / "tools" / "smoke_warten.py")
    umgebung = {"TEAM_SMOKE_TEST": "./smoke.sh",
                "TEAM_SMOKE_TEST_TIMEOUT": "600"}
    umgebung.update(env)
    r = schale.lauf((schritte or [])
                    + [Variable("SMOKE_ZEILE", "SMOKE_SUFFIX",
                                trenner="\n=====\n")],
                    cwd=tmp_path, lib=lib, env=umgebung)
    assert r.returncode == 0, r.stderr
    teile = r.stdout.split("\n=====\n")
    assert len(teile) == 2, r.stdout
    return teile


def test_eine_bekannte_dauer_steht_im_prompt(tmp_path, schale):
    if not SMOKE_WARTEN.is_file():
        pytest.skip("smoke_warten.py liegt hier nicht")
    _lauf(tmp_path, "20261204-090000-000000", 280)
    for text in _bausteine(tmp_path, schale):
        assert "Die Suite lief zuletzt 280 Sekunden" in text, (
            f"{schale.name}: Die Dauer des letzten Laufs fehlt im Prompt — "
            f"die Rolle kann nicht vorher waehlen (BL-360).\n{text}")
        # Unter der Frist bleibt die Reihenfolge: erst der Vordergrund.
        assert text.index(VORDERGRUND) < text.index(ZWEI_SCHRITT), text


def test_ueber_der_frist_steht_der_zwei_schritt_weg_vorn(tmp_path, schale):
    if not SMOKE_WARTEN.is_file():
        pytest.skip("smoke_warten.py liegt hier nicht")
    _lauf(tmp_path, "20261204-090000-000000", 1548)
    for text in _bausteine(tmp_path, schale):
        assert "zuletzt 1548 Sekunden, länger als die Frist von 600" in text, (
            f"{schale.name}:\n{text}")
        assert ZWEI_SCHRITT in text and VORDERGRUND in text, text
        assert text.index(ZWEI_SCHRITT) < text.index(VORDERGRUND), (
            f"{schale.name}: Die Suite lief laenger als die Frist, und der "
            f"Prompt nennt trotzdem zuerst den Vordergrund.\n{text}")
        assert text.count("smoke_warten.py start") == 1, (
            f"{schale.name}: Der Zwei-Schritt-Weg steht vorn — nicht "
            f"zusaetzlich hinten.\n{text}")


def test_ohne_messung_steht_unbekannt_da(tmp_path, schale):
    if not SMOKE_WARTEN.is_file():
        pytest.skip("smoke_warten.py liegt hier nicht")
    for text in _bausteine(tmp_path, schale):
        assert "Wie lange die Suite zuletzt lief, ist unbekannt" in text, (
            f"{schale.name}:\n{text}")
        assert "zuletzt 0 Sekunden" not in text


def test_jede_stufe_sieht_die_dauer_der_vorigen(tmp_path, schale):
    """Ralph laedt die Bibliothek einmal. Im Feld wuchs die Suite von Stufe 3
    bis 5 von 4:40 auf 25:48 — die naechste Stufe muss das sehen."""
    if not SMOKE_WARTEN.is_file():
        pytest.skip("smoke_warten.py liegt hier nicht")
    kennung = "20261204-090000-000000"
    ende = datetime.strptime(kennung, FORMAT).timestamp() + 1144
    logs = ".team-logs"
    if schale.ist_bash:
        schreib = (f"mkdir -p {logs} && : > {logs}/smoke-{kennung}.log && "
                   f"echo 0 > {logs}/smoke-{kennung}.rc && "
                   f"touch -d @{int(ende)} {logs}/smoke-{kennung}.rc")
    else:
        schreib = (f"New-Item -ItemType Directory -Force {logs} | Out-Null; "
                   f"Set-Content {logs}/smoke-{kennung}.log ''; "
                   f"Set-Content {logs}/smoke-{kennung}.rc '0'; "
                   f"(Get-Item {logs}/smoke-{kennung}.rc).LastWriteTimeUtc = "
                   f"[DateTimeOffset]::FromUnixTimeSeconds({int(ende)}).UtcDateTime")
    vorher = _bausteine(tmp_path, schale)
    assert "unbekannt" in vorher[0]
    nachher = _bausteine(tmp_path, schale, [_Roh(schreib),
                                            Ruf("team_smoke_auffrischen")])
    for text in nachher:
        assert "Die Suite lief zuletzt 1144 Sekunden" in text, (
            f"{schale.name}: team_smoke_auffrischen baut die Zeilen bei "
            f"bekanntem Smoke-Test nicht neu — die Stufe sieht die Dauer vom "
            f"Start des Laufs.\n{text}")


class _Roh:
    """Eine Zeile Shell, je Bahn ausgeschrieben."""

    def __init__(self, text):
        self.text = text

    def bash(self):
        return self.text + "\n"

    def pwsh(self):
        return self.text + "\n"


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
