"""Welle S134 (Kit-BL-814, Kit-BL-815): Ist die Folge der Stufen falsch, stellt das Kit sie um, statt anzuhalten.

WAS DIE ANALYSE ZEIGTE
    Ein Schalter sollte von der Seite verschwinden. Stufe 3 nahm ihn weg, und erst Stufe 6 hörte im Skript auf, ihn zu
    suchen; dazwischen startete die Seite nicht. 35 alte Testfälle waren nach Stufe 3 rot, 24 davon wären am Ende von
    selbst wieder grün gewesen. Der Plan hielt zweimal an, nach zwölf und nach neunzehn Minuten, und die Meldung nannte
    lauter Namen von Testfällen, aber nicht, woran es lag.

GEPRÜFT
    Dass die spätere Stufe davor rückt, mit allem, was sie braucht, und ohne das Modell; was als Abhängigkeit zählt; dass
    sonst alles ist wie vorher; dass es dem Modell sagt, wenn keine Reihenfolge hilft; und dass eine Meldung den Grund
    nennt, auch wenn dreißig Fälle rot sind.
"""
import re

import pytest

import planer
from test_bl496_bl500_s47_was_die_laeufe_von_k10_zeigten import KOPF, PLAN, Z, _git, _schreibe, modell  # noqa: F401

SPRACHE = {"html": "html", "js": "javascript", "css": "css", "py": "python"}


def _seite(*ids):
    return ('<!doctype html>\n<html lang="de">\n<body>\n' + "".join(f'<button id="{i}">{i}</button>\n' for i in ids)
            + '<script type="module" src="main.js"></script>\n</body>\n</html>\n')


def _start(*ids, laedt=""):
    return (f"import {{ gruss }} from './{laedt}';\n\n" if laedt else "") + "".join(
        f"document.getElementById('{i}').addEventListener('click', () => {{}});\n" for i in ids)


# Steht für den Browser: Das Skript stürzt ab, wenn es ein Element sucht, das der Seite fehlt, oder eine Datei lädt, die
# es nicht gibt. Dann ist jeder Fall rot, der die Seite öffnet.
TEST = '''import re
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"


def _oeffne():
    seite, skript = ((SRC / n).read_text(encoding="utf-8") for n in ("index.html", "main.js"))
    for name in re.findall(r"getElementById\\('(\\w+)'\\)", skript):
        if f'id="{name}"' not in seite:
            raise TypeError(f"Cannot read properties of null (reading 'addEventListener'), {name}")
    assert all((SRC / n).is_file() for n in re.findall(r"from '\\./([^']+)'", skript))
    return seite


'''


def _faelle(*ids, mal=1):
    return TEST + "\n\n".join(f"def test_{i}_{n}():\n    assert 'id=\"{i}\"' in _oeffne()\n" for i in ids for n in range(mal))


def _projekt(repo, seite, skript, test, nennt=""):
    for name, text in {"src/index.html": seite, "src/main.js": skript, "tests/test_seite.py": test}.items():
        _schreibe(repo, name, text)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "stand")
    rumpf = "## Lage\n\n- Neu." + (f"\n- Geänderte Datei: {nennt}" if nennt else "") + "\n"
    return {"plan": PLAN, "pfad": "plans/team-kaskade-10-x/auftrag.md", "text": KOPF + rumpf, "rumpf": rumpf,
            "sprache": planer.wege.SPRACHEN["js"], "dateien": [],
            "kopf": {"Plan": "Kaskade 10 — X", "Typ": "Bau", "Auftrag": "Neu.", "Vorbild": "keins"}}


def _stufen(*paare):
    """(schnitt, texte) aus (Datei, Code), optional mit True für eine neue Datei."""
    schnitt = [{"nr": n, "titel": f"Zu {d}", "datei": d, "neu": bool(neu), "funktionen": [],
                "inhalt": f"Siehe Stufe {n}."} for n, (d, _, *neu) in enumerate(paare, 1)]
    return schnitt, [f"**Umsetzung:** neu.\n\n{Z}{SPRACHE[d.rsplit('.', 1)[1]]}\n{code}{Z}\n" for d, code, *_ in paare]


def _vorab(repo, a, schnitt, texte):
    (repo / "plans").mkdir(exist_ok=True)
    (repo / PLAN).write_text(planer.plan_text(a, schnitt, texte, ["naht: main.start: x."]), encoding="utf-8")
    return planer.bestand_vorab(repo, a, "http://x", repo / "notizen", schnitt, texte, ["naht: main.start: x."])


def _folge(schnitt):
    return [f"{s['nr']} {s['datei'].split('/', 1)[1]}" for s in schnitt]


def test_die_spaetere_stufe_kommt_davor(git_repo, modell, monkeypatch, capsys):  # noqa: F811
    a = _projekt(git_repo, _seite("schalter", "menue"), _start("schalter", "menue"), _faelle("menue", mal=3))
    schnitt, texte = _stufen(("src/index.html", _seite("menue")), ("src/main.js", _start("menue")))
    a["app_texte"], alt, voraus = {0: texte[0]}, list(texte), []
    monkeypatch.setattr(planer, "_voraus", lambda betrieb, url, wurzel, a, schnitt, texte: voraus.append(_folge(schnitt)))
    assert _vorab(git_repo, a, schnitt, texte) == (0, "") and modell.anfragen == []
    assert _folge(schnitt) == ["1 main.js", "2 index.html"] and texte == alt[::-1]
    assert [s["inhalt"] for s in schnitt] == ["Siehe Stufe 1.", "Siehe Stufe 2."], "auch wo ein Text die Nummer nennt"
    assert a["app_texte"] == {1: alt[0]} and voraus == [["1 main.js", "2 index.html"]]
    plan = (git_repo / PLAN).read_text(encoding="utf-8")
    assert re.findall(r"^aendern: (.*)$", plan, re.M) == ["src/main.js", "src/index.html"]
    assert ("- Die Stufen stehen in einer anderen Reihenfolge als im ersten Entwurf: src/main.js vor src/index.html. Sonst "
            "wäre das Programm dazwischen kaputt gewesen (Kit-BL-814).\n") in plan
    assert "src/main.js vor src/index.html: Sonst wären dazwischen alte Tests rot" in capsys.readouterr().err


def test_dieselbe_reihenfolge_versucht_das_kit_nie_zweimal(git_repo):
    """Sonst könnten sich zwei Stufen ohne Ende abwechseln."""
    a = _projekt(git_repo, _seite("schalter", "menue"), _start("schalter", "menue"), _faelle("menue"))
    schnitt, texte = _stufen(("src/index.html", _seite("menue")), ("src/main.js", _start("menue")))
    war = [dict(s) for s in schnitt]
    for folgen, ja in (({("src/index.html", "src/main.js"), ("src/main.js", "src/index.html")}, False),
                       ({("src/index.html", "src/main.js")}, True)):
        assert planer.vorziehen(git_repo, a, schnitt, texte, 0, {"tests/test_seite.py::test_menue_0"}, {}, folgen) is ja
        assert (schnitt == war) is not ja


def test_was_sie_braucht_rueckt_mit(git_repo, modell):  # noqa: F811
    a = _projekt(git_repo, _seite("schalter", "menue"), _start("schalter", "menue"), _faelle("menue"))
    _schreibe(git_repo, "src/stil/style.css", "body {\n}\n")
    schnitt, texte = _stufen(("src/index.html", _seite("menue")), ("src/stil/style.css", "main {\n}\n"),
                             ("src/gruss.js", "export const gruss = 1;\n", True),
                             ("src/main.js", _start("menue", laedt="gruss.js")))
    assert _vorab(git_repo, a, schnitt, texte) == (0, "") and modell.anfragen == []
    assert _folge(schnitt) == ["1 gruss.js", "2 main.js", "3 index.html", "4 stil/style.css"]
    assert a["umgestellt"] == [("src/gruss.js und src/main.js", "src/index.html")]


def test_auch_die_seite_kommt_vor_ihr_skript(git_repo, modell):  # noqa: F811
    """Das Skript sucht ein Element, das erst die spätere Stufe auf die Seite bringt."""
    a = _projekt(git_repo, _seite("menue"), _start("menue"), _faelle("menue"))
    schnitt, texte = _stufen(("src/main.js", _start("menue", "suche")), ("src/index.html", _seite("menue", "suche")))
    assert _vorab(git_repo, a, schnitt, texte) == (0, "") and modell.anfragen == []
    assert _folge(schnitt) == ["1 index.html", "2 main.js"]


def test_was_am_ende_rot_ist_bleibt_eine_frage_an_das_modell(git_repo, modell):  # noqa: F811
    a = _projekt(git_repo, _seite("schalter", "menue"), _start("menue"), _faelle("schalter", "menue"))
    schnitt, texte = _stufen(("src/index.html", _seite("menue")), ("src/main.js", _start()))
    modell.antworten = [f"**Umsetzung:** bleibt.\n\n{Z}html\n{_seite('schalter', 'menue')}{Z}\n"]
    assert _vorab(git_repo, a, schnitt, texte) == (0, "") and _folge(schnitt) == ["1 index.html", "2 main.js"]
    anfrage, = modell.anfragen
    assert "tests/test_seite.py::test_schalter_0" in anfrage and "NUR BIS DAHIN ROT" not in anfrage
    assert "umgestellt" not in a and "Reihenfolge" not in (git_repo / PLAN).read_text(encoding="utf-8")


def test_hilft_keine_reihenfolge_erfaehrt_es_das_modell(git_repo, modell):  # noqa: F811
    """Die Seite verliert ein Element, das Skript sucht ein neues: So oder so startet sie dazwischen nicht."""
    a = _projekt(git_repo, _seite("schalter", "menue"), _start("schalter", "menue"), _faelle("menue"))
    schnitt, texte = _stufen(("src/index.html", _seite("menue", "suche")), ("src/main.js", _start("menue", "suche")))
    modell.antworten = [f"**Umsetzung:** neu.\n\n{Z}html\n{_seite('menue', 'suche')}<p>{n}</p>\n{Z}\n" for n in range(2)]
    code, satz = _vorab(git_repo, a, schnitt, texte)
    assert code == 7 and _folge(schnitt) == ["1 index.html", "2 main.js"]
    assert "=== NUR BIS DAHIN ROT ===\ntests/test_seite.py::test_menue_0: Am Ende des Plans" in modell.anfragen[0]
    assert "tests/test_seite.py::test_menue_0 — woran: E TypeError: Cannot read properties of null" in satz


def test_nennt_der_auftrag_die_datei_haelt_es_hier_nicht_an(git_repo, modell):  # noqa: F811
    a = _projekt(git_repo, _seite("schalter", "menue"), _start("schalter", "menue"), _faelle("menue"), "tests/test_seite.py")
    schnitt, texte = _stufen(("src/index.html", _seite("menue", "suche")), ("src/main.js", _start("menue", "suche")))
    modell.antworten = [f"**Umsetzung:** neu.\n\n{Z}html\n{_seite('menue', 'suche')}<p>{n}</p>\n{Z}\n" for n in range(2)]
    assert _vorab(git_repo, a, schnitt, texte) == (0, "") and len(modell.anfragen) == 1, "woran es liegt, bleibt gleich"


@pytest.mark.parametrize("hinten, code, vorne, neu, ja", [
    ("src/main.js", "import { a } from './logik/x.js';\n", "src/logik/x.js", False, True),
    ("src/main.js", "import { a } from './logik/ax.js';\n", "src/logik/x.js", False, False),
    ("src/index.html", '<a href="impressum.html">I</a>\n', "src/impressum.html", False, False),
    ("src/index.html", '<a href="impressum.html">I</a>\n', "src/impressum.html", True, True),
    ("src/index.html", '<script src="main.js"></script>\n', "src/main.js", False, False),
    ("src/liste.php", "<?php\nrequire __DIR__ . '/logik/db.php';\n", "src/logik/db.php", False, True),
    ("src/liste.php", "<?php\n?><a href=\"neu.php\">N</a>\n", "src/neu.php", False, False),
    ("src/b.py", "import os\nfrom a import f\n", "src/a.py", False, True),
    ("src/b.py", "import os\n\n\ndef a():\n    return 1\n", "src/a.py", False, False),
    ("src/a.py", "def g():\n    return 1\n", "src/a.py", False, True)])
def test_was_eine_stufe_braucht(hinten, code, vorne, neu, ja):
    schnitt = [{"datei": vorne, "neu": neu}, {"datei": hinten, "neu": False}]
    texte = [f"{Z}x\n1\n{Z}\n", f"{Z}x\n{code}{Z}\n"]
    assert planer._braucht(schnitt, texte, 1, 0) is ja


def test_was_das_kit_nachzieht_zaehlt_mit():
    schnitt = [{"datei": "a.dart", "neu": False, "mit": {"c.dart": []}}, {"datei": "b.dart", "neu": False, "mit": {"c.dart": []}}]
    assert planer._braucht(schnitt, [f"{Z}dart\n1\n{Z}\n"] * 2, 1, 0) and planer._mit_noetigen(schnitt, [f"{Z}dart\n1\n{Z}\n"] * 2, 0, 1) is None


# --- Kit-BL-815: woran es liegt ----------------------------------------------------------------------------------------

def test_dreissig_rote_faelle_und_der_grund_steht_vorn(git_repo, modell):  # noqa: F811
    """Im Protokoll stehen nur die ersten 300 Zeichen einer Meldung."""
    a = _projekt(git_repo, _seite("menue"), _start("menue"), _faelle("menue", mal=30))
    schnitt, texte = _stufen(("src/index.html", _seite("suche")))
    modell.antworten = [f"**Umsetzung:** neu.\n\n{Z}html\n{_seite('suche')}{Z}\n"] * 2
    code, satz = _vorab(git_repo, a, schnitt, texte)
    assert code == 7 and "TypeError: Cannot read properties of null" in f"Plan geschrieben: {PLAN}; {satz}"[:300]
    assert "30 Fälle in 1 Datei, woran: E TypeError" in satz and "test_menue_5 und 24 weitere" in satz
    assert satz.count("test_menue_") == 6 and modell.anfragen[0].count("E   TypeError") <= 1


def test_jeder_grund_steht_einmal_da():
    ausgabe = "".join(f"____ test_{n} ____\nE   TypeError: null\nE   at main.js\n" for n in range(40)) + "".join(
        f"FAILED tests/test_seite.py::test_{n} - TypeError\n" for n in range(40))
    assert planer._woran(ausgabe) == "E TypeError: null | E at main.js"
    kern = planer._rot_kern(ausgabe)
    assert kern.startswith("E TypeError: null | E at main.js | FAILED tests/test_seite.py::test_0") and len(kern) <= planer.ROT_ZEICHEN
    kurz = "E   assert 1 == 2\nFAILED tests/t.py::test_a - assert 1 == 2\n"
    assert planer._rot_kern(kurz) == "E   assert 1 == 2 | FAILED tests/t.py::test_a - assert 1 == 2"


def test_der_testschreiber_sieht_alle_roten_faelle(git_repo, modell):  # noqa: F811
    """Vorher sah plan nur das Ende der Ausgabe: Von dreißig roten Fällen durfte er die ersten nicht ändern."""
    a = _projekt(git_repo, _seite("menue"), _start("menue"), _faelle("menue", mal=30), "tests/test_seite.py")
    schnitt, texte = _stufen(("src/index.html", _seite("suche")), )
    texte[0] = texte[0].replace(_start("menue"), "")
    _schreibe(git_repo, "src/main.js", _start())
    _git(git_repo, "commit", "-qam", "ohne")
    neu = _faelle("menue", mal=30).replace("'id=\"menue\"' in", "'id=\"suche\"' in")
    modell.antworten = [f"{Z}python\n{neu}{Z}\n"]
    code, satz = planer.bestand_pruefen(git_repo, a, "http://x", git_repo / "notizen", schnitt, texte, schnitt[0], {})
    assert code == 0 and "bringt angepasste vorhandene Tests mit" in satz
    anfrage, = modell.anfragen
    rote = anfrage.split("=== ROTE FÄLLE ===\n")[1].split("\n")[0].split(", ")
    assert len(rote) == 30 and len(anfrage.split("=== ROT GEGEN DIE VORLAGE ===\n")[1]) < 3500
    assert planer._zur_datei("kurz", "tests/t.py", ["test_a"]) == "kurz"
