"""Abnahme K29, Stufe 19 (BL-36): Der Bericht der Durchsicht hat je Liste eine Tabelle oder keine; suche schreibt ihn
unter <Notizordner>/durchsicht/, fragt das lokale Modell nur nach Funktionen, die Tests nennen, und endet mit Exit 0
ohne Treffer, sonst mit 6 und den Zahlen. Alte Namen und Marken stehen hier zusammengesetzt."""
import os
import subprocess
from pathlib import Path
from types import SimpleNamespace

import durchsicht

ALT32 = "MODELL_" + "32K"


def _repo(git_repo, dateien):
    for name, inhalt in dateien.items():
        pfad = git_repo / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "x"], check=True, capture_output=True)
    return git_repo


def _berichte():
    return sorted((Path(os.environ["WERKBANK_NOTIZEN"]) / "durchsicht").glob("*.md"))


def test_bericht():
    text = durchsicht.bericht("T", [("src/a.py", 3, ALT32)], [("src/b.py", "f", ["tests/t.py"], "TOT", "nur | Tests")],
                              [])
    assert text.startswith("# Durchsicht T\n\n## Alte Namen\n\n| Datei | Zeile | Name | neu |\n|---|---|---|---|\n")
    assert f"| src/a.py | 3 | {ALT32} | MODELL_TURBO |\n" in text
    assert "\n## Funktionen ohne Aufruf\n\n| Datei | Funktion | Tests | Urteil |\n|---|---|---|---|\n" in text
    assert "| src/b.py | f | tests/t.py | TOT: nur / Tests |\n" in text
    assert text.endswith("\n## Tests mit Marke\n\nkeine\n")


def test_suche_ohne_treffer_fragt_kein_modell(git_repo, monkeypatch):
    _repo(git_repo, {"src/a.py": "def f():\n    return 1\n\n\nf()\n"})

    def keine(url=None):
        raise AssertionError("keine Sitzung ohne Funktion, die Tests nennen")

    monkeypatch.setattr(durchsicht.lmsteuerung, "Sitzung", keine)
    code, meldung = durchsicht.suche(git_repo)
    assert code == 0 and meldung.startswith("Durchsicht: nichts gefunden: ")
    (bericht,) = _berichte()
    assert "## Alte Namen\n\nkeine\n" in bericht.read_text(encoding="utf-8")


def test_suche_mit_treffern_und_urteil(git_repo, monkeypatch):
    _repo(git_repo, {"src/a.py": f"X = {ALT32}\n\n\ndef nur_test():\n    return 1\n\n\ndef nie():\n    return 2\n",
                     "tests/test_a.py": ("import a\n\n\ndef test_x():\n    assert a.nur_test() == 1\n"
                                         "    # K25: alt oder " + "neu\n")})
    sitzungen = []

    class Sitzung:
        def __init__(self, url=None):
            sitzungen.append(url)

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def modell(self, schluessel):
            return 0.0

    erg = SimpleNamespace(text="GEBRAUCHT: Hilfe.", einlesen_s=1.0, erzeugen_s=1.0, prompt_token=1, ausgabe_token=1,
                          denk_token=0)
    monkeypatch.setattr(durchsicht.lmsteuerung, "Sitzung", Sitzung)
    monkeypatch.setattr(durchsicht.sweep, "suche", lambda url, modell, text: [(erg, "", 1.0)])
    code, meldung = durchsicht.suche(git_repo, url="http://x")
    assert code == 6 and "1 alte Namen, 1 Funktionen ohne Aufruf, 1 Tests mit Marke" in meldung
    assert sitzungen == ["http://x"]
    text = _berichte()[0].read_text(encoding="utf-8")
    assert f"| src/a.py | 1 | {ALT32} | MODELL_TURBO |\n" in text
    assert "| src/a.py | nie | - | TOT: kein Code und kein Test nennt sie |\n" in text
    assert "| src/a.py | nur_test | tests/test_a.py | GEBRAUCHT: Hilfe. |\n" in text
    assert "| tests/test_a.py | 6 | # K25: alt oder " + "neu |\n" in text
