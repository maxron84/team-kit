"""Skizze H, Welle S61 (Kit-BL-541, Kit-BL-543 bis Kit-BL-547): was Kaskade 1 und 2 im nächsten Feld zeigten.

DER ANLASS (2026-12-20)
    Der Owner: „Es ist eine Analyse erforderlich, das kit arbeitet nicht gut.“ Die Analyse (Übergabe, Welle S61):
    plan verwarf in Kaskade 1 den Startblock in der Stufe, die den Einstieg bringen sollte, und das Modell ließ ihn
    weg; ruff meldete import sys als unbenutzt, und der nächste Versuch schaltete das mit # noqa ab. Die Handabnahme
    legte python3 src/liga.py start vor, das nichts tat. Der Berater las „keine Reaktion“ als Folge von LM Studio,
    weil das Kit ihm die Zeiten ohne LM Studio nannte, obwohl das Programm kein Modell anspricht. Kaskade 2 hielt an
    Formfragen um den Startblock, und das Modell schrieb src wie ein Paket.

WAS HIER GEPRUEFT WIRD
    (1) Kit-BL-546: plan nimmt den Startblock am Ende einer Vorlage zum Ändern und setzt ihn ein; der Schnitt macht aus
        funktion: if __name__ … die Funktion main; die Vorgaben sagen es.
    (2) Kit-BL-541: Der Bau verlangt den Startblock auch in einer geänderten Datei, wenn die Stufe main neu bringt oder
        ihn nimmt; fehlte er neben main schon vorher, bleibt es dabei.
    (3) Kit-BL-543: Ein neues Abschalten einer Prüfung (# noqa und ähnliche) ist ein Befund der Mindestqualität.
    (4) Kit-BL-544: Die Handabnahme warnt vor einem Einstieg ohne Startblock.
    (5) Kit-BL-545: Die Zeiten ohne LM Studio gibt das Kit nur, wenn das Programm ein Modell anspricht.
    (6) Kit-BL-547: Der Testschreiber macht aus from src import liga die Form, die die Tests finden.
"""
import inspect
from pathlib import Path
from types import SimpleNamespace

import pytest

import abnahmetest
import aenderung
import bau
import guete
import handabnahme
import kitpfade
import lmzeiten
import planer
import selbstpruefung
from test_bl487_s43_handabnahme import _commit, _kaskade, _schreibe

ALT = '"""liga."""\nimport sys\n\n\ndef anlegen():\n    """A."""\n    return 0\n'
MAIN = '\n\ndef main(argv=None):\n    """Der Einstieg."""\n    return anlegen()\n'
START = '\n\nif __name__ == "__main__":\n    sys.exit(main())\n'


# --- (1) plan und der Startblock ------------------------------------------------------------------------------------

def test_einsetzen_haengt_den_startblock_an_oder_ersetzt_ihn():
    neu = selbstpruefung.einsetzen(ALT, MAIN.strip("\n") + "\n" + START, neu=False)
    assert neu.endswith('    return anlegen()\n\n\nif __name__ == "__main__":\n    sys.exit(main())\n'), neu
    alt_mit = ALT + MAIN + START.replace("sys.exit(main())", "main()")
    ersetzt = selbstpruefung.einsetzen(alt_mit, 'def neu():\n    """N."""' + START, neu=False)
    assert ersetzt.count("__main__") == 1 and ersetzt.endswith("    sys.exit(main())\n"), ersetzt
    assert ersetzt.index("def neu():") < ersetzt.index("if __name__"), "ein neuer Name kommt vor den Startblock"
    with pytest.raises(selbstpruefung.EinsetzenFalsch, match="der Startblock steht am Ende"):
        selbstpruefung.einsetzen(ALT, START.strip("\n") + "\n\n\ndef f():\n    pass\n", neu=False)


def _vorlage(code):
    return f"**Umsetzung:** Der Einstieg. Alles andere bleibt, wie es ist.\n\n```python\n{code}```\n"


def test_die_vorlage_zum_aendern_nimmt_den_startblock_am_ende():
    text = _vorlage(MAIN.strip("\n") + "\n" + START)
    assert planer.vorlage_lesen(text, neu=False) == text.strip()
    mitten = _vorlage(START.strip("\n") + "\n" + MAIN)
    with pytest.raises(planer.NichtInForm, match="bei aendern nur ganze Namen oberster Ebene"):
        planer.vorlage_lesen(mitten, neu=False)


def test_der_schnitt_macht_aus_dem_startblock_main(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "liga.py").write_text(ALT, encoding="utf-8")
    text = ("## Stufe 1 — Einstieg\naendern: src/liga.py\nfunktion: if __name__ == \"__main__\", main\n"
            "inhalt: Der Startblock ruft main.\n")
    stufen = planer.schnitt_lesen(text, tmp_path)
    assert stufen[0]["funktionen"] == ["main"]


def test_die_vorgaben_sagen_es():
    assert "Der Startblock if __name__ == \"__main__\": gehört zu main" in planer.SCHNITT
    assert "steht er ganz am Ende deines Codes; er ersetzt den der Datei" in planer.VORLAGE


# --- (2) der Bau ----------------------------------------------------------------------------------------------------

def _lauf(tmp_path, vorher, nachher):
    (tmp_path / "src").mkdir(exist_ok=True)
    (tmp_path / "src" / "liga.py").write_text(nachher, encoding="utf-8")
    stand = aenderung.Stand()
    stand.vorher["src/liga.py"] = vorher.encode("utf-8")
    return SimpleNamespace(aendern=["src/liga.py"], neu=[], stand=stand)


@pytest.mark.parametrize("vorher, nachher, fehlt", [
    (ALT, ALT + MAIN, True),                    # die Stufe bringt main, ohne Startblock: im Feld Stufe 3
    (ALT + MAIN + START, ALT + MAIN, True),     # die Stufe nimmt den Startblock
    (ALT + MAIN, ALT + MAIN + "\n\nX = 1\n", False),  # fehlte schon vorher neben main
    (ALT, ALT + MAIN + START, False),
])
def test_der_bau_verlangt_den_startblock_auch_beim_aendern(tmp_path, vorher, nachher, fehlt):
    lauf = _lauf(tmp_path, vorher, nachher)
    assert bau._einstieg_ohne_start(tmp_path, lauf, "python") == (["src/liga.py"] if fehlt else [])


# --- (3) noqa -------------------------------------------------------------------------------------------------------

def test_ein_neues_abschalten_ist_ein_befund(tmp_path, monkeypatch):
    rel = "src/liga.py"
    (tmp_path / "src").mkdir()
    alt = "import os  # noqa: F401\n"
    (tmp_path / rel).write_text(alt + "import sys  # noqa: F401\nx = 1  # type: ignore\n", encoding="utf-8")
    befunde = guete.abgeschaltet(tmp_path, rel, alt.encode("utf-8"))
    assert [(b.zeile, b.code) for b in befunde] == [(2, "noqa"), (3, "noqa")]
    assert "behebe den Befund, statt ihn abzuschalten" in befunde[0].text()
    monkeypatch.setattr(guete, "programm", lambda sprache: "/bin/true")
    monkeypatch.setattr(guete, "_pruefe", lambda befehl, ordner, rel: (0, ""))
    sprache = SimpleNamespace(guete=("ruff", "check"))
    neu, hinweis = guete.neue(sprache, tmp_path, rel, alt.encode("utf-8"))
    assert hinweis == "" and [b.zeile for b in neu] == [2, 3]
    # mit einem alten Befund des Werkzeugs (in beiden Fassungen) kommen die neuen Abschaltungen dazu
    monkeypatch.setattr(guete, "_pruefe", lambda befehl, ordner, rel: (1, f"{rel}:1:8: F401 `os` imported but unused"))
    neu, hinweis = guete.neue(sprache, tmp_path, rel, alt.encode("utf-8"))
    assert hinweis == "" and [(b.zeile, b.code) for b in neu] == [(2, "noqa"), (3, "noqa")], neu


# --- (4) die Handabnahme --------------------------------------------------------------------------------------------

def test_die_handabnahme_warnt_vor_einem_einstieg_ohne_startblock(git_repo, capsys):
    _kaskade(git_repo, 1)
    _schreibe(git_repo, "src/liga.py", ALT + MAIN)
    _commit(git_repo, "feat: liga ohne Startblock")
    assert handabnahme.ohne_start(git_repo, ["src/liga.py", "src/werkzeug.sh"]) == ["src/liga.py"]
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert ("Achtung (Kit-BL-544): src/liga.py hat main, aber keinen Startblock (if __name__ == \"__main__\":); "
            f"`{kitpfade.PYTHON} <datei>` tut darum nichts.") in aus, aus
    _schreibe(git_repo, "src/liga.py", ALT + MAIN + START)
    _commit(git_repo, "fix: Startblock")
    assert handabnahme.ohne_start(git_repo, ["src/liga.py"]) == []


def test_aufgerufen_liest_die_dateien_aus_den_schritten():
    text = ("## Schritte\n\n1. Start:\n\n```\npython3 src/liga.py start\n```\n\n2.\n\n```\npython src/b.py\n```\n\n"
            "## Ergebnis\n")
    assert handabnahme.aufgerufen(text) == ["src/liga.py", "src/b.py"]


# --- (5) LM Studio nur, wenn das Programm ein Modell anspricht ----------------------------------------------------

@pytest.mark.parametrize("code, nutzt", [
    ("import sqlite3\n\n\ndef f():\n    return sqlite3.connect(':memory:')\n", False),
    ("URL = 'http://127.0.0.1:1234/v1/chat/completions'\n", True),
    ("# fragt LM Studio\n", True),
])
def test_programm_nutzt_modell(tmp_path, code, nutzt):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text(code, encoding="utf-8")
    assert lmzeiten.programm_nutzt_modell(tmp_path) is nutzt


def test_ohne_modell_im_programm_keine_zeiten_in_der_handabnahme(git_repo, monkeypatch):
    _kaskade(git_repo, 1)
    _schreibe(git_repo, handabnahme.datei(1), handabnahme.vorlage({"n": 1, "umfasst": [1]}).replace(
        "Antwort:\n", "Antwort:\n\nB — keine Reaktion\n"))
    _commit(git_repo, "docs(plan): Handabnahme nach Kaskade 1")
    monkeypatch.setattr(handabnahme, "lm_aus", lambda wurzel, n: ["18:27–18:34"])
    monkeypatch.setattr(lmzeiten, "programm_nutzt_modell", lambda wurzel: False)
    assert handabnahme.lage(git_repo, 1)["lm_aus"] == []
    monkeypatch.setattr(lmzeiten, "programm_nutzt_modell", lambda wurzel: True)
    assert handabnahme.lage(git_repo, 1)["lm_aus"] == ["18:27–18:34"]


def test_der_berater_bekommt_die_zeiten_nur_mit_modell_im_programm():
    quelle = (Path(handabnahme.__file__).parent / "consultant.py").read_text(encoding="utf-8")
    assert "if vorher and not lmzeiten.programm_nutzt_modell(wurzel):" in quelle


# --- (6) src wie ein Paket ------------------------------------------------------------------------------------------

@pytest.mark.parametrize("alt, neu", [
    ("from src import liga\n", "import liga\n"),
    ("from src.liga import main, anlegen\n", "from liga import main, anlegen\n"),
    ("import src.liga as liga\n", "import liga as liga\n"),
    ("import src.liga\n\n\ndef test_x():\n    assert src.liga.main([]) == 0\n",
     "import liga\n\n\ndef test_x():\n    assert liga.main([]) == 0\n"),
    ("import os\nfrom pathlib import Path\n", "import os\nfrom pathlib import Path\n"),
])
def test_der_testschreiber_nimmt_src_als_ordner(alt, neu):
    assert abnahmetest.ohne_paket(alt) == neu


def test_der_testschreiber_ruft_es():
    assert "test = ohne_paket(test_text(antwort))" in inspect.getsource(abnahmetest.test_schreiben)
