"""HM-38: `bau` schreibt Pfade mit Zeichen außerhalb von cp1252 auf stderr; messstand startet es mit UTF-8-Strömen,
damit das Feld `bericht` und die Sieb-Detailzeile einen echten Pfad tragen."""
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "messstand"))
import messen  # noqa: E402
import sieb  # noqa: E402

PFAD = "C:/Arbeit/田中/notizen/bau/bericht.md"
KIND = [sys.executable, "-c", f"import sys; sys.stderr.reconfigure(errors='replace'); "
                              f"print('werkbank: bau: Bericht: ' + {PFAD!r}, file=sys.stderr)"]


def _ausgabe(env):
    env = {k: v for k, v in env.items() if k != "PYTHONUTF8"}
    env["PYTHONLEGACYWINDOWSSTDIO"] = "1"
    r = subprocess.run(KIND, env=env, capture_output=True)
    return sieb.dekodiere(r.stderr)


def test_sieb_umgebung_traegt_pfad_unversehrt(tmp_path):
    assert PFAD in _ausgabe(sieb._umgebung(tmp_path / "n", tmp_path / "s"))


def test_messen_umgebung_traegt_pfad_unversehrt(tmp_path):
    assert PFAD in _ausgabe(messen._lauf_umgebung(tmp_path / "n", tmp_path / "s", {}))
    assert messen.BERICHT.search(_ausgabe(messen._lauf_umgebung(tmp_path / "n", tmp_path / "s", {}))).group(1).strip() == PFAD
