"""BL-436 (Skizze H, Welle S20): Axel erkannte ein Doppel nur in einem Projekt in Python.

WAS IM FELD PASSIERT IST (2026-12-12)
    In einem Projekt in Bash fand Harry einen Fehler im Skript unter src/, Marv danach zweimal denselben Fehler mit
    anderen Eingaben. Franks Fix zum ersten Fund behob alle drei; die Tests der beiden anderen waren danach ohne
    Änderung grün (K29). Axel sollte sie als Doppel erkennen, bekam aber keinen Kandidaten, denn doppel_kandidaten
    nahm nur Dateien src/….py. Seine Akte sagte selbst, dass der Code den Fall schon abfängt; „Doppel“ durfte er ohne
    Kandidaten nicht sagen, und beide Funde gingen an den Menschen.

DER WEG
    Die Endungen kommen aus der Tabelle der Sprachen (wege.SPRACHEN), wie in frank.pruefe seit Welle S8c2: in
    doppel_kandidaten und im Rückfall von ermittle ohne Franks Plan. anfrage_gruen nennt die Sprache wie anfrage und
    zäunt jede Datei in ihrer Sprache ein. Sitzung und Modell sind Attrappen, unter tmp_path.
"""
import shutil
import subprocess
from types import SimpleNamespace

import pytest

import axel
import frank
import lmsteuerung
import sweep

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n'
SKRIPT = ('#!/usr/bin/env bash\n# wert: gibt den Wert aus; ein leerer Wert ist ein Fehler (Fix zu HM-2)\n'
          'wert() {\n    if [ -z "${1:-}" ]; then\n        echo "werkzeug: leerer Wert" >&2\n        return 1\n'
          '    fi\n    printf \'%s\\n\' "$1"\n}\n\nif [ "${BASH_SOURCE[0]}" = "$0" ]; then\n    wert "$@"\nfi\n')
BUCH = ("# Beutebuch\n\n## Funde\n\n"
        "### HM-1 — `werkzeug`: Hilfe fehlt\n- **Status**: erledigt (Frank-Fix, abc1111)\n"
        "- **Erwartung**: --hilfe zeigt die Hilfe.\n- **Ort des Fixes**: `src/anderes.sh` (`hilfe`)\n"
        "- **Reproducer-Test**: `tests/test_hm1_anderes.py`\n\n"
        "### HM-2 — `werkzeug`: leerer Wert gilt als Erfolg\n- **Status**: erledigt (Frank-Fix, abc2222)\n"
        "- **Erwartung**: Ein leerer Wert endet mit Exit 1.\n- **Ort des Fixes**: `src/werkzeug.sh` (`wert`)\n"
        "- **Reproducer-Test**: `tests/test_hm2_werkzeug.py`\n\n"
        "### HM-3 — `werkzeug`: leere Eingabe ohne Meldung\n- **Status**: an Axel übergeben\n"
        "- **Reproschritte**: `wert \"\"` im Skript.\n- **Erwartung**: Exit 1 und eine Meldung auf stderr.\n"
        "- **Ort des Fixes**: `src/werkzeug.sh` (`wert`)\n- **Reproducer-Test**: `tests/test_hm3_werkzeug.py`\n")
PLAN = "plans/frank/hm-3.md"
QUELLE = "plans/frank/hm-3/stufe-1/tests/test_hm3_werkzeug.py"
TEST = ("import subprocess\nfrom pathlib import Path\n\nSKRIPT = Path(__file__).resolve().parents[1] / \"src\" / "
        "\"werkzeug.sh\"\n\n\ndef test_leerer_wert_endet_mit_exit_1():\n"
        "    r = subprocess.run([\"bash\", str(SKRIPT), \"\"], capture_output=True, text=True, timeout=30)\n"
        "    assert r.returncode == 1\n    assert r.stderr.startswith(\"werkzeug: \")\n")


def _akte(ursache):
    return (f"### Ursache\n{ursache}\n### Warum Franks Versuche scheiterten\nDer Test war ohne Änderung grün.\n"
            "### Fix-Plan\n1. Nichts zu ändern.\n")


def _projekt(git_repo, tmp_path, mit_plan=True):
    f = frank.fund(BUCH, "HM-3")
    dateien = {"pyproject.toml": PYPROJECT, "src/werkzeug.sh": SKRIPT, "plans/beutebuch.md": BUCH}
    if mit_plan:
        dateien.update({QUELLE: TEST, PLAN: frank.plan_text(f, ["src/werkzeug.sh"], [])})
    for name, inhalt in dateien.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    notiz = tmp_path / "protokoll-notizen" / "axel" / "hm-3.md"
    notiz.parent.mkdir(parents=True, exist_ok=True)
    notiz.write_text("# Frank lokal: HM-3, Exit 6\n\nHM-3: Test ohne Änderung grün\n", encoding="utf-8")
    return git_repo


class _Sitzung:
    def __init__(self, url=None):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def modell(self, schluessel):
        return 0.5


def _modell(monkeypatch, antwort):
    gesehen = []
    erg = SimpleNamespace(text=antwort, einlesen_s=1.0, erzeugen_s=2.0, prompt_token=100, ausgabe_token=50,
                          denk_token=10)
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(sweep, "suche", lambda url, modell, text: gesehen.append(text) or [(erg, "", 1.0)])
    return gesehen


def _status(repo):
    return frank.fund((repo / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-3")["status"]


def test_kandidaten_auch_an_einem_skript_in_bash():
    """Der Fall aus dem Feld: Der erledigte Fund am selben Skript ist Kandidat, der an einem anderen nicht."""
    f = frank.fund(BUCH, "HM-3")
    assert [k["hm"] for k in axel.doppel_kandidaten(BUCH, f)] == ["HM-2"]


def test_eine_gemeinsame_datei_ohne_code_macht_keinen_kandidaten():
    buch = BUCH.replace("`src/werkzeug.sh` (`wert`)\n- **Reproducer-Test**: `tests/test_hm2",
                        "`src/liesmich.txt`\n- **Reproducer-Test**: `tests/test_hm2").replace(
        "`src/werkzeug.sh` (`wert`)\n- **Reproducer-Test**: `tests/test_hm3",
        "`src/werkzeug.sh`, `src/liesmich.txt`\n- **Reproducer-Test**: `tests/test_hm3")
    assert axel.doppel_kandidaten(buch, frank.fund(buch, "HM-3")) == []


def test_anfrage_gruen_nennt_bash_und_zaeunt_das_skript_ein():
    f = frank.fund(BUCH, "HM-3")
    text = axel.anfrage_gruen(f, "Frank: grün", "tests/test_hm3_werkzeug.py", TEST,
                              axel.doppel_kandidaten(BUCH, f), {"src/werkzeug.sh": SKRIPT})
    erster = axel.AXEL_GRUEN.replace("eines Python-Projekts", "eines Bash-Projekts")
    assert erster != axel.AXEL_GRUEN
    assert text.startswith(erster + "\n\n" + axel.REGELN_GRUEN + "\n\n=== FUND ===\n")
    assert "=== TEST tests/test_hm3_werkzeug.py ===\n```python\nimport subprocess\n" in text
    assert "=== ERLEDIGTE FUNDE AN DENSELBEN DATEIEN ===\n### HM-2 — `werkzeug`: leerer Wert gilt als Erfolg\n" in text
    assert "--- src/werkzeug.sh ---\n```bash\n#!/usr/bin/env bash\n" in text


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt: Franks Test ruft das Skript")
def test_ein_doppel_im_projekt_in_bash_wird_ueberholt(git_repo, tmp_path, monkeypatch):
    """Der Weg aus dem Feld bis zum Status: Franks Test ist ohne Änderung grün, Axel sieht HM-2 als Kandidaten, und
    seine Antwort „Doppel HM-2“ ist in Form."""
    projekt = _projekt(git_repo, tmp_path)
    gesehen = _modell(monkeypatch, _akte("Doppel HM-2: Der Fix zu HM-2 hält die Erwartung schon."))
    code, meldung = axel.ermittle(projekt, "HM-3")
    assert code == 0, meldung
    assert _status(projekt) == "überholt (Doppel von HM-2, AX-1)"
    (text,) = gesehen
    assert text.startswith(axel.AXEL_GRUEN.replace("eines Python-Projekts", "eines Bash-Projekts"))
    assert "=== ERLEDIGTE FUNDE AN DENSELBEN DATEIEN ===\n### HM-2 — " in text
    assert "--- src/werkzeug.sh ---\n```bash\n" in text
    assert "Ursache: Doppel (HM-2)." in (projekt / "plans/ermittlungsakten/AX-1.md").read_text(encoding="utf-8")


def test_ohne_franks_plan_liest_axel_das_skript(git_repo, tmp_path, monkeypatch):
    """Der Rückfall ohne Plan: Axel bekommt das Skript unter src/ und den Satz mit Bash, nicht keine Datei."""
    projekt = _projekt(git_repo, tmp_path, mit_plan=False)
    gesehen = _modell(monkeypatch, _akte("Fund: Die Erwartung widerspricht einer anderen Zusage."))
    code, meldung = axel.ermittle(projekt, "HM-3")
    assert code == 0, meldung
    (text,) = gesehen
    assert text.startswith(axel.AXEL.replace("eines Python-Projekts", "eines Bash-Projekts"))
    assert "--- src/werkzeug.sh ---\n```bash\n" in text
    assert _status(projekt) == frank.AN_MENSCH


@pytest.mark.parametrize("pfad", ["src/a.py", "src/werkzeug.sh"])
def test_jede_sprache_der_tabelle_zaehlt(pfad):
    assert pfad.endswith(axel._code_endungen())
