"""Reproducer-Test für HM-130: Sweep liefert den ersten Fehlercode statt Exit 7."""
import bau
import frank


def test_sweep_endet_mit_exit_7_wenn_fund_zu_max_geht(tmp_path, monkeypatch):
    """Der Rückgabewert des Sweeps ist 7, wenn mindestens ein Fund an den Menschen ging (Exit 7), unabhängig von der
    Reihenfolge der übrigen Funde."""
    wurzel = tmp_path / "repo"
    (wurzel / "plans").mkdir(parents=True)
    (wurzel / "plans" / "beutebuch.md").write_text(
        "### HM-101 — Fund eins\n"
        "- **Status**: an Frank übergeben\n"
        "\n"
        "### HM-102 — Fund zwei\n"
        "- **Status**: an Frank übergeben\n",
        encoding="utf-8",
    )

    def fake_behebe(w, hm):
        if hm == "HM-101":
            return 6, "HM-101: nicht behoben"
        if hm == "HM-102":
            return bau.EXIT_ZU_LANG, "HM-102: zu lang"
        raise AssertionError(f"unerwarteter Fund {hm}")

    monkeypatch.setattr(frank, "behebe", fake_behebe)

    code, _ = frank.frank(str(wurzel))
    assert code == 7
