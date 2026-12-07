import selbstpruefung


def test_pfad_kann_kopie_nicht_verlassen(tmp_path):
    """Kein Pfad in stufen kann die Wegwerf-Kopie verlassen (HM-211)."""
    wurzel = tmp_path / "repo"
    (wurzel / "src").mkdir(parents=True)
    (wurzel / "src" / "mod.py").write_text("x = 1\n", encoding="utf-8")

    abs_pfad = str(tmp_path / "evil.py")

    selbstpruefung.gruen(
        wurzel,
        stufen=[(abs_pfad, "y = 2\n", True)],
        test="",
        ziel="tests/t.py",
    )

    assert not (tmp_path / "evil.py").exists()
