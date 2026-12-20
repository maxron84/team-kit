"""Skizze H, Welle S60 (Kit-BL-541, Kit-BL-542): Ein neuer Einstieg in Python endet mit dem Startblock, eine Stufe
darf ihn nachtragen, und plan nimmt eine Naht, die das Modell wie ein Paket schreibt.

DER ANLASS (2026-12-20)
    Im nächsten Feld des local kit legte Kaskade 1 `src/liga.py` mit main an, aber ohne `if __name__ == "__main__":`.
    Die Abnahmetests rufen main([...]) direkt und waren grün; `python3 src/liga.py start` tat nichts. Erst die
    Handabnahme fand es: „B: 1. Keine Reaktion und keine neue Datei.“ Der Owner, als er die Ursache fand:
    „Zwischeninfo aus dem Felde: Das Modell hat in einer einzigen Pythondatei den main Einstiegspunkt vergessen...“

WAS HIER GEPRUEFT WIRD
    (1) bau: Ein neues Modul mit main ohne Startblock ist ein gescheiterter Versuch, und der nächste bekommt den Grund;
        mit Startblock, ohne main oder in einer Testdatei nicht.
    (2) teile.ausserhalb: Der Startblock zählt zu main, und einer, der fehlte, darf dazukommen, auch wenn die Stufe nur
        andere Funktionen nennt; einen vorhandenen ändern darf sie dann nicht.
    (3) Kit-BL-542: Der Plan, der den Startblock nachtragen sollte, hielt zweimal mit Exit 6: Das Modell schrieb die
        Naht im Fokus sechsmal als naht: src.liga.main: …, wie den Pfad eines Pakets. Die Meldung aus dem Feld:
        „plan: Fokus-Block nach 3 Versuchen nicht in Form (Exit 6), zweimal in Folge“.
"""
from pathlib import Path
from types import SimpleNamespace

import pytest

import aenderung
import bau
import planer
import teile
from modellwahl import MODELL_TURBO

ROT = {"code": 1, "gesammelt": 1}
GRUEN = {"code": 0, "ausgabe": "1 passed", "gesammelt": 1, "bestanden": 1, "gescheitert": 0, "fehler": 0,
         "uebersprungen": 0}
MIT_MAIN = '"""liga: die Liga."""\nimport sys\n\n\ndef main(argv=None):\n    """Der Einstieg."""\n    return 0\n'
START = '\n\nif __name__ == "__main__":\n    sys.exit(main())\n'


class _Halt(Exception):
    """Der Versuch kam bis vor den Commit."""


def _halt():
    raise _Halt


def _neu(pfad, inhalt):
    return f"datei: {pfad}\n<<<<<<< SEARCH\n\n=======\n{inhalt}\n>>>>>>> REPLACE\n"


def _versuch(tmp_path, monkeypatch, pfad, inhalt):
    (tmp_path / "src").mkdir(exist_ok=True)
    monkeypatch.setattr(bau.lmrest, "auftrag",
                        lambda *a, **k: SimpleNamespace(text=_neu(pfad, inhalt), ausgabe_token=1, stopgrund="stop"))
    monkeypatch.setattr(bau.bausteine, "abnahme", lambda wurzel, ziele, *_, **__: dict(GRUEN))
    monkeypatch.setattr(bau, "_tests_der_aenderung", lambda wurzel, pfade, *_, **__: [])
    lauf = SimpleNamespace(wurzel=Path(tmp_path), aendern=[], neu=[pfad], ziele=["tests/test_neu.py"],
                           diff=lambda: "", fremd_bewegt=_halt, modell=MODELL_TURBO, modelle=[MODELL_TURBO],
                           stand=aenderung.Stand(), auftrag=SimpleNamespace(funktionen=[]), stack="python")
    return bau._versuch(lauf, bau._Versuch(1, None), "t", ROT, "u")


# --- (1) bau --------------------------------------------------------------------------------------------------------

def test_ein_neuer_einstieg_ohne_startblock_scheitert_mit_dem_grund(tmp_path, monkeypatch):
    with pytest.raises(bau._Gescheitert) as fehler:
        _versuch(tmp_path, monkeypatch, "src/liga.py", MIT_MAIN)
    text = str(fehler.value)
    assert text.startswith("Versuch 1: src/liga.py: main ohne Startblock, so tut der Aufruf nichts;"), text
    assert 'if __name__ == "__main__": und darin sys.exit(main())' in text


@pytest.mark.parametrize("pfad, inhalt", [
    ("src/liga.py", MIT_MAIN + START),
    ("src/tabelle.py", '"""tabelle: die Tabelle."""\n\n\ndef punkte(siege):\n    """Drei je Sieg."""\n'
                       "    return 3 * siege\n"),
    ("src/test_innen.py", MIT_MAIN),
])
def test_mit_startblock_ohne_main_oder_als_test_geht_es_durch(tmp_path, monkeypatch, pfad, inhalt):
    with pytest.raises(_Halt):
        _versuch(tmp_path, monkeypatch, pfad, inhalt)


def test_nur_fuer_python(tmp_path):
    lauf = SimpleNamespace(neu=["src/liga.py"])
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "liga.py").write_text(MIT_MAIN, encoding="utf-8")
    assert bau._einstieg_ohne_start(tmp_path, lauf, "python") == ["src/liga.py"]
    assert bau._einstieg_ohne_start(tmp_path, lauf, "bash") == []


# --- (2) der Startblock in der Stufe --------------------------------------------------------------------------------

def test_ein_fehlender_startblock_darf_dazukommen():
    assert not teile.ausserhalb(MIT_MAIN, MIT_MAIN + START, ["tabelle"])


def test_ein_vorhandener_startblock_bleibt_ausserhalb_einer_anderen_funktion():
    geaendert = MIT_MAIN + START.replace("sys.exit(main())", "print(main())")
    assert teile.ausserhalb(MIT_MAIN + START, geaendert, ["tabelle"])


def test_mit_main_gehoert_der_startblock_dazu():
    geaendert = MIT_MAIN + START.replace("sys.exit(main())", "sys.exit(main(sys.argv[1:]))")
    assert not teile.ausserhalb(MIT_MAIN + START, geaendert, ["main"])


def test_hat_start():
    assert teile.hat_start(MIT_MAIN + START) and not teile.hat_start(MIT_MAIN) and not teile.hat_start("def (:")


# --- (3) die Naht wie ein Paket -------------------------------------------------------------------------------------

FELD = ("naht: src.liga.main: start legt die Datenbank unter dem Pfad aus der Option --datenbank an und schreibt den "
        "Text Liga bereit. auf stdout mit Exit 0.")


@pytest.mark.parametrize("datei, zeile, erwartet", [
    ("src/liga.py", FELD, FELD.replace("naht: src.liga.main", "naht: liga.main")),
    ("src/paket/teil.py", "naht: src.paket.teil.f: Sie gibt 1 zurück.", "naht: teil.f: Sie gibt 1 zurück."),
    ("liga/liga.py", "naht: liga.main: Er startet.", "naht: liga.main: Er startet."),
    ("src/liga.py", "naht: src/liga.main: Er startet.", "naht: liga.main: Er startet."),
])
def test_die_naht_wie_ein_paket_kommt_in_form(datei, zeile, erwartet):
    assert planer.fokus_lesen(f"```fokus\n{zeile}\n```", [{"datei": datei}]) == [erwartet]


def test_ein_fremdes_paket_bleibt_ein_fehler():
    with pytest.raises(planer.NichtInForm, match="nicht in der Form modul.funktion: text"):
        planer.fokus_lesen("```fokus\nnaht: anderes.liga.main: Er startet.\n```", [{"datei": "src/liga.py"}])


def test_ohne_stamm_dahinter_bleibt_der_ordner_stehen():
    """Steht hinter dem Ordner kein Stamm aus dem Schnitt, bleibt die Naht, wie sie ist; der Fehler nennt die Datei."""
    with pytest.raises(planer.NichtInForm, match="naht src.main: x nennt keine Datei aus aendern oder neu"):
        planer.fokus_lesen("```fokus\nnaht: src.main: x\n```", [{"datei": "src/liga.py"}])
