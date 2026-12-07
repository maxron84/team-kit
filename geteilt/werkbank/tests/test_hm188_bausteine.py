from pathlib import Path

import bausteine


def test_nestes_tests_verzeichnis_mit_wurzel(tmp_path):
    """HM-188: Hilfsmodul unter verschachteltem tests/ wird mit Wurzel als Eigenversagerung erkannt."""
    wurzel = tmp_path / "repo"
    wurzel.mkdir()
    text = "subdir/tests/test_foo.py:7: in test_value\nsubdir/tests/helper.py:3: in compute"
    ziele = ["subdir/tests/test_foo.py"]
    assert bausteine.an_sich_selbst(text, "", ziele, wurzel) is True
