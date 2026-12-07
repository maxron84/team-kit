import subprocess
import types
from pathlib import Path

import bau
import bauauftrag


def test_werkbank_toml_ordner_gibt_exit_abgelehnt(git_repo, tmp_path, monkeypatch, capsys):
    """HM-232: werkbank.toml als Ordner → baue_stufe liefert EXIT_ABGELEHNT, wirft keine OSError."""
    wurzel = git_repo

    # werkbank.toml als Ordner anlegen
    toml_ordner = wurzel / "werkbank.toml"
    toml_ordner.mkdir()

    # Minimalen Plan anlegen
    (wurzel / "plans").mkdir()
    (wurzel / "plans" / "test.md").write_text("# Test\n\n## Stufe 1: Etwas\n")

    # Alles committen
    subprocess.run(["git", "-C", str(wurzel), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(wurzel), "commit", "-q", "-m", "add"], check=True, capture_output=True)

    # bauauftrag.lies abfangen, damit nur der stack-Pfad geprüft wird
    auftrag = types.SimpleNamespace(
        plan="plans/test.md",
        stufe=1,
        titel="Test",
        aendern=[],
        neu=[],
        lesen=[],
        abnahme=[],
        funktionen=[],
    )
    monkeypatch.setattr(bauauftrag, "lies", lambda *args, **kwargs: auftrag)

    code = bau.baue_stufe("plans/test.md", 1, wurzel=wurzel)

    # Liefert den Exit-Code EXIT_ABGELEHNT
    assert code == bau.EXIT_ABGELEHNT

    # Als WegFalsch nach Standardfehler geschrieben
    captured = capsys.readouterr()
    assert "werkbank: bau: werkbank.toml nicht lesbar" in captured.err

    # Ohne Protokoll
    notizen = tmp_path / "protokoll-notizen"
    assert not notizen.exists() or not list(notizen.rglob("*"))
