"""HM-95: eine mmproj-Datei, deren Name nicht mit "mmproj" beginnt, ist keine Modelldatei und heisst Bild."""
import pytest

import ausschau


@pytest.mark.parametrize("name", ["Model.mmproj-f16.gguf", "Name-mmproj-F16.gguf", "sub/Model.MMPROJ-f16.GGUF"])
def test_mmproj_nicht_am_anfang(name):
    info = {"siblings": [
        {"rfilename": "Model.Q4_K_M.gguf", "size": 5000000000},
        {"rfilename": name, "size": 600000000},
    ]}
    assert ausschau.dateien(info) == (5000000000, True)
