"""Abnahme K19, Stufe 2 (BL-8, Platz 8 Teil 2): die festen Einträge in LM Studio ab K19 — 44K mit Turbo, 72K
ohne Turbo statt 64K, 128K für den Consultant — und die Grenzen von notiz: 36.000 und 64.000 Token."""
import pytest

import modellwahl


def _datei(tmp_path, byte):
    pfad = tmp_path / f"t{byte}.txt"
    pfad.write_bytes(b"a" * byte)
    return pfad


def test_eintraege():
    assert modellwahl.MODELL_TURBO == "lokal/qwen3.8-27b-gsq-rco-44k-turbo"
    assert modellwahl.MODELL_GROSS == "lokal/qwen3.8-27b-gsq-rco-72k"
    assert modellwahl.MODELL_128K == "lokal/qwen3.8-27b-gsq-rco-128k"


def test_grenzen_von_notiz():
    assert (modellwahl.GRENZE_TURBO_TOKEN, modellwahl.GRENZE_GROSS_TOKEN) == (36000, 64000)


def test_text_an_den_grenzen(tmp_path):
    assert modellwahl.waehle(_datei(tmp_path, 126000)).modell == modellwahl.MODELL_TURBO  # 36.000 Token
    assert modellwahl.waehle(_datei(tmp_path, 126001)).modell == modellwahl.MODELL_GROSS
    assert modellwahl.waehle(_datei(tmp_path, 224000)).modell == modellwahl.MODELL_GROSS  # 64.000 Token
    with pytest.raises(modellwahl.Abgelehnt, match="über 64.000 Token"):
        modellwahl.waehle(_datei(tmp_path, 224001))
