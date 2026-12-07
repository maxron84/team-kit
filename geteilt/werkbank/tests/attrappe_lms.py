"""Attrappe der `lms`-Kommandozeile.

Zustand in einer JSON-Datei ($ATTRAPPE_LMS_ZUSTAND, sonst attrappe_lms.json neben dieser Datei);
jeder Aufruf wird in der Liste "aufrufe" mitgeschrieben.

    server status|start|stop    ps --json    load <schluessel> --yes    unload <schluessel>
"""

import json
import os
import re
import sys
from pathlib import Path

ZUSTAND = Path(os.environ.get("ATTRAPPE_LMS_ZUSTAND")
               or Path(__file__).resolve().parent / "attrappe_lms.json")


def lies():
    if ZUSTAND.exists():
        return json.loads(ZUSTAND.read_text(encoding="utf-8"))
    return {"server": False, "geladen": [], "aufrufe": []}


def schreibe(zustand):
    ZUSTAND.write_text(json.dumps(zustand), encoding="utf-8")


def fenster(zustand, schluessel):
    """Feld `fenster` (Schluessel -> Zahl), sonst das Fenster aus dem Namen wie bei den festen
    Eintraegen (`-44k-turbo` 45056, `-72k` 73728), sonst 32768."""
    eigene = zustand.get("fenster") or {}
    if schluessel in eigene:
        return eigene[schluessel]
    m = re.search(r"-(\d+)k(-turbo)?$", schluessel)
    return int(m.group(1)) * 1024 if m else 32768


def main(argv):
    z = lies()
    z["aufrufe"].append(argv)
    code = 0
    if argv[:2] == ["server", "status"]:
        print("The server is running on port 1234." if z["server"] else "The server is not running.")
    elif argv[:2] == ["server", "start"]:
        z["server"] = True
    elif argv[:2] == ["server", "stop"]:
        z["server"] = False
    elif argv[:2] == ["ps", "--json"]:
        print(json.dumps([{"identifier": k, "modelKey": k, "contextLength": fenster(z, k)}
                          for k in z["geladen"]]))
    elif argv[:1] == ["load"] and len(argv) >= 2:
        if argv[1] not in z["geladen"]:
            z["geladen"].append(argv[1])
    elif argv[:1] == ["unload"] and len(argv) >= 2:
        if argv[1] in z["geladen"]:
            z["geladen"].remove(argv[1])
    else:
        sys.stderr.write("unbekannter Aufruf\n")
        code = 1
    schreibe(z)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
