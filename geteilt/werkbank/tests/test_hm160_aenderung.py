import pytest

import aenderung


def test_keine_zeile_des_searchteils_in_der_datei_nur_der_satz(tmp_path):
    (tmp_path / "test.py").write_text("alpha\nbeta\n")
    block = aenderung.Block(nummer=1, pfad="test.py", search="gamma\ndelta\n", replace="")
    with pytest.raises(aenderung.Unbrauchbar) as exc:
        aenderung.wende_an(tmp_path, [block], {"test.py"}, set())
    assert str(exc.value) == "Block 1 (test.py): SEARCH-Teil steht so nicht in der Datei"


def test_mindestens_eine_zeile_des_searchteils_in_der_datei_nennt_abweichung(tmp_path):
    (tmp_path / "test.py").write_text("alpha\nbeta\n")
    block = aenderung.Block(nummer=1, pfad="test.py", search="alpha\nepsilon\n", replace="")
    with pytest.raises(aenderung.Unbrauchbar) as exc:
        aenderung.wende_an(tmp_path, [block], {"test.py"}, set())
    msg = str(exc.value)
    assert "erste Abweichung" in msg and "epsilon" in msg and "beta" in msg
