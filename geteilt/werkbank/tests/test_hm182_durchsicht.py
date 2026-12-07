"""Reproducer für HM-182 (Rest von HM-178, Closeout K29): suche lässt jede Funktion, die nur Tests nennen, über
urteile beurteilen, einmal und unter einer Sitzung, und übernimmt deren Urteile; ein Urteil TOT ist ein Treffer."""
import subprocess
from types import SimpleNamespace

import durchsicht

ANTWORT = SimpleNamespace(text="GEBRAUCHT, weil ein Mensch sie aufruft", einlesen_s=0.1, erzeugen_s=0.2,
                          prompt_token=10, ausgabe_token=5, denk_token=0)


class _Sitzung:
    offen = 0

    def __init__(self, url=None):
        self.url = url

    def __enter__(self):
        _Sitzung.offen += 1
        return self

    def __exit__(self, *args):
        _Sitzung.offen -= 1
        return False

    def modell(self, name):
        return 0.0


def _projekt(git_repo):
    for name, inhalt in {"src/werkzeug.py": "def nur_test():\n    return 1\n",
                         "tests/test_werkzeug.py": "from werkzeug import nur_test\n\n\ndef test_a():\n"
                                                   "    assert nur_test() == 1\n"}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    return git_repo


def test_suche_beurteilt_ueber_urteile(git_repo, monkeypatch):
    projekt = _projekt(git_repo)
    aufrufe, selbst_gefragt = [], []

    def urteile(url, sitzung, kandidaten, texte):
        aufrufe.append(([(p, n, t) for p, n, t in kandidaten], _Sitzung.offen))
        return [(p, n, t, "TOT", "nur Tests halten sie") for p, n, t in kandidaten]

    def modell_fragen(url, modell, text):
        selbst_gefragt.append(text)
        return [(ANTWORT, "", 0.5)]

    monkeypatch.setattr(durchsicht, "urteile", urteile)
    monkeypatch.setattr(durchsicht.lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(durchsicht.sweep, "suche", modell_fragen)
    monkeypatch.setattr(durchsicht.bauauftrag, "modell_fuer", lambda text: "attrappe")
    monkeypatch.setattr(durchsicht.protokoll, "anhaengen", lambda *a, **k: None)
    code, _ = durchsicht.suche(str(projekt), url="http://attrappe")
    assert aufrufe == [([("src/werkzeug.py", "nur_test", ["tests/test_werkzeug.py"])], 1)]
    assert selbst_gefragt == []
    assert code == 6
