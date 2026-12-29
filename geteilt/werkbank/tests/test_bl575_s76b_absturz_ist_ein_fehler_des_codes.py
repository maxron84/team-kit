"""Skizze H, Welle S76b (Kit-BL-575): Was über die Brücke zu Node hochkommt, ist ein Fehler des Codes, nicht des Tests.

DER ANLASS (2026-12-23)
    Kaskade 1 in `Feld M` (das erste Projekt in JavaScript): Marv fand, dass leeresGitter bei riesiger Größe Node mit
    vollem Speicher abbrechen lässt, statt einen RangeError zu werfen. Der Reproducer-Test für Frank rief genau das
    auf, mit pytest.raises(JsFehler, match="RangeError"); Node brach ab, die Brücke meldete RuntimeError. Die Werkbank
    nannte den Test „scheitert an sich selbst (Ausnahme im eigenen Code des Tests)“, denn die innerste Stelle im
    Projekt war tests/jsbruecke.py, ein Hilfsmodul unter dem Test-Ordner. So galt in JavaScript jede Ausnahme des Codes
    als Fehler des Tests, nur ein assert nicht: Kein Fund über einen Fehler, der wirft, abbricht oder hängt, kam je zu
    Frank. Die Meldung selbst nannte nur die Adressen des Stapels von V8, nicht „heap out of memory“.

WAS HIER GEPRUEFT WIRD
    (1) bausteine.an_sich_selbst: Liegt die innerste Stelle in der Brücke, zählt JsFehler (der Code warf), der Abbruch
        von Node und die Frist der Brücke wie eine Stelle im Produktivcode; ein Modul oder Export, den es nicht gibt,
        ein Element, das fehlt, ein Argument, das kein JSON ist, und Node, das fehlt, bleiben ein Fehler des Tests.
        Andere Hilfsmodule und Python bleiben, wie sie waren; die Meldung der alten Brücke gilt auch.
    (2) Die Brücke nennt den Grund des Abbruchs (FATAL ERROR: … heap out of memory) und das Signal, die Frist als Satz.
    (3) Mit Node, wie im Feld: Der Reproducer-Test zum vollen Speicher ist rot aus dem richtigen Grund (frank._urteil
        ohne Einwand), einer gegen einen Export, den es nicht gibt, scheitert an sich selbst; Ausnahme und Hängen des
        Codes zählen für den Code.
"""
import shutil
import signal
from pathlib import Path

import pytest

import bausteine
import frank

WERKBANK = Path(__file__).resolve().parents[1]
JS = WERKBANK / "js"
NODE = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js fehlt")
GITTER = ("// gitter.js: das leere Gitter\n\n"
          "export function leeresGitter(reihen, spalten, zeichen = \".\") {\n"
          "  if (!Number.isInteger(reihen) || reihen < 1) {\n"
          "    throw new RangeError(`Ungültige Größe: reihen=${reihen}`);\n  }\n"
          "  return Array.from({ length: reihen }, () => Array(spalten).fill(zeichen));\n}\n\n"
          "export function wirft() {\n  return null.x;\n}\n\n"
          "export function haengt() {\n  for (;;) {\n    // nie fertig\n  }\n}\n")
REPRO = ("import pytest\n\nfrom jsbruecke import JsFehler, rufe\n\n\n"
         "def test_leeres_gitter_liefert_gitter_fuer_gultige_groessen():\n"
         "    with pytest.raises(JsFehler, match=\"RangeError\"):\n"
         "        rufe(\"src/gitter.js\", \"leeresGitter\", 999999999, 999999999)\n")
# So sah die Meldung im Feld aus (alte Brücke), gekürzt.
SPUR = ("tests/test_hm1_gitter.py:8: in test_leeres_gitter_liefert_gitter_fuer_gultige_groessen\n"
        "    rufe(\"src/gitter.js\", \"leeresGitter\", 999999999, 999999999)\n"
        "tests/jsbruecke.py:117: in rufe\n"
        "    return _lauf({\"modul\": modul, \"funktion\": funktion, \"argumente\": list(argumente)})[\"wert\"]\n"
        "tests/jsbruecke.py:107: in _lauf\n"
        "    raise RuntimeError(f\"die Brücke zu Node scheiterte (Code {lauf.returncode}): …\")\n"
        "E   RuntimeError: die Brücke zu Node scheiterte (Code -6): 0x7f84a4390058  [/lib/x86_64-linux-gnu/libnode.so]\n")
ZIEL = ["tests/test_hm1_gitter.py"]


def _bruecke():
    import importlib.util
    spec = importlib.util.spec_from_file_location("jsbruecke_kit", JS / "jsbruecke.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


# --- (1) an_sich_selbst ---------------------------------------------------------------------------------------------

@pytest.mark.parametrize("nachricht", [
    "jsbruecke.JsFehler: TypeError: Cannot read properties of null (reading 'x')",
    "jsbruecke.JsFehler: RangeError: Ungültige Größe",
    "JsFehler: SyntaxError: Unexpected token '}'",
    "RuntimeError: die Brücke zu Node scheiterte (Code -6, SIGABRT): FATAL ERROR: invalid table size Allocation "
    "failed - JavaScript heap out of memory",
    "RuntimeError: die Brücke zu Node scheiterte (Code -6): 0x7f84a4390058  [/lib/x86_64-linux-gnu/libnode.so]",
    "RuntimeError: die Brücke zu Node scheiterte (Code 1): ",
    "RuntimeError: die Brücke zu Node scheiterte: Der Code lief länger als 60 s, die Frist der Brücke",
    "subprocess.TimeoutExpired: Command '['/usr/bin/node', 'tests/jsbruecke.mjs']' timed out after 60 seconds",
])
def test_was_der_code_warf_ist_kein_fehler_des_tests(nachricht):
    assert bausteine.aus_dem_code(nachricht)
    assert not bausteine.an_sich_selbst(SPUR, nachricht, ZIEL)


@pytest.mark.parametrize("nachricht", [
    "jsbruecke.JsFehler: ReferenceError: src/gitter.js exportiert gibtsnicht nicht",
    "jsbruecke.JsFehler: ReferenceError: kein Element zu #brett .zelle",
    "jsbruecke.JsFehler: Error: Cannot find module '/x/src/nichtda.js' imported from /x/tests/jsbruecke.mjs",
    "TypeError: Object of type object is not JSON serializable",
    "RuntimeError: Node.js fehlt: node ist nicht im PATH",
    "KeyError: 'wert'",
])
def test_was_die_bruecke_am_aufruf_des_tests_ablehnt_bleibt_beim_test(nachricht):
    assert not bausteine.aus_dem_code(nachricht)
    assert bausteine.an_sich_selbst(SPUR, nachricht, ZIEL)


def test_ein_anderes_hilfsmodul_und_python_bleiben_wie_sie_waren():
    helfer = SPUR.replace("tests/jsbruecke.py", "tests/helfer.py")
    assert bausteine.an_sich_selbst(helfer, "RuntimeError: die Brücke zu Node scheiterte (Code -6): x", ZIEL)
    im_code = ("tests/test_hm1_liga.py:5: in test_x\n    liga.main()\nsrc/liga.py:3: in main\n    raise KeyError\n")
    assert not bausteine.an_sich_selbst(im_code, "KeyError: 'x'", ["tests/test_hm1_liga.py"])
    assert bausteine.an_sich_selbst(SPUR, "jsbruecke.JsFehler: TypeError: x", ["tests/jsbruecke.py"])  # Ziel selbst


# --- (2) die Meldung der Brücke -------------------------------------------------------------------------------------

def test_die_bruecke_nennt_den_grund_und_das_signal():
    bruecke = _bruecke()
    stderr = ("\n<--- Last few GCs --->\n\n[1:0x55] 181 ms: Mark-Compact 66.0 (82.4) -> 64.8 (98.4) MB\n\n"
              "<--- JS stacktrace --->\n\nFATAL ERROR: invalid table size Allocation failed - JavaScript heap out of "
              "memory\n----- Native stack trace -----\n\n 1: 0x7f712f43b90e node::OOMErrorHandler(char const*) "
              "[/lib/x86_64-linux-gnu/libnode.so.115]\n 2: 0x7f712f9eecc0 v8::Utils::ReportOOMFailure\n")
    assert bruecke._ursache(stderr) == ("FATAL ERROR: invalid table size Allocation failed - JavaScript heap out of "
                                        "memory")
    assert bruecke._ursache("nur etwas\nam Ende\n") == "nur etwas\nam Ende"
    abbruch = signal.SIGABRT  # 6, unter Windows 22
    assert bruecke._code(-abbruch) == f"Code -{int(abbruch)}, SIGABRT" and bruecke._code(1) == "Code 1"
    assert bruecke._code(-200) == "Code -200"


# --- (3) mit Node, wie im Feld --------------------------------------------------------------------------------------

def _js_projekt(wurzel):
    for name in ("jsbruecke.py", "jsbruecke.mjs"):
        (wurzel / "tests").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(JS / name, wurzel / "tests" / name)
    shutil.copyfile(JS / "package.json", wurzel / "package.json")
    (wurzel / "src").mkdir(parents=True, exist_ok=True)
    (wurzel / "src" / "gitter.js").write_text(GITTER, encoding="utf-8")
    return wurzel


def _lauf(wurzel, test):
    (wurzel / ZIEL[0]).write_text(test, encoding="utf-8")
    return bausteine.abnahme(wurzel, ZIEL)


@NODE
def test_der_reproducer_zum_vollen_speicher_ist_rot_aus_dem_richtigen_grund(tmp_path):
    erg = _lauf(_js_projekt(tmp_path), REPRO)
    assert erg["code"] == 1 and erg["gescheitert"] == 1 and erg["an_sich"] == [], erg
    assert frank._urteil(erg) is None
    assert "SIGABRT" in erg["ausgabe"] and "heap out of memory" in erg["ausgabe"], erg["ausgabe"][-1500:]


@NODE
def test_ein_export_den_es_nicht_gibt_scheitert_am_test(tmp_path):
    test = ("from jsbruecke import rufe\n\n\n"
            "def test_leeres_gitter_liefert_gitter_fuer_gultige_groessen():\n"
            "    assert rufe(\"src/gitter.js\", \"gibtsnicht\", 2, 2) == []\n")
    erg = _lauf(_js_projekt(tmp_path), test)
    assert erg["an_sich"] and "exportiert gibtsnicht nicht" in erg["an_sich"][0], erg
    assert frank._urteil(erg).startswith("Der Test scheitert an sich selbst")


@NODE
def test_eine_ausnahme_und_ein_haengen_des_codes_zaehlen_fuer_den_code(tmp_path):
    test = ("import jsbruecke\nfrom jsbruecke import rufe\n\n\n"
            "def test_wirft():\n    assert rufe(\"src/gitter.js\", \"wirft\") == 1\n\n\n"
            "def test_haengt(monkeypatch):\n    monkeypatch.setattr(jsbruecke, \"FRIST_S\", 2)\n"
            "    assert rufe(\"src/gitter.js\", \"haengt\") == 1\n")
    erg = _lauf(_js_projekt(tmp_path), test)
    assert erg["gescheitert"] == 2 and erg["an_sich"] == [], erg
    assert frank._urteil(erg) is None
    assert "die Frist der Brücke" in erg["ausgabe"], erg["ausgabe"][-1500:]
