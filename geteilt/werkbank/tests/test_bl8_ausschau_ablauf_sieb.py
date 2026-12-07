"""Abnahme K19, Stufe 7 (BL-8, Platz 8 Teil 2): ausschau fragt je OpenRouter-Zeile die Parameterzahl bei Hugging
Face ab und siebt: Im Bericht steht nur, was ganz auf die 5080 passt, der Rest wird je Art gezählt. Fehlt eine
Parameterzahl, ist die Zeile ohne Größe, und der Lauf geht weiter. Ohne Netz: hol ist eine Attrappe."""
from datetime import datetime, timezone

import ausschau

JETZT = datetime(2026, 11, 3, 10, 0, 0)
KLEIN = {"id": "k/klein-GGUF", "createdAt": "2026-10-26T00:00:00.000Z", "tags": ["gguf"]}
GROSS = {"id": "g/gross-GGUF", "createdAt": "2026-10-27T00:00:00.000Z", "tags": ["gguf"]}
NEU = int(datetime(2026, 10, 20, tzinfo=timezone.utc).timestamp())
OR = {"data": [{"id": "o/acht", "hugging_face_id": "O/Acht", "created": NEU},
               {"id": "o/siebzig", "hugging_face_id": "O/Siebzig", "created": NEU},
               {"id": "o/weg", "hugging_face_id": "O/Weg", "created": NEU}]}
PARAMETER = {"O/Acht": 8000000000, "O/Siebzig": 70000000000}


def _hol(abrufe):
    def hol(url):
        abrufe.append(url)
        if url == ausschau.OPENROUTER:
            return OR
        if url.endswith("?blobs=true"):
            groesse = 4000000000 if "klein" in url else 20000000000
            return {"siblings": [{"rfilename": "m-Q4.gguf", "size": groesse}]}
        if "?expand=safetensors" in url:
            for hf, n in PARAMETER.items():
                if f"/{hf}?" in url:
                    return {"safetensors": {"total": n}}
            raise ausschau.AusschauWeg(f"{url}: HTTP 401")
        if "pipeline_tag=feature-extraction" in url or "decision-model" in url:
            return []
        return [KLEIN, GROSS]
    return hol


def test_sieb_im_ablauf(tmp_path, capsys):
    abrufe = []
    ziel, anzahl = ausschau.ausschau(tmp_path, tmp_path / "notizen", JETZT, _hol(abrufe))
    assert anzahl == 2
    text = ziel.read_text(encoding="utf-8")
    assert "## Sprache (2)\n\nAusgesiebt: 2 zu groß, 1 ohne Größe.\n\n" in text
    assert "k/klein-GGUF" in text and "o/acht (HF: O/Acht)" in text
    assert "g/gross-GGUF" not in text and "o/siebzig" not in text and "o/weg" not in text
    for hf in ("O/Acht", "O/Siebzig", "O/Weg"):
        assert f"https://huggingface.co/api/models/{hf}?expand=safetensors&expand=gguf" in abrufe
    assert "[ausschau] Parameter von 'O/Weg' nicht lesbar" in capsys.readouterr().err
