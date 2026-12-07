"""Abnahme K19, Stufe 5 (BL-8, Platz 8 Teil 2): das Maß des Siebs. Ganz auf die 5080 passt eine Datei bis
13.341.608.000 Byte, die Datei des Hausmodells plus die Luft bei 44K ohne Turbo; ohne Datei wird aus den Parametern
geschätzt, 3,5 Bit je Parameter; ohne beides ist die Zeile raus. Die Parameterzahl kommt von Hugging Face."""
import ausschau


def _zeile(datei=None, parameter=None, art="Sprache"):
    return {"quelle": "OR", "modell": "o/m", "neu": None, "parameter": parameter, "fenster": None, "datei": datei,
            "bild": False, "art": art, "lizenz": None, "de": False, "hf": "O/M"}


def test_mass():
    assert ausschau.KARTE_BYTE == 12120016960 + 1165 * 1024 * 1024 == 13341608000
    assert ausschau.BIT_JE_PARAMETER == 3.5


def test_groesse():
    assert ausschau.groesse(_zeile(datei=5, parameter=8000000000)) == 5
    assert ausschau.groesse(_zeile(parameter=8000000000)) == 3500000000
    assert ausschau.groesse(_zeile(parameter=26895998464)) == 11766999328
    assert ausschau.groesse(_zeile()) is None


def test_sieb_an_der_grenze():
    grenze = _zeile(datei=13341608000)
    drueber = _zeile(datei=13341608001)
    geschaetzt = _zeile(parameter=30495104000)  # geschätzt genau 13.341.608.000 Byte
    zu_viel = _zeile(parameter=30495104003)
    ohne = _zeile(art="Embedding")
    passen, raus = ausschau.sieb([grenze, drueber, geschaetzt, zu_viel, ohne])
    assert passen == [grenze, geschaetzt]
    assert raus == [drueber, zu_viel, ohne]


def test_hf_info_url():
    assert ausschau.hf_info_url("Qwen/Qwen3-8B") == \
        "https://huggingface.co/api/models/Qwen/Qwen3-8B?expand=safetensors&expand=gguf"
    assert ausschau.hf_info_url("a b/c?d") == \
        "https://huggingface.co/api/models/a%20b/c%3Fd?expand=safetensors&expand=gguf"


def test_hf_parameter():
    assert ausschau.hf_parameter({"safetensors": {"total": 8190735360}}) == 8190735360
    assert ausschau.hf_parameter({"gguf": {"total": 26895998464}}) == 26895998464
    assert ausschau.hf_parameter({"safetensors": {"total": "viel"}, "gguf": {"total": 7}}) == 7
    for kaputt in (None, [], {}, {"safetensors": []}, {"safetensors": {"total": True}}, {"gguf": {"total": -1}},
                   {"safetensors": {"total": 10 ** 400}}):
        assert ausschau.hf_parameter(kaputt) is None
