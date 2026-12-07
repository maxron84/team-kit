from types import SimpleNamespace

from durchsicht import lies_urteil, suche


def test_lies_urteil_ohne_sternchen():
    assert lies_urteil("GEBRAUCHT, weil sie als Schnittstelle für einen Menschen dient") == (
        "GEBRAUCHT",
        "weil sie als Schnittstelle für einen Menschen dient",
    )


def test_suche_gebraucht_kein_treffer(tmp_path, monkeypatch, git_repo):
    import subprocess

    (git_repo / "src").mkdir()
    (git_repo / "tests").mkdir()
    (git_repo / "src" / "__init__.py").write_text("", encoding="utf-8")
    (git_repo / "src" / "werkzeug.py").write_text(
        "def hilfe_fuer_menschen():\n    pass\n", encoding="utf-8"
    )
    (git_repo / "tests" / "__init__.py").write_text("", encoding="utf-8")
    (git_repo / "tests" / "test_werkzeug.py").write_text(
        "def test_hilfe():\n    hilfe_fuer_menschen()\n", encoding="utf-8"
    )
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "files"], check=True, capture_output=True)

    class AttrappeSitzung:
        def __init__(self, url=None):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            pass

        def modell(self, name):
            return "attrappe"

    # Closeout K29 (HM-182): die Attrappe trägt die Felder, die sweep.suche immer liefert.
    ergebnis = SimpleNamespace(text="GEBRAUCHT, weil sie als Schnittstelle für einen Menschen dient", einlesen_s=0.1,
                               erzeugen_s=0.2, prompt_token=10, ausgabe_token=5, denk_token=0)
    monkeypatch.setattr("durchsicht.lmsteuerung.Sitzung", AttrappeSitzung)
    monkeypatch.setattr("durchsicht.sweep.suche", lambda url, modell, text: [(ergebnis, None, 0.5)])
    monkeypatch.setattr("durchsicht.bauauftrag.modell_fuer", lambda text: "attrappe")
    monkeypatch.setattr("durchsicht.protokoll.anhaengen", lambda *a, **kw: None)

    code, _ = suche(str(git_repo), url="http://attrappe")
    assert code == 0
