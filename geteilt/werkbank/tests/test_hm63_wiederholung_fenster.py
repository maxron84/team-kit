"""HM-63: Die Wiederholungsanfrage bleibt im Fenster des gewählten Modells (Vortext wird gekürzt)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import abschluss  # noqa: E402
import bauauftrag  # noqa: E402
from modellwahl import MODELL_TURBO  # noqa: E402


def _knapp():
    """Anfrage knapp unter GRENZE[MODELL_TURBO]."""
    kopf = abschluss.auftrag_menschen("T", "A", "", "")
    rest = bauauftrag.GRENZE[MODELL_TURBO] - bauauftrag.schaetze(kopf) - 100
    anfrage = kopf + "x" * int(rest * bauauftrag.BYTE_JE_TOKEN_CODE)
    assert bauauftrag.passt(anfrage, MODELL_TURBO)
    return anfrage


def test_wiederholung_mit_langem_vortext_passt_ins_fenster():
    anfrage = _knapp()
    vortext = "y" * int(8000 * bauauftrag.BYTE_JE_TOKEN_CODE)
    text = abschluss.wiederholung_menschen(anfrage, vortext, ["Hash"], MODELL_TURBO)
    assert bauauftrag.passt(text, MODELL_TURBO)
    assert bauauftrag.max_tokens(text, MODELL_TURBO) >= 1


def test_ohne_modell_und_bei_kleiner_anfrage_unveraendert():
    assert abschluss.wiederholung_menschen("A\n", "alt", ["Hash"], MODELL_TURBO) == \
        abschluss.wiederholung_menschen("A\n", "alt", ["Hash"])
