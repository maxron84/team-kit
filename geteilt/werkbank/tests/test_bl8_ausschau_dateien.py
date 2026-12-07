"""Abnahme K18, Stufe 3 (BL-8): die kleinste Modelldatei eines Repos aus siblings (blobs=true), ohne mmproj
und imatrix, geteilte Dateien als Summe; mmproj heisst Bild. Fremde Daten machen nichts kaputt."""
import ausschau

ISTA = {"siblings": [
    {"rfilename": ".gitattributes", "size": 2347},
    {"rfilename": "Qwen3.8-27B-GSQ-RCO-IQ2_XS.gguf", "size": 8422841472},
    {"rfilename": "Qwen3.8-27B-GSQ-RCO-IQ3_S-mtp.gguf", "size": 12120016960},
    {"rfilename": "imatrix-qwen3.8-27b.gguf", "size": 13642624},
    {"rfilename": "mmproj-Qwen3.8-27B-BF16.gguf", "size": 931146528},
]}


def test_kleinste_ohne_mmproj_und_imatrix():
    assert ausschau.dateien(ISTA) == (8422841472, True)


def test_geteilte_dateien_als_summe():
    info = {"siblings": [
        {"rfilename": "Q8_0/m-Q8_0-00001-of-00002.gguf", "size": 6000000000},
        {"rfilename": "Q8_0/m-Q8_0-00002-of-00002.gguf", "size": 5000000000},
        {"rfilename": "m-Q4_K_M.GGUF", "size": 9000000000},
    ]}
    assert ausschau.dateien(info) == (9000000000, False)


def test_gruppe_ohne_groesse_zaehlt_nicht():
    info = {"siblings": [
        {"rfilename": "m-Q2-00001-of-00002.gguf", "size": 1000},
        {"rfilename": "m-Q2-00002-of-00002.gguf"},
        {"rfilename": "m-Q4.gguf", "size": 5000},
        {"rfilename": "unter/MMPROJ-m.gguf"},
    ]}
    assert ausschau.dateien(info) == (5000, True)


def test_fremde_daten():
    assert ausschau.dateien(None) == (None, False)
    assert ausschau.dateien({"siblings": "kaputt"}) == (None, False)
    kaputt = {"siblings": [5, {"rfilename": 7}, {"rfilename": "a.gguf", "size": -1},
                           {"rfilename": "b.gguf", "size": True}, {"rfilename": "x.safetensors", "size": 10}]}
    assert ausschau.dateien(kaputt) == (None, False)
