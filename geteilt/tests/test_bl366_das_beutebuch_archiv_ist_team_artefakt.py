#!/usr/bin/env python3
"""BL-366: `schreibzone.py` hielt das Beutebuch-Archiv, das
`beutebuch.py archiviere` selbst anlegt, fuer eine fremde Datei.

DER FELDBEFUND (`Feld H`, 2026-11-02)
    Das Beutebuch war ueber ein 32K-Fenster gewachsen; der Architekt rotierte
    es mit `beutebuch.py archiviere`. Danach nannte der Statusbericht am Ende
    der naechsten Vollautomatik `plans/beutebuch-archiv.md` unter "Im
    Plan-Ordner, weder Team-Artefakt noch Bestand" und riet, es in
    `TEAM_PLAN_ORDNER_BESTAND` einzutragen. Die Datei hat das Kit angelegt,
    nicht das Projekt.

WAS GEBAUT IST
    `beutebuch-archiv.md` steht in `TEAM_ARTEFAKTE`. Eine Kopie des Namens,
    kein Import - jedes Werkzeug laeuft allein; dieser Test haelt beide Namen
    gegeneinander, damit sie nicht wieder auseinanderlaufen. Beschreibbar
    bleibt das Archiv wie das Backlog-Archiv (eine Sperre braeuchte eine
    Guard-Regel im Planordner, gegen `BL-51`).
"""
import subprocess
import sys
from pathlib import Path

from conftest import kit_pfad

REPO_ROOT = Path(__file__).resolve().parents[2]
for _tools in (REPO_ROOT / "geteilt" / "tools", kit_pfad("tools")):
    if Path(_tools).is_dir():
        sys.path.insert(0, str(_tools))
        break
import beutebuch  # noqa: E402
import schreibzone  # noqa: E402

SCHREIBZONE_PY = kit_pfad("tools", "schreibzone.py")


def test_das_archiv_nach_der_rotation_wird_nicht_gemeldet(tmp_path):
    """Der Feldfall ueber denselben Aufruf wie der Statusbericht. Vorher:
    Exit 3 und der Rat, das Archiv als Bestand einzutragen."""
    plan = tmp_path / "plans"
    plan.mkdir()
    for name in ("beutebuch.md", "beutebuch-archiv.md"):
        (plan / name).write_text("# Beutebuch\n", encoding="utf-8")
    r = subprocess.run([sys.executable, str(SCHREIBZONE_PY), "pruefen",
                        "--wurzel", str(tmp_path), "--plan-ordner", "plans",
                        "--bestand", "", "--weiterer", ""],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    assert r.returncode == 0 and "beutebuch-archiv.md" not in r.stdout, (
        f"Das Archiv, das beutebuch.py selbst anlegt, gilt als fremde Datei "
        f"(BL-366, Exit {r.returncode}):\n{r.stdout}{r.stderr}")


def test_beide_werkzeuge_kennen_dieselben_namen():
    """Die Namen, die `beutebuch.py` im Plan-Ordner anlegt, sind fuer
    `schreibzone.py` Team-Artefakte. Benennt einer der beiden um, wird dieser
    Fall rot, statt dass der Hinweis still wiederkommt."""
    for pfad in (beutebuch.BEUTEBUCH, beutebuch.ARCHIV):
        assert schreibzone._team_artefakt(pfad.name), (
            f"{pfad.name} legt beutebuch.py an, schreibzone.py kennt den "
            f"Namen nicht als Team-Artefakt (BL-366).")
