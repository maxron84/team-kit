#!/usr/bin/env python3
"""BL-346: `smoke_warten.py warten` ohne Kennung nahm den Lauf mit dem
groessten Namen — ein einziges fremdes `smoke-*.log` hielt es fuer immer
bei 75.

WAS GEMELDET WURDE (`Feld B`, 2026-10-26)
    In `.team-logs/` lag ein `smoke-stufe158-1790169213.log` ohne `.rc`, von
    einem eigenen Skript des Projekts. `_juengster()` sortierte nach Namen,
    `s` steht hinter jeder Ziffer, und `warten` ohne Kennung wartete auf
    diesen fremden Lauf — bis Frist oder Budget erschoepft waren. Genau der
    Ausgang, gegen den `BL-281` gebaut ist.

WAS GEBAUT IST
    `warten` ohne Kennung nimmt nur Namen im eigenen Format
    (`smoke-JJJJMMTT-hhmmss-ffffff.log`); dort ist die Namensordnung die
    Zeitordnung. Die Aenderungszeit taugt nicht: Ein fremdes Log kann juenger
    sein. Und der Nachsatz beider Bahnen nennt `warten <kennung>` und sagt,
    woher die Kennung kommt — `start` druckt sie als erste Zeile.

Die Faelle laufen OHNE `CLAUDE_CODE_SESSION_ID`: Mit ihr waehlt `warten`
zusaetzlich nach der Sitzung (`BL-359`, eigene Datei), und die Sitzung, in der
die Suite laeuft, traegt die Variable womoeglich.
"""
import importlib.util
import os
import subprocess
import sys

import pytest

from conftest import Variable, kit_pfad

SMOKE_WARTEN = kit_pfad("tools", "smoke_warten.py")
FREMD = "smoke-stufe158-1790169213.log"


def _modul():
    if not SMOKE_WARTEN.is_file():
        pytest.skip("smoke_warten.py liegt hier nicht")
    spec = importlib.util.spec_from_file_location("smoke_warten_bl346",
                                                  SMOKE_WARTEN)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def _werkzeug(tmp_path, *argv):
    if not SMOKE_WARTEN.is_file():
        pytest.skip("smoke_warten.py liegt hier nicht")
    umgebung = dict(os.environ)
    umgebung.pop("CLAUDE_CODE_SESSION_ID", None)
    return subprocess.run([sys.executable, str(SMOKE_WARTEN), *argv],
                          cwd=tmp_path, env=umgebung, capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          timeout=60)


def _fremdes_log(tmp_path):
    (tmp_path / ".team-logs").mkdir(exist_ok=True)
    (tmp_path / ".team-logs" / FREMD).write_text("", encoding="utf-8")


def test_ein_fremdes_log_haelt_warten_nicht_auf(tmp_path):
    """Der Feldfall. Gegen den alten Stand: 75 mit der fremden Kennung."""
    _fremdes_log(tmp_path)
    befehl = (f'"{sys.executable}" -c "import sys; print(\'EIGENER LAUF\'); '
              f'sys.exit(4)"')
    r = _werkzeug(tmp_path, "start", "--befehl", befehl)
    assert r.returncode == 0, r.stderr
    w = _werkzeug(tmp_path, "warten", "--max", "20")
    assert w.returncode == 4, (
        f"warten ohne Kennung endete mit {w.returncode} statt mit dem "
        f"Exit-Code des eigenen Laufs (4) — es wartet auf das fremde Log."
        f"\n{w.stdout}\n{w.stderr}")
    assert "EIGENER LAUF" in w.stdout
    assert "stufe158" not in w.stderr


def test_nur_fremde_logs_sind_kein_lauf(tmp_path):
    """Gegen den alten Stand: 75 statt "kein Smoke-Lauf gefunden"."""
    _fremdes_log(tmp_path)
    w = _werkzeug(tmp_path, "warten", "--max", "1")
    assert w.returncode == 2, (
        f"Mit nur fremden Logs endete warten mit {w.returncode}: Es haelt ein "
        f"fremdes Log fuer einen Lauf.\n{w.stderr}")
    assert "kein Smoke-Lauf gefunden" in w.stderr, w.stderr


def test_nur_das_eigene_namensformat_zaehlt(tmp_path, monkeypatch):
    modul = _modul()
    monkeypatch.chdir(tmp_path)
    logs = tmp_path / ".team-logs"
    logs.mkdir()
    for name in (FREMD, "smoke-x.log", "smoke-20261204-100000-000000-kopie.log",
                 "smoke-20261204-100000.log", "smoke-20261204-100000-000000.log",
                 "smoke-20261203-235959-999999.log",
                 "smoke-20261204-100000-000000.rc"):
        (logs / name).write_text("", encoding="utf-8")
    assert modul._eigene_laeufe() == ["20261203-235959-999999",
                                      "20261204-100000-000000"]


def test_der_nachsatz_nennt_die_kennung_und_ihre_herkunft(tmp_path, schale):
    """Beide Bahnen gleich — `test_bl112`/`test_bl117` halten die Prompts
    gegeneinander, die Briefings an der 45-Zeilen-Grenze bleiben unberuehrt."""
    lib = schale.lib_kopieren(tmp_path)
    r = schale.lauf([Variable("SMOKE_ZEILE"), Variable("SMOKE_SUFFIX")],
                    cwd=tmp_path, lib=lib,
                    env={"TEAM_SMOKE_TEST": "./smoke.sh",
                         "TEAM_SMOKE_TEST_TIMEOUT": "900"})
    assert r.returncode == 0, r.stderr
    assert r.stdout.count("smoke_warten.py warten <kennung>") == 2, (
        f"{schale.name}: Der Warteruf nennt die Kennung nicht — ohne sie nimmt "
        f"warten den juengsten Lauf, auch einen fremden.\n{r.stdout}")
    assert r.stdout.count("druckt als erste Zeile seine Kennung") == 2, (
        f"{schale.name}: Der Nachsatz sagt nicht, woher die Kennung kommt."
        f"\n{r.stdout}")


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
