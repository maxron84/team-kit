import subprocess

import sweep


def test_sweep_src_nicht_utf8(git_repo):
    """HM-114: Eine nicht-UTF-8-Datei unter src/ wird als „nicht geprüft" gemeldet, kein Traceback."""
    wurzel = git_repo

    (wurzel / "src").mkdir()
    (wurzel / "src" / "x.py").write_text("# x\nprint('hallo')\n", encoding="utf-8")
    (wurzel / "src" / "y.py").write_text("# y\nprint('welt')\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(wurzel), "add", "src/"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(wurzel), "commit", "-q", "-m", "x und y anlegen"], check=True, capture_output=True)

    (wurzel / "src" / "x.py").write_bytes(b"# x mit Latin-1-Umlaut: \xe4\nprint('hallo')\n")
    (wurzel / "src" / "y.py").write_text("# y geaendert\nprint('welt')\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(wurzel), "add", "src/"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(wurzel), "commit", "-q", "-m", "x und y aendern"], check=True, capture_output=True)

    von = subprocess.run(["git", "-C", str(wurzel), "rev-parse", "HEAD~1"],
                         check=True, capture_output=True, text=True).stdout.strip()
    stand = subprocess.run(["git", "-C", str(wurzel), "rev-parse", "HEAD"],
                           check=True, capture_output=True, text=True).stdout.strip()

    # Nicht-UTF-8-Punkt: „nicht geprüft", kein Traceback
    art, zeile = sweep.pruefe_punkt(wurzel, "harry", "plans/test.md", 1, "x",
                                    ([], []), von, stand, ["src/x.py"])
    assert art == "ungeprueft" and "nicht geprüft" in zeile
