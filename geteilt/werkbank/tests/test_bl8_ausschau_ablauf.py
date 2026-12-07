"""Abnahme K18, Stufe 7 (BL-8, BL-14): ausschau fragt je Art eine Liste bei Hugging Face, je neuem Modell die
Dateien und die Liste von OpenRouter ab und schreibt den Bericht nach <notizen>/ausschau/. Ein Fehler bricht
ab, nichts wird geschrieben. Ohne Netz: hol ist eine Attrappe."""
from datetime import datetime, timezone

import pytest

import ausschau

JETZT = datetime(2026, 11, 3, 10, 0, 0)
NEU = {"id": "lmstudio-community/LFM3-VL-2B-GGUF", "createdAt": "2026-10-26T21:50:25.000Z", "tags": ["gguf"],
       "gguf": {"total": 1728801600, "context_length": 128000}}
ALT = {"id": "alt/modell-GGUF", "createdAt": "2026-08-01T00:00:00.000Z", "tags": ["gguf"]}
EMB = {"id": "e/emb-GGUF", "createdAt": "2026-10-30T00:00:00.000Z", "tags": ["gguf"],
       "pipeline_tag": "feature-extraction"}
DATEIEN = {"siblings": [{"rfilename": "m-Q4.gguf", "size": 1099627104}, {"rfilename": "mmproj-m.gguf", "size": 5}]}
OR = {"data": [{"id": "o/m", "hugging_face_id": "O/M",
                "created": int(datetime(2026, 10, 19, tzinfo=timezone.utc).timestamp())}]}


def _hol(abrufe, fehler_bei=None):
    def hol(url):
        abrufe.append(url)
        if fehler_bei and fehler_bei in url:
            raise ausschau.AusschauWeg(f"{url}: HTTP 429")
        if url == ausschau.OPENROUTER:
            return OR
        if url.endswith("?blobs=true"):
            return DATEIEN
        if "?expand=safetensors" in url:  # seit K19: Parameterzahl je OpenRouter-Zeile, 8 Mrd. passen
            return {"safetensors": {"total": 8000000000}}
        if "pipeline_tag=feature-extraction" in url:
            return [EMB, NEU]
        if "decision-model" in url:
            return []
        return [NEU, ALT]
    return hol


def test_bericht_mit_allen_quellen(tmp_path):
    abrufe = []
    ziel, anzahl = ausschau.ausschau(tmp_path, tmp_path / "notizen", JETZT, _hol(abrufe))
    assert ziel == tmp_path / "notizen" / "ausschau" / "ausschau-20261103-100000.md"
    assert anzahl == 3
    text = ziel.read_text(encoding="utf-8")
    assert "## Sprache (2)" in text and "## Embedding (1)" in text and "## Decision (0)" in text
    assert "| HF | lmstudio-community/LFM3-VL-2B-GGUF | 2026-10-26 | 1,7 Mrd. | 128.000 | 1,1 GB | ja |" in text
    assert "| OR | o/m (HF: O/M) | 2026-10-19 |" in text
    assert "alt/modell-GGUF" not in text
    assert sum(u.endswith("?blobs=true") for u in abrufe) == 2
    assert "https://huggingface.co/api/models/lmstudio-community/LFM3-VL-2B-GGUF?blobs=true" in abrufe
    blobs = "https://huggingface.co/api/models/lmstudio-community/LFM3-VL-2B-GGUF?blobs=true"
    assert abrufe.index(ausschau.OPENROUTER) > abrufe.index(blobs)


def test_tage_und_je_suche_aus_werkbank_toml(tmp_path):
    (tmp_path / "werkbank.toml").write_text("[ausschau]\ntage = 5\nje_suche = 7\n", encoding="utf-8")
    abrufe = []
    _, anzahl = ausschau.ausschau(tmp_path, tmp_path / "notizen", JETZT, _hol(abrufe))
    assert anzahl == 1
    listen = [u for u in abrufe if u.startswith(ausschau.HF + "?")]
    assert len(listen) == 3 and all("limit=7" in u for u in listen)


@pytest.mark.parametrize("fehler_bei", ["filter=gguf", "?blobs=true", "openrouter.ai"])
def test_fehler_bricht_ab_nichts_geschrieben(tmp_path, fehler_bei):
    with pytest.raises(ausschau.AusschauWeg):
        ausschau.ausschau(tmp_path, tmp_path / "notizen", JETZT, _hol([], fehler_bei))
    assert not (tmp_path / "notizen").exists()


def test_liste_kein_array_laut(tmp_path):
    with pytest.raises(ausschau.AusschauWeg):
        ausschau.ausschau(tmp_path, tmp_path / "notizen", JETZT, lambda url: {"error": "kaputt"})
    assert not (tmp_path / "notizen").exists()
