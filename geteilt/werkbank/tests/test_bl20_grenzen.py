"""Abnahme K11, Stufe 1 (BL-20): Grenze und Antwortlänge je Modell in `bauauftrag`.
Geschätzt wird wie bisher mit 3 Byte je Token: 72.000 Byte sind 24.000 Token. Die Zahlen hält seit
K19 tests/test_bl8_fenster_grenzen.py fest; hier gelten sie, wie sie in `bauauftrag.GRENZE`
stehen."""
import bauauftrag
from lmsteuerung import FENSTER
from modellwahl import MODELL_TURBO, MODELL_GROSS

G32 = bauauftrag.GRENZE[MODELL_TURBO]  # die Zahl hält seit K19 tests/test_bl8_fenster_grenzen.py fest
G64 = bauauftrag.GRENZE[MODELL_GROSS]  # die Zahl hält seit K19 tests/test_bl8_fenster_grenzen.py fest


def test_grenze_je_modell():
    assert set(bauauftrag.GRENZE) == {MODELL_TURBO, MODELL_GROSS}
    assert 0 < G32 < G64


def test_modell_fuer_token_an_den_grenzen():
    assert bauauftrag.modell_fuer_token(1) == MODELL_TURBO
    assert bauauftrag.modell_fuer_token(G32) == MODELL_TURBO
    assert bauauftrag.modell_fuer_token(G32 + 1) == MODELL_GROSS
    assert bauauftrag.modell_fuer_token(G64) == MODELL_GROSS
    assert bauauftrag.modell_fuer_token(G64 + 1) is None


def test_modell_fuer_text_nach_der_schaetzung():
    assert bauauftrag.modell_fuer("a" * (3 * G32)) == MODELL_TURBO
    assert bauauftrag.modell_fuer("a" * (3 * G32 + 1)) == MODELL_GROSS
    assert bauauftrag.modell_fuer("ä" * (3 * G32 // 2)) == MODELL_TURBO  # 2 Byte je Zeichen
    assert bauauftrag.modell_fuer("a" * (3 * G64)) == MODELL_GROSS
    assert bauauftrag.modell_fuer("a" * (3 * G64 + 1)) is None


def test_passt_je_modell():
    # ohne Modell wie bisher: das Turbo
    assert bauauftrag.passt("a" * (3 * G32)) and not bauauftrag.passt("a" * (3 * G32 + 1))
    assert not bauauftrag.passt("a" * (3 * G32 + 1), MODELL_TURBO)
    assert bauauftrag.passt("a" * (3 * G32 + 1), MODELL_GROSS)
    assert bauauftrag.passt("a" * (3 * G64), MODELL_GROSS)
    assert not bauauftrag.passt("a" * (3 * G64 + 1), MODELL_GROSS)


def test_max_tokens_je_modell():
    text = "a" * (3 * (FENSTER[MODELL_TURBO] - 8768))
    assert bauauftrag.max_tokens(text) == bauauftrag.max_tokens(text, MODELL_TURBO) == 8768  # ohne Modell: Turbo
    assert bauauftrag.max_tokens(text, MODELL_GROSS) == FENSTER[MODELL_GROSS] - bauauftrag.schaetze(text)
    assert bauauftrag.max_tokens("a" * (3 * G64), MODELL_GROSS) == 16384  # an der Grenze: Antwort genau 16.384
    assert bauauftrag.max_tokens("a" * (3 * G64 + 3), MODELL_GROSS) == 16383
    assert bauauftrag.max_tokens("a" * (3 * (FENSTER[MODELL_GROSS] - 9536)), MODELL_GROSS) == 9536


def test_auftrag_und_antwort_bleiben_im_fenster():
    for modell in (MODELL_TURBO, MODELL_GROSS):
        for n in (3, 30000, 72000, 120000, 168000):
            text = "a" * n
            if bauauftrag.passt(text, modell):
                assert bauauftrag.schaetze(text) + bauauftrag.max_tokens(text, modell) <= FENSTER[modell]
