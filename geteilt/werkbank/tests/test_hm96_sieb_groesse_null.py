"""HM-96: Größe 0 ist kein Maß; die Zeile gilt als ohne Größe."""
import ausschau


def _z(datei, parameter):
    return {"quelle": "HF", "modell": "a/b", "datei": datei, "parameter": parameter}


def test_sieb_null_datei_oder_parameter_ist_raus():
    passen, raus = ausschau.sieb([_z(0, None), _z(None, 0), _z(0, 0)])
    assert passen == [] and len(raus) == 3


def test_null_datei_faellt_auf_parameter_zurueck():
    assert ausschau.groesse(_z(0, 1_000_000_000)) == round(1_000_000_000 * 3.5 / 8)


def test_dateien_null_byte_verdraengt_nicht():
    info = {"siblings": [{"rfilename": "M.Q2.gguf", "size": 0},
                         {"rfilename": "M.Q4.gguf", "size": 5_000_000_000}]}
    assert ausschau.dateien(info) == (5_000_000_000, False)


def test_hf_parameter_null_zaehlt_nicht():
    assert ausschau.hf_parameter({"safetensors": {"total": 0}, "gguf": {"total": 7}}) == 7
    assert ausschau.hf_parameter({"safetensors": {"total": 0}}) is None
