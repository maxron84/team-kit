"""Abnahme K12, Stufe 9 (BL-19): die Anfrage für den Text „Für Menschen“ aus Plan, Tabellen und den
Antworten 1 bis 5, und der Schalter --lokal der Werkbank — am echten Repo (K10)."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

import abschluss
import werkbank

WURZEL = Path(__file__).resolve().parent.parent
K10 = "plans/team-kaskade-10-verdichten-bilder.md"
ANTWORTEN = {1: "A1", 2: "Zeile eins\n\nZeile zwei", 3: "A3", 4: "A4", 5: "A5"}

# K30: Diese Tests lesen die Git-Geschichte des Projekts oder suchen dessen Wurzel mit git. In der Wegwerf-Kopie
# ohne .git (bau je Versuch) laufen sie nicht, nur in der vollen Suite im Repo.
NUR_IM_REPO = pytest.mark.skipif(not (WURZEL / ".git").exists(), reason="braucht git im Projekt (K30: Kopie ohne .git)")


def test_schalter_lokal(monkeypatch):
    aufrufe = []
    monkeypatch.setattr(abschluss, "verb", lambda *args: aufrufe.append(args) or 0)
    assert werkbank.main(["abschluss", K10, "--ziel", "x.md", "--lokal"]) == 0
    assert werkbank.main(["abschluss", K10]) == 0
    # K16 (BL-13): ohne Schalter None (werkbank.toml entscheidet); vorher wie nachher grün.
    assert aufrufe in ([(K10, "x.md", True), (K10, None, False)], [(K10, "x.md", True), (K10, None, None)])


def test_verb_nimmt_lokal_an(tmp_path):
    # kein Plan einer Kaskade: Exit 3 wie bisher, auch mit --lokal (kein Programmfehler beim Aufruf)
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    r = subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), "abschluss", "plans/backlog.md",
                        "--ziel", str(tmp_path / "x.md"), "--lokal"], cwd=WURZEL, env=env, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 3 and "werkbank: abschluss:" in r.stderr, r.stderr[-300:]
