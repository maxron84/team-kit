"""Welle S71 (Kit-BL-568, Kit-BL-569): was Kaskade 6 in `Feld L` zeigte, ohne Modell.

Kaskade 6 lief am 2026-12-22 sauber durch: der Plan in einem Lauf, der Bau in 90 Sekunden, die Handabnahme „A“.
Zwei Lücken der Werkbank:
(1) Harry und Marv sahen nicht, was schon gemeldet war. Von zwölf Funden waren sieben Doppel desselben Fehlers, einer
    Formel an zwei Stellen, und einer widersprach dem ersten. Jetzt steht im Auftrag eines Punkts der Abschnitt
    SCHON GEMELDET: je offener Fund Nummer, Titel und die Realität, die die Stelle im Code nennt (Kit-BL-568). Der Ort
    des Fixes steht dort nicht: Er nennt jede Funktion, die der Fund erwähnt, und hätte die zweite Stelle verdeckt.
(2) Der Berater nannte im Closeout einen Punkt offen, „ein Beleg dafür fehlt“, obwohl ein Fall des Abnahmetests ihn
    prüfte: Die Belege für Antwort 1 nannten nur die Datei. Jetzt nennen sie je Stufe die Fälle (Kit-BL-569).
"""
import subprocess
from pathlib import Path
from types import SimpleNamespace

import fakten
import frank
import lmrest
import lmsteuerung
import pytest
import sweep
import test_bl34_sweep_punkt_teile as teile34
from test_kit_s5c_architekt import PLAN as PLAN10
from test_kit_s5c_architekt import _kaskade, _schreibe
from test_kit_s7c_nachbesserung import AUFTRAG, ENTSCHEIDE, _fragen

PLAN = "plans/team-kaskade-9-probe.md"
ERLEDIGT = "erledigt (Frank-Fix, 1234567)"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _block(n, titel, status, realitaet="`f` rechnet falsch.", folge=""):
    """Ein Fundblock in der Form, die sweep.block schreibt; folge sind eingerückte Folgezeilen der Realität."""
    return (f"### HM-{n} — {titel}\n- **Angreifer**: Harry (lokal)\n- **Schweregrad**: mittel\n"
            f"- **Status**: {status}\n- **Erwartung**: Zusicherung \"x\": y\n- **Realität**: {realitaet}\n{folge}"
            f"- **Ort des Fixes**: `src/liga.py` (`f`, `g`)\n- **Reproducer-Test**: `tests/test_hm{n}_liga.py`\n")


def _buch(*bloecke):
    """Ein Beutebuch mit Vorlage (sie zählt nie) und den Funden."""
    return ("# Beutebuch\n\n## Vorlage\n\n### HM-0 — Vorlage\n- **Status**: an Frank übergeben\n"
            "- **Realität**: <was der Code tut>\n\n## Funde\n\n" + "\n".join(bloecke))


# --- (1) SCHON GEMELDET -------------------------------------------------------------------------------------------

def test_ohne_offenen_fund_kein_abschnitt():
    assert sweep.gemeldet("") == ""
    assert sweep.gemeldet(_buch(_block(1, "alt", ERLEDIGT), _block(2, "doppelt", "überholt (Doppel von HM-1, AX-1)"),
                                _block(3, "kein Fehler", "überholt"))) == ""


def test_die_offenen_funde_mit_ihrer_realitaet():
    buch = _buch(_block(12, "Saison zu kurz", frank.OFFEN, "`_cmd_spieltag` berechnet `gesamt = 2 * (n - 1)`",
                        "  und bricht nach Runde 8\n  ab.\n"),
                 _block(13, "behoben", ERLEDIGT),
                 _block(15, "Obergrenze", frank.AN_MENSCH, "`_spielplan` liefert Paarungen."),
                 _block(16, "bei Axel", frank.AN_AXEL), _block(17, "mit Akte", frank.FIX_PLAN),
                 _block(18, "von Hand", "offen"))
    assert sweep.gemeldet(buch) == sweep.GEMELDET + (
        "- HM-12 — Saison zu kurz. Realität: `_cmd_spieltag` berechnet `gesamt = 2 * (n - 1)` und bricht nach "
        "Runde 8 ab.\n"
        "- HM-15 — Obergrenze. Realität: `_spielplan` liefert Paarungen.\n"
        "- HM-16 — bei Axel. Realität: `f` rechnet falsch.\n"
        "- HM-17 — mit Akte. Realität: `f` rechnet falsch.\n"
        "- HM-18 — von Hand. Realität: `f` rechnet falsch.\n")


def test_der_ort_des_fixes_steht_nicht_darin():
    """Der Ort nennt jede Funktion, die der Fund erwähnt; in Kaskade 6 nannte HM-14 auch die zweite Stelle, deren
    Fehler erst HM-16 behob. Die Stelle sagt die Realität."""
    text = sweep.gemeldet(_buch(_block(14, "abgeschnitten", frank.OFFEN)))
    assert "Ort" not in text.split("===\n", 1)[1].split("\n", 1)[1] and "`g`" not in text


def test_lang_und_viele():
    lang = "x" * (sweep.GEMELDET_REALITAET + 50)
    bloecke = [_block(n, f"Fund {n}", frank.OFFEN, lang if n == 20 else "kurz.") for n in range(1, 21)]
    zeilen = sweep.gemeldet(_buch(*bloecke))[len(sweep.GEMELDET):].splitlines()
    assert len(zeilen) == sweep.GEMELDET_HOECHSTENS == 12
    assert zeilen[0] == "- HM-9 — Fund 9. Realität: kurz."
    assert zeilen[-1].startswith("- HM-20 — Fund 20. Realität: x")
    assert zeilen[-1].split("Realität: ", 1)[1] == "x" * sweep.GEMELDET_REALITAET + " …"


def test_ein_fund_ohne_realitaet_nur_mit_titel():
    buch = _buch("### HM-3 — knapp\n- **Status**: an Frank übergeben\n"
                 "- **Reproducer-Test**: `tests/test_hm3_x.py`\n")
    assert sweep.gemeldet(buch) == sweep.GEMELDET + "- HM-3 — knapp\n"


def test_die_regel_laesst_die_zweite_stelle_zu():
    regel = " ".join(sweep.GEMELDET.split())
    assert regel.startswith("=== SCHON GEMELDET ===")
    assert "Melde keinen davon noch einmal, auch nicht mit anderen Worten, von einer anderen Naht aus" in regel
    assert ("Macht eine Stelle im Code, die keine dieser Realitäten nennt, denselben Fehler, ist das ein neuer Fund: "
            "Nenne die Stelle dann im Titel.") in regel


@pytest.fixture
def repo(git_repo):
    (git_repo / "src").mkdir()
    (git_repo / "plans").mkdir()
    (git_repo / "src" / "rechner.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    (git_repo / "plans" / "beutebuch.md").write_text(_buch(_block(7, "alt", ERLEDIGT)), encoding="utf-8")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "von")
    (git_repo / "src" / "rechner.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
    _git(git_repo, "commit", "-q", "-am", "stand")
    return git_repo


def _modell(monkeypatch, antwort="KEIN FUND"):
    anfragen = []

    def auftrag(url, modell, text, **_):
        anfragen.append(text)
        return SimpleNamespace(text=antwort, einlesen_s=1.0, erzeugen_s=2.0, prompt_token=100, ausgabe_token=50,
                               denk_token=10)
    monkeypatch.setattr(lmsteuerung, "Sitzung", teile34._Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    return anfragen


def _punkt(repo):
    von, stand = _git(repo, "rev-parse", "HEAD~1").strip(), _git(repo, "rev-parse", "HEAD").strip()
    return sweep.pruefe_punkt(repo, "marv", PLAN, 1, "rechner: add", ([], []), von, stand, ["src/rechner.py"])


def test_der_auftrag_traegt_die_offenen_funde(repo, monkeypatch):
    anfragen = _modell(monkeypatch)
    assert _punkt(repo) == ("ohne", "geprüft, ohne Befund")
    assert "SCHON GEMELDET" not in anfragen[0], "HM-7 ist erledigt, kein Abschnitt"
    (repo / "plans" / "beutebuch.md").write_text(
        _buch(_block(7, "alt", ERLEDIGT), _block(8, "add zieht ab", frank.OFFEN, "`add` rechnet `a - b`.")),
        encoding="utf-8")
    assert _punkt(repo) == ("ohne", "geprüft, ohne Befund")
    assert anfragen[1].endswith(sweep.GEMELDET + "- HM-8 — add zieht ab. Realität: `add` rechnet `a - b`.\n")
    assert anfragen[1].startswith(sweep.MARV) and "=== DATEIEN ===" in anfragen[1]


def test_auch_die_teile_tragen_sie(git_repo, monkeypatch):
    repo = teile34._repo(git_repo, teile34.VON, teile34.VON.replace("a + b", "a - b"))
    (repo / "plans" / "beutebuch.md").write_text(_buch(_block(9, "sub zählt", frank.OFFEN, "`sub` rechnet.")),
                                                 encoding="utf-8")
    aufrufe = teile34._modell(monkeypatch, [teile34._leer(), teile34._leer(), teile34._erg("KEIN FUND"),
                                            teile34._erg("KEIN FUND")])
    assert teile34._punkt(repo) == ("ohne", "geprüft, ohne Befund")
    assert len(aufrufe) == 4
    abschnitt = sweep.GEMELDET + "- HM-9 — sub zählt. Realität: `sub` rechnet.\n"
    assert all(abschnitt in text for text in aufrufe), "jeder Auftrag, auch je Teil"
    assert "=== TEIL 1 VON 2 ===" in aufrufe[2] and "=== TEIL 2 VON 2 ===" in aufrufe[3]


def test_ein_doppel_wie_vorher_wird_vermutung(repo, monkeypatch):
    """Die Prüfung ohne Modell bleibt: gleiche Zusage am gleichen Ort ist ein Doppel (K25)."""
    fund = ("### add zieht ab\n- **Schweregrad**: mittel\n- **Reproschritte**:\n  1. add(2, 3)\n"
            "- **Erwartung**: Zusicherung \"x\": 5\n- **Realität**: -1\n")
    (repo / "plans" / "beutebuch.md").write_text(_buch(_block(8, "add zieht ab", frank.OFFEN)).replace(
        "`src/liga.py` (`f`, `g`)", "`src/rechner.py`"), encoding="utf-8")
    _git(repo, "commit", "-qam", "HM-8")
    _modell(monkeypatch, fund)
    von, stand = _git(repo, "rev-parse", "HEAD~2").strip(), _git(repo, "rev-parse", "HEAD~1").strip()
    art, zeile = sweep.pruefe_punkt(repo, "harry", PLAN, 1, "rechner: add", ([], []), von, stand,
                                    ["src/rechner.py"])
    assert art == "vermutung" and zeile.startswith("Doppel von HM-8: ")


# --- (2) Die Fälle des Abnahmetests in den Belegen für Antwort 1 --------------------------------------------------

def test_faelle_im_test(tmp_path):
    pfad = tmp_path / "tests" / "test_k6_stufe3.py"
    pfad.parent.mkdir()
    pfad.write_text("import pytest\n\n\ndef hilfe():\n    pass\n\n\ndef test_cmd_spieltag_ohne_datenbank():\n"
                    "    assert True\n\n\nclass TestReset:\n    def test_a(self):\n        assert True\n\n\n"
                    "async def test_spaeter():\n    assert True\n", encoding="utf-8")
    assert fakten.faelle_im_test(pfad) == ["test_cmd_spieltag_ohne_datenbank", "TestReset", "test_spaeter"]
    assert fakten.faelle_im_test(tmp_path / "tests" / "fehlt.py") == []
    (tmp_path / "kaputt.py").write_text("def test_x(:\n", encoding="utf-8")
    assert fakten.faelle_im_test(tmp_path / "kaputt.py") == []
    (tmp_path / "test_x.sh").write_text("def test_x():\n    pass\n", encoding="utf-8")  # nur Python zählt
    assert fakten.faelle_im_test(tmp_path / "test_x.sh") == []


def test_antwort_1_nennt_die_faelle_je_stufe(git_repo, capsys):
    _kaskade(git_repo)
    _schreibe(git_repo, "tests/test_a.py", "from probe import wert\n\n\ndef test_wert():\n    assert wert() == 1\n\n\n"
                                           "def test_spieltag_ohne_datenbank():\n    assert True\n")
    _schreibe(git_repo, AUFTRAG, ENTSCHEIDE)
    _fragen(git_repo, "Probe fuer den Abschluss")
    assert fakten.main([PLAN10, "1"], git_repo) == 0
    aus = capsys.readouterr().out
    stufe = aus.split("- Stufe 1 Probe: ", 1)[1].split("\n")
    assert stufe[1] == ("  Fälle im Abnahmetest (ein Fall, dessen Name einen Punkt trifft, belegt ihn): test_wert, "
                        "test_spieltag_ohne_datenbank"), aus[:1500]
    assert stufe[2].startswith("  Umsetzung: ")


def test_ohne_abnahmetest_keine_zeile(git_repo, capsys):
    _kaskade(git_repo)
    (git_repo / "tests" / "test_a.py").unlink()
    _schreibe(git_repo, AUFTRAG, ENTSCHEIDE)
    _fragen(git_repo, "Probe fuer den Abschluss")
    assert fakten.main([PLAN10, "1"], git_repo) == 0
    aus = capsys.readouterr().out
    assert "- Stufe 1 Probe: " in aus and "Fälle im Abnahmetest" not in aus


def test_die_anleitung_sagt_es():
    howto = Path(sweep.__file__).resolve().parents[2] / "doku" / "howto-lokal-mit-cline.md"
    if not howto.is_file():
        pytest.skip("die Anleitung liegt nur im Kit")
    text = " ".join(howto.read_text(encoding="utf-8").split())
    assert "**Was schon gemeldet ist.** Harry und Marv sehen bei jedem Punkt die Funde, die noch offen sind" in text
    assert "`test_cmd_spieltag_ohne_datenbank` für „spieltag ohne Datenbank meldet wie stand“" in text
