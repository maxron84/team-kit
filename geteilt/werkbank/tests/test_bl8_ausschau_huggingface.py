"""Abnahme K18, Stufe 2 (BL-8, BL-14): je Art eine Suche bei Hugging Face (GGUF, trendingScore absteigend);
eine Zeile je Eintrag mit Fakten aus gguf, createdAt, tags und pipeline_tag. Fremde Daten machen nichts kaputt."""
import urllib.parse
from datetime import date

import ausschau

EINTRAG = {"_id": "6adf", "id": "lmstudio-community/LFM3-VL-2B-GGUF",
           "gguf": {"total": 1728801600, "architecture": "lfm3", "context_length": 128000,
                    "totalFileSize": 1099627104},
           "tags": ["gguf", "base_model:quantized:LiquidAI/LFM3-VL-2B", "license:apache-2.0", "de", "vision"],
           "createdAt": "2026-10-26T21:50:25.000Z", "pipeline_tag": "image-text-to-text"}


def test_drei_suchen_je_art():
    assert list(ausschau.SUCHEN) == ["Sprache", "Embedding", "Decision"]
    for art, erwartet in (("Sprache", [("filter", "gguf")]),
                          ("Embedding", [("filter", "gguf"), ("pipeline_tag", "feature-extraction")]),
                          ("Decision", [("filter", "gguf"), ("filter", "decision-model")])):
        url = ausschau.hf_url(art, 30)
        assert url.startswith("https://huggingface.co/api/models?")
        teile = urllib.parse.parse_qsl(url.split("?", 1)[1])
        assert teile[:len(erwartet)] == erwartet
        for paar in (("sort", "trendingScore"), ("direction", "-1"), ("limit", "30"), ("expand", "gguf"),
                     ("expand", "createdAt"), ("expand", "tags"), ("expand", "pipeline_tag")):
            assert paar in teile, paar


def test_zeile_aus_eintrag():
    assert ausschau.hf_zeile(EINTRAG) == {
        "quelle": "HF", "modell": "lmstudio-community/LFM3-VL-2B-GGUF", "neu": date(2026, 10, 26),
        "parameter": 1728801600, "fenster": 128000, "datei": None, "bild": True, "art": "Sprache",
        "lizenz": "apache-2.0", "de": True, "hf": None}


def test_art_aus_tags_und_pipeline():
    def art(**felder):
        return ausschau.hf_zeile({"id": "a/b", **felder})["art"]

    assert art(tags=["gguf", "decision-model"], pipeline_tag="image-text-to-text") == "Decision"
    assert art(tags=["gguf"], pipeline_tag="feature-extraction") == "Embedding"
    assert art(tags=["gguf", "sentence-similarity"]) == "Embedding"
    assert art(tags=["gguf"], pipeline_tag="text-generation") == "Sprache"


def test_fremde_daten():
    assert ausschau.hf_zeile("kein dict") is None
    assert ausschau.hf_zeile({"id": 5}) is None
    z = ausschau.hf_zeile({"id": "a/b", "gguf": "kaputt", "tags": "gguf", "createdAt": "gestern",
                           "pipeline_tag": None})
    assert (z["parameter"], z["fenster"], z["neu"], z["lizenz"], z["de"], z["bild"], z["art"]) == \
        (None, None, None, None, False, False, "Sprache")
    z = ausschau.hf_zeile({"id": "a/b", "gguf": {"total": float("nan"), "context_length": True},
                           "tags": [5, "de"]})
    assert (z["parameter"], z["fenster"], z["de"]) == (None, None, True)
