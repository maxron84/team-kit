"""Abnahme K24, Stufe 17 (BL-25): Die Hilfe nennt das Verb axel nach marv und vor Wege je Rolle, mit Akte, neuem
Test und Exit-Codes; bei frank den Fix-Plan und den neuen Ausgang von Exit 6; der Absatz zu den Wegen nennt Axel
lokal oder entfernt. Die bisherigen Zeilen zu harry und marv bleiben."""
import os
import subprocess
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
FRANK = "  frank [HM-<n>]"
HARRY = "  harry [--plan <plan>] [--von <commit>]"
MARV = "  marv [--plan <plan>] [--von <commit>]"
AXEL = "  axel [HM-<n>]"
WEGE = "Wege je Rolle (BL-13)"


def _hilfe():
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    r = subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), "--hilfe"], cwd=WURZEL, env=env,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, r.stderr[-300:]
    return r.stdout


def test_frank_mit_fix_plan_und_exit_6():
    aus = _hilfe()
    block = aus[aus.index(FRANK):aus.index(HARRY)]
    assert 'Mit Status "Fix-Plan liegt vor" steht Axels Akte im Plan unter lesen' in block
    assert 'Exit 6: nicht behoben; Status "an Axel uebergeben"' in block and '"an Mensch eskaliert"' in block
    assert "der Status bleibt" not in block
