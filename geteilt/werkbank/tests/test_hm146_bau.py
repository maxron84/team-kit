"""HM-146: bau._notizordner_pruefen prüft auch strom/x.md im Notizordner (Rest von HM-30, K26 Stufe 6)."""
import subprocess

import bau


def _git(wurzel, *args):
    subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True)


def test_strom_nicht_ignoriert_liefert_ablehnung(git_repo, monkeypatch):
    """/notizen/* und !/notizen/strom/: strom/x.md wäre nicht ignoriert → Ablehnung, Grund nennt strom/x.md."""
    notizen = git_repo / "notizen"
    notizen.mkdir()
    (git_repo / ".gitignore").write_text(
        "__pycache__/\n.pytest_cache/\n/notizen/*\n!/notizen/strom/\n"
    )
    _git(git_repo, "add", ".gitignore")
    _git(git_repo, "commit", "-q", "-m", "ignore")
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(notizen))

    ergebnis = bau._notizordner_pruefen(git_repo)
    assert ergebnis is not None, "Ablehnung erwartet: strom/x.md wäre nicht ignoriert"
    ordner, grund, rat = ergebnis
    assert "strom/x.md" in grund


def test_nur_stern_liefert_none(git_repo, monkeypatch):
    """/notizen/*: alle Pfade im Notizordner ignoriert → None."""
    notizen = git_repo / "notizen"
    notizen.mkdir()
    (git_repo / ".gitignore").write_text(
        "__pycache__/\n.pytest_cache/\n/notizen/*\n"
    )
    _git(git_repo, "add", ".gitignore")
    _git(git_repo, "commit", "-q", "-m", "ignore")
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(notizen))

    assert bau._notizordner_pruefen(git_repo) is None


def test_ordner_liefert_none(git_repo, monkeypatch):
    """/notizen/: der gesamte Ordner ignoriert → None."""
    notizen = git_repo / "notizen"
    notizen.mkdir()
    (git_repo / ".gitignore").write_text(
        "__pycache__/\n.pytest_cache/\n/notizen/\n"
    )
    _git(git_repo, "add", ".gitignore")
    _git(git_repo, "commit", "-q", "-m", "ignore")
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(notizen))

    assert bau._notizordner_pruefen(git_repo) is None
