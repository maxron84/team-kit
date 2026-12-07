"""Abnahme K14, Stufe 4 (BL-10): Das Verb textmass druckt Tabelle, Wachstum und Hinweise; Exit 0 in
den Grenzen, Exit 7 bei Hinweisen, Exit 3 bei falscher Eingabe, Exit 130 bei Strg+C; es schreibt
nichts. Test-Repo unter tmp_path, verb direkt aufgerufen."""
import subprocess

import textmass

KOPF = "| Datei | Art | Token | Grenze | Wörter je Satz |\n|---|---|---:|---:|---:|\n"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                          text=True).stdout.strip()


def _commit(repo, dateien):
    for pfad, inhalt in dateien.items():
        (repo / pfad).parent.mkdir(parents=True, exist_ok=True)
        (repo / pfad).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "c")
    return _git(repo, "rev-parse", "HEAD")


def _stand(repo):
    return _git(repo, "status", "--porcelain"), _git(repo, "rev-parse", "HEAD")


def test_in_grenzen(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _commit(git_repo, {"a.md": "Ein Satz.\n"})
    vorher = _stand(git_repo)
    assert textmass.verb() == 0
    assert capsys.readouterr().out == KOPF + "| a.md | wissen | 4 | 8192 | 2.0 |\nTextmaß: in Grenzen\n"
    assert _stand(git_repo) == vorher


def test_hinweise_exit_7(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _commit(git_repo, {"plans/x.md": "a" * 24579, "plans/beutebuch-archiv.md": "b" * 99})
    assert textmass.verb() == 7
    assert capsys.readouterr().out == (
        KOPF + "| plans/beutebuch-archiv.md | archiv | 33 | - | 1.0 |\n"
        "| plans/x.md | wissen | 8193 | 8192 | 1.0 |\n"
        "Hinweis: plans/x.md: 8193 Token, höchstens 8192\n"
        "Textmaß: 1 Hinweis(e), kürzen oder archivieren, nie still\n")


def test_genannte_dateien_und_wachstum(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    eins = _commit(git_repo, {"a.md": "a" * 300, "b.md": "Kurz.\n"})
    _commit(git_repo, {"a.md": "a" * 600})
    assert textmass.verb(["b.md"], eins) == 0
    assert capsys.readouterr().out == (
        KOPF + "| b.md | wissen | 2 | 8192 | 1.0 |\n\n"
        f"Wachstum seit {eins}:\n| Datei | vorher | nachher | Zuwachs |\n|---|---:|---:|---:|\n"
        "| a.md | 100 | 200 | +100 |\nSumme: +100 Token\nTextmaß: in Grenzen\n")


def test_falsche_eingabe_exit_3(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    assert textmass.verb(["fehlt.md"]) == 3
    r = capsys.readouterr()
    assert r.out == "" and "werkbank: textmass: Datei fehlt: fehlt.md" in r.err
    assert textmass.verb([], "gibtsnicht") == 3
    r = capsys.readouterr()
    assert r.out == "" and "werkbank: textmass: Stand unbekannt: gibtsnicht" in r.err


def test_nicht_utf8_exit_3(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    (git_repo / "x.md").write_bytes(b"\xff\xfe kaputt")
    assert textmass.verb(["x.md"]) == 3
    assert "werkbank: textmass: Eingabe nicht lesbar: " in capsys.readouterr().err


def test_strg_c_exit_130(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)

    def abbruch(*args, **kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(textmass, "bericht", abbruch)
    assert textmass.verb() == 130
    assert "werkbank: textmass: abgebrochen (Strg+C)" in capsys.readouterr().err
