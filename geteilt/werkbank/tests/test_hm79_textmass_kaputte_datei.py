"""HM-79: textmass ohne Dateiargument überspringt eine gelöschte oder nicht-UTF-8-Datei mit Hinweis
und misst die übrigen; mit ausdrücklich genannter Datei bleibt es Exit 3."""
import subprocess

import textmass


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                          text=True).stdout.strip()


def _repo(git_repo):
    (git_repo / "gut.md").write_text("Ein Satz.\n", encoding="utf-8", newline="\n")
    (git_repo / "weg.md").write_text("Ein Satz.\n", encoding="utf-8", newline="\n")
    (git_repo / "latin.md").write_bytes(b"K\xe4se.\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "c")
    (git_repo / "weg.md").unlink()


def test_ohne_datei_ueberspringt_und_benennt(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _repo(git_repo)
    assert textmass.verb() == 7
    out = capsys.readouterr().out
    assert "| gut.md | wissen | 4 | 8192 | 2.0 |" in out
    assert "Hinweis: weg.md: übersprungen" in out
    assert "Hinweis: latin.md: übersprungen" in out
    assert "| weg.md |" not in out and "| latin.md |" not in out


def test_genannte_kaputte_datei_bleibt_exit_3(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _repo(git_repo)
    assert textmass.verb(["weg.md"]) == 3
    assert textmass.verb(["latin.md"]) == 3
