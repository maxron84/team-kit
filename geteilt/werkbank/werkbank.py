#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (die Werkbank des local kit, von beiden Bahnen gerufen)
"""Werkbank: das lokale Modell baut eine Stufe (Skizze H, Welle S5a).

Uebernommen aus `Feld H` (Stand 5a1631c), Verbgruppe (a): der Bau samt
Modellzugang (Welle S5a), (b): die Pruefrollen Harry, Marv, Frank und Axel
(Welle S5b), und (c): der Architekt mit plan, aushaertung und abschluss
(Welle S5c). Die Werkzeuge rund ums Modell folgen mit S5d. Gerufen wird die Werkbank vom Kit
ueber die Naht (`TEAM_PROGRAMM_BAU`, `programmstufe.py fahren`) oder von Hand
aus der Wurzel des Projekts.
"""

import argparse
import os
import sys
from pathlib import Path

import abschluss
import aushaertung
import axel
import bau
import frank
import lmrest
import lmsteuerung
import openrouter
import planer
import sweep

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
  frank [HM-<n>]                Frank lokal: behebt den Fund HM-<n> oder jeden mit Status
                                "an Frank uebergeben" aus dem Beutebuch; das lokale Modell
                                schreibt den Reproducer-Test und den Fix (ueber bau), das Programm
                                committet und traegt CHANGELOG und Status ein; aus der Wurzel aufrufen
                                Ohne Nummer geht es nach einem Fund, der nicht gelingt, mit dem
                                naechsten weiter; am Ende nennt die Zeile "offen:" alle offenen
                                Mit Status "Fix-Plan liegt vor" steht Axels Akte im Plan unter lesen
                                Exit 3: Fund, Beutebuch, CHANGELOG oder Baum nicht in Ordnung
                                Exit 4: LM Studio nicht erreichbar
                                Exit 6: nicht behoben; Status "an Axel uebergeben", nach einem
                                Fix-Plan "an Mensch eskaliert"; Bericht im Notizordner
                                Ist der Test eines vorhandenen Auftrags ohne Aenderung gruen, ebenso
                                Exit 6 und an Axel (ein Doppel oder ein Test, der nichts prueft)
                                Exit 7: wie Exit 6, die Antwort passte auch in Teilen nicht
  harry [--plan <plan>] [--von <commit>]
                                Harry lokal: je naht im fokus-Zaun des Plans (Vorgabe .ralph-plan)
                                ein Auftrag mit den geaenderten Dateien im Produktivcode seit <commit>
                                (Vorgabe .harry-state; weitergesetzt wird er vom Kit, nicht hier); ein
                                Fund zaehlt nur mit einem Test, der heute an einer Pruefung scheitert:
                                Block im Beutebuch und Auftrag fuer Frank unter <Plan-Ordner>/frank/;
                                sonst eine Notiz im Notizordner; aus der Wurzel aufrufen
  marv [--plan <plan>] [--von <commit>]
                                Marv lokal: wie harry, dazu die marv-Zeilen des Fokus; Stand aus
                                .marv-state
                                Exit 3: Plan, Fokus, Stand, Baum oder Werkzeug nicht in Ordnung
                                Exit 4: LM Studio nicht erreichbar
                                Exit 7: ein Punkt blieb auch in Teilen ohne Antwort (an den Menschen)
  axel [HM-<n>]                 Axel lokal: ermittelt beim Fund HM-<n> oder jedem mit Status
                                "an Axel uebergeben", warum Frank scheiterte: Akte AX-<n> unter den
                                Ermittlungsakten; nennt sie einen Test als Ursache, schreibt Axel ihn
                                neu (Abnahmetest rot ohne Fix, Bestandstest gruen) und er muss mit
                                einem Versuch von Frank gruen sein; Status "Fix-Plan liegt vor", bei
                                Ursache im Fund "an Mensch eskaliert"; aus der Wurzel aufrufen
                                Ursache Test ohne neuen Test (zwei Runden): "an Mensch eskaliert"
                                Ist der Test der Reproducer eines erledigten oder ueberholten Funds,
                                schreibt Axel ihn nie neu: "an Mensch eskaliert"
                                Ist Franks Test ohne Aenderung gruen, fragt Axel nach Doppel, Test oder
                                Fund; bei einem Doppel Status "ueberholt (Doppel von HM-<n>, AX-<n>)"
                                Exit 3: Fund, Status, Baum oder Werkzeug nicht in Ordnung
                                Exit 4: LM Studio nicht erreichbar
                                Exit 6: keine Akte, der Status bleibt; Antwort im Notizordner
                                Exit 7: auch in Teilen ohne Antwort; an den Menschen, der Status bleibt
  plan <auftrag>                Architekt im Loop: das Modell schreibt aus dem Auftrag
                                <Plan-Ordner>/team-kaskade-<N>-<name>/auftrag.md den Plan daneben,
                                Schritt fuer Schritt (Schnitt der Stufen, Vorlage je Stufe, Fokus),
                                danach je Stufe den Abnahmetest; aus der Wurzel des Projekts
                                aufrufen, danach architekt aushaertung <plan>
                                Exit 3: Auftrag falsch oder Anfrage zu gross
                                Exit 4: LM Studio nicht erreichbar oder Sperre belegt
                                Exit 6: eine Antwort nach drei Versuchen nicht in Form, oder auch
                                nach zwei Runden rot
  aushaertung <plan> [--lokal] [--entfernt]
                                Plan einer Kaskade pruefen und die Scharfschalt-Sequenz des Kits
                                schreiben (<planstamm>/sequenz.md); mit --lokal schreibt das
                                Modell fehlende Abnahmetests, ohne Schalter oder mit --entfernt nicht
                                Exit 3: Plan, Test, Schnitt oder Fokus nicht in Ordnung
                                Exit 4: LM Studio nicht erreichbar
                                Exit 6: Abnahmetest nicht in Form
                                Exit 7: offen (Abnahmetests fehlen, mit --entfernt)
                                Exit 130: abgebrochen (Strg+C)
  abschluss <plan> [--ziel <datei>] [--lokal] [--entfernt]
                                Abschluss-Doc einer Kaskade neben dem Plan; mit --lokal schreibt das
                                Modell den Abschnitt "Fuer Menschen", ohne Schalter oder mit
                                --entfernt der Architekt in der Sitzung
                                Exit 3: Eingabe abgelehnt oder Doc schon vorhanden
                                Exit 4: LM Studio oder OpenRouter nicht erreichbar
                                Exit 6: Text nicht in Form
                                Exit 7: Fragen offen
                                Exit 130: abgebrochen (Strg+C)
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
  TEAM_WEITERER_CODE  weiterer Code ausserhalb des Produktivcodes (leer)
  TEAM_BEUTEBUCH      das Beutebuch (<Plan-Ordner>/beutebuch.md)
  TEAM_ERMITTLUNGSAKTEN  Axels Akten (<Plan-Ordner>/ermittlungsakten)
  TEAM_CHANGELOG      Franks Eintrag unter ### Fixes in [Unreleased] (CHANGELOG.md)
  TEAM_FIX_PRAEFIX    der Anfang von Franks Fix-Commit (fix(uat))

Umgebungsvariablen (Vorgabe in Klammern):
  WERKBANK_URL      Basis der OpenAI-kompatiblen Schnittstelle (http://127.0.0.1:1234)
  WERKBANK_LMS      Kommandozeile von LM Studio (lms aus dem PATH, sonst ~/.lmstudio/bin/lms)
  WERKBANK_MODELL   Modell fuer bau, fest in jedem Versuch, ohne Wechsel (leer: nach Groesse)
  WERKBANK_RAW      Eingang, nur lesen (raw)
  WERKBANK_NOTIZEN  Notizen und Protokoll (notizen)
  WERKBANK_SPERRE   Sperrdatei, ein LM-Studio-Server pro Maschine (<Temp-Ordner>/werkbank-lmstudio.lock)
                    daneben die Zustandsdatei mit .json: welche Modelle die Werkbank geladen hat
  OPENROUTER_API_KEY  Schluessel fuer OpenRouter, nur fuer bau --entfernt und openrouter (keiner)
  WERKBANK_OPENROUTER  gesetzt (nicht 0): bau, harry, marv, frank, axel, plan, aushaertung und
                      abschluss fragen OpenRouter statt LM Studio (Modell aus [openrouter],
                      Fehler bei OpenRouter mit Grund als Exit 3 oder 4); entladen ohne LM Studio
                      meldet nichts statt Exit 4 (leer)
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
    fr = verben.add_parser("frank", add_help=False, help="Funde lokal beheben")
    fr.add_argument("hm", nargs="?")
    ax = verben.add_parser("axel", add_help=False, help="Axel lokal: ermitteln, warum Frank scheiterte")
    ax.add_argument("hm", nargs="?")
    for rolle in ("harry", "marv"):
        sw = verben.add_parser(rolle, add_help=False, help=f"{rolle.capitalize()} lokal: Sweep je Fokus-Punkt")
        sw.add_argument("--plan")
        sw.add_argument("--von")
    pl = verben.add_parser("plan", add_help=False, help="Architekt im Loop: Plan aus einem Auftrag")
    pl.add_argument("auftrag")
    h = verben.add_parser("aushaertung", add_help=False, help="Plan einer Kaskade pruefen, Sequenz des Kits")
    h.add_argument("plan")
    h_gruppe = h.add_mutually_exclusive_group()
    h_gruppe.add_argument("--lokal", action="store_true")
    h_gruppe.add_argument("--entfernt", action="store_true")
    a = verben.add_parser("abschluss", add_help=False, help="Abschluss-Doc einer Kaskade")
    a.add_argument("plan")
    a.add_argument("--ziel")
    a_gruppe = a.add_mutually_exclusive_group()
    a_gruppe.add_argument("--lokal", action="store_true")
    a_gruppe.add_argument("--entfernt", action="store_true")
    verben.add_parser("openrouter", add_help=False, help="OpenRouter pruefen")
    verben.add_parser("entladen", add_help=False, help="Modelle der Werkbank entladen, verdraengte zurueckladen")
    return parser


def _frank(hm):
    """Frank lokal: einen Fund oder alle mit Status an Frank übergeben aus dem Beutebuch beheben."""
    try:
        code, meldung = frank.frank(Path(os.getcwd()), hm)
    except frank.FrankFalsch as fehler:
        print(f"{PROGRAMM}: frank: {fehler}", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as fehler:
        print(f"{PROGRAMM}: frank: LM Studio: {fehler}", file=sys.stderr)
        return EXIT_LMSTUDIO
    except (OSError, bau.bausteine.BausteinFehler) as fehler:
        print(f"{PROGRAMM}: frank: {fehler}", file=sys.stderr)
        return EXIT_PROGRAMMFEHLER
    except KeyboardInterrupt:
        return EXIT_ABGEBROCHEN
    print(meldung, file=sys.stdout if code == EXIT_OK else sys.stderr)
    return code


def _sweep(rolle, plan, von):
    """Harry oder Marv lokal (K23): je naht im fokus-Zaun des Plans ein Auftrag; ein Fund nur mit rotem Test."""
    try:
        code, meldung = sweep.sweep(Path(os.getcwd()), rolle, plan, von)
    except sweep.SweepFalsch as fehler:
        print(f"{PROGRAMM}: {rolle}: {fehler}", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as fehler:
        print(f"{PROGRAMM}: {rolle}: LM Studio: {fehler}", file=sys.stderr)
        return EXIT_LMSTUDIO
    except (OSError, bau.bausteine.BausteinFehler) as fehler:
        print(f"{PROGRAMM}: {rolle}: {fehler}", file=sys.stderr)
        return EXIT_PROGRAMMFEHLER
    except KeyboardInterrupt:
        return EXIT_ABGEBROCHEN
    print(meldung, file=sys.stdout if code == EXIT_OK else sys.stderr)
    return code


def _axel(hm):
    """Axel lokal (K24): ermittelt beim Fund HM-<n> oder jedem mit Status an Axel übergeben, warum Frank scheiterte.
    Im Kit ohne die Pruefung von werkbank.toml [wege] davor: Den Weg gibt das Kit (Welle S5)."""
    try:
        code, meldung = axel.axel(Path(os.getcwd()), hm)
    except (axel.AxelFalsch, frank.FrankFalsch) as fehler:
        print(f"{PROGRAMM}: axel: {fehler}", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as fehler:
        print(f"{PROGRAMM}: axel: LM Studio: {fehler}", file=sys.stderr)
        return EXIT_LMSTUDIO
    except (OSError, bau.bausteine.BausteinFehler) as fehler:
        print(f"{PROGRAMM}: axel: {fehler}", file=sys.stderr)
        return EXIT_PROGRAMMFEHLER
    except KeyboardInterrupt:
        return EXIT_ABGEBROCHEN
    print(meldung, file=sys.stdout if code == EXIT_OK else sys.stderr)
    return code


def _plan(auftrag):
    """Architekt im Loop (K31): das Modell schreibt aus dem Auftrag den Plan daneben, Schritt für Schritt, und je
    Stufe den Abnahmetest; im aktuellen Ordner."""
    try:
        code, meldung = planer.lauf(Path(os.getcwd()), auftrag)
    except planer.PlanFalsch as fehler:
        print(f"{PROGRAMM}: plan: {fehler}", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    except openrouter.OpenRouterFalsch as fehler:
        print(f"{PROGRAMM}: plan: {fehler}", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as fehler:
        print(f"{PROGRAMM}: plan: LM Studio: {fehler}", file=sys.stderr)
        return EXIT_LMSTUDIO
    except openrouter.OpenRouterWeg as fehler:
        print(f"{PROGRAMM}: plan: OpenRouter: {fehler}", file=sys.stderr)
        return EXIT_LMSTUDIO
    except OSError as fehler:
        print(f"{PROGRAMM}: plan: {fehler}", file=sys.stderr)
        return EXIT_PROGRAMMFEHLER
    except KeyboardInterrupt:
        return EXIT_ABGEBROCHEN
    print(meldung, file=sys.stdout if code == EXIT_OK else sys.stderr)
    return code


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
    if args.verb == "plan":
        return _plan(args.auftrag)
    if args.verb == "aushaertung":
        return aushaertung.verb(args.plan, True if args.lokal else False if args.entfernt else None)
    if args.verb == "abschluss":
        return abschluss.verb(args.plan, args.ziel, True if args.lokal else False if args.entfernt else None)
    if args.verb == "frank":
        return _frank(args.hm)
    if args.verb == "axel":
        return _axel(args.hm)
    if args.verb in ("harry", "marv"):
        return _sweep(args.verb, args.plan, args.von)
    if args.verb == "openrouter":
        return _openrouter()
    if args.verb == "entladen":
        return _entladen()
    parser.print_help()
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
