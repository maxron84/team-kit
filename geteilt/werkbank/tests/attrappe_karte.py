"""Attrappe der `lms`-Kommandozeile mit einer Karte, auf die nicht alles passt (Welle S96, Kit-BL-694).

Zustand in $ATTRAPPE_KARTE (JSON): heim (der Ordner von LM Studio, `ls` nennt seine Einträge), hoechstens (so viele
Plätze gehen je Eintrag auf die Karte, sonst endet `load` mit 1), fenster_bis (größer geht keines), melden (Eintrag -> Fenster, das `ps` nennt statt des
verlangten), geladen und aufrufe. Ein Eintrag mit `vision: true` nimmt mehr Platz: Er geht nur mit einem.
"""

import json
import os
import re
import sys
from pathlib import Path

ZUSTAND = Path(os.environ["ATTRAPPE_KARTE"])


def eintrag(z, name):
    datei = Path(z["heim"]) / "hub" / "models" / Path(*name.split("/")) / "model.yaml"
    return datei.read_text(encoding="utf-8") if datei.is_file() else None


def hinter(argv, wort, sonst=None):
    return argv[argv.index(wort) + 1] if wort in argv else sonst


def laden(z, argv):
    was = argv[1]
    text = eintrag(z, was)
    if text is None and was not in z.get("fremde", []):
        return f"Model not found: {was}"
    text = text or ""
    plaetze = int(hinter(argv, "--parallel", 1))
    bild = re.search(r"vision:\s*true", text) is not None
    fenster = int(hinter(argv, "-c") or re.search(r"contextLength\s*\n\s*value:\s*(\d+)", text).group(1))
    if (z.get("voll") or z["geladen"] or fenster > z.get("fenster_bis", fenster)
            or plaetze > (1 if bild else z.get("hoechstens", {}).get(was, 3))):
        return "Error loading model. (Exit code: 134)"
    z["geladen"].append({"identifier": hinter(argv, "--identifier", was), "modelKey": was, "displayName": was,
                         "vision": bild, "parallel": plaetze, "contextLength": z.get("melden", {}).get(was, fenster)})
    return ""


def main(argv):
    z = json.loads(ZUSTAND.read_text(encoding="utf-8"))
    z.setdefault("geladen", [])
    z.setdefault("aufrufe", []).append(argv)
    fehler = ""
    if argv[:2] == ["server", "status"]:
        print("The server is running on port 1234.")
    elif argv[:2] == ["ps", "--json"]:
        print(json.dumps(z["geladen"]))
    elif argv[:2] == ["ls", "--json"]:
        hub = Path(z["heim"]) / "hub" / "models"
        print(json.dumps([{"modelKey": d.parent.relative_to(hub).as_posix(), "maxContextLength": 262144}
                          for d in sorted(hub.rglob("model.yaml"))]))
    elif argv[:1] == ["load"]:
        fehler = laden(z, argv)
    elif argv[:1] == ["unload"]:
        z["geladen"] = [e for e in z["geladen"] if e["identifier"] != argv[1]]
    else:
        fehler = "unbekannter Aufruf"
    ZUSTAND.write_text(json.dumps(z), encoding="utf-8")
    sys.stderr.write(fehler)
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
