#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (die Werkbank des local kit, von beiden Bahnen gerufen)
"""Werkbank: das lokale Modell baut eine Stufe (Skizze H, Welle S5a).

Uebernommen aus `Feld H` (Stand 5a1631c), Verbgruppe (a): der Bau samt
Modellzugang. Die Verben der Pruefrollen, des Architekten und die Werkzeuge
rund ums Modell folgen mit S5b bis S5d. Gerufen wird die Werkbank vom Kit
ueber die Naht (`TEAM_PROGRAMM_BAU`, `programmstufe.py fahren`) oder von Hand
aus der Wurzel des Projekts.
"""

import argparse
import os
import sys
from pathlib import Path

import bau
import lmsteuerung
import openrouter

PROGRAMM = "werkbank"

EXIT_OK = 0
EXIT_PROGRAMMFEHLER = 1
EXIT_AUFRUF = 2
EXIT_EINGABE_ABGELEHNT = 3
EXIT_LMSTUDIO = 4
EXIT_ANTWORT_UNBRAUCHBAR = 5
EXIT_UEBERGABE = bau.EXIT_UEBERGABE
EXIT_ABGEBROCHEN = 130


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        sys.stderr.write(f"{PROGRAMM}: {message}\n")
        sys.exit(EXIT_AUFRUF)


HILFE_ENDE = """Verben:
  bau <plan> <stufe>            Stufe <stufe> des Plans vom lokalen Modell bauen lassen
  bau <plan> <stufe> --trocken  nur Schaetzung und Auftrag zeigen, nichts senden, nichts aendern
                                Ziel ist das Git-Repo des aktuellen Ordners (aus dessen Wurzel
                                aufrufen, <plan> relativ dazu); ein Commit je gebauter Stufe.
                                Exit 6: nicht gruen nach allen Versuchen oder Commit abgelehnt;
                                Baum und Index sind dann wie vorher (Uebergabe an den Menschen).
                                Exit 7: Antwort auch in Teilen leer oder abgeschnitten (ein Teil je
                                Zeile funktion: im bauauftrag); Baum und Index wie bei Exit 6
  bau <plan> <stufe> --entfernt nur auf Zuruf: dieselbe Stufe ueber OpenRouter bauen, Modell aus
                                werkbank.toml (Tabelle [openrouter], Vorgabe qwen/qwen3.8-27b)
                                Exit 3: OPENROUTER_API_KEY fehlt, ohne Limit, zu wenig Rest oder Modell unbekannt
                                Exit 4: OpenRouter nicht erreichbar
  openrouter                    OpenRouter pruefen: Schluessel, Limit, Rest und Modell; nennt die
                                Einstellungen fuer Cline. Zeigt den Schluessel nie.
                                Exit 3: Schluessel fehlt, ohne Limit, zu wenig Rest, Modell unbekannt
                                Exit 4: OpenRouter nicht erreichbar
  entladen                      Schlussbefehl jeder Sequenz: entlaedt jedes Modell, das die
                                Werkbank geladen hat, und laedt eines zurueck, das ihm weichen musste.
                                Sonst bleibt das Modell nach jedem Aufruf geladen; nach 15 Minuten ohne
                                Anfrage entlaedt LM Studio es selbst, bei Strg+C die Werkbank sofort
                                Exit 4: LM Studio nicht erreichbar oder Sperre belegt

Den Weg gibt das Kit (Skizze H, Welle S3): lokal, oder ueber OpenRouter mit --entfernt
bzw. dem Schalter WERKBANK_OPENROUTER. werkbank.toml im Projektordner traegt keinen Weg,
nur Modell und Stack ([openrouter] modell, [techstack] stack).

Die Ordner des Projekts kommen aus der Konfiguration des Kits (Vorgabe in Klammern):
  TEAM_PRODUKTIVCODE  Produktivcode (src)
  TEAM_TEST_ORDNER    Tests, auch die Ziele der Abnahmetests (tests)
  TEAM_PLAN_ORDNER    Plaene und Abnahmequellen, nie Ziel eines Bauauftrags (plans)

Umgebungsvariablen (Vorgabe in Klammern):
  WERKBANK_URL      Basis der OpenAI-kompatiblen Schnittstelle (http://127.0.0.1:1234)
  WERKBANK_LMS      Kommandozeile von LM Studio (lms aus dem PATH, sonst ~/.lmstudio/bin/lms)
  WERKBANK_MODELL   Modell fuer bau, fest in jedem Versuch, ohne Wechsel (leer: nach Groesse)
  WERKBANK_RAW      Eingang, nur lesen (raw)
  WERKBANK_NOTIZEN  Notizen und Protokoll (notizen)
  WERKBANK_SPERRE   Sperrdatei, ein LM-Studio-Server pro Maschine (<Temp-Ordner>/werkbank-lmstudio.lock)
                    daneben die Zustandsdatei mit .json: welche Modelle die Werkbank geladen hat
  OPENROUTER_API_KEY  Schluessel fuer OpenRouter, nur fuer bau --entfernt und openrouter (keiner)
  WERKBANK_OPENROUTER  gesetzt (nicht 0): bau fragt OpenRouter statt LM Studio (Modell aus
                      [openrouter], Fehler bei OpenRouter mit Grund als Exit 3 oder 4); entladen
                      ohne LM Studio meldet nichts statt Exit 4 (leer)
"""


def _parser():
    parser = _Parser(
        prog=PROGRAMM,
        description="Werkbank des local kit: das lokale Modell baut eine Stufe.",
        epilog=HILFE_ENDE,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        add_help=False,
    )
    parser.add_argument(
        "--hilfe", "-h", action="help", help="diese Hilfe zeigen"
    )
    verben = parser.add_subparsers(dest="verb", metavar="verb")
    b = verben.add_parser("bau", add_help=False, help="Stufe eines Plans bauen")
    b.add_argument("plan")
    b.add_argument("stufe", type=int)
    b.add_argument("--trocken", action="store_true")
    b.add_argument("--entfernt", action="store_true")
    verben.add_parser("openrouter", add_help=False, help="OpenRouter pruefen")
    verben.add_parser("entladen", add_help=False, help="Modelle der Werkbank entladen, verdraengte zurueckladen")
    return parser


def _openrouter():
    """Prüft Schlüssel, Limit, Rest und Modell und nennt die Einstellungen für Cline; zeigt den Schlüssel nie."""
    try:
        modell_id = openrouter.einstellung(Path(os.getcwd()))
        schluessel = openrouter.schluessel()
        limit, rest, verbrauch = openrouter.konto(schluessel)
        openrouter.modell_da(modell_id, schluessel)
    except openrouter.OpenRouterFalsch as fehler:
        print(f"{PROGRAMM}: openrouter: {fehler}", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    except openrouter.OpenRouterWeg as fehler:
        print(f"{PROGRAMM}: openrouter: {fehler}", file=sys.stderr)
        return EXIT_LMSTUDIO
    print(f"OpenRouter bereit: Modell {modell_id}, Rest {rest:.2f} von {limit:.2f} USD, "
          f"verbraucht {verbrauch:.4f} USD")
    print("Datenschutz je Anfrage: nur Anbieter ohne Speichern und Training (data_collection deny, zdr)")
    print(f"Cline: API Provider OpenRouter, Model ID {modell_id}, derselbe Schluessel;")
    print("  im OpenRouter-Konto unter Privacy nur Anbieter ohne Speichern und Training erlauben")
    return EXIT_OK


def _entladen():
    """Schlussbefehl: Modelle der Werkbank entladen, verdraengte Modelle zurueckladen."""
    try:
        weg, zurueck = lmsteuerung.schluss()
    except lmsteuerung.LmStudioFehler as fehler:
        if openrouter.an():  # über OpenRouter lädt die Werkbank nichts, ohne LM Studio kein Fehler
            print(f"entladen: nichts (WERKBANK_OPENROUTER, LM Studio nicht da: {fehler})")
            return EXIT_OK
        print(f"{PROGRAMM}: entladen: LM Studio: {fehler}", file=sys.stderr)
        return EXIT_LMSTUDIO
    except KeyboardInterrupt:
        return EXIT_ABGEBROCHEN
    print(f"entladen: {', '.join(weg) or 'nichts'}; zurueck: {', '.join(zurueck) or 'nichts'}")
    return EXIT_OK


def main(argv=None):
    for strom in (sys.stdout, sys.stderr):
        strom.reconfigure(errors="replace")
    parser = _parser()
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    if args.verb == "bau":
        return bau.baue_stufe(args.plan, args.stufe, args.trocken, entfernt=args.entfernt)
    if args.verb == "openrouter":
        return _openrouter()
    if args.verb == "entladen":
        return _entladen()
    parser.print_help()
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
