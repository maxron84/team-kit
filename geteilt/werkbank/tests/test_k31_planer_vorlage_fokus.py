"""Abnahme K31, Stufe 15: vorlage_lesen nimmt den Text einer Stufe mit genau einem Codezaun python, dessen Inhalt
Python ist (auch eingerückt); NichtInForm nennt alle Fehler. fokus_lesen nimmt die Zeilen naht:, bewusst: und marv:
aus dem Zaun fokus oder der ganzen Antwort."""
import pytest

import planer

Z = "`" * 3
TEXT = (f"**Umsetzung:** in `src/a.py` direkt nach der Zeile `x = 1`. Alles andere bleibt, wie es ist.\n\n{Z}python\n"
        f"    if x:\n        return 2\n{Z}\n")


def test_vorlage():
    assert planer.vorlage_lesen("\n\n" + TEXT.replace("\n", "\r\n") + "\n") == TEXT.strip()


@pytest.mark.parametrize("text, teil", [
    ("**Umsetzung:** nichts.", "gefunden 0"),
    (TEXT + f"\n{Z}python\nx = 2\n{Z}\n", "gefunden 2"),
    (TEXT.replace(f"{Z}python", f"{Z}text"), "nicht python"),
    (TEXT.replace("return 2", "return (2"), "kein Python"),
    ("## Stufe 1\n" + TEXT, "Überschrift"),
    (TEXT + "\n**Verifikation:** die Abnahmetests.\n", "Verifikation"),
])
def test_vorlage_formfehler(text, teil):
    with pytest.raises(planer.NichtInForm) as e:
        planer.vorlage_lesen(text)
    assert teil in str(e.value)


def test_fokus():
    antwort = f"Mein Fokus:\n{Z}fokus\nnaht: a: sagt b.\n\n  bewusst: c\nmarv: d, e\n{Z}\n"
    assert planer.fokus_lesen(antwort) == ["naht: a: sagt b.", "bewusst: c", "marv: d, e"]
    assert planer.fokus_lesen("naht: a: b\n") == ["naht: a: b"]


@pytest.mark.parametrize("antwort, teil", [
    ("naht: a\nhinweis: b\n", "Zeile ohne naht:"),
    ("bewusst: a\n", "keine Zeile naht:"),
    ("naht: Entscheid des Owners" + chr(0x2019) + "s\n", "Hochkomma"),
])
def test_fokus_formfehler(antwort, teil):
    with pytest.raises(planer.NichtInForm) as e:
        planer.fokus_lesen(antwort)
    assert teil in str(e.value)
