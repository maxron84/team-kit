"""Umsetzer ClassEval: ein Eintrag der JSON-Liste ist eine Aufgabe (Stufe 3)."""
import json
from pathlib import Path

from aufgabe import Aufgabe, DatenFehlen, Datenfehler, lf, lies_text

NAME = "classeval"
KOPF = ("import aufgabe\n"
        'globals().update({k: v for k, v in vars(aufgabe).items() if not k.startswith("__")})\n')
FELDER = ("task_id", "class_name", "skeleton", "solution_code", "test")


def lade(daten):
    datei = Path(daten) / "classeval" / "ClassEval_data.json"
    if not datei.is_file():
        raise DatenFehlen(f"Daten fehlen: {datei}")
    try:
        eintraege = json.loads(lies_text(datei))
    except ValueError as fehler:
        raise Datenfehler(f"{datei}: kein gültiges JSON ({fehler})") from None
    if not isinstance(eintraege, list):
        raise Datenfehler(f"{datei}: keine Liste")
    aufgaben = []
    for nummer, e in enumerate(eintraege, 1):
        if not isinstance(e, dict):
            raise Datenfehler(f"{datei} Eintrag {nummer}: kein JSON-Objekt")
        for feld in FELDER:
            if not isinstance(e.get(feld), str):
                raise Datenfehler(f"{datei} Eintrag {nummer}: Feld {feld!r} fehlt oder ist kein Text")
        importe = e.get("import_statement", [])
        if not isinstance(importe, list) or not all(isinstance(z, str) for z in importe):
            raise Datenfehler(f"{datei} Eintrag {nummer}: Feld 'import_statement' ist keine Liste von Text")
        klasse = e["class_name"]
        abnahme = KOPF + "".join(lf(z) + "\n" for z in importe) + "\n" + lf(e["test"])
        aufgaben.append(Aufgabe(
            benchmark=NAME, name=e["task_id"].lower().replace("_", "-"), art="vorgabe", teil="",
            titel=f"ClassEval: {klasse}",
            text=(f"Implementiere die Klasse {klasse} in src/aufgabe.py nach Gerüst und Docstrings, "
                  "sodass tests/test_aufgabe.py grün wird."),
            dateien={"src/aufgabe.py": lf(e["skeleton"])}, aendern=["src/aufgabe.py"], lesen=[],
            abnahme={"tests/test_aufgabe.py": abnahme}, muster={"src/aufgabe.py": lf(e["solution_code"])}))
    return aufgaben
