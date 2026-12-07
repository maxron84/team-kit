"""HM-98: Entwurfsmodell, Patch und Adapter sind keine Modelldatei; eine Datei mit "mtp" im Namen bleibt eine."""
import pytest

import ausschau

MODELL = {"rfilename": "Model-Q8_0.gguf", "size": 30000000000}


@pytest.mark.parametrize("name", [
    "dspark-DeepSeek-V4.1-Flash-1017-Q8_0.gguf",
    "unsloth/patch-UD-IQ1_S/DeepSeek-V4.1-Flash-1017-UD-IQ1_S-patch.gguf",
    "draft/Model-draft-Q4.gguf",
    "Model-lora-f16.gguf",
])
def test_zusatzdatei_zaehlt_nicht(name):
    info = {"siblings": [MODELL, {"rfilename": name, "size": 600000000}]}
    assert ausschau.dateien(info) == (30000000000, False)


def test_nur_zusatzdatei_ist_ohne_groesse():
    info = {"siblings": [{"rfilename": "x-patch.gguf", "size": 600000000}]}
    assert ausschau.dateien(info) == (None, False)


def test_mtp_bleibt_modelldatei():
    info = {"siblings": [MODELL, {"rfilename": "Qwen3.8-27B-GSQ-RCO-IQ3_S-mtp.gguf", "size": 12000000000}]}
    assert ausschau.dateien(info) == (12000000000, False)
