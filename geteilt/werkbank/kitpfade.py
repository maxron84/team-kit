"""Die Ordner des Projekts aus der Konfiguration des Kits (Skizze H, Welle S5a).

In `Feld H` standen sie fest im Code: src/, tests/, plans/, dazu messstand/
als weiterer Produktivcode. Im Kit kommen sie aus team.config — der Einstieg
reicht sie der Werkbank in die Umgebung:

  TEAM_PRODUKTIVCODE   der Produktivcode (src)
  TEAM_TEST_ORDNER     die Tests, auch die Ziele der Abnahmetests (tests)
  TEAM_PLAN_ORDNER     Plaene und Abnahmequellen, nie Ziel eines Bauauftrags (plans)
  TEAM_WEITERER_CODE   weiterer Code ausserhalb des Produktivcodes, durch Leerzeichen
                       getrennt, Ordner und einzelne Dateien (leer)

Ohne Wert gilt die Vorgabe des Kits. Geliefert wird je Ordner ein relativer
Pfad mit `/`, ohne `./` davor und ohne `/` dahinter.
"""
import os

VORGABE = {"TEAM_PRODUKTIVCODE": "src", "TEAM_TEST_ORDNER": "tests", "TEAM_PLAN_ORDNER": "plans"}


def _norm(wert):
    wert = (wert or "").strip().replace("\\", "/")
    while wert.startswith("./"):
        wert = wert[2:]
    return wert.rstrip("/")


def _ordner(name):
    return _norm(os.environ.get(name)) or VORGABE[name]


def produktivcode():
    return _ordner("TEAM_PRODUKTIVCODE")


def testordner():
    return _ordner("TEAM_TEST_ORDNER")


def planordner():
    return _ordner("TEAM_PLAN_ORDNER")


def weiterer_code():
    """Die Eintraege aus TEAM_WEITERER_CODE, normalisiert; leer ohne Wert."""
    return [w for w in (_norm(t) for t in (os.environ.get("TEAM_WEITERER_CODE") or "").split()) if w]


def unter(pfad, ordner):
    """Liegt der relative Pfad (mit `/`) unter dem Ordner? Gross- und Kleinschreibung wie unter Windows egal."""
    teile, oben = _norm(pfad).casefold().split("/"), ordner.casefold().split("/")
    return len(teile) > len(oben) and teile[:len(oben)] == oben
