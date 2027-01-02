"""Welle S93 (Kit-BL-667): Ein Wort, das das Kit-Modell immer gleich falsch schreibt.

DER ANLASS (2026-12-28, nachts, die Generalprobe in Flutter)
    Die Todolisten der Probe zeigten dem Menschen „Die gespeicherten To-Da-Einträge sind nicht lesbar.“ In ihren Plänen,
    Tests und Dateien stand, Kopien mitgezählt, 194-mal „To-Da…“ und nur 25-mal „To-Do…“, dazu 26-mal „ToDOS“, auch als
    Name der ersten Liste in der App. Keine Prüfrolle merkte es, und Claude erst beim Lesen des dritten Plans. Eine
    Todoliste ist das erste Projekt des Owners in Flutter. Andere feste Verschreiber gab es darin nicht: Jedes Wort,
    das einem aus der Doku des Kits bis auf einen Buchstaben glich, war selbst richtig.

WAS DAS MODUL TUT
    richten(text, bekannt) setzt das Wort richtig, in jeder Antwort des Modells (lmrest.auftrag) und in dem, was der
    Berater schreibt, denn auch er ist dieses Modell (im_projekt: der Auftrag und ein Frank-Fix). Wie es in der Anfrage
    schon steht, bleibt es: Dann steht es im Code des Projekts, oder es geht gerade um diesen Fehler.

WELLE S105 (Kit-BL-714)
    Einfache Anführungszeichen hält es nicht auseinander. Im Auftrag stand „Keine Rezepte gefunden für ‘{suchbegriff}‘“;
    Vorlage und Test schrieben '…', der Abgleich verlangte ‘…‘, und das Urteil las im Auftrag gerade Zeichen. Zwei
    Runden, fast drei Minuten. im_projekt setzt solche Paare gerade, außer der Code des Projekts hat selbst welche.

    In einem neuen Projekt schrieb der Berater den Auftrag von der dritten Zeile an ohne Umlaute, nach dem ersten
    Namen aus dem Code (eintraege); das Programm meldete darum „zurueckgegeben“. ohne_umlaute(text) nennt solche
    Wörter, und planer.auftrag_lesen gibt den Auftrag damit zurück, ehe ein Plan entsteht. Von selbst richtet das Kit
    ihn nicht: Bau und Prüfung lesen die Datei, und der Mensch sieht, was sich ändert.
"""
import re
from pathlib import Path

import kitpfade

# To-Da, ToDa, ToDO und ToDOS als eigenes Wort oder vor einem Bindestrich; TODO und Todo sind richtig
VERSCHRIEBEN = re.compile(r"\b(To-?)(?:Da|DO)([sS]?)\b")
# ‘x‘, ‘x’ oder ‚x‘; ein Apostroph wie in Hans’ Liste ist kein Paar
_EINFACH = re.compile("[\u2018\u201a\u201b]([^\u2018-\u201b]{1,80})[\u2018\u2019\u201b]")


# Welle S105 (Kit-BL-714): Silben, die es mit ae, oe und ue in keinem deutschen Wort gibt; neue, Quelle, aktuell und
# Namen wie Mueller stehen nicht darin. Drei kommen im Englischen vor: blueberry, congruence, shoehorn
_SILBEN = ("fuer (?<!bl)ueber rueck loesch aender traeg moecht moegl koenn muess duerf wuerd waere haelt laeuft laedt naechst "
           "groess schluess waehl zaehl pruef oeffn gueltig fueg gehoer stueck fuenf zwoelf spaet faellig uebrig hoech "
           "(?<!s)hoeh laeng kuerz wuensch buech taeglich jaehr waehrend fuehr druecken geraet erklaer ergaenz bestaetig "
           "schaetz plaetz saetz woert (?<!con)gruen haeuf")
OHNE_UMLAUT = re.compile(rf"(?<![\w./-])[A-Za-zÄÖÜäöüß]*(?:{_SILBEN.replace(' ', '|')})[A-Za-zÄÖÜäöüß]*(?![\w/(])",
                         re.IGNORECASE)
_CODE = re.compile(r"^```.*?^```|`[^`\n]*`", re.MULTILINE | re.DOTALL)
MINDESTENS = 3  # so viele verschiedene Wörter; ein einzelnes kann ein Name sein
_GEZEIGT = re.compile(r"„[^“\n]*“")


def ohne_umlaute(text, mindestens=MINDESTENS):
    """Die Wörter in text, die ae, oe oder ue statt eines Umlauts schreiben, je einmal als (so, richtig); was in Backticks
    oder einem Zaun steht, ist Code und zählt nicht. Leer unter mindestens, außer eines steht unter Schnittstelle in
    einem Text für den Menschen: „Nichts ist laenger als 30 Tage verliehen.“ (Welle S105, Kit-BL-723)."""
    def richtig(wort):
        return re.sub(_SILBEN.replace(" ", "|"), lambda m: re.sub(
            "([aouAOU])e", lambda u: "äöüÄÖÜ"["aouAOU".index(u[1])], m[0], count=1), wort, flags=re.IGNORECASE)
    da = {}
    for wort in OHNE_UMLAUT.findall(_CODE.sub(" ", text)):
        da.setdefault(wort.lower(), (wort, richtig(wort)))
    gezeigt = " ".join(_GEZEIGT.findall(_CODE.sub(" ", text.partition("\n## Schnittstelle")[2])))
    return list(da.values()) if len(da) >= mindestens or OHNE_UMLAUT.search(gezeigt) else []


def richten(text, bekannt=""):
    """text mit To-Do, ToDo und ToDos; was bekannt schon so schreibt, bleibt."""
    return VERSCHRIEBEN.sub(lambda m: m[0] if m[0] in bekannt else f"{m[1]}Do{m[2].lower()}", text)


def im_projekt(wurzel, text):
    """text gerichtet, außer der Code des Projekts schreibt es selbst so."""
    if not VERSCHRIEBEN.search(text) and not _EINFACH.search(text):
        return text
    code = "\n".join(p.read_text(encoding="utf-8", errors="replace")
                     for p in sorted((Path(wurzel) / kitpfade.produktivcode()).rglob("*")) if p.is_file())
    if not _EINFACH.search(code):
        text = _EINFACH.sub(r"'\1'", text)
    return richten(text, code)
