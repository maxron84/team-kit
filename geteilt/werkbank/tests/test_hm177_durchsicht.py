"""HM-177: umbenennen muss abbrechen, wenn eine .py-Datei im Baum nicht kompiliert, bevor es eine Datei ändert."""
import subprocess

import durchsicht


def test_umbenennen_abbricht_wenn_pydatei_nicht_kompiliert(git_repo, monkeypatch):
    wurzel = git_repo
    (wurzel / "src").mkdir()
    (wurzel / "src" / "kaputt.py").write_text("def foo(:\n", encoding="utf-8")
    (wurzel / "src" / "sauber.py").write_text("MODELL_TURBO = 1\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(wurzel), "add", "src/"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(wurzel), "commit", "-q", "-m", "add src"], check=True, capture_output=True)
    monkeypatch.setattr("bausteine.smoke_test", lambda w: (0, "", 0))
    code, _ = durchsicht.umbenennen(wurzel)
    assert code == 6
    assert "MODELL_TURBO" in (wurzel / "src" / "sauber.py").read_text(encoding="utf-8")
