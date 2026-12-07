"""HM-62: Zeilen wie `## 9. x` oder ein zweites `Antwort:` gehören zur Antwort."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import abschluss  # noqa: E402


def _vorlage(antwort2):
    text = abschluss.fragen(10, "A")
    teile = text.split("Antwort:\n")
    # teile[0] vor Abschnitt 1, danach je Antwort-Platz; Antwort 2 ist teile[2]
    teile[2] = "\n" + antwort2 + "\n" + teile[2].lstrip("\n")
    return "Antwort:\n".join(teile)


def test_ueberschrift_zeile_in_antwort_bleibt_im_text():
    text = _vorlage("vorher\n## 9. x\nnachher")
    erg = abschluss.antworten(text)
    assert 9 not in erg
    assert erg[2] == "vorher\n## 9. x\nnachher"


def test_fremde_nummer_ueberschreibt_spaeteren_abschnitt_nicht():
    text = _vorlage("## 4. Test\nzwischen")
    erg = abschluss.antworten(text)
    assert erg[2] == "## 4. Test\nzwischen"
    assert erg[4] == ""


def test_zweites_antwort_bleibt_im_text():
    text = _vorlage("eins\nAntwort:\nzwei")
    assert abschluss.antworten(text)[2] == "eins\nAntwort:\nzwei"
