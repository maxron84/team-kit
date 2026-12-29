"""Skizze H, Welle S106 (Kit-BL-727): Zwei verschiedene Fehler teilen sich nicht mehr dieselben Runden.

DER ANLASS
    In der zweiten Kaskade des Spiels „Zahlen raten“ (2026-12-29) war in Stufe 4 der eigene Test rot, zu Recht, und
    zwei Runden später grün. Danach war der Test von Stufe 3 rot: Er verlangte auf der geladenen Seite eine leere Liste,
    und Stufe 4 schreibt „Noch keine gewonnenen Spiele.“ hinein. Eine Runde hätte ihn gerichtet, aber beide waren
    verbraucht. plan endete nach neun Minuten mit Exit 6 und warf den ganzen Entwurf weg.

WAS HIER GEPRUEFT WIRD
    (1) Ist nach dem eigenen Test der einer früheren Stufe rot, hat er so viele Runden, als hätte der eigene keine
        gebraucht, und das nur einmal: Zwei Tests, die einander brechen, drehen sich nicht im Kreis.
    (2) Der Test einer Seite erfährt, dass eine spätere Stufe ändert, was die geladene Seite zeigt, und prüft nur, was
        in ihr steht.
    (3) Ändert eine Runde nur den Rumpf einer Funktion, bleibt der Test einer späteren Stufe, den das Modell im Voraus
        schon schreibt. In der Probe war der von Stufe 5 nach vier Minuten fertig und fiel weg.
"""
from types import SimpleNamespace

import pytest

import planer
import test_kit_s10b_selbst_frueher as s10b
import wege
from test_kit_s10b_selbst_frueher import lage  # noqa: F401

ROT_FRUEHER = (1, "E assert 2 == 1\nFAILED tests/test_k9_stufe1.py::test_eins - assert 2 == 1", s10b.TEST_EINS)
VORLAGE = f"Urteil: Vorlage\nGrund: Stufe 2 liefert zwei.\n{s10b.ZWEI}"
TEST = "Urteil: Test\nGrund: Stufe 2 ändert den Wert nach dem Auftrag."


@pytest.fixture
def eigener(lage, monkeypatch):  # noqa: F811
    """lage, und der eigene Test von Stufe 2 ist so oft rot, wie lage.eigen es sagt."""
    lage.eigen = []

    def pruefe(wurzel, plan, schnitt, texte, nr, test=None):
        gruen = lage.eigen.pop(0) if lage.eigen else True
        rot = "" if gruen else "FAILED tests/test_k9_stufe2.py::test_zwei - assert 1 == 2"
        return gruen, rot, test or "eigener Test"
    monkeypatch.setattr(planer, "pruefe_stufe", pruefe)
    return lage


def test_der_fruehere_test_hat_seine_eigenen_runden(eigener):
    eigener.eigen, eigener.frueher = [False, False, True], [ROT_FRUEHER, None]
    eigener.antworten = [VORLAGE, VORLAGE, TEST]
    assert s10b._selbst(eigener, {1: 2, 2: 2}) == (0, "")
    assert len(eigener.anfragen) == 3 and eigener.anfragen[2].startswith(planer.RUNDE_FRUEHER)
    assert [stufe for stufe, _ in eigener.tests] == [1]


def test_bleibt_er_rot_ist_nach_seinen_runden_schluss(eigener):
    eigener.eigen, eigener.frueher = [False, False], [ROT_FRUEHER] * 3
    eigener.antworten = [VORLAGE] * 4
    code, grund = s10b._selbst(eigener, {1: 2, 2: 2})
    assert code == 6 and grund.startswith("rot nach den Runden (der Test von Stufe 1): FAILED tests/test_k9_stufe1.py")
    assert len(eigener.anfragen) == 4 and eigener.antworten == []


def test_zwei_tests_die_einander_brechen_drehen_sich_nicht_im_kreis(eigener):
    # eigener rot, früherer rot, eigener rot, früherer rot …: jede Runde richtet den einen und bricht den anderen
    eigener.eigen, eigener.frueher = [False, True] * 20, [ROT_FRUEHER] * 20
    eigener.antworten = [VORLAGE] * 20
    code, grund = s10b._selbst(eigener, {1: 2, 2: 2})
    assert code == 6 and "rot nach den Runden" in grund
    assert len(eigener.anfragen) == 3, "eine Runde für den eigenen, dann höchstens zwei zusammen"


def test_ohne_eigene_runde_bleibt_die_zahl_wie_sie_war(eigener):
    eigener.frueher = [ROT_FRUEHER] * 3
    eigener.antworten = [VORLAGE] * 3
    rest = {1: 2, 2: 2}
    assert s10b._selbst(eigener, rest)[0] == 6
    assert len(eigener.anfragen) == 2 and rest == {1: 2, 2: 0}


SEITE = '```html\n<body><ul id="top"></ul><script type="module" src="main.js"></script></body>\n```'


def _schnitt(*dateien):
    return [{"nr": n, "titel": d, "datei": d, "neu": False} for n, d in enumerate(dateien, 1)]


def test_der_test_der_seite_weiss_dass_ihr_code_sich_noch_aendert():
    schnitt = _schnitt("src/logik/spiel.js", "src/index.html", "src/stil/style.css", "src/oberflaeche/zeige.js",
                       "src/main.js")
    texte = ["```javascript\n```", SEITE, "```css\n```", "```javascript\n```", "```javascript\n```"]
    zusatz = planer._zusatz(schnitt, texte, schnitt[1])
    assert "=== DIE SEITE ===" in zusatz and "Stufe 4 (src/oberflaeche/zeige.js), Stufe 5 (src/main.js)" in zusatz
    assert "spiel.js" not in zusatz and "style.css" not in zusatz
    assert 'im_seite("src/index.html", module=False)' in zusatz and "dass dort noch nichts steht" in zusatz
    for s in (schnitt[0], *schnitt[2:]):
        assert planer._zusatz(schnitt, texte, s) == "", s["datei"]


@pytest.mark.parametrize("dateien, seite", [
    (("src/index.html",), SEITE),  # danach ändert sich nichts mehr
    (("src/index.html", "src/stil/style.css"), SEITE),
    (("src/index.html", "src/main.js"), "```html\n<body><p>Hilfe</p></body>\n```"),  # die Seite lädt keinen Code
])
def test_sonst_steht_nichts_dazu(dateien, seite):
    schnitt = _schnitt(*dateien)
    assert planer._zusatz(schnitt, [seite] + ["```\n```"] * (len(dateien) - 1), schnitt[0]) == ""


# --- (3) ein fertiger Test bleibt -----------------------------------------------------------------------------------

ZEIGE = """export function zeichnen(wurzel, spiel) {
  const li = %s.createElement("li");
  li.textContent = %s;
  wurzel.append(li);
}
"""


@pytest.fixture
def begonnen(monkeypatch):
    """Ein Betrieb, in dem das Modell an jedem Test schon schreibt."""
    namen = []
    monkeypatch.setattr(planer.zugleich, "laeuft", lambda: SimpleNamespace(begonnen=lambda n: namen.append(n) or True))
    return namen


def _stand(a, tmp_path, zeige, seite="<p>Los</p>"):
    schnitt = _schnitt("src/index.html", "src/oberflaeche/zeige.js", "src/main.js")
    for s in schnitt:
        s["neu"] = True
    return planer._gleicher_stand(a, tmp_path, schnitt, [f"```html\n{seite}\n```", f"```javascript\n{zeige}```", "x"],
                                   3)


def test_ein_anderer_rumpf_laesst_den_fertigen_test_stehen(tmp_path, begonnen):
    a = {"sprache": wege.sprache("js")}
    vorher = _stand(a, tmp_path, ZEIGE % ("wurzel.ownerDocument", '"Noch leer."'))
    nachher = _stand(a, tmp_path, ZEIGE % ("document", '"Noch leer."'))
    assert nachher == vorher and "ownerDocument" in nachher["src/oberflaeche/zeige.js"]
    assert begonnen == ["Test für Stufe 3"]
    nachher["src/oberflaeche/zeige.js"] = "verbogen"
    assert _stand(a, tmp_path, ZEIGE % ("document", '"Noch leer."')) == vorher, "wer ihn ändert, ändert nur seinen"


@pytest.mark.parametrize("zeige, seite", [
    (ZEIGE % ("document", '"Noch nichts."'), "<p>Los</p>"),  # ein Text, den der Mensch liest
    ((ZEIGE % ("document", '"Noch leer."')).replace("(wurzel, spiel)", "(wurzel, spiel, beste = [])"), "<p>Los</p>"),
    ((ZEIGE % ("document", '"Noch leer."')) + "\nexport function leeren() {\n}\n", "<p>Los</p>"),
    (ZEIGE % ("document", '"Noch leer."'), "<p id=\"los\">Los</p>"),  # von einer Seite zählt alles
])
def test_was_ein_test_sieht_zaehlt(tmp_path, begonnen, zeige, seite):
    a = {"sprache": wege.sprache("js")}
    vorher = _stand(a, tmp_path, ZEIGE % ("document", '"Noch leer."'))
    nachher = _stand(a, tmp_path, zeige, seite)
    assert nachher != vorher and nachher["src/oberflaeche/zeige.js"].strip() == zeige.strip()


def test_ohne_betrieb_gilt_was_jetzt_da_ist(tmp_path, monkeypatch):
    monkeypatch.setattr(planer.zugleich, "laeuft", lambda: None)
    a = {"sprache": wege.sprache("js")}
    _stand(a, tmp_path, ZEIGE % ("wurzel.ownerDocument", '"Noch leer."'))
    assert "ownerDocument" not in _stand(a, tmp_path, ZEIGE % ("document", '"Noch leer."'))["src/oberflaeche/zeige.js"]


@pytest.mark.parametrize("name, datei, code, rumpf, kopf", [
    ("python", "src/a.py", "def f(x):\n    return x + 1\n", ("x + 1", "1 + x"), ("f(x)", "f(x, y=0)")),
    ("bash", "src/a.sh", "#!/bin/bash\nf() {\n  echo $((x + 1))\n}\n", ("x + 1", "1 + x"), ("f()", "g()")),
    ("php", "src/logik/a.php", "<?php\nfunction f(int $x): int\n{\n    return $x + 1;\n}\n", ("$x + 1", "1 + $x"),
     ("f(int $x)", "f(int $x, int $y)")),
    ("flutter", "lib/logik/a.dart", "int f(int x) {\n  return x + 1;\n}\n", ("x + 1", "1 + x"),
     ("f(int x)", "f(int x, int y)")),
])
def test_in_jeder_sprache(name, datei, code, rumpf, kopf):
    sprache = wege.sprache(name)
    umriss = [planer._umriss(sprache.funktion, name, {datei: c})
              for c in (code, code.replace(*rumpf), code.replace(*kopf))]
    assert umriss[0][datei][0], "die Zeile der Funktion"
    assert umriss[0] == umriss[1] != umriss[2]


def test_eine_seite_in_php_zaehlt_ganz():
    seite = {"src/index.php": "<?php\nfunction f() {\n}\n?>\n<p>Los</p>\n"}
    assert planer._umriss(wege.sprache("php").funktion, "php", seite) == seite
