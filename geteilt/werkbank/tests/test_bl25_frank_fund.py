"""Abnahme K21, Stufe 3 (BL-25): frank liest einen Fund wie das Werkzeug des Kits: Titel, Status, Block,
Dateien in Backticks (auch mit :Zeile), Reproducer; offene Funde in der Reihenfolge des Buchs; was bau braucht."""
import pytest

import frank

BUCH = (
    "# Beutebuch\n\n## Vorlage\n\n```markdown\n### HM-<Nr> — <Kurztitel>\n- **Status**: an Frank übergeben\n```\n\n"
    "## Funde\n\n"
    "### HM-7 — `rechner`: add zieht ab\n"
    "- **Angreifer**: Marv\n"
    "- **Status**: an Frank übergeben\n"
    "- **Reproschritte**:\n"
    "  1. `src/rechner.py:1-2` `add(2, 3)`; `tests/test_alt.py::test_mul` bleibt grün; `werkbank.toml` bleibt.\n"
    "- **Erwartung**: 5.\n"
    "- **Reproducer-Test**: `tests/test_hm7_add.py`\n\n"
    "### HM-70 — erledigt\n"
    "- **Status**: erledigt (Frank-Fix, abc1234)\n"
    "- **Reproducer-Test**: `tests/test_hm70_x.py`\n\n"
    "### Notiz ohne Nummer\n"
    "- **Status**: an Frank übergeben\n\n"
    "### HM-9 — auch offen\n"
    "- **Status**: an Frank übergeben\n"
    "- **Reproducer-Test**: tests/test_hm9_ohne_backticks.py\n"
)


def test_offene_in_der_reihenfolge():
    assert frank.offene(BUCH) == ["HM-7", "HM-9"]
    assert frank.offene(BUCH.replace("\n", "\r\n")) == ["HM-7", "HM-9"]


def test_fund_liest_den_block():
    f = frank.fund(BUCH, "HM-7")
    assert f["hm"] == "HM-7" and f["titel"] == "`rechner`: add zieht ab"
    assert f["status"] == "an Frank übergeben"
    assert f["reproducer"] == "tests/test_hm7_add.py"
    assert f["dateien"] == ["src/rechner.py", "tests/test_alt.py", "werkbank.toml", "tests/test_hm7_add.py"]
    assert f["block"].startswith("- **Angreifer**: Marv") and f["block"].endswith("`tests/test_hm7_add.py`")
    assert "HM-70" not in f["block"]


def test_fund_fehlt_oder_doppelt():
    with pytest.raises(frank.FrankFalsch, match="HM-8 steht nicht im Beutebuch"):
        frank.fund(BUCH, "HM-8")
    with pytest.raises(frank.FrankFalsch, match="HM-9 steht mehrfach im Beutebuch"):
        frank.fund(BUCH + "\n### HM-9 — nochmal\n", "HM-9")


def test_reproducer_ohne_backticks_ist_keiner():
    assert frank.fund(BUCH, "HM-9")["reproducer"] is None


def test_pruefe_nennt_was_bau_braucht(tmp_path):
    for name in ("src/rechner.py", "tests/test_alt.py"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("x = 1\n", encoding="utf-8")
    assert frank.pruefe(frank.fund(BUCH, "HM-7"), tmp_path) == (["src/rechner.py"], ["tests/test_alt.py"])


def test_pruefe_lehnt_ab(tmp_path):
    with pytest.raises(frank.FrankFalsch, match="keine vorhandene Datei unter src/"):
        frank.pruefe(frank.fund(BUCH, "HM-7"), tmp_path)
    with pytest.raises(frank.FrankFalsch, match="nicht an Frank übergeben"):
        frank.pruefe(frank.fund(BUCH, "HM-70"), tmp_path)
    with pytest.raises(frank.FrankFalsch, match="Reproducer-Test"):
        frank.pruefe(frank.fund(BUCH, "HM-9"), tmp_path)
