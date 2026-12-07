"""Abnahme K14, Stufe 6 (BL-10): Die Notiz des Modells wird ohne den Abschnitt Abschrift gemessen;
zu lang heißt neu schreiben lassen, bis zu drei Versuche, sonst keine Notiz und AntwortUnbrauchbar
(Exit 5). lmrest.auftrag als Attrappe, ohne Karte."""
from types import SimpleNamespace

import pytest

import lmrest
import notiz
import protokoll

PNG = b"\x89PNG\r\n\x1a\n" + b"x" * 8
LANG = "a" * 12291
KURZ = "## Was es ist\nEin Bild.\n"


class _Sitzung:
    def modell(self, name):
        return 0.0


def _lauf(tmp_path, monkeypatch, antworten):
    raw, notizen = tmp_path / "raw", tmp_path / "notizen"
    raw.mkdir()
    (raw / "b.png").write_bytes(PNG)
    texte = []

    def auftrag(url, modell, text, *args, **kwargs):
        texte.append(text)
        return SimpleNamespace(text=antworten[len(texte) - 1], prompt_token=10, ausgabe_token=5,
                               denk_token=1, einlesen_s=0.1, erzeugen_s=0.2, stopgrund="stop")

    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    return texte, notizen, lambda: notiz.erzeuge(raw / "b.png", raw, notizen, "http://127.0.0.1:1", _Sitzung)


def test_notizfehler():
    assert notiz.VERSUCHE == 3
    assert notiz.notizfehler(KURZ) == []
    assert notiz.notizfehler(LANG) == ["Token: 4097, höchstens 4096"]
    assert notiz.notizfehler("wort " * 25 + ".") == ["Wörter je Satz: 25.0, höchstens 20"]


def test_abschrift_zaehlt_nicht():
    text = "## Was es ist\nKurz.\n\n## Abschrift\n" + "wort " * 3000 + "\n\n## Angaben\n- eins\n"
    assert notiz.notizfehler(text) == []
    assert notiz.notizfehler(text.replace("\n", "\r\n")) == []
    assert notiz.notizfehler(text.replace("## Angaben", "## Abschrift")) == []


def test_zu_lang_wird_neu_geschrieben(tmp_path, monkeypatch):
    texte, notizen, lauf = _lauf(tmp_path, monkeypatch, [LANG, KURZ])
    ziel = lauf()
    assert len(texte) == 2
    assert "=== FEHLER ===" in texte[1] and "Token: 4097, höchstens 4096" in texte[1]
    assert ziel.read_text(encoding="utf-8").endswith(KURZ + "\n")
    (zeile,) = protokoll.lies(notizen)
    assert zeile["ergebnis"] == "ok"
    assert (zeile["prompt_token"], zeile["ausgabe_token"], zeile["denk_token"]) == (20, 10, 2)


def test_drei_mal_zu_lang_keine_notiz(tmp_path, monkeypatch):
    texte, notizen, lauf = _lauf(tmp_path, monkeypatch, [LANG, LANG, LANG])
    with pytest.raises(lmrest.AntwortUnbrauchbar, match="Notiz nach 3 Versuchen zu lang: Token: 4097"):
        lauf()
    assert len(texte) == 3
    assert not (notizen / "b.png.md").exists()
    (zeile,) = protokoll.lies(notizen)
    assert zeile["ergebnis"] == "fehler" and zeile["exit"] == 5


def test_in_grenzen_ein_versuch(tmp_path, monkeypatch):
    texte, notizen, lauf = _lauf(tmp_path, monkeypatch, [KURZ])
    assert lauf().read_text(encoding="utf-8").endswith(KURZ + "\n")
    assert len(texte) == 1
