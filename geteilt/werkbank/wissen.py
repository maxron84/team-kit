"""Wissen je Sprache (Skizze H, Welle S9a, Kit-BL-397): kurze Karten, die Berater und Planer gezielt nachschlagen.

Der Owner, wörtlich: „Mindestens eine gute bis sehr gute Programmierqualität gewährleisten können.“ Die Werkbank gibt
einem kleinen Modell eng geschnittene Aufgaben; wie es den Code schreibt — Gerüst, Fehler, Tests, Fallen —, hing
bisher am Modell. Die Karten legen fest, wie in diesem Projekt in einer Sprache programmiert wird, mit geprüften
Beispielen, und die Werkbank gibt sie jedem Modell mit, lokal wie über OpenRouter.

Ablage: je Sprache ein Ordner wissen/<sprache>/ neben diesem Modul — im Kit geteilt/werkbank/wissen/, in einem Projekt
team/werkbank/wissen/ (install --lokal legt ihn, das Update hält ihn aktuell). Darin INDEX, eine Tabelle
| Thema | Stichworte | Datei | mit je Karte einer Zeile, und die Karten: je ein Thema, höchstens GRENZE_KARTE_TOKEN,
die erste Zeile # <Thema>, dann die Abschnitte aus TEILE — die Regel, ein Beispiel, was man nicht tut. Jedes
Codebeispiel nennt seine Sprache im Zaun (bash oder python; seit Welle S75d in wissen/js/ javascript, html, css und
für die Tests python, seit Welle S92 in wissen/flutter/ dart und python) und besteht deren Syntaxprüfung; das prüft
tests/test_kit_s9a_wissen.py für jede Karte.

Wer nachschlägt:
- der Berater mit werkbank.py wissen [<sprache> [<thema>]] (main): erst der Index, dann eine Karte, nie der ganze
  Ordner — so sagt es sein Briefing;
- plan in der Anfrage nach der Vorlage (auswahl, abschnitt): höchstens HOECHSTENS Karten, deren Stichworte in der Stufe
  (doppelt gezählt) und im Auftrag (einfach) stehen, zusammen höchstens GRENZE_ANFRAGE_TOKEN; zuerst die, deren
  Stichworte im Titel der Stufe stehen (Welle S11c); in Flutter nur die zum Ordner der Datei (NACH_ORDNER);
- der Bau bei einem Fix von Frank (zum_fund; Welle S93, Kit-BL-672): die eine Karte, die zum Fund passt.

Seit Welle S130 (Kit-BL-468) gibt es auch Karten für die deutsche Sprache (DEUTSCH): Sie gelten für alles, was ein
Mensch liest. Der Berater schlägt sie nach, bevor er Texte in einen Auftrag schreibt; plan gibt zu einer Stufe, in der
jemand etwas liest, eine aus TEXTE mit (fuer_texte, abschnitt_texte), zusätzlich zu denen der Programmiersprache.

Seit Welle S131 (Kit-BL-802) gibt es Karten zu dem, was der Browser schon mitbringt (WEB), nach MDN in eigenen Worten: Er
ist hier Framework und Engine. Der Berater schlägt sie nach, bevor er einen Auftrag schreibt; plan gibt einer Stufe, die
davon handelt, eine mit (fuer_browser, abschnitt_browser), an der Stelle der dritten Karte der Programmiersprache.

In den Karten steht BEISPIEL_PRAEFIX für das Präfix der Umgebungsvariablen eines Projekts. plan und der Testschreiber
setzen das des Projekts ein (praefix, Welle S11c): Im zweiten Plan in Bash in `Feld J` hießen sonst alle Variablen
des Produkts WERKZEUG_…, abgeschrieben aus Karten und Vorgabe.
"""
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import bauauftrag
import kitpfade
import wege

ORDNER = Path(__file__).resolve().parent / "wissen"
INDEX = "index.md"
TEILE = ("Regel", "Beispiel", "Nicht so")
HOECHSTENS = 3
GRENZE_KARTE_TOKEN = 1500
GRENZE_ANFRAGE_TOKEN = 4800  # drei volle Karten samt der Überschrift; mit 4500 fiel die dritte um 5 Token weg (S98)
BEISPIEL_PRAEFIX = "WERKZEUG_"
_UMLAUTE = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue", "ß": "ss"})
_ZEILE = re.compile(r"^\|(.*)\|$")
_DEUTSCH = re.compile(r"[äöüß]|\b(?:der|das|den|ein|eine|einen|kein|keine|nicht|und|ist|bitte)\b", re.I)
_CODE = re.compile(r"^(`{3,})[ \t]*([A-Za-z]*)[^\n]*\n(.*?)^\1[ \t]*$", re.M | re.S)
# Eine eigene Datei, die ein Beispiel einbindet: import in Dart und JavaScript, require und include in PHP, der Punkt mit
# $PSScriptRoot in PowerShell. Pakete (package:, dart:, node:) tragen einen Doppelpunkt und passen darum nicht.
_EINBINDEN = re.compile(r"""^[ \t]*(?:(?:import|(?:require|include)(?:_once)?)\b[^'"\n]*['"]|\.[ \t]+"\$PSScriptRoot/)"""
                        r"""([\w./-]+\.(?:dart|js|php|ps1))['"]""", re.M)
# Eine Datei, die ein Beispiel ganz zeigt: Ihr Pfad steht in der Zeile über dem Code.
_ZEIGEN = re.compile(r"^`src/([^`]+)`[^\n]*\n`{3}", re.M)


@dataclass(frozen=True)
class Karte:
    """Eine Zeile des Index: das Thema, seine Stichworte und die Datei der Karte (ohne Ordner)."""
    thema: str
    stichworte: tuple
    datei: str


class WissenFalsch(Exception):
    """Der Index einer Sprache passt nicht (Exit 3); der Text nennt Datei, Zeile und Grund."""


# Welle S78c (Kit-BL-585): Im Feld rief der Berater `wissen javascript`, bekam Exit 2 und brauchte 47 s bis zu `js`.
ANDERE_NAMEN = {"javascript": "js", "node": "js", "nodejs": "js", "py": "python", "python3": "python",
                "sh": "bash", "shell": "bash", "dart": "flutter", "powershell": "pwsh", "ps1": "pwsh",
                "de": "deutsch", "german": "deutsch", "mdn": "web", "browser": "web", "html": "web", "css": "web"}

# Welle S130 (Kit-BL-468): Der Owner, wörtlich: „Wir benötigen für geteilt/werkbank/wissen einen Abschnitt für die
# deutsche Sprache, nicht jedes Modell ist gut darin.“ In 2381 Texten des Beraters aus echten Gesprächen schloss fast
# jedes vierte Zitat mit dem geraden Zeichen, und statt „ich committe“ stand dort fünfmal so oft eine erfundene Form.
# Eine Stufe bekommt höchstens eine Karte aus TEXTE; die übrigen schlägt der Berater nach.
DEUTSCH = "deutsch"
TEXTE = ("programm.md", "website.md", "zahlen.md")

# Welle S131 (Kit-BL-802): Der Owner, wörtlich: „Als nächstes brauche ich ein Wissensmodul für MDN, als Ergänzung für das
# Web development, da wir ja nur den Browser als Framework und Engine verwenden wollen.“ Je Sprache, welche Dateien im
# Browser laufen; in PHP ist das nur, was nicht der Server ausführt.
WEB = "web"
IM_BROWSER = {"js": r"", "php": r"\.(?:css|js|html)$"}

# Welle S92 (Kit-BL-396): In Flutter sagt der Ordner der Datei, worum es in einer Stufe geht. Stichworte allein füllten
# den zweiten und dritten Platz oft mit dem, was nur der Auftrag nennt: der Start bekam 3700 Token Karten statt 1200.
# Je Muster die Karten, die in Frage kommen; die erste kommt immer mit.
NACH_ORDNER = {"flutter": (
    (r"/main\.dart$", ("geruest", "zustand")),
    (r"/oberflaeche/\w*seite\.dart$", ("zustand", "reiter", "eingaben", "dialoge", "oberflaeche", "weitergeben",
                                       "fallen")),
    (r"/oberflaeche/", ("oberflaeche", "reiter", "eingaben", "dialoge", "zustand", "weitergeben", "fallen")),
    (r"/daten/", ("speicher", "logik", "fehler")),
    (r"/logik/", ("logik", "fehler", "fallen", "weitergeben", "stil"))),
    # Welle S112 (Kit-BL-387): ebenso in PowerShell; direkt im Produktivcode liegt das Programm
    "pwsh": (
        (r"/oberflaeche/", ("menue", "text", "eingaben", "listen", "fehler")),
        (r"/daten/", ("dateien", "fehler", "programme", "listen")),
        (r"/logik/", ("funktionen", "listen", "text", "eingaben", "fallen", "fehler")),
        (r"^[^/]+/[^/]+\.ps1$", ("geruest", "programme", "fehler")))}


def name(sprache):
    """Der Name, unter dem die Karten einer Sprache liegen: klein, ein anderer Name aus ANDERE_NAMEN wird zu ihrem
    (javascript zu js; Welle S78c, Kit-BL-585)."""
    klein = sprache.strip().lower()
    return ANDERE_NAMEN.get(klein, klein)


def sprachen():
    """Die Sprachen mit Karten: jeder Ordner unter ORDNER mit einem INDEX, sortiert; ohne ORDNER keine."""
    ordner = Path(ORDNER)
    if not ordner.is_dir():
        return []
    return sorted(p.name for p in ordner.iterdir() if (p / INDEX).is_file())


def index(sprache):
    """Die Karten einer Sprache aus ihrem INDEX, in dessen Folge; ohne INDEX keine. Gelesen wird die erste Tabelle:
    die Kopfzeile | Thema | Stichworte | Datei |, die Trennzeile, dann je Karte eine Zeile; die Stichworte durch Komma
    getrennt, die Datei auch in Backticks. WissenFalsch, wenn die Kopfzeile fehlt, eine Zeile nicht drei gefüllte
    Felder hat, eine Datei kein <name>.md in diesem Ordner ist, doppelt steht oder fehlt."""
    pfad = Path(ORDNER) / sprache / INDEX
    if not pfad.is_file():
        return []
    wo, karten, kopf = f"wissen/{sprache}/{INDEX}", [], False
    for nr, zeile in enumerate(pfad.read_text(encoding="utf-8").splitlines(), 1):
        m = _ZEILE.match(zeile.strip())
        if not m:
            if kopf and karten:
                break
            continue
        felder = [f.strip() for f in m.group(1).split("|")]
        if not kopf:
            if [f.lower() for f in felder] != ["thema", "stichworte", "datei"]:
                raise WissenFalsch(f"{wo} Zeile {nr}: die Kopfzeile ist nicht | Thema | Stichworte | Datei |")
            kopf = True
            continue
        if not set("".join(felder)) - set("-: "):
            continue
        if len(felder) != 3 or not all(felder):
            raise WissenFalsch(f"{wo} Zeile {nr}: nicht drei gefüllte Felder (Thema, Stichworte, Datei)")
        thema, worte, datei = felder[0], felder[1], felder[2].strip("`").strip()
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*\.md", datei) or datei == INDEX:
            raise WissenFalsch(f"{wo} Zeile {nr}: {datei} ist keine Karte <name>.md")
        if any(k.datei == datei for k in karten):
            raise WissenFalsch(f"{wo} Zeile {nr}: {datei} steht doppelt")
        if not (pfad.parent / datei).is_file():
            raise WissenFalsch(f"{wo} Zeile {nr}: {datei} fehlt")
        stichworte = tuple(w.strip().strip("`").strip() for w in worte.split(",") if w.strip().strip("`").strip())
        karten.append(Karte(thema, stichworte, datei))
    if not kopf:
        raise WissenFalsch(f"{wo}: keine Tabelle | Thema | Stichworte | Datei |")
    return karten


def lesen(sprache, karte):
    """Der Text einer Karte, Zeilenenden LF, Python heißt wie auf dieser Maschine (Kit-BL-737)."""
    return kitpfade.fuer_hier((Path(ORDNER) / sprache / karte.datei).read_text(encoding="utf-8").replace("\r\n", "\n"))


def trifft(stichwort, text):
    """True, wenn das Stichwort in text am Anfang eines Worts steht (davor kein Buchstabe, keine Ziffer und kein _),
    groß oder klein geschrieben: Version trifft Debian-Version, apt trifft Adapter nicht."""
    return re.search(r"(?<!\w)" + re.escape(stichwort), text, re.I) is not None


def punkte(karte, auftrag, stufe):
    """Die Punkte einer Karte: je Stichwort, das in der Stufe steht, zwei, je Stichwort im Auftrag einen."""
    return sum(2 * trifft(w, stufe) + trifft(w, auftrag) for w in karte.stichworte)


def im_titel(karte, titel):
    """Wie viele Stichworte einer Karte im Titel einer Stufe stehen (trifft; Welle S11c, BL-406)."""
    return sum(trifft(w, titel) for w in karte.stichworte) if titel else 0


def _nach_ordner(sprache, datei):
    """Die Namen der Karten zum Ordner von datei (NACH_ORDNER, Welle S92), die wichtigste zuerst; leer heißt: jede Karte
    kommt in Frage."""
    return next((namen for muster, namen in NACH_ORDNER.get(sprache, ()) if datei and re.search(muster, datei)), ())


def auswahl(sprache, auftrag, stufe, grenze=None, pflicht=(), titel="", datei=""):
    """Die Karten für eine Anfrage, je (Karte, Text): zuerst die Karten aus pflicht (Dateien, in dieser Folge, gleich
    welche Punkte; Welle S10a: der Testschreiber bekommt immer die Karte zu den Tests), dann die übrigen, zuerst nach
    den Stichworten im Titel der Stufe (im_titel, mehr zuerst; Welle S11c, BL-406 — der Titel nennt das Thema der
    Stufe), dann nach Punkten (punkte), bei Gleichstand in der Folge des Index; nur Karten mit Punkten oder einem
    Treffer im Titel, zusammen höchstens HOECHSTENS. Ohne titel zählen nur die Punkte. Eine Karte, mit der der
    Abschnitt (abschnitt) über grenze (Vorgabe GRENZE_ANFRAGE_TOKEN) käme, fällt aus, und die nächste wird versucht.
    Passt datei, der Pfad der Stufe, zu einem Muster aus NACH_ORDNER, gibt es nur dessen Karten, die erste immer
    (Welle S92). Den letzten Platz bekommt nur eine Karte mit einem Stichwort in der Stufe oder zweien im Auftrag
    (Welle S98, Kit-BL-698). Ohne Karten der Sprache keine; WissenFalsch aus index."""
    grenze = GRENZE_ANFRAGE_TOKEN if grenze is None else grenze
    karten, nur = index(sprache), _nach_ordner(sprache, datei)
    if nur:
        karten, pflicht = [k for k in karten if k.datei[:-3] in nur], (*pflicht, f"{nur[0]}.md")
    vorne = [k for datei in pflicht for k in karten if k.datei == datei]
    rang = sorted(((im_titel(k, titel), punkte(k, auftrag, stufe), i, k) for i, k in enumerate(karten)
                   if k not in vorne), key=lambda t: (-t[0], -t[1], t[2]))
    gewaehlt = []
    schwach = {k.datei for oben, wert, _, k in rang if not oben and wert < 2}
    for karte in vorne + [k for oben, wert, _, k in rang if oben or wert > 0]:
        if len(gewaehlt) >= HOECHSTENS or len(gewaehlt) == HOECHSTENS - 1 and karte.datei in schwach:
            break
        kandidat = gewaehlt + [(karte, lesen(sprache, karte))]
        if bauauftrag.schaetze(abschnitt(kandidat, sprache)) <= grenze:
            gewaehlt = kandidat
    return gewaehlt


def fuer_texte(auftrag, stufe, titel=""):
    """Die eine Karte für die deutschen Texte einer Stufe, als [(Karte, Text)] (Welle S130, Kit-BL-468): aus TEXTE die
    mit den meisten Stichworten im Titel, bei Gleichstand nach Punkten, dann in der Folge des Index. Leer, wenn keins
    ihrer Stichworte in der Stufe steht: Wer nur rechnet oder speichert, braucht sie nicht."""
    karten = [k for k in index(DEUTSCH) if k.datei in TEXTE and any(trifft(w, stufe) for w in k.stichworte)]
    beste = max(karten, key=lambda k: (im_titel(k, titel), punkte(k, auftrag, stufe)), default=None)
    return [(beste, lesen(DEUTSCH, beste))] if beste else []


def fuer_browser(sprache, auftrag, stufe, titel="", datei=""):
    """Die eine Karte aus WEB zu einer Stufe, deren Datei im Browser läuft (IM_BROWSER), als [(Karte, Text)] (Welle S131,
    Kit-BL-802): die mit den meisten Stichworten im Titel, bei Gleichstand nach Punkten, dann in der Folge des Index.
    Leer, wenn die Stufe nicht davon handelt: Dafür steht ein Stichwort im Titel oder zwei in der Stufe."""
    muster = IM_BROWSER.get(sprache)
    if muster is None or not re.search(muster, datei):
        return []
    karten = [k for k in index(WEB) if im_titel(k, titel) or sum(trifft(w, stufe) for w in k.stichworte) > 1]
    beste = max(karten, key=lambda k: (im_titel(k, titel), punkte(k, auftrag, stufe)), default=None)
    return [(beste, lesen(WEB, beste))] if beste else []


def zum_fehler(sprache, ausgabe):
    """Die Karten, die eine Meldung aus ausgabe zitieren, je (Karte, Text), in der Folge des Index (Welle S93,
    Kit-BL-661): ein englisches Zitat „…“ mit mindestens drei Wörtern, wie Flutter und PHP melden; ein … darin steht
    für irgendetwas. Zeilenumbrüche zählen nicht."""
    ausgabe, raus = " ".join(ausgabe.split()), []
    for k in index(sprache):
        text = lesen(sprache, k)
        for zitat in re.findall(r"„([^“]+)“", " ".join(text.split())):
            muster = ".{0,200}?".join(re.escape(teil.strip()) for teil in zitat.strip("… ").split("…"))
            if len(zitat.split()) >= 3 and not _DEUTSCH.search(zitat) and re.search(muster, ausgabe):
                raus.append((k, text))
                break
    return raus


def zum_fund(sprache, titel, block, ausgabe="", dateien=()):
    """Die eine Karte für einen Fix von Frank, als [(Karte, Text)], ohne passende leer (Welle S93, Kit-BL-672): zuerst
    die, die eine Meldung aus ausgabe zitiert (zum_fehler), sonst die mit den meisten Stichworten im Titel des Funds,
    bei Gleichstand in dem, was er beschreibt (block); in Flutter nur aus denen zu den Ordnern der Dateien. Nie die
    Karte zu den Tests: Die ändert Frank nicht."""
    zitiert = [paar for paar in zum_fehler(sprache, ausgabe) if paar[0].datei != "tests.md"]
    if zitiert:
        return zitiert[:1]
    je_datei = [_nach_ordner(sprache, d) for d in dateien]
    nur = {name for namen in je_datei for name in namen} if all(je_datei) else set()
    karten = [k for k in index(sprache) if k.datei != "tests.md" and (not nur or k.datei[:-3] in nur)]
    beste = max(karten, key=lambda k: (im_titel(k, titel), punkte(k, "", block)), default=None)
    if beste is None or not (im_titel(beste, titel) or punkte(beste, "", block)):
        return []
    return [(beste, lesen(sprache, beste))]


def praefix(wurzel):
    """Das Präfix der Umgebungsvariablen eines Projekts (Welle S11c, BL-405): der Name seines Ordners in
    Großbuchstaben, Umlaute umschrieben, jedes andere Zeichen außer Buchstabe und Ziffer als _, dazu _ am Ende — aus
    haus-assistent wird HAUS_ASSISTENT_; beginnt er mit einer Ziffer, steht _ davor. Ohne Buchstabe und Ziffer
    BEISPIEL_PRAEFIX."""
    name = re.sub(r"[^A-Za-z0-9]+", "_", Path(wurzel).resolve().name.translate(_UMLAUTE)).strip("_").upper()
    if not name:
        return BEISPIEL_PRAEFIX
    return f"{'_' if name[0].isdigit() else ''}{name}_"


def mit_praefix(text, praefix_des_projekts):
    """Der Text mit dem Präfix des Projekts statt BEISPIEL_PRAEFIX (Welle S11c)."""
    return text.replace(BEISPIEL_PRAEFIX, praefix_des_projekts)


def fremde(karten, dateien):
    """Die Dateien, die die Beispiele der Karten einbinden oder zeigen und die nicht unter dateien sind (Pfade des
    Projekts), je einmal ohne Ordner, in der Folge der Karten: Sie gehören zur App der Beispiele (Welle S92a,
    Kit-BL-652). In der Generalprobe band das Modell in zwei von fünf Stufen '../logik/datum.dart' ein; beide fielen
    damit durch. Ein Widget, das eine Karte in seiner eigenen Datei zeigte (reiter.dart), band es ebenso ein (Welle S93,
    Kit-BL-662)."""
    bekannt = {Path(d).name for d in dateien}
    namen = (Path(n).name for _, text in karten for n in (*_EINBINDEN.findall(text), *_ZEIGEN.findall(text)))
    return [n for n in dict.fromkeys(namen) if n not in bekannt]


def abschnitt(karten, sprache, praefix_des_projekts=None, fremd=()):
    """Der Abschnitt der Anfrage: leer ohne Karte; sonst eine Leerzeile, === WISSEN ===, ein Satz, wofür die Karten
    gelten, und je Karte die Zeile --- wissen/<sprache>/<datei> --- mit ihrem Text. Mit praefix_des_projekts
    (Welle S11c, BL-405) steht es in den Karten statt BEISPIEL_PRAEFIX, und ein Satz nennt es; ein weiterer nennt die
    Dateien aus fremd, die es nur in den Beispielen gibt (fremde; Welle S92a, Kit-BL-652)."""
    if not karten:
        return ""
    name = getattr(wege.sprache(sprache), "projekt", sprache)
    teile = [f"\n=== WISSEN ===\nSo programmiert dieses Projekt in {name}: die Karten unten, gewählt nach den "
             "Stichworten dieser Stufe und des Auftrags. Halte dich an sie, wo sie deine Stufe betreffen; die Regeln "
             "oben und die Schnittstelle im Auftrag gehen vor. Die Beispiele darin stammen aus einem anderen Programm: "
             "Nimm ihre Form, nie ihre Namen, Texte und Zahlen.\n"]  # Welle S105 (Kit-BL-714)
    if (praefix_des_projekts and praefix_des_projekts != BEISPIEL_PRAEFIX
            and any(BEISPIEL_PRAEFIX in text for _, text in karten)):  # Welle S98 (Kit-BL-698): nur, wo es vorkommt
        teile.append(f"Die Umgebungsvariablen dieses Projekts beginnen mit {praefix_des_projekts}; nennt der Auftrag "
                     "eine, heißt sie genau so.\n")  # Welle S116 (Kit-BL-743)
    if fremd:
        teile.append("Diese Dateien daraus gibt es hier nicht, binde sie "
                     f"nicht ein: {', '.join(fremd)}. Was du daraus brauchst, schreibst du selbst in deine Datei.\n")
    for k, text in karten:
        text = mit_praefix(text, praefix_des_projekts) if praefix_des_projekts else text
        teile.append(f"\n--- wissen/{sprache}/{k.datei} ---\n{text.rstrip()}\n")
    return "".join(teile)


def abschnitt_texte(karten):
    """Der Abschnitt der Anfrage mit der Karte aus fuer_texte: eine Leerzeile, === DEUTSCH ===, wofür sie gilt, und wie
    in abschnitt die Zeile mit ihrer Datei und ihr Text; leer ohne Karte (Welle S130, Kit-BL-468)."""
    if not karten:
        return ""
    return ("\n=== DEUTSCH ===\nSo schreibt dieses Projekt, was ein Mensch liest. Die Regeln oben und der Auftrag "
            "gehen vor: Ein Text, den er in „…“ nennt, bleibt Zeichen für Zeichen. Die Karte gilt für alles, was du "
            "selbst dazu schreibst. Ihre Beispiele stammen aus einem anderen Programm: Nimm ihre Form, nie ihre "
            "Texte.\n"
            + "".join(f"\n--- wissen/{DEUTSCH}/{k.datei} ---\n{text.rstrip()}\n" for k, text in karten))


def abschnitt_browser(karten, fremd=()):
    """Der Abschnitt der Anfrage mit der Karte aus fuer_browser: eine Leerzeile, === BROWSER ===, wofür sie gilt, und wie
    in abschnitt die Dateien, die es nur in ihrem Beispiel gibt (fremd), die Zeile mit ihrer Datei und ihr Text; leer
    ohne Karte (Welle S131, Kit-BL-802)."""
    if not karten:
        return ""
    nicht = (f" Diese Dateien daraus gibt es hier nicht, binde sie nicht ein: {', '.join(fremd)}." if fremd else "")
    return ("\n=== BROWSER ===\nWas der Browser dafür schon mitbringt, nach MDN. Nimm es, wo es deine Stufe betrifft, statt "
            "es selbst zu bauen; was die Karte am DOM ruft, etwa showModal() oder cloneNode(true), geht zusätzlich zu den "
            "Regeln oben. Sonst gehen die Regeln, der Auftrag und was die Seite schon hat, vor. Die Beispiele stammen aus "
            f"einem anderen Programm: Nimm ihre Form, nie ihre Namen und Texte.{nicht}\n"
            + "".join(f"\n--- wissen/{WEB}/{k.datei} ---\n{text.rstrip()}\n" for k, text in karten))


def codebloecke(text):
    """Die Codeblöcke eines Markdown-Texts in ihrer Folge, je (Sprache des Zauns, Code)."""
    return [(m.group(2), m.group(3)) for m in _CODE.finditer(text.replace("\r\n", "\n"))]


def karte(sprache, thema):
    """(Karte, Text) zu thema — der Name der Datei mit oder ohne .md oder das Thema, groß oder klein; None, wenn keine
    passt."""
    such = " ".join(thema.split()).lower()
    for k in index(sprache):
        if such in (k.datei.lower(), k.datei[:-3].lower(), " ".join(k.thema.split()).lower()):
            return k, lesen(sprache, k)
    return None


def _aufruf(wurzel=None):
    """Der Aufruf des Verbs aus der Wurzel: python3 <werkbank.py> wissen (wie bei fakten)."""
    datei = Path(__file__).resolve().parent / "werkbank.py"
    try:
        rel = datei.relative_to(Path(wurzel or Path.cwd()).resolve()).as_posix()
    except ValueError:
        rel = datei.as_posix()
    return f"{kitpfade.PYTHON} {rel} wissen"


KEIN_SUDO = ("Auf diesem Rechner hat der Mensch kein sudo: Eine Zeile für root heißt hier `su - -c '…'`. Zeigt das "
             "Programm ihm solche Zeilen, gilt die Karte kopieren.\n\n")


def _im_projekt(wurzel):
    return wurzel is not None and (Path(wurzel) / "team" / "werkbank").is_dir()


def kein_sudo(sprache, wurzel):
    """Welle S105 (Kit-BL-714): vorn an Index und Karten für Bash der Satz, wie dieser Mensch root wird, wenn er kein
    sudo hat; sonst nichts. In der Sprachrunde schrieb der Berater `sudo systemctl restart …` als Zeile zum Kopieren in
    den Auftrag, auf einem Rechner ohne sudo; die Karte kopieren, in der es steht (Kit-BL-409), las er nicht."""
    if sprache != "bash" or os.name == "nt" or not _im_projekt(wurzel):
        return ""
    import datenbank  # erst hier: nur der Berater braucht es
    return "" if datenbank.darf_sudo() else KEIN_SUDO


def main(werte, wurzel=None):
    """Das Verb wissen (Welle S9a), ohne Modell: ohne Wert die Sprachen mit der Zahl ihrer Karten, mit einer Sprache
    ihr Index, mit Sprache und Thema die Karte, je auf stdout; Exit 0. In einem Projekt trägt die Karte dessen Präfix
    und nennt es vorn (Welle S105, Kit-BL-714): Der Berater suchte es sonst im Code des Kits und schrieb
    BEISPIEL_PRAEFIX in den Auftrag, während plan das richtige nimmt; für Bash steht dort auch kein_sudo. Exit 2: mehr
    als zwei Werte, eine Sprache ohne Karten oder ein Thema ohne Karte — die Meldung auf stderr nennt, was es gibt, bei
    einem Thema auch die Karten, in deren Stichworten es steht. Exit 3: ein Index passt nicht (WissenFalsch)."""
    ruf = _aufruf(wurzel)
    if len(werte) > 2:
        print(f"werkbank: wissen: Aufruf: {ruf} [<sprache> [<thema>]]", file=sys.stderr)
        return 2
    try:
        da = sprachen()
        if not werte:
            zeilen = ["Wissen je Sprache, ohne Modell — so programmiert das Projekt in der Sprache; deutsch sagt, wie "
                      "es Texte für Menschen schreibt, web, was der Browser schon mitbringt:"]
            zeilen += [f"  {s:<10} {len(index(s))} Karten" for s in da] or ["  keine Karten"]
            zeilen.append(f"Weiter: {ruf} <sprache> zeigt den Index (je Karte Thema, Stichworte, Datei), "
                          f"{ruf} <sprache> <thema> eine Karte.")
            print("\n".join(zeilen))
            return 0
        sprache = name(werte[0])  # Welle S78c (Kit-BL-585): auch javascript, node, py, sh
        if sprache not in da:
            print(f"werkbank: wissen: keine Karten für {werte[0]}; da sind: {', '.join(da) or 'keine'}",
                  file=sys.stderr)
            return 2
        if len(werte) == 1:
            text = (Path(ORDNER) / sprache / INDEX).read_text(encoding="utf-8").replace("\r\n", "\n")
            sys.stdout.write(kein_sudo(sprache, wurzel) + kitpfade.fuer_hier(text))
            return 0
        gefunden = karte(sprache, werte[1])
        if gefunden is None:
            karten = index(sprache)
            treffer = [k.datei[:-3] for k in karten if trifft(werte[1], f"{k.thema}, {', '.join(k.stichworte)}")]
            stichwort = f" Stichwort in: {', '.join(treffer)}." if treffer else ""
            print(f"werkbank: wissen: {sprache}: kein Thema „{werte[1]}“.{stichwort} Die Themen: "
                  f"{', '.join(k.datei[:-3] for k in karten)}. Der Index: {ruf} {sprache}", file=sys.stderr)
            return 2
        text = gefunden[1]
        if BEISPIEL_PRAEFIX in text and _im_projekt(wurzel):
            vorn = praefix(wurzel)
            text = f"Die Umgebungsvariablen dieses Projekts beginnen mit {vorn}.\n\n{mit_praefix(text, vorn)}"
        sys.stdout.write(kein_sudo(sprache, wurzel) + text)
        return 0
    except WissenFalsch as fehler:
        print(f"werkbank: wissen: {fehler}", file=sys.stderr)
        return 3
