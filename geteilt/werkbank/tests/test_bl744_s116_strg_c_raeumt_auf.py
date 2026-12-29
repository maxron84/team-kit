"""Skizze H, Welle S116 (Kit-BL-744): Strg+C hält einen lokalen Lauf an, und er räumt auf, auch unter Windows.

DER ANLASS (2026-12-29, der Windows-Nachweis zu Welle S33 und S36)
    In der zweiten Stufe einer Kaskade drückte ich Strg+C und fuhr dieselbe Zeile noch einmal. Unter Linux geht es dann ab
    der Stufe weiter. Unter Windows hielt der Start an: Im Baum lag der Abnahmetest der angebrochenen Stufe, „vermutlich
    die halbe Arbeit des abgebrochenen Aufrufs“.

WARUM
    Strg+C erreicht unter Windows ein Programm in eigener Prozessgruppe nicht; programmstufe.py hält es deshalb mit
    Strg+Untbr an und wartet dann auf sein Ende. Python endet davon aber auf der Stelle, ohne KeyboardInterrupt, also
    ohne zurückzusetzen. werkbank.py nimmt das Signal jetzt wie Strg+C.

WAS HIER GEPRUEFT WIRD
    (1) Der ganze Weg wie im Lauf: programmstufe.py, die Shell, werkbank.py als Programm; danach ist aufgeräumt.
    (2) Wer nach der Nachfrist noch läuft, wird beendet, wie bisher.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest
import werkbank

sys.path.insert(0, str(Path(werkbank.__file__).resolve().parent.parent / "tools"))
import programmstufe  # noqa: E402

WERKBANK = Path(werkbank.__file__).resolve()
WINDOWS = os.name == "nt"
# Das Verb stand steht hier für einen Lauf: Es wartet, und auf Strg+C räumt es erst auf und endet dann.
LAUF = f"""import runpy, sys, time
from pathlib import Path
sys.path.insert(0, {str(WERKBANK.parent)!r})
import stand


def warte(*_a, **_k):
    print("bereit", flush=True)
    try:
        while True:
            time.sleep(0.05)
    except KeyboardInterrupt:
        time.sleep(1.5)
        Path("aufgeraeumt").write_text("ja")
        raise SystemExit(130)


stand.stand = warte
sys.argv = ["werkbank.py", "stand"]
runpy.run_path({str(WERKBANK)!r}, run_name="__main__")
"""
STUR = """import signal, time
from pathlib import Path
for name in ("SIGINT", "SIGBREAK"):
    if hasattr(signal, name):
        signal.signal(getattr(signal, name), signal.SIG_IGN)
print("bereit", flush=True)
for i in range(400):
    Path("schlag").write_text(str(i))
    time.sleep(0.05)
"""


class _Mensch:
    """Die Konsole: Sobald das Programm läuft, drückt er Strg+C, einmal."""

    def __init__(self):
        self.gedrueckt = False

    def write(self, text):
        if "bereit" in text and not self.gedrueckt:
            self.gedrueckt = True
            raise KeyboardInterrupt

    def flush(self):
        pass


@pytest.fixture
def konsole():
    if WINDOWS:
        import ctypes
        if not ctypes.windll.kernel32.GetConsoleCP():
            pytest.skip("ohne Konsole gibt es kein Strg+Untbr")
    return _Mensch()


def _fahre(tmp_path, quelle, konsole):
    (tmp_path / "programm.py").write_text(quelle, encoding="utf-8")
    befehl = subprocess.list2cmdline([sys.executable, "programm.py"])
    return programmstufe.programm_fahren(befehl, str(tmp_path), 60, str(tmp_path / "aus.ausgabe"), konsole)


def test_nach_strg_c_ist_aufgeraeumt(tmp_path, konsole):
    """Bis S115 endete das Programm unter Windows ohne aufzuräumen (Exit 3221225786)."""
    code, sekunden, abgebrochen = _fahre(tmp_path, LAUF, konsole)
    aus = (tmp_path / "aus.ausgabe").read_text(encoding="utf-8", errors="replace")
    assert abgebrochen and konsole.gedrueckt, aus
    assert (tmp_path / "aufgeraeumt").exists(), f"zurück nach {sekunden:.1f} s, und nichts ist aufgeräumt:\n{aus}"
    assert sekunden < programmstufe.NACHFRIST_S, "es wartet auf das Programm, nicht auf die Frist"


def test_wer_nicht_enden_will_wird_beendet(tmp_path, konsole, monkeypatch):
    monkeypatch.setattr(programmstufe, "NACHFRIST_S", 1)
    _, _, abgebrochen = _fahre(tmp_path, STUR, konsole)
    assert abgebrochen
    time.sleep(0.3)
    vorher = (tmp_path / "schlag").read_text()
    time.sleep(0.6)
    assert (tmp_path / "schlag").read_text() == vorher, "es läuft weiter"


def test_als_modul_bleibt_das_signal_wie_es_war():
    """Nur das Programm stellt es um, nicht jeder, der werkbank lädt."""
    text = WERKBANK.read_text(encoding="utf-8")
    assert text.count("strg_untbr_wie_strg_c()") == 2
    assert text.rindex("strg_untbr_wie_strg_c()") > text.index('if __name__ == "__main__":')
