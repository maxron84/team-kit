#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (die Werkbank des local kit, von beiden Bahnen gerufen)
"""Werkbank: das lokale Modell baut eine Stufe (Skizze H, Welle S5a).

Uebernommen aus `Feld H` (Stand 5a1631c), Verbgruppe (a): der Bau samt
Modellzugang (Welle S5a), (b): die Pruefrollen Harry, Marv, Frank und Axel
(Welle S5b), (c): der Architekt mit plan, aushaertung und abschluss
(Welle S5c), (d): die Werkzeuge rund ums Modell — notiz, textmass,
ausschau, interview, stresstest, benchmark, durchsicht — samt Messstand
(Welle S5d), und der Berater mit dem Vermittler, ohne Kaefig (Welle S7;
der Kaefig bleibt in `Feld H`, Entscheid des Owners), seit Welle S9a mit dem Wissen je Sprache (wissen.py, Verb
wissen: Karten, die Berater und Planer nachschlagen, Kit-BL-397). Gerufen wird die Werkbank
vom Kit ueber die Naht (`TEAM_PROGRAMM_BAU`, `programmstufe.py fahren`) oder
von Hand aus der Wurzel des Projekts.
"""

import argparse
import contextlib
import os
import re
import signal
import sys
import time
from pathlib import Path

import abschluss
import absturzprobe
import aushaertung
import ausschau
import axel
import bau
import benchmark
import berater_terminal
import consultant
import datenbank
import diagramm
import doppel
import durchsicht
import einstellungen
import fakten
import flutterapp
import flutterhandy
import frank
import frankfix
import handabnahme
import interview
import kitpfade
import langlauf
import legacy
import leitfaden
import lmrest
import lmsteuerung
import netz
import notiz
import openrouter
import ordnen
import planer
import probe
import spezialist
import stand
import stresstest
import strom
import sweep
import textmass
import wissen
from modellwahl import Abgelehnt, waehle

PROGRAMM = "werkbank"

EXIT_OK = 0
EXIT_PROGRAMMFEHLER = 1
EXIT_AUFRUF = 2
EXIT_EINGABE_ABGELEHNT = 3
EXIT_LMSTUDIO = 4
EXIT_ANTWORT_UNBRAUCHBAR = 5
EXIT_UEBERGABE = bau.EXIT_UEBERGABE
EXIT_OFFEN = aushaertung.EXIT_OFFEN  # 7: offen, an den Menschen; architekt.sh meldet 46 (Welle S24)
EXIT_ABGEBROCHEN = 130


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        sys.stderr.write(f"{PROGRAMM}: {message}\n")
        sys.exit(EXIT_AUFRUF)


HILFE_ENDE = """Verben:
  notiz <datei> [<datei> ...]   Notiz zu jeder Datei in den Notizordner schreiben
  notiz --alle                  Notiz zu jeder Datei unter dem Eingang ohne aktuelle Notiz
                                (versteckte Dateien und Ordner uebergangen; erst die
                                Ablehnungen, dann nach Modell gruppiert; am Ende Zusammenfassung)
  bau <plan> <stufe>            Stufe <stufe> des Plans vom lokalen Modell bauen lassen
  bau <plan> <stufe> --trocken  nur Schaetzung und Auftrag zeigen, nichts senden, nichts aendern
                                Ziel ist das Git-Repo des aktuellen Ordners (aus dessen Wurzel
                                aufrufen, <plan> relativ dazu); ein Commit je gebauter Stufe.
                                Exit 6: nicht gruen nach allen Versuchen oder Commit abgelehnt;
                                Baum und Index sind dann wie vorher (Uebergabe an den Menschen).
                                Exit 7: Antwort auch in Teilen leer oder abgeschnitten (ein Teil je
                                Zeile funktion: im bauauftrag); Baum und Index wie bei Exit 6
                                Vor den Abnahmetests prueft bau jede geaenderte Datei: .sh mit bash -n, dazu
                                die Mindestqualitaet (shellcheck fuer .sh, ruff fuer .py, feste Regeln der
                                Werkbank); nur was die Aenderung neu bringt, zaehlt als gescheiterter Versuch,
                                das Modell bekommt die Befunde; fehlt das Werkzeug, sagt es das Log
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
                                Machte Franks Fix einen Abnahmetest rot, der woertlich den Auftrag
                                prueft, gilt der Auftrag: Der Test ist nie die Ursache (Welle S88)
                                Ist Franks Test ohne Aenderung gruen, fragt Axel nach Doppel, Test oder
                                Fund; bei einem Doppel Status "ueberholt (Doppel von HM-<n>, AX-<n>)"
                                Exit 3: Fund, Status, Baum oder Werkzeug nicht in Ordnung
                                Exit 4: LM Studio nicht erreichbar
                                Exit 7: auch in Teilen ohne Antwort, oder zweimal keine Akte in Form
                                (Antwort im Notizordner); an den Menschen, der Status bleibt (Welle S98)
  frankfix [--verwerfen <notiz oder HM-n>] [--geprueft <notiz>]
                                Ein Frank-Fix ohne Kaskade (Welle S64): je Fehler aus
                                <Plan-Ordner>/frankfix.md (Aus: <notiz> einer Vermutung, oder Gemeldet:
                                <Satz des Menschen> mit einem Block ### wie bei Harry und Marv und der
                                Zeile Ort des Fixes) der Fund im Beutebuch, sein Reproducer-Test (rot
                                ohne Fix, sonst kein Fund) und der Fix von Frank lokal; scheitert Frank,
                                Axel und Frank noch einmal. Erledigtes verschwindet aus der Datei, zum
                                Schluss die Datei. Rot: <Testdatei> statt eines Blocks (Welle S105):
                                Tests, die ohne eine Kaskade rot sind; Frank behebt den Code dazu.
                                Test anpassen: <Testdatei> stattdessen, wenn das Programm mit Absicht
                                anders ist: Das Modell schreibt die roten Faelle auf das um, was heute
                                gilt, so streng wie vorher; der Code bleibt.
                                --verwerfen <notiz>: Der Mensch verfolgt die
                                Vermutung nicht weiter; stand nennt sie dann nicht mehr. Mit HM-<n>
                                ebenso ein offener Fund: Status "ueberholt", aus der Datei, ein Commit.
                                --geprueft <notiz>: Ausprobiert, ihr Fehler zeigt sich nicht (Welle
                                S67); stand nennt sie dann nicht mehr. Nennt Axel einen Test als
                                Ursache und gibt der Mensch ihn frei (Welle S70): Fund: HM-<n>, darunter
                                Geaenderte Datei: <Pfad>; Frank passt den Test mit dem Fix an, nur die
                                Faelle, die der Fix rot macht
                                Exit 2: falsch aufgerufen oder keine Datei
                                Exit 3: Datei, Notiz, Block oder Baum nicht in Ordnung
                                Exit 4: LM Studio nicht erreichbar
                                Exit 6: ein Fehler ohne roten Test oder nicht behoben
  plan <auftrag>                Architekt im Loop: das Modell schreibt aus dem Auftrag
                                <Plan-Ordner>/team-kaskade-<N>-<name>/auftrag.md den Plan daneben,
                                Schritt fuer Schritt (Schnitt der Stufen, Vorlage je Stufe, Fokus),
                                danach je Stufe den Abnahmetest; aus der Wurzel des Projekts
                                aufrufen, danach architekt aushaertung <plan>
                                Exit 3: Auftrag falsch oder Anfrage zu gross
                                Exit 4: LM Studio nicht erreichbar oder Sperre belegt
                                Exit 6: eine Antwort nach drei Versuchen nicht in Form, oder auch
                                nach zwei Runden rot
                                Exit 7: offen: der Auftrag verlangt eine neue Testdatei, Stufe 1 bringt
                                nichts Neues, oder die Vorlage macht einen vorhandenen Test rot, den der
                                Auftrag nicht nennt; nennt er ihn, passt plan ihn an (Welle S29)
  aushaertung <plan> [--lokal] [--entfernt]
                                Plan einer Kaskade pruefen und die Scharfschalt-Sequenz des Kits
                                schreiben (<planstamm>/sequenz.md, daneben ihr Skript sequenz.sh,
                                unter Windows sequenz.ps1, fuer einen Befehl); mit --lokal schreibt das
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
  textmass [<datei> ...] [--seit <commit>]
                                Textmass des Wissens: Token je Datei gegen die Grenze, Woerter
                                je Satz; ohne Datei alle versionierten .md-Dateien; --seit zeigt
                                das Wachstum seit <commit>. Kuerzt nie, schreibt nichts.
                                Exit 3: Eingabe abgelehnt (Datei fehlt, Stand unbekannt)
                                Exit 7: Hinweise (zu lang)
                                Exit 130: abgebrochen (Strg+C)
  ausschau                      neue Modelle bei Hugging Face und OpenRouter suchen, je Art eine
                                Suche (Sprache, Embedding, Decision); schreibt nur Fakten in den
                                Notizordner unter ausschau/, nur was ganz auf die 5080 passt (Grenze
                                im Bericht), laedt nichts herunter.
                                werkbank.toml [ausschau]: tage (Vorgabe 30), je_suche (30)
                                Exit 2: Notizordner und Eingang ueberlappen
                                Exit 3: [ausschau] falsch
                                Exit 4: Quelle nicht erreichbar
  interview                     Interview zum Techstack: legt <Plan-Ordner>/techstack.md mit Fragen
                                an, empfiehlt nach festen Regeln (Zielplattform, Kenntnis mal Gewicht,
                                was die Werkbank traegt) und traegt den Entscheid in werkbank.toml
                                ein (Tabelle [techstack]); aus der Wurzel des Projekts aufrufen
                                Exit 3: Antwort, Entscheid oder werkbank.toml nicht in Ordnung
                                Exit 7: Fragen oder Entscheid offen
  stresstest [<komponente> ...] [--minuten <n>]
                                Stresstest der Maschine, Vorgabe 20 Minuten, nach Gewicht verteilt
                                auf karte, prozessor, speicher, platte und misch (ohne Namen alle):
                                Lage vorab, nvidia-smi im Hintergrund, Urteil gruen oder rot je
                                Pruefung, Bericht im Notizordner unter stresstest/, Verlauf der
                                Maschine in ~/.werkbank/stresstest.jsonl (Massstab: der erste Lauf)
  stresstest lage               nur die Lage, ohne Last (unter einer Minute)
  stresstest fenster            nicht in der Werkbank des Kits: Die Fenster-Messung braucht das
                                Python-Paket von LM Studio, Windows und ein festes Modell. Ein Projekt
                                mit eigenem pruefstand/fenster.py und pruefstand/.venv faehrt sie dort
                                werkbank.toml [stresstest]: abfall_prozent (10), geteilt_gb (1),
                                hwinfo (CSV von HWiNFO64, leer heisst ohne)
                                Exit 3: Komponente, Minuten oder [stresstest] nicht in Ordnung, oder
                                fenster ohne Pruefstand
                                Exit 4: LM Studio nicht erreichbar oder Sperre belegt
                                Exit 6: rot
  benchmark kurz|lang [<modell> ...]
                                Benchmark: kurz 18 Aufgaben, je Benchmark die ersten drei der
                                Stichprobe aus K5, lang alle 120; jedes Modell loest jede Aufgabe allein
                                (bau mit WERKBANK_MODELL); ohne Namen turbo und 72k, sonst Schluessel aus
                                LM Studio, das Fenster von dort. Bericht je Modell im Notizordner unter
                                benchmark/: geloest, Zeit, Token, leere und abgeschnittene Antworten, Wh
                                und Cent je geloeste Aufgabe; Verlauf in ~/.werkbank/benchmark.jsonl, mit
                                Vergleich und den anderen Modellen; die Daten unter ~/.werkbank/benchmarks/
                                werkbank.toml [benchmark]: strompreis (0.35 Euro je kWh, nur die Karte)
                                Exit 3: Art, Modell, Messstand, Daten, [benchmark] nicht in Ordnung oder
                                ein Modell schon geladen
                                Exit 4: LM Studio nicht erreichbar oder Sperre belegt
  benchmark laden               laedt die Datensaetze der Benchmarks einmal je Maschine nach
                                ~/.werkbank/benchmarks/, nie ins Repo, und prueft jeden gegen seine
                                Pruefsumme; zwei gibt es nur als Parquet, die Umsetzung braucht einmalig
                                pyarrow (siehe team/werkbank/messstand/benchmarks_laden.py)
                                Exit 1: etwas fehlt oder weicht ab (Grund auf stderr)
  durchsicht                    Durchsicht des Codes: im Produktivcode, in den Tests und im weiteren
                                Code alte Namen, Funktionen, die kein Code aufruft (nennen Tests sie,
                                urteilt das lokale Modell: tot oder gebraucht), Tests mit Marke ("alt
                                oder neu", "vorher wie nachher"); Bericht im Notizordner unter durchsicht/
                                Exit 4: LM Studio nicht erreichbar
                                Exit 6: etwas gefunden
  durchsicht umbenennen         ersetzt jeden alten Namen durch den neuen (MODELL_TURBO, MODELL_GROSS,
                                GRENZE_TURBO_TOKEN, GRENZE_GROSS_TOKEN); committet nur, wenn jede Datei
                                kompiliert und die volle Suite gruen ist, sonst ist alles wie vorher
                                Exit 3: Baum nicht sauber oder ein Fund offen
                                Exit 6: rot, nichts geaendert
  consultant                    Berater in Cline: laedt das 72k (Server von LM Studio nur auf
                                127.0.0.1), startet den Vermittler auf 127.0.0.1:1235 und nennt die
                                Einstellungen fuer Cline (API Provider OpenAI Compatible, Base URL,
                                Model ID, Context Window Size); weichen Clines Einstellungen ab, je
                                eine Warnzeile, kein Abbruch; mit werkbank.toml [consultant] mitschnitt
                                = true haelt er jede Anfrage und Antwort im Notizordner unter
                                consultant/ fest (nur zur Entwicklung, die Vorlage hat die Tabelle
                                nicht); Ende mit Strg+C, danach raeumt die Werkbank auf wie bei jedem
                                Abbruch. Ohne Kaefig: Cline sieht, was VSCodium sieht
                                --entfernt (Zusatz fuer eine Maschine ohne GPU): kein LM Studio, kein
                                lokales Modell; der Vermittler reicht an OpenRouter weiter (Modell aus
                                werkbank.toml [openrouter], Schluessel aus OPENROUTER_API_KEY, nur
                                Anbieter ohne Speichern und Training); Clines Einstellungen bleiben;
                                nach Strg+C nennt er den Verbrauch laut Konto
                                Exit 1: Port belegt
                                Exit 3: [consultant] nicht in Ordnung; mit --entfernt auch Schluessel,
                                Rest oder Modell bei OpenRouter
                                Exit 4: mit --entfernt OpenRouter nicht erreichbar
                                Exit 4: LM Studio nicht erreichbar oder Sperre belegt
                                Sein Briefing fuer Cline: .clinerules/consultant.md (install --lokal
                                legt es, wenn es fehlt)
                                Fehlt er, startet ihn der Hook in Cline (.clinerules/hooks/), wenn das
                                Terminal des Projekts in tmux frei ist: er tippt diesen Befehl dort ein,
                                wie von Hand (Welle S28); sonst haelt Cline die Nachricht an
  verwerfen <auftrag>           Nimmt einen hinfaelligen Auftrag zurueck (Welle S44): den Ordner der
                                Kaskade samt Plan, solange keine Stufe gebaut und kein Doc da ist; ein
                                Commit nur dieser Pfade; Entwurf und Zeilen im Ledger bleiben
  verwerfen <plan>              Verwirft einen Plan, solange keine seiner Stufen gebaut ist, etwa nach
                                einem roten plan oder wenn er veraltet ist: die Datei des Plans,
                                <planstamm>/stufe-<n>/ und die Sequenz; was Git davon kennt, in einem
                                Commit (Welle S29). Der Auftrag und der Entwurf im Notizordner bleiben
                                Exit 1: nichts zu verwerfen oder schon gebaut; Exit 2: kein Plan
  einstellen [<name>=<wert> ...] [--laufendes] [--aus-cline] [--vorgabe]
                                Die Werkbank auf diesem Rechner (Welle S30): ohne Zusatz zeigt es Hoster
                                (lmstudio oder vllm), Adresse, Schluessel (nur ob einer gesetzt ist),
                                Modell und Turbo samt Fenster und woher; name=wert setzt, name= nimmt die
                                Vorgabe, jederzeit; gilt ab dem naechsten Aufruf, fuer jedes Projekt hier.
                                Die Datei liegt unter WERKBANK_HEIM (einstellungen.toml), nie im Repo, nur
                                fuer dich lesbar. Den Schluessel nie auf der Kommandozeile: einstellen
                                schluessel fragt ihn ab. Dazu, was in LM Studio gerade geladen ist und mit
                                welchem Fenster. --laufendes nimmt dieses Modell (Welle S96);
                                modell=<Name> ohne Fenster sucht das groesste, mit dem es ganz auf die
                                Karte passt, ebenso fenster=suchen und turbo_fenster=suchen (rund eine
                                Minute). --aus-cline nimmt Modell und Fenster aus Clines
                                Einstellungen (Act und Plan gleich), nur auf diesen Befehl; --vorgabe
                                loescht die Datei. Danach je Abweichung in Cline eine Zeile
                                Exit 3: Wert, Datei oder Clines Einstellungen nicht in Ordnung; nichts
                                geaendert. Ist die Datei nicht in Ordnung, endet jedes andere Verb mit
                                Exit 3 und dem Grund
  doppel HM-<n> [--setzen]      Beweis eines Doppels, ohne Modell: Franks Test laeuft in Kopien des
                                Stands; rot beim Auftrag, gruen seit einem Fix heisst behoben. Mit
                                --setzen der Status ueberholt und der Commit des Beutebuchs; Franks
                                Test kommt im selben Commit unter den Testordner, wenn die Suite mit ihm
                                in einer Kopie gruen ist und er nichts im Projekt anlegt (Welle S42)
  stand                         Gedaechtnisstuetze des Beraters, ohne Modell: Kaskade aus .ralph-plan,
                                Auftrag, Plan, Sequenz, gebaute Stufen, Fragen und Doc des Closeouts,
                                offene Funde, abweichende Kit-Dateien, Protokoll, Baum, der naechste
                                Schritt laut Briefing
  fahren                        Der Berater faehrt auf Freigabe des Menschen (Welle S37): Der laufende
                                Vermittler faehrt die Zeile, die stand nennt, in seinem Terminal, wie
                                von Hand (Strg+C haelt dort nur den Lauf an), und haelt die naechste
                                Anfrage des Beraters an, bis der Lauf endet; dann traegt sie Exit,
                                Verlauf und den naechsten Schritt. Freigabe heisst: die letzte Eingabe
                                des Menschen ist A oder ja (die Kaskade durch) oder B (ein Lauf) auf die
                                Frage aus stand. Nur unter Linux
                                Exit 3: ohne Freigabe, ohne Zeile, Baum nicht leer, ein Lauf laeuft
                                Exit 4: kein Vermittler mit S37 zu erreichen (die Zeile von Hand fahren)
  handabnahme [<N>]             Nach dem Closeout, ohne Modell (Welle S43): legt <Plan-Ordner>/kaskade-<N>-
                                handabnahme.md an (Vorgabe: die hoechste Kaskade mit Doc) und zeigt dem
                                Berater, was die Kaskaden seit der letzten Handabnahme zusagen und wie er
                                es dem Menschen vorlegt; der Mensch probiert aus und antwortet mit A
                                (passt), B (etwas stimmt nicht) oder C (spaeter). stand nennt sie als
                                Schritt 5, wenn die Kaskade den Produktivcode geaendert hat. Noch einmal
                                gerufen, prueft es die Schritte; in einem Projekt in PowerShell spielt es
                                sie dafuer in einer Kopie durch und sagt, wo etwas anderes dasteht
                                (Welle S117). Passen sie, macht es daraus den Leitfaden
      --schritte                Traegt die Schritte ein, die hinter dem Aufruf stehen, und prueft sie
                                gleich (Welle S121)
      --antwort [A|B|C]         Traegt die Antwort des Menschen ein, sein Satz steht hinter dem Aufruf,
                                und committet sie mit dem Diagramm (Welle S121)
                                Exit 2: keine Kaskade mit Doc, oder hinter dem Aufruf fehlt der Text
  leitfaden                     Fuer dich, jederzeit, ohne Modell (Welle S118): oeffnet den Leitfaden zum
                                Ausprobieren im Editor und zeigt ihn im Terminal: Schritt fuer Schritt, was
                                du tippst und was du dann siehst. Er liegt immer in
                                <Notizordner>/leitfaden.md; ist gerade nichts auszuprobieren, kommt der
                                letzte. WERKBANK_EDITOR nennt einen anderen Editor, aus oeffnet nichts
  legacy [<Datei>|<Wort>]       Das alte Projekt unter legacy/ lesen, ohne Modell und ohne Netz (Welle S120):
                                ohne Angabe der Ueberblick, mit einer Datei ihr Text in Stuecken, mit
                                backlog die alten Eintraege, mit einer Nummer (BL-31) einer davon ganz,
                                mit einem Wort die Stellen
  legacy holen <Ordner> [<Ordner des Produkts> ...] [--ja]
                                Holt aus einem alten Projekt das Produkt, Backlog, Plaene und Doku nach
                                legacy/ und committet es; Skripte, Rollen und Tests des Teams, Pakete und
                                Schluessel bleiben draussen. Ohne --ja zeigt es nur, was mitkaeme
                                Exit 3: kein altes Projekt da, schon eins, oder kein Produkt erkannt
  spezialist [design <Datei> | nimm <Nummer oder Bild.png>]
                                Ein anderes Modell fuer das, was das Hausmodell nicht kann (Welle S132). Der
                                erste zeichnet drei Entwuerfe einer Webseite: design nimmt den Auftrag des
                                Beraters, der Mensch waehlt im Browser, nimm fasst seine Wahl in Worte, fuer
                                den Auftrag der Kaskade. Ohne Angabe, was geht und was noch fehlt
                                Exit 3: nicht eingerichtet oder Auftrag nicht in Form, 4: LM Studio oder Netz,
                                6: kein brauchbarer Entwurf
  spezialist einrichten [--ja]  Laedt ComfyUI und das Zeichenmodell, rund 27 GB, nach ~/ComfyUI
                                (WERKBANK_COMFYUI nennt einen anderen Ordner)
  spezialist comfyui [<Nummer>] Fuer dich: ComfyUI im Browser mit demselben Modell, zum Zeichnen von Hand
  diagramm [<N>]                Das Diagramm des Programms, ohne Modell (Welle S58): schreibt
                                <Plan-Ordner>/diagramm.md aus dem Code, den Aufbau (Module, Aufrufe,
                                Datenbank, REST, Dateien) und die Kaskaden (Zusage, geaenderte Dateien),
                                und nennt, was seit dem committeten Diagramm neu ist (gruen). Die
                                Handabnahme schreibt es von selbst
                                Exit 2: keine Kaskade mit Doc
  suite                         Die volle Suite des Projekts, wie das T.E.A.M. sie faehrt (Welle S48): pytest
                                in einer Wegwerf-Kopie mit dem, was git kennt, wie plan und bau; was git
                                ignoriert (etwa Dateien, die das Programm beim Ausprobieren anlegt), sieht
                                sie nicht. Die Sequenz faehrt damit die volle Suite der Vollautomatik
                                Exit: der der Suite
  fakten <plan> [<antwort> [<teil>]] [--antwort <1 bis 6>]
                                Gedaechtnisstuetze des Beraters, ohne Modell: die Belege der ersten
                                offenen Antwort der Fragen-Datei (oder der genannten, 1 bis 6), was das
                                Briefing fuer sie verlangt und der Aufruf, der sie eintraegt; zuerst die
                                Zeile Kit-Meldungen dieser Kaskade, wenn sie offen ist; lange Belege in
                                Teilen, jeder nennt den Aufruf fuer den naechsten. Mit --antwort <1 bis 6>
                                traegt es den Text ein, der hinter dem Aufruf steht (Welle S121), und zeigt
                                gleich die naechsten Belege; --antwort kit "keine" fuer die Kit-Meldungen
                                Exit 2: Aufruf, Plan oder Teil falsch, oder kein Text hinter --antwort
  wissen [<sprache> [<thema>]]  Wissen je Sprache, ohne Modell: so programmiert das Projekt in der Sprache;
                                deutsch sagt, wie es Texte fuer Menschen schreibt, web, was der Browser
                                schon mitbringt (nach MDN; Welle S131).
                                Ohne Angabe die Sprachen mit Karten, mit Sprache ihr Index (je Karte Thema,
                                Stichworte, Datei), mit Thema die Karte (Datei mit oder ohne .md oder das Thema);
                                erst der Index, dann eine Karte. plan legt hoechstens drei passende Karten in die
                                Anfrage nach der Vorlage, in einer Stufe im Browser eine davon aus web, dazu
                                eine fuer deutsche Texte, und nennt sie im Plan unter Annahmen
                                Exit 2: Aufruf falsch, Sprache oder Thema unbekannt (nennt, was es gibt)
                                Exit 3: ein Index ist nicht in Ordnung
  suche <woerter>               Suche im Netz fuer den Berater, ohne Modell (Welle S68): fragt DuckDuckGo
                                (die HTML-Seite, ohne Konto und Schluessel) und zeigt die Treffer, je
                                Titel, Adresse und einen Satz, ohne Anzeigen; zwischen zwei Suchen
                                mindestens 15 s Pause
                                Exit 2: ohne Woerter
                                Exit 3: keine Treffer
                                Exit 8: DuckDuckGo sperrt die Suche als Roboter, oder kein Netz
  doku <adresse> [<wort>]       Die Beispielantworten einer Seite der Doku, ohne Modell (Welle S68): je
                                Block mit JSON die Ueberschrift, der Abruf davor (etwa curl) und die
                                Antwort, Listen auf 2 Eintraege gekuerzt; dazu jeder Abruf ohne Antwort.
                                Mit einem Wort nur die Bloecke, die es nennen. Die ganze Seite als Text
                                legt es im Notizordner ab (doku/<host>/<pfad>.md)
                                Exit 2: Aufruf falsch
                                Exit 3: keine Beispielantwort auf der Seite (oder keine mit dem Wort)
                                Exit 8: kein Netz oder ein Fehler des Servers
  seite <seite> [<feld>=<wert> ...] [<seite> ...] [--ohne-datenbank]
                                Eine Seite in PHP aufrufen wie der Mensch im Browser, ohne Modell (Welle S90): in
                                einer Kopie, mit einer leeren Datenbank zum Wegwerfen; die des Menschen bleibt
                                unberuehrt. Mit Feldern schickt es das Formular der Seite ab und fuellt die
                                uebrigen Felder richtig aus; mehrere Seiten nacheinander teilen sich die
                                Datenbank. Zeigt Status, Text der Seite, was gespeichert ist, und einen Absturz
                                mit seinem Grund. So stellt der Berater einen gemeldeten Fehler nach, etwa:
                                werkbank.py seite /neu.php betrag=30000000
                                Exit 2: Aufruf falsch oder Seite unbekannt
                                Exit 3: PHP oder MariaDB fehlt
                                Exit 6: die Seite stuerzt ab
  absturzprobe                  Jede Seite in PHP aufrufen, jedes Formular mit extremen Eingaben, jede Seite ohne
                                Datenbank, ohne Modell (Welle S90): die Liste der Abstuerze, ohne etwas
                                einzutragen. Harry beginnt damit und traegt sie ein, und nach einem Frank-Fix
                                laeuft es von selbst. In Flutter bedient es die App (Welle S93): jeden Knopf, jedes
                                Feld, auch waehrend sie laedt, mit unlesbaren Daten und mit dem, was sie vor der
                                Kaskade speicherte. In JavaScript laedt es jede Seite wie ein Browser und bedient
                                sie (Welle S105): was beim Laden verschwindet, jeden Knopf, jedes Formular, auch
                                leer, und ob sie zeigt, was sie selbst und ihre Fassung von vor der Kaskade
                                gespeichert haben. Dazu sieht es sich jede Seite in Firefox an (Welle S122): in der
                                Breite von Handy, Tablet und PC, hell und dunkel
                                Exit 3: PHP, MariaDB oder Node fehlt, oder keine Seite; in Flutter: noch keine App
                                Exit 6: mindestens ein Absturz, oder eine Seite nimmt dieselbe Zahl nicht in
                                jeder ueblichen Schreibweise an (1234, 1234,00 und 1.234,00)
                                Exit 7: laeuft noch; nur ausserhalb eines Terminals, weil Cline einen Befehl des
                                Beraters nach 30 s beendet: denselben Befehl noch einmal fahren
  app [--web] [--breit] [--ohne-browser]
                                Die App eines Projekts in Flutter starten, ohne Modell (Welle S92): auf dem
                                virtuellen Handy, wenn eins laeuft, oder dem echten am Kabel, sonst im Browser, so
                                breit wie auf einem Handy (Welle S98), dort immer unter derselben Adresse; was die
                                App speichert, ist so beim naechsten Mal noch da. Legt vorher an, was dem Projekt
                                an Geruest fehlt. Tasten: r laedt nach einer Aenderung am Code neu, R startet von
                                vorn, Strg+C beendet. --web nimmt immer den Browser, --breit auch, dort im ganzen
                                Fenster, --ohne-browser zeigt nur die Adresse. Der Mensch faehrt es in seinem
                                eigenen Terminal
                                Exit 1: die App startet nicht, der Grund steht darueber
                                Exit 2: Aufruf falsch oder kein Projekt in Flutter
                                Exit 3: Flutter fehlt, oder src/main.dart gibt es noch nicht
                                Exit 46: an dich: kein Terminal; zeigt die Zeile fuer den Menschen
  android                       Bis zum virtuellen Handy, ohne Modell und ohne root (Welle S92): prueft, was fehlt
                                (Android Studio, seine Teile, die Lizenzen, die Beschleunigung, ein virtuelles
                                Handy), und nennt genau einen naechsten Schritt. Fehlt nichts mehr, startet es das
                                virtuelle Handy. Laedt nichts und nimmt keine Lizenz an: Das tut der Mensch
                                Exit 1: das virtuelle Handy startet nicht
                                Exit 2: Aufruf falsch oder kein Projekt in Flutter
                                Exit 3: Flutter fehlt
                                Exit 46: an dich: der Schritt, der da steht; danach derselbe Befehl
  handy                         Nachsehen, was auf dem Handy los ist, ohne Modell (Welle S94): was die App gerade
                                zeigt, als Text und als Bild (notizen/handy.png), und die Fehler, die sie dort
                                gemeldet hat, je mit der Stelle in src/. Sieht nur hin, startet nichts und tippt
                                nichts an; von anderen Apps liest es nichts
                                Exit 1: es laeuft kein Handy, oder die App ist nicht darauf
                                Exit 2: Aufruf falsch oder kein Projekt in Flutter
  strom [<cent>]                Was das lokale Team an Strom gekostet hat, ohne Modell (Welle S91): je Kaskade
                                und fuer die Gespraeche mit dem Berater Zeit, kWh und Cent, dazu die Summe.
                                Seit Welle S97 der ganze Rechner: Grafikkarte und Prozessor gemessen, der Rest
                                gerechnet. Mit einer Zahl, etwa strom 31 oder strom 31,5, setzt es vorher
                                den Preis je kWh in Cent fuer dieses Projekt (werkbank.toml, [benchmark]
                                strompreis, Vorgabe 0.35 Euro). strom steckdose 85: Ein Messgeraet an der
                                Steckdose zeigt gerade 85 Watt, und nichts laeuft; danach rechnet es den Rest
                                dieses Rechners genau (einstellen grundlast)
                                Exit 3: der Preis passt nicht, oder werkbank.toml ist nicht in Ordnung
  datenbank                     Die Datenbank zum Ausprobieren eines Projekts in PHP, ohne Modell und ohne
                                root (Welle S86): schreibt die Zugangsdaten nach einstellungen.ini und das SQL
                                fuer root nach einstellungen.sql (beide nie in git) und zeigt die eine Zeile,
                                die der Mensch selbst als root tippt (su -c oder sudo, je nach seinen Gruppen);
                                danach prueft es mit PHP die Verbindung. Ruft nie sudo oder su. Der Installer
                                faehrt es, sonst der Mensch in seinem eigenen Terminal
                                Exit 2: Aufruf falsch oder kein Projekt in PHP
                                Exit 3: MariaDB, PHP oder sein Treiber fehlt, oder MariaDB ist abgeschaltet (nennt
                                die Zeile zum Installieren oder Anschalten)
                                Exit 5: einstellungen.ini sieht anders aus, als es sie schreibt (loeschen, neu)
                                Exit 46: an dich: die Zeile als root tippen; dahinter prueft der Befehl
  datenbank zurueck [<name>]    Holt eine Sicherung der Daten zurueck (Welle S91), ohne name die neueste; was
                                bis dahin darin steht, sichert es vorher. bau sichert vor der ersten Stufe jeder
                                Kaskade nach notizen/datenbank/, die sechs neuesten bleiben. Braucht kein root
                                Exit 2: diese Sicherung gibt es nicht (nennt die, die es gibt)
                                Exit 3: noch keine Sicherung da, oder MariaDB laeuft nicht
  datenbank sichern             Sichert die Daten von Hand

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
  WERKBANK_URL      Basis der OpenAI-kompatiblen Schnittstelle, geht der Adresse aus einstellen vor
                    (die Adresse aus einstellen, sonst http://127.0.0.1:1234)
  WERKBANK_EINSTELLUNGEN  die Datei der Einstellungen (<WERKBANK_HEIM>/einstellungen.toml)
  WERKBANK_CLINE    Clines Einstellungen fuer einstellen und consultant (~/.cline/data/globalState.json)
  WERKBANK_LMS      Kommandozeile von LM Studio (lms aus dem PATH, sonst ~/.lmstudio/bin/lms)
  WERKBANK_MODELL   Modell fuer bau, fest in jedem Versuch, ohne Wechsel (leer: nach Groesse)
  WERKBANK_RAW      Eingang, nur lesen (raw)
  WERKBANK_NOTIZEN  Notizen und Protokoll (notizen)
  WERKBANK_PULS_S   Sekunden zwischen zwei Lebenszeichen des Modells auf dem Bildschirm, 0 schaltet sie ab (30)
  WERKBANK_BERATER_DENKSTUFE  Denkstufe des Beraters, wo Cline keine schickt: low, medium, high oder aus
                    (medium; nach einer leeren Antwort an der Grenze einmal low)
  WERKBANK_SPERRE   Sperrdatei, ein LM-Studio-Server pro Maschine (<Temp-Ordner>/werkbank-lmstudio.lock)
                    daneben die Zustandsdatei mit .json: welche Modelle die Werkbank geladen hat, und die
                    Sperre des Hooks in Cline mit .start
  WERKBANK_BERATER_PORT  der Port, den der Hook in Cline prueft (1235 wie der Vermittler; fuer die Tests)
  WERKBANK_TMUX     Aufruf von tmux fuer den Hook in Cline (tmux; die Tests geben einen eigenen Server an)
  WERKBANK_OHNE_TMUX  gesetzt: consultant zieht nicht in tmux um (Welle S59); dann startet Cline den
                    Berater nicht von selbst wieder
  WERKBANK_HOOK_WARTEN_S  so lange wartet der Hook in Cline, bis der Berater lauscht, den er gestartet hat (25)
  WERKBANK_STAND_OHNE_BEWEIS  gesetzt: stand rechnet keine Beweise in Kopien (so fragt der Vermittler fuer
                    fahren, Welle S37; leer)
  WERKBANK_HEIM     Daten der Maschine, nie im Repo: Verlaeufe, Datensaetze der Benchmarks,
                    Arbeitsordner des Messstands (~/.werkbank)
  WERKBANK_VERLAUF  Verlauf des Stresstests (<WERKBANK_HEIM>/stresstest.jsonl), daneben benchmark.jsonl
  WERKBANK_NVIDIA_SMI  nvidia-smi fuer den Messkern (nvidia-smi aus dem PATH)
  WERKBANK_ZUGLEICH  so viele Anfragen zugleich stellt die Werkbank dem Modell (3), wenn die Karte sie fasst;
                    1: eine nach der anderen, wie bis Welle S95
  WERKBANK_STROMZAEHLER  aus: strom misst nichts; sonst eine Datei mit dem Stand in Millijoule, in der ersten
                    Zeile die Karte, in der zweiten der Prozessor (leer: ihre Zaehler; fuer die Tests)
  WERKBANK_SHELLCHECK  shellcheck fuer die Mindestqualitaet in bau (shellcheck aus dem PATH)
  WERKBANK_RUFF     ruff fuer die Mindestqualitaet in bau (ruff aus dem PATH)
  WERKBANK_SUCHE_URL  Adresse der Suche fuer suche (https://html.duckduckgo.com/html/; fuer die Tests)
  WERKBANK_MARIADB_SOCKET  der Socket von MariaDB fuer datenbank (der erste, den es gibt, etwa
                    /run/mysqld/mysqld.sock; die Tests zeigen ins Leere oder auf einen eigenen Server)
  OPENROUTER_API_KEY  Schluessel fuer OpenRouter, nur fuer bau --entfernt, consultant --entfernt und
                      openrouter (keiner)
  WERKBANK_OPENROUTER  gesetzt (nicht 0): bau, harry, marv, frank, axel, plan, aushaertung und
                      abschluss fragen OpenRouter statt LM Studio (Modell aus [openrouter],
                      Fehler bei OpenRouter mit Grund als Exit 3 oder 4); entladen ohne LM Studio
                      meldet nichts statt Exit 4; consultant wie mit --entfernt; stresstest,
                      benchmark, durchsicht und notiz bleiben lokal (leer)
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
        "--hilfe", "--help", "-h", action="help", help="diese Hilfe zeigen; <Befehl> --hilfe zeigt nur seinen Teil"
    )
    verben = parser.add_subparsers(dest="verb", metavar="verb")
    n = verben.add_parser("notiz", add_help=False, help="Notiz zu einzelnen Dateien")
    n.add_argument("dateien", nargs="*", metavar="datei")
    n.add_argument("--alle", action="store_true")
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
    t = verben.add_parser("textmass", add_help=False, help="Textmass des Wissens im Repo")
    t.add_argument("pfade", nargs="*", metavar="datei")
    t.add_argument("--seit")
    verben.add_parser("ausschau", add_help=False, help="neue Modelle suchen")
    verben.add_parser("interview", add_help=False, help="Interview zum Techstack")
    st = verben.add_parser("stresstest", add_help=False, help="Stresstest der Maschine, Komponenten waehlbar")
    st.add_argument("namen", nargs="*", metavar="komponente")
    st.add_argument("--minuten", type=float, default=stresstest.MINUTEN)
    bm = verben.add_parser("benchmark", add_help=False, help="Benchmark kurz oder lang, Modelle vergleichen")
    bm.add_argument("art", metavar="kurz|lang|laden")
    bm.add_argument("namen", nargs="*", metavar="modell")
    ds = verben.add_parser("durchsicht", add_help=False, help="alte Namen und Reste suchen, umbenennen")
    ds.add_argument("was", nargs="?", choices=("umbenennen",))
    co = verben.add_parser("consultant", add_help=False,
                           help="Berater in Cline: Vermittler zu LM Studio, mit --entfernt zu OpenRouter")
    co.add_argument("--entfernt", action="store_true")
    verben.add_parser("stand", add_help=False, help="Stand der Kaskade fuer den Berater, ohne Modell")
    fh = verben.add_parser("fahren", add_help=False,
                           help="Zeile von stand auf Freigabe im Terminal des Beraters fahren")
    fh.add_argument("rest", nargs="*", help=argparse.SUPPRESS)  # Welle S41 (Kit-BL-481): eine Zeile zählt nicht
    ei = verben.add_parser("einstellen", add_help=False, help="Hoster, Adresse, Schluessel und Modell der Werkbank")
    ei.add_argument("zuweisungen", nargs="*", metavar="name=wert")
    ei.add_argument("--laufendes", action="store_true")
    ei.add_argument("--aus-cline", action="store_true", dest="aus_cline")
    ei.add_argument("--vorgabe", action="store_true")
    vw = verben.add_parser("verwerfen", add_help=False, help="Plan verwerfen, der nicht committet ist")
    vw.add_argument("plan")
    dp = verben.add_parser("doppel", add_help=False, help="Beweis eines Doppels, ohne Modell")
    dp.add_argument("hm")
    dp.add_argument("--setzen", action="store_true")
    verben.add_parser("suite", add_help=False, help="volle Suite wie das T.E.A.M.: in einer Kopie, was git kennt")
    ha = verben.add_parser("handabnahme", add_help=False, help="Handabnahme nach dem Closeout, ohne Modell")
    ha.add_argument("werte", nargs="*", metavar="N")  # Welle S43 (Kit-BL-487); ein Plan zählt mit seiner Nummer
    ha.add_argument("--schritte", action="store_true")  # Welle S121 (Kit-BL-774)
    ha.add_argument("--antwort", nargs="*", metavar="A")
    lf = verben.add_parser("leitfaden", add_help=False, help="Leitfaden zum Ausprobieren oeffnen, ohne Modell")
    lf.add_argument("werte", nargs="*", help=argparse.SUPPRESS)  # Welle S118 (Kit-BL-754); eine Angabe zählt nicht
    sp = verben.add_parser("spezialist", add_help=False, help="Ein anderes Modell dazuholen, etwa fuer Entwuerfe")
    sp.add_argument("werte", nargs="*")
    sp.add_argument("--ja", action="store_true")
    lg = verben.add_parser("legacy", add_help=False, help="Das alte Projekt unter legacy/ lesen, ohne Modell")
    lg.add_argument("werte", nargs="*", metavar="datei")  # Welle S120 (Kit-BL-763)
    lg.add_argument("--ja", action="store_true")
    ff = verben.add_parser("frankfix", add_help=False, help="Ein Frank-Fix ohne Kaskade: Fund anlegen und beheben")
    ff.add_argument("werte", nargs="*", metavar="notiz")  # Welle S64 (Kit-BL-552)
    # Welle S67 (Kit-BL-562): Bis dahin hielt argparse --verwerfen als unbekannt an, Exit 2; die Tests riefen nur main
    ff.add_argument("--verwerfen", metavar="notiz")
    ff.add_argument("--geprueft", metavar="notiz")  # Welle S67 (Kit-BL-561)
    su = verben.add_parser("suche", add_help=False, help="Suche im Netz fuer den Berater, ohne Modell")
    su.add_argument("werte", nargs="*", metavar="wort")  # Welle S68 (Kit-BL-563)
    dk = verben.add_parser("doku", add_help=False, help="Beispielantworten einer Seite der Doku, ohne Modell")
    dk.add_argument("werte", nargs="*", metavar="adresse")  # Welle S68 (Kit-BL-564)
    dg = verben.add_parser("diagramm", add_help=False, help="Diagramm des Programms aus dem Code, ohne Modell")
    dg.add_argument("werte", nargs="*", metavar="N")  # Welle S58 (Kit-BL-536)
    fa = verben.add_parser("fakten", add_help=False, help="Belege der naechsten Antwort im Closeout, ohne Modell")
    fa.add_argument("werte", nargs="+", metavar="plan")
    fa.add_argument("--antwort", nargs="+", metavar="nummer")  # Welle S121 (Kit-BL-774)
    wi = verben.add_parser("wissen", add_help=False, help="Wissen je Sprache: Index oder Karte, ohne Modell")
    wi.add_argument("werte", nargs="*", metavar="sprache")
    pr = verben.add_parser("probe", add_help=False, help="Probe einer Sprache mit dem lokalen Modell")
    pr.add_argument("werte", nargs="*", metavar="sprache")  # Welle S74 (Kit-BL-394)
    pr.add_argument("--aufgabe", metavar="name")
    od = verben.add_parser("ordnen", add_help=False, help="src/ in Ordner nach Aufgabe ordnen (js), ohne Modell")
    od.add_argument("werte", nargs="*", help=argparse.SUPPRESS)  # Welle S79 (Kit-BL-587)
    od.add_argument("--pruefen", action="store_true")
    se = verben.add_parser("seite", add_help=False, help="Eine Seite (php) aufrufen wie der Mensch, ohne Modell")
    se.add_argument("werte", nargs="*", metavar="seite")  # Welle S90 (Kit-BL-629)
    se.add_argument("--ohne-datenbank", action="store_true", dest="ohne_datenbank")
    az = verben.add_parser("absturzprobe", add_help=False,
                           help="Jede Seite (php, js) oder die App (flutter) selbst bedienen, ohne Modell")
    az.add_argument("--ganz", action="store_true", help=argparse.SUPPRESS)  # Welle S93 (Kit-BL-664)
    ap = verben.add_parser("app", add_help=False, help="Die App (flutter) starten, ohne Modell")
    ap.add_argument("--web", action="append_const", const="--web", dest="schalter")  # Welle S92 (Kit-BL-396)
    ap.add_argument("--breit", action="append_const", const="--breit", dest="schalter")  # Welle S98 (Kit-BL-692)
    ap.add_argument("--ohne-browser", action="append_const", const="--ohne-browser", dest="schalter")
    verben.add_parser("android", add_help=False, help="Bis zum virtuellen Handy (flutter), ohne Modell")
    verben.add_parser("handy", add_help=False, help="Was auf dem Handy los ist (flutter), ohne Modell")
    sm = verben.add_parser("strom", add_help=False, help="Was das lokale Modell an Strom kostet, ohne Modell")
    sm.add_argument("werte", nargs="*")
    db = verben.add_parser("datenbank", add_help=False, help="Datenbank zum Ausprobieren (php) anlegen, ohne Modell")
    db.add_argument("werte", nargs="*", help=argparse.SUPPRESS)  # Welle S86 (Kit-BL-602)
    return parser


def _ueberlappen(raw, notizen):
    raw, notizen = Path(raw).resolve(), Path(notizen).resolve()
    return raw == notizen or raw in notizen.parents or notizen in raw.parents


def _reihenfolge(dateien):
    """Ablehnungen zuerst (kosten keinen Modellaufruf), dann nach Modell gruppiert."""
    abgelehnt, nach_modell = [], {}
    for datei in dateien:
        try:
            nach_modell.setdefault(waehle(datei).modell, []).append(datei)
        except Abgelehnt:
            abgelehnt.append(datei)
    return abgelehnt + [d for modell in sorted(nach_modell) for d in nach_modell[modell]]


def _zusammenfassung(zeilen):
    print("\nZusammenfassung:")
    summen = {}
    for datei, ergebnis, modell, sekunden in zeilen:
        print(f"  {datei}: {ergebnis}, {modell or '-'}, {sekunden:.1f} s")
        if modell:
            summen[modell] = summen.get(modell, 0.0) + sekunden
    for modell in sorted(summen):
        print(f"  Summe {modell}: {summen[modell]:.1f} s")


def _notiz(dateien, alle=False):
    url = os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL
    raw = os.environ.get("WERKBANK_RAW") or "raw"
    notizen = os.environ.get("WERKBANK_NOTIZEN") or "notizen"
    if _ueberlappen(raw, notizen):
        sys.stderr.write(f"{PROGRAMM}: Notizordner und Eingang überlappen: {notizen} / {raw}\n")
        return EXIT_AUFRUF
    if alle:
        if dateien:
            sys.stderr.write(f"{PROGRAMM}: --alle und Dateien schließen sich aus\n")
            return EXIT_AUFRUF
        if not Path(raw).is_dir():
            sys.stderr.write(f"{PROGRAMM}: Eingang fehlt: {raw}\n")
            return EXIT_AUFRUF
        dateien = _reihenfolge(notiz.offene_dateien(raw, notizen))
    elif not dateien:
        sys.stderr.write(f"{PROGRAMM}: Datei oder --alle angeben\n")
        return EXIT_AUFRUF
    code = EXIT_OK
    zeilen = []
    with contextlib.ExitStack() as stapel:
        sitzung = []
        gescheitert = {}

        class _Gemerkt:
            """Merkt gescheiterte Modell-Ladungen: kein zweiter Versuch je Modell (HM-6)."""

            def __init__(self, echt):
                self.echt = echt

            def modell(self, name):
                if name in gescheitert:
                    raise gescheitert[name]
                self.echt.bild = getattr(self, "bild", False)  # Welle S96: setzt notiz.erzeuge
                try:
                    return self.echt.modell(name)
                except lmsteuerung.LmStudioFehler as fehler:
                    gescheitert[name] = fehler
                    raise

        def sitzung_fn():
            # Scheitert der Eintritt (Server kommt nicht hoch), nicht fuer jede Datei
            # neu versuchen: sonst kostet jede Datei eine volle Frist (HM-6).
            if not sitzung:
                try:
                    sitzung.append(_Gemerkt(stapel.enter_context(lmsteuerung.Sitzung(url=url))))
                except lmsteuerung.LmStudioFehler as fehler:
                    sitzung.append(fehler)
                    print(f"{PROGRAMM}: Sitzung: {fehler}", file=sys.stderr)
            if isinstance(sitzung[0], Exception):
                raise sitzung[0]
            return sitzung[0]

        try:
            for datei in dateien:
                start = time.monotonic()
                try:
                    modell = waehle(datei).modell
                except Abgelehnt:
                    modell = None
                ergebnis = "ok"
                try:
                    ziel = notiz.erzeuge(datei, raw, notizen, url, sitzung_fn)
                    print(f"{datei}: ok -> {ziel}")
                except Abgelehnt as grund:
                    print(f"{datei}: abgelehnt: {grund}", file=sys.stderr)
                    code = max(code, EXIT_EINGABE_ABGELEHNT)
                    ergebnis = "abgelehnt"
                except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as fehler:
                    print(f"{datei}: LM Studio: {fehler}", file=sys.stderr)
                    code = max(code, EXIT_LMSTUDIO)
                    ergebnis = "LM Studio"
                except lmrest.AntwortUnbrauchbar as fehler:
                    print(f"{datei}: Antwort unbrauchbar: {fehler}", file=sys.stderr)
                    code = max(code, EXIT_ANTWORT_UNBRAUCHBAR)
                    ergebnis = "Antwort unbrauchbar"
                except Exception as fehler:
                    print(f"{datei}: Programmfehler: {fehler!r}", file=sys.stderr)
                    code = max(code, EXIT_PROGRAMMFEHLER)
                    ergebnis = "Programmfehler"
                zeilen.append((datei, ergebnis, modell, time.monotonic() - start))
        except KeyboardInterrupt:
            if sitzung and not isinstance(sitzung[0], Exception):
                sitzung[0].echt.abbruch()
            return EXIT_ABGEBROCHEN
    if alle:
        _zusammenfassung(zeilen)
    return code


def _ausschau():
    """Sucht neue Modelle bei Hugging Face und OpenRouter, schreibt den Bericht mit dem, was ganz auf die 5080 passt."""
    raw = os.environ.get("WERKBANK_RAW") or "raw"
    notizen = os.environ.get("WERKBANK_NOTIZEN") or "notizen"
    if _ueberlappen(raw, notizen):
        sys.stderr.write(f"{PROGRAMM}: Notizordner und Eingang überlappen: {notizen} / {raw}\n")
        return EXIT_AUFRUF
    try:
        ziel, anzahl = ausschau.ausschau(Path(os.getcwd()), notizen)
    except ausschau.AusschauFalsch as fehler:
        print(f"{PROGRAMM}: ausschau: {fehler}", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    except ausschau.AusschauWeg as fehler:
        print(f"{PROGRAMM}: ausschau: {fehler}", file=sys.stderr)
        return EXIT_LMSTUDIO
    except OSError as fehler:
        print(f"{PROGRAMM}: ausschau: Bericht nicht schreibbar: {fehler}", file=sys.stderr)
        return EXIT_PROGRAMMFEHLER
    except KeyboardInterrupt:
        return EXIT_ABGEBROCHEN
    print(f"Ausschau: {anzahl} neue Modelle, Bericht: {ziel}")
    return EXIT_OK


def _interview():
    """Interview zum Techstack im aktuellen Ordner: Fragen anlegen, nach Regeln empfehlen, Entscheid eintragen."""
    try:
        code, meldung = interview.interview(Path(os.getcwd()))
    except interview.InterviewFalsch as fehler:
        print(f"{PROGRAMM}: interview: {fehler}", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    except OSError as fehler:
        print(f"{PROGRAMM}: interview: nicht schreibbar: {fehler}", file=sys.stderr)
        return EXIT_PROGRAMMFEHLER
    except KeyboardInterrupt:
        return EXIT_ABGEBROCHEN
    print(meldung)
    return code


def _stresstest(namen, minuten):
    """Stresstest (K27, BL-35): Komponenten an- und abwählbar, Urteil grün oder rot, Bericht im Notizordner unter
    stresstest/."""
    try:
        code, meldung = stresstest.lauf(Path(os.getcwd()), namen, minuten)
    except stresstest.StresstestFalsch as fehler:
        print(f"{PROGRAMM}: stresstest: {fehler}", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as fehler:
        print(f"{PROGRAMM}: stresstest: LM Studio: {fehler}", file=sys.stderr)
        return EXIT_LMSTUDIO
    except OSError as fehler:
        print(f"{PROGRAMM}: stresstest: {fehler}", file=sys.stderr)
        return EXIT_PROGRAMMFEHLER
    except KeyboardInterrupt:
        return EXIT_ABGEBROCHEN
    print(meldung)
    return code


def _benchmark(art, namen):
    """Benchmark (K28, BL-35): kurz oder lang, Modelle als Namen; Bericht im Notizordner unter benchmark/. Mit laden
    (Welle S5d) laedt und prueft der Lader des Messstands die Datensaetze der Maschine."""
    if art == "laden":
        return _benchmark_laden(namen)
    try:
        code, meldung = benchmark.lauf(Path(os.getcwd()), art, namen)
    except benchmark.BenchmarkFalsch as fehler:
        print(f"{PROGRAMM}: benchmark: {fehler}", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as fehler:
        print(f"{PROGRAMM}: benchmark: LM Studio: {fehler}", file=sys.stderr)
        return EXIT_LMSTUDIO
    except OSError as fehler:
        print(f"{PROGRAMM}: benchmark: {fehler}", file=sys.stderr)
        return EXIT_PROGRAMMFEHLER
    except KeyboardInterrupt:
        return EXIT_ABGEBROCHEN
    print(meldung)
    return code


def _consultant(entfernt=False):
    """Berater in Cline (K30, BL-37 in `Feld H`; im Kit seit Welle S7, ohne Kaefig): Vermittler zu LM Studio mit dem
    72k, Mitschnitt nach werkbank.toml; mit entfernt (Owner 2026-11-20, Zusatz) zu OpenRouter, ohne lokales Modell.
    Seit Welle S59 (Kit-BL-540) zieht er ohne tmux zuerst in tmux um, im selben Terminal, und merkt sich dort seinen
    Bereich: Dort startet ihn der Hook fuer Cline wieder, nirgends sonst."""
    wurzel = Path(os.getcwd())
    argv = berater_terminal.umzug(wurzel, ["consultant", *(["--entfernt"] if entfernt else [])])
    if argv:
        print(f"{PROGRAMM}: consultant: zieht in tmux um, Sitzung {berater_terminal.sitzung(wurzel)}; dort startet "
              "Cline ihn wieder, wenn er ausgegangen ist (Kit-BL-540).", flush=True)
        os.execvp(argv[0], argv)
    satz = berater_terminal.hinweis(berater_terminal.bleibt())
    if satz:
        print(f"{PROGRAMM}: consultant: {satz}", file=sys.stderr)
    berater_terminal.merken(wurzel)
    try:
        if entfernt:
            code, meldung = consultant.lauf_entfernt(Path(os.getcwd()))
        else:
            code, meldung = consultant.lauf(Path(os.getcwd()))
    except consultant.ConsultantFalsch as fehler:
        print(f"{PROGRAMM}: consultant: {fehler}", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    except openrouter.OpenRouterFalsch as fehler:
        print(f"{PROGRAMM}: consultant: OpenRouter: {fehler}", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    except openrouter.OpenRouterWeg as fehler:
        print(f"{PROGRAMM}: consultant: {fehler}", file=sys.stderr)
        return EXIT_LMSTUDIO
    except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as fehler:
        print(f"{PROGRAMM}: consultant: LM Studio: {fehler}", file=sys.stderr)
        return EXIT_LMSTUDIO
    except OSError as fehler:
        print(f"{PROGRAMM}: consultant: {fehler}", file=sys.stderr)
        return EXIT_PROGRAMMFEHLER
    except KeyboardInterrupt:
        return EXIT_ABGEBROCHEN
    print(meldung)
    return code


def _benchmark_laden(namen):
    """benchmark laden (Welle S5d): der Lader des Messstands (messstand/benchmarks_laden.py), wie von Hand gerufen;
    die Datensaetze kommen nach <WERKBANK_HEIM>/benchmarks, nie ins Repo. Exit 0 oder 1 vom Lader."""
    if namen:
        print(f"{PROGRAMM}: benchmark laden nimmt keine Modelle: {' '.join(namen)}", file=sys.stderr)
        return EXIT_AUFRUF
    ordner = str(benchmark.MESSSTAND)
    if ordner not in sys.path:
        sys.path.insert(0, ordner)
    import benchmarks_laden
    try:
        return benchmarks_laden.main([])
    except KeyboardInterrupt:
        return EXIT_ABGEBROCHEN


def _durchsicht(was):
    """Durchsicht (K29, BL-36): ohne was die Suche mit Bericht im Notizordner unter durchsicht/, mit umbenennen die alten
    Namen ersetzen, nur mit grüner Suite."""
    try:
        if was == "umbenennen":
            code, meldung = durchsicht.umbenennen(Path(os.getcwd()))
        else:
            code, meldung = durchsicht.suche(Path(os.getcwd()))
    except durchsicht.DurchsichtFalsch as fehler:
        print(f"{PROGRAMM}: durchsicht: {fehler}", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as fehler:
        print(f"{PROGRAMM}: durchsicht: LM Studio: {fehler}", file=sys.stderr)
        return EXIT_LMSTUDIO
    except OSError as fehler:
        print(f"{PROGRAMM}: durchsicht: {fehler}", file=sys.stderr)
        return EXIT_PROGRAMMFEHLER
    except KeyboardInterrupt:
        return EXIT_ABGEBROCHEN
    print(meldung)
    return code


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
    print(meldung, file=sys.stdout if code == EXIT_OK else sys.stderr, flush=True)
    if hm and code in (EXIT_OK, 6, bau.EXIT_ZU_LANG):  # je Fund, so ruft es die Kaskade (Welle S123, Kit-BL-779)
        try:
            absturzprobe.nach_frank(Path(os.getcwd()))
        except KeyboardInterrupt:
            return EXIT_ABGEBROCHEN
    return code


def _frankfix(werte):
    """Welle S64 (Kit-BL-552): ein Frank-Fix ohne Kaskade, aus <Plan-Ordner>/frankfix.md."""
    try:
        return frankfix.main(werte, Path(os.getcwd()))
    except (frank.FrankFalsch, axel.AxelFalsch, sweep.SweepFalsch) as fehler:
        print(f"{PROGRAMM}: frankfix: {fehler}", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as fehler:
        print(f"{PROGRAMM}: frankfix: LM Studio: {fehler}", file=sys.stderr)
        return EXIT_LMSTUDIO
    except (OSError, bau.bausteine.BausteinFehler) as fehler:
        print(f"{PROGRAMM}: frankfix: {fehler}", file=sys.stderr)
        return EXIT_PROGRAMMFEHLER
    except KeyboardInterrupt:
        return EXIT_ABGEBROCHEN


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
    Stufe den Abnahmetest; im aktuellen Ordner. Gilt der Auftrag einem Fund, der behoben ist, ohne dass das Beutebuch
    es sagt, und keinem offenen, hält plan vor dem Modell an: Exit 7, über architekt.sh 46, offen für den Menschen
    (Welle S24, BL-442); ebenso, wenn der Auftrag eine neue Testdatei verlangt (Welle S25, BL-444) oder einen Dienst
    im Netz ohne seine echte Antwort nennt (Welle S67, BL-560) oder auf Text im alten Projekt verweist, statt ihn zu
    nennen (Welle S121, BL-771)."""
    meldung = (doppel.auftrag_meldung(Path(os.getcwd()), auftrag)
               or planer.testdatei_meldung(Path(os.getcwd()), auftrag)
               or planer.dienst_meldung(Path(os.getcwd()), auftrag)
               or planer.legacy_meldung(Path(os.getcwd()), auftrag))
    if meldung:
        print(f"{PROGRAMM}: plan: {meldung}", file=sys.stderr)
        return EXIT_OFFEN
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


def _doppel(hm, setzen):
    """Der Beweis eines Doppels ohne Modell (doppel.beweis, Welle S24, BL-442); mit setzen der Status überholt und
    der Commit des Beutebuchs. Exit 0 bewiesen, 1 kein Beweis oder Setzen gescheitert, 2 Aufruf falsch."""
    if not (hm.upper().startswith("HM-") and hm[3:].isdigit()):
        print(f"{PROGRAMM}: doppel: {hm} ist keine Nummer eines Funds (HM-<n>)", file=sys.stderr)
        return EXIT_AUFRUF
    hm, wurzel = hm.upper(), Path(os.getcwd())
    b = doppel.beweis(wurzel, hm)
    if not b:
        print(f"{hm}: kein Beweis eines Doppels: Franks Test fehlt, war beim Auftrag nicht rot, oder kein Commit "
              "seither macht ihn grün", file=sys.stderr)
        return EXIT_PROGRAMMFEHLER
    print(f"{hm}: {doppel.beschreibung(b)}")
    if setzen:
        try:
            status, test, ohne = doppel.setzen_mit_test(wurzel, hm, b)
        except doppel.DoppelFalsch as fehler:
            print(f"{PROGRAMM}: doppel: {fehler}", file=sys.stderr)
            return EXIT_PROGRAMMFEHLER
        print(f"{hm}: Status {status}, das Beutebuch ist committet")
        # Welle S42 (Kit-BL-486): Franks Fassung als Regressionstest, oder warum nicht
        print(f"{hm}: Franks Test {test} ist jetzt Regressionstest, im selben Commit; die Suite prüft damit, was der "
              "Fund zusagt." if test else f"{hm}: Franks Test bleibt im Plan-Ordner: {ohne}.")
    return EXIT_OK


def _verwerfen(plan):
    """Verwirft einen Plan (planer.verwerfen, Welle S25, BL-445; committet seit S29, BL-452, solange keine Stufe
    gebaut ist). Exit 0 verworfen, 1 nichts zu verwerfen oder schon gebaut, 2 kein Plan."""
    try:
        weg, commit = planer.verwerfen(Path(os.getcwd()), plan)
    except planer.PlanFalsch as fehler:
        print(f"{PROGRAMM}: verwerfen: {fehler}", file=sys.stderr)
        return EXIT_AUFRUF if "ist kein Plan" in str(fehler) else EXIT_PROGRAMMFEHLER
    if plan.replace("\\", "/").endswith("/auftrag.md"):  # Welle S44 (Kit-BL-490)
        stamm = plan.replace("\\", "/")[: -len("/auftrag.md")]
        n = abschluss.kaskade(stamm + ".md")
        print(f"{plan}: zurückgenommen, {len(weg)} Dateien ({', '.join(weg[:4])}{' …' if len(weg) > 4 else ''})"
              + (f", committet als {commit[:7]}" if commit else "") + "; der Entwurf im Notizordner und die Zeilen in "
              f".budget-ledger bleiben. Die Nummer {n} bleibt vergeben ({stamm}/{planer.ZURUECK} hält sie): Die "
              f"nächste Kaskade trägt die {n + 1}, und umbenannt wird keine (Kit-BL-492)")
        return EXIT_OK
    print(f"{plan}: verworfen, {len(weg)} Dateien ({', '.join(weg[:4])}{' …' if len(weg) > 4 else ''})"
          + (f", committet als {commit[:7]}" if commit else "") + "; der Auftrag und der Entwurf im Notizordner "
          # Welle S135 (Kit-BL-834): Ohne den Zeiger dachte der Berater danach anderthalb Minuten im Kreis
          "bleiben. Als Nächstes werkbank.py stand: Es sagt, ob erst der Auftrag dran ist, und druckt sonst den Satz und "
          "die Frage für den Menschen (Kit-BL-834).")
    return EXIT_OK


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


def _schluessel_lesen():
    """Den Schluessel abfragen, ohne ihn zu zeigen; ohne Terminal eine Zeile von stdin."""
    if sys.stdin.isatty():
        import getpass
        return getpass.getpass("Schluessel (wird nicht angezeigt): ")
    return sys.stdin.readline().strip()


def _mit_fenster(zuweisungen):
    """Welle S96 (Kit-BL-696): Zu modell=<Name> ohne fenster und zu <name>=suchen kommt das groesste Fenster, mit dem
    das Modell ganz auf die Karte passt; der Mensch muss es nicht kennen."""
    werte = {n.strip().replace("-", "_"): w.strip() for n, _, w in (z.partition("=") for z in zuweisungen)}
    gilt = einstellungen.wirksam(dict(einstellungen.lesen(), **{
        n: w for n, w in werte.items() if n in ("hoster", "adresse", "modell", "turbo") and w}))
    suchen = {n: gilt["turbo" if n == "turbo_fenster" else "modell"] for n in ("fenster", "turbo_fenster")
              if werte.get(n) == "suchen"}
    if werte.get("modell") and "fenster" not in werte and gilt["hoster"] == lmsteuerung.HOSTER == "lmstudio":
        suchen["fenster"] = werte["modell"]
    gefunden = []
    for name, modell in suchen.items():
        print(f"Suche das groesste Fenster fuer {modell}, mit dem es ganz auf die Karte passt. Das dauert rund eine "
              "Minute.", flush=True)
        try:
            fenster = lmsteuerung.fenster_suchen(modell)
        except lmsteuerung.LmStudioFehler as fehler:
            if werte.get(name) == "suchen":
                raise
            print(f"Nicht gesucht, LM Studio ist nicht da ({fehler}): Es gilt fenster {gilt[name]}. Suchen: werkbank.py "
                  "einstellen fenster=suchen")
            continue
        if fenster is None:
            raise einstellungen.EinstellungFalsch(
                f"{modell}: kein Fenster gefunden, mit dem es ganz auf die Karte passt. Steht der Name so in LM Studio "
                "(lms ls)? Sonst ist das Modell zu gross fuer diese Karte; ein Fenster von Hand: fenster=<Zahl>")
        print(f"Gefunden: {fenster:,} Token.".replace(",", "."))
        gefunden.append(f"{name}={fenster}")
    return [z for z in zuweisungen if z.partition("=")[2].strip() != "suchen"] + gefunden


def _einstellen(zuweisungen, aus_cline, vorgabe, laufendes=False):
    """Welle S30 (Kit-BL-455): die Einstellungen der Werkbank auf diesem Rechner zeigen und aendern. Seit Welle S96
    (Kit-BL-696) auch, was LM Studio gerade geladen hat; mit laufendes arbeitet die Werkbank damit."""
    try:
        if vorgabe:
            einstellungen.schreiben({})
        if aus_cline:
            zuweisungen = consultant.aus_cline(consultant.cline_pfad()) + list(zuweisungen)
        if laufendes:
            modell, fenster = lmsteuerung.laufendes()
            zuweisungen = [f"modell={modell}", f"fenster={fenster or ''}", "turbo=", "turbo_fenster=", *zuweisungen]
        zuweisungen = _mit_fenster(zuweisungen)
        if zuweisungen:
            einstellungen.setzen(zuweisungen, schluessel_lesen=_schluessel_lesen)
        gesetzt = einstellungen.lesen()
        zeilen = einstellungen.anzeige(gesetzt)
        werte = einstellungen.wirksam(gesetzt)
    except einstellungen.EinstellungFalsch as fehler:
        print(f"{PROGRAMM}: einstellen: {fehler}. Nichts geaendert; alles zurueck auf die Vorgabe: werkbank.py "
              "einstellen --vorgabe", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    except lmsteuerung.LmStudioFehler as fehler:  # nur --laufendes und die Suche nach einem Fenster
        print(f"{PROGRAMM}: einstellen: {fehler}. Nichts geaendert.", file=sys.stderr)
        return EXIT_LMSTUDIO
    for zeile in zeilen:
        print(zeile)
    da = lmsteuerung.was_laeuft()
    if da is not None:
        print(f"In {lmsteuerung.HOSTER_NAME} geladen: {'; '.join(da) or 'gerade kein Modell'}")
    if zuweisungen or vorgabe:
        print("Gilt ab dem naechsten Aufruf der Werkbank, fuer jedes Projekt hier. Laeuft der Berater, beende ihn "
              "mit Strg+C; danach nimmt er die neuen Werte.")
    for zeile in consultant.cline_abweichungen(consultant.cline_pfad(), consultant.PORT, modell=werte["modell"],
                                               fenster=werte["fenster"]):
        print(zeile)
    print("Aendern: werkbank.py einstellen name=wert ...; zurueck auf die Vorgabe: name= oder --vorgabe; den "
          "Schluessel: werkbank.py einstellen schluessel")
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


def _suite(wurzel):
    """Welle S48 (Kit-BL-502): die volle Suite wie das T.E.A.M. (bausteine.smoke_test): pytest in einer Wegwerf-Kopie
    mit dem, was git kennt. Zuerst eine Zeile, wie sie läuft, dann ihre Ausgabe; die letzte Zeile bleibt die von
    pytest (fakten liest sie). Exit der der Suite. Die Sequenz setzt diesen Befehl als TEAM_SMOKE_TEST: So fährt
    auch die Vollautomatik ihre volle Suite in der Kopie."""
    import bausteine
    import wege
    try:
        stack = wege.stack(wurzel)
    except wege.WegFalsch as fehler:
        print(f"{PROGRAMM}: suite: {fehler}", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    if bausteine.mit_pytest(stack):
        print("suite: pytest in einer Wegwerf-Kopie mit dem, was git kennt, wie das T.E.A.M. (Kit-BL-502)", flush=True)
    try:
        code, ausgabe, _ = bausteine.smoke_test(wurzel, stack)
    except KeyboardInterrupt:
        return EXIT_ABGEBROCHEN
    if code == 0:
        bau.merken(wurzel)  # Welle S98 (Kit-BL-697): Der nächste Bau fährt sie für denselben Stand nicht noch einmal
    sys.stdout.write(ausgabe if not ausgabe or ausgabe.endswith("\n") else ausgabe + "\n")
    return code


HILFE_SCHALTER = ("--hilfe", "--help", "-h")


def hilfe_zu(verb):
    """Welle S101: der Abschnitt der Hilfe zu einem Befehl, leer bei einem unbekannten. Die ganze Hilfe hat 13.000 Token,
    ein Drittel vom Fenster des Beraters; bis dahin endete werkbank.py <Befehl> --hilfe mit Exit 2."""
    block, dabei = [], False
    for zeile in HILFE_ENDE.split("Verben:\n", 1)[1].split("\n\n", 1)[0].splitlines():
        if re.match(r"  \S", zeile):
            dabei = zeile.split()[0] == verb
        if dabei:
            block.append(zeile)
    return "\n".join(block)


def strg_untbr_wie_strg_c():
    """Welle S116 (Kit-BL-744): Unter Windows hält team/tools/programmstufe.py einen Lauf mit Strg+Untbr an, denn Strg+C
    erreicht ein Programm in eigener Prozessgruppe nicht. Python endete davon auf der Stelle: Der halbe Bau blieb im
    Baum liegen, und dieselbe Zeile der Sequenz hielt danach an. Jetzt gilt es wie Strg+C, und der Lauf räumt auf."""
    if hasattr(signal, "SIGBREAK"):
        signal.signal(signal.SIGBREAK, signal.default_int_handler)


def main(argv=None):
    kitpfade.ausgabe_utf8()
    werte = list(sys.argv[1:] if argv is None else argv)
    if len(werte) > 1 and werte[1] in HILFE_SCHALTER and hilfe_zu(werte[0]):
        print(hilfe_zu(werte[0]))
        if werte[0] != "spezialist":
            return EXIT_OK
        werte = werte[:1]  # Welle S136 (Kit-BL-838): Was jetzt geht, sagt er ohne Angabe; der Berater fragt auch so
    parser = _parser()
    args = parser.parse_args(werte)
    if args.verb == "einstellen":
        return _einstellen(args.zuweisungen, args.aus_cline, args.vorgabe, args.laufendes)
    grund = einstellungen.geltend()[1]  # Welle S30: mit einer Datei, die nicht passt, läuft nichts mit der Vorgabe
    if grund and args.verb:
        print(f"{PROGRAMM}: {grund}. Zeigen und richten: werkbank.py einstellen", file=sys.stderr)
        return EXIT_EINGABE_ABGELEHNT
    if _zaehlt_strom(args):
        with strom.lauf(Path(os.getcwd()), args.verb):
            return _verb(args, parser)
    return _verb(args, parser)


# Welle S97 (Kit-BL-695): Diese Befehle zählen den Strom von Anfang bis Ende. Die anderen sehen nur nach, warten auf den
# Menschen (consultant, app) oder messen selbst (benchmark, stresstest).
STROM_VERBEN = frozenset(("bau", "plan", "aushaertung", "abschluss", "frank", "frankfix", "axel", "harry", "marv",
                          "durchsicht", "doppel", "suite", "absturzprobe", "notiz", "probe"))


def _zaehlt_strom(args):
    """Ob der Befehl den Strom dieses Rechners zählt: Er arbeitet, das Modell läuft hier und nicht über OpenRouter, und
    es ist nicht der wartende Teil von absturzprobe (langlauf.verb), dessen Lauf für sich zählt."""
    if args.verb not in STROM_VERBEN or getattr(args, "entfernt", False) or openrouter.an():
        return False
    if args.verb == "absturzprobe" and not (args.ganz or langlauf.im_terminal()):
        return False
    return strom.hier(os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL)


def _verb(args, parser):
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
    if args.verb == "notiz":
        return _notiz(args.dateien, args.alle)
    if args.verb == "textmass":
        return textmass.verb(args.pfade, args.seit)
    if args.verb == "ausschau":
        return _ausschau()
    if args.verb == "interview":
        return _interview()
    if args.verb == "stresstest":
        return _stresstest(args.namen, args.minuten)
    if args.verb == "benchmark":
        return _benchmark(args.art, args.namen)
    if args.verb == "durchsicht":
        return _durchsicht(args.was)
    if args.verb == "consultant":
        return _consultant(args.entfernt or openrouter.an())
    if args.verb == "stand":
        return stand.stand(Path(os.getcwd()))
    if args.verb == "fahren":
        if args.rest:  # Welle S41 (Kit-BL-481): Im Feld gab der Berater die Zeile mit und bekam Exit 2
            print("fahren nimmt keine Zeile: Es fährt die Zeile, die stand nennt; die Angabe zählt nicht (Kit-BL-481).")
        code, text = consultant.fahren_rufen(Path(os.getcwd()))
        print(text)
        return code
    if args.verb == "doppel":
        return _doppel(args.hm, args.setzen)
    if args.verb == "verwerfen":
        return _verwerfen(args.plan)
    if args.verb == "fakten":
        return fakten.main(args.werte, Path(os.getcwd()), args.antwort)
    if args.verb == "handabnahme":
        return handabnahme.main(args.werte, Path(os.getcwd()), args.schritte, args.antwort)
    if args.verb == "leitfaden":
        return leitfaden.main(Path(os.getcwd()))
    if args.verb == "legacy":
        return legacy.main(args.werte, Path(os.getcwd()), args.ja)
    if args.verb == "spezialist":
        return spezialist.main(args.werte, Path(os.getcwd()), args.ja)
    if args.verb == "suche":
        return netz.main_suche(args.werte, Path(os.getcwd()))
    if args.verb == "doku":
        return netz.main_doku(args.werte, Path(os.getcwd()))
    if args.verb == "diagramm":
        return diagramm.main(args.werte, Path(os.getcwd()))
    if args.verb == "frankfix":
        werte = list(args.werte)
        for schalter in ("verwerfen", "geprueft"):
            if getattr(args, schalter) is not None:
                werte = [f"--{schalter}", getattr(args, schalter)] + werte
        return _frankfix(werte)
    if args.verb == "suite":
        return _suite(Path(os.getcwd()))
    if args.verb == "wissen":
        return wissen.main(args.werte, Path(os.getcwd()))
    if args.verb == "probe":
        return probe.main(args.werte, args.aufgabe)
    if args.verb == "ordnen":
        return ordnen.main((["--pruefen"] if args.pruefen else []) + list(args.werte), Path(os.getcwd()))
    if args.verb == "datenbank":
        return datenbank.main(args.werte, Path(os.getcwd()))
    if args.verb == "app":
        return flutterapp.app(args.schalter or [], Path(os.getcwd()))
    if args.verb == "android":
        return flutterapp.android([], Path(os.getcwd()))
    if args.verb == "handy":
        return flutterhandy.handy([], Path(os.getcwd()))
    if args.verb == "seite":
        return absturzprobe.seite_main(args.werte, Path(os.getcwd()), args.ohne_datenbank)
    if args.verb == "absturzprobe":
        return langlauf.verb(Path(os.getcwd()), "absturzprobe", lambda: absturzprobe.main(Path(os.getcwd())), args.ganz)
    if args.verb == "strom":
        return strom.main(args.werte, Path(os.getcwd()))
    parser.print_help()
    return EXIT_OK


if __name__ == "__main__":
    strg_untbr_wie_strg_c()
    sys.exit(main())
