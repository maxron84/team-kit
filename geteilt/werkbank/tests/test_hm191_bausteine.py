"""Reproducer für HM-191 (Rest von HM-186, Closeout K30): Der Docstring von bausteine.kopie nennt nur Dateien, die
im Arbeitsbaum liegen; eine dort gelöschte Datei fehlt auch in der Kopie. Der Code bleibt (Abnahme K30 Stufe 1)."""
import bausteine

IM_ARBEITSBAUM = ("jeder Datei, die git ls-files nennt (versioniert oder neu und nicht ignoriert) und die im "
                  "Arbeitsbaum liegt")
GELOESCHT = "eine im Arbeitsbaum gelöschte Datei fehlt auch in der Kopie"
ALT = "nicht ignoriert), Byte für Byte"


def _doc():
    return " ".join(bausteine.kopie.__doc__.split())


def test_nur_dateien_im_arbeitsbaum():
    assert IM_ARBEITSBAUM in _doc()
    assert ALT not in _doc()


def test_geloeschte_datei_fehlt():
    assert GELOESCHT in _doc()
