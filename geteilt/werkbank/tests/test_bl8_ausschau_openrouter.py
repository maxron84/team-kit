"""Abnahme K18, Stufe 4 (BL-8): aus der Modellliste von OpenRouter nur Modelle mit offenen Gewichten
(hugging_face_id), erschienen ab dem Tag seit; Bild aus input_modalities, Art aus output_modalities.
Ohne Liste data laut."""
from datetime import date, datetime, timezone

import pytest

import ausschau


def _s(jahr, monat, tag):
    return int(datetime(jahr, monat, tag, 12, tzinfo=timezone.utc).timestamp())


LISTE = {"data": [
    {"id": "minimax/minimax-m3.1-flash", "hugging_face_id": "MiniMaxAI/MiniMax-M3.1-Flash",
     "created": _s(2026, 10, 19), "context_length": 1048576,
     "architecture": {"input_modalities": ["text", "image"], "output_modalities": ["text"]}},
    {"id": "z-ai/glm-5.3-flashx-legal", "hugging_face_id": None, "created": _s(2026, 10, 30),
     "context_length": 1048576},
    {"id": "leer/hf", "hugging_face_id": "  ", "created": _s(2026, 10, 30)},
    {"id": "alt/modell", "hugging_face_id": "Alt/Modell", "created": _s(2026, 9, 1)},
    {"id": "emb/e1", "hugging_face_id": "Emb/E1", "created": _s(2026, 10, 20),
     "architecture": {"output_modalities": ["embeddings"]}},
]}


def test_nur_offene_gewichte_ab_seit():
    zeilen = ausschau.or_zeilen(LISTE, date(2026, 10, 3))
    assert [z["modell"] for z in zeilen] == ["minimax/minimax-m3.1-flash", "emb/e1"]
    assert zeilen[0] == {"quelle": "OR", "modell": "minimax/minimax-m3.1-flash", "neu": date(2026, 10, 19),
                         "parameter": None, "fenster": 1048576, "datei": None, "bild": True, "art": "Sprache",
                         "lizenz": None, "de": False, "hf": "MiniMaxAI/MiniMax-M3.1-Flash"}
    assert (zeilen[1]["art"], zeilen[1]["bild"], zeilen[1]["fenster"]) == ("Embedding", False, None)


def test_fremde_daten():
    kaputt = {"data": [5, {"id": 7}, {"id": "a/b", "hugging_face_id": "A/B", "created": "gestern"},
                       {"id": "c/d", "hugging_face_id": "C/D", "created": 10 ** 20},
                       {"id": "e/f", "hugging_face_id": "E/F", "created": _s(2026, 10, 20),
                        "architecture": "kaputt", "context_length": float("nan")}]}
    zeilen = ausschau.or_zeilen(kaputt, date(2026, 10, 3))
    assert [(z["modell"], z["fenster"], z["bild"], z["art"]) for z in zeilen] == [("e/f", None, False, "Sprache")]


@pytest.mark.parametrize("antwort", [None, [], {"daten": []}, {"data": "kaputt"}])
def test_ohne_liste_laut(antwort):
    with pytest.raises(ausschau.AusschauWeg):
        ausschau.or_zeilen(antwort, date(2026, 10, 3))
