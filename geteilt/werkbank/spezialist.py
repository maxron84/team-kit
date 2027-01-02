"""Externe Spezialisten: Für etwas, das das Hausmodell nicht kann, holt der Berater ein anderes Modell dazu (Skizze H,
Welle S132, Kit-BL-801). Der erste zeichnet Entwürfe für Webseiten.

DER ANLASS
    Der Owner am 2027-01-01: „Finde mir auf Hugging Face oder woanders im öffentlichen Netz ein Modell spezialisiert auf
    Design … der Consultant soll das aufrufen können wenn er es für richtig hält, das wäre ein erster Use Case für einen
    "externen Spezialisten" im T.E.A.M.“ In der Probe wählte er blind aus acht Seiten zu zwei erfundenen Betrieben: Alle
    vier, die ihm gefielen, waren nach einem gezeichneten Entwurf gebaut.

WAS ES TUT, alles auf dieser Maschine
    werkbank.py spezialist                    was es gibt, was fehlt und wie es weitergeht
    werkbank.py spezialist einrichten         lädt ComfyUI und das Zeichenmodell nach ~/ComfyUI, fragt vorher (comfyui)
    werkbank.py spezialist design <Datei>     der Berater lässt Entwürfe zeichnen; die Datei sagt, wovon (FORM)
    werkbank.py spezialist nimm <Nummer>      der Mensch hat gewählt: Das Kit fasst diesen Entwurf in Worte; einer aus einer
                                              früheren Runde heißt <Runde>/<Nummer>
    werkbank.py spezialist nimm <Bild.png>    dasselbe mit einem Bild des Menschen; comfyui nimmt sein neuestes von dort
    werkbank.py spezialist comfyui [<Nummer>] der Mensch zeichnet von Hand, mit dem Auftrag dieses Entwurfs im Feld

WIE ES ZEICHNET (zeichne)
    Hausmodell und Zeichenmodell passen nicht zugleich auf eine Karte mit 16 GB. Zuerst schreibt das Hausmodell je
    Richtung einen ausführlichen Auftrag, alle drei zugleich, rund 50 Sekunden; ein einfacher aus einer Vorlage gab nur
    eine Liste ohne Gestaltung. Dann macht es die Karte frei, und ComfyUI zeichnet die drei in rund 80 Sekunden.
    Der Mensch sieht sie im Browser nebeneinander und wählt. Erst dann liest das Hausmodell den gewählten und schreibt
    auf, wie er aussieht (lies): Plan und Bau sehen nur Text. Verschriebene Wörter im Bild sind Fehler des Zeichners;
    die Texte der Seite kommen immer aus dem Auftrag.

    Solange gezeichnet wird, ruht der Berater. Ruft er das Verb, fährt es darum sein Vermittler wie einen Lauf
    (consultant.Fahrer.spezialist); danach bekommt er einen Hinweis. Auf eine Eingabe des Menschen zeichnet das Kit
    einmal.
"""
import contextlib
import html
import json
import re
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import bildmass
import comfyui
import flutterapp
import kitpfade
import lmrest
import lmsteuerung
import openrouter
import protokoll
import strom
from comfyui import VERB, sag_
from modellwahl import MODELL_GROSS, MODELL_TURBO

EXIT_OK, EXIT_AUFRUF, EXIT_FALSCH, EXIT_LM, EXIT_NICHTS = 0, 2, 3, 4, 6
ORDNER = "entwurf"  # unter dem Notizordner: je Runde ein Ordner 1, 2, 3 …

# --- Der Auftrag des Beraters -----------------------------------------------------------------------------------------

FORM = """# Entwurf: <Name der Seite>

**Seite:** <in einem Satz, was für eine Seite das ist und für wen>
**Wünsche:** <was der Mensch zum Aussehen gesagt hat, in seinen Worten; sonst: keine>
**Format:** <PC oder Handy; Handy, wenn die Seite zuerst fürs Handy gedacht ist>
**Anzahl:** <wie viele Entwürfe er sehen will, 1 bis 6; sagt er nichts: 3, mit einer Vorlage 1>
**Vorlage:** <nur, wenn er einen Entwurf anders haben will: Nummer und was anders wird, etwa: 2, nur dunkel; sonst: keine>

## Inhalt
Leiste oben: links „<Name>“, rechts die Verweise „<…>“, „<…>“
Anfang: große Überschrift „<…>“, darunter „<…>“, Knopf „<…>“
Abschnitt „<Überschrift>“, drei Karten, je Titel und Satz:
- „<Titel>“: „<Satz>“
Ganz unten: „<…>“, „<…>“"""
INHALT_ZEICHEN, TEXTE_MIN = 7000, 4
# Ein Feld reicht bis zum nächsten: Im Feld standen die Wünsche als Liste unter der Zeile, und keiner kam an (Kit-BL-818)
_FELDER = "Seite|Wünsche|Format|Anzahl|Vorlage"
_FELD = re.compile(rf"^\*\*({_FELDER}):\*\*(.*?)(?=^\*\*(?:{_FELDER}):\*\*|^#{{1,6}}[ \t]|\Z)", re.M | re.S)
_ZITAT = re.compile(r"„([^“„]+)“")
# Welle S135 (Kit-BL-823): Der Mensch sagt „die 2, nur dunkel“, „zeig mir fünf“ oder „fürs Handy“
ANZAHL, ANZAHL_HOECHSTENS = 3, 6
_ZAHLWORT = ("ein", "zwei", "drei", "vier", "fünf", "sechs")
_KEINE = re.compile(r"(?:kein\w*|nein|ohne|<.*)?\W*", re.I | re.S)  # auch eine Zeile der Form, die niemand ausfüllte
# so, wie er es sagt: „die 2, nur dunkel“, „Entwurf 3/2: …“, „2 aus Runde 3, …“, „3. Runde, Entwurf 2, …“
_VORLAGE = re.compile(
    r"\W*(?:(?:die|der|den|dem|das|wie|aus)\s+)*(?:(?:Runde\s+(\d+)|(\d+)\.\s*Runde)\W+(?:(?:die|der|den)\s+)?)?"
    r"(?:(?:Entwurf|Nummer|Nr\.?)\s*)?(?:(\d+)\s*/\s*)?(?P<nr>\d+)\b"
    r"(?:\W*\b(?:aus|von|in)\s+(?:der\s+)?(?:Runde\s+(\d+)|(\d+)\.\s*Runde|\S*entwurf/(\d+)/?)(?!\w))?"
    r"[\s,.:;)–—-]*(?P<anders>.*)", re.I | re.S)
_RUNDE_IN_WORTEN = re.compile(r"\b(?:aus|von|in)\s+(?:\w+\s+){0,2}Runde\b")  # „aus der ersten“; nicht „mit runden Ecken“
# „die 2 fürs Handy“: Dann steht der Schirm in der Vorlage, und die Zeile Format blieb oft, wie sie war
_HANDY, _PC = r"handy|smartphone|telefon|phone|mobil", r"\bpc\b|desktop|rechner|computer|laptop|bildschirm"
_FUER = re.compile(r"(?:\b(?:und|aber|nur|auch)\s+)*\bfür(?:s|\s+das|\s+den|\s+die|\s+ein\w*)?\s+"
                   rf"(?:(?P<handy>{_HANDY})|(?P<pc>{_PC}))\w*(?:\W+(?:und|aber|nur)\b)*", re.I)


class EntwurfFalsch(Exception):
    """Der Auftrag oder die Nummer passt nicht; der Text sagt, was fehlt."""


def _wie_viele(wert, vorgabe):
    """Die Zahl aus der Zeile Anzahl, als Ziffer oder als Wort."""
    if _KEINE.fullmatch(wert):
        return vorgabe
    m = re.search(rf"\d+|\b(?:{'|'.join(_ZAHLWORT)})", wert.lower())
    return vorgabe if m is None else int(m.group()) if m.group().isdigit() else _ZAHLWORT.index(m.group()) + 1


def auftrag_aus(text):
    """Der Auftrag für Entwürfe als dict: titel, seite, wuensche, inhalt und texte (was in „…“ steht), seit Welle S135
    (Kit-BL-823) auch format (ein Schlüssel von FORMATE, leer ohne Angabe), anzahl und vorlage: None oder runde, nr, anders
    und schirm, das Format, das sie selbst nennt, sonst leer."""
    text = text.replace("\r\n", "\n")
    kopf, mitte, inhalt = text.partition("\n## Inhalt\n")
    titel = re.search(r"^# Entwurf:[ \t]*(\S.*)$", kopf, re.M)
    felder = {name: "\n".join(z.strip() for z in wert.split("\n") if z.strip()) for name, wert in _FELD.findall(kopf)}
    texte = list(dict.fromkeys(_ZITAT.findall(inhalt)))
    mangel = []
    if not titel:
        mangel.append("die erste Zeile heißt „# Entwurf: <Name der Seite>“")
    if not felder.get("Seite"):
        mangel.append("**Seite:** sagt in einem Satz, was für eine Seite das ist")
    if not mitte or not inhalt.strip():
        mangel.append("unter „## Inhalt“ steht von oben nach unten, was auf der Seite ist")
    elif len(texte) < TEXTE_MIN:
        mangel.append(f"unter „## Inhalt“ stehen die Texte der Seite in „…“, mindestens {TEXTE_MIN}")
    elif len(inhalt) > INHALT_ZEICHEN:
        mangel.append(f"der Inhalt hat höchstens {INHALT_ZEICHEN} Zeichen, hier sind es {len(inhalt)}: Nimm die "
                      "Abschnitte, auf die es ankommt, und kürze lange Absätze")
    elif not re.search("leiste|kopfzeile|navigation|menü", inhalt, re.IGNORECASE):
        # in der Probe blieb sie dann im Bild leer oder bekam einen erfundenen Namen
        mangel.append("unter „## Inhalt“ steht zuerst die Leiste oben mit dem Namen und den Verweisen; soll die Seite keine "
                      "haben, schreib: Ohne Leiste oben")
    form = "" if _KEINE.fullmatch(felder.get("Format", "")) else felder["Format"]
    handy, pc = (re.search(wort, form, re.I) for wort in (_HANDY, _PC))
    if handy and pc:
        mangel.append("**Format:** ist PC oder Handy, eines je Runde; das andere zeichnet das Kit danach aus dem, der "
                      "gefällt, mit **Vorlage:**")
    vorlage, roh = None, felder.get("Vorlage", "")
    if not _KEINE.fullmatch(roh):
        m = _VORLAGE.fullmatch(roh)
        if m is None or _RUNDE_IN_WORTEN.search(m["anders"]):
            mangel.append("**Vorlage:** beginnt mit der Nummer des Entwurfs, dahinter steht, was anders wird, etwa: 2, nur "
                          "dunkel; aus einer früheren Runde: <Runde>/<Nummer>, nur dunkel")
        else:
            runde, schirm = next(filter(None, m.group(1, 2, 3, 5, 6, 7)), None), _FUER.search(m["anders"])
            vorlage = {"runde": int(runde) if runde else None, "nr": int(m["nr"]),
                       "anders": _FUER.sub(" ", m["anders"]).strip(" \n,.;:„“”\"»«"),
                       "schirm": "" if schirm is None else "handy" if schirm.group("handy") else "pc"}
    anzahl = _wie_viele(felder.get("Anzahl", ""), 1 if vorlage else ANZAHL)
    if not 1 <= anzahl <= ANZAHL_HOECHSTENS:
        mangel.append(f"**Anzahl:** geht von 1 bis {ANZAHL_HOECHSTENS}; mehr gibt es in der nächsten Runde")
    if mangel:
        raise EntwurfFalsch("Der Auftrag für die Entwürfe ist noch nicht in Form: " + "; ".join(mangel) + ".")
    return {"titel": titel.group(1).strip(), "seite": felder["Seite"], "wuensche": felder.get("Wünsche", ""),
            "inhalt": inhalt.strip(), "texte": texte, "format": "handy" if handy else "pc" if pc else "", "anzahl": anzahl,
            "vorlage": vorlage}


def runden(wurzel):
    oben = strom.notizen(wurzel) / ORDNER
    with contextlib.suppress(OSError):
        return sorted((p for p in oben.iterdir() if p.is_dir() and p.name.isdigit()), key=lambda p: int(p.name))
    return []


def neue_runde(wurzel):
    """Der Ordner der nächsten Runde, angelegt."""
    da_ = runden(wurzel)
    nr = int(da_[-1].name) + 1 if da_ else 1
    ordner = strom.notizen(wurzel) / ORDNER / str(nr)
    ordner.mkdir(parents=True)
    return ordner


def stand_lesen(ordner):
    with contextlib.suppress(OSError, ValueError):
        daten = json.loads((Path(ordner) / "stand.json").read_text(encoding="utf-8"))
        if isinstance(daten, dict) and isinstance(daten.get("entwuerfe"), list):
            return daten
    return None


def mit_entwuerfen(wurzel):
    """[(Ordner, Stand)] der Runden mit Entwürfen, die letzte zuletzt."""
    return [(r, s) for r in runden(wurzel) if (s := stand_lesen(r)) and s["entwuerfe"]]


def gewaehlt(wurzel):
    """(Ordner, Eintrag in stand.json) des Entwurfs, den der Mensch zuletzt gewählt hat, also des jüngsten in Worten;
    (None, None), wenn es keinen gibt."""
    alle = [(p.stat().st_mtime, int(ordner.name), ordner, e) for ordner, stand in mit_entwuerfen(wurzel)
            for e in stand["entwuerfe"] if (p := ordner / f"worte-{e['nr']}.md").is_file()]
    return max(alle, key=lambda fund: fund[:2])[2:] if alle else (None, None)


def zeile(wurzel, seit=0):
    """Was stand dem Berater zu Entwürfen sagt, die seit der letzten Kaskade entstanden (seit: Unix-Zeit); "" ohne welche.
    Welle S136 (Kit-BL-838): In der Probe für das Update von `Feld Q` wollte der Mensch in einem neuen Gespräch den gewählten
    Entwurf noch fürs Handy sehen. Der Berater wusste nichts vom Zeichnen, suchte bei den Handy-Apps und schlug einen
    Webserver vor."""
    da_ = [(r, s) for r, s in mit_entwuerfen(wurzel) if (r / "stand.json").stat().st_mtime > seit]
    if not da_:
        return ""
    ordner, eintrag = gewaehlt(wurzel)
    if ordner in [r for r, _ in da_]:
        lage = f"Gewählt hat der Mensch Entwurf {eintrag['nr']} aus Runde {ordner.name}, gezeichnet {_schirm(eintrag)}."
    else:
        ordner, stand = da_[-1]
        lage = (f"In {im_projekt(wurzel, ordner)} liegt Entwurf {' und '.join(str(e['nr']) for e in stand['entwuerfe'])}, "
                f"gezeichnet {_schirm(stand['entwuerfe'][0])}; gewählt hat der Mensch noch keinen.")
    return (f"Entwürfe (Kit-BL-838): {lage} Will er vor dem Bau einen noch einmal sehen, anders oder fürs Handy, zeichnet "
            f"ihn das Kit, {_dauer(1)}; wie, zeigt dir {kitpfade.PYTHON} {VERB}.")


def _schirm(eintrag):
    return FORMATE[eintrag.get("format", "pc")].fuer


def entwurf_finden(wurzel, nr, runde=None):
    """(Ordner, Eintrag in stand.json) des Entwurfs nr aus dieser Runde, sonst aus der letzten. EntwurfFalsch, wenn es ihn
    dort nicht gibt: Raten soll das Kit nicht, eine Nummer gibt es in jeder Runde wieder."""
    da_ = mit_entwuerfen(wurzel)
    if not da_:
        raise EntwurfFalsch(f"Es gibt noch keine Entwürfe. Zuerst zeichnen: {kitpfade.PYTHON} {VERB} design "
                            f"{auftragsdatei(wurzel)}")
    nummern = {int(o.name): [e["nr"] for e in s["entwuerfe"]] for o, s in da_}
    for ordner, stand in reversed(da_):
        if runde in (None, int(ordner.name)):
            for e in stand["entwuerfe"]:
                if e["nr"] == nr:
                    return ordner, e
            gibt_es = ("In " + im_projekt(wurzel, ordner) + " gibt es Entwurf "
                       + " und ".join(str(n) for n in nummern.pop(int(ordner.name))) + f", nicht {nr}.")
            break
    else:
        gibt_es = f"Eine Runde {runde} mit Entwürfen gibt es nicht."
    frueher = "; ".join(f"{r}: {', '.join(str(n) for n in alle)}" for r, alle in nummern.items())
    raise EntwurfFalsch(gibt_es + (f" Andere Runden und ihre Entwürfe: {frueher}. So nennst du einen daraus: "
                                   f"{max(nummern)}/{nummern[max(nummern)][0]}" if nummern else ""))


_NUMMER = r"(?:\d+/)?\d+"


def _nummer(was):
    """(Nummer, Runde oder None) aus 2 oder 3/2."""
    runde, _, nr = was.rpartition("/")
    return int(nr), int(runde) if runde else None


def _stand_schreiben(ordner, daten):
    (Path(ordner) / "stand.json").write_text(json.dumps(daten, ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                                             newline="\n")


# --- Zeichnen ---------------------------------------------------------------------------------------------------------

# Was der Mensch liest, was das Zeichenmodell bekommt (es versteht Englisch am besten) und die Farben dazu, falls der
# Mensch keine nennt: In der Probe wünschte er „dunkel“, und der Entwurf „wie von Hand“ kam hell wie Papier
RICHTUNGEN = (
    ("ruhig", "calm: a lot of empty space, one accent color, large headline, thin lines instead of boxes", "a light ground"),
    ("wie von Hand", "hand-made: cards with simple line drawings", "a paper-like ground and warm, earthy colors"),
    ("kräftig", "bold and confident: very large headline, strong flat color areas that change from section to section",
     "strong colors, one part of the page dark"),
    # Welle S135 (Kit-BL-823): für mehr als drei und für die zweite Runde, wenn ihm keiner gefiel
    ("geordnet", "strict and clear like a printed timetable: a visible grid, large numerals, left-aligned sans-serif type, "
     "thin rules between all rows", "a white ground, black type and one signal color"),
    ("verspielt", "playful: round shapes, thick soft outlines, cheerful simple illustrations that are larger than usual",
     "a light ground and three friendly colors"),
    ("edel", "elegant: serif headlines with wide letter spacing, hairlines, generous margins, very little decoration",
     "a deep dark ground, cards only a little lighter than the ground, and one metallic accent"),
)
# „Weiß ich nicht“ und „Die Farben suchst du aus“ nennen keine
FARBE = re.compile(r"\b(?:dunk|hell|schwarz|grau|rot|blau|grün|gelb|gold|silber|orange|braun|beige|rosa|pink|lila|violett|"
                   r"türkis|petrol|creme|pastell|bunt)|(?<!\bich )\bweiß(?!t\b|\s+(?:ich|nicht|noch|es|er|der|man)\b)|"
                   r"(?:blau|grün|gelb|grau|braun|gold|\wfarben|farbig)\b|#[0-9a-f]{3,6}\b", re.IGNORECASE)


@dataclass(frozen=True)
class Format:
    """Auf welchem Schirm der Entwurf die Seite zeigt (Welle S135, Kit-BL-823); was das Zeichenmodell davon liest, auf
    Englisch."""
    fuer: str  # wie der Mensch es sagt
    groesse: tuple  # Breite und Höhe des Bildes in Punkten
    seite: str
    reihen: str
    karte: str  # eine Ebene als Muster
    einmal: str


FORMATE = {
    "pc": Format(
        "für den PC", (comfyui.BREITE, comfyui.HOEHE),
        "a complete one-page website, seen from top to bottom on a desktop screen, as one tall flat user interface design. "
        'Aspect ratio "2:3, 1664 x 2496 px".',
        "Cards and steps stand side by side in a grid, and the content fills the width of the page.",
        """{"description": "Card 2 of 4, white fill, 1 px border, corner radius 12 px; on top a small line drawing that fits its topic, 72 px; below it the title '<title>', bold, 30 px; below it the text '<text>', regular, 20 px", "coordinates": "cx: 0.380, cy: 0.420, w: 0.210, h: 0.120", "hierarchy_and_relation": "second of four equal cards in a row below the section heading", "color_specs": ["#FFFFFF", "#D9D2C3", "#1C1A17"]}""",
        "Each of them appears exactly once, and there is no other text on the page:"),
    "handy": Format(
        "fürs Handy", (1152, 3456),
        "a complete one-page website as it looks on a phone, seen from top to bottom, as one very tall flat user interface "
        'design. Aspect ratio "1:3, 1152 x 3456 px": a screen 384 px wide, drawn three times as large.',
        "On a phone everything stands in one column: cards, steps and rows one below the other, each as wide as the page "
        "with a small margin left and right, never side by side. The bar at the top is 170 px high and shows only the name "
        "on the left and, on the right, a menu symbol of three short lines; its links do not appear. Type is large: the "
        "headline 130 px, section headings 78 px, titles 54 px, text 45 px, nothing smaller than 39 px.",
        """{"description": "Card 2 of 4, white fill, 3 px border, corner radius 36 px; on the left a small line drawing that fits its topic, 150 px; to the right of it the title '<title>', bold, 54 px; below the title the text '<text>', regular, 45 px", "coordinates": "cx: 0.500, cy: 0.420, w: 0.900, h: 0.070", "hierarchy_and_relation": "second of four equal cards, one below the other, below the section heading", "color_specs": ["#FFFFFF", "#D9D2C3", "#1C1A17"]}""",
        "Each of them appears exactly once, only the links of the bar at the top are hidden behind its menu symbol, and "
        "there is no other text on the page:"),
}
AUFTRAG_TOKEN, VERSUCHE, EBENEN_MIN, EBENEN_MAX, TEXTE_DA = 7000, 3, 8, 40, 0.6
VARIANTE_TOKEN = 9000  # er schreibt den ganzen Auftrag noch einmal
UNTEN, RAND = 0.99, 0.02  # so weit nach unten und an den Rand reicht die Seite im Bild
LUECKE, LUECKE_AB, ENDE_AB, STRECKEN = 0.06, 0.1, 0.93, 1.6  # wie weit Abschnitte auseinander liegen, ab wann es streckt
DECKT, ENTHAELT, STREIFEN, DECKEN_HOECHSTENS = 0.2, 0.85, 0.015, 1  # wann zwei Ebenen übereinander liegen
ZEICHENAUFTRAG = """You are a senior visual designer. You write the order for an image model that draws user interface designs. Return only one JSON object with exactly these two keys:

"canvas_settings": an object with exactly "aspect_ratio", "ambient_lighting" and "image_style".
"layers": a list of what is visible, from the background to the topmost element. Every layer has exactly these four keys:
- "description": what is visible, concretely: the exact texts in single quotes, typeface style, weight and size in pixels, spacing, border, corner radius and fill.
- "coordinates": one string, exactly in this form: "cx: 0.500, cy: 0.120, w: 0.900, h: 0.160". It is the center and the size as a share of the canvas.
- "hierarchy_and_relation": only alignment, containment and stacking; no texts.
- "color_specs": a list of the hex colors that are really used.

Write it like the specification of an experienced designer, with 15 to 30 layers: the ground, the navigation bar, the opening with one large simple drawing that belongs to exactly this page, each section heading, and every single card, step or row. A card is one layer with everything in it, like this one; its texts and its drawing never get layers of their own:
{karte}
{reihen} Where the page names only a title for a card or a step, its layer ends with the title and is lower: never add a subtitle, a slogan or a copyright line of your own, and no empty bar at the end of the page.

Plan the heights before you write: the sections follow each other from top to bottom in the order of the page and fill the canvas exactly once, and the last one ends at 0.99. No layer leaves the canvas on any side. Two layers overlap only where one contains the other; a button never lies on a drawing or on a text.

The design: {bild} The page fills the whole canvas: no browser frame, no device, no perspective, no margin around it. No photographs, no people: only typography, flat color areas, lines and simple drawings.

The page, in German: {seite}
What the client wishes, in German; it goes first, also before the direction: {wuensche}
The direction of this draft: {richtung}
Its colors: {farben}
{vorlage}
The language of the page is German: copy every text in „…“ below into the descriptions in German, letter by letter, never translated. {einmal}

{inhalt}"""
# Welle S135 (Kit-BL-823): „Die 2, nur dunkel“. Derselbe Auftrag mit derselben Zufallszahl, geändert nur, was er will
VARIANTE = """You are a senior visual designer. Below is the order for an image model that drew a web page. The client likes this draft and wants it again with one change. Return only the whole JSON object again, in exactly the same form.

Change only what the wish needs. Everything else stays as it is, word for word: the same layers in the same order, the same coordinates, the same texts, typefaces and drawings. A wish about colors changes every color on the page that belongs to it: in every description, in every color_specs and in image_style, also where a color is only named in words. Then the whole page fits together, every text is easy to read on its ground, and a page that should be dark is dark from top to bottom, one that should be light is light.{version}

What the client wishes, in German: {anders}

{json}"""
VERSION = (" This is version {nr} of {zahl} that the client sees side by side: fulfil the wish {wie}.")
WIE = (("naheliegend", "in the most obvious way"), ("mutiger", "more boldly than one would expect"),
       ("ruhiger", "as quietly as possible"),
       ("mit anderen Farben", "with other colors than one would expect"),
       ("mit mehr Kontrast", "with more contrast"), ("weicher", "with softer transitions"))
# dasselbe Aussehen auf dem anderen Schirm: Dort steht alles anders, also schreibt das Hausmodell einen neuen Auftrag
ANDERER_SCHIRM = """
This page exists already as a draft for another screen, and the client likes it. Keep its look, so that everybody sees that both are the same website: take over its colors, typefaces, drawings, shapes and borders exactly{ausser}. Lay everything out anew for this screen, with its own sizes of type and every section of the page. This is the order for that draft, without the places of its layers:
{json}
"""
EBENE = {"description", "coordinates", "hierarchy_and_relation", "color_specs"}
_ORT = re.compile(r"cx: [\d.]+, cy: [\d.]+, w: [\d.]+, h: [\d.]+")


def zeichenauftrag_aus(antwort, texte):
    """Der Auftrag für das Zeichenmodell aus der Antwort des Hausmodells; ValueError mit dem Grund, wenn sie nicht in
    Form ist oder zu viele Texte fehlen."""
    anfang, ende = antwort.find("{"), antwort.rfind("}")
    if anfang < 0 or ende < anfang:
        raise ValueError("keine Klammern in der Antwort")
    daten = json.loads(antwort[anfang:ende + 1])
    ebenen = daten.get("layers") if isinstance(daten, dict) else None
    if not isinstance(ebenen, list) or not isinstance(daten.get("canvas_settings"), dict):
        raise ValueError("canvas_settings oder layers fehlt")
    for e in ebenen:
        if (not isinstance(e, dict) or set(e) != EBENE or not isinstance(e["description"], str)
                or not _ORT.fullmatch(str(e["coordinates"]))):
            raise ValueError("eine Ebene ist nicht in Form")
    if not EBENEN_MIN <= len(ebenen) <= EBENEN_MAX:
        raise ValueError(f"{len(ebenen)} Ebenen")
    steht = len(texte) - len(fehlende(ebenen, texte))
    if steht < TEXTE_DA * len(texte):
        raise ValueError(f"nur {steht} von {len(texte)} Texten")
    return {"canvas_settings": daten["canvas_settings"], "layers": zurechtgerueckt(ohne_erfundenes(ebenen, texte))}


def fehlende(ebenen, texte):
    """Die Texte der Seite, die in keiner Ebene stehen. Ein Name und sein Preis dürfen getrennt dastehen."""
    alles = "\n".join(e["description"] for e in ebenen)
    return [t for t in texte if t not in alles and not all(w in alles for w in t.split())]


_IM_BILD = r"(?<!\w)'([^']{2,}?)'(?!\w)"  # was in der Beschreibung einer Ebene zitiert ist: Texte, auch Schriftnamen
_ZEILE = r"(?:text|subtext|subtitle|caption|tagline|slogan|copyright)\b\s*:?\s*'([^']{2,}?)'(?!\w)"
_WORT = r"[^\W\d_]{3,}|\d{2,}"


def ohne_erfundenes(ebenen, texte):
    """Die Ebenen ohne die Zeilen, in denen ein Wort oder eine Zahl steht, die der Auftrag nicht kennt: In der Probe
    bekam jede Karte ohne Text einen Untertitel dazu, und die Fußzeile ein Jahr. Aus einer Beschreibung fällt der Teil
    mit der erfundenen Zeile samt ihrer Schrift; eine Ebene, die nur daraus besteht oder nur leeren Platz bestellt, fällt
    ganz weg."""
    bekannt = {w.casefold() for t in texte for w in re.findall(_WORT, t)}
    raus = []
    for ebene in ebenen:
        text = ebene["description"]
        if re.match(r"(?:empty|blank|unused|spacer)\b", text, re.IGNORECASE) and not re.search(_IM_BILD, text):
            continue
        falsch = [z for z in re.findall(_ZEILE, text, re.IGNORECASE)
                  if any(w.casefold() not in bekannt for w in re.findall(_WORT, z))]
        if falsch and len(falsch) == len(re.findall(_IM_BILD, text)) and not re.search("drawing|icon", text, re.IGNORECASE):
            continue
        for z in falsch:
            text = re.sub(rf"(?:^|[;,]|\.\s)(?:(?!\.\s)[^;,'])*'{re.escape(z)}'[^;']*(?=;|$|[,.][^;,.']*')", "", text, count=1)
        raus.append({**ebene, "description": text.strip(" ;,")})
    return raus


def _kasten(ebene):
    """(links, oben, rechts, unten) einer Ebene als Anteil am Bild."""
    x, y, breite, hoehe = (float(z) for z in re.findall(r"[\d.]+", ebene["coordinates"]))
    return x - breite / 2, y - hoehe / 2, x + breite / 2, y + hoehe / 2


def zurechtgerueckt(ebenen):
    """Die Ebenen so, dass sie ins Bild passen. Ohne Nachdenken rechnet das Hausmodell die Höhen nicht zusammen: In der
    Probe reichte eine Seite bis 1.14, und das Zeichenmodell malte Preise und Kontakt ineinander. Ragt sie unten hinaus,
    wird alles gleichmäßig niedriger; was links oder rechts übersteht, rückt herein."""
    mitte = [e for e in ebenen if _kasten(e)[3] - _kasten(e)[1] < UNTEN]  # ohne den Grund, der das Bild füllt
    faktor = min(1.0, UNTEN / max((_kasten(e)[3] for e in mitte), default=1.0))
    neu = []
    for e in ebenen:
        links, oben, rechts, unten = _kasten(e)
        if e in mitte:
            oben, unten = max(0.0, oben * faktor), unten * faktor
        breite = rechts - links
        if breite < 1 - 2 * RAND:
            links = min(max(links, RAND), 1 - RAND - breite)
            rechts = links + breite
        neu.append(dict(e, coordinates=f"cx: {(links + rechts) / 2:.3f}, cy: {(oben + unten) / 2:.3f}, "
                                       f"w: {breite:.3f}, h: {unten - oben:.3f}"))
    return neu


def gefuellt(ebenen):
    """Die Ebenen so verteilt, dass die Seite das Bild füllt (Welle S135, Kit-BL-835). Auf einer Seite mit wenig Text plant
    das Hausmodell die Höhen zu knapp: In der Probe blieb in sechs von 21 Aufträgen bis zu einem Drittel des Bildes leer,
    unten oder vor der Zeile ganz unten. Das Kit macht die Lücken klein und zieht alles gleichmäßig in die Länge; einen
    Auftrag, der das Bild schon füllt, lässt es, wie er ist."""
    mitte = [e for e in ebenen if _kasten(e)[3] - _kasten(e)[1] < UNTEN]
    ende, luecken = 0.0, []
    for oben, unten in sorted((_kasten(e)[1], _kasten(e)[3]) for e in mitte):
        if oben - ende > LUECKE:
            luecken.append((oben, oben - ende - LUECKE))
        ende = max(ende, unten)
    if not mitte or ende >= ENDE_AB and all(zu_viel + LUECKE <= LUECKE_AB for _, zu_viel in luecken):
        return ebenen
    faktor = min(STRECKEN, UNTEN / (ende - sum(zu_viel for _, zu_viel in luecken)))
    neu = []
    for e in ebenen:
        links, oben, rechts, unten = _kasten(e)
        if e in mitte:
            weg = sum(zu_viel for ab, zu_viel in luecken if ab <= oben)
            oben, unten = (oben - weg) * faktor, (unten - weg) * faktor
        neu.append(dict(e, coordinates=f"cx: {(links + rechts) / 2:.3f}, cy: {(oben + unten) / 2:.3f}, "
                                       f"w: {rechts - links:.3f}, h: {unten - oben:.3f}"))
    return neu


def ueberdeckt(ebenen):
    """Wie viele Paare von Ebenen übereinander liegen, ohne dass eine die andere enthält. Ein schmaler Streifen zählt
    nicht, etwa die Überschrift, die bis an ihre Karten reicht: Den gleicht das Zeichenmodell aus."""
    zahl, kaesten = 0, [_kasten(e) for e in ebenen]
    for i, a in enumerate(kaesten):
        for b in kaesten[i + 1:]:
            breite, hoehe = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
            if breite <= 0 or hoehe <= STREIFEN:
                continue
            kleiner = min((k[2] - k[0]) * (k[3] - k[1]) for k in (a, b))
            zahl += DECKT < breite * hoehe / kleiner < ENTHAELT
    return zahl


_GESAGT = re.compile(  # „dunkel“ allein gilt der Seite, „ein dunkles Blau“ nicht
    r"\b(dunkel|dark|dunkle[rsnm]?(?=\s+(?:{was})\b))\b|\b(hell|light|helle[rsnm]?(?=\s+(?:{was})\b))\b".format(
        was="Seite|Website|Design|Grund|Hintergrund|Stil|Look|Modus|Aussehen|Entwurf|Version|Variante"), re.I)
_VERNEINT = re.compile(r"\b(?:nicht|nie|kein\w*|statt|ohne|weniger|weder|zu)\b[^.;,!?\n]*\Z", re.I)


def grundton(wunsch):
    """dunkel oder hell, wenn der Mensch das klar für die ganze Seite will, sonst leer (Welle S135, Kit-BL-823)."""
    toene = {"dunkel" if m.group(1) else "hell" for m in _GESAGT.finditer(wunsch)}
    if len(toene) != 1 or any(_VERNEINT.search(wunsch[:m.start()]) for m in _GESAGT.finditer(wunsch)):
        return ""
    return toene.pop()


def _helligkeit(farbe):
    """Wie hell eine Farbe #rrggbb wirkt, 0 bis 1."""
    r, g, b = (int(farbe[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return 0.299 * r + 0.587 * g + 0.114 * b


def _im_ton(ebenen, ton):
    """ValueError, wenn der Grund der Seite nicht so hell oder dunkel ist, wie der Mensch sie will: Im Feld kam eine ganze
    Runde hell, und er hatte dunkel gesagt."""
    grund = next((f for e in ebenen if _kasten(e)[3] - _kasten(e)[1] >= UNTEN for f in map(str, e["color_specs"] or ())
                  if re.fullmatch(r"#[0-9a-fA-F]{6}", f)), None)
    if ton and grund and (_helligkeit(grund) < 0.5) != (ton == "dunkel"):
        raise ValueError(f"die Seite soll {ton} sein, und ihr Grund ist {grund}")


def _ohne_orte(auftrag):
    """Der Auftrag der Vorlage ohne das, was nur zu ihrem Schirm gehört. Mit den Orten stellte das Hausmodell auch am PC
    alles untereinander wie am Handy, und die letzten Abschnitte passten nicht mehr ins Bild."""
    daten = json.loads(auftrag)
    stil = {k: v for k, v in daten["canvas_settings"].items() if k != "aspect_ratio"}
    ebenen = [{"description": e["description"], "color_specs": e["color_specs"]} for e in daten["layers"]]
    return json.dumps({"canvas_settings": stil, "layers": ebenen}, ensure_ascii=False)


def zeichenfrage(a, nr):
    """Was das Hausmodell für Entwurf nr gefragt wird. Nennt der Mensch Farben, oder hell oder dunkel, gilt das für alle
    Entwürfe, und die Richtung bestimmt nur den Charakter. Mit einer Vorlage (zeichne) ändert es nur sie, oder es überträgt
    ihr Aussehen auf den anderen Schirm."""
    form, vorlage = FORMATE[a.get("format") or "pc"], a.get("vorlage")
    wunsch, text = a["wuensche"], ""
    eigene = ("only as the client wishes, for the ground and for every section; a page that should be dark is dark from top "
              "to bottom, one that should be light is light")
    if vorlage:
        wunsch, zahl = vorlage["anders"], a.get("anzahl", 1)
        if vorlage["format"] == a["format"]:
            version = VERSION.format(nr=nr, zahl=zahl, wie=WIE[nr - 1][1]) if zahl > 1 else ""
            return VARIANTE.format(anders=wunsch, json=vorlage["auftrag"], version=version)
        ausser = ", except for what the client wishes above" if wunsch else ""
        text = ANDERER_SCHIRM.format(json=_ohne_orte(vorlage["auftrag"]), ausser=ausser)
        richtung, sonst = "exactly the look of the draft below", "exactly those of the draft below"
    else:
        _, richtung, sonst = a["richtungen"][nr - 1] if "richtungen" in a else RICHTUNGEN[nr - 1]
    return ZEICHENAUFTRAG.format(seite=a["seite"], wuensche=wunsch or "none", inhalt=a["inhalt"], richtung=richtung,
                                 farben=eigene if FARBE.search(wunsch) else sonst, vorlage=text, karte=form.karte,
                                 reihen=form.reihen, bild=form.seite, einmal=form.einmal)


def _auftraege(a, ordner, sag):
    """Die Aufträge für das Zeichenmodell, drei zugleich, als {Nummer: Text}; was nicht gelingt, fehlt. Liegen in einem zu
    viele Ebenen übereinander, oder fehlen Texte der Seite, schreibt das Hausmodell ihn noch einmal neu, und der bessere
    gilt."""
    # Bei einer Vorlage gilt nur, was er an ihr anders will: Seine Wünsche von früher sind in ihr schon aufgegangen
    ton = grundton(a["vorlage"]["anders"] if a["vorlage"] else a["wuensche"])
    token = VARIANTE_TOKEN if a["vorlage"] else AUFTRAG_TOKEN
    dieselbe = a["vorlage"] and a["vorlage"]["format"] == a["format"]  # dort bleibt jede Ebene, wo sie in der Vorlage ist

    def einer(nr):
        text = zeichenfrage(a, nr)
        bester = None
        for versuch in range(1, VERSUCHE + 1):
            try:
                antwort = openrouter.auftrag(lmsteuerung.VORGABE_URL, MODELL_TURBO, text, max_tokens=token,
                                             denkstufe="none")
                fertig = zeichenauftrag_aus(antwort.text, a["texte"])
                _im_ton(fertig["layers"], ton)
            except (ValueError, lmrest.AntwortUnbrauchbar) as fehler:
                sag(f"Der Auftrag für Entwurf {nr} war nicht in Form ({fehler}).")
                continue
            zahl = ueberdeckt(fertig["layers"]) + len(fehlende(fertig["layers"], a["texte"]))
            if bester is None or zahl < bester[0]:
                if not dieselbe:
                    fertig["layers"] = gefuellt(fertig["layers"])
                bester = zahl, json.dumps(fertig, ensure_ascii=False, indent=1)
            if zahl <= DECKEN_HOECHSTENS or versuch > 1:
                break
        if bester is None:
            return nr, None
        (ordner / f"{nr}.json").write_text(bester[1] + "\n", encoding="utf-8", newline="\n")
        return nr, bester[1]
    with ThreadPoolExecutor(ZUGLEICH) as topf:
        return {nr: text for nr, text in topf.map(einer, range(1, a["anzahl"] + 1)) if text}


def _bilder(a, auftraege, ordner, sag):
    """Zeichnet die Aufträge nacheinander. Liefert ([je Entwurf nr, richtung, bild, s, format und zufall], Grund des letzten
    Fehlers). Eine Variante bekommt die Zufallszahl ihrer Vorlage, dann bleibt im Bild stehen, was sich nicht ändert."""
    fertig, grund, vorlage = [], "", a["vorlage"]
    runde = int(ordner.name) if ordner.name.isdigit() else 1
    try:
        with strom.messen(), comfyui.Zeichner(ordner / "comfyui.log") as zeichner:
            for nr, text in sorted(auftraege.items()):
                richtung, anfang = _richtung(a, nr), time.monotonic()
                zufall = vorlage["zufall"] if vorlage and vorlage["format"] == a["format"] else 100 * runde + nr
                sag(f"Entwurf {nr} von {a['anzahl']}, {richtung}: zeichnet, rund eine halbe Minute")
                try:
                    zeichner.bild(text, zufall, ordner / f"{nr}.png", f"Entwurf {nr}", FORMATE[a["format"]].groesse)
                except comfyui.ZeichnenFalsch as fehler:
                    grund = str(fehler)
                    sag(f"Entwurf {nr} kam nicht zustande: {grund}")
                    if not zeichner.lebt():
                        break
                    continue
                fertig.append({"nr": nr, "richtung": richtung, "bild": f"{nr}.png",
                               "s": round(time.monotonic() - anfang), "format": a["format"], "zufall": zufall})
    except comfyui.ZeichnenFalsch as fehler:
        grund = str(fehler)
    return fertig, grund


ZUGLEICH = 3  # so viele Anfragen nimmt das Hausmodell auf einmal


def _richtung(a, nr):
    """Wie Entwurf nr für den Menschen heißt: seine Richtung oder was an der Vorlage anders ist."""
    if not a["vorlage"]:
        return a["richtungen"][nr - 1][0]
    anders = a["vorlage"]["anders"] or FORMATE[a["format"]].fuer
    fassung = f", {WIE[nr - 1][0]}" if a["anzahl"] > 1 and a["vorlage"]["format"] == a["format"] else ""
    return f"wie Entwurf {a['vorlage']['nr']}, {anders if len(anders) <= 60 else anders[:57] + '…'}{fassung}"


def ergaenzt(wurzel, a):
    """Der Auftrag mit dem, was nur das Projekt weiß: seine Richtungen, oder der Entwurf, den er abwandelt (Welle S135,
    Kit-BL-823). Gefiel ihm in einer Runde keiner, kommen in der nächsten andere Richtungen, nicht dieselben drei noch
    einmal. EntwurfFalsch, wenn die Vorlage nicht taugt."""
    if not a["vorlage"]:
        schon = sum(len([e for e in s["entwuerfe"] if any(e["richtung"] == r[0] for r in RICHTUNGEN)])
                    for _, s in mit_entwuerfen(wurzel))
        return {**a, "format": a["format"] or "pc",
                "richtungen": [RICHTUNGEN[(schon + i) % len(RICHTUNGEN)] for i in range(a["anzahl"])]}
    v = a["vorlage"]
    ordner, eintrag = entwurf_finden(wurzel, v["nr"], v["runde"])
    format_, datei, damals = eintrag.get("format", "pc"), ordner / f"{v['nr']}.json", None
    with contextlib.suppress(OSError, UnicodeDecodeError, EntwurfFalsch):
        damals = auftrag_aus((ordner / "auftrag.md").read_text(encoding="utf-8"))
    # Sein Schirm bleibt, es sei denn, die Vorlage nennt einen anderen oder die Zeile Format ist seitdem geändert
    wie_damals = not a["format"] or damals and (damals["format"] or "pc") == a["format"]
    a = {**a, "format": v["schirm"] or (format_ if wie_damals else a["format"])}
    name = f"{v['runde']}/{v['nr']}" if v["runde"] else str(v["nr"])
    nimm_ihn = f"{kitpfade.PYTHON} {VERB} nimm {name}"
    if not v["anders"] and format_ == a["format"]:
        anderer = next(f.fuer for schluessel, f in FORMATE.items() if schluessel != format_)
        raise EntwurfFalsch("**Vorlage:** nennt nur die Nummer. Dahinter steht, was an dem Entwurf anders wird, etwa: "
                            f"{name}, nur dunkel, oder: {name} {anderer}. Soll er so bleiben: {nimm_ihn}")
    if not datei.is_file():
        raise EntwurfFalsch(f"Entwurf {v['nr']} in {im_projekt(wurzel, ordner)} ist ein Bild des Menschen, das kann das Kit "
                            f"nicht abwandeln. Nimm ihn so, wie er ist ({nimm_ihn}), und ändere danach die Worte, oder lass "
                            "ohne Vorlage neu zeichnen.")
    auftrag = json.dumps(json.loads(datei.read_text(encoding="utf-8")), ensure_ascii=False)
    if damals and format_ == a["format"]:  # dieselbe Seite noch einmal, also mit den Texten von damals
        a["texte"] = damals["texte"]
    return {**a, "vorlage": {**v, "format": format_, "auftrag": auftrag, "ordner": ordner, "bild": eintrag["bild"],
                             "zufall": eintrag.get("zufall", 100 * int(ordner.name) + v["nr"])}}


def zeichne(wurzel, ordner, sag=sag_):
    """Zeichnet zum Auftrag in ordner die Entwürfe und legt die Seite zum Wählen an (index.html, stand.json). Liefert den
    Exit: EXIT_OK, sobald einer da ist."""
    ordner, start = Path(ordner), time.monotonic()
    ordner = ordner if ordner.is_absolute() else Path(wurzel) / ordner
    try:
        a = ergaenzt(wurzel, auftrag_aus((ordner / "auftrag.md").read_text(encoding="utf-8")))
    except (OSError, UnicodeDecodeError, EntwurfFalsch) as fehler:
        sag(str(fehler))
        return EXIT_FALSCH
    if comfyui.fehlt():
        sag(comfyui.nicht_eingerichtet())
        return EXIT_FALSCH
    fertig, grund = [], ""
    try:
        with openrouter.sitzung(lmsteuerung.VORGABE_URL) as sitzung:
            sag(f"Entwürfe für „{a['titel']}“: Zuerst schreibt das Hausmodell "
                + ("einen ausführlichen Auftrag." if a["anzahl"] == 1 else f"{_zahl(a['anzahl'])} ausführliche Aufträge."))
            sitzung.modell(MODELL_TURBO)
            auftraege = _auftraege(a, ordner, sag)
            if hasattr(sitzung, "leeren"):
                sitzung.leeren()
            grund = comfyui.zu_wenig_frei() if auftraege else ""
            if auftraege and not grund:
                fertig, grund = _bilder(a, auftraege, ordner, sag)
    except lmsteuerung.LmStudioFehler as fehler:
        sag(f"LM Studio: {fehler}")
        return EXIT_LM
    except lmrest.LmRestFehler as fehler:
        sag(str(fehler))
        return EXIT_LM
    dauer, stand = time.monotonic() - start, {"titel": a["titel"], "entwuerfe": fertig, "grund": grund, "offen": False}
    if fertig:
        (ordner / "index.html").write_text(seite_zum_waehlen(a["titel"], fertig, a["vorlage"]), encoding="utf-8",
                                           newline="\n")
        stand["offen"] = flutterapp.oeffnen((ordner / "index.html").resolve().as_uri())
    _stand_schreiben(ordner, stand)
    protokoll.anhaengen(strom.notizen(wurzel), art="spezialist", quelle=f"{im_projekt(wurzel, ordner)}#entwuerfe",
                        modell=None, ergebnis="ok" if fertig else "fehler", grund=None if fertig else grund or None,
                        exit=EXIT_OK if fertig else EXIT_NICHTS, sekunden=round(dauer, 1))
    if not fertig:
        sag(f"Kein Entwurf: {grund or 'das Hausmodell schrieb keinen brauchbaren Auftrag'}")
        return EXIT_NICHTS
    sag(f"{len(fertig)} {'Entwurf' if len(fertig) == 1 else 'Entwürfe'} in {_minuten(dauer)}, "
        + ("offen im Browser" if stand["offen"] else "im Browser öffnen") + f": {ordner / 'index.html'}")
    return EXIT_OK


def _minuten(sekunden):
    return f"{sekunden / 60:.1f} Minuten".replace(".", ",")


def _zahl(n):
    """Die Zahl als Wort, wie sie vor „Entwürfe“ steht."""
    return "einen" if n == 1 else _ZAHLWORT[n - 1] if 1 < n <= len(_ZAHLWORT) else str(n)


def _dauer(anzahl):
    """Wie lange so viele Entwürfe ungefähr dauern: je drei Aufträge eine Minute, der Start, je Bild eine halbe."""
    minuten = round((60 * -(-anzahl // ZUGLEICH) + 15 + 30 * anzahl) / 60)
    return f"rund {_zahl(minuten)} Minuten"


SEITE = """<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Entwürfe: {titel}</title>
<style>
:root {{ color-scheme: light dark; --grund: light-dark(#f4f4f2, #17181b); --text: light-dark(#1c1d20, #ececea); }}
body {{ margin: 0; padding: 1.5rem; background: var(--grund); color: var(--text); font: 1rem/1.5 system-ui; }}
h1 {{ margin: 0 0 .5rem; font-size: 1.5rem; }}
p {{ margin: 0 0 1rem; max-width: 70ch; }}
.reihe {{ display: grid; gap: 1.5rem; grid-template-columns: repeat(auto-fit, minmax(min(100%, 20rem), 1fr)); }}
figure {{ margin: 0; }}
figcaption {{ margin-bottom: .5rem; font-size: 1.25rem; font-weight: 600; }}
.handy {{ grid-template-columns: repeat(auto-fit, minmax(min(100%, 13rem), 24rem)); }}
img {{ display: block; width: 100%; height: auto; border: 1px solid color-mix(in srgb, var(--text) 25%, transparent); }}
</style>
</head>
<body>
<h1>Entwürfe: {titel}</h1>
<p>Sag dem Berater die Nummer, die dir gefällt, oder was anders werden soll. Ein Klick auf ein Bild zeigt es groß.</p>
<p>Es geht nur um das Aussehen. Verschriebene Wörter sind Fehler des Zeichners; deine Texte bleiben, wie sie sind.</p>
<div class="{reihe}">
{bilder}
</div>
</body>
</html>
"""


def seite_zum_waehlen(titel, entwuerfe, vorlage=None):
    """Die Entwürfe nebeneinander; eine Vorlage steht zum Vergleich davor, mit der Nummer, unter der man sie noch nehmen
    kann."""
    def figur(kopf, bild, form):
        breite, hoehe = FORMATE[form].groesse
        kopf = html.escape(kopf)
        return (f'<figure><figcaption>{kopf}</figcaption><a href="{bild}"><img src="{bild}" width="{breite}" '
                f'height="{hoehe}" alt="Entwurf {kopf}"></a></figure>')
    bilder = [figur(f"{e['nr']}: {e['richtung']}", e["bild"], e.get("format", "pc")) for e in entwuerfe]
    if vorlage:
        runde = vorlage["ordner"].name
        bilder.insert(0, figur(f"{runde}/{vorlage['nr']}: die Vorlage", f"../{runde}/{vorlage['bild']}", vorlage["format"]))
    schmal = all(e.get("format") == "handy" for e in entwuerfe)
    return SEITE.format(titel=html.escape(titel), bilder="\n".join(bilder), reihe="reihe handy" if schmal else "reihe")


# --- Den gewählten in Worte fassen ------------------------------------------------------------------------------------

LESEN = """Das Bild ist der Entwurf einer Website{schirm}{was}. Ein anderer baut sie danach mit HTML und CSS; er sieht das Bild nicht und kann dich nicht fragen.{inhalt}

Beschreib das Aussehen auf dem Bild so genau, dass er es nachbauen kann:
- der Gedanke dahinter in einem Satz: was der Mensch zuerst sieht
- Farben als Hex-Werte: Grund, Flächen, Schrift, Linien, ein oder zwei Akzente, und wo jede steht
- Schrift: nur Schriften, die jedes Gerät hat (etwa system-ui, Georgia, ui-monospace), mit Größe und Stärke für Überschriften, Text und Kleines
- je Abschnitt von oben nach unten: {aufbau}, Abstände, Ausrichtung, was eine Karte ist und was nicht
- Formen, Linien, Schatten und kleine Zeichnungen: was, wo, wie groß, aus welchen einfachen Formen

Lies Farben, Größen und Abstände vom Bild ab. Was sich mit HTML, CSS und SVG nicht bauen lässt, ersetzt du durch etwas Ähnliches. Schreib keine Texte der Seite ab; nenne einen Abschnitt bei seinem Namen, ohne Anführungszeichen. Nur kurze Listen mit „- “, keine Überschriften mit #. Höchstens 600 Wörter. Antworte nur mit der Beschreibung."""
# Welle S135 (Kit-BL-823): auf welchem Schirm der Entwurf die Seite zeigt
SCHIRM = {
    "pc": ("", "Aufbau am PC (1280 Pixel breit) und am Handy (360 Pixel breit; Karten und Spalten stehen dort "
               "untereinander)"),
    "handy": (" am Handy, dreimal so groß gezeichnet, wie sie dort ist (ein Drittel der Punkte im Bild sind also die Pixel "
              "der Seite)",
              "Aufbau am Handy (360 Pixel breit), wie im Bild, und am PC (1280 Pixel breit), den du daraus ableitest: "
              "Karten und Schritte stehen dort nebeneinander, die Leiste zeigt statt des Zeichens für das Menü ihre "
              "Verweise, und keine Zeile Text ist breiter als 70 Zeichen"),
}
WORTE_TOKEN, WORTE_MIN, FARBEN_MIN = 6000, 120, 3


def worte_aus(antwort):
    """Die Beschreibung, wie sie in einen Auftrag passt: ohne Zaun, Überschriften, Anführungszeichen und Backticks, denn
    was im Auftrag in „…“ steht, verlangt der Plan wörtlich auf der Seite, und was in Backticks steht, hält er für einen
    Namen im Code. ValueError, wenn sie nichts taugt."""
    text = re.sub(r"(?m)^```\w*[ \t]*$", "", antwort).strip()
    text = re.sub(r"(?m)^#{1,6}[ \t]+(.+)$", r"**\1**", text)
    text = re.sub(r"[„“”\"`]", "", text)
    if len(text.split()) < WORTE_MIN:
        raise ValueError(f"nur {len(text.split())} Wörter")
    if len(set(re.findall(r"#[0-9a-fA-F]{6}\b", text))) < FARBEN_MIN:
        raise ValueError("fast keine Farben")
    return text


def lies(wurzel, ordner, nr, sag=sag_):
    """Das Hausmodell sieht den Entwurf nr in ordner an und schreibt nach worte-<nr>.md, wie er aussieht, fertig als
    Abschnitt „## Aussehen“ für den Auftrag einer Kaskade. Liefert den Exit."""
    ordner = Path(ordner)
    ordner = ordner if ordner.is_absolute() else Path(wurzel) / ordner
    bild, start = ordner / f"{nr}.png", time.monotonic()
    if not bild.is_file():
        sag(f"{bild} gibt es nicht.")
        return EXIT_FALSCH
    was = inhalt = ""
    eintrag = next((e for e in (stand_lesen(ordner) or {"entwuerfe": []})["entwuerfe"] if e["nr"] == nr), {})
    schirm, aufbau = SCHIRM[eintrag.get("format", "pc")]
    with contextlib.suppress(OSError, UnicodeDecodeError, EntwurfFalsch):
        a = auftrag_aus((ordner / "auftrag.md").read_text(encoding="utf-8"))
        was = f": {a['seite']}"
        inhalt = (" Ihr Inhalt steht fest. Wörter im Bild, die davon abweichen, sind Fehler des Zeichners; eine Zeile, "
                  "die hier nicht steht, beschreibst du nicht, auch nicht ihre Schrift:\n\n"
                  f"{a['inhalt']}")
    text, grund = LESEN.format(was=was, inhalt=inhalt, schirm=schirm, aufbau=aufbau), ""
    try:
        with openrouter.sitzung(lmsteuerung.VORGABE_URL) as sitzung:
            sag(f"Das Hausmodell sieht sich Entwurf {nr} an und schreibt auf, wie er aussieht, rund eine Minute.")
            sitzung.bild = True
            sitzung.modell(MODELL_GROSS)
            for versuch in range(1, VERSUCHE + 1):
                try:
                    antwort = openrouter.auftrag(lmsteuerung.VORGABE_URL, MODELL_GROSS, text, bilder=(bild,),
                                                 max_tokens=WORTE_TOKEN, denkstufe="low")
                    worte = worte_aus(antwort.text)
                    break
                except (ValueError, lmrest.AntwortUnbrauchbar) as fehler:
                    grund = str(fehler)
                    sag(f"Versuch {versuch}: Die Beschreibung ist nicht brauchbar ({grund}).")
            else:
                worte = ""
    except (lmsteuerung.LmStudioFehler, lmrest.LmRestFehler) as fehler:
        sag(str(fehler))
        return EXIT_LM
    protokoll.anhaengen(strom.notizen(wurzel), art="spezialist", quelle=f"{im_projekt(wurzel, ordner)}#worte-{nr}", modell=None,
                        ergebnis="ok" if worte else "fehler", grund=None if worte else grund,
                        exit=EXIT_OK if worte else EXIT_NICHTS, sekunden=round(time.monotonic() - start, 1))
    if not worte:
        return EXIT_NICHTS
    ziel = ordner / f"worte-{nr}.md"
    ziel.write_text("## Aussehen\nSo sieht die Seite aus, abgelesen vom Entwurf, den der Mensch gewählt hat. Die Texte "
                    f"stehen in der Schnittstelle, nicht hier.\n\n{worte}\n", encoding="utf-8", newline="\n")
    sag(f"{ziel}: {len(worte.split())} Wörter")
    return EXIT_OK


# --- Was der Berater ruft ---------------------------------------------------------------------------------------------

SCHON_GEZEICHNET = ("Auf diese Nachricht des Menschen hat das Kit schon gezeichnet. Zeig ihm die Entwürfe und frag ihn, "
                    "welcher ihm gefällt oder was anders werden soll; nach seiner Antwort zeichnet es wieder "
                    "(Kit-BL-801).")


def aufruf(werkbank, was, ordner, nr=None):
    """Was der Vermittler für den Berater startet, ohne Shell; ValueError, wenn es das nicht gibt."""
    if (was, nr is None) not in (("zeichne", True), ("lies", False)):
        raise ValueError(was)
    return [sys.executable, str(werkbank), "spezialist", was, str(ordner)] + ([str(int(nr))] if was == "lies" else [])


def _wahl(wurzel):
    """Was der Berater auf die Antwort des Menschen tut; es steht schon in der Ausgabe seines Aufrufs, denn den Hinweis
    danach sieht er nur einmal. In der Probe ließ er auf „Die dritte gefällt mir. Nur das Blau ist mir zu hart“ alles neu
    zeichnen, und der gewählte Entwurf wäre weg gewesen. Der Befehl steht für sich: Aus „rufst du … nimm <Nummer> auf“
    wurde in der Probe zu S135 der Aufruf „nimm 2/3 auf“."""
    datei = auftragsdatei(wurzel)
    return (f"Gefällt ihm einer, wie er ist: {kitpfade.PYTHON} {VERB} nimm <Nummer>, und bei einem aus einer früheren Runde "
            "nimm <Runde>/<Nummer>. Will er einen davon anders („die 2, nur dunkel“, „die 2 fürs Handy“), schreibst du "
            f"genau das in {datei} unter **Vorlage:**, dazu **Anzahl:** 1, wenn er keine Zahl nennt, und lässt noch einmal "
            "zeichnen: So sieht er denselben Entwurf geändert, bevor er wählt. Gefällt ihm keiner, kommen seine Wünsche "
            "unter **Wünsche:** dazu, **Vorlage:** ist keine und **Anzahl:** 3; dann zeichnet es andere Richtungen.")


def angenommen(auftrag, wurzel):
    """Die Ausgabe an den Berater, sobald sein Vermittler den Spezialisten startet (consultant.Fahrer)."""
    wartet = ("Deine nächste Anfrage wartet so lange; dann trägt sie einen Hinweis des Kits. Ruf bis dahin nichts weiter "
              "auf (Kit-BL-801). ")
    if auftrag["was"] == "lies":
        return (f"Das Hausmodell sieht sich Entwurf {auftrag['nr']} jetzt an, rund eine Minute, im Terminal des Beraters. "
                f"{wartet}Danach steht das Aussehen in Worten in {worte_datei(auftrag)}.")
    anzahl = ANZAHL
    with contextlib.suppress(OSError, UnicodeDecodeError, EntwurfFalsch):
        anzahl = auftrag_aus((Path(wurzel) / auftrag["ordner"] / "auftrag.md").read_text(encoding="utf-8"))["anzahl"]
    return (f"Das Zeichenmodell malt jetzt {_zahl(anzahl)} {'Entwurf' if anzahl == 1 else 'Entwürfe'}, {_dauer(anzahl)}, im "
            f"Terminal des Beraters. {wartet}Danach wählt der Mensch. {_wahl(wurzel)}")


def worte_datei(auftrag):
    return f"{auftrag['ordner']}/worte-{auftrag['nr']}.md"


def im_projekt(wurzel, pfad):
    """Der Pfad kurz, wie er im Projekt heißt."""
    with contextlib.suppress(ValueError):
        return Path(pfad).resolve().relative_to(Path(wurzel).resolve()).as_posix()
    return str(pfad)


def _fahren(wurzel, was, ordner, nr, sag):
    """Lässt den Vermittler fahren, wenn der Berater läuft, sonst fährt es hier."""
    import consultant  # spät: er kennt dieses Modul auch
    if lmsteuerung.berater_laeuft():
        code, text = consultant.spezialist_rufen(wurzel, {"was": was, "ordner": ordner, "nr": nr})
        sag(text)
        return code
    return zeichne(wurzel, ordner, sag) if was == "zeichne" else lies(wurzel, ordner, nr, sag)


def design(wurzel, datei, sag=sag_):
    """Prüft den Auftrag des Beraters, legt eine neue Runde an und lässt zeichnen."""
    try:
        text = (Path(wurzel) / datei).read_text(encoding="utf-8-sig")
        ergaenzt(wurzel, auftrag_aus(text))
    except (OSError, UnicodeDecodeError):
        sag(f"{datei} gibt es nicht oder ist kein Text. Schreib den Auftrag nach {auftragsdatei(wurzel)}, in dieser "
            f"Form:\n\n{FORM}")
        return EXIT_FALSCH
    except EntwurfFalsch as fehler:
        sag(f"{fehler} So sieht er aus:\n\n{FORM}")
        return EXIT_FALSCH
    grund = comfyui.geeignet() or (comfyui.nicht_eingerichtet() if comfyui.fehlt() else "")
    if grund:
        sag(grund)
        return EXIT_FALSCH
    ordner = neue_runde(wurzel)
    (ordner / "auftrag.md").write_text(text, encoding="utf-8", newline="\n")
    code = _fahren(wurzel, "zeichne", im_projekt(wurzel, ordner), None, sag)
    if code == EXIT_FALSCH and stand_lesen(ordner) is None:  # abgelehnt: kein leerer Ordner bleibt
        with contextlib.suppress(OSError):
            (ordner / "auftrag.md").unlink()
            ordner.rmdir()
    return code


def nimm(wurzel, was, sag=sag_):
    """Der Mensch hat gewählt: eine Nummer der letzten Runde, <Runde>/<Nummer>, ein eigenes Bild oder comfyui, das neueste
    von dort."""
    da_ = mit_entwuerfen(wurzel)
    if re.fullmatch(_NUMMER, was):
        try:
            ordner, eintrag = entwurf_finden(wurzel, *_nummer(was))
        except EntwurfFalsch as fehler:
            sag(str(fehler))
            return EXIT_FALSCH
        return _fahren(wurzel, "lies", im_projekt(wurzel, ordner), eintrag["nr"], sag)
    if was == "comfyui":
        bild = comfyui.neuestes_bild()
        if bild is None:
            sag("In ComfyUI ist noch kein Bild gezeichnet.")
            return EXIT_FALSCH
    else:
        bild = Path(wurzel) / Path(was).expanduser()
    try:
        daten = bild.read_bytes()
    except OSError:
        sag(f"{was} gibt es nicht. Nenne die Nummer eines Entwurfs, comfyui für das neueste Bild von dort oder ein PNG.")
        return EXIT_FALSCH
    if bildmass.masse(daten) is None or not daten.startswith(bildmass.PNG):
        sag(f"{was} ist kein PNG. Ein Bildschirmfoto davon ist eines.")
        return EXIT_FALSCH
    ordner = neue_runde(wurzel)
    (ordner / "1.png").write_bytes(daten)
    if da_:  # der Inhalt der Seite bleibt; das Bild zeigt, wie sie aussehen soll
        with contextlib.suppress(OSError):
            shutil.copyfile(da_[-1][0] / "auftrag.md", ordner / "auftrag.md")
    form = "handy" if bildmass.masse(daten) == FORMATE["handy"].groesse else "pc"  # so groß zeichnet es comfyui 1/2
    _stand_schreiben(ordner, {"titel": da_[-1][1]["titel"] if da_ else bild.stem, "grund": "", "offen": False, "entwuerfe": [
        {"nr": 1, "richtung": "eigenes Bild", "bild": "1.png", "s": 0, "format": form}]})
    sag(f"{bild} ist jetzt Entwurf 1 in {im_projekt(wurzel, ordner)}.")
    return _fahren(wurzel, "lies", im_projekt(wurzel, ordner), 1, sag)


def auftragsdatei(wurzel):
    """Wohin der Berater seinen Auftrag schreibt, als Pfad im Projekt."""
    return im_projekt(wurzel, strom.notizen(wurzel) / ORDNER / "auftrag.md")


def hilfe(wurzel, sag=sag_):
    """Was es gibt, was fehlt und wie es weitergeht, für Mensch und Berater."""
    grund, ruf = comfyui.geeignet(), f"{kitpfade.PYTHON} {VERB}"
    sag("Spezialist design: Ein eigenes Zeichenmodell malt Entwürfe einer Webseite, auf dieser Maschine, drei in "
        f"{_dauer(3)}, für den PC oder fürs Handy. Der Mensch wählt einen im Browser, und die Kaskade baut danach.")
    in_worten = ("schlägst du ihm zwei Richtungen in Worten vor, je mit Farben, Schrift und dem, was zuerst auffällt, als A "
                 "und B")
    if grund:
        sag(f"{grund} Hier {in_worten}.")
        return EXIT_OK
    if comfyui.fehlt():
        sag(f"{comfyui.nicht_eingerichtet()}\nFrag ihn: A, er richtet es ein; B, ohne Zeichnung, dann {in_worten}.")
        return EXIT_OK
    sag(f"Das Zeichenmodell ist da ({comfyui.heim()}).")
    da_ = mit_entwuerfen(wurzel)
    if da_:
        ordner, stand = da_[-1]
        gewaehlt_in, eintrag = gewaehlt(wurzel)
        wahl = "; noch keiner gewählt" if gewaehlt_in is None else "; daraus keiner gewählt" if gewaehlt_in != ordner else ""
        sag(f"Letzte Runde: {im_projekt(wurzel, ordner)}, „{stand['titel']}“, {_schirm(stand['entwuerfe'][0])}, "
            + ", ".join(f"{e['nr']}: {e['richtung']}" for e in stand["entwuerfe"]) + wahl)
        if gewaehlt_in is not None:  # Welle S136 (Kit-BL-838): „die 2“ meint sonst die 2 der letzten Runde
            nr = f"{gewaehlt_in.name}/{eintrag['nr']}"
            sag(f"Gewählt hat der Mensch Entwurf {eintrag['nr']} aus Runde {gewaehlt_in.name}, „{eintrag['richtung']}“, "
                f"{_schirm(eintrag)}, in Worten: {im_projekt(wurzel, gewaehlt_in)}/worte-{eintrag['nr']}.md. Unter "
                f"**Vorlage:** und hinter nimm heißt er {nr}.")
        wo = (gewaehlt_in or ordner) / "index.html"  # bei einem eigenen Bild gibt es keine Seite
        sag("Will er ihn nur noch einmal ansehen, wie er ist, zeichnest du nicht: xdg-open "
            + im_projekt(wurzel, wo if wo.is_file() else wo.with_name((eintrag or stand["entwuerfe"][0])["bild"])))
    sag("So geht es, Schritt für Schritt:\n"
        f"1. Schreib {auftragsdatei(wurzel)} in der Form unten: die Wünsche des Menschen in seinen Worten, den Inhalt mit "
        "den echten Texten der Seite. Fehlt ein Text, etwa der Satz zu einer Karte, bleibt er weg.\n"
        f"2. {ruf} design {auftragsdatei(wurzel)}, genau so, ohne nohup und ohne &: Der Befehl kommt gleich zurück, "
        "gezeichnet wird im Terminal des Beraters, und deine nächste Anfrage wartet so lange.\n"
        f"3. {_wahl(wurzel)} Hat er selbst eines gezeichnet: nimm comfyui, das neueste von dort, oder nimm <Bild.png>.\n"
        "4. Danach steht das Aussehen in Worten in einer Datei; die kommt als Abschnitt in den Auftrag der Kaskade.\n\n"
        f"{FORM}\n\n"
        f"Von Hand zeichnen, für den Menschen: {ruf} comfyui; echo \"Exit $?\"")
    return EXIT_OK


def hinweis(auftrag, code, dauer, wurzel):
    """Der Hinweis des Kits an den Berater nach dem Zeichnen oder Lesen (consultant.Fahrer)."""
    vorn = "[Hinweis des Kits] "
    if code == 130:
        return vorn + "Der Mensch hat den Spezialisten mit Strg+C angehalten (Kit-BL-801). Frag ihn, wie es weitergeht."
    if auftrag["was"] == "lies":
        datei, nr = worte_datei(auftrag), auftrag["nr"]
        if code == EXIT_OK:
            return (f"{vorn}Entwurf {nr} steht in Worten in {datei} (Kit-BL-801). Lies die Datei ganz. Wollte der Mensch "
                    "etwas anders als auf dem Bild, ändere es zuerst dort, in jeder Zeile, die davon handelt; sonst bleibt "
                    "sie, wie sie ist. Schreib dann den Auftrag der Kaskade wie sonst: In die Entscheide kommt, welchen "
                    "Entwurf der Mensch gewählt hat und was er dazu gesagt hat, in die Schnittstelle, welche Dateien sich "
                    f"ändern und welche Texte bleiben. Zuletzt häng das Aussehen an: cat {datei} >> <Auftrag>")
        return (f"{vorn}Entwurf {nr} ließ sich nicht in Worte fassen (Exit {code}, Kit-BL-801). Ruf denselben Befehl noch "
                "einmal auf; geht es wieder nicht, sag es dem Menschen.")
    stand = stand_lesen(Path(wurzel) / auftrag["ordner"])
    if code != EXIT_OK or not stand or not stand["entwuerfe"]:
        warum = f": {stand['grund']}" if stand and stand.get("grund") else ""
        return (f"{vorn}Es kam kein Entwurf zustande (Exit {code}, Kit-BL-801){warum}. Sag dem Menschen in einem Satz, woran "
                "es lag und was er tun kann.")
    liste = ", ".join(f"{e['nr']} ({e['richtung']})" for e in stand["entwuerfe"])
    wo = ("Sie sind in seinem Browser offen" if stand.get("offen") else
          f"Er öffnet sie im Browser: xdg-open {auftrag['ordner']}/index.html")
    return (f"{vorn}Die Entwürfe für „{stand['titel']}“ sind da, nach {_minuten(dauer)} (Kit-BL-801): {liste}. {wo}. Frag "
            "den Menschen jetzt, welche Nummer ihm gefällt, oder was anders werden soll; die Nummern stehen auch im "
            "Browser, also nimm nicht A, B, C. Beschreib die Bilder nicht, du siehst sie nicht. Es geht nur um das "
            "Aussehen; verschriebene Wörter im Bild sind Fehler des Zeichners. " + _wahl(wurzel))


def erinnern(auftrag, code, uhrzeit):
    """Die Erinnerung daran, die jede weitere Anfrage bis zur nächsten Eingabe des Menschen trägt (Kit-BL-501)."""
    vorn = f"[Hinweis des Kits] Zur Erinnerung (Kit-BL-801): Der Spezialist ist seit {uhrzeit} fertig, es läuft nichts mehr. "
    if code != EXIT_OK:
        return vorn + f"Er endete mit Exit {code}; frag den Menschen, wie es weitergeht."
    if auftrag["was"] == "lies":
        return vorn + f"Entwurf {auftrag['nr']} steht in Worten in {worte_datei(auftrag)}."
    return vorn + f"Die Entwürfe liegen unter {auftrag['ordner']}; der Mensch wählt."


# --- Von Hand ---------------------------------------------------------------------------------------------------------

BEISPIEL = {
    "canvas_settings": {
        "aspect_ratio": "2:3, 1664 x 2496 px", "ambient_lighting": "flat, even light without shadows",
        "image_style": "a complete one-page website as one tall flat user interface design; warm paper background, large "
                       "serif headlines, thin lines, simple line drawings"},
    "layers": [
        {"description": "The page fills the whole canvas with a warm paper color", "coordinates":
            "cx: 0.500, cy: 0.500, w: 1.000, h: 1.000", "hierarchy_and_relation": "background of everything",
            "color_specs": ["#F6F1E7"]},
        {"description": "Navigation bar: on the left 'Radwerkstatt Speiche' in bold, on the right 'Leistungen', 'Preise', "
            "'Kontakt' in regular weight, 24 px", "coordinates": "cx: 0.500, cy: 0.025, w: 0.900, h: 0.030",
            "hierarchy_and_relation": "at the top, on the background", "color_specs": ["#2B2A26"]},
        {"description": "Opening: the headline 'Dein Rad fährt morgen wieder' in a serif typeface, 110 px, two lines; below "
            "it a green button 'Preise ansehen' with rounded corners; on the right a large line drawing of a bicycle wheel",
            "coordinates": "cx: 0.500, cy: 0.190, w: 0.900, h: 0.260", "hierarchy_and_relation":
            "below the navigation bar, text left, drawing right", "color_specs": ["#2B2A26", "#2F6B4F", "#FFFFFF"]},
        {"description": "Three cards side by side with a small line drawing each: 'Inspektion', 'Laufräder', 'Umbau' as bold "
            "titles, 36 px", "coordinates": "cx: 0.500, cy: 0.480, w: 0.900, h: 0.200", "hierarchy_and_relation":
            "a row of three equal cards below the opening", "color_specs": ["#FFFFFF", "#2B2A26", "#2F6B4F"]},
        {"description": "Price list with thin lines between the rows: 'Inspektion 49 €', 'Reifen wechseln 12 €', 'Laufrad "
            "zentrieren 18 €'", "coordinates": "cx: 0.500, cy: 0.720, w: 0.900, h: 0.180", "hierarchy_and_relation":
            "below the cards, prices aligned right", "color_specs": ["#2B2A26", "#D8CFBC"]},
        {"description": "Dark green footer with 'Beispielweg 4, 12345 Musterstadt' and 'Impressum'", "coordinates":
            "cx: 0.500, cy: 0.940, w: 1.000, h: 0.120", "hierarchy_and_relation": "at the bottom, full width",
            "color_specs": ["#2F6B4F", "#FFFFFF"]},
    ]}


def auftrag_holen(wurzel, nr=None, runde=None):
    """(Der Auftrag fürs Zeichenmodell, woher er kommt, wie groß sein Bild ist): der des Entwurfs nr aus dieser Runde, sonst
    aus der letzten des Projekts, ohne Nummer der des gewählten, sonst des ersten; gibt es keinen, das Beispiel. None, wenn
    es nr nicht gibt."""
    for ordner in reversed([r for r in runden(wurzel) if runde in (None, int(r.name))]):
        da = sorted(int(p.stem) for p in ordner.glob("*.json") if p.stem.isdigit())
        if not da:
            continue
        gewaehlt = [n for n in da if (ordner / f"worte-{n}.md").is_file()]
        welcher = nr if nr is not None else (gewaehlt or da)[0]
        if welcher not in da:
            return None
        form = next((e.get("format", "pc") for e in (stand_lesen(ordner) or {"entwuerfe": []})["entwuerfe"]
                     if e["nr"] == welcher), "pc")
        return ((ordner / f"{welcher}.json").read_text(encoding="utf-8"),
                f"Entwurf {welcher} aus {im_projekt(wurzel, ordner)}", FORMATE[form].groesse)
    if nr is not None:
        return None
    return json.dumps(BEISPIEL, ensure_ascii=False, indent=1), "einem Beispiel", FORMATE["pc"].groesse


def von_hand(wurzel, nr=None, sag=sag_, runde=None):
    """Der Mensch zeichnet selbst: ComfyUI im Browser, mit dem Auftrag dieses Entwurfs im Feld."""
    auftrag = auftrag_holen(wurzel, nr, runde)
    if auftrag is None:
        sag(f"Entwurf {nr} gibt es in {f'Runde {runde}' if runde else 'der letzten Runde'} nicht.")
        return EXIT_FALSCH
    text, woher, groesse = auftrag
    return comfyui.starten(text, woher, sag, groesse)


def main(werte, wurzel, ja=False):
    """werkbank.py spezialist …"""
    was, rest = (werte[0], werte[1:]) if werte else ("", [])
    if not was:
        return hilfe(wurzel)
    if was == "einrichten" and not rest:
        return comfyui.einrichten(ja)
    if was == "design" and len(rest) == 1:
        return design(wurzel, rest[0])
    if was == "nimm" and len(rest) == 1:
        return nimm(wurzel, rest[0])
    if was == "comfyui" and (not rest or len(rest) == 1 and re.fullmatch(_NUMMER, rest[0])):
        nr, runde = _nummer(rest[0]) if rest else (None, None)
        return von_hand(wurzel, nr, runde=runde)
    if was == "zeichne" and len(rest) == 1:  # die zwei ruft nur der Vermittler (aufruf)
        return zeichne(wurzel, rest[0])
    if was == "lies" and len(rest) == 2 and rest[1].isdigit():
        return lies(wurzel, rest[0], int(rest[1]))
    so = {"design": "design <Datei>", "nimm": "nimm <Nummer>, nimm <Runde>/<Nummer>, nimm <Bild.png> oder nimm comfyui",
          "comfyui": "comfyui, comfyui <Nummer> oder comfyui <Runde>/<Nummer>", "einrichten": "einrichten"}.get(was)
    print(f"So nicht: spezialist {' '.join(werte)}. " + (f"So geht es: {so}. " if so else "")
          + "Ohne Angabe zeigt es, was geht.")
    return EXIT_AUFRUF
