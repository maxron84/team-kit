"""Abnahme K18, Stufe 6 (BL-8, BL-14): der Bericht als Markdown, je Art eine Tabelle, neueste zuerst, fremder
Text ohne | und Zeilenende, dann die Quellen. Kein Urteil, kein Sieb."""
from datetime import date

import ausschau

KOPF = "| Quelle | Modell | neu | Parameter | Fenster | kleinste Datei | Bild | de | Lizenz | Unterschied |"


def _zeile(**felder):
    z = {"quelle": "HF", "modell": "a/b", "neu": date(2026, 10, 26), "parameter": 26895998464, "fenster": 262144,
         "datei": 12120016960, "bild": True, "art": "Sprache", "lizenz": "apache-2.0", "de": True, "hf": None}
    z.update(felder)
    return z


def test_bericht():
    zeilen = [_zeile(modell="alt/x", neu=date(2026, 10, 1)), _zeile(),
              _zeile(quelle="OR", modell="o/m", hf="O/M", parameter=None, datei=None, de=False, lizenz=None),
              _zeile(art="Embedding", modell="e/f", parameter=311664384, fenster=8192, datei=638120672, bild=False)]
    quellen = ["https://huggingface.co/api/models?x", "https://openrouter.ai/api/v1/models"]
    text = ausschau.bericht(zeilen, date(2026, 11, 3), quellen)
    assert text.startswith("# Ausschau nach neuen Modellen, 2026-11-03\n")
    assert "Ob ein Modell besser ist, zeigt erst der Prüfstand." in text
    assert "## Sprache (3)" in text and "## Embedding (1)" in text
    assert "## Decision (0)\n\nKeine neuen Modelle." in text
    assert text.count(KOPF) == 2
    assert "| HF | a/b | 2026-10-26 | 26,9 Mrd. | 262.144 | 12,1 GB | ja | ja | apache-2.0 | neuer |" in text
    assert ("| OR | o/m (HF: O/M) | 2026-10-26 | – | 262.144 | GGUF suchen | ja | – | – | "
            "Datei unbekannt; Lizenz unbekannt; neuer |") in text
    assert "| HF | e/f | 2026-10-26 | 312 Mio. | 8.192 | 638 MB | – | ja | apache-2.0 |" in text
    assert text.index("| HF | a/b |") < text.index("| HF | alt/x |")
    assert text.endswith("## Quellen\n\n- https://huggingface.co/api/models?x\n- https://openrouter.ai/api/v1/models\n")


def test_fremder_text_bricht_keine_tabelle():
    text = ausschau.bericht([_zeile(modell="a|b\nc", lizenz="x|y")], date(2026, 11, 3), [])
    zeile = next(z for z in text.splitlines() if z.startswith("| HF |"))
    assert zeile.count("|") == 11
    assert "| a b c |" in zeile and "| x y |" in zeile
