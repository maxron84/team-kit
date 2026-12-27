#!/usr/bin/env python3
"""BL-359: `smoke_warten.py warten` ohne Kennung meldete ein fremdes Gruen,
und `start` stellte eine zweite Suite neben eine laufende.

WAS GEMELDET WURDE (`Feld H`, 2026-10-29, Faelle 1 und 2 der Meldung)
    (1) Das Werkzeug schob Franks Vordergrundlauf nach zehn Minuten in den
    Hintergrund. Frank rief `warten` auf, ohne vorher `start` gerufen zu
    haben — und bekam das Gruen aus Ralphs letzter Stufe, VOR seiner
    Aenderung. Er committete darauf. (2) Zweimal stand eine Minute nach dem
    Verschieben mit `start` eine zweite Suite daneben; die zweite wurde rot,
    weil die Rolle waehrenddessen schrieb.

WAS GEBAUT IST
    `start` legt neben `smoke-<id>.log` eine Begleitdatei `smoke-<id>.lauf`
    ab: die Sitzung der Agenten-CLI (`CLAUDE_CODE_SESSION_ID`) und die PID
    des abgekoppelten Kindes. `warten` ohne Kennung nimmt in einer Sitzung nur
    deren Laeufe; keiner da: Exit 2 und "zuerst start". Ohne die Variable
    bleibt es beim juengsten eigenen Lauf (`BL-346`). Und `start` lehnt ab,
    solange ein Lauf laeuft (Log ohne `.rc`, Kind lebt): Exit 2 mit Kennung und
    Startzeit des laufenden. Ein Log ohne `.rc`, dessen Kind tot ist, ist
    abgebrochen, nicht laufend.

Die Faelle setzen und entfernen die Sitzungsvariable selbst — die Sitzung, in
der die Suite laeuft, traegt sie womoeglich (die der Triage tat es).
"""
import importlib.util
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from conftest import kit_pfad

SMOKE_WARTEN = kit_pfad("tools", "smoke_warten.py")
SITZUNG = "CLAUDE_CODE_SESSION_ID"


def _modul():
    if not SMOKE_WARTEN.is_file():
        pytest.skip("smoke_warten.py liegt hier nicht")
    spec = importlib.util.spec_from_file_location("smoke_warten_bl359",
                                                  SMOKE_WARTEN)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def _werkzeug(tmp_path, *argv, sitzung=None):
    if not SMOKE_WARTEN.is_file():
        pytest.skip("smoke_warten.py liegt hier nicht")
    umgebung = dict(os.environ)
    umgebung.pop(SITZUNG, None)
    if sitzung:
        umgebung[SITZUNG] = sitzung
    return subprocess.run([sys.executable, str(SMOKE_WARTEN), *argv],
                          cwd=tmp_path, env=umgebung, capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          timeout=60)


def _fertiger_lauf(tmp_path, kennung, rc, sitzung):
    """Ein abgeschlossener Lauf, wie `start` und `_lauf` ihn hinterlassen."""
    logs = tmp_path / ".team-logs"
    logs.mkdir(exist_ok=True)
    (logs / f"smoke-{kennung}.log").write_text(f"LAUF {kennung}\n",
                                               encoding="utf-8")
    (logs / f"smoke-{kennung}.rc").write_text(f"{rc}\n", encoding="utf-8")
    (logs / f"smoke-{kennung}.lauf").write_text(
        f"sitzung={sitzung}\npid=\n", encoding="utf-8")


def test_ein_lauf_einer_anderen_sitzung_ist_kein_gruen(tmp_path):
    """Der Feldfall (1). Gegen den alten Stand: Exit 0 und "Fertig: Exit 0
    (gruen)" — so bei der Triage nachgestellt."""
    _fertiger_lauf(tmp_path, "20261204-100000-000000", 0, "s2")
    w = _werkzeug(tmp_path, "warten", "--max", "1", sitzung="s1")
    assert w.returncode == 2, (
        f"warten ohne Kennung nahm den Lauf einer anderen Sitzung (Exit "
        f"{w.returncode}).\n{w.stderr}")
    assert "kein Lauf dieser Sitzung" in w.stderr and "start" in w.stderr
    # Wer die Kennung nennt, bekommt seinen Lauf — auch einen fremden.
    w = _werkzeug(tmp_path, "warten", "--max", "1", "20261204-100000-000000",
                  sitzung="s1")
    assert w.returncode == 0, w.stderr


def test_warten_nimmt_den_juengsten_lauf_der_eigenen_sitzung(tmp_path):
    """Der juengere Lauf gehoert einer anderen Sitzung und ist rot (5); der
    eigene ist gruen. Gegen den alten Stand: 5 — der juengste ueberhaupt."""
    _fertiger_lauf(tmp_path, "20261204-100000-000000", 0, "s1")
    _fertiger_lauf(tmp_path, "20261204-110000-000000", 5, "s2")
    w = _werkzeug(tmp_path, "warten", "--max", "1", sitzung="s1")
    assert w.returncode == 0, (
        f"warten nahm nicht den Lauf der eigenen Sitzung (Exit {w.returncode})."
        f"\n{w.stdout}\n{w.stderr}")
    assert "LAUF 20261204-100000-000000" in w.stdout
    # Ohne Sitzung bleibt es beim juengsten eigenen Lauf (BL-346).
    w = _werkzeug(tmp_path, "warten", "--max", "1")
    assert w.returncode == 5, w.stderr


def test_start_haelt_sitzung_und_kind_fest(tmp_path):
    befehl = f'"{sys.executable}" -c "pass"'
    r = _werkzeug(tmp_path, "start", "--befehl", befehl, sitzung="s7")
    assert r.returncode == 0, r.stderr
    kennung = r.stdout.strip().splitlines()[0]
    begleitung = tmp_path / ".team-logs" / f"smoke-{kennung}.lauf"
    assert begleitung.is_file(), "start legt keine Begleitdatei ab"
    zeilen = begleitung.read_text(encoding="utf-8").splitlines()
    assert "sitzung=s7" in zeilen, zeilen
    pid = [z for z in zeilen if z.startswith("pid=")]
    assert pid and pid[0][4:].isdigit(), zeilen
    assert f"warten {kennung}" in r.stderr, (
        f"Der Rat nach start nennt die Kennung nicht.\n{r.stderr}")
    w = _werkzeug(tmp_path, "warten", "--max", "30", sitzung="s7")
    assert w.returncode == 0, w.stderr


def _beenden(tmp_path):
    """Raeumt jedes noch lebende Kind dieses Tests ab."""
    for begleitung in (tmp_path / ".team-logs").glob("smoke-*.lauf"):
        for zeile in begleitung.read_text(encoding="utf-8").splitlines():
            if zeile.startswith("pid=") and zeile[4:].isdigit():
                pid = int(zeile[4:])
                if os.name == "nt":
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)],
                                   capture_output=True)
                else:
                    try:
                        os.killpg(pid, signal.SIGKILL)
                    except OSError:
                        pass


def test_ein_zweites_start_neben_einem_laufenden_lauf_lehnt_ab(tmp_path):
    """Der Feldfall (2). Gegen den alten Stand: zwei Laeufe — so bei der
    Triage nachgestellt."""
    befehl = f'"{sys.executable}" -c "import time; time.sleep(60)"'
    try:
        erst = _werkzeug(tmp_path, "start", "--befehl", befehl)
        assert erst.returncode == 0, erst.stderr
        kennung = erst.stdout.strip().splitlines()[0]
        zweit = _werkzeug(tmp_path, "start", "--befehl", befehl)
        logs = sorted((tmp_path / ".team-logs").glob("smoke-*.log"))
        assert zweit.returncode == 2, (
            f"Das zweite start endete mit {zweit.returncode} — zwei Suiten "
            f"nebeneinander ({len(logs)} Logs).\n{zweit.stderr}")
        assert kennung in zweit.stderr, zweit.stderr
        assert zweit.stdout.strip() == "", (
            "Auf stdout steht nach start die Kennung des EIGENEN Laufs — eine "
            "Ablehnung darf dort keine fremde hinterlassen.")
        assert len(logs) == 1, [p.name for p in logs]
    finally:
        _beenden(tmp_path)


def test_ein_abgebrochener_lauf_sperrt_start_nicht(tmp_path):
    """Log ohne `.rc`, das Kind ist tot: abgebrochen, nicht laufend. Die
    Kennung gehoert zu einem Kind, das es nicht mehr gibt."""
    tot = subprocess.Popen([sys.executable, "-c", "pass"])
    tot.wait()
    logs = tmp_path / ".team-logs"
    logs.mkdir()
    (logs / "smoke-20261204-090000-000000.log").write_text("", encoding="utf-8")
    (logs / "smoke-20261204-090000-000000.lauf").write_text(
        f"sitzung=\npid={tot.pid}\n", encoding="utf-8")
    r = _werkzeug(tmp_path, "start", "--befehl", f'"{sys.executable}" -c "pass"')
    assert r.returncode == 0, r.stderr
    kennung = r.stdout.strip().splitlines()[0]
    assert (logs / f"smoke-{kennung}.lauf").is_file(), (
        "Der neue Lauf hat keine Begleitdatei — ohne sie sperrt er den "
        "naechsten start nicht.")


def test_die_lebendpruefung_schickt_unter_windows_kein_signal(monkeypatch):
    """Unter Windows ist Signal 0 CTRL_C_EVENT: `os.kill(pid, 0)` schickte
    ein Strg+C, statt zu pruefen."""
    modul = _modul()
    gefragt = []
    monkeypatch.setattr(modul, "_lebt_windows",
                        lambda pid: gefragt.append(pid) or True)

    def kein_signal(*_argumente):
        raise AssertionError("os.kill gerufen")

    monkeypatch.setattr(modul.os, "kill", kein_signal)
    assert modul._lebt(4711, betriebssystem="nt") is True
    assert gefragt == [4711]


def test_die_lebendpruefung_kennt_lebende_und_tote():
    modul = _modul()
    if os.name == "nt":
        pytest.skip("POSIX-Zweig; der Windows-Zweig ist oben attrappiert")
    kennung = "20261204-120000-000000"
    kind = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)",
                             "_lauf", f".team-logs/smoke-{kennung}.log"])
    befehl = Path(f"/proc/{kind.pid}/cmdline")
    try:
        # BL-645: Unter Last steht dort gleich nach dem Start noch die
        # Kommandozeile dieses Tests; erst danach ist es das Kind.
        eigene = Path("/proc/self/cmdline")
        frist = time.monotonic() + 10
        while (befehl.parent.is_dir()
               and befehl.read_bytes() == eigene.read_bytes()
               and time.monotonic() < frist):
            time.sleep(0.001)
        # Direkt nach dem Start ist die Kommandozeile in /proc einen
        # Augenblick leer — auch das ist ein lebendes Kind.
        assert modul._lebt(kind.pid, kennung) is True
        if befehl.parent.is_dir():
            frist = time.monotonic() + 10
            while not befehl.read_bytes() and time.monotonic() < frist:
                time.sleep(0.01)
            assert modul._lebt(kind.pid, kennung) is True
            # Eine neu vergebene PID: Die Kommandozeile nennt einen anderen Lauf.
            assert modul._lebt(kind.pid, "20261204-130000-000000") is False
    finally:
        kind.kill()
        kind.wait()
    assert modul._lebt(kind.pid, kennung) is False
    assert modul._lebt(None) is False


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
