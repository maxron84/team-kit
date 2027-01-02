"""Harry und Marv lokal (BL-25, K23): je Fokus-Punkt des Plans ein Auftrag ans lokale Modell. Ein Fund zählt nur
mit einem Test, der heute an einer Prüfung scheitert; den Test schreibt Franks Testschreiber, der Fund geht an Frank."""
import ast
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

import absturzprobe
import bashteile
import bauauftrag
import bausteine
import dienstfelder
import frank
import jsteile
import phpteile
import pwshteile
import dartteile
import lmrest
import lmsteuerung
import openrouter
import kitpfade
import projektregeln
import protokoll
import teile
import testanpassung
import wege
import zugleich

ARCHIV = kitpfade.beutebuch_archiv()
NAME = {"harry": "Harry", "marv": "Marv"}
FELDER = ("Schweregrad", "Reproschritte", "Erwartung", "Realität")
SCHWEREGRADE = ("kritisch", "hoch", "mittel", "klein")


class SweepFalsch(Exception):
    """Plan, Fokus, Stand, Baum oder Werkzeug passen nicht (Exit 3)."""


class FormFalsch(Exception):
    """Die Antwort ist weder KEIN FUND noch ein Fund in Form."""


def punkte(text):
    """(naht, bewusst, marv) aus dem fokus-Zaun des Plans, je eine Liste der Zeilen ohne Kennwort (K23)."""
    zeilen = text.replace("\r\n", "\n").split("\n")
    zaun = [(z, auf) for z, zustand, auf in bauauftrag._zeilen_mit_zaun(zeilen) if zustand == "fokus"]
    if sum(1 for _, auf in zaun if auf) != 1:
        raise SweepFalsch("Plan: genau ein fokus-Zaun erwartet")
    listen = {"naht:": [], "bewusst:": [], "marv:": []}
    for zeile, _ in zaun[1:-1]:
        kennwort = next((k for k in listen if zeile.startswith(k)), None)
        if kennwort:
            listen[kennwort].append(zeile[len(kennwort):].strip())
        elif zeile.strip():
            raise SweepFalsch(f"fokus: unbekannte Zeile: {zeile}")
    if not listen["naht:"]:
        raise SweepFalsch("fokus: keine naht")
    return listen["naht:"], listen["bewusst:"], listen["marv:"]


# Welle S8c1: die Endungen der Sprachen des Produkts aus der Tabelle (wege.SPRACHEN) — Python und Bash.
ENDUNGEN = tuple(s.endung for s in wege.SPRACHEN.values())


def _sprache(pfade):
    """Die Sprache der Dateien eines Auftrags: Bash, wenn jede eine .sh ist, sonst Python (Welle S8c1); ein Pfad darf
    hinter einem Leerzeichen die Namen der Teile tragen. Seit Welle S75c wie wege.sprache_aus_dateien, das auch Seite
    und Stil eines Projekts in JavaScript kennt."""
    return wege.sprache_aus_dateien(pfade)


def dateien(punkt, geaendert, endungen=ENDUNGEN):
    """Die geänderten Dateien src/*.py und src/*.sh (ENDUNGEN), deren Stamm im Punkt als eigenes Wort steht, groß wie
    klein (K23); seit Welle S75c mit den endungen des Stacks (wege.endungen: in JavaScript auch Seite und Stil)."""
    klein = punkt.lower()
    return [p for p in geaendert if p.startswith("src/") and p.endswith(endungen)
            and re.search(r"(?<![\w-])" + re.escape(Path(p).stem.lower()) + r"(?![\w-])", klein)]


HARRY = """Du bist Harry, das Red Team für Sicherheit in einem Python-Projekt. Du suchst einen Fehler an einer Naht, dort, wo neuer Code in einen bestehenden Vertrag greift. Unten stehen die Naht, was bewusst so ist, die Änderungen und die Dateien, wie sie jetzt sind. Suche, wo der Code eine Zusage der Naht nicht hält: Prüfungen, die sich umgehen lassen, Pfade und Eingaben von außen, Geheimes in Meldungen und Dateien, Fehlerpfade."""

MARV = """Du bist Marv, das Red Team für Chaos und Regression in einem Python-Projekt. Du suchst einen Fehler an einer Naht, dort, wo neuer Code in einen bestehenden Vertrag greift. Unten stehen die Naht, was bewusst so ist, deine Zusatzpunkte, die Änderungen und die Dateien, wie sie jetzt sind. Suche, wo der Code eine Zusage der Naht nicht hält: leere, kaputte oder riesige Eingaben, andere Kodierung, Abbruch mitten im Lauf, ein zweiter Aufruf, was vorher lief und jetzt nicht mehr, und der echte Ablauf: den Zustand so hergestellt, wie das Programm ihn erzeugt (erst die Funktion dafür, dann die neue), nie von Hand gebaut (Kit-BL-588)."""

REGELN = """Regeln:
- Ein Fund ist ein Fehler, den der Code heute zeigt und den ein Test mit assert zeigen kann. Was unter BEWUSST steht, ist kein Fund.
- Melde höchstens einen Fund, den wichtigsten.
- Findest du keinen, antworte nur mit: KEIN FUND
- Sonst antworte nur mit diesem Block, ohne Text davor oder danach:
### <Kurztitel>
- **Schweregrad**: <kritisch, hoch, mittel oder klein>
- **Reproschritte**:
  1. <Aufruf mit Eingabe>
- **Erwartung**: Zusicherung "<Zusage aus der Naht oder dem Code>": <was gelten muss>
- **Realität**: <was der Code stattdessen tut>"""


# Welle S105 (Kit-BL-714): In der Sprachrunde schrieb pgrep die Nummern der Prozesse zwischen die Zeilen des Skripts.
# Harry prüfte die Stelle und fand nichts: Im Test stand für pgrep eine Attrappe, und die war stumm.
ECHTE_PROGRAMME = ("=== DIE PROGRAMME, DIE DAS SKRIPT RUFT ===\nIn den Tests stehen Attrappen für sie. Denk an die "
                   "echten: was sie auf stdout und stderr schreiben und mit welchem Exit sie enden. Landet ihre "
                   "Ausgabe zwischen den Zeilen des Skripts, ist das ein Fund; pgrep etwa schreibt die Nummern der "
                   "Prozesse.")


# Welle S106 (Kit-BL-728): In der zweiten Kaskade des Spiels „Zahlen raten“ meldeten Harry und Marv je einen Absturz,
# für den jemand den Speicher des Browsers von Hand ändert, und die Gegenprobe ließ beide durch. Dass jeder Klick nach
# dem Sieg ihn noch einmal in die Bestenliste trug, sah keine von beiden.
SPEICHER_IM_BROWSER = ("=== DER SPEICHER IM BROWSER ===\nIn localStorage steht nur, was das Programm selbst dort ablegt, "
                       "in dieser Fassung oder in einer früheren, und nie ein halber Text. Was nur eintritt, wenn jemand "
                       "den Speicher von Hand ändert, ist kein Fund. Ein Fund ist, was ein Handgriff auf der Seite dort "
                       "anrichtet: noch einmal drücken, wenn schon alles zu Ende ist, leer abschicken, neu laden.")
# Welle S107 (Kit-BL-734): In der zweiten Kaskade in PHP hielt Harry die neue Spalte aus der Karte für einen Absturz, weil
# MySQL ADD COLUMN IF NOT EXISTS nicht kennt. Der Test dazu kam in drei Versuchen und fünf Minuten nicht zustande.
DATENBANK = ("=== DIE DATENBANK ===\nSie ist immer MariaDB, nie MySQL. ADD COLUMN IF NOT EXISTS, CHANGE COLUMN IF EXISTS "
             "und MODIFY COLUMN gibt es dort; so bekommt eine Tabelle, die der Mensch schon hat, ihre neue Spalte und "
             "behält ihre Zeilen. Was nur auf einer anderen Datenbank scheitert, ist kein Fund.")


def _mit_datenbank(sprache, texte):
    return sprache.name == "php" and any("$db" in t or "PDO" in t for t in texte)


def anfrage(rolle, punkt, bewusst, marv, diff, inhalte):
    """Der Auftrag für einen Fokus-Punkt (K23): Vorlage der Rolle, Regeln, Naht, Bewusst, für Marv die
    marv-Zeilen, dann Diff und Dateien."""
    sprache = _sprache(list(inhalte))  # Welle S8c1: „in einem Bash-Projekt“, .sh im Zaun bash
    vorlage = (HARRY if rolle == "harry" else MARV).replace("in einem Python-Projekt",
                                                            f"in einem {sprache.projekt}-Projekt")
    teile = [vorlage, REGELN, "=== NAHT ===\n" + punkt,
             "=== BEWUSST ===\n" + ("\n".join(f"- {b}" for b in bewusst) or "-")]
    if sprache.name == "bash":
        teile.append(ECHTE_PROGRAMME)
    if any("localStorage" in t for t in inhalte.values()):
        teile.append(SPEICHER_IM_BROWSER)
    if _mit_datenbank(sprache, inhalte.values()):
        teile.append(DATENBANK)
    if rolle == "marv" and marv:
        teile.append("=== ZUSATZPUNKTE FÜR MARV ===\n" + "\n".join(marv))
    teile.append("=== ÄNDERUNGEN ===\n" + (bauauftrag.umzaeunen(diff, "diff") if diff.strip() else "nur neue Dateien"))
    teile.append("=== DATEIEN ===\n" + "".join(
        f"--- {pfad} ---\n{bauauftrag.umzaeunen(inhalt, wege.zaun(pfad))}\n" for pfad, inhalt in inhalte.items()))
    return "\n\n".join(teile) + "\n"


# Welle S88 (Kit-BL-615): Jeder Auftrag zeigt nur die Dateien seiner Naht. In Kaskade 2 in `Feld N` meldete Harry einen
# Absturz der Seite, weil eine Funktion einen Fall durchlässt, und Marv dieselbe Lücke eine Funktion tiefer; die Seite
# fing den Fall ab, mit der Meldung aus dem Auftrag. Beide hatten sie nie gesehen.
RUFER = ("=== WER DIESE DATEIEN BENUTZT ===\nNur zum Lesen: So ruft das Programm die Dateien oben auf. Ein Fund ist, was "
         "jemand am Programm merkt oder auslösen kann: eine falsche Ausgabe, ein Absturz, verlorene oder fremde Daten. "
         "Fängt ein Aufrufer den Fall ab, ist es keiner. Behaupte über einen Aufrufer nur, was hier steht.\n")
RUFER_ZEICHEN = 12000  # alle Aufrufer zusammen


# Welle S93 (Kit-BL-658): In der ersten Kaskade einer App meldete Marv einen Absturz mit Daten von „vor der Migration“.
# Die gab es nie, denn vor dieser Kaskade gab es keine App; Gegenprobe und Test ließen den Fund trotzdem durch.
ERSTE_KASKADE = ("Vor dieser Kaskade gab es noch keinen Code, und niemand hat das Programm benutzt. Daten, Dateien und "
                 "Aufrufer in einer älteren Form gibt es nur, wenn der Auftrag sie nennt; was nur mit ihnen eintritt, "
                 "ist kein Fund.")


def erste_kaskade(wurzel, plan):
    """ERSTE_KASKADE, wenn es im Stand vor dem Plan noch keinen Code gab, sonst leer."""
    endungen = wege.endungen(wege.stack_oder_python(wurzel))
    try:
        sha = bausteine.vor_dem_plan(wurzel, plan)
        if not sha:
            return ""
        davor = bausteine.git(wurzel, "ls-tree", "-r", "-l", sha, "--", kitpfade.produktivcode())
    except bausteine.BausteinFehler:
        return ""
    # Zeile: <Rechte> blob <Hash> <Größe>\t<Pfad>; eine leere Datei (__init__.py) ist noch kein Code
    code = [z for z in davor.splitlines() if z.endswith(endungen) and z.split("\t")[0].split()[-1] != "0"]
    return "" if code else ERSTE_KASKADE


def _andere(wurzel, inhalte):
    """{Pfad: Text} der Dateien unter dem Produktivordner, die nicht in inhalte stehen."""
    wurzel, ordner, andere = Path(wurzel), Path(wurzel) / kitpfade.produktivcode(), {}
    endungen = wege.endungen(wege.stack_oder_python(wurzel))
    for pfad in sorted(ordner.rglob("*")) if ordner.is_dir() else []:
        name = pfad.relative_to(wurzel).as_posix()
        if name not in inhalte and pfad.is_file() and name.endswith(endungen):
            try:
                andere[name] = pfad.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
    return andere


# Welle S117 (Kit-BL-750): In der ersten Kaskade eines Programms in PowerShell fand Harry, dass ein Fehler der Logik das
# Menü beendet. Die Gegenprobe verwarf es: Von der Datei, deren Funktion ihn wirft, stand nur da, sie sei zu lang.
_WIRFT = re.compile(r"\b(?:throw|raise)\b[^\n]*")
WIRFT_HOECHSTENS = 6  # Zeilen mit throw oder raise je Teil, der nicht mehr passt


def _je_teil(text, knoten, frei, zuerst=lambda name: False):
    """Die Teile einer Datei (knoten aus _knoten), die zusammen unter frei Zeichen passen, als ein Text in ihrer Folge
    in der Datei; gewählt wird zuerst, wovon zuerst(name) spricht. Dazu je Teil, der nicht mehr passt, ein Satz mit dem,
    was er wirft."""
    zeilen, da, zu_lang = text.split("\n"), [], []
    for _, i in sorted((not zuerst(k[0]), i) for i, k in enumerate(knoten)):
        name, von, bis = knoten[i]
        teil = "\n".join(zeilen[von - 1:bis])
        if len(teil) + 2 * bool(da) <= frei:
            da.append((i, teil))
            frei -= len(teil) + 2 * (len(da) > 1)
            continue
        wirft = list(dict.fromkeys(w.strip()[:160] for w in _WIRFT.findall(teil)))[:WIRFT_HOECHSTENS]
        zu_lang.append((i, name + (" (darin steht: " + " · ".join(wirft) + ")" if wirft else "")))
    return "\n\n".join(teil for _, teil in sorted(da)), [satz for _, satz in sorted(zu_lang)]


def _gekuerzt(pfad, text, zu_lang, was):
    """Eine Datei im Abschnitt RUFER oder GERUFEN: text und darunter, was nur mit Namen dasteht."""
    rest = f"({was}, hier zu lang" + (f": {'; '.join(zu_lang)}" if zu_lang else "") + ")\n"
    if not text:
        return f"--- {pfad} ---\n{rest}"
    return f"--- {pfad} ---\n{bauauftrag.umzaeunen(text, wege.zaun(pfad))}" + (rest if zu_lang else "")


def rufer(wurzel, inhalte, hoechstens=RUFER_ZEICHEN):
    """Der Abschnitt RUFER mit den Dateien unter dem Produktivordner, die eine Funktion oder Klasse aus inhalte nennen,
    dann mit denen, die deren Funktionen nennen, und so weiter, die nächsten zuerst. Passt eine Datei nicht mehr ganz
    unter hoechstens Zeichen, stehen von ihr nur die Teile da, die einen der Namen nennen, und was dann noch zu lang ist,
    nur mit Namen (_je_teil, Welle S117). Leer ohne Aufrufer."""
    andere = _andere(wurzel, inhalte)
    teile_, frei, ebene = [], hoechstens, dict(inhalte)
    while ebene and andere:
        namen = {k[0] for p, t in ebene.items() for k in _knoten(p, t) if k[0]}
        if not namen:
            break
        muster = re.compile(r"(?<![\w$])(?:" + "|".join(re.escape(n) for n in sorted(namen)) + r")(?!\w)")
        ebene = {p: t for p, t in andere.items() if muster.search(t)}
        for pfad, text in ebene.items():
            del andere[pfad]
            zu_lang = []
            if len(text) > frei:
                zeilen = text.split("\n")
                nennen = [k for k in _knoten(pfad, text) if muster.search("\n".join(zeilen[k[1] - 1:k[2]]))]
                text, zu_lang = _je_teil(text, nennen, frei)
            frei -= len(text)
            teile_.append(_gekuerzt(pfad, text, zu_lang, "benutzt sie auch"))
    return f"\n{RUFER}\n" + "\n".join(teile_) if teile_ else ""


# Welle S92 (Kit-BL-649): In der Generalprobe behauptete Marv an der Hauptseite einer App, lade() lasse einen Fehler
# durch. lade() stand in einer anderen Datei und fing alles ab; weder er noch die Gegenprobe hatten sie gesehen.
GERUFEN = ("=== WAS DIESE DATEIEN SELBST RUFEN ===\nNur zum Lesen, aus anderen Dateien des Programms. Behauptet der "
           "Fund etwas über eine Funktion, die hier steht, dann gilt, was hier steht.\n")
GERUFEN_ZEICHEN = 8000  # alle zusammen


def gerufen(wurzel, inhalte, gezeigt=(), meldung="", hoechstens=GERUFEN_ZEICHEN):
    """Der Abschnitt GERUFEN mit den anderen Dateien unter dem Produktivordner, aus denen inhalte eine Funktion oder
    Klasse nennt, ohne die in gezeigt; zuerst die, von denen der Fund (meldung) spricht. Passen sie zusammen nicht unter
    hoechstens Zeichen, stehen von jeder nur die genannten Teile da, wieder zuerst die aus dem Fund, und was dann noch zu
    lang ist, mit Namen und dem, was es wirft (_je_teil, Welle S117, Kit-BL-750). Leer, wenn inhalte nichts aus einer
    anderen Datei nennt."""
    def nennt(text, name):
        return re.search(rf"(?<![\w$]){re.escape(name)}(?!\w)", text)

    alles, liste, teile_, frei = "\n".join(inhalte.values()), [], [], hoechstens
    for pfad, text in _andere(wurzel, inhalte).items():
        genannt = [k for k in _knoten(pfad, text) if k[0] and nennt(alles, k[0])]
        if genannt and pfad not in gezeigt:
            liste.append((not any(nennt(meldung, k[0]) for k in genannt), pfad, text, genannt))
    ganz = sum(len(text) for _, _, text, _ in liste) <= hoechstens
    for _, pfad, text, genannt in sorted(liste, key=lambda d: d[:2]):
        zu_lang = []
        if not ganz:
            text, zu_lang = _je_teil(text, genannt, frei, lambda name: nennt(meldung, name))
        frei -= len(text)
        teile_.append(_gekuerzt(pfad, text, zu_lang, "rufen sie auch"))
    return f"\n{GERUFEN}\n" + "\n".join(teile_) if teile_ else ""


# Welle S89 (Kit-BL-622): Mit den Aufrufern in jeder Anfrage (Welle S88) dachte Harry doppelt so lang (1319 s statt
# 672 s für zwölf Punkte), und Marv meldete etwas an einer Funktion, die er nur als Aufrufer sah; der Ort im Fund nannte
# die Datei der Naht. Jetzt sucht die Rolle ohne sie, und erst ein Fund wird mit ihnen und dem Auftrag gegengeprüft.
GEGENPROBE = """Du prüfst einen Fund aus {projekt} gegen. Wer ihn meldete, sah nur die Dateien der Naht und eine Kurzfassung dessen, was sie zusagen, nicht, wer sie benutzt, und nicht den Auftrag des Menschen. Unten stehen der Fund, die Dateien, wie sie jetzt sind, wer sie benutzt und was der Auftrag dazu sagt.

Regeln:
- Es geht nur um diesen einen Fund. Such keinen neuen.
- Geh den Weg seiner Eingabe durch das Programm: vom Aufrufer, wo sie hereinkommt, bis zu dem, was der Mensch am Ende sieht.
- Er gilt, wenn jemand ihn so am Programm merkt oder auslösen kann: eine falsche Ausgabe, ein Absturz, verlorene, falsche oder fremde Daten.
- Er gilt nicht, wenn eine andere Stelle den Fall abfängt oder so behandelt, wie es im Auftrag steht, oder wenn er etwas verlangt, das dem Auftrag widerspricht. Dass sich eine Funktion für sich allein anders verhalten könnte, reicht nicht.
- Abgefangen heißt: Der Mensch kann danach weiterarbeiten. Beendet das Programm sich an einer Eingabe, die der Auftrag erlaubt, ist das ein Absturz, auch wenn ganz außen noch jemand den Fehler fängt und eine Meldung zeigt. Sagt der Auftrag, was es dann ganz außen meldet und mit welchem Code es endet, meint er Fehler, mit denen niemand rechnet, nie eine Eingabe des Menschen.
- Eine Eingabe, die niemand so eintippt, etwa tausend Klammern ineinander, ist in einem Programm auf dem eigenen Rechner kein Fund, außer der Auftrag nennt dafür eine Grenze.
- Vermisst er einen Text auf dem Bildschirm, lies den Satz des Auftrags dazu ganz, mit allem in Backticks: Die Kurzfassung im Fund kann ihn verkürzt haben. Was der Auftrag an eine Adresse, einen Dateinamen oder einen Befehl hängt, gehört in den Code und nicht in den Text, den der Mensch liest; fehlt es nur dort, gilt der Fund nicht.
- Antworte mit genau einer Zeile, sonst nichts:
GILT: <was jemand am Programm merkt, in einem Satz>
GILT NICHT: <was den Fall abfängt oder welcher Satz des Auftrags dagegen steht, in einem Satz>"""
GEGENPROBE_ZEICHEN = 6000  # die Punkte des Auftrags zusammen
FUER_ALLE = "Und ohne eine Datei zu nennen, es gilt also für das ganze Programm:"
# Welle S92 (Kit-BL-648): Hier stand „Niemand im Programm.“ In der Generalprobe verwarf die Gegenprobe damit einen Fund
# an der Hauptseite einer App: Niemand könne ihn auslösen. Den Start, eine Seite, einen Befehl ruft aber der Mensch auf.
OHNE_RUFER = ("=== WER DIESE DATEIEN BENUTZT ===\nKeine andere Datei des Programms nennt sie. Ist darunter der Start "
              "des Programms, eine Seite oder ein Befehl, ruft der Mensch sie selbst auf und merkt, was sie tut.")
# Welle S134 (Kit-BL-822): An einer Startdatei, zu der der Auftrag nichts sagt, verwarf die Gegenprobe beim Messen einen
# echten Fund in sechs von sechs Läufen, ein Menü, das nie wieder zuging: Der Auftrag verlange das nicht
SCHWEIGT = ("(nichts zu diesen Dateien. Das spricht nicht gegen den Fund: Dann gilt, was die Kommentare im Code "
            "zusagen, und immer, dass fremder Text nie als Code läuft, auch nicht im Browser. Verwirf ihn nur, wenn "
            "ihn niemand am Programm auslösen oder merken kann.)")
# Welle S134 (Kit-BL-832): In einer Probe beschrieb der Plan die Ausgabe eines Skripts ungenau, Harry nahm das als Zusage
# und meldete die richtige Ausgabe als Fehler. Zwei Tests verlangten sie genau so, aber die Gegenprobe kannte sie nicht.
# Frank scheiterte fünfmal an ihnen, und der Mensch hätte gehört: A (empfohlen), das Kit ändert den Test
TESTS_DAZU = ("=== WAS TESTS DAZU VERLANGEN ===\nDiese Tests gab es schon vor dem Fund. Sie sind grün, und ein Fix darf "
              "keinen davon rot machen. Verlangt einer genau das, was der Fund einen Fehler nennt, ist es so vereinbart: "
              "Dann gilt der Fund nicht, außer ein Satz des Auftrags verlangt es ausdrücklich anders. Prüft keiner den "
              "Fall, sagen sie nichts über den Fund.\n")
TESTS_DAZU_ZEICHEN = 4000
# Welle S91 (Kit-BL-638): In Kaskade 4 in `Feld N` verlangte Harry eine Nummer als Text auf der Seite, die der Auftrag
# nur an die Adresse eines Links hängt; die Zeile naht: im Plan hatte die Adresse weggelassen. Die Gegenprobe ließ den
# Fund zwei von vier Mal durch, und Frank baute die Nummer ein. Beim Messen verwarf sie dafür einen echten Fund in jedem
# dritten Lauf: Sie glaubte, eine zu große Zahl laufe in PHP ins Negative um. Darum steht je Sprache dabei, was Zahlen
# und Texte an ihren Grenzen tun, jede Zeile an der Sprache selbst nachgeprüft.
SPRACHFAKTEN = {
    "php": (
        "Wird ein int beim Rechnen größer als 9223372036854775807, ist das Ergebnis ein float; es läuft nicht um und "
        "wird nicht abgeschnitten.",
        "(int) auf einen Text mit einer zu großen Zahl ergibt 9223372036854775807.",
        "Mit strict_types wirft ein float, wo int verlangt ist, TypeError, als Argument wie als Rückgabe.",
        "(string) auf ein Array ergibt den Text Array mit einer Warnung, (int) auf ein Array 1, auf ein leeres 0."),
    "js": (
        "Jede Zahl ist ein float: Über 9007199254740991 gehen Stellen verloren, nichts läuft um.",
        'Number("") ist 0, Number("abc") und Number("1,5") sind NaN; parseInt("12abc") ist 12.',
        "NaN ist mit nichts gleich, auch nicht mit sich selbst; JSON.stringify schreibt es als null.",
        "Ein Zugriff hinter das Ende eines Arrays ergibt undefined, keinen Fehler."),
    "bash": (
        "$(( )) rechnet mit 64 Bit und läuft ohne Fehler ins Negative um.",
        "Eine Zahl mit führender Null ist oktal: $((08)) ist ein Fehler.",
        "$((name)) mit einer Variable, die es nicht gibt, ist 0, mit set -u ein Fehler.",
        '[ "abc" -gt 1 ] meldet einen Fehler und zählt als falsch (Status 2).'),
    "python": (
        "int hat keine Grenze und läuft nie um; ein float rundet: 0.1 + 0.2 ist nicht 0.3.",
        'int(" 12 ") ist 12 und int("1_000") ist 1000; int("1,5") wirft ValueError.',
        'isdigit() ist auch für "²" wahr, int("²") wirft trotzdem ValueError.',
        "round(2.5) ist 2: Bei genau der Hälfte rundet Python zur geraden Zahl."),
    "flutter": (  # Welle S92 (Kit-BL-396)
        "int hat in der App 64 Bit und läuft beim Rechnen ohne Fehler ins Negative um; 7 / 2 ist 3.5, 7 ~/ 2 ist 3.",
        "int.parse('1,5') und int.parse('') werfen FormatException, int.tryParse gibt dafür null; int.parse(' 12 ') "
        "ist 12.",
        "Ein Index hinter dem Ende einer Liste wirft RangeError, first auf einer leeren StateError; ein Schlüssel, den "
        "eine Map nicht hat, ergibt null.",
        "DateTime(2026, 2, 30) und DateTime.parse('2026-02-30') ergeben ohne Fehler den 2. März; ein Tag mit "
        "Zeitumstellung hat 23 oder 25 Stunden, difference(…).inDays zählt dann einen Tag zu wenig.",
        # Generalprobe zu S92: Harry und die Gegenprobe hielten jsonEncode(liste) für einen Absturz.
        "jsonEncode ruft für jedes Objekt einer eigenen Klasse selbst toJson() auf, auch in einer Liste; einen Fehler "
        "gibt es nur, wenn die Klasse kein toJson() hat, und bei DateTime.",
        # Ebendort: Marv las die Antwort false aus der alten Klasse in die neue hinein („verschluckt Schreibfehler“).
        "SharedPreferencesAsync: setString, setBool und die anderen liefern kein bool; scheitert das Speichern, werfen "
        "sie. true oder false liefert nur die alte Klasse SharedPreferences."),
    "pwsh": (  # Welle S110 (Kit-BL-387)
        "Wird ein [int] beim Rechnen größer als 2147483647, ist das Ergebnis ein [double]; es läuft nicht um. Steht [int] "
        "vor der Variable oder dem Parameter, wirft die Zuweisung einen Fehler.",
        "Ein Parameter mit [int] macht aus Text ohne Fehler eine Zahl: aus \"\" 0, aus \"2.5\" 2, aus \"2,5\" 25; bei "
        "\"abc\" wirft er.",
        "Eine Liste mit einem Eintrag kommt aus einer Funktion oder einem Rohr als einzelner Wert zurück, eine leere als "
        "$null; in @(…) ist beides wieder eine Liste.",
        "Mit Set-StrictMode wirft ein Index hinter dem Ende einer Liste, .Count auf $null und eine Variable, die es nicht "
        "gibt; $tabelle['x'] ohne den Schlüssel x ergibt $null, $tabelle.x wirft.",
        "-eq, -contains, -match und die Schlüssel einer Hashtable unterscheiden groß und klein nicht, -ceq, -ccontains und "
        "-cmatch schon.",
        "'10' -lt '9' ist wahr: Steht links ein Text, vergleicht PowerShell Texte. Sort-Object ordnet Texte wie '10' und "
        "'9' ebenso.",
        "[int]2.5 und [Math]::Round(2.5) ergeben 2: Bei genau der Hälfte rundet .NET zur geraden Zahl.",
        # Erste Kaskade: Harry und die Gegenprobe hielten die leere Liste für null in der Datei (Welle S115, Kit-BL-741)
        "ConvertTo-Json -InputObject @() ergibt [], und @(ConvertFrom-Json -InputObject '[]') ist eine Liste ohne Eintrag; "
        "null schreibt nur ConvertTo-Json -InputObject $null."),
}
GEGENPROBE_DENKSTUFE = "medium"
_GILT = re.compile(r"^[*_`\s]*GILT( NICHT)?[*_`]*\s*:(?:[*_`]+(?=\s))?\s*(\S.*)$", re.MULTILINE)


def anfrage_gegenprobe(wurzel, plan, meldung, inhalte):
    """Die Anfrage GEGENPROBE zu einem Fund (meldung: sein Text), oder leer, wenn niemand die Dateien benutzt, sie
    selbst nichts rufen und es keinen Plan gibt: Dann sah die Rolle schon alles. Bis Welle S134 blieb sie auch mit Plan
    leer, wenn er keinen Punkt der Schnittstelle zu ihnen trug; so kam jeder Fund an einer Startdatei durch, auch einer,
    den niemand auslösen kann (Kit-BL-822)."""
    import zusagen  # spät: zusagen lädt frank wie dieses Modul
    aufrufer = rufer(wurzel, inhalte)
    pfade = [*inhalte, *re.findall(r"^--- (\S+) ---$", aufrufer, re.MULTILINE)]
    gerufene = gerufen(wurzel, inhalte, pfade, meldung)  # Welle S92 (Kit-BL-649)
    try:
        punkte_, ganz = zusagen._punkte(wurzel, plan, [], pfade), zusagen.im_ganzen(wurzel, plan)
    except (OSError, UnicodeDecodeError):
        punkte_, ganz = [], ""
    allein = not aufrufer and not punkte_ and not gerufene
    if allein and not ganz:
        return ""
    sprache = _sprache(list(inhalte))
    auftrag = "\n".join(punkte_)[:GEGENPROBE_ZEICHEN] or (SCHWEIGT if allein else "(nichts zu diesen Dateien)")
    if ganz or punkte_:  # Welle S115 (Kit-BL-741): der Plan ist da
        fuer_alle = zusagen.ohne_datei(wurzel, plan, GEGENPROBE_ZEICHEN - len(auftrag))
        auftrag += f"\n\n{FUER_ALLE}\n" + "\n".join(fuer_alle) if fuer_alle else ""
    fakten = SPRACHFAKTEN.get(sprache.name)  # Welle S91 (Kit-BL-638)
    erste = erste_kaskade(wurzel, plan)
    tests = testanpassung.zum_fund(wurzel, meldung, TESTS_DAZU_ZEICHEN)
    return "\n\n".join([
        GEGENPROBE.format(projekt=f"einem {sprache.projekt}-Projekt"),
        *([f"=== SO VERHÄLT SICH {sprache.projekt.upper()} ===\n" + "\n".join(f"- {f}" for f in fakten)]
          if fakten else []),
        *([f"=== WAS ES VORHER GAB ===\n{erste}"] if erste else []),
        *([SPEICHER_IM_BROWSER] if "localStorage" in " ".join([meldung, aufrufer, gerufene, *inhalte.values()]) else []),
        *([DATENBANK] if _mit_datenbank(sprache, [aufrufer, gerufene, *inhalte.values()]) else []),
        f"=== DER FUND ===\n{meldung.strip()}",
        "=== DATEIEN DER NAHT ===\n" + "".join(f"--- {pfad} ---\n{bauauftrag.umzaeunen(inhalt, wege.zaun(pfad))}\n"
                                              for pfad, inhalt in inhalte.items()).rstrip("\n"),
        aufrufer.strip("\n") or OHNE_RUFER,
        *([gerufene.strip("\n")] if gerufene else []),
        # Welle S92 (Kit-BL-650): „bleiben nach dem Neustart“ steht oft nur in diesem einen Satz
        "=== WAS DER AUFTRAG DAZU SAGT ===\n" + (f"Im Ganzen: {ganz}\n\n" if ganz else "") + auftrag,
        *([TESTS_DAZU + bauauftrag.umzaeunen(tests, "python").rstrip("\n")] if tests else [])]) + "\n"


def gegenprobe_lesen(text):
    """(gilt, Satz) aus der Antwort auf GEGENPROBE; None, wenn sie keine Zeile GILT oder GILT NICHT trägt oder beide."""
    treffer = _GILT.findall(text.replace("\r\n", "\n"))
    if len({nicht for nicht, _ in treffer}) != 1:
        return None
    nicht, satz = treffer[-1]
    satz = " ".join(satz.split())
    for marke in ("**", "*", "`"):  # eine ohne Gegenstück umschloss die ganze Zeile
        if satz.count(marke) % 2:
            satz = satz.removesuffix(marke) if satz.endswith(marke) else satz.removeprefix(marke)
    return not nicht, satz.strip()


TEIL = ("=== TEIL {k} VON {n} ===\nDer Auftrag blieb zweimal ohne Antwort; dieser Teil zeigt nur {was}. Melde einen "
        "Fund nur, wenn er in diesem Teil steckt.\n")


def _diff_je_datei(diff):
    """Der Diff je Datei als {Pfad: Abschnitt ab der Zeile diff --git} (K25)."""
    abschnitte, pfad = {}, None
    for zeile in diff.split("\n"):
        m = re.match(r"diff --git a/(\S+) b/", zeile)
        if m:
            pfad = m.group(1)
            abschnitte[pfad] = []
        if pfad:
            abschnitte[pfad].append(zeile)
    return {p: "\n".join(z).rstrip("\n") + "\n" for p, z in abschnitte.items()}


def _hunks(diff, bereiche):
    """Der Kopf des Diffs und die Hunks, deren neue Zeilen einen der Bereiche (von, bis) berühren (K25); leer, wenn
    keiner."""
    zeilen = diff.split("\n")
    erster = next((i for i, z in enumerate(zeilen) if z.startswith("@@")), len(zeilen))
    behalten, an = [], False
    for zeile in zeilen[erster:]:
        m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", zeile)
        if m:
            von, zahl = int(m.group(1)), max(int(m.group(2) or 1), 1)
            an = any(von <= bis and von + zahl - 1 >= a for a, bis in bereiche)
        if an:
            behalten.append(zeile)
    return "\n".join(zeilen[:erster] + behalten).rstrip("\n") + "\n" if behalten else ""


def teiltexte(rolle, punkt, fokus, diff, inhalte):
    """Die Aufträge der Teile eines Punkts (K25, BL-34), höchstens teile.TEILE, je mit TEIL am Ende: bei zwei und mehr
    Dateien je Gruppe von Dateien mit ihrem Diff; bei einer Datei je Gruppe der Funktionen und Klassen, die der Punkt
    nennt (nennt er keine: alle), mit den Hunks, die sie berühren. Leer bei einer Datei mit weniger als zwei."""
    pfade = list(inhalte)
    texte = []
    if len(pfade) >= 2:
        je_datei = _diff_je_datei(diff)
        gruppen = teile.gruppen(pfade)
        for k, gruppe in enumerate(gruppen, 1):
            text = anfrage(rolle, punkt, *fokus, "".join(je_datei.get(p, "") for p in gruppe),
                           {p: inhalte[p] for p in gruppe})
            texte.append(text + TEIL.format(k=k, n=len(gruppen), was=", ".join(gruppe)))
        return texte
    if not pfade:
        return []
    pfad, inhalt = pfade[0], inhalte[pfade[0]]
    knoten = _knoten(pfad, inhalt)  # je Funktion (Name, erste Zeile, letzte Zeile), ab 1
    if len(knoten) < 2:
        return []
    klein = punkt.lower()
    genannt = [k for k in knoten if re.search(r"(?<![\w-])" + re.escape(k[0].lower()) + r"(?![\w-])", klein)]
    zeilen = inhalt.split("\n")
    gruppen = teile.gruppen(genannt or knoten)
    for k, gruppe in enumerate(gruppen, 1):
        bereiche = [(a, b) for _, a, b in gruppe]
        code = "\n\n\n".join("\n".join(zeilen[a - 1:b]) for a, b in bereiche) + "\n"
        name = f"{pfad} ({', '.join(n for n, _, _ in gruppe)})"
        text = anfrage(rolle, punkt, *fokus, _hunks(diff, bereiche), {name: code})
        texte.append(text + TEIL.format(k=k, n=len(gruppen), was=name))
    return texte


_HUNK = re.compile(r"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def funktionskoepfe(diff, alt, neu):
    """Der Diff mit Köpfen, die sagen, wo geändert wurde (Welle S73, Kit-BL-573). git schreibt hinter @@ … @@ die
    Zeile vor dem Abschnitt, etwa def _cmd_spieltag(…), auch wenn darunter eine neue Funktion beginnt; in Kaskade 7
    von `Feld L` las Harry daraus, die alte Funktion habe sich geändert. Jetzt steht dort „geändert:“ und die
    Funktionen und Klassen (_knoten), zu denen die geänderten Zeilen gehören: hinzugefügte im neuen Stand, entfernte
    im alten; „(neu)“, wenn es sie vorher nicht gab, „(entfernt)“, wenn es sie nachher nicht gibt. Ohne solche Zeilen
    bleibt nur @@ … @@. alt und neu: {Pfad: Inhalt}; fehlt eine Datei darin, verliert ihr Abschnitt nur den Text von
    git."""
    raus, pfad, offen = [], None, None

    def schliessen():
        if offen is None:
            return
        kopf = offen["kopf"]
        if pfad in alt and pfad in neu:
            k_alt, k_neu = _knoten(pfad, alt[pfad]), _knoten(pfad, neu[pfad])
            n_alt, n_neu = {k[0] for k in k_alt}, {k[0] for k in k_neu}
            namen = []
            for knoten, zeilen in ((k_neu, offen["plus"]), (k_alt, offen["minus"])):
                for z in zeilen:
                    for name, a, b in knoten:
                        if a <= z <= b and name not in namen:
                            namen.append(name)
            teile = [n + (" (neu)" if n not in n_alt else " (entfernt)" if n not in n_neu else "") for n in namen]
            if teile:
                kopf += " geändert: " + ", ".join(teile)
        raus.append(kopf)
        raus.extend(offen["zeilen"])

    for zeile in diff.split("\n"):
        m = re.match(r"diff --git a/\S+ b/(\S+)$", zeile)
        h = None if m else _HUNK.match(zeile)
        if m or h:
            schliessen()
            offen = None
        if m:
            pfad = m.group(1)
        if h:
            offen = {"kopf": h.group(0), "zeilen": [], "minus": [], "plus": [], "alt": int(h.group(1)),
                     "neu": int(h.group(2))}
            continue
        if offen is None:
            raus.append(zeile)
            continue
        offen["zeilen"].append(zeile)
        if zeile.startswith("+"):
            offen["plus"].append(offen["neu"])
            offen["neu"] += 1
        elif zeile.startswith("-"):
            offen["minus"].append(offen["alt"])
            offen["alt"] += 1
        elif zeile.startswith(" "):
            offen["alt"] += 1
            offen["neu"] += 1
    schliessen()
    return "\n".join(raus)


def alte_inhalte(wurzel, von, pfade):
    """{Pfad: Inhalt am Stand von} für funktionskoepfe (Welle S73); ein Pfad, den git dort nicht kennt, fehlt."""
    inhalte = {}
    for pfad in pfade:
        try:
            inhalte[pfad] = bausteine.git(wurzel, "show", f"{von}:{pfad}")
        except bausteine.BausteinFehler:
            continue
    return inhalte


def _knoten(pfad, inhalt):
    """Die Funktionen und Klassen oberster Ebene einer Datei als (Name, erste Zeile, letzte Zeile), Zeilen ab 1, mit
    Dekoratoren; in Bash (Welle S8c1) die Funktionen nach bashteile. Leer, wenn sich die Datei nicht lesen lässt."""
    # Welle S75c (Kit-BL-395): JavaScript; S84a: PHP; S92: Dart; S110: PowerShell
    if pfad.endswith((".sh", ".js", ".php", ".dart", ".ps1")):
        modul = {".js": jsteile, ".php": phpteile, ".dart": dartteile, ".ps1": pwshteile}.get(Path(pfad).suffix, bashteile)
        try:
            alle = modul.teile(inhalt)
        except modul.TeilFalsch:
            return []
        if modul is not bashteile:
            knoten, i = [], 0
            for t in alle:
                if t.art in ("funktion", "klasse", "zuweisung", "konstante"):
                    knoten.append((t.name, i + 1, i + len(t.zeilen)))
                i += len(t.zeilen)
            return knoten
        knoten, i = [], 0
        for t in alle:
            if t.art == "funktion":
                knoten.append((t.name, i + 1, i + len(t.zeilen)))
            i += len(t.zeilen)
        return knoten
    try:
        baum = ast.parse(inhalt)
    except SyntaxError:
        return []
    return [(k.name, min([k.lineno] + [d.lineno for d in k.decorator_list]), k.end_lineno) for k in baum.body
            if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]


def lies_antwort(text):
    """None bei KEIN FUND, sonst der Fund: titel und die Felder aus FELDER (Schweregrad als Text, die anderen als
    Liste ihrer Zeilen); jede andere Antwort ist FormFalsch (K23)."""
    zeilen = [z.rstrip() for z in text.replace("\r\n", "\n").strip().split("\n")]
    if len(zeilen) >= 2 and zeilen[0].startswith("```") and zeilen[-1].strip() == "```":
        zeilen = [z.rstrip() for z in "\n".join(zeilen[1:-1]).strip().split("\n")]
    if re.fullmatch(r"kein fund\.?", " ".join(zeilen).strip().lower()):
        return None
    if not zeilen[0].startswith("### ") or not zeilen[0][4:].strip():
        raise FormFalsch("die erste Zeile ist nicht ### <Kurztitel>")
    fund, feld = {"titel": zeilen[0][4:].strip()}, None
    for zeile in zeilen[1:]:
        m = re.match(r"-\s+\*\*([^*]+)\*\*:\s*(.*)$", zeile)
        if m:
            feld = m.group(1).strip() if m.group(1).strip() in FELDER else None
            if feld in fund:
                raise FormFalsch(f"Feld {feld} doppelt")
            if feld:
                fund[feld] = [m.group(2).strip()] if m.group(2).strip() else []
        elif feld and zeile.strip():
            fund[feld].append(zeile.strip())
    fehlt = [f for f in FELDER if not fund.get(f)]
    if fehlt:
        raise FormFalsch("es fehlt: " + ", ".join(fehlt))
    fund["Schweregrad"] = " ".join(fund["Schweregrad"]).lower()
    if fund["Schweregrad"] not in SCHWEREGRADE:
        raise FormFalsch(f"Schweregrad unbekannt: {fund['Schweregrad']}")
    return fund


OFFENE = ("offen", frank.OFFEN, frank.AN_AXEL, frank.FIX_PLAN, frank.AN_MENSCH)


def zusage(erwartung):
    """Die Zusage aus Zusicherung "<Zusage>" in geraden Anführungszeichen, klein und mit einfachem Leerraum; sonst
    None (K25)."""
    m = re.search(r'Zusicherung[^"]*"([^"]+)"', erwartung)
    return " ".join(m.group(1).lower().split()) if m else None


def doppel(text, fund, eigene):
    """Die Nummer eines offenen Funds mit gleicher Zusage und gleichem Ort (K25), sonst None. Offen heißt ein Status
    aus OFFENE; der Ort sind die Dateien unter src/ in Backticks in der Zeile Ort des Fixes."""
    neu = zusage(" ".join(fund["Erwartung"]))
    if neu is None:
        return None
    for hm in frank.offene(text, OFFENE):
        try:
            zeilen = frank.fund(text, hm)["block"].split("\n")
        except frank.FrankFalsch:
            continue
        i = next((j for j, z in enumerate(zeilen) if z.startswith("- **Erwartung**:")), None)
        erwartung = []
        for z in zeilen[i:] if i is not None else []:
            if erwartung and not z.startswith("  "):
                break
            erwartung.append(z)
        ort = next((z for z in zeilen if z.startswith("- **Ort des Fixes**:")), "")
        if (zusage(" ".join(erwartung)) == neu
                and set(re.findall(r"`(src/[^`]+\.(?:py|sh|js|php|dart|html|css))`", ort)) == set(eigene)):  # BL-631
            return hm
    return None


GEMELDET_HOECHSTENS = 12  # Welle S71: die neuesten offenen Funde im Auftrag eines Punkts
GEMELDET_REALITAET = 260  # Zeichen der Realität je Fund
GEMELDET = ("\n=== SCHON GEMELDET ===\nDiese Funde sind gemeldet und noch nicht behoben; ihre Realität sagt, wo der "
            "Code den Fehler macht. Melde keinen davon noch einmal, auch nicht mit anderen Worten, von einer anderen "
            "Naht aus oder über einen anderen Aufruf. Macht eine Stelle im Code, die keine dieser Realitäten nennt, "
            "denselben Fehler, ist das ein neuer Fund: Nenne die Stelle dann im Titel.\n")


def realitaet(block):
    """Das Feld Realität eines Fundblocks mit seinen Folgezeilen, Leerraum einfach; leer, wenn es fehlt."""
    zeilen = block.split("\n")
    i = next((j for j, z in enumerate(zeilen) if z.startswith("- **Realität**:")), None)
    if i is None:
        return ""
    teile = [zeilen[i][len("- **Realität**:"):]]
    for z in zeilen[i + 1:]:
        if not z.startswith("  "):
            break
        teile.append(z)
    return " ".join(" ".join(teile).split())


def gemeldet(text):
    """Der Abschnitt SCHON GEMELDET für den Auftrag eines Punkts (Welle S71, Kit-BL-568): je offener Fund des
    Beutebuchs (OFFENE) Nummer, Titel und der Anfang der Realität, die neuesten GEMELDET_HOECHSTENS; leer, wenn keiner
    offen ist. In Kaskade 6 von `Feld L` sahen Harry und Marv nicht, was schon gemeldet war: Von zwölf Funden waren
    sieben Doppel desselben Fehlers, und einer widersprach dem ersten. Die Realität nennt die Stelle im Code (der Ort
    des Fixes nennt jede Funktion, die der Fund erwähnt); dieselbe Formel an einer zweiten Stelle war ein echter
    zweiter Fund und soll es bleiben."""
    zeilen = []
    for hm in frank.offene(text, OFFENE)[-GEMELDET_HOECHSTENS:]:
        try:
            f = frank.fund(text, hm)
        except frank.FrankFalsch:
            continue
        real = realitaet(f["block"])
        if len(real) > GEMELDET_REALITAET:
            real = real[:GEMELDET_REALITAET].rstrip() + " …"
        zeilen.append(f"- {hm} — {f['titel']}" + (f". Realität: {real}" if real else ""))
    return GEMELDET + "\n".join(zeilen) + "\n" if zeilen else ""


VERMUTET = ("\n=== SCHON VERMUTET ===\nDas hat {andere} in dieser Kaskade gemeldet, und das Kit fand keinen Test, der es "
            "zeigt; der Mensch entscheidet darüber. Melde nichts davon noch einmal, auch nicht mit anderen Worten.\n")


def vermutet(rolle, plan):
    """Welle S105 (Kit-BL-714): Was die andere Prüfrolle an diesem Plan meldete und kein Test zeigte (vermutung), je
    Titel und Anfang der Realität; leer, wenn nichts. In einem Projekt meldeten Harry und Marv dieselbe Ausnahme ohne
    Zugangsdaten; der Test dafür scheiterte zweimal, je vier Minuten lang, und der Mensch las beide."""
    andere, zeilen = "harry" if rolle == "marv" else "marv", []
    ordner = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / andere
    for pfad in sorted(ordner.glob(f"{Path(plan).stem}-punkt-*.md")):
        text = pfad.read_text(encoding="utf-8", errors="replace")
        titel = re.search(r"(?m)^### (?:HM-\d+ — )?(.+)$", text)
        if titel and "\nGrund: kein roter Test" in text:
            real = realitaet(text)
            real = real if len(real) <= GEMELDET_REALITAET else real[:GEMELDET_REALITAET].rstrip() + " …"
            zeilen.append(f"- {titel.group(1).strip()}" + (f". Realität: {real}" if real else ""))
    return (VERMUTET.format(andere=NAME[andere]) + "\n".join(zeilen[-GEMELDET_HOECHSTENS:]) + "\n") if zeilen else ""


def ziel(hm, eigene):
    """Der Reproducer-Test des Funds: tests/test_hm<n>_<Stamm der ersten Datei>.py (K23), ein - im Stamm als _ (ein
    Skript wie haus-assistent.sh, Welle S8c1)."""
    return f"tests/test_{hm.lower().replace('-', '')}_{Path(eigene[0]).stem.replace('-', '_')}.py"


def ort_namen(fund, inhalte):
    """Die Funktionen und Klassen oberster Ebene der Dateien, die der Fund in Reproschritten, Erwartung oder Realität
    in Backticks nennt, auch als modul.name oder name(...), in der Folge der Dateien (K25). In Dart (Welle S92,
    Kit-BL-396) steht der Code einer Seite in Klassen: Dort zählt bei Posten.fromJson die Klasse Posten, und ein Wort,
    das nur in einer Klasse der Dateien steht (_eintragen), nennt diese Klasse."""
    worte, klassen = set(), set()
    for feld in FELDER[1:]:
        for stueck in re.findall(r"`([^`]+)`", " ".join(fund[feld])):
            klassen.update(re.findall(r"\b(_*[A-Z]\w*)\.(?=[A-Za-z_])", stueck))
            stueck = re.sub(r"[A-Za-z_]\w*\.(?=[A-Za-z_]\w*)", "", stueck)
            worte.update(re.findall(r"[A-Za-z_]\w*", stueck))
    klassen.update(frank.dart_klassen(worte, inhalte).values())
    namen = []
    for pfad, inhalt in inhalte.items():
        gesucht = worte | klassen if pfad.endswith(".dart") else worte
        namen += [k[0] for k in _knoten(pfad, inhalt) if k[0] in gesucht and k[0] not in namen]
    return namen


def block(hm, rolle, fund, eigene, test, stand, namen=(), angreifer=None):
    """Der Fundblock in der Form der Vorlage im Beutebuch, dazu Ort des Fixes (K23), mit den Funktionen aus namen
    (K25); ab der zweiten Zeile eines Felds eingerückt. angreifer statt „<Rolle> (lokal)“: ein Frank-Fix (Welle S64,
    Kit-BL-552)."""
    zeilen = [f"### {hm} — {fund['titel']}", f"- **Angreifer**: {angreifer or NAME[rolle] + ' (lokal)'}",
              f"- **Schweregrad**: {fund['Schweregrad']}", f"- **Status**: {frank.OFFEN}",
              f"- **Stand**: {date.today().isoformat()} — {stand}"]
    for feld in FELDER[1:]:
        erste, *rest = fund[feld]
        zeilen += [f"- **{feld}**: {erste}"] + [f"  {z}" for z in rest]
    ort = ", ".join(f"`{p}`" for p in eigene) + (" (" + ", ".join(f"`{n}`" for n in namen) + ")" if namen else "")
    zeilen += ["- **Ort des Fixes**: " + ort, f"- **Reproducer-Test**: `{test}`"]
    return "\n".join(zeilen) + "\n"


def anhaengen(text, neu):
    """Das Beutebuch mit dem Block am Ende (Kit-BL-254), eine Leerzeile davor, mit LF (K23)."""
    return text.replace("\r\n", "\n").rstrip("\n") + "\n\n" + neu


def vermutung(rolle, plan, i, punkt, antwort, grund):
    """Eine Vermutung ohne roten Test als Notiz <Notizordner>/<rolle>/<Plan>-punkt-<i>.md, nicht im Beutebuch;
    liefert den Pfad (K23)."""
    pfad = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / rolle / f"{Path(plan).stem}-punkt-{i}.md"
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(f"# Vermutung {NAME[rolle]} lokal: Punkt {i} aus {plan}\n\nGrund: {grund}\n\n## Punkt\n\n{punkt}\n\n"
                    f"## Antwort\n\n{antwort.strip()}\n", encoding="utf-8", newline="\n")
    return pfad


def gilt_nicht_ablegen(rolle, plan, i, punkt, antwort, satz):
    """Was die Gegenprobe verwarf, als Notiz <Notizordner>/<rolle>/gilt-nicht/<Plan>-punkt-<i>.md; liefert den Pfad.
    Ein eigener Ordner: Der Mensch entscheidet darüber nicht, darum lesen ihn weder fakten noch frankfix."""
    pfad = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / rolle / "gilt-nicht"
    pfad = pfad / f"{Path(plan).stem}-punkt-{i}.md"
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(f"# Gilt nicht, {NAME[rolle]} lokal: Punkt {i} aus {plan}\n\nGrund: {satz}\n\n## Punkt\n\n"
                    f"{punkt}\n\n## Antwort\n\n{antwort.strip()}\n", encoding="utf-8", newline="\n")
    return pfad


def aus_teilen(letzte):
    """Ein Ergebnis für den Punkt aus den Teilen (K25, BL-34); letzte: je Teil (Ergebnis oder None, Grund) seines
    letzten Versuchs. Ein Fund in einem Teil gilt für den ganzen Punkt; sonst die erste Antwort nicht in Form, sonst
    der erste Teil. Fehlt einem Teil die Antwort und hat keiner einen Fund: (None, Grund)."""
    arten = []
    for erg, grund in letzte:
        if grund:
            arten.append(None)
            continue
        try:
            antwort = lies_antwort(erg.text)
        except FormFalsch:
            arten.append("form")
            continue
        if antwort is not None:
            arten.append("fund")
        elif erg.text.strip().lower() == "kein fund":
            arten.append("ohne")
        else:
            arten.append("ohne_variant")
    if "fund" in arten:
        return letzte[arten.index("fund")][0], ""
    if None in arten:
        k = arten.index(None)
        return None, f"auch in Teilen ohne Antwort (Teil {k + 1} von {len(letzte)}): {letzte[k][1]}"
    if "form" in arten:
        return letzte[arten.index("form")][0], ""
    return letzte[0][0], ""


def leer_ablegen(rolle, plan, punkt, nr, erg):
    """Rohtext und Ende des Denkens einer leeren Antwort als Notiz <Notizordner>/<rolle>/<Plan>-punkt-<punkt>-leer-
    <nr>.md (K25, BL-34); liefert den Pfad."""
    ordner = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / rolle
    pfad = ordner / f"{Path(plan).stem}-punkt-{punkt}-leer-{nr}.md"
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(f"# Leere Antwort {NAME[rolle]} lokal: Punkt {punkt}, Versuch {nr}\n\n## Antwort vor dem "
                    f"Bereinigen\n\n{bauauftrag.umzaeunen(getattr(erg, 'roh', '') or '(leer)')}\n## Ende des Denkens"
                    f"\n\n{bauauftrag.umzaeunen(getattr(erg, 'denken', '') or '(leer)')}", encoding="utf-8",
                    newline="\n")
    return pfad


def next_id(wurzel):
    """Die nächste freie Nummer über das Werkzeug des Kits, mit dem Archiv des Projekts; scheitert es: SweepFalsch."""
    r = subprocess.run([sys.executable, str(frank.WERKZEUG), "--pfad", str(Path(wurzel) / frank.BEUTEBUCH),
                        "--archiv-pfad", str(Path(wurzel) / ARCHIV), "next-id"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    hm = r.stdout.strip()
    if r.returncode != 0 or not re.fullmatch(r"HM-\d+", hm):
        raise SweepFalsch(f"next-id gescheitert: {(r.stderr or r.stdout).strip()[-300:]}")
    return hm


DENKSTUFEN = ("medium", "low")


def suche(url, modell, text):
    """Die Suche für einen Punkt (K24): Grenze ist der Rest des Fensters. Ist die Antwort leer oder abgeschnitten,
    folgt ein zweiter Versuch mit kurzer Denkstufe. Liste der Versuche als (Ergebnis oder None, Grund, Sekunden)."""
    grenze = lmsteuerung.FENSTER[modell] - bauauftrag.schaetze(text)
    versuche = []
    for denkstufe in DENKSTUFEN:
        start = time.monotonic()
        try:
            erg, grund = openrouter.auftrag(url, modell, text, max_tokens=grenze, denkstufe=denkstufe), ""
        except lmrest.AntwortUnbrauchbar as e:
            erg, grund = getattr(e, "ergebnis", None), f"Antwort unbrauchbar: {e}"
        versuche.append((erg, grund, round(time.monotonic() - start, 2)))
        if not grund or erg is None:
            break
    return versuche


def _gegenprobe_fragen(url, modell, text):
    return openrouter.auftrag(url, modell, text, denkstufe=GEGENPROBE_DENKSTUFE,
                              max_tokens=lmsteuerung.FENSTER[modell] - bauauftrag.schaetze(text))


def _ohne_fund(antwort):
    try:
        return lies_antwort(antwort) is None
    except FormFalsch:
        return False


def gegenprobe(wurzel, rolle, plan, i, url, meldung, inhalte):
    """Welle S89 (Kit-BL-622): Ein Fund (meldung) mit den Aufrufern und dem Auftrag gegengeprüft, eine Anfrage
    (anfrage_gegenprobe) mit eigener Zeile im Protokoll, Quelle <Plan>#punkt-<i>-gegenprobe. Liefert (gilt, Satz). Ohne
    Aufrufer und Auftrag, ohne Antwort, mit einer nicht in Form oder zu groß für ein Modell gilt der Fund, ohne Satz:
    Dann entscheidet wie bisher der Test."""
    text = anfrage_gegenprobe(wurzel, plan, meldung, inhalte)
    modell = bauauftrag.modell_fuer(text) if text else None
    if modell is None:
        return True, ""
    start, erg, grund, laden_s = time.monotonic(), None, "", None
    try:
        with openrouter.sitzung(url) as sitzung:
            laden_s = sitzung.modell(modell)
            erg = _gegenprobe_fragen(url, modell, text)
    except lmrest.AntwortUnbrauchbar as e:
        grund = f"Antwort unbrauchbar: {e}"
    urteil = gegenprobe_lesen(erg.text) if erg is not None else None
    if erg is not None and urteil is None:
        grund = "Antwort nicht in Form: weder GILT noch GILT NICHT"
    zahlen = {} if erg is None else {k: getattr(erg, k, None) for k in ("einlesen_s", "erzeugen_s", "prompt_token",
                                                                       "ausgabe_token", "denk_token")}
    protokoll.anhaengen(Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen"), art=rolle,
                        quelle=f"{plan}#punkt-{i}-gegenprobe", modell=modell, ergebnis="fehler" if grund else "ok",
                        grund=grund, exit=0, sekunden=round(time.monotonic() - start, 2), laden_s=laden_s, **zahlen)
    return urteil or (True, "")


def _punkt_lesen(wurzel, rolle, plan, punkt, fokus, von, stand, geaendert):
    """Was der Auftrag zu einem Fokus-Punkt braucht: (Dateien, Diff, Inhalte, Fokus, Text ohne die gemeldeten Funde);
    ein Satz, wenn der Punkt nicht prüfbar ist."""
    eigene = dateien(punkt, geaendert, wege.endungen(wege.stack_oder_python(wurzel)))
    if not eigene:
        return "nicht geprüft — der Punkt nennt keine geänderte Datei unter src/"
    diff = bausteine.git(wurzel, "diff", "--diff-filter=M", von, stand, "--", *eigene)
    try:
        inhalte = {p: (wurzel / p).read_text(encoding="utf-8") for p in eigene}
    except UnicodeDecodeError as e:
        return f"nicht geprüft — Datei nicht als UTF-8 lesbar: {e}"
    diff = funktionskoepfe(diff, alte_inhalte(wurzel, von, eigene), inhalte)  # Welle S73 (Kit-BL-573)
    erste = erste_kaskade(wurzel, plan)
    fokus = ([*fokus[0], erste], *fokus[1:]) if erste else fokus
    text = (anfrage(rolle, punkt, *fokus, diff, inhalte) + dienstfelder.abschnitt(wurzel, inhalte)  # Kit-BL-566
            + projektregeln.fuer_die_pruefung(wurzel))  # Welle S98 (Kit-BL-689)
    return eigene, diff, inhalte, fokus, text


def _schon(wurzel, rolle, plan):
    """Die offenen Funde des Beutebuchs für einen Auftrag (gemeldet, Welle S71, Kit-BL-568) und was die andere Rolle an
    diesem Plan schon vermutete (vermutet, Welle S105)."""
    return gemeldet((Path(wurzel) / frank.BEUTEBUCH).read_text(encoding="utf-8")) + vermutet(rolle, plan)


class Merkzettel:
    """Welle S104 (Kit-BL-712): was ein Lauf schon geprüft hat, je Punkt sein Ergebnis, unter angefangen.json im
    Notizordner der Rolle. Hält der Lauf an (Strg+C, LM Studio weg), fragt der nächste diese Punkte nicht noch einmal;
    kommt er ans Ende, ist die Datei weg. Der Schlüssel ist der Auftrag des Punkts ohne die gemeldeten Funde: Ändern
    sich Code, Diff oder Fokus, gilt das Ergebnis nicht mehr. Was das Modell nicht beantworten konnte, steht nicht da."""
    GILT = ("fund", "vermutung", "ohne")

    def __init__(self, rolle):
        self.datei = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / rolle / "angefangen.json"
        try:
            wert = json.loads(self.datei.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            wert = None
        self.punkte = wert if isinstance(wert, dict) else {}

    @staticmethod
    def schluessel(gelesen):
        return hashlib.sha256(gelesen[4].encode("utf-8")).hexdigest() if isinstance(gelesen, tuple) else ""

    def schon(self, schluessel):
        """(Art, Text) eines Punkts aus dem angehaltenen Lauf, sonst None."""
        wert = self.punkte.get(schluessel)
        return tuple(wert) if isinstance(wert, list) and len(wert) == 2 and wert[0] in self.GILT else None

    def setzen(self, schluessel, art, zeile):
        if schluessel and art in self.GILT:
            self.punkte[schluessel] = [art, zeile]
            self.datei.parent.mkdir(parents=True, exist_ok=True)
            self.datei.write_text(json.dumps(self.punkte, ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                                  newline="\n")

    def weg(self):
        self.datei.unlink(missing_ok=True)


def _voraus(betrieb, wurzel, rolle, plan, naht, fokus, von, stand, geaendert, fertig=()):
    """Welle S96 (Kit-BL-694): fragt alle Punkte im Voraus, samt der Gegenprobe zu dem, was einer meldet, ohne die in
    fertig (Merkzettel).
    Liefert die offenen Funde, mit denen es fragte (pruefe_punkt, voraus). Harry und Marv prüften im Feld 18 Punkte
    einen nach dem anderen, eine Viertelstunde lang."""
    schon = _schon(wurzel, rolle, plan)
    url = os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL

    def kette(text, inhalte):
        erg, grund, _ = suche(url, bauauftrag.modell_fuer(text), text)[-1]
        try:
            fund = None if grund else lies_antwort(erg.text)
        except FormFalsch:
            fund = None
        probe = anfrage_gegenprobe(wurzel, plan, erg.text, inhalte) if fund else ""
        if probe and bauauftrag.modell_fuer(probe):
            _gegenprobe_fragen(url, bauauftrag.modell_fuer(probe), probe)

    for i, punkt in enumerate(naht, 1):
        if i in fertig:
            continue
        gelesen = _punkt_lesen(wurzel, rolle, plan, punkt, fokus, von, stand, geaendert)
        if isinstance(gelesen, tuple) and bauauftrag.modell_fuer(gelesen[4] + schon):
            betrieb.voraus(f"{NAME[rolle]}, Punkt {i}", gelesen[4] + schon,
                           lambda text=gelesen[4] + schon, inhalte=gelesen[2]: kette(text, inhalte), i)
    return schon


def pruefe_punkt(wurzel, rolle, plan, i, punkt, fokus, von, stand, geaendert, voraus=None):
    """Ein Fokus-Punkt (K23): (Art, Text), Art fund, ohne, vermutung, ungeprueft oder an_menschen (K25: auch in Teilen
    ohne Antwort). Was die Rolle meldet, prüft seit Welle S89 erst gegenprobe gegen; hält es nicht, ist der Punkt ohne
    Befund, mit dem Grund. Ein Fund steht dann im Beutebuch und wird zum Auftrag für Frank; ohne roten Test nimmt der
    Lauf ihn wieder heraus. voraus sind die offenen Funde, mit denen _voraus fragte (Welle S96): Kam seither einer
    dazu, gilt eine Antwort ohne Fund weiter; meldet sie etwas, fragt der Punkt mit den Funden von jetzt neu."""
    wurzel = Path(wurzel)
    gelesen = _punkt_lesen(wurzel, rolle, plan, punkt, fokus, von, stand, geaendert)
    if isinstance(gelesen, str):
        return "ungeprueft", gelesen
    eigene, diff, inhalte, fokus, text = gelesen
    # Welle S71 (Kit-BL-568): die offenen Funde des Beutebuchs, damit keiner sie ein zweites Mal meldet. Die Aufrufer
    # (rufer, Welle S88) stehen seit Welle S89 nur in der Gegenprobe eines Funds (Kit-BL-622)
    schon = _schon(wurzel, rolle, plan)
    betrieb = zugleich.laeuft()
    if betrieb is not None and voraus not in (None, schon):
        vorab = betrieb.vorab(text + voraus)
        if vorab is not None and _ohne_fund(vorab.text):
            schon = voraus
    text += schon
    modell = bauauftrag.modell_fuer(text)
    if modell is None:
        return "ungeprueft", f"nicht geprüft — Auftrag zu groß ({bauauftrag.schaetze(text)} Token geschätzt)"
    url = os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL
    start, grund = time.monotonic(), ""
    laden_s = None
    erg = None
    try:
        with openrouter.sitzung(url) as sitzung:
            laden_s = sitzung.modell(modell)
            versuche = suche(url, modell, text)
            teil_versuche = []
            if versuche[-1][1] and versuche[-1][0] is not None:
                teil_versuche = [suche(url, modell, t + schon) for t in teiltexte(rolle, punkt, fokus, diff, inhalte)]
    except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as e:
        notizen_pfad = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen")
        notizen_pfad.mkdir(parents=True, exist_ok=True)
        protokoll.anhaengen(notizen_pfad, art=rolle, quelle=f"{plan}#punkt-{i}", modell=modell,
                            ergebnis="fehler", grund=str(e), exit=4,
                            sekunden=round(time.monotonic() - start, 2), laden_s=laden_s)
        raise
    for t, liste in enumerate([versuche] + teil_versuche):
        stelle = f"{i}-teil-{t}" if t else i
        for nr, (erg, grund, sekunden) in enumerate(liste, 1):
            zahlen = {} if erg is None else {k: getattr(erg, k) for k in ("einlesen_s", "erzeugen_s", "prompt_token",
                                                                           "ausgabe_token", "denk_token")}
            protokoll.anhaengen(Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen"), art=rolle,
                                quelle=f"{plan}#punkt-{stelle}", modell=modell, ergebnis="fehler" if grund else "ok",
                                grund=grund, exit=0, sekunden=sekunden,
                                laden_s=laden_s if nr == 1 and not t else None, versuch=nr, **zahlen)
            if erg is not None and grund.endswith("leere Antwort"):
                leer_ablegen(rolle, plan, stelle, nr, erg)
    erg, grund = versuche[-1][0], versuche[-1][1]
    if grund and teil_versuche:
        erg, grund = aus_teilen([liste[-1][:2] for liste in teil_versuche])
    if grund:
        if versuche[-1][0] is None:
            return "ungeprueft", f"nicht geprüft — {grund}"
        return "an_menschen", f"an den Menschen — {grund}"
    try:
        fund = lies_antwort(erg.text)
    except FormFalsch as e:
        return "vermutung", f"Vermutung: {vermutung(rolle, plan, i, punkt, erg.text, f'Antwort nicht in Form: {e}')}"
    if fund is None:
        return "ohne", "geprüft, ohne Befund"
    gleich = doppel((wurzel / frank.BEUTEBUCH).read_text(encoding="utf-8"), fund, eigene)
    if gleich:
        return "vermutung", f"Doppel von {gleich}: {vermutung(rolle, plan, i, punkt, erg.text, f'Doppel von {gleich}')}"
    gilt, satz = gegenprobe(wurzel, rolle, plan, i, url, erg.text, inhalte)  # Welle S89 (Kit-BL-622)
    if not gilt:
        gilt_nicht_ablegen(rolle, plan, i, punkt, erg.text, satz)
        return "ohne", f"geprüft, ohne Befund; „{fund['titel']}“ gilt nicht: {satz}"
    hm = next_id(wurzel)
    stelle = f"lokal (werkbank.py {rolle}), Punkt {i} aus {plan}" + (f"; am Programm: {satz}" if satz else "")
    neu = block(hm, rolle, fund, eigene, ziel(hm, eigene), stelle, ort_namen(fund, inhalte))
    buch = wurzel / frank.BEUTEBUCH
    buch.write_text(anhaengen(buch.read_text(encoding="utf-8"), neu), encoding="utf-8", newline="\n")
    try:
        f = frank.fund(buch.read_text(encoding="utf-8"), hm)
        f["vorher"] = von  # Welle S73 (Kit-BL-573): der Stand vor der Kaskade, für frank.keine_regression
        code, meldung = frank.auftrag_anlegen(wurzel, f, *frank.pruefe(f, wurzel))
        if code == 0:
            bausteine.committe(wurzel, [frank.BEUTEBUCH], f"docs(beute): {NAME[rolle]} lokal: {hm} — {fund['titel']}")
            return "fund", f"Fund {hm}"
    except (frank.FrankFalsch, bauauftrag.AuftragFalsch) as e:
        code, meldung = frank.EXIT_FALSCH, str(e)
    except BaseException:
        bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", frank.BEUTEBUCH)
        raise
    bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", frank.BEUTEBUCH)
    if code == 130:
        raise KeyboardInterrupt
    if code == 4:
        raise lmsteuerung.LmStudioFehler(meldung)
    grund = meldung if code == frank.WIDERLEGT else f"kein roter Test (Code {code}): {meldung}"  # Welle S73
    return "vermutung", f"Vermutung: {vermutung(rolle, plan, i, punkt, neu, grund)}"


def sweep(wurzel, rolle, plan=None, von=None):
    """Harry oder Marv lokal über die Commits seit von, je naht ein Auftrag; jeder Punkt druckt seine Zeile (K23).
    Ohne von gilt .<rolle>-state. Weitergesetzt wird er hier nie: Den Stand der Sweeps führt das Kit (Welle S2),
    und werkbank.toml trägt keinen Weg mehr (Welle S5). (Exit-Code, Meldung)."""
    wurzel = Path(wurzel)
    if rolle not in NAME:
        raise SweepFalsch(f"unbekannte Rolle: {rolle}")
    if bausteine.unsauber(wurzel):
        raise SweepFalsch("Baum nicht sauber: erst committen oder aufräumen")
    if not frank.WERKZEUG.is_file() or not (wurzel / frank.BEUTEBUCH).is_file():
        raise SweepFalsch(f"es fehlt {frank.WERKZEUG} oder {frank.BEUTEBUCH}")
    try:
        plan = plan or (wurzel / ".ralph-plan").read_text(encoding="utf-8-sig").strip()
        naht, bewusst, marv = punkte((wurzel / plan).read_text(encoding="utf-8"))
        von = von or (wurzel / f".{rolle}-state").read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeDecodeError) as e:
        raise SweepFalsch(f"nicht lesbar: {e} (--plan, --von)") from None
    try:
        start = bausteine.git(wurzel, "rev-parse", "--verify", "-q", f"{von}^{{commit}}").strip()
    except bausteine.BausteinFehler:
        raise SweepFalsch(f"Stand unbekannt: {von}") from None
    stand = bausteine.git(wurzel, "rev-parse", "HEAD").strip()
    if start == stand:
        return 0, f"{NAME[rolle]} lokal: nichts zu tun, kein neuer Commit seit {stand[:7]}"
    geaendert = bausteine.git(wurzel, "diff", "--name-only", "--diff-filter=d", start, stand, "--",
                              kitpfade.produktivcode()).splitlines()
    zahl = dict.fromkeys(("fund", "vermutung", "ohne", "ungeprueft", "an_menschen"), 0)
    merkzettel = Merkzettel(rolle)
    schluessel = [merkzettel.schluessel(_punkt_lesen(wurzel, rolle, plan, p, (bewusst, marv), start, stand, geaendert))
                  for p in naht] if merkzettel.punkte else []
    fertig = {i: schon for i, k in enumerate(schluessel, 1) if (schon := merkzettel.schon(k))}
    with zugleich.betrieb(os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL) as betrieb:  # Welle S96
        weiteres = {}
        if betrieb is not None:
            weiteres["voraus"] = _voraus(betrieb, wurzel, rolle, plan, naht, (bewusst, marv), start, stand, geaendert,
                                         fertig)
        if rolle == "harry":  # Welle S90 (Kit-BL-627): zuerst ruft das Kit jede Seite selbst auf, ohne Modell
            zahl["fund"] += absturzprobe.harry(wurzel, plan)
        for i, punkt in enumerate(naht, 1):
            if i in fertig:
                art, zeile = fertig[i]
                zahl[art] += 1
                print(f"Punkt {i}: {zeile} (schon vor dem Halt geprüft)", flush=True)
                continue
            merke = merkzettel.schluessel(_punkt_lesen(wurzel, rolle, plan, punkt, (bewusst, marv), start, stand,
                                                       geaendert))
            try:
                art, zeile = pruefe_punkt(wurzel, rolle, plan, i, punkt, (bewusst, marv), start, stand, geaendert,
                                          **weiteres)
            except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as e:
                print(f"Punkt {i}: Halt, LM Studio: {e}", flush=True)
                return 4, f"{NAME[rolle]} lokal: Halt bei Punkt {i} von {len(naht)}, LM Studio nicht erreichbar"
            zahl[art] += 1
            print(f"Punkt {i}: {zeile}", flush=True)
            merkzettel.setzen(merke, art, zeile)
    merkzettel.weg()
    bilanz = (f"{NAME[rolle]} lokal über {start[:7]}..{stand[:7]}: Funde {zahl['fund']}, Vermutungen "
              f"{zahl['vermutung']}, ohne Befund {zahl['ohne']}, nicht geprüft {zahl['ungeprueft']}")
    if zahl["an_menschen"]:
        return 7, f"{bilanz}, an den Menschen {zahl['an_menschen']} (auch in Teilen ohne Antwort)"
    return 0, bilanz
