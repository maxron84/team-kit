"""Abnahme K33, Stufe 1 (Entscheid des Owners): abgeschlossener_fund nennt den ersten Fund, dessen Zeile Reproducer-Test genau
den Test nennt und dessen Status mit erledigt oder überholt beginnt, erst im Beutebuch, dann im Archiv, außer dem Fund
ohne; sonst None. Fehlende oder nicht lesbare Dateien und Funde, die frank.fund nicht liest, zählen nicht. Unter
tmp_path."""
import axel

BUCH = ("# Beutebuch\n\n## Vorlage\n\n### HM-<Nr> — <Kurztitel>\n- **Status**: erledigt (Frank-Fix, x)\n"
        "- **Reproducer-Test**: `tests/test_vorlage.py`\n\n## Funde\n\n"
        "### HM-3 — a\n- **Status**: erledigt (Frank-Fix, abc1234)\n- **Reproducer-Test**: `tests/test_hm3_a.py`\n\n"
        "### HM-4 — b\n- **Status**: überholt (Fehlalarm, Closeout K32)\n"
        "- **Reproducer-Test**: `tests/test_hm4_b.py`\n\n"
        "### HM-5 — c\n- **Status**: an Frank übergeben\n- **Reproducer-Test**: `tests/test_hm5_c.py`\n\n"
        "### HM-6 — d\n- **Status**: erledigt (Frank-Fix, def5678)\n- **Reproducer-Test**: `tests/test_geteilt.py`\n\n"
        "### HM-8 — e\n- **Status**: erledigt (Frank-Fix, 8888888)\n- **Reproducer-Test**: `tests/test_hm8_e.py`\n\n"
        "### HM-8 — e doppelt\n- **Status**: erledigt (Frank-Fix, 8888888)\n"
        "- **Reproducer-Test**: `tests/test_hm8_e.py`\n")
ARCHIV = ("# Archiv\n\n### HM-1 — f\n- **Status**: erledigt (Frank-Fix, 1111111)\n"
          "- **Reproducer-Test**: `tests/test_hm1_f.py`\n\n"
          "### HM-2 — g\n- **Status**: überholt (Doppel von HM-1, AX-1)\n"
          "- **Reproducer-Test**: `tests/test_geteilt.py`\n")


def _projekt(tmp_path, buch=BUCH, archiv=ARCHIV):
    (tmp_path / "plans").mkdir(exist_ok=True)
    if buch is not None:
        (tmp_path / "plans" / "beutebuch.md").write_bytes(buch if isinstance(buch, bytes) else buch.encode("utf-8"))
    if archiv is not None:
        (tmp_path / "plans" / "beutebuch-archiv.md").write_text(archiv, encoding="utf-8")
    return tmp_path


def test_erledigt_und_ueberholt(tmp_path):
    w = _projekt(tmp_path)
    assert axel.abgeschlossener_fund(w, "tests/test_hm3_a.py") == "HM-3"
    assert axel.abgeschlossener_fund(w, "tests/test_hm4_b.py") == "HM-4"


def test_offen_fremd_vorlage_und_doppelt_zaehlen_nicht(tmp_path):
    w = _projekt(tmp_path)
    assert axel.abgeschlossener_fund(w, "tests/test_hm5_c.py") is None
    assert axel.abgeschlossener_fund(w, "tests/test_vorlage.py") is None
    assert axel.abgeschlossener_fund(w, "tests/test_fremd.py") is None
    assert axel.abgeschlossener_fund(w, "tests/test_hm8_e.py") is None


def test_archiv_und_folge(tmp_path):
    w = _projekt(tmp_path)
    assert axel.abgeschlossener_fund(w, "tests/test_hm1_f.py") == "HM-1"
    assert axel.abgeschlossener_fund(w, "tests/test_geteilt.py") == "HM-6"


def test_ohne(tmp_path):
    w = _projekt(tmp_path)
    assert axel.abgeschlossener_fund(w, "tests/test_hm3_a.py", "HM-3") is None
    assert axel.abgeschlossener_fund(w, "tests/test_geteilt.py", "HM-6") == "HM-2"


def test_dateien_fehlen_oder_nicht_lesbar(tmp_path):
    assert axel.abgeschlossener_fund(tmp_path, "tests/test_hm3_a.py") is None
    w = _projekt(tmp_path, buch=b"\xff\xfe### HM-3 \xe4\n")
    assert axel.abgeschlossener_fund(w, "tests/test_hm1_f.py") == "HM-1"


def test_crlf(tmp_path):
    w = _projekt(tmp_path, buch=BUCH.replace("\n", "\r\n"), archiv=None)
    assert axel.abgeschlossener_fund(w, "tests/test_hm4_b.py") == "HM-4"
