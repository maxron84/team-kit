"""Skizze H, Welle S77a (Kit-BL-576, Kit-BL-577): Die Brücke zu Node trägt NaN, Infinity und undefined; was sie nicht
tragen kann, liegt am Test.

DER ANLASS (2026-12-23)
    Kaskade 2 in `Feld M`: Marv fand, dass drehbareSteine bei einer Reihe NaN mit TypeError abbricht, statt [] zu
    liefern. Sein Reproducer-Test rief rufe(..., float("nan"), 4, "S"); json.dumps schrieb NaN, das kein JSON ist,
    und JSON.parse in der Brücke brach ab, bevor der Code lief: „die Brücke zu Node scheiterte (Code 1): SyntaxError:
    … is not valid JSON“. Seit Welle S76b zählte so ein Abbruch für den Code, der Reproducer ging durch, Frank
    versuchte dreimal denselben Fix, Axel nannte den Test als Ursache, der Fund ging an den Menschen, und der
    Frank-Fix danach hielt mit Exit 3. Den Fehler selbst hatte der Fix zu HM-2 schon behoben.

WAS HIER GEPRUEFT WIRD
    (1) Ohne Node: NaN, Infinity und -Infinity werden in jeder Tiefe zu {"$zahl": …} und zurück; anderes bleibt.
    (2) Mit Node: Argumente und Ergebnis tragen NaN, Infinity und undefined (UNDEFINIERT), auch im DOM-Lauf und in der
        Konsole; was die Brücke nicht tragen kann, ist BrueckenFehler, auch ein Auftrag, der kein JSON ist.
    (3) BrueckenFehler zählt für den Test (bausteine.an_sich_selbst), JsFehler weiter für den Code.
    (4) Wie im Feld: Der Reproducer zu NaN ist am Code vor dem Fix rot aus dem richtigen Grund und nach ihm grün.
    (5) Die Regeln für den Test nennen float("nan"), math.isnan und UNDEFINIERT.
"""
import importlib.util
import math
import shutil
import subprocess
from pathlib import Path

import pytest

import abnahmetest
import bausteine
import frank

WERKBANK = Path(__file__).resolve().parents[1]
JS = WERKBANK / "js"
NODE = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js fehlt")
ZIEL = ["tests/test_hm3_gitter.py"]
# Der Code im Feld beim Auftrag zu HM-3 (gekürzt): Die Grenzenprüfung lässt NaN durch.
VORHER = ("export function startposition() {\n"
          "  const g = Array.from({ length: 8 }, () => Array(8).fill(\".\"));\n"
          "  g[3][3] = \"S\"; g[3][4] = \"W\"; g[4][3] = \"W\"; g[4][4] = \"S\";\n  return g;\n}\n\n"
          "export function drehbareSteine(gitter, reihe, spalte, spieler) {\n"
          "  if (reihe < 0 || reihe >= gitter.length || spalte < 0 || spalte >= gitter[0].length) return [];\n"
          "  if (gitter[reihe][spalte] !== \".\") return [];\n  return [];\n}\n\n"
          "export function mittel(liste) {\n  console.log(0 / 0, 1 / 0, undefined);\n"
          "  return liste.reduce((s, x) => s + x, 0) / liste.length;\n}\n\n"
          "export function art(x) {\n  return [typeof x, String(x)];\n}\n\n"
          "export function echo(...a) {\n  return a;\n}\n\n"
          "export function tiefe(liste, objekt) {\n"
          "  return [typeof liste[1], Number.isNaN(liste[1]), liste[2] === undefined, typeof objekt.x, "
          "objekt.x === -Infinity];\n}\n")
# Der Fix zu HM-2 im Feld: Nur ganze Zahlen sind eine Position, NaN damit auch nicht.
NACHHER = VORHER.replace("  if (reihe < 0 ||", "  if (!Number.isInteger(reihe) || !Number.isInteger(spalte) || reihe < 0 ||")
# Der Reproducer-Test aus dem Feld, wörtlich.
REPRO = ("from jsbruecke import rufe\n\n\n"
         "def test_drehbare_steine_liefert_leeres_array_bei_nan_zeilenindex():\n"
         "    gitter = rufe(\"src/gitter.js\", \"startposition\")\n"
         "    assert rufe(\"src/gitter.js\", \"drehbareSteine\", gitter, float(\"nan\"), 4, \"S\") == []\n")
SPUR = ("tests/test_hm3_gitter.py:6: in test_drehbare_steine_liefert_leeres_array_bei_nan_zeilenindex\n"
        "    assert rufe(\"src/gitter.js\", \"drehbareSteine\", gitter, float(\"nan\"), 4, \"S\") == []\n"
        "tests/jsbruecke.py:160: in rufe\n"
        "    return _lauf({\"modul\": modul, \"funktion\": funktion, \"argumente\": list(argumente)})[\"wert\"]\n"
        "tests/jsbruecke.py:131: in _lauf\n"
        "    raise BrueckenFehler(f\"die Brücke kann den Aufruf nicht übertragen: {fehler}. …\") from None\n")


def _bruecke(wurzel=None):
    pfad = (wurzel / "tests" / "jsbruecke.py") if wurzel else JS / "jsbruecke.py"
    spec = importlib.util.spec_from_file_location(f"jsbruecke_s77a_{abs(hash(str(pfad)))}", pfad)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def _js_projekt(wurzel, code=VORHER):
    (wurzel / "tests").mkdir(parents=True, exist_ok=True)
    for name in ("jsbruecke.py", "jsbruecke.mjs"):
        shutil.copyfile(JS / name, wurzel / "tests" / name)
    shutil.copyfile(JS / "package.json", wurzel / "package.json")
    (wurzel / "src").mkdir(parents=True, exist_ok=True)
    (wurzel / "src" / "gitter.js").write_text(code, encoding="utf-8")
    return wurzel


# --- (1) ohne Node --------------------------------------------------------------------------------------------------

def test_nan_und_infinity_werden_in_jeder_tiefe_markiert_und_zurueck():
    b = _bruecke()
    hin = b._zu_json({"argumente": [float("nan"), [1.5, float("inf")], {"x": -float("inf")}, (2, "a")], "dom": False})
    assert hin == {"argumente": [{"$zahl": "NaN"}, [1.5, {"$zahl": "Infinity"}], {"x": {"$zahl": "-Infinity"}},
                                 [2, "a"]], "dom": False}
    assert math.isnan(b._aus_json({"$zahl": "NaN"}))
    assert b._aus_json({"$zahl": "Infinity"}) == math.inf and b._aus_json({"$zahl": "-Infinity"}) == -math.inf
    for bleibt in ({"$zahl": "7"}, {"$zahl": 1}, {"$zahl": "NaN", "x": 1}, {"tag": "div"}, {"$zahl": ["NaN"]}):
        assert b._aus_json(dict(bleibt)) == bleibt
    assert b.UNDEFINIERT == {"$undefiniert": True}
    assert issubclass(b.BrueckenFehler, ValueError)


def test_was_die_bruecke_nicht_traegt_ist_brueckenfehler_ohne_node(monkeypatch):
    b = _bruecke()
    monkeypatch.setattr(b.shutil, "which", lambda _: "/gibt/es/nicht/node")
    with pytest.raises(b.BrueckenFehler, match=r"nicht übertragen: Object of type set .*undefined ist UNDEFINIERT"):
        b.rufe("src/gitter.js", "echo", {1, 2})
    with pytest.raises(b.BrueckenFehler, match="nicht übertragen"):
        b.rufe("src/gitter.js", "echo", {(1, 2): "Schlüssel ohne Text"})


# --- (2) mit Node ---------------------------------------------------------------------------------------------------

@NODE
def test_argumente_und_ergebnis_tragen_nan_infinity_und_undefined(tmp_path):
    b = _bruecke(_js_projekt(tmp_path))
    zurueck = b.rufe("src/gitter.js", "echo", float("nan"), float("inf"), -float("inf"), [1, float("nan")],
                     {"x": float("inf")}, b.UNDEFINIERT, [b.UNDEFINIERT, 2])
    assert math.isnan(zurueck[0]) and zurueck[1] == math.inf and zurueck[2] == -math.inf
    assert zurueck[3][0] == 1 and math.isnan(zurueck[3][1]) and zurueck[4] == {"x": math.inf}
    assert zurueck[5] is None and zurueck[6] == [None, 2]  # undefined kommt als None zurück, wie vorher
    # in der Tiefe kommt beim Code an, was der Test meint, nicht das Zeichen der Brücke
    assert b.rufe("src/gitter.js", "tiefe", [1, float("nan"), b.UNDEFINIERT], {"x": -float("inf")}) == [
        "number", True, True, "number", True]
    assert b.rufe("src/gitter.js", "art", float("nan")) == ["number", "NaN"]
    assert b.rufe("src/gitter.js", "art", b.UNDEFINIERT) == ["undefined", "undefined"]
    assert b.rufe("src/gitter.js", "art", None) == ["object", "null"]
    assert math.isnan(b.rufe("src/gitter.js", "mittel", []))
    lauf = b.im_dom("src/gitter.js", "mittel", [])
    assert math.isnan(lauf.wert) and lauf.konsole == ["NaN Infinity undefined"]


@NODE
def test_ein_auftrag_der_kein_json_ist_kommt_als_brueckenfehler(tmp_path):
    wurzel = _js_projekt(tmp_path)
    lauf = subprocess.run(["node", "tests/jsbruecke.mjs"], input="[1, NaN]", capture_output=True, text=True,
                          cwd=wurzel, timeout=60, check=False)
    assert lauf.returncode == 0 and lauf.stdout.startswith('{"bruecke":"der Auftrag ist kein JSON: '), lauf
    b = _bruecke(wurzel)
    monkey = b.json.dumps
    try:
        b.json.dumps = lambda *_a, **_k: "[1, NaN]"
        with pytest.raises(b.BrueckenFehler, match="der Auftrag ist kein JSON"):
            b.rufe("src/gitter.js", "echo", 1)
    finally:
        b.json.dumps = monkey


# --- (3) wem es zählt -----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("nachricht", [
    "jsbruecke.BrueckenFehler: die Brücke kann den Aufruf nicht übertragen: Object of type set is not JSON serializable",
    "jsbruecke.BrueckenFehler: die Brücke kann den Aufruf nicht übertragen: der Auftrag ist kein JSON: Unexpected token",
    "BrueckenFehler: die Brücke kann den Aufruf nicht übertragen: x",
])
def test_was_die_bruecke_nicht_uebertragen_kann_liegt_am_test(nachricht):
    assert not bausteine.aus_dem_code(nachricht)
    assert bausteine.an_sich_selbst(SPUR, nachricht, ZIEL)


def test_was_der_code_warf_zaehlt_weiter_fuer_den_code():
    nachricht = "jsbruecke.JsFehler: TypeError: Cannot read properties of undefined (reading '4')"
    assert bausteine.aus_dem_code(nachricht) and not bausteine.an_sich_selbst(SPUR, nachricht, ZIEL)


# --- (4) wie im Feld ------------------------------------------------------------------------------------------------

def _lauf(wurzel):
    (wurzel / ZIEL[0]).write_text(REPRO, encoding="utf-8")
    return bausteine.abnahme(wurzel, ZIEL)


@NODE
def test_der_reproducer_zu_nan_ist_vor_dem_fix_rot_aus_dem_richtigen_grund(tmp_path):
    erg = _lauf(_js_projekt(tmp_path))
    assert erg["code"] == 1 and erg["gescheitert"] == 1 and erg["an_sich"] == [], erg
    assert frank._urteil(erg) is None
    assert "TypeError: Cannot read properties of undefined" in erg["ausgabe"], erg["ausgabe"][-1500:]
    assert "is not valid JSON" not in erg["ausgabe"]


@NODE
def test_der_reproducer_zu_nan_ist_nach_dem_fix_gruen(tmp_path):
    erg = _lauf(_js_projekt(tmp_path, NACHHER))
    assert erg["code"] == 0 and erg["gescheitert"] == 0, erg


# --- (5) die Regeln für den Test ------------------------------------------------------------------------------------

def test_die_regeln_fuer_den_test_nennen_nan_und_undefined():
    regeln = abnahmetest.REGELN_BRUECKE
    assert 'float(\\"nan\\")' not in regeln  # im Text steht es, wie das Modell es schreibt
    for teil in ('float("nan")', 'float("inf")', "math.isnan", "UNDEFINIERT aus jsbruecke", "undefined als None"):
        assert teil in regeln, teil
    assert regeln in abnahmetest.AUFTRAG_TEST_JS
