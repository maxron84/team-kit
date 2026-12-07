"""Abnahme K25, Stufe 24 (Entscheid K25 Nr. 8): axel.fehlende_namen nennt Namen aus dem Test, die im Code unter src/
fehlen: Attribute, die dort als Wort nirgends stehen, und Schlüssel, die dort kein Parameter, kein Schlüsselwort und
kein Text sind (der Fall HM-82); ohne die eigenen Namen des Tests und ohne Python. anfrage zeigt sie nach dem
Abnahmetest, ohne sie bleibt der Auftrag, wie er war. Unter tmp_path."""
import axel

SRC = ("def auftrag(url, denkstufe='low'):\n    class V:\n        pass\n    v = V()\n    v.denksteufe = denkstufe\n"
       "    return v\n")
TEST = ('import m\n\n\ndef test_x(monkeypatch):\n    kw = {}\n\n    def fake(**k):\n        kw.update(k)\n'
        '    m.auftrag("u", denkstufe="medium")\n    assert kw["denksteufe"] == "medium"\n'
        '    assert m.auftrag("u").denksteuffe\n    assert kw.get("url") is None\n')
F = {"block": "- **Status**: an Axel übergeben"}


def test_namen_die_im_code_fehlen(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "m.py").write_text(SRC, encoding="utf-8")
    assert axel.fehlende_namen(tmp_path, TEST) == ["denksteufe", "denksteuffe"]
    assert axel.fehlende_namen(tmp_path, "def test_a(:\n") == []


def test_anfrage_zeigt_die_namen_nach_dem_abnahmetest():
    test = "def test_a():\n    assert 1\n"
    mit = axel.anfrage(F, "m", "tests/t.py", test, [], {}, ["denksteufe"])
    teil = "=== NAMEN AUS DEM TEST, DIE IM CODE FEHLEN ===\n- denksteufe"
    assert teil in mit and mit.index("=== ABNAHMETEST tests/t.py ===") < mit.index(teil) < mit.index("=== DATEIEN")
    ohne = axel.anfrage(F, "m", "tests/t.py", test, [], {})
    assert "NAMEN AUS DEM TEST" not in ohne and ohne == mit.replace(teil + "\n\n", "")
