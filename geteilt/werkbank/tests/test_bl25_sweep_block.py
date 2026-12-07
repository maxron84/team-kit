"""Abnahme K23, Stufe 4 (BL-25): Der Fundblock des Sweeps steht in der Form der Vorlage am Ende des Beutebuchs, und
Frank liest ihn wie einen Fund aus der Cloud; eine Vermutung ohne roten Test wird eine Notiz; die nächste Nummer
kommt vom Werkzeug des Kits. Unter tmp_path."""
from datetime import date
from pathlib import Path

import pytest

import frank
import sweep

FUND = {"titel": "`bau`: leere Liste bricht ab", "Schweregrad": "hoch",
        "Reproschritte": ["1. erster Schritt", "2. zweiter Schritt"],
        "Erwartung": ["Zusicherung \"leer\": kein Abbruch"], "Realität": ["IndexError"]}
BUCH = ("# Beutebuch\n\n## Vorlage\n\n```markdown\n### HM-<Nr> — <Kurztitel>\n- **Status**: offen\n```\n\n## Funde\n\n"
        "### HM-7 — alt\n- **Status**: erledigt (Frank-Fix, 1234567)\n- **Reproducer-Test**: `tests/test_hm7_x.py`\n")
DATEIEN = ["src/bau.py", "src/frank.py"]


def test_ziel_nach_nummer_und_erster_datei():
    assert sweep.ziel("HM-112", ["src/frank.py", "src/sweep.py"]) == "tests/test_hm112_frank.py"


def test_block_in_der_form_der_vorlage():
    text = sweep.block("HM-8", "marv", FUND, DATEIEN, "tests/test_hm8_bau.py", "lokal, Punkt 2")
    assert text.split("\n") == [
        "### HM-8 — `bau`: leere Liste bricht ab", "- **Angreifer**: Marv (lokal)", "- **Schweregrad**: hoch",
        "- **Status**: an Frank übergeben", f"- **Stand**: {date.today().isoformat()} — lokal, Punkt 2",
        "- **Reproschritte**: 1. erster Schritt", "  2. zweiter Schritt",
        "- **Erwartung**: Zusicherung \"leer\": kein Abbruch", "- **Realität**: IndexError",
        "- **Ort des Fixes**: `src/bau.py`, `src/frank.py`", "- **Reproducer-Test**: `tests/test_hm8_bau.py`", ""]


def test_frank_liest_den_block_wie_einen_fund_der_cloud(tmp_path):
    for pfad in DATEIEN:
        (tmp_path / pfad).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / pfad).write_text("x = 1\n", encoding="utf-8")
    text = sweep.anhaengen(BUCH, sweep.block("HM-8", "harry", FUND, DATEIEN, "tests/test_hm8_bau.py", "lokal"))
    assert frank.offene(text) == ["HM-8"]
    f = frank.fund(text, "HM-8")
    assert (f["titel"], f["status"], f["reproducer"]) == ("`bau`: leere Liste bricht ab", "an Frank übergeben",
                                                          "tests/test_hm8_bau.py")
    assert frank.pruefe(f, tmp_path) == (DATEIEN, [])


def test_anhaengen_am_ende_mit_lf():
    assert (sweep.anhaengen("# B\r\n\r\n### HM-1 — a\r\n\r\n\r\n", "### HM-2 — b\n")
            == "# B\n\n### HM-1 — a\n\n### HM-2 — b\n")


def test_vermutung_wird_notiz(monkeypatch, tmp_path):
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "notizen"))
    pfad = sweep.vermutung("marv", "plans/team-kaskade-9-probe.md", 2, "naht: bau", "### T\n", "kein roter Test")
    assert Path(pfad) == tmp_path / "notizen" / "marv" / "team-kaskade-9-probe-punkt-2.md"
    text = Path(pfad).read_text(encoding="utf-8")
    assert "Grund: kein roter Test" in text and "naht: bau" in text and "### T" in text


def test_next_id_mit_archiv(tmp_path):
    (tmp_path / "plans").mkdir()
    (tmp_path / "plans" / "beutebuch.md").write_text(BUCH, encoding="utf-8")
    (tmp_path / "plans" / "beutebuch-archiv.md").write_text(
        "### HM-9 — archiviert\n- **Status**: erledigt (Frank-Fix, 1)\n", encoding="utf-8")
    assert sweep.next_id(tmp_path) == "HM-10"


def test_next_id_scheitert(tmp_path, monkeypatch):
    monkeypatch.setattr(frank, "WERKZEUG", tmp_path / "fehlt.py")
    with pytest.raises(sweep.SweepFalsch, match="next-id gescheitert"):
        sweep.next_id(tmp_path)
