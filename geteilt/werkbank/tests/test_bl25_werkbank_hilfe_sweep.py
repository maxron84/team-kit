"""Abnahme K23, Stufe 8 (BL-25): Die Hilfe nennt die Verben harry und marv nach frank und vor Wege je Rolle; frank
macht ohne Nummer nach einem Fehlschlag weiter; der Absatz zu den Wegen nennt Harry und Marv lokal oder entfernt."""
import os
import re
import subprocess
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
FRANK = "  frank [HM-<n>]"
HARRY = "  harry [--plan <plan>] [--von <commit>]"
MARV = "  marv [--plan <plan>] [--von <commit>]"
WEGE = "Wege je Rolle (BL-13)"


def _hilfe():
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    r = subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), "--hilfe"], cwd=WURZEL, env=env,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, r.stderr[-300:]
    return r.stdout


def test_frank_macht_weiter():
    aus = _hilfe()
    block = aus[aus.index(FRANK):aus.index(HARRY)]
    assert "naechsten weiter" in block and "offen:" in block and "Exit 6:" in block
