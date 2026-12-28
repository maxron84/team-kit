#!/usr/bin/env python3
"""Skizze H, Welle S7f (BL-391): Der Selbsttest gilt auch in einem ganz lokalen Projekt.

DER FUND (2026-12-08)
    Nach dem Update von `Feld J` auf Welle S7e war der Selbsttest rot: 22 failed, 2025 passed. 21 Tests kopieren die
    Konfiguration des Projekts und erwarten bei Ralph, Harry, Marv und Frank den Weg über die Agenten-CLI; in `Feld J`
    stehen alle sechs Wege auf lokal. Der 22. (`test_bl131`) suchte einen festen Namen python3 auch in der
    team.config.sh des Projekts, und dort steht dessen Prüfbefehl. Beim Anlegen war alles grün, weil die Wege da noch
    auf der Vorgabe standen — und kit-test.sh fuhr die Tests nur mit der Vorgabe der Wege.

WAS HIER GEPRUEFT WIRD
    (1) wege_der_vorgabe setzt die sechs Wege einer Konfiguration auf die Vorgabe des Kits, in beiden Bahnen, und lässt
        alles andere stehen, auch die Zeilenenden.
    (2) In einer Installation mit allen Wegen auf lokal und einem Prüfbefehl mit python3, wie in `Feld J`, sind die
        betroffenen Tests grün. Seit Welle S100 (Kit-BL-709) steht darin auch der volle Pfad einer Agenten-CLI, wie der
        Installer ihn einträgt, wenn er sie nur beim Editor findet: Kein Test ruft sie. Vorher riefen diese Tests hier
        sechsmal die echte.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conftest  # noqa: E402
import test_bl354_s5a_die_werkbank_im_kit as h5a  # noqa: E402

ROLLEN = ("RALPH", "HARRY", "MARV", "FRANK", "AXEL", "ARCHITEKT")
BETROFFEN = ("test_bl114_rollback_verschont_fremde_arbeit.py", "test_bl41_erkennung_quittung_fehlt.py",
             "test_bl47_sweep_ergebnis.py", "test_bl131_python_name_ist_maschinensache.py")


def test_wege_der_vorgabe_in_beiden_bahnen():
    sh = ('TEAM_PROJEKT="${TEAM_PROJEKT:-x}"\r\nTEAM_WEG_RALPH="${TEAM_WEG_RALPH:-lokal}"\r\n'
          'TEAM_WEG_QUELLE_RALPH="konfiguration"\r\nTEAM_WEG_FRANK="${TEAM_WEG_FRANK:-openrouter}"\r\n')
    assert conftest.wege_der_vorgabe(sh) == (
        'TEAM_PROJEKT="${TEAM_PROJEKT:-x}"\r\nTEAM_WEG_RALPH="${TEAM_WEG_RALPH:-entfernt}"\r\n'
        'TEAM_WEG_QUELLE_RALPH="konfiguration"\r\nTEAM_WEG_FRANK="${TEAM_WEG_FRANK:-entfernt}"\r\n')
    ps1 = "$TEAM_WEG_HARRY = Team-Wert 'TEAM_WEG_HARRY' 'lokal'\n$TEAM_PROJEKT = Team-Wert 'TEAM_PROJEKT' 'x'\n"
    assert conftest.wege_der_vorgabe(ps1) == (
        "$TEAM_WEG_HARRY = Team-Wert 'TEAM_WEG_HARRY' 'entfernt'\n$TEAM_PROJEKT = Team-Wert 'TEAM_PROJEKT' 'x'\n")


def _wie_feld_j(ziel):
    """Alle sechs Wege auf lokal und ein Prüfbefehl mit python3, in beiden Konfigurationen — wie in `Feld J`. Dazu als
    Agenten-CLI der volle Pfad eines Schreibers, der sich meldet, wenn ihn jemand ruft; liefert seine Datei."""
    gerufen, cli = ziel.parent / "gerufen.txt", ziel.parent / "claude-beim-editor"
    cli.write_text(f'#!/bin/sh\necho "$PWD" >> "{gerufen.as_posix()}"\nexit 1\n', encoding="utf-8")
    cli.chmod(0o755)
    sh = ziel / "team.config.sh"
    text = sh.read_text(encoding="utf-8")
    text, n = re.subn(r"^TEAM_CLAUDE_BIN=.*$", f'TEAM_CLAUDE_BIN="${{TEAM_CLAUDE_BIN:-{cli.as_posix()}}}"', text,
                      flags=re.M)
    assert n == 1
    for r in ROLLEN:
        text, n = re.subn(rf"^TEAM_WEG_{r}=.*$", f'TEAM_WEG_{r}="${{TEAM_WEG_{r}:-lokal}}"', text, flags=re.M)
        assert n == 1, r
    text, n = re.subn(r"^TEAM_SMOKE_TEST=.*$", 'TEAM_SMOKE_TEST="${TEAM_SMOKE_TEST:-python3 -m pytest -q}"', text,
                      flags=re.M)
    assert n == 1
    sh.write_text(text + 'TEAM_EINZELTEST="python3 -m pytest -q {datei}"\n', encoding="utf-8")
    ps1 = ziel / "team.config.ps1"
    roh = ps1.read_bytes()
    text = roh.decode("utf-8-sig")
    for r in ROLLEN:
        text, n = re.subn(rf"^\$TEAM_WEG_{r}\s*=.*$", f"$TEAM_WEG_{r} = Team-Wert 'TEAM_WEG_{r}' 'lokal'", text,
                          flags=re.M)
        assert n == 1, r
    ps1.write_bytes(roh[:3] * roh.startswith(b"\xef\xbb\xbf") + text.encode("utf-8"))
    return gerufen


def test_die_tests_der_agenten_cli_bleiben_in_einem_ganz_lokalen_projekt_gruen(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel)
    assert rc == 0, aus
    gerufen = _wie_feld_j(ziel)
    h5a._git(ziel, "add", "-A")
    h5a._git(ziel, "commit", "-qm", "wie Feld J")
    umgebung = {k: v for k, v in os.environ.items()
                if not k.startswith(("TEAM_", "CLAUDE", "WERKBANK_")) and k != "OPENROUTER_API_KEY"}
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                        *[f"team/tests/{d}" for d in BETROFFEN]], cwd=ziel, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=umgebung, timeout=900)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-1000:]
    assert not gerufen.exists(), "Tests riefen die CLI aus der Konfiguration:\n" + gerufen.read_text(encoding="utf-8")


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
