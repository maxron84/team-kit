"""Abnahme K12, Stufe 9 (BL-19): der Schalter --lokal der Werkbank. Die Tests der Anfrage für den Text „Für
Menschen“ lasen in `Feld H` das echte Repo (K10); im Kit prüft sie test_kit_s5c_architekt.py an einer
künstlichen Kaskade."""
import os
import subprocess
import sys
from pathlib import Path

import abschluss
import werkbank

WURZEL = Path(__file__).resolve().parent.parent
K10 = "plans/team-kaskade-10-verdichten-bilder.md"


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
