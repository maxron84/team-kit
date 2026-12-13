"""BL-438 und BL-439 (Skizze H, Welle S22): Was der Abschluss von Kaskade 1 im nächsten Projekt zeigte.

WAS IM FELD PASSIERT IST (2026-12-13)
    BL-438: Zwei Funde standen auf „an Mensch eskaliert“: Franks Test war ohne Änderung grün (K29), denn der Fix eines
    dritten Funds hatte den Fehler schon behoben, und Axels Akte sagte „Nichts ändern“. `fakten` gab dem Consultant
    für Antwort 3 nur „Reproducer-Test … gibt es nicht“ und für Antwort 5 „an Mensch eskaliert“, dazu „Lies vorher
    nichts weiter“. Er empfahl, die Tests schreiben zu lassen, und schrieb mit dem Menschen den Auftrag einer neuen
    Kaskade für zwei behobene Fehler.
    BL-439: Der Consultant gab dem Menschen den Abschluss zu fahren, während er selbst lief. Sein Vermittler hielt die
    Sperre von LM Studio; architekt.sh endete mit 42, die Meldung nannte nur die Sperre, und der Consultant sagte dem
    Menschen, seine 42 stimme nicht, es sei Exit 4 (so stand es im Briefing).

DER WEG
    `fakten` lässt Franks Fassung in einer Wegwerf-Kopie des Arbeitsbaums laufen und nennt ihr Urteil, den Auftrag,
    die Commits seither und die Akte; das Projekt bleibt, wie es ist. Die Meldung einer belegten Sperre nennt den
    Berater, wenn sein Vermittler auf seinem Port hört, und das Briefing nennt die 42 von architekt.sh.
"""
import socket
from pathlib import Path

import pytest

import abschluss
import fakten
import lmsteuerung
from test_kit_s5c_architekt import PLAN, _git, _kaskade, _schreibe

FRAGEN = "plans/kaskade-10-abschluss-fragen.md"
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
REPRO = "tests/test_hm3_probe.py"
QUELLE = "plans/frank/hm-3/stufe-1/tests/test_hm3_probe.py"
TEST = "from probe import wert\n\n\ndef test_wert_ist_eins():\n    assert wert() == 1\n"
AKTE = ("# AX-1 — Die Probe liefert 2 (Bezug: HM-3)\n\nGeschrieben von werkbank.py axel (lokal).\n\n## Root-Cause\n\n"
        "Ursache: Fund. Der Code hält die Erwartung schon.\n\n## Warum Franks Versuche scheiterten\n\n"
        "Der Test war ohne Änderung grün.\n\n## Schrittweiser Fix-Plan\n\n1. Nichts ändern: HM-3 schließen.\n")
FUND = ("\n### HM-3 — Die Probe liefert 2\n\n- **Angreifer**: Marv (lokal)\n- **Schweregrad**: hoch\n"
        "- **Status**: an Mensch eskaliert\n- **Erwartung**: wert liefert 1\n- **Ort des Fixes**: `src/probe.py`\n"
        f"- **Reproducer-Test**: `{REPRO}`\n")


def _projekt(repo, behoben=True, franks_fassung=True, test=TEST):
    """Kaskade 10 gebaut; danach liefert wert 2, Franks Auftrag legt den roten Test an, ein Fix (oder keiner), der
    Fund steht auf an Mensch eskaliert, mit Akte."""
    _kaskade(repo)
    _schreibe(repo, "pyproject.toml", PYPROJECT)
    _schreibe(repo, FRAGEN, abschluss.fragen(10, "Probe fuer den Abschluss", lokal=True, kit=("keine", "")))
    _schreibe(repo, "src/probe.py", "def wert():\n    return 2\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "feat: wert liefert 2")
    if franks_fassung:
        _schreibe(repo, QUELLE, test)
        _schreibe(repo, "plans/frank/hm-3.md", "# Frank lokal: HM-3\n")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-qm", "docs(frank): HM-3 Auftrag und Reproducer-Test für Frank lokal")
    if behoben:
        _schreibe(repo, "src/probe.py", "def wert():\n    return 1\n")
        _git(repo, "commit", "-qam", "fix(probe): wert liefert 1 (HM-2)")
    buch = repo / "plans" / "beutebuch.md"
    buch.write_text(buch.read_text(encoding="utf-8") + FUND, encoding="utf-8", newline="\n")
    _schreibe(repo, "plans/ermittlungsakten/AX-1.md", AKTE)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "docs(akte): AX-1 zu HM-3")


def _fakten(repo, capsys, antwort):
    assert fakten.main([PLAN, antwort], repo) == 0
    return capsys.readouterr().out


def test_antwort_3_nennt_franks_gruene_fassung_und_die_akte(git_repo, capsys):
    """Der Fall aus dem Feld: Franks Test ist jetzt grün, ein Fix seit dem Auftrag hat den Fehler behoben."""
    _projekt(git_repo)
    aus = _fakten(git_repo, capsys, "3")
    assert (f"  Reproducer-Test {REPRO}: nicht unter tests/; Franks Fassung liegt unter {QUELLE}; jetzt ist sie grün, "
            "ohne Änderung: Der Fehler, den sie zeigt, ist behoben.") in aus, aus[-2500:]
    assert "seither änderten den Produktivcode: " in aus and "fix(probe): wert liefert 1 (HM-2)" in aus, aus[-2500:]
    assert "Die Frage an den Menschen ist, ob der Fund überholt ist" in aus, aus[-2500:]
    assert ("  Akte AX-1 (plans/ermittlungsakten/AX-1.md): Ursache: Fund. Der Code hält die Erwartung schon. "
            "Fix-Plan: 1. Nichts ändern: HM-3 schließen.") in aus, aus[-2500:]
    assert "gibt es nicht" not in aus, aus[-2500:]


def test_das_projekt_bleibt_wie_es_ist(git_repo, capsys):
    """fakten liest nur: Franks Fassung läuft in einer Kopie, unter tests/ entsteht nichts."""
    _projekt(git_repo)
    _fakten(git_repo, capsys, "3")
    assert not (git_repo / REPRO).exists()
    assert _git(git_repo, "status", "--porcelain", "--untracked-files=all") == ""


def test_ohne_fix_ist_franks_fassung_rot(git_repo, capsys):
    _projekt(git_repo, behoben=False)
    aus = _fakten(git_repo, capsys, "3")
    assert f"Franks Fassung liegt unter {QUELLE}; jetzt ist sie rot (" in aus, aus[-2500:]
    assert "): Der Fehler besteht." in aus, aus[-2500:]
    assert "überholt" not in aus, aus[-2500:]


def test_ein_test_der_nicht_sammelt_ist_nicht_rot(git_repo, capsys):
    """Scheitert Franks Fassung schon beim Sammeln, sagt das nichts über den Fund: weder behoben noch besteht."""
    _projekt(git_repo, test="from probe import gibt_es_nicht\n\n\ndef test_x():\n    assert gibt_es_nicht()\n")
    aus = _fakten(git_repo, capsys, "3")
    assert f"Franks Fassung liegt unter {QUELLE}; jetzt läuft sie nicht sauber (" in aus, aus[-2500:]
    assert "): Ob der Fehler besteht, sagt das nicht." in aus, aus[-2500:]
    assert "Der Fehler besteht" not in aus and "ist behoben" not in aus, aus[-2500:]


def test_ohne_franks_fassung_bleibt_es_bei_gibt_es_nicht(git_repo, capsys):
    _projekt(git_repo, franks_fassung=False)
    aus = _fakten(git_repo, capsys, "3")
    assert f"  Reproducer-Test {REPRO}: gibt es nicht\n" in aus, aus[-2500:]
    assert "  Akte AX-1 (plans/ermittlungsakten/AX-1.md): Ursache: Fund." in aus, aus[-2500:]


def test_antwort_5_fragt_nach_ueberholt_statt_nach_einem_test(git_repo, capsys):
    _projekt(git_repo)
    aus = _fakten(git_repo, capsys, "5")
    assert ("- Fund HM-3: an Mensch eskaliert; Franks Test ist jetzt grün, der Fehler also behoben (Belege in "
            "Antwort 3): Frage an den Menschen, ob der Fund überholt ist\n") in aus, aus[-2000:]


def test_antwort_5_ohne_fix_fragt_wie_bisher(git_repo, capsys):
    _projekt(git_repo, behoben=False)
    aus = _fakten(git_repo, capsys, "5")
    assert "- Fund HM-3: an Mensch eskaliert\n" in aus, aus[-2000:]


# --- BL-439: Die belegte Sperre nennt den Berater ----------------------------------------------------------------

def _belegt_halten():
    sperre = lmsteuerung._sperre_nehmen(lmsteuerung.sperrdatei())
    assert sperre is not None
    return sperre


@pytest.mark.parametrize("weg", ["sitzung", "schluss"])
def test_die_belegte_sperre_nennt_den_berater(monkeypatch, weg):
    monkeypatch.setattr(lmsteuerung, "berater_laeuft", lambda port=None: True)
    sperre = _belegt_halten()
    try:
        with pytest.raises(lmsteuerung.LmStudioFehler) as fehler:
            if weg == "sitzung":
                with lmsteuerung.Sitzung():
                    pass
            else:
                lmsteuerung.schluss()
    finally:
        lmsteuerung._sperre_geben(sperre)
    text = str(fehler.value)
    assert text.startswith("ein anderer Werkbank-Lauf nutzt LM Studio (Sperre "), text
    assert "Der Berater läuft und hält die Sperre: Beende ihn mit Strg+C in seinem Terminal" in text, text


def test_ohne_berater_bleibt_die_meldung_wie_sie_war(monkeypatch):
    monkeypatch.setattr(lmsteuerung, "berater_laeuft", lambda port=None: False)
    assert lmsteuerung.belegt("s.lock") == "ein anderer Werkbank-Lauf nutzt LM Studio (Sperre s.lock); danach erneut starten"


def test_berater_laeuft_fragt_den_port():
    with socket.socket() as horcher:
        horcher.bind(("127.0.0.1", 0))
        horcher.listen(1)
        port = horcher.getsockname()[1]
        assert lmsteuerung.berater_laeuft(port) is True
    assert lmsteuerung.berater_laeuft(port) is False


def test_das_briefing_nennt_die_42_von_architekt():
    wurzel = Path(__file__).resolve().parents[3]
    for kandidat in (wurzel / "bootstrap" / "consultant.md", wurzel / ".clinerules" / "consultant.md"):
        if kandidat.is_file():
            text = kandidat.read_text(encoding="utf-8")
            assert "Exit 4 (über `architekt.sh` mit Exit 42: Meldet der Mensch 42, stimmt das)" in text
            return
    pytest.skip("kein Briefing des Beraters neben den Tests (Installation ohne --lokal)")
