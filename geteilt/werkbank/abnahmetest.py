import ast
import importlib.util
import os
import posixpath
import re
import sys
import time
from pathlib import Path

import bashteile
import bauauftrag
import brueckennamen
import dienstfelder
import lmsteuerung
import lmrest
import openrouter
import kitpfade
import protokoll
import pwshteile
import selbstpruefung
import wege
import wissen

AUFTRAG_TEST = """Du schreibst den Abnahmetest für einen Bauschritt in einem Python-Projekt. Unten stehen die Aufgabe, die Dateien, wie sie vor dem Bau sind, und der Name der Testdatei. Der Test soll jetzt fehlschlagen und grün werden, sobald die Aufgabe erfüllt ist.

Regeln:
- Antworte nur mit dem Inhalt der Testdatei, ohne Text davor oder danach.
- pytest: Jede Testfunktion heißt test_… und prüft mit assert oder pytest.raises.
- Prüfe, was die Aufgabe zusagt: Namen, Werte, Texte und Fehlerfälle, die dort stehen. Erfinde nichts dazu.
- Kein skip, kein xfail. Dateien schreibst du nur unter tmp_path.
- Die Module unter src/ werden direkt importiert, etwa import rechner für src/rechner.py. Eine Fixture, die der Test braucht, schreibt er selbst; aus einer conftest.py nimmt er nur, was unter DATEIEN steht."""
# der letzte Satz der Regeln; die anderen Sprachen setzen dort ihren eigenen
MODULE_SATZ = AUFTRAG_TEST.rsplit("\n", 1)[-1]

# Welle S8b1 (BL-385): in einem Bash-Projekt bleibt der Test pytest und ruft die Skripte als Prozess auf.
AUFTRAG_TEST_BASH = (AUFTRAG_TEST.replace("in einem Python-Projekt", "in einem Bash-Projekt")
                     .replace("prüft mit assert oder pytest.raises.\n- Prüfe, was die Aufgabe zusagt: Namen, Werte, "
                              "Texte und Fehlerfälle",
                              "prüft mit assert oder pytest.raises.\n- Prüfe, was die Aufgabe zusagt: Ausgaben, "
                              "Exit-Codes, Texte und Fehlerfälle")
                     .replace(MODULE_SATZ,
                              "- WURZEL = Path(__file__).resolve().parents[1]. Eine Funktion prüft der Test, indem er "
                              "das Skript lädt und sie ruft: subprocess.run([\"bash\", \"-c\", 'source \"$1\" && "
                              "shift && <funktion> \"$@\"', \"_\", str(WURZEL / \"src\" / \"<name>.sh\"), "
                              "<Argumente>], capture_output=True, text=True, env=env); der Startblock läuft dabei "
                              "nicht. Den ganzen Ablauf prüft er als "
                              "Prozess: subprocess.run([\"bash\", str(WURZEL / \"src\" / \"<name>.sh\"), ...], "
                              "capture_output=True, text=True, env=env). Das tut er nur, wenn der Code der Aufgabe "
                              "einen Startblock anlegt oder ändert (den Code im Wächter "
                              f"{bashteile.WAECHTER} … fi); sonst prüft er nur die Funktionen der Stufe, denn eine "
                              "spätere Stufe verdrahtet den Ablauf (Welle S12a). Sagt der Abschnitt DER STARTBLOCK, "
                              "dass eine spätere Stufe ihn ändert, ist er bis dahin ein Platzhalter, und der Test "
                              "prüft nur die Funktionen (Welle S13a).\n"
                              "- Für jede Quelle, die das Skript liest oder ruft — Dateien wie /etc/os-release, "
                              "Programme wie apt oder sudo —, setzt er eine Attrappe unter tmp_path, über die "
                              "Umgebungsvariablen aus der Aufgabe oder einen Ordner vorn in PATH; ein Test liest nie die "
                              "echte Maschine. Die Namen der Variablen nimmst du aus den Zuweisungen oben im "
                              "Skript, nie aus einem Beispiel. In der Selbstprüfung zeigt die Vorgabe jeder Datei ins "
                              f"Leere (.../{bashteile.LEERE}/...), und eine Variable, die kein Skript liest, macht den "
                              "Test rot. Eine Fixture, die er braucht, schreibt er selbst."))


# Welle S75a (Kit-BL-395): in einem JavaScript-Projekt bleibt der Test pytest; er ruft den Code über die Brücke. Seit
# Welle S75c gelten dieselben Regeln für den Reproducer-Test (frank.TESTSCHREIBER_JS).
REGELN_BRUECKE = ("- Der Code ist JavaScript unter src/, in Ordnern: die Logik in src/logik/, was speichert oder lädt "
                  "in src/daten/, was am DOM ist in src/oberflaeche/, der Stil in src/stil/ (Kit-BL-587); jeder Pfad "
                  "im Test ist der, unter dem die Datei liegt. Der Test ruft eine exportierte Funktion über die Brücke zu Node: from jsbruecke import "
                  "JsFehler, rufe; rufe(\"src/logik/<name>.js\", \"<funktion>\", <argumente>) "
                  "liefert ihr Ergebnis als Python-Wert (Listen, dicts, Zahlen, Texte, True, False, None). Wirft sie, "
                  "kommt JsFehler mit name und nachricht: with pytest.raises(JsFehler, match=\"RangeError\").\n"
                  # Welle S77a (Kit-BL-576): NaN und Infinity gehen über die Brücke; im Feld kam der Test nie zum Code
                  "- NaN, Infinity und -Infinity gehen als float(\"nan\"), float(\"inf\") und float(\"-inf\") hin und "
                  "zurück; ein Ergebnis NaN prüft er mit math.isnan, denn NaN == NaN ist falsch. undefined als "
                  "Argument ist UNDEFINIERT aus jsbruecke; als Ergebnis kommt undefined als None.\n"
                  "- Code am DOM prüft er mit im_dom(\"src/oberflaeche/<name>.js\", \"<funktion>\", <argumente>, "
                  "seite=\"src/index.html\", ereignisse=[(\"#spiel .zelle\", \"click\")]): Der body der Seite steht "
                  "da, ohne ihre Module. Argumente am DOM sind DOKUMENT, selektor(\"#brett\") für ein Element der Seite "
                  "und merker(\"klicks\") aus jsbruecke; lauf.aufrufe nennt je Merker die Argumente seiner Aufrufe. Gibt "
                  "es die Seite noch nicht, baut er Elemente mit element(\"div\", id=\"brett\", "
                  "kinder=[element(\"button\", klasse=\"zelle\", z=2, s=3)]).\n"
                  # Welle S105 (Kit-BL-722): Die Wege aus Stellen rechnete das Modell im Kopf nach, bis zu 36 000 Token lang
                  "- Was danach dasteht, fragt er mit einem Selektor: lauf.text(\"#stand\") ist, was der Mensch dort "
                  "liest, auch in einem Feld, lauf.finde(\"#neu\") das Element (mit klasse, daten, attribute, wert, an), "
                  "lauf.alle(\"#liste li\") jedes; lauf.sichtbar(\"#neu\") ist True, wenn der Mensch das Element sieht "
                  "(nicht hidden), lauf.titel, was im Reiter steht, und lauf.laedt nennt den Stil und die Module, die die "
                  "Seite einbindet, etwa [\"stil/style.css\", \"main.js\"]. Nie mit einem Weg wie "
                  "lauf.dom[\"kinder\"][0][\"kinder\"][2].\n"
                  # Welle S128 (Kit-BL-796): Mit lauf.finde(…) is None war der Test rot, und eine Runde ging dafür hin
                  "- Dass etwas nicht auf der Seite steht, prüft er mit lauf.alle(\"#weg\") == []; lauf.finde und "
                  "lauf.text machen den Test dann rot.\n"
                  # Welle S121 (Kit-BL-772): Im Feld fand der Test html und die Skripte nicht; zwei Stufen, 448 Sekunden
                  "- Auch was um den body herum steht, findet er so: lauf.finde(\"html\")[\"daten\"], "
                  "lauf.alle(\"script\"). Fragt der Code matchMedia, sagt der Test in im_dom und im_seite, was gilt: "
                  "dunkel=True ist ein System im dunklen Modus, breite=360 ein Handy, breite=1280 ein PC.\n"
                  "- Die ganze Seite lädt er wie der Browser mit im_seite(\"src/index.html\", ereignisse=[…]): ihren "
                  "body, ihre Module, dann die Ereignisse. Nur so prüft er src/main.js: was der Mensch gleich nach dem "
                  "Laden sieht und was nach einem Handgriff. Steht eine Seite schon da, ihr Modul aber noch nicht, zeigt "
                  "im_seite(\"src/index.html\", module=False), was in ihr steht. Hinter der Seite darf stehen, was in "
                  "der Adresszeile stünde: im_seite(\"src/rezept.html?nr=3\"). fetch(\"daten/x.json\") liest die Datei neben "
                  "der Seite; ins Netz geht kein Test. Was die Seite verließe, druckte, teilte oder abspielte, steht in "
                  "lauf.konsole: \"location: zwei.html\", \"print\", \"play: ton.mp3\". Was auf canvas steht, sieht kein "
                  "Test (Kit-BL-722).\n"
                  # Welle S105 (Kit-BL-715): Ohne diesen Satz schrieb das Modell den Wert ins Attribut des Felds
                  "- Was der Mensch tut, steht in ereignisse: (\"#zahl\", \"input\", \"25\") schreibt in ein Feld, "
                  "wählt den Eintrag einer Auswahl oder kreuzt an (True), (\"#los\", \"click\") schickt auch ein "
                  "Formular ab, (\"body\", \"keydown\", \"ArrowLeft\") drückt eine Taste, und warte(1000) aus "
                  "jsbruecke stellt die Uhr vor; vorher läuft kein setTimeout. rolle(400) aus jsbruecke rollt die Seite "
                  "400 Pixel nach unten, rolle(0) ganz nach oben, und lauf.gerollt ist, wo sie am Ende steht; Höhen hat "
                  "hier nichts, jede Zahl über 0 ist unten (Kit-BL-786). Ein Feld im Baum trägt wert, ein Kreuz an. "
                  "Attribute eines Elements: element(\"input\", id=\"zahl\", attribute={\"type\": \"number\"}), sein "
                  "Text: text=\"Los\". im_dom und im_seite nehmen auch uhr=\"2026-12-28T10:00\", speicher={…} "
                  "(localStorage; danach lauf.speicher) und antworten=[False] (für confirm).\n"
                  # Welle S79 (Kit-BL-588): Im Feld bauten die Tests Spielstände, die das Spiel nie erzeugt; die
                  # Anzeige des Passens stimmte nur dort, im echten Spiel kam sie nie
                  "- Ein Zustand, den der Test von Hand baut, ist einer, den das Programm selbst erzeugen kann. Zeigt "
                  "oder prüft die Funktion einen Zustand, den eine andere Funktion erzeugt (etwa den Stand nach einem "
                  "Zug), stellt mindestens ein Test ihn mit dieser Funktion her: zustand = rufe(\"src/logik/<name>.js\", "
                  "\"<die Funktion>\", …), dann die neue mit zustand (Kit-BL-588).\n"
                  # Welle S81 (Kit-BL-591): Im Feld rechnete der Testschreiber Stellungen auf dem großen Brett im Kopf
                  # nach, 14 000 bis 22 000 Token lang, und hörte mitten im Denken auf; sieben leere Antworten in einer
                  # Kaskade, ein Lauf von plan endete ganz ohne Test
                  "- Rechne keine Stellung und keinen Ablauf im Kopf durch. Nimm die kleinste Eingabe, die den Fall "
                  "zeigt und die die Funktion annimmt (etwa ein kleines Gitter statt eines großen), und lass den Test "
                  "die Vorbedingung mit der Funktion des Programms prüfen, bevor er die neue prüft (etwa assert "
                  "rufe(…, \"<die Funktion>\", …) == []). Stimmt sie nicht, zeigt es der Test (Kit-BL-591).\n"
                  # Welle S82 (Kit-BL-593): Im Feld begann starte immer beim Anfang; der Testschreiber suchte die
                  # Klicks bis zu einem Passen im Kopf, 12 000 bis 25 000 Token lang, drei Antworten blieben leer
                  "- Nimmt die Funktion am DOM den Zustand, mit dem sie beginnt (etwa starte(wurzel, anzeige, dok, "
                  "zustand)), beginnt ein Test, der einen Zustand mitten im Ablauf braucht, genau dort: Er baut ihn "
                  "klein, prüft die Vorbedingung mit der Funktion des Programms und gibt ihn mit, etwa "
                  "im_dom(\"src/oberflaeche/<name>.js\", \"starte\", DOKUMENT, zustand, seite=\"src/index.html\", "
                  "ereignisse=[…]). Den Weg vom Anfang dorthin klickt er nicht nach (Kit-BL-593).\n"
                  # Welle S82 (Kit-BL-599): test_k3_stufe3.py trug die Stellung, die der Test von Stufe 1 brauchte
                  "- Steht unter DATEIEN ein vorhandener Test (nur lesen), hat das Programm seine Zustände schon "
                  "geprüft. Brauchst du einen ähnlichen Zustand, nimm ihn von dort und ändere nur, was die Aufgabe "
                  "ändert, statt einen neuen zu erfinden (Kit-BL-599).\n"
                  "- Einen Stil (.css) liest er als Text aus WURZEL / \"src\" / \"stil\" / \"<name>.css\", mit "
                  "WURZEL = Path(__file__).resolve().parents[1], und prüft, was die Aufgabe zusagt. Node startet er "
                  "nie selbst.")
AUFTRAG_TEST_JS = (AUFTRAG_TEST.replace("in einem Python-Projekt", "in einem JavaScript-Projekt")
                   .replace(MODULE_SATZ, REGELN_BRUECKE))


# Welle S84a (Kit-BL-582): in einem PHP-Projekt bleibt der Test pytest; er ruft den Code über die Brücke zu PHP, lädt
# Seiten über den eingebauten Server von PHP und bekommt je Test eine eigene Datenbank auf einem Server von MariaDB zum
# Wegwerfen. Dieselben Regeln gelten für den Reproducer-Test (frank.TESTSCHREIBER_PHP).
REGELN_PHP = ("- Der Code ist PHP unter src/: Seiten direkt in src/ (src/index.php), Funktionen ohne Ausgabe und ohne "
              "Datenbank in src/logik/, der Zugriff auf die Datenbank in src/daten/, der Stil in src/stil/; jeder Pfad "
              "im Test ist der, unter dem die Datei liegt. Der Test ruft eine Funktion über die Brücke zu PHP: from "
              "phpbruecke import DB, PhpFehler, abfrage, datenbank, rufe, seite; rufe(\"src/logik/<name>.php\", "
              "\"<funktion>\", <argumente>) liefert ihr Ergebnis als Python-Wert (Listen und dicts aus Arrays, Zahlen, "
              "Texte, True, False, None). Wirft sie oder meldet PHP eine Warnung, kommt PhpFehler mit klasse und "
              "meldung: with pytest.raises(PhpFehler, match=\"InvalidArgumentException\").\n"
              "- Mit Datenbank holt sich der Test eine leere, nie die echte: with datenbank() as db: und darin alles, "
              "was sie braucht (datenbank ist keine Fixture, kein Parameter des Tests). Die Tabellen legt er zuerst an: "
              "rufe(\"src/daten/schema.php\", \"schema_anlegen\", DB, db=db). DB steht für die Verbindung (PDO): "
              "rufe(\"src/daten/<name>.php\", \"<funktion>\", DB, <argumente>, db=db). Was in der Datenbank steht, liest "
              "er mit abfrage(db, \"SELECT … WHERE id = ?\", nummer) als Liste von dicts; Daten für den Fall legt er "
              "mit den Funktionen des Programms an oder mit abfrage(db, \"INSERT …\", …).\n"
              "- Ohne db=db hat ein Aufruf keine Datenbank, auch nicht die echte aus einstellungen.ini: Code, der die "
              "Datenbank öffnet, scheitert dann. Einen Fall ohne Datenbank (etwa ohne DB_DSN) prüft darum kein Test "
              "(Kit-BL-611).\n"
              "- Eine Seite lädt er wie der Browser: seite(\"/<name>.php\", get={…}, post={…}, db=db) liefert "
              "status, html (der Text der Seite), kopf und weiter (das Ziel einer Weiterleitung). Ein Formular prüft er "
              "mit post und danach die Seite oder die Datenbank; Text im HTML prüft er mit in, Sonderzeichen wie < "
              "kommen als &lt;.\n"
              "- Ein Zustand, den der Test von Hand baut, ist einer, den das Programm selbst erzeugen kann; Daten in "
              "der Datenbank legt er möglichst mit den Funktionen des Programms an (Kit-BL-588).\n"
              "- Rechne keinen Ablauf im Kopf durch: die kleinste Eingabe, die den Fall zeigt, und die Vorbedingung "
              "mit dem Programm geprüft (Kit-BL-591).\n"
              "- Steht unter DATEIEN ein vorhandener Test (nur lesen), hat das Programm seine Zustände schon "
              "geprüft. Brauchst du einen ähnlichen Zustand, nimm ihn von dort (Kit-BL-599).\n"
              "- Einen Stil (.css) liest er als Text aus WURZEL / \"src\" / \"stil\" / \"<name>.css\", mit "
              "WURZEL = Path(__file__).resolve().parents[1]. php und MariaDB startet er nie selbst; die Brücke tut "
              "es.")
AUFTRAG_TEST_PHP = (AUFTRAG_TEST.replace("in einem Python-Projekt", "in einem PHP-Projekt")
                    .replace(MODULE_SATZ, REGELN_PHP))


# Welle S92 (Kit-BL-396): in einem Flutter-Projekt bleibt der Test pytest; er ruft den Code in Dart über die Brücke zu
# Flutter und bedient die App wie ein Mensch, ohne Handy und ohne Fenster. Dieselben Regeln gelten für den
# Reproducer-Test (frank.TESTSCHREIBER_FLUTTER).
REGELN_FLUTTER = ("- Der Code ist Dart mit Flutter unter src/: Daten und Regeln ohne Flutter in src/logik/, Laden und "
                  "Speichern in src/daten/, Widgets und Seiten in src/oberflaeche/, der Start src/main.dart; jeder "
                  "Pfad im Test ist der, unter dem die Datei liegt. Der Test ruft den Code über die Brücke zu Flutter: "
                  "from flutterbruecke import DartFehler, app, merker, objekt, rufe, zeige. flutter und dart startet "
                  "er nie selbst, und einen Test in Dart schreibt er nicht.\n"
                  "- Eine Funktion, eine Konstante oder eine Methode: rufe(\"src/logik/<name>.dart\", \"<funktion>\", "
                  "<argument 1>, <argument 2>, <name>=<wert>) liefert ihr Ergebnis als Python-Wert; die Argumente "
                  "stehen einzeln da, nicht als eine Liste. Ein Objekt geht als dict hin und "
                  "kommt als dict zurück, mit denselben Schlüsseln wie sein toJson: {\"text\": \"Milch\", "
                  "\"erledigt\": False}; ein enum als sein Name; ein Datum als datetime.date oder datetime.datetime "
                  "hin und als Text zurück, der mit \"2026-12-27\" beginnt. Eine Methode nennt er mit ihrer Klasse, "
                  "das Objekt ist das erste Argument: rufe(…, \"<Klasse>.<methode>\", {…}). Wirft der Code, kommt "
                  "DartFehler mit klasse und meldung: with pytest.raises(DartFehler, match=\"ArgumentError\").\n"
                  "- Ändert eine Klasse in src/logik/ sich selbst (ihre Methoden geben nichts zurück), hält er ihr "
                  "Objekt fest: liste = objekt(\"src/logik/<name>.dart\", \"<Klasse>\", <argumente>), dann "
                  "liste.<methode>(<argumente>) und assert liste.<feld> == [{…}].\n"
                  "- Ein Widget prüft er allein: with zeige(\"src/oberflaeche/<name>.dart\", \"<Widget>\", "
                  "<parameter>=<wert>, <rückruf>=merker(\"loeschen\")) as a: und darin a.zeigt(\"Milch\"), "
                  "a.druecke(\"Löschen\", bei=\"Milch\"), a.aufrufe[\"loeschen\"] == [[0]] (je Aufruf die Liste seiner "
                  "Argumente, ohne Aufruf []). Jeden Parameter, der required ist, gibt er mit.\n"
                  "- Die ganze App bedient er mit with app() as a:, aber nur, wenn es src/main.dart gibt (das sagt der "
                  "Abschnitt DIE APP); sonst zeigt er die Seite mit zeige(…). a.tippe(\"Neue Aufgabe\", "
                  "\"Milch\") schreibt in das Feld mit dieser Beschriftung, a.druecke(\"Hinzufügen\") drückt den Knopf "
                  "mit diesem Text oder Tooltip (mal=2: zweimal, so schnell wie ein Mensch doppelt tippt, in "
                  "app(langsam=True), während das Gerät noch speichert; sonst ist die App nach jedem Aufruf fertig, "
                  "ein Dialog also zu), "
                  "a.schalte(\"Milch\") drückt auf den Haken oder Schalter in dieser "
                  "Zeile (das Kästchen selbst trägt keinen Text), a.haken(\"Milch\") sagt, ob er gesetzt ist, "
                  "a.zeigt(\"Milch\") sagt, ob genau dieser Text zu sehen ist, a.texte() nennt alle Texte, "
                  "a.stil(\"Milch\")[\"durchgestrichen\"], a.feld(\"Neue Aufgabe\") den Text im Feld, "
                  "a.fehler(\"Neue Aufgabe\") die Meldung unter diesem Feld (ohne None), a.bestaetige() drückt die "
                  "Taste Fertig, a.aktiv(\"Speichern\") sagt, ob man es drücken kann, a.wische(\"links\", \"Milch\"), "
                  "a.ziehe(\"Milch\", auf=\"Brot\") sortiert um, a.zurueck(), a.neustart(), a.kopiert() liefert den "
                  "Text, den die App zuletzt in die Zwischenablage legte. Einen Tag im Kalender "
                  "wählt er so: erst den Knopf drücken, der ihn öffnet, dann a.waehle_tag(date(2027, 1, 7)); das "
                  "blättert und drückt OK von selbst. In app() und nach a.neustart() hat die App immer schon geladen; "
                  "was gilt, solange sie noch lädt, prüft with app(laedt=True) as a: oder a.neustart(laedt=True), und "
                  "a.geladen() lässt sie fertig laden. Reagiert auf a.druecke "
                  "nichts, ist der Test rot. Was keiner dieser Aufrufe sieht, etwa ein Balken, ein Bild oder eine "
                  "Bewegung, prüft er nicht.\n"
                  "- Verlangt die Aufgabe eine Anordnung oder eine Größe (unter, neben, links, volle Breite, größer), "
                  "prüft er sie mit a.lage(…): links, oben, rechts, unten, breite und hoehe in Punkten, der Bildschirm "
                  "ist 412 breit und 915 hoch. a.lage(\"Hinzufügen\") ist der ganze Knopf, a.lage(\"Neue Aufgabe\") "
                  "das ganze Feld, a.lage(\"Milch\") nur der Text, a.lage(\"Milch\", haken=True) der Haken in dieser "
                  "Zeile. Er vergleicht: a.lage(\"Hinzufügen\")[\"oben\"] >= a.lage(\"Neue Aufgabe\")[\"unten\"] "
                  "heißt, der Knopf steht unter dem Feld; volle Breite heißt breite >= 360. Auf den Punkt genau prüft "
                  "er nichts.\n"
                  "- Einen Baustein nennt er mit seinem ganzen Text, Zeichen für Zeichen aus der Aufgabe; einen Teil "
                  "davon sucht er mit any(\"Milch\" in t for t in a.texte()). Gibt es ihn mehrfach, sagt bei=\"<Text "
                  "in derselben Zeile>\", welchen. Hinter einem offenen Dialog ist nichts zu sehen und nichts zu "
                  "drücken: erst den Dialog beantworten, dann die Seite prüfen.\n"
                  "- Jeder Test beginnt mit einem leeren Gerät. Was er speichert, bleibt in diesem Test, auch von rufe "
                  "zu app und über a.neustart(). Daten für den Fall legt er mit den Funktionen des Programms an, etwa "
                  "rufe(\"src/daten/<name>.dart\", \"<speichern>\", […]), oder in der App selbst; einen Schlüssel "
                  "des Speichers nennt er nur, wenn die Aufgabe ihn nennt. Unlesbare Daten gehen ohne ihn: erst so "
                  "speichern, dann ablegen({k: \"kaputt\" for k in gespeichert()}), dann laden oder die Seite zeigen; "
                  "hebt das Programm den alten Text auf, gilt \"kaputt\" in gespeichert().values(). Beide kommen auch "
                  "aus flutterbruecke: gespeichert() liefert als dict, was auf dem Gerät liegt, ablegen(dict) legt "
                  "genau das hin.\n"
                  "- Ein Zustand, den der Test von Hand baut, ist einer, den das Programm selbst erzeugen kann "
                  "(Kit-BL-588).\n"
                  "- Rechne keinen Ablauf im Kopf durch: die kleinste Eingabe, die den Fall zeigt, und die "
                  "Vorbedingung mit dem Programm geprüft (Kit-BL-591).\n"
                  "- Steht unter DATEIEN ein vorhandener Test (nur lesen), hat das Programm seine Zustände schon "
                  "geprüft. Brauchst du einen ähnlichen Zustand, nimm ihn von dort (Kit-BL-599).")
AUFTRAG_TEST_FLUTTER = (AUFTRAG_TEST.replace("in einem Python-Projekt", "in einem Flutter-Projekt")
                        .replace(MODULE_SATZ, REGELN_FLUTTER))


# Welle S110 (Kit-BL-387): in einem PowerShell-Projekt bleibt der Test pytest; er ruft den Code über die Brücke zu
# PowerShell, bedient ein Menü mit vorgegebenen Antworten und startet das Programm als eigenen Prozess. Dieselben Regeln
# gelten für den Reproducer-Test (frank.TESTSCHREIBER_PWSH).
REGELN_PWSH = ("- Der Code ist PowerShell unter src/: Funktionen ohne Bildschirm und ohne Dateien in src/logik/, was "
               "Dateien liest oder schreibt in src/daten/, was mit dem Menschen redet in src/oberflaeche/, das Programm "
               "direkt in src/ (src/<programm>.ps1); jeder Pfad im Test ist der, unter dem die Datei liegt. Der Test "
               "ruft den Code über die Brücke zu PowerShell: from pwshbruecke import PwshFehler, bediene, liste, "
               "objekt, rufe, starte. pwsh startet er nie selbst.\n"
               "- Eine Funktion: rufe(\"src/logik/<name>.ps1\", \"<Verb-Nomen>\", <argument 1>, <argument 2>, "
               "<Parameter>=<wert>) liefert ihr Ergebnis als Python-Wert: Zahlen, Texte, True, False, None. Ein "
               "[pscustomobject] und eine Hashtable kommen als dict zurück, ein Datum als Text "
               "\"2026-12-29T10:00:00\"; ein dict geht als Hashtable hin, objekt(Name=\"Milch\", Menge=2) als "
               "[pscustomobject]. Ein Datum gibt er als date(2026, 12, 24) hin (from datetime import date), im Code ist "
               "es ein [datetime], auch in einem Objekt: objekt(Name=\"Ada\", Geboren=date(1985, 12, 5)). Liefert die Funktion eine Liste, nimmt er liste(…) statt rufe(…): Dann ist auch ein "
               "einzelner Eintrag eine Liste und keiner die leere.\n"
               "- Wirft die Funktion, kommt PwshFehler mit klasse und meldung: with pytest.raises(PwshFehler, "
               "match=\"FormatException: keine Zahl\"); vorn steht die Art der Ausnahme ohne ihren Namensraum.\n"
               "- Eine Funktion, die mit dem Menschen redet: lauf = bediene(\"src/oberflaeche/<name>.ps1\", "
               "\"<Verb-Nomen>\", <argumente>, eingabe=[\"1\", \"Milch\", \"ende\"]). Jedes Read-Host bekommt die "
               "nächste Antwort; lauf.ausgabe ist alles, was im Fenster stünde, samt den Fragen, lauf.wert die "
               "Rückgabe. eingabe trägt jede Antwort bis zum Ende, auch die, die das Menü beendet: Fragt der Code "
               "öfter, ist der Test rot.\n"
               "- Was rot dasteht, ist lauf.rot: assert \"keine Zahl: x\" in lauf.rot; eine andere Farbe "
               "lauf.farbe(\"Green\"). Steuerzeichen wie \\033[31m gibt es in lauf.ausgabe nicht, und bei starte gar "
               "keine Farben.\n"
               "- Keine Eingabe des Menschen beendet das Programm, nur der Punkt dafür: Das Menü zeigt den Satz und fragt "
               "weiter. Dass das Programm bei einem Fehler mit einer Meldung und Exit-Code 1 endet, prüft er darum nur mit "
               "einer Datei, die sich nicht lesen lässt; liest das Programm keine, prüft er es gar nicht.\n"
               "- Wirft PowerShell selbst, ist der Satz englisch: Einen englischen Satz verlangt er nie.\n"
               "- Das ganze Programm: lauf = starte(\"src/<programm>.ps1\", \"<argument>\", eingabe=[…]) startet es wie "
               "der Mensch in seinem Terminal; lauf.code ist der Exit-Code, lauf.ausgabe und lauf.fehler sind die "
               "beiden Ausgaben, jede Zeile endet mit \\n. Die Frage eines Read-Host steht dabei nicht in lauf.ausgabe: "
               "Fragen und Menü prüft er mit bediene. starte nimmt er nur, wenn die Aufgabe das Programm anlegt oder "
               "ändert; sonst prüft er die Funktionen der Stufe.\n"
               "- Eine Datei liegt im Test unter tmp_path: Er gibt der Funktion den Pfad mit, etwa "
               "str(tmp_path / \"liste.json\"). Nennt die Aufgabe eine Umgebungsvariable für den Ort der Daten, setzt er "
               "sie mit monkeypatch.setenv. Die echten Daten des Menschen liest und schreibt kein Test.\n"
               "- Die Schlüssel eines dict schreibt er groß und klein genau wie die Aufgabe: PowerShell unterscheidet "
               "das nicht, Python schon.\n"
               "- Ein Zustand, den der Test von Hand baut, ist einer, den das Programm selbst erzeugen kann "
               "(Kit-BL-588).\n"
               "- Rechne keinen Ablauf im Kopf durch: die kleinste Eingabe, die den Fall zeigt, und die Vorbedingung "
               "mit dem Programm geprüft (Kit-BL-591).\n"
               "- Steht unter DATEIEN ein vorhandener Test (nur lesen), hat das Programm seine Zustände schon "
               "geprüft. Brauchst du einen ähnlichen Zustand, nimm ihn von dort (Kit-BL-599).")
AUFTRAG_TEST_PWSH = (AUFTRAG_TEST.replace("in einem Python-Projekt", "in einem PowerShell-Projekt")
                     .replace(MODULE_SATZ, REGELN_PWSH))


ORDNER_JS = ("logik", "daten", "oberflaeche", "stil")  # wie ordnen.ORDNER, dazu daten; ordnen zieht zu viel nach sich
_SATZ_ORDNER = ("- Der Code ist JavaScript unter src/, in Ordnern: die Logik in src/logik/, was speichert oder lädt in "
                "src/daten/, was am DOM ist in src/oberflaeche/, der Stil in src/stil/ (Kit-BL-587); jeder Pfad im "
                "Test ist der, unter dem die Datei liegt.")
_SATZ_FLACH = ("- Der Code ist JavaScript unter src/; die Dateien liegen noch direkt dort, nicht in Ordnern. Jeder "
               "Pfad im Test ist der, unter dem die Datei heute liegt (die Liste unten, Kit-BL-590).")


def dateien_js(wurzel, hoechstens=40):
    """Welle S81 (Kit-BL-590): die Module, Seiten und Stile unter src/, relativ zur Wurzel mit `/`, sortiert."""
    src = Path(wurzel) / kitpfade.produktivcode()
    if not src.is_dir():
        return []
    raus = sorted(p.relative_to(wurzel).as_posix() for p in src.rglob("*")
                  if p.is_file() and p.suffix in (".js", ".mjs", ".html", ".css") and "node_modules" not in p.parts)
    return raus[:hoechstens]


# Welle S82 (Kit-BL-594): Im Feld sah der Testschreiber der Stufe in spiel.js nur diese Datei. Was gitter.js liefert,
# wie eine Zelle heißt und was die Anzeige beim Passen sagt, musste er raten oder im Kopf herleiten.
_IMPORT_JS = re.compile(r"""^\s*(?:import|export)\b[^;"'`]*?\bfrom\s*(["'])(\.{1,2}/[^"']+)\1""", re.MULTILINE)
SKRIPT_DER_SEITE = re.compile(r"<script\b[^>]*\bsrc=[\"']([^\"']+)[\"']", re.IGNORECASE)
_ZAUN_JS = re.compile(r"^(`{3,})[ \t]*(?:javascript|js|mjs)[^\n]*\n(.*?)^\1[ \t]*$", re.MULTILINE | re.DOTALL)


def _geladen_js(datei, texte, da):
    """Die Module, die ein Text der Datei mit import … from "./…" lädt, relativ zur Wurzel, wenn es sie gibt (da)."""
    ziele = [posixpath.normpath(posixpath.join(posixpath.dirname(datei), m.group(2)))
             for text in texte for m in _IMPORT_JS.finditer(text)]
    return [z for z in dict.fromkeys(ziele) if not z.startswith("../") and da(z)]


def _seiten_js(wurzel, stand):
    """Welle S105 (Kit-BL-714): je Seite unter src/, aus stand oder im Repo, die Module, die sie mit <script src> lädt."""
    seiten = {d: t for d, t in stand.items() if d.endswith(".html")}
    src = wurzel / kitpfade.produktivcode()
    for p in sorted(src.rglob("*.html")) if src.is_dir() else []:
        seiten.setdefault(p.relative_to(wurzel).as_posix(), p.read_text(encoding="utf-8", errors="replace"))
    return {d: [posixpath.normpath(posixpath.join(posixpath.dirname(d), m)) for m in SKRIPT_DER_SEITE.findall(t)]
            for d, t in seiten.items()}


def gelesene_js(wurzel, auftrag, stand=None, hoechstens=4):
    """Welle S82 (Kit-BL-594): die Module des Projekts, die eine Datei der Stufe lädt (import … from "./…" oder
    "../…"), relativ zur Wurzel mit `/`, je einmal, in ihrer Folge, ohne die Dateien der Stufe; höchstens hoechstens.
    Gelesen werden der Code der Stufe in der Aufgabe und die Datei selbst, wie stand sie zeigt, sonst wie im Repo. Ein
    Modul zählt nur, wenn es es in stand oder unter der Wurzel gibt.

    Welle S105 (Kit-BL-714): Lädt eine Seite die Datei, stehen die Seite und auch die Module dahinter dabei: src/main.js
    ruft nur starte(), und was die Seite zeigt, steht zwei Module weiter. Vorher prüfte der Test der letzten Stufe das
    Spielbrett aus dem Beispiel des Kits. Ein Modul der Oberfläche, das über den Start auf eine Seite kommt, bekommt
    diese Seite dazu, auch wenn es ihren Start noch nicht gibt (Kit-BL-722)."""
    wurzel, stand = Path(wurzel), stand or {}
    eigene = [Path(p).as_posix() for p in list(auftrag.aendern) + list(auftrag.neu)]

    def da(datei):
        return datei in stand or (wurzel / datei).is_file()

    def text(datei):
        if datei in stand:
            return [stand[datei]]
        return [(wurzel / datei).read_text(encoding="utf-8", errors="replace")] if (wurzel / datei).is_file() else []

    def dahinter(offen):
        """Alles, was diese Module laden, auch über andere, das Nahe zuerst."""
        gefunden = list(offen)
        for ziel in gefunden:
            gefunden += [z for z in _geladen_js(ziel, text(ziel), da) if z not in gefunden]
        return gefunden

    seiten = _seiten_js(wurzel, stand)
    raus = []
    for datei in eigene:
        if Path(datei).suffix not in (".js", ".mjs"):
            continue
        direkt = _geladen_js(datei, [m.group(2) for m in _ZAUN_JS.finditer(auftrag.aufgabe or "")] + text(datei), da)
        startet = [s for s, module in seiten.items() if datei in module]
        if startet:
            raus += startet + dahinter(direkt)
        else:
            raus += direkt
            if "/logik/" not in datei and "/daten/" not in datei:
                raus += [s for s, module in seiten.items() if any(not da(m) for m in module)
                         or datei in dahinter([m for m in module if da(m)])]
    return [z for z in dict.fromkeys(raus) if z not in eigene][:hoechstens]


# Welle S84a (Kit-BL-582): dasselbe in PHP, für require_once __DIR__ . '/…' (auch include, require)
_REQUIRE_PHP = re.compile(r"""\b(?:require|include)(?:_once)?\s*\(?\s*__DIR__\s*\.\s*(["'])(/[^"']+\.php)\1""")
_ZAUN_PHP = re.compile(r"^(`{3,})[ \t]*php[^\n]*\n(.*?)^\1[ \t]*$", re.MULTILINE | re.DOTALL)


def gelesene_php(wurzel, auftrag, stand=None, hoechstens=4):
    """Welle S84a (Kit-BL-582): wie gelesene_js die Dateien des Projekts, die eine Datei der Stufe in PHP lädt
    (require_once __DIR__ . '/…'), relativ zur Wurzel mit `/`, je einmal, ohne die Dateien der Stufe."""
    wurzel, stand = Path(wurzel), stand or {}
    eigene = [Path(p).as_posix() for p in list(auftrag.aendern) + list(auftrag.neu)]
    raus = []
    for datei in eigene:
        if Path(datei).suffix != ".php":
            continue
        texte = [m.group(2) for m in _ZAUN_PHP.finditer(auftrag.aufgabe or "")]
        if datei in stand:
            texte.append(stand[datei])
        elif (wurzel / datei).is_file():
            texte.append((wurzel / datei).read_text(encoding="utf-8", errors="replace"))
        for text in texte:
            for m in _REQUIRE_PHP.finditer(text):
                ziel = posixpath.normpath(posixpath.join(posixpath.dirname(datei), m.group(2).lstrip("/")))
                if ziel in eigene or ziel in raus or ziel.startswith("../"):
                    continue
                if ziel in stand or (wurzel / ziel).is_file():
                    raus.append(ziel)
    return raus[:hoechstens]


# Welle S92 (Kit-BL-396): dasselbe in Dart, für import '../logik/<name>.dart'
_IMPORT_DART = re.compile(r"""^\s*(?:import|export)\s*(["'])(?!package:|dart:)([^"']+\.dart)\1""", re.MULTILINE)
_ZAUN_DART = re.compile(r"^(`{3,})[ \t]*dart[^\n]*\n(.*?)^\1[ \t]*$", re.MULTILINE | re.DOTALL)


def gelesene_dart(wurzel, auftrag, stand=None, hoechstens=5):
    """Welle S92 (Kit-BL-396): wie gelesene_js die Dateien des Projekts, die eine Datei der Stufe in Dart lädt, relativ
    zur Wurzel mit `/`, je einmal, ohne die Dateien der Stufe; danach die, die diese laden: Eine Seite lädt ihre Liste,
    und erst die Liste nennt die Texte und Tooltips, die ein Test drückt."""
    return _gelesen(wurzel, auftrag, stand, hoechstens, ".dart", _ZAUN_DART,
                    lambda text: [m.group(2) for m in _IMPORT_DART.finditer(text)])


# Welle S110 (Kit-BL-387): dasselbe in PowerShell, für . "$PSScriptRoot/logik/<name>.ps1"
_ZAUN_PWSH = re.compile(r"^(`{3,})[ \t]*(?:powershell|pwsh|ps1)[^\n]*\n(.*?)^\1[ \t]*$", re.MULTILINE | re.DOTALL)


def gelesene_pwsh(wurzel, auftrag, stand=None, hoechstens=5):
    """Welle S110 (Kit-BL-387): wie gelesene_dart in PowerShell: Ein Menü lädt die Logik und die Daten, und erst sie
    nennen die Felder und Meldungen, die ein Test prüft."""
    return _gelesen(wurzel, auftrag, stand, hoechstens, ".ps1", _ZAUN_PWSH, pwshteile.geladen)


def _gelesen(wurzel, auftrag, stand, hoechstens, endung, zaun, laedt):
    """Die Dateien, die eine Datei der Stufe mit dieser endung lädt, und die, die diese laden (gelesene_dart); zaun findet
    den Code der Stufe in der Aufgabe, laedt(text) nennt die geladenen Dateien, relativ zu der, die sie lädt."""
    wurzel, stand = Path(wurzel), stand or {}
    eigene = [Path(p).as_posix() for p in list(auftrag.aendern) + list(auftrag.neu)]

    def texte(datei):
        if datei in stand:
            return [stand[datei]]
        pfad = wurzel / datei
        return [pfad.read_text(encoding="utf-8", errors="replace")] if pfad.is_file() else []

    raus = []
    offen = [(d, [m.group(2) for m in zaun.finditer(auftrag.aufgabe or "")] + texte(d))
             for d in eigene if d.endswith(endung)]
    while offen:
        datei, inhalte = offen.pop(0)
        for geladen in (g for t in inhalte for g in laedt(t)):
            ziel = posixpath.normpath(posixpath.join(posixpath.dirname(datei), geladen))
            if ziel in eigene or ziel in raus or ziel.startswith("../") or not texte(ziel):
                continue
            raus.append(ziel)
            offen.append((ziel, texte(ziel)))
    return raus[:hoechstens]


def app_satz(wurzel, auftrag, stand=None):
    """Welle S92 (Kit-BL-396): der Abschnitt DIE APP für den Testschreiber: ob es src/main.dart nach dieser Stufe gibt
    (im Projekt, aus einer früheren Stufe oder von ihr selbst) und ein Test die ganze App starten darf."""
    start = f"{kitpfade.produktivcode()}/main.dart"
    da = start in (stand or {}) or start in auftrag.neu or (Path(wurzel) / start).is_file()
    return ("=== DIE APP ===\n" + (f"{start} gibt es: Ein Test darf die ganze App mit app() bedienen."
                                   if da else f"{start} gibt es noch nicht, eine spätere Stufe legt es an: Kein Test "
                                   "nimmt app(); ein Widget oder eine Seite prüft er mit zeige(…).") + "\n\n")


def vorhandene_tests_js(wurzel, auftrag, hoechstens=2, groesse=8000):
    """Welle S82 (Kit-BL-599): die vorhandenen Tests im Testordner, die eine Funktion der Stufe beim Namen rufen ("<name>"
    im Text), relativ zur Wurzel: zuerst die, die der Bauauftrag unter bestand nennt, dann die mit den meisten
    Treffern; ohne den Abnahmetest der Stufe, je höchstens groesse Zeichen, höchstens hoechstens. Ihre Zustände hat das
    Programm schon geprüft: Im Feld trug test_k3_stufe3.py genau die Stellung, die der Test von Stufe 1 brauchte, und
    der Testschreiber baute sie dreimal im Kopf neu, einmal falsch."""
    namen = [n for n in auftrag.funktionen if n]
    ordner = Path(wurzel) / kitpfade.testordner()
    if not namen or not ordner.is_dir():
        return []
    eigene = {a.ziel for a in auftrag.abnahme}
    treffer = []
    for pfad in sorted(ordner.glob("test_*.py")):
        rel = pfad.relative_to(wurzel).as_posix()
        try:
            text = pfad.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        n = sum(text.count(f'"{name}"') + text.count(f"'{name}'") for name in namen)
        if n and rel not in eigene and len(text) <= groesse:
            treffer.append((rel not in auftrag.bestand, -n, rel))
    return [rel for _, _, rel in sorted(treffer)[:hoechstens]]


def _stack(wurzel):
    """Der Stack des Projekts (Welle S84a); passt werkbank.toml nicht, python."""
    try:
        return wege.stack(wurzel)
    except wege.WegFalsch:
        return "python"


def regeln_bruecke(wurzel=None):
    """Welle S81 (Kit-BL-590): REGELN_BRUECKE mit den Pfaden des Projekts. Liegt noch keine Datei in einem der Ordner
    (ordnen wartet), zeigen die Beispiele src/<name>.js; dazu die Liste, wo jede Datei heute liegt. Im Feld schrieb der
    Testschreiber nach dem Beispiel src/logik/gitter.js, das Modul lag unter src/gitter.js, und der Gegenleser
    verwarf den Test. Ohne Wurzel oder ohne Dateien bleibt REGELN_BRUECKE, wie es ist."""
    dateien = dateien_js(wurzel) if wurzel is not None else []
    if not dateien:
        return REGELN_BRUECKE
    text = REGELN_BRUECKE
    if not any(Path(d).parent.name in ORDNER_JS for d in dateien):
        text = (text.replace(_SATZ_ORDNER, _SATZ_FLACH)
                .replace('"src/logik/<name>.js"', '"src/<name>.js"')
                .replace('"src/oberflaeche/<name>.js"', '"src/<name>.js"')
                .replace('WURZEL / "src" / "stil" / "<name>.css"', 'WURZEL / "src" / "<name>.css"'))
    return (text + "\n- Die Dateien unter src/ liegen heute hier: " + ", ".join(dateien) + ". Ein Test nimmt genau "
            "diese Pfade, für eine neue Datei den aus der Aufgabe (Kit-BL-590).")


def vorlage_fuer(wurzel, vorlage=AUFTRAG_TEST):
    """AUFTRAG_TEST_BASH statt AUFTRAG_TEST, wenn das Projekt den Stack bash hat (Welle S8b1), AUFTRAG_TEST_JS beim
    Stack js (Welle S75a), ebenso bei php, flutter und pwsh; eine andere Vorlage bleibt, ebenso jede, wenn werkbank.toml
    nicht passt (das meldet bau).
    Beim Stack js tragen die Regeln der Brücke seit Welle S81 die Pfade des Projekts (regeln_bruecke, Kit-BL-590)."""
    try:
        stack = wege.stack(wurzel) if vorlage is AUFTRAG_TEST else None
    except wege.WegFalsch:
        return vorlage
    if stack == "js":
        regeln = regeln_bruecke(wurzel)
        return AUFTRAG_TEST_JS if regeln == REGELN_BRUECKE else AUFTRAG_TEST_JS.replace(REGELN_BRUECKE, regeln)
    # Welle S84a: php; Welle S92: flutter; Welle S110: pwsh
    return {"bash": AUFTRAG_TEST_BASH, "php": AUFTRAG_TEST_PHP, "flutter": AUFTRAG_TEST_FLUTTER,
            "pwsh": AUFTRAG_TEST_PWSH}.get(stack, vorlage)

AUFTRAG_GEGENLESER = (
    "Du liest einen Abnahmetest gegen die Aufgabe, für die er geschrieben ist. Prüfe jede "
    "Testfunktion: Verlangt sie etwas, das die Aufgabe nicht zusagt oder ausschließt? Wie sie eine Quelle oder ein "
    "Programm durch eine Attrappe ersetzt, ist ihre Sache und kein Einwand.\n\n"
    "Antworte mit OK, wenn alles passt. Sonst schreibe je Einwand genau eine Zeile in dieser Form:\n"
    'test_name: "wörtliches Zitat aus der Aufgabe" Grund\n'
    "Das Zitat steht Zeichen für Zeichen in der Aufgabe. Kein anderer Text.")


# Welle S105 (Kit-BL-714): Er kennt nur Aufgabe und Test. Zu rufe("src/daten/datenbank.php", "datenbank", db=db) schrieb
# er: „Die Funktion ist ohne Parameter definiert, der Test ruft sie jedoch mit db=db auf“, und ein guter Test ging zurück;
# ein anderer, weil er die Tabellen aus schema.php nannte. Erfundene Namen fallen ohnehin an den Vorlagen auf.
BRUECKE_FUER_GEGENLESER = {
    "phpbruecke": ('rufe("<datei>", "<funktion>", <argumente>, db=db)', "db=, get= und post=", "; DB ist die Verbindung"),
    "jsbruecke": ('im_dom("<datei>", "<funktion>", <argumente>, ereignisse=[…])',
                  "ereignisse=, uhr=, speicher=, antworten= und module=", ""),
    "pwshbruecke": ('bediene("<datei>", "<funktion>", <argumente>, eingabe=[…])', "eingabe= und rohr=",
                    "; liste(…) ist derselbe Aufruf für eine Funktion, die eine Liste liefert, und lauf.rot ist, was "
                    "davon rot dasteht: Wer dort einen Text prüft, hat die Farbe geprüft"),
}


def _satz_zur_bruecke(test):
    """Was der Gegenleser über die Brücke wissen muss, die der Test nimmt; leer ohne Brücke."""
    for name, (aufruf, angaben, dazu) in BRUECKE_FUER_GEGENLESER.items():
        if re.search(rf"^\s*(?:from|import)\s+{name}\b", test, re.MULTILINE):
            return (f"\n\nDer Test ruft den Code über eine Brücke: Bei {aufruf} bekommt die Funktion nur <argumente>. "
                    f"{angaben} gehören der Brücke{dazu}; das ist kein Einwand. Was der Test aus anderen Dateien des "
                    "Projekts nimmt (Tabellen, Funktionen, ids), siehst du nicht; auch das ist kein Einwand.")
    return ""


def anfrage_gegenleser(aufgabe, test, vorlage=AUFTRAG_GEGENLESER):
    return (vorlage + _satz_zur_bruecke(test) + "\n\n=== AUFGABE ===\n" + aufgabe
            + "\n\n=== TEST ===\n" + bauauftrag.umzaeunen(test, "python"))


# HM-83: kuerzere Zitate belegen nichts (leer oder ein Allerweltswort kommt in jeder Aufgabe vor)
MIN_ZITAT = 8


def einwaende(antwort, test, aufgabe):
    def norm(s):
        return " ".join(s.split())

    try:
        tree = ast.parse(test)
    except SyntaxError:
        return []

    namen = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith('test_'):
            namen.add(node.name)

    norm_aufgabe = norm(aufgabe)
    ergebnis = []
    for zeile in antwort.replace('\r\n', '\n').split('\n'):
        # K22: Einwand fehlt, eine Zusage der Erwartung ohne assert; nur mit wörtlichem Zitat aus der Aufgabe
        f = re.match(r'\s*(?:[-*]\s+)?[Ff]ehlt\s*:\s*(?:"([^"]+)"|[\u201e\u201c]([^\u201c\u201d"]+)[\u201c\u201d]|«([^«»]+)»|»([^«»]+)«)'
                     r'\s*(.*)$', zeile)
        if f:
            zitat = norm(next(g for g in (f.group(1), f.group(2), f.group(3), f.group(4)) if g is not None))
            if len(zitat) >= MIN_ZITAT and zitat in norm_aufgabe:
                ergebnis.append(f'fehlt: "{zitat}" {f.group(5).strip()}'.strip())
            continue
        # HM-86: auch „…“, „…”, “…”, «…» und »…« fassen ein wörtliches Zitat ein
        m = re.match(r'\s*(?:[-*]\s+)?(test_\w+)\s*:\s*(?:"([^"]+)"|[„“]([^“”"]+)[“”]'
                     r'|«([^«»]+)»|»([^«»]+)«)\s*(.*)$', zeile)
        if not m:
            continue
        zitat = next(g for g in m.group(2, 3, 4, 5) if g is not None)
        if (m.group(1) in namen and len(norm(zitat)) >= MIN_ZITAT
                and norm(zitat) in norm_aufgabe):
            ergebnis.append(f'{m.group(1)}: "{norm(zitat)}" {m.group(6).strip()}'.strip())
    return ergebnis


def ohne_tests(test, fehler):
    """Welle S92 (Kit-BL-644): der Test ohne die Testfunktionen, gegen die je ein Einwand aus fehler steht (einwaende),
    und ihre Namen. (None, []), wenn ein Einwand keine nennt, eine nicht auf oberster Ebene steht oder danach keine
    Testfunktion bliebe."""
    namen = {m.group(1) if (m := re.match(r"(test_\w+): ", f)) else None for f in fehler}
    oben = {k.name: k for k in ast.parse(test).body if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef))}
    if not namen <= set(oben) or not {n for n in oben if n.startswith("test_")} - namen:
        return None, []
    zeilen = test.split("\n")
    for k in sorted((oben[n] for n in namen), key=lambda k: -k.lineno):
        ende = k.end_lineno
        while ende < len(zeilen) and not zeilen[ende].strip():
            ende += 1
        del zeilen[min([k.lineno, *(d.lineno for d in k.decorator_list)]) - 1:ende]
    return "\n".join(zeilen).rstrip("\n") + "\n", sorted(namen)


def anfrage_test(wurzel, auftrag, ziel, vorlage=AUFTRAG_TEST, zusatz="", stand=None, lesen=()):
    """Die Anfrage an den Testschreiber: die Vorgabe, die Aufgabe, die Dateien aus lesen und aendern und die conftest.py
    der Tests, dann der Zusatz und der Name der Testdatei. stand (Welle S11b, BL-404) ist je Pfad der Text, wie die
    Vorlagen der früheren Stufen eines Plans ihn hinterlassen: Er gilt statt der Datei im Repo, die es im plan oft
    noch nicht gibt. lesen (Welle S82, Kit-BL-594) sind weitere Dateien zum Nachlesen, etwa die Module, die die Datei
    der Stufe lädt (gelesene_js); sie stehen vorn, mit „(nur lesen)“ hinter dem Pfad."""
    stand = stand or {}
    dazu = [p for p in lesen if p not in auftrag.lesen and p not in auftrag.aendern]
    liste = dazu + list(auftrag.lesen) + list(auftrag.aendern) + [f"{kitpfade.testordner()}/conftest.py"]
    gesehen = set()
    eindeutig = []
    for pfad in liste:
        if pfad not in gesehen:
            gesehen.add(pfad)
            eindeutig.append(pfad)
    dateien = ""
    for pfad in eindeutig:
        voll = wurzel / pfad
        if pfad in stand or voll.is_file():
            inhalt = stand[pfad] if pfad in stand else voll.read_bytes().decode("utf-8")
            inhalt = inhalt.replace("\r\n", "\n")
            endung = Path(pfad).suffix.lower()
            sprache = bauauftrag.SPRACHE.get(endung, "")
            kopf = pfad + (" (nur lesen)" if pfad in dazu else "")
            dateien += "--- " + kopf + " ---\n" + bauauftrag.umzaeunen(inhalt, sprache) + "\n"
    return (vorlage + "\n\n=== AUFGABE ===\n" + auftrag.aufgabe
            + "\n\n=== DATEIEN ===\n" + dateien
            + zusatz + "=== TESTDATEI ===\n" + ziel + "\n")


def test_text(antwort):
    """Die Testdatei aus der Antwort, ohne einen Zaun um sie; seit Welle S98 (Kit-BL-698) auch, wenn ein Satz davor oder
    dahinter steht: Dann zählt der einzige Zaun mit einer Testfunktion."""
    text = antwort.replace('\r\n', '\n').strip()
    zaeune = list(re.finditer(r"^```[ \t]*(?:python|py)?[ \t]*\n(.*?)^```[ \t]*$", text, re.M | re.S | re.I))
    ganz = zaeune[0].group(0) if len(zaeune) == 1 else ""
    if "def test_" in ganz and "def test_" not in text.replace(ganz, ""):
        text = ganz
    lines = text.split('\n')
    if len(lines) >= 2 and lines[0].startswith('```') and lines[-1].strip() == '```':
        lines = lines[1:-1]
    result = '\n'.join(lines).strip()
    return result + '\n'


def tests_zusammen(texte):
    """Die Testdateien der Teile als eine (K25, BL-34): jede import-Zeile einmal oben, dann der Rest jedes Teils in
    seiner Folge. Ein Name oberster Ebene, der schon steht, fällt weg; eine Testfunktion bekommt dann _2, _3 und so
    fort. Ein Teil, der kein Python ist, kommt unverändert dazu (das meldet testfehler)."""
    importe, rumpf, zahl = [], [], {}
    for text in texte:
        text = text.replace("\r\n", "\n")
        try:
            baum = ast.parse(text)
        except SyntaxError:
            rumpf.append(text.strip("\n"))
            continue
        zeilen = text.split("\n")
        for knoten in baum.body:
            anfang = min([knoten.lineno] + [d.lineno for d in getattr(knoten, "decorator_list", [])])
            stueck = "\n".join(zeilen[anfang - 1:knoten.end_lineno])
            if isinstance(knoten, (ast.Import, ast.ImportFrom)):
                if stueck not in importe:
                    importe.append(stueck)
                continue
            name = getattr(knoten, "name", None) or next(
                (z.id for z in getattr(knoten, "targets", []) if isinstance(z, ast.Name)), None)
            if name in zahl:
                if not name.startswith("test_"):
                    continue
                zahl[name] += 1
                stueck = stueck.replace(f"def {name}(", f"def {name}_{zahl[name]}(", 1)
            elif name:
                zahl[name] = 1
            rumpf.append(stueck)
    return "\n\n\n".join((["\n".join(importe)] if importe else []) + rumpf) + "\n"


def testfehler(text):
    fehler = []

    if re.search(r"</?\s*(?:think|thinking|reasoning)\b", text, re.I):
        fehler.append("Denkmarke")

    try:
        tree = ast.parse(text)
    except SyntaxError:
        fehler.append("Syntax")
        return fehler

    test_funcs = []
    for node in ast.iter_child_nodes(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith('test_'):
            test_funcs.append((node.name, node))
        elif isinstance(node, ast.ClassDef) and node.name.startswith('Test'):
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) and child.name.startswith('test_'):
                    test_funcs.append((child.name, child))

    if not test_funcs:
        fehler.append("Kein Test")
    else:
        for name, func_node in test_funcs:
            has_assert = False
            has_raises = False
            for node in ast.walk(func_node):
                if isinstance(node, ast.Assert):
                    has_assert = True
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'raises':
                    has_raises = True
            if not has_assert and not has_raises:
                fehler.append("Ohne Zusicherung: " + name)

    # HM-76: Namen, die per "from pytest import skip [as x]" geholt wurden, zählen wie pytest.skip.
    pytest_namen = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == 'pytest':
            for a in node.names:
                pytest_namen[a.asname or a.name] = a.name

    def _marke(n):
        if isinstance(n, ast.Attribute):
            return n.attr
        if isinstance(n, ast.Name):
            return pytest_namen.get(n.id)
        return None

    xfail_knoten = [n for n in ast.walk(tree) if _marke(n) == 'xfail']
    xfail_strict_ids = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _marke(node.func) == 'xfail':
            for kw in node.keywords:
                if kw.arg == 'strict' and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                    xfail_strict_ids.add(id(node.func))
    if any(id(a) not in xfail_strict_ids for a in xfail_knoten):
        fehler.append("xfail ohne strict")

    for node in ast.walk(tree):
        if _marke(node) in ('skip', 'skipif', 'importorskip'):
            fehler.append("skip")
            break

    return fehler


# Welle S117 (Kit-BL-751): Der Gegenleser verlangte, dass ein Test auch die Farbe prüft; der nächste suchte sie als
# Steuerzeichen, und die gibt die Brücke nie aus. Vier Versuche von Frank scheiterten an diesem Test, nicht am Code.
_STEUERZEICHEN = re.compile(r"\x1b\[|\[(?:0;|1;)?[39][0-7]m")
FARBE = ("Steuerzeichen für Farben gibt die Brücke zu PowerShell nie aus: Was rot dasteht, ist lauf.rot (von bediene), etwa "
         "assert \"<Meldung>\" in lauf.rot; eine andere Farbe ist lauf.farbe(\"Green\")")


def farbfehler(text):
    """[FARBE], wenn ein Test mit pwshbruecke eine Farbe als Steuerzeichen sucht, sonst []."""
    try:
        baum = ast.parse(text)
    except SyntaxError:
        return []
    bruecke = any(isinstance(k, ast.ImportFrom) and k.module == "pwshbruecke"
                  or isinstance(k, ast.Import) and any(a.name == "pwshbruecke" for a in k.names) for k in ast.walk(baum))
    return [FARBE] if bruecke and any(isinstance(k, ast.Constant) and isinstance(k.value, str)
                                      and _STEUERZEICHEN.search(k.value) for k in ast.walk(baum)) else []


def syntax_satz(text):
    """Welle S47 (Kit-BL-498): wo ein Test kein Python ist, für die Wiederholung und den Halt: Syntax: <Grund>, Zeile
    <n>: <die Zeile, höchstens 120 Zeichen>; ist der Text Python, nur Syntax. testfehler bleibt bei Syntax: Im Feld
    bekam das Modell dreimal nur dieses Wort zurück, schrieb dreimal einen Test, der kein Python war, und plan hielt
    nach sieben Minuten mit dem Grund Syntax an."""
    try:
        ast.parse(text)
    except SyntaxError as fehler:
        zeile = (fehler.text or "").strip()
        return f"Syntax: {fehler.msg}, Zeile {fehler.lineno}" + (f": {zeile[:120]}" if zeile else "")
    return "Syntax"


def ohne_paket(text):
    """Welle S61 (Kit-BL-547): import-Zeilen, die den Ordner des Produktivcodes wie ein Paket nennen, so, wie die Tests
    ihn finden (pythonpath): from src import liga → import liga, from src.liga import f → from liga import f,
    import src.liga as x → import liga as x, import src.liga → import liga und src.liga. im Text → liga. Im Feld
    scheiterte Marvs Reproducer an from src import liga („Unbekanntes Modul: src“), und plan an src.liga.main."""
    ordner = kitpfade.produktivcode().strip("/").replace("/", ".")
    if not ordner or ordner == ".":
        return text
    o = re.escape(ordner)
    text = re.sub(rf"(?m)^([ \t]*)from {o} import (?!\()", r"\1import ", text)
    text = re.sub(rf"(?m)^([ \t]*)from {o}\.", r"\1from ", text)
    text = re.sub(rf"(?m)^([ \t]*)import {o}\.(\w+)([ \t]+as[ \t]+\w+)", r"\1import \2\3", text)
    for modul in re.findall(rf"(?m)^[ \t]*import {o}\.(\w+)[ \t]*$", text):
        text = re.sub(rf"(?m)^([ \t]*)import {o}\.{modul}[ \t]*$", rf"\1import {modul}", text)
        text = re.sub(rf"\b{o}\.{modul}\.", f"{modul}.", text)
    return text


def pfad_gesetzt(wurzel):
    """Welle S63 (Kit-BL-550): ob pytest im Projekt den Ordner des Produktivcodes schon im Suchpfad hat: ein Eintrag
    pythonpath in pyproject.toml, pytest.ini, setup.cfg oder tox.ini, der ihn nennt, oder eine conftest.py im
    Testordner oder in der Wurzel, die sys.path ändert. Die Karte tests.md nimmt pythonpath in pyproject.toml an; im
    Feld legte niemand die Datei an."""
    wurzel = Path(wurzel)
    ordner = kitpfade.produktivcode().strip("/")
    for name in ("pyproject.toml", "pytest.ini", "setup.cfg", "tox.ini"):
        try:
            inhalt = (wurzel / name).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for m in re.finditer(r"(?m)^[ \t]*pythonpath[ \t]*=(.*(?:\n[ \t]+.*)*)", inhalt):
            if re.search(rf"(?<![\w/.-]){re.escape(ordner)}(?![\w/.-])", m.group(1)):
                return True
    for conftest in (wurzel / kitpfade.testordner() / "conftest.py", wurzel / "conftest.py"):
        try:
            if "sys.path" in conftest.read_text(encoding="utf-8", errors="replace"):
                return True
        except OSError:
            continue
    return False


def _importierte(knoten):
    """Die Namen, die ein import oder ein absolutes from … import lädt; [] für alles andere."""
    if isinstance(knoten, ast.Import):
        return [a.name for a in knoten.names]
    if isinstance(knoten, ast.ImportFrom) and knoten.level == 0 and knoten.module:
        return [knoten.module]
    return []


def mit_suchpfad(text, wurzel, ziel=None, neu=()):
    """Welle S63 (Kit-BL-550): Lädt der Test ein Modul des Produktivcodes (import liga), setzt er selbst keinen
    sys.path und setzt das Projekt den Pfad nicht (pfad_gesetzt), kommt vor den ersten solchen import der Kopf, den
    die Tests im Feld selbst schreiben: import sys, from pathlib import Path und sys.path.insert(0, str(Path(__file__)
    .resolve().parents[N] / "src")), N die Tiefe der Testdatei ziel unter der Wurzel (ohne ziel die des Testordners).
    Im Feld lud Harrys Reproducer liga nicht (ModuleNotFoundError beim Sammeln), der Fund blieb eine Vermutung, und
    der Berater empfahl, sie nicht weiter zu verfolgen; der Fehler war echt. Sonst bleibt der Text, wie er ist. Welle
    S105 (Kit-BL-714): neu sind die Dateien, die eine Stufe erst anlegt; auch ihr Modul zählt. Beim Planen eines neuen
    Projekts gibt es noch keine, und drei von vier Tests gingen eine Runde zurück, nur weil der Kopf fehlte."""
    ordner = kitpfade.produktivcode().strip("/")
    if not ordner or ordner == "." or re.search(r"\bsys\.path\b", text):
        return text
    try:
        baum = ast.parse(text)
    except SyntaxError:
        return text
    basis = Path(wurzel) / ordner
    kommt = {Path(p).parts[len(Path(ordner).parts)].removesuffix(".py") for p in neu if kitpfade.unter(p, ordner)}

    def eigen(name):
        kopf = name.split(".")[0]
        return kopf in kommt or (basis / f"{kopf}.py").is_file() or (basis / kopf).is_dir()

    eigene = [k for k in ast.walk(baum) if any(eigen(n) for n in _importierte(k))]
    if not eigene or pfad_gesetzt(wurzel):
        return text
    oben = [k for k in baum.body if k in eigene]
    if oben:
        zeile = oben[0].lineno
    else:  # nur in einer Funktion: nach dem Docstring und den imports aus __future__
        rest = [k for k in baum.body
                if not (isinstance(k, ast.Expr) and isinstance(k.value, ast.Constant) and k is baum.body[0])
                and not (isinstance(k, ast.ImportFrom) and k.module == "__future__")]
        zeile = rest[0].lineno if rest else len(text.split("\n")) + 1
    tiefe = len(Path(ziel).parent.parts) if ziel else len(Path(kitpfade.testordner()).parts)
    teile = " / ".join(f'"{t}"' for t in Path(ordner).parts)
    kopf = ["import sys", "from pathlib import Path", "",
            f"sys.path.insert(0, str(Path(__file__).resolve().parents[{tiefe}] / {teile}))", ""]
    zeilen = text.split("\n")
    return "\n".join(zeilen[:zeile - 1] + kopf + zeilen[zeile - 1:])


def _testdatei(anfrage):
    """Der Name der Testdatei aus einer Anfrage von anfrage_test (die Zeile nach === TESTDATEI === am Ende); None."""
    m = re.search(r"=== TESTDATEI ===\n([^\n]+)\n?\Z", anfrage or "")
    return m.group(1).strip() if m else None


def importfehler(text, wurzel, neu):
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return []

    namen = []
    gesehen = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                name = alias.name.split(".")[0]
                if name not in gesehen:
                    gesehen.add(name)
                    namen.append(name)
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0 and node.module:
                name = node.module.split(".")[0]
                if name not in gesehen:
                    gesehen.add(name)
                    namen.append(name)

    fehler = []
    for name in namen:
        bekannt = False
        if name in sys.stdlib_module_names:
            bekannt = True
        elif any((wurzel / o / f"{name}.py").is_file() or (wurzel / o / name).is_dir()
                 for o in (kitpfade.produktivcode(), kitpfade.testordner())):
            bekannt = True
        # HM-85: weiterer Code ausserhalb des Produktivcodes (in `Feld H` messstand/, im Kit
        # TEAM_WEITERER_CODE); Tests ergänzen den Suchpfad selbst.
        elif any((wurzel / o / f"{name}.py").is_file() or (wurzel / o / name).is_dir()
                 for o in kitpfade.weiterer_code()):
            bekannt = True
        elif any(Path(p).stem == name for p in neu):
            bekannt = True
        else:
            try:
                spec = importlib.util.find_spec(name)
                bekannt = spec is not None
            except (ImportError, ValueError):
                bekannt = False
        if not bekannt:
            fehler.append(f"Unbekanntes Modul: {name}")

    return fehler


# Welle S81 (Kit-BL-591): Nach einer leeren Antwort sagt die Wiederholung, warum sie leer blieb. Denkstufe low half im
# Feld nicht: Auch dann rechnete das Modell 14 000 bis 22 000 Token lang Stellungen nach.
LEER_SATZ = ("Antwort leer: Du hast nachgerechnet, bis die Antwort abbrach, und nichts geschrieben. Rechne keine "
             "Stellung und keinen Ablauf im Kopf durch: Nimm die kleinste Eingabe, die den Fall zeigt, und lass den "
             "Test die Vorbedingung mit der Funktion des Programms prüfen; nimmt die Funktion den Zustand, mit dem sie "
             "beginnt, gib ihn ihr, statt den Weg dahin zu spielen (Kit-BL-593); trägt ein vorhandener Test unter "
             "DATEIEN einen passenden Zustand, nimm ihn von dort (Kit-BL-599). Schreib jetzt den Test (Kit-BL-591)")


# Welle S82 (Kit-BL-598): die Grenze des Denkens für den Testschreiber, in Stücken des Stroms (rund Token). Im Feld
# dachten gelöste Tests 2 400 bis 12 000 Token, leere Antworten kamen nach 8 700 bis 28 000; bei rund 55 Token je
# Sekunde endet ein Ausreißer so nach gut vier Minuten statt nach bis zu zehn.
DENKGRENZE = 14000


def _summen(versuche, prompt_token, ausgabe_token, denk_token, einlesen_s, erzeugen_s):
    return {"versuche": versuche, "prompt_token": prompt_token, "ausgabe_token": ausgabe_token,
            "denk_token": denk_token, "einlesen_s": einlesen_s, "erzeugen_s": erzeugen_s}


def _abgelehnt(gruende):
    """Die Gründe der abgelehnten Versuche als ein Satz fürs Protokoll und das Terminal (Welle S102, Kit-BL-586), sonst
    leer: Bis dahin stand dort nur „Versuch 3: ok“, und niemand sah, ob die Zeit nötig war."""
    return "abgelehnt: " + "; ".join(f"Versuch {n}, {grund}" for n, grund in enumerate(gruende, 1)) if gruende else ""


def start_ohne_seite(wurzel, auftrag, stand=None):
    """Welle S105 (Kit-BL-722): (Modul, Seite), wenn die Stufe das Modul schreibt, das eine Seite lädt (src/main.js), und
    es die Seite schon gibt; sonst None. Dann lädt der Abnahmetest die Seite (seite_fehler)."""
    if _stack(wurzel) != "js":
        return None
    eigene = [Path(p).as_posix() for p in list(auftrag.aendern) + list(auftrag.neu)]
    return next(((m, s) for s, module in _seiten_js(Path(wurzel), stand or {}).items() for m in module if m in eigene), None)


def seite_fehler(test, start):
    """Welle S105 (Kit-BL-722): der Grund, wenn der Test zum Start einer Seite sie nicht lädt. In der Probe verglich er
    src/main.js als Text, Zeile für Zeile, und war grün, während die Seite leer blieb."""
    if start is None or re.search(r"(?m)^[^#\n]*\bim_seite\(", test):
        return []
    modul, seite = start
    return [f"kein Test lädt die Seite, und {modul} tut nur dort etwas: Prüf mit im_seite(\"{seite}\") und lauf.text(…), "
            f"was der Mensch gleich nach dem Laden sieht, und mit ereignisse=[…], was nach einem Handgriff dasteht; {modul} "
            "nie als Text lesen (Kit-BL-722)"]


def test_schreiben(url, modell, anfrage, aufgabe=None, wurzel=None, neu=(), gegenleser=AUFTRAG_GEGENLESER, pruefen=None,
                   teile=(), start=None):
    """Bis zu drei Versuche; K25 (BL-34): nach einer leeren oder abgeschnittenen Antwort fragt der nächste mit
    Denkstufe low, nach zweien in Folge mit teile je Teil einmal (der Text des Teils am Ende), und die Tests der
    Teile werden eine Datei (tests_zusammen). Bleibt dort ein Teil unbrauchbar, endet es mit zu_lang. Seit Welle S82
    (Kit-BL-598) denkt der Testschreiber höchstens DENKGRENZE Stücke lang (lmrest.denkgrenze, der Gegenleser ohne
    Grenze); ein Abbruch dort zählt wie eine leere Antwort, und die Wiederholung trägt LEER_SATZ. Ist auch der dritte
    Versuch unbrauchbar und stand zuletzt nur ein Einwand gegen einzelne Testfunktionen eines Abnahmetests, gilt er
    ohne sie (ohne_tests, Welle S92, Kit-BL-644); weg nennt sie. gruende (Welle S102, Kit-BL-586) nennt je abgelehntem
    Versuch, woran es lag: Form, Gegenleser, Probe oder eine unbrauchbare Antwort."""
    summen = _summen(0, 0, 0, 0, 0.0, 0.0)
    text, fehler, meldung, leer, zu_lang = None, [], anfrage, 0, False
    strittig, weg = None, []  # der letzte Test, gegen den nur Einwände stehen, und sie
    gruende = []
    wer = ""  # Welle S105 (Kit-BL-714): das Modell, das antwortete; geladen ist oft ein anderer Eintrag als gewünscht

    def ablehnen(stelle, liste):
        satz = " ".join(str(liste[0]).split()) if liste else ""
        gruende.append(f"{stelle}: {satz[:157] + ' …' if len(satz) > 160 else satz}")

    def zaehle(erg):
        nonlocal wer
        wer = getattr(erg, "modell", "") or wer
        for name in ("prompt_token", "ausgabe_token", "denk_token", "einlesen_s", "erzeugen_s"):
            summen[name] += getattr(erg, name) if erg is not None else 0

    def frage(inhalt, denkstufe, grenze=None):
        try:
            with lmrest.denkgrenze(grenze):  # Welle S82 (Kit-BL-598): nur der Testschreiber, nicht der Gegenleser
                return openrouter.auftrag(url, modell, inhalt, max_tokens=bauauftrag.max_tokens(inhalt, modell),
                                          denkstufe=denkstufe)
        except lmrest.ServerNichtErreichbar as e:
            # HM-75: Server weg ist kein Versuch, abnahme_lokal macht Exit 4 daraus; HM-84: die Summen reisen mit.
            e.summen = dict(summen)
            raise

    for _ in range(3):
        in_teilen = leer >= 2 and bool(teile)
        try:
            if in_teilen:
                stuecke = []
                for teil in teile:
                    erg = frage(meldung + teil, "low", DENKGRENZE)
                    zaehle(erg)
                    stuecke.append(test_text(erg.text))
                antwort = tests_zusammen(stuecke).strip()
            else:
                erg = frage(meldung, "low" if leer else "medium", DENKGRENZE)
                zaehle(erg)
                antwort = erg.text.strip()
        except lmrest.AntwortUnbrauchbar as e:
            summen["versuche"] += 1
            zaehle(getattr(e, "ergebnis", None))
            if in_teilen:
                fehler, zu_lang = ["Antwort unbrauchbar, auch in Teilen"], True
                break
            leer = leer + 1 if getattr(e, "ergebnis", None) is not None else 0
            fehler = ["Antwort unbrauchbar"]
            ablehnen("Antwort unbrauchbar", [e])
            leer_oder_lang = str(e) == "leere Antwort" or str(e).startswith(lmrest.GRENZ_ANFANG)  # Kit-BL-598
            meldung = bauauftrag.wiederholung_menschen(anfrage, "", [LEER_SATZ] if leer_oder_lang else fehler, modell)
            continue
        summen["versuche"] += 1
        leer = 0
        test = ohne_paket(test_text(antwort))  # Welle S61 (Kit-BL-547)
        test, _ = selbstpruefung.schreibweise_richten(test, anfrage)  # Welle S93 (Kit-BL-665)
        if wurzel is not None:  # Welle S63 (Kit-BL-550): ohne pythonpath im Projekt setzt der Test den Pfad selbst
            test = mit_suchpfad(test, wurzel, _testdatei(anfrage), neu)
        fehler = [syntax_satz(test) if f == "Syntax" else f for f in testfehler(test)]  # Welle S47 (Kit-BL-498)

        if not fehler and wurzel is not None:
            test, falsche = brueckennamen.richten(test, wurzel)  # Welle S93 (Kit-BL-661)
            fehler = importfehler(test, wurzel, neu) + falsche + farbfehler(test)

        if not fehler and wurzel is not None:  # Welle S69 (Kit-BL-566): keine erfundenen Felder eines Dienstes
            fehler = dienstfelder.fehler(test, wurzel, anfrage)
        fehler = fehler or seite_fehler(test, start)
        stelle = "Form"

        if not fehler and aufgabe is not None:
            stelle = "Gegenleser"
            for denkstufe in ("medium", "low"):  # Welle S98 (Kit-BL-698): ohne Antwort noch einmal, dann ohne ihn
                try:
                    geg = frage(anfrage_gegenleser(aufgabe, test, gegenleser), denkstufe)
                except lmrest.AntwortUnbrauchbar as e:
                    zaehle(getattr(e, "ergebnis", None))
                    continue
                zaehle(geg)
                fehler = einwaende(geg.text, test, aufgabe)
                if fehler and gegenleser is AUFTRAG_GEGENLESER:
                    strittig = test, fehler
                break

        # K22: die Prüfung nach dem Gegenleser, etwa ob der Test an einer Prüfung rot ist; ein Grund heißt neu schreiben
        if not fehler and pruefen is not None:
            stelle, fehler = "Probe", pruefen(test)

        if not fehler:
            text = test
            break

        ablehnen(stelle, fehler)
        meldung = bauauftrag.wiederholung_menschen(anfrage, antwort, fehler, modell)

    if text is None and strittig:
        rest, namen = ohne_tests(*strittig)
        if rest is not None and not (testfehler(rest) or pruefen is not None and pruefen(rest)):
            text, weg, fehler, zu_lang = rest, namen, [], False
    ergebnis = {"text": text, "fehler": fehler, **summen}
    if zu_lang:
        ergebnis["zu_lang"] = True
    if weg:
        ergebnis["weg"] = weg
    if gruende:
        ergebnis["gruende"] = gruende
    if wer:
        ergebnis["modell"] = wer
    return ergebnis


def _protokoll_zeile(notizen_pfad, plan, stufe, modell, code, fehler, sekunden, laden_s, erg, hinweis=""):
    ergebnis = "ok" if code == 0 else "fehler"
    grund = "; ".join(fehler) if code != 0 else hinweis
    if erg is not None:
        versuch = erg["versuche"]
        prompt_token = erg["prompt_token"]
        ausgabe_token = erg["ausgabe_token"]
        denk_token = erg["denk_token"]
        einlesen_s = erg["einlesen_s"]
        erzeugen_s = erg["erzeugen_s"]
    else:
        versuch = None
        prompt_token = None
        ausgabe_token = None
        denk_token = None
        einlesen_s = None
        erzeugen_s = None
    protokoll.anhaengen(notizen_pfad,
                        art="aushaertung",
                        quelle=f"{plan}#stufe-{stufe}",
                        modell=(erg or {}).get("modell") or modell,
                        ergebnis=ergebnis,
                        grund=grund,
                        exit=code,
                        sekunden=sekunden,
                        laden_s=laden_s,
                        versuch=versuch,
                        prompt_token=prompt_token,
                        ausgabe_token=ausgabe_token,
                        denk_token=denk_token,
                        einlesen_s=einlesen_s,
                        erzeugen_s=erzeugen_s)


def _wissen(wurzel, aufgabe):
    """Die Karten für den Testschreiber (Welle S10a, BL-400) als Teil der Anfrage: die Karte zu den Tests immer, dazu
    die passenden nach den Stichworten der Aufgabe, höchstens wissen.HOECHSTENS (wissen.auswahl mit pflicht). Leer
    ohne Karten der Sprache, bei einem Stack ohne Sprache (dart) oder wenn werkbank.toml oder ein Index nicht
    passt — das melden bau und plan."""
    try:
        sprache = wege.sprache(wege.stack(wurzel))
        if sprache is None:
            return ""
        karten = wissen.auswahl(sprache.name, "", aufgabe, pflicht=("tests.md",))
        # Welle S98 (Kit-BL-698): Der Test ist Python; die übrigen Karten zeigen nur Dart, seit S112 ebenso PowerShell
        if sprache.name in ("flutter", "pwsh"):
            karten = karten[:1]
    except (wege.WegFalsch, wissen.WissenFalsch):
        return ""
    return wissen.abschnitt(karten, sprache.name, wissen.praefix(wurzel)).lstrip("\n") + "\n" if karten else ""


def _anfragen(wurzel, plan, stufe, vorlage, zusatz, modell, stand, **plantext):
    """Was abnahme_lokal fragt, je fehlenden Abnahmetest der Stufe: (Bauauftrag, neue Module früherer Stufen, fehlende
    Tests, Anfragen, Modelle). Mit text statt der Datei des Plans (bauauftrag.lies; Welle S96)."""
    auftrag = bauauftrag.lies(wurzel, plan, stufe, **plantext)

    # HM-244: Module, die eine frühere Stufe desselben Plans neu anlegt, gelten als bekannt
    fruehere_neu = []
    for s in range(1, stufe):
        try:
            fruehere_neu.extend(bauauftrag.lies(wurzel, plan, s, **plantext).neu)
        except Exception:
            pass

    fehlend = [a for a in auftrag.abnahme if not (wurzel / a.quelle).exists()]
    zusatz = _wissen(wurzel, auftrag.aufgabe) + zusatz  # Welle S10a: die Karten vor dem Zusatz einer Runde
    if vorlage is AUFTRAG_TEST and _stack(wurzel) == "flutter":  # Welle S92 (Kit-BL-396)
        zusatz = app_satz(wurzel, auftrag, stand) + zusatz

    anfragen = []
    modelle = []
    if not fehlend:
        return auftrag, fruehere_neu, fehlend, anfragen, modelle
    # Welle S82 (Kit-BL-594): beim Stack js die Module, die die Datei der Stufe lädt, zum Nachlesen dazu
    # Welle S82 (Kit-BL-599): dazu die vorhandenen Tests derselben Funktionen, mit Zuständen, die das Programm prüfte
    # Welle S84a: auch PHP; Welle S92: auch Flutter; Welle S110: auch PowerShell
    gelesen = {"js": gelesene_js, "php": gelesene_php, "flutter": gelesene_dart,
               "pwsh": gelesene_pwsh}.get(_stack(wurzel))
    dazu = (gelesen(wurzel, auftrag, stand) + vorhandene_tests_js(wurzel, auftrag)) if gelesen else []

    def passend(anfrage):
        gewaehlt = bauauftrag.modell_fuer(anfrage) if modell is None else modell
        if gewaehlt is None or (modell is not None and not bauauftrag.passt(anfrage, modell)):
            return None
        return gewaehlt

    for a in fehlend:
        weiter = {"lesen": dazu} if dazu else {}  # ohne Module der Aufruf wie vor Welle S82
        anfrage = anfrage_test(wurzel, auftrag, a.ziel, vorlage_fuer(wurzel, vorlage), zusatz, stand, **weiter)
        gewaehlt = passend(anfrage) if anfrage is not None else None
        if gewaehlt is None and dazu:  # zu groß mit den Modulen: ohne sie, wie vor Welle S82
            anfrage = anfrage_test(wurzel, auftrag, a.ziel, vorlage_fuer(wurzel, vorlage), zusatz, stand)
            gewaehlt = passend(anfrage) if anfrage is not None else None
        if anfrage is None or gewaehlt is None:
            raise bauauftrag.AuftragFalsch("Anfrage zu groß: " + a.quelle)
        anfragen.append(anfrage)
        modelle.append(gewaehlt)
    return auftrag, fruehere_neu, fehlend, anfragen, modelle


def voraus(betrieb, url, wurzel, plan, stufe, text, zusatz="", modell=None, stand=None):
    """Welle S96 (Kit-BL-694): fragt im Voraus (zugleich.Betrieb), was abnahme_lokal für diese Stufe fragen wird: den
    Testschreiber, seinen Gegenleser und die Versuche danach. text ist der Plan, der noch nicht geschrieben sein muss.
    Geschrieben wird nichts; passt die Anfrage nicht, meldet es abnahme_lokal."""
    try:
        auftrag, fruehere_neu, fehlend, anfragen, modelle = _anfragen(wurzel, plan, stufe, AUFTRAG_TEST, zusatz, modell,
                                                                      stand, text=text)
    except bauauftrag.AuftragFalsch:
        return
    for a, anfrage, gewaehlt in zip(fehlend, anfragen, modelle):
        betrieb.voraus(f"Test für Stufe {stufe}" + (f" ({Path(a.ziel).name})" if len(fehlend) > 1 else ""), anfrage,
                       lambda anfrage=anfrage, gewaehlt=gewaehlt: test_schreiben(
                           url, gewaehlt, anfrage, aufgabe=auftrag.aufgabe, wurzel=wurzel,
                           neu=list(auftrag.neu) + fruehere_neu), stufe)


def abnahme_lokal(wurzel, plan, stufe, vorlage=AUFTRAG_TEST, gegenleser=AUFTRAG_GEGENLESER, pruefen=None,
                  zusatz="", teile=(), modell=None, stand=None):
    """Schreibt je fehlenden Abnahmetest der Stufe einen Test mit dem lokalen Modell (K13). Ohne modell wählt
    bauauftrag.modell_fuer nach Größe; mit modell schreibt dieses, und passt die Anfrage nicht in sein
    Fenster: AuftragFalsch (K31, der Architekt im Loop nimmt das 72K). stand geht an anfrage_test (Welle S11b)."""
    auftrag, fruehere_neu, fehlend, anfragen, modelle = _anfragen(wurzel, plan, stufe, vorlage, zusatz, modell, stand)
    if not fehlend:
        return {"code": 0, "geschrieben": [], "uebersprungen": [], "fehler": []}

    url = os.environ.get("WERKBANK_URL", lmsteuerung.VORGABE_URL)
    notizen_pfad = Path(os.environ.get("WERKBANK_NOTIZEN", "notizen"))

    geschriebene = []
    uebersprungen = []
    weg = []
    code = 0
    fehler = []
    sitzung = None

    try:
        with openrouter.sitzung(url, wurzel) as sitzung:
            for i, a in enumerate(fehlend):
                t0 = time.time()
                laden_s = None
                erg = None
                abbruch = False

                try:
                    laden_s = sitzung.modell(modelle[i])
                    start = start_ohne_seite(wurzel, auftrag, stand)
                    erg = test_schreiben(url, modelle[i], anfragen[i], aufgabe=auftrag.aufgabe,
                                         wurzel=wurzel, neu=list(auftrag.neu) + fruehere_neu, gegenleser=gegenleser, pruefen=pruefen,
                                         teile=teile, **({"start": start} if start else {}))
                except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as e:
                    code = 4
                    fehler = [str(e)]
                    erg = getattr(e, "summen", None)
                    abbruch = True
                except KeyboardInterrupt:
                    sitzung.abbruch()
                    code = 130
                    fehler = ["abgebrochen (Strg+C)"]
                    abbruch = True

                sekunden = time.time() - t0

                if abbruch:
                    _protokoll_zeile(notizen_pfad, plan, stufe, modelle[i], code,
                                    fehler, sekunden, laden_s, erg)
                    break

                if erg["text"]:
                    pfad = wurzel / a.quelle
                    pfad.parent.mkdir(parents=True, exist_ok=True)
                    try:
                        with open(pfad, "x", encoding="utf-8", newline="\n") as f:
                            f.write(erg["text"])
                    except FileExistsError:
                        # HM-78: Quelle entstand im Lauf; "x" schützt sie, wir melden es
                        uebersprungen.append(a.quelle)
                        _protokoll_zeile(notizen_pfad, plan, stufe, modelle[i], 0,
                                        [], sekunden, laden_s, erg,
                                        hinweis="übersprungen, schon vorhanden: " + a.quelle)
                        continue
                    geschriebene.append(a.quelle)
                    weg += erg.get("weg", [])
                    _protokoll_zeile(notizen_pfad, plan, stufe, modelle[i], 0,
                                    [], sekunden, laden_s, erg, hinweis=" ".join(t for t in (
                                        ohne_satz(erg.get("weg", [])), _abgelehnt(erg.get("gruende", []))) if t))
                else:
                    code = 7 if erg.get("zu_lang") else 6
                    fehler = erg["fehler"]
                    _protokoll_zeile(notizen_pfad, plan, stufe, modelle[i], code,
                                    fehler, sekunden, laden_s, erg)
                    break
    except lmsteuerung.LmStudioFehler as e:
        # HM-74: Sperre belegt / nicht erreichbar kommt aus Sitzung.__enter__
        code = 4
        fehler = [str(e)]
        _protokoll_zeile(notizen_pfad, plan, stufe, modelle[0], code,
                         fehler, 0.0, None, None)
    except KeyboardInterrupt:
        if sitzung is not None:
            sitzung.abbruch()
        code = 130
        fehler = ["abgebrochen (Strg+C)"]

    return {"code": code, "geschrieben": geschriebene, "uebersprungen": uebersprungen, "fehler": fehler,
            **({"weg": weg} if weg else {})}


def ohne_satz(weg):
    """Welle S92 (Kit-BL-644): der Satz zu den Testfunktionen, die ein Abnahmetest nicht bekam; leer ohne sie."""
    return f"ohne {', '.join(weg)}: Der Einwand dagegen blieb nach drei Versuchen (Kit-BL-644)" if weg else ""
