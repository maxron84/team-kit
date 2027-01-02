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
    werkbank.py spezialist design <Datei>     der Berater lässt drei Entwürfe zeichnen; die Datei sagt, wovon (FORM)
    werkbank.py spezialist nimm <Nummer>      der Mensch hat gewählt: Das Kit fasst diesen Entwurf in Worte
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

## Inhalt
Leiste oben: links „<Name>“, rechts die Verweise „<…>“, „<…>“
Anfang: große Überschrift „<…>“, darunter „<…>“, Knopf „<…>“
Abschnitt „<Überschrift>“, drei Karten, je Titel und Satz:
- „<Titel>“: „<Satz>“
Ganz unten: „<…>“, „<…>“"""
INHALT_ZEICHEN, TEXTE_MIN = 7000, 4
# Ein Feld reicht bis zum nächsten: Im Feld standen die Wünsche als Liste unter der Zeile, und keiner kam an (Kit-BL-818)
_FELD = re.compile(r"^\*\*(Seite|Wünsche):\*\*(.*?)(?=^\*\*(?:Seite|Wünsche):\*\*|^#{1,6}[ \t]|\Z)", re.M | re.S)
_ZITAT = re.compile(r"„([^“„]+)“")


class EntwurfFalsch(Exception):
    """Der Auftrag oder die Nummer passt nicht; der Text sagt, was fehlt."""


def auftrag_aus(text):
    """Der Auftrag für Entwürfe als dict: titel, seite, wuensche, inhalt und texte (was in „…“ steht)."""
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
    if mangel:
        raise EntwurfFalsch("Der Auftrag für die Entwürfe ist noch nicht in Form: " + "; ".join(mangel) + ".")
    return {"titel": titel.group(1).strip(), "seite": felder["Seite"], "wuensche": felder.get("Wünsche", ""),
            "inhalt": inhalt.strip(), "texte": texte}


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
)
# „Weiß ich nicht“ und „Die Farben suchst du aus“ nennen keine
FARBE = re.compile(r"\b(?:dunk|hell|schwarz|grau|rot|blau|grün|gelb|gold|silber|orange|braun|beige|rosa|pink|lila|violett|"
                   r"türkis|petrol|creme|pastell|bunt)|(?<!\bich )\bweiß(?!t\b|\s+(?:ich|nicht|noch|es|er|der|man)\b)|"
                   r"(?:blau|grün|gelb|grau|braun|gold|\wfarben|farbig)\b|#[0-9a-f]{3,6}\b", re.IGNORECASE)
AUFTRAG_TOKEN, VERSUCHE, EBENEN_MIN, EBENEN_MAX, TEXTE_DA = 7000, 3, 8, 40, 0.6
UNTEN, RAND = 0.99, 0.02  # so weit nach unten und an den Rand reicht die Seite im Bild
DECKT, ENTHAELT, STREIFEN, DECKEN_HOECHSTENS = 0.2, 0.85, 0.015, 1  # wann zwei Ebenen übereinander liegen
ZEICHENAUFTRAG = """You are a senior visual designer. You write the order for an image model that draws user interface designs. Return only one JSON object with exactly these two keys:

"canvas_settings": an object with exactly "aspect_ratio", "ambient_lighting" and "image_style".
"layers": a list of what is visible, from the background to the topmost element. Every layer has exactly these four keys:
- "description": what is visible, concretely: the exact texts in single quotes, typeface style, weight and size in pixels, spacing, border, corner radius and fill.
- "coordinates": one string, exactly in this form: "cx: 0.500, cy: 0.120, w: 0.900, h: 0.160". It is the center and the size as a share of the canvas.
- "hierarchy_and_relation": only alignment, containment and stacking; no texts.
- "color_specs": a list of the hex colors that are really used.

Write it like the specification of an experienced designer, with 15 to 30 layers: the ground, the navigation bar, the opening with one large simple drawing that belongs to exactly this page, each section heading, and every single card, step or row. A card is one layer with everything in it, like this one; its texts and its drawing never get layers of their own:
{{"description": "Card 2 of 4, white fill, 1 px border, corner radius 12 px; on top a small line drawing that fits its topic, 72 px; below it the title '<title>', bold, 30 px; below it the text '<text>', regular, 20 px", "coordinates": "cx: 0.380, cy: 0.420, w: 0.210, h: 0.120", "hierarchy_and_relation": "second of four equal cards in a row below the section heading", "color_specs": ["#FFFFFF", "#D9D2C3", "#1C1A17"]}}
Cards and steps stand side by side in a grid, and the content fills the width of the page. Where the page names only a title for a card or a step, its layer ends with the title and is lower: never add a subtitle, a slogan or a copyright line of your own, and no empty bar at the end of the page.

Plan the heights before you write: the sections follow each other from top to bottom in the order of the page and fill the canvas exactly once, and the last one ends at 0.99. No layer leaves the canvas on any side. Two layers overlap only where one contains the other; a button never lies on a drawing or on a text.

The design: a complete one-page website, seen from top to bottom on a desktop screen, as one tall flat user interface design. Aspect ratio "2:3, 1664 x 2496 px". The page fills the whole canvas: no browser frame, no device, no perspective, no margin around it. No photographs, no people: only typography, flat color areas, lines and simple drawings.

The page, in German: {seite}
What the client wishes, in German; it goes first, also before the direction: {wuensche}
The direction of this draft: {richtung}
Its colors: {farben}

The language of the page is German: copy every text in „…“ below into the descriptions in German, letter by letter, never translated. Each of them appears exactly once, and there is no other text on the page:

{inhalt}"""
EBENE = {"description", "coordinates", "hierarchy_and_relation", "color_specs"}
_ORT = re.compile(r"cx: [\d.]+, cy: [\d.]+, w: [\d.]+, h: [\d.]+")


def zeichenauftrag_aus(antwort, texte):
    """Der Auftrag für das Zeichenmodell aus der Antwort des Hausmodells; ValueError mit dem Grund, wenn sie nicht in
    Form ist oder zu viele Texte fehlen. Ein Name und sein Preis dürfen getrennt dastehen."""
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
    alles = "\n".join(e["description"] for e in ebenen)
    steht = sum(t in alles or all(w in alles for w in t.split()) for t in texte)
    if steht < TEXTE_DA * len(texte):
        raise ValueError(f"nur {steht} von {len(texte)} Texten")
    return {"canvas_settings": daten["canvas_settings"], "layers": zurechtgerueckt(ohne_erfundenes(ebenen, texte))}


_IM_BILD = r"(?<!\w)'([^']{2,}?)'(?!\w)"  # was in der Beschreibung einer Ebene zitiert ist: Texte, auch Schriftnamen
_ZEILE = r"(?:text|subtext|subtitle|caption|tagline|slogan|copyright)\b\s*:?\s*'([^']{2,}?)'(?!\w)"
_WORT = r"[^\W\d_]{3,}|\d{2,}"


def ohne_erfundenes(ebenen, texte):
    """Die Ebenen ohne die Zeilen, in denen ein Wort oder eine Zahl steht, die der Auftrag nicht kennt: In der Probe
    bekam jede Karte ohne Text einen Untertitel dazu, und die Fußzeile ein Jahr. Aus einer Beschreibung fällt der Teil
    mit der erfundenen Zeile samt ihrer Schrift; eine Ebene, die nur daraus besteht, fällt ganz weg."""
    bekannt = {w.casefold() for t in texte for w in re.findall(_WORT, t)}
    raus = []
    for ebene in ebenen:
        text = ebene["description"]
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


def zeichenfrage(a, nr):
    """Was das Hausmodell für Entwurf nr gefragt wird. Nennt der Mensch Farben, oder hell oder dunkel, gilt das für alle
    drei Entwürfe, und die Richtung bestimmt nur den Charakter."""
    _, richtung, sonst = RICHTUNGEN[nr - 1]
    farben = ("only as the client wishes, for the ground and for every section; a page that should be dark is dark from top "
              "to bottom, one that should be light is light" if FARBE.search(a["wuensche"]) else sonst)
    return ZEICHENAUFTRAG.format(seite=a["seite"], wuensche=a["wuensche"] or "none", inhalt=a["inhalt"], richtung=richtung,
                                 farben=farben)


def _auftraege(a, ordner, sag):
    """Die Aufträge für das Zeichenmodell, alle drei zugleich, als {Nummer: Text}; was nicht gelingt, fehlt. Liegen in
    einem zu viele Ebenen übereinander, schreibt das Hausmodell ihn noch einmal neu, und der bessere gilt."""
    def einer(nr):
        text = zeichenfrage(a, nr)
        bester = None
        for versuch in range(1, VERSUCHE + 1):
            try:
                antwort = openrouter.auftrag(lmsteuerung.VORGABE_URL, MODELL_TURBO, text, max_tokens=AUFTRAG_TOKEN,
                                             denkstufe="none")
                fertig = zeichenauftrag_aus(antwort.text, a["texte"])
            except (ValueError, lmrest.AntwortUnbrauchbar) as fehler:
                sag(f"Der Auftrag für Entwurf {nr} war nicht in Form ({fehler}).")
                continue
            zahl = ueberdeckt(fertig["layers"])
            if bester is None or zahl < bester[0]:
                bester = zahl, json.dumps(fertig, ensure_ascii=False, indent=1)
            if zahl <= DECKEN_HOECHSTENS or versuch > 1:
                break
        if bester is None:
            return nr, None
        (ordner / f"{nr}.json").write_text(bester[1] + "\n", encoding="utf-8", newline="\n")
        return nr, bester[1]
    with ThreadPoolExecutor(len(RICHTUNGEN)) as topf:
        return {nr: text for nr, text in topf.map(einer, range(1, len(RICHTUNGEN) + 1)) if text}


def _bilder(auftraege, ordner, sag):
    """Zeichnet die Aufträge nacheinander. Liefert ([je Entwurf nr, richtung, bild, s], Grund des letzten Fehlers)."""
    fertig, grund = [], ""
    runde = int(ordner.name) if ordner.name.isdigit() else 1
    try:
        with strom.messen(), comfyui.Zeichner(ordner / "comfyui.log") as zeichner:
            for nr, text in sorted(auftraege.items()):
                richtung, anfang = RICHTUNGEN[nr - 1][0], time.monotonic()
                sag(f"Entwurf {nr} von {len(RICHTUNGEN)}, {richtung}: zeichnet, rund eine halbe Minute")
                try:
                    zeichner.bild(text, 100 * runde + nr, ordner / f"{nr}.png", f"Entwurf {nr}")
                except comfyui.ZeichnenFalsch as fehler:
                    grund = str(fehler)
                    sag(f"Entwurf {nr} kam nicht zustande: {grund}")
                    if not zeichner.lebt():
                        break
                    continue
                fertig.append({"nr": nr, "richtung": richtung, "bild": f"{nr}.png",
                               "s": round(time.monotonic() - anfang)})
    except comfyui.ZeichnenFalsch as fehler:
        grund = str(fehler)
    return fertig, grund


def zeichne(wurzel, ordner, sag=sag_):
    """Zeichnet zum Auftrag in ordner drei Entwürfe und legt die Seite zum Wählen an (index.html, stand.json). Liefert
    den Exit: EXIT_OK, sobald einer da ist."""
    ordner, start = Path(ordner), time.monotonic()
    ordner = ordner if ordner.is_absolute() else Path(wurzel) / ordner
    try:
        a = auftrag_aus((ordner / "auftrag.md").read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, EntwurfFalsch) as fehler:
        sag(str(fehler))
        return EXIT_FALSCH
    if comfyui.fehlt():
        sag(comfyui.nicht_eingerichtet())
        return EXIT_FALSCH
    fertig, grund = [], ""
    try:
        with openrouter.sitzung(lmsteuerung.VORGABE_URL) as sitzung:
            sag(f"Entwürfe für „{a['titel']}“: Zuerst schreibt das Hausmodell drei ausführliche Aufträge.")
            sitzung.modell(MODELL_TURBO)
            auftraege = _auftraege(a, ordner, sag)
            if hasattr(sitzung, "leeren"):
                sitzung.leeren()
            grund = comfyui.zu_wenig_frei() if auftraege else ""
            if auftraege and not grund:
                fertig, grund = _bilder(auftraege, ordner, sag)
    except lmsteuerung.LmStudioFehler as fehler:
        sag(f"LM Studio: {fehler}")
        return EXIT_LM
    except lmrest.LmRestFehler as fehler:
        sag(str(fehler))
        return EXIT_LM
    dauer, stand = time.monotonic() - start, {"titel": a["titel"], "entwuerfe": fertig, "grund": grund, "offen": False}
    if fertig:
        (ordner / "index.html").write_text(seite_zum_waehlen(a["titel"], fertig), encoding="utf-8", newline="\n")
        stand["offen"] = flutterapp.oeffnen((ordner / "index.html").resolve().as_uri())
    _stand_schreiben(ordner, stand)
    protokoll.anhaengen(strom.notizen(wurzel), art="spezialist", quelle=f"{im_projekt(wurzel, ordner)}#entwuerfe",
                        modell=None, ergebnis="ok" if fertig else "fehler", grund=None if fertig else grund or None,
                        exit=EXIT_OK if fertig else EXIT_NICHTS, sekunden=round(dauer, 1))
    if not fertig:
        sag(f"Kein Entwurf: {grund or 'das Hausmodell schrieb keinen brauchbaren Auftrag'}")
        return EXIT_NICHTS
    sag(f"{len(fertig)} Entwürfe in {_minuten(dauer)}, "
        + ("offen im Browser" if stand["offen"] else "im Browser öffnen") + f": {ordner / 'index.html'}")
    return EXIT_OK


def _minuten(sekunden):
    return f"{sekunden / 60:.1f} Minuten".replace(".", ",")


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
img {{ display: block; width: 100%; height: auto; border: 1px solid color-mix(in srgb, var(--text) 25%, transparent); }}
</style>
</head>
<body>
<h1>Entwürfe: {titel}</h1>
<p>Sag dem Berater die Nummer, die dir gefällt, oder was anders werden soll. Ein Klick auf ein Bild zeigt es groß.</p>
<p>Es geht nur um das Aussehen. Verschriebene Wörter sind Fehler des Zeichners; deine Texte bleiben, wie sie sind.</p>
<div class="reihe">
{bilder}
</div>
</body>
</html>
"""


def seite_zum_waehlen(titel, entwuerfe):
    bilder = "\n".join(
        f'<figure><figcaption>{e["nr"]}: {html.escape(e["richtung"])}</figcaption><a href="{e["bild"]}">'
        f'<img src="{e["bild"]}" width="{comfyui.BREITE}" height="{comfyui.HOEHE}" '
        f'alt="Entwurf {e["nr"]}, {html.escape(e["richtung"])}"></a></figure>' for e in entwuerfe)
    return SEITE.format(titel=html.escape(titel), bilder=bilder)


# --- Den gewählten in Worte fassen ------------------------------------------------------------------------------------

LESEN = """Das Bild ist der Entwurf einer Website{was}. Ein anderer baut sie danach mit HTML und CSS; er sieht das Bild nicht und kann dich nicht fragen.{inhalt}

Beschreib das Aussehen auf dem Bild so genau, dass er es nachbauen kann:
- der Gedanke dahinter in einem Satz: was der Mensch zuerst sieht
- Farben als Hex-Werte: Grund, Flächen, Schrift, Linien, ein oder zwei Akzente, und wo jede steht
- Schrift: nur Schriften, die jedes Gerät hat (etwa system-ui, Georgia, ui-monospace), mit Größe und Stärke für Überschriften, Text und Kleines
- je Abschnitt von oben nach unten: Aufbau am PC (1280 Pixel breit) und am Handy (360 Pixel breit; Karten und Spalten stehen dort untereinander), Abstände, Ausrichtung, was eine Karte ist und was nicht
- Formen, Linien, Schatten und kleine Zeichnungen: was, wo, wie groß, aus welchen einfachen Formen

Lies Farben, Größen und Abstände vom Bild ab. Was sich mit HTML, CSS und SVG nicht bauen lässt, ersetzt du durch etwas Ähnliches. Schreib keine Texte der Seite ab; nenne einen Abschnitt bei seinem Namen, ohne Anführungszeichen. Nur kurze Listen mit „- “, keine Überschriften mit #. Höchstens 600 Wörter. Antworte nur mit der Beschreibung."""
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
    with contextlib.suppress(OSError, UnicodeDecodeError, EntwurfFalsch):
        a = auftrag_aus((ordner / "auftrag.md").read_text(encoding="utf-8"))
        was = f": {a['seite']}"
        inhalt = (" Ihr Inhalt steht fest. Wörter im Bild, die davon abweichen, sind Fehler des Zeichners; eine Zeile, "
                  "die hier nicht steht, beschreibst du nicht, auch nicht ihre Schrift:\n\n"
                  f"{a['inhalt']}")
    text, grund = LESEN.format(was=was, inhalt=inhalt), ""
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
    zeichnen, und der gewählte Entwurf wäre weg gewesen."""
    return (f"Nennt er eine Nummer, rufst du {kitpfade.PYTHON} {VERB} nimm <Nummer> auf, auch wenn er etwas daran anders "
            "will („die 2, aber in Grün“): Das änderst du danach in Worten. Gefällt ihm keiner, schreibst du seine Wünsche "
            f"in {auftragsdatei(wurzel)} dazu und lässt noch einmal zeichnen.")


def angenommen(auftrag, wurzel):
    """Die Ausgabe an den Berater, sobald sein Vermittler den Spezialisten startet (consultant.Fahrer)."""
    wartet = ("Deine nächste Anfrage wartet so lange; dann trägt sie einen Hinweis des Kits. Ruf bis dahin nichts weiter "
              "auf (Kit-BL-801). ")
    if auftrag["was"] == "lies":
        return (f"Das Hausmodell sieht sich Entwurf {auftrag['nr']} jetzt an, rund eine Minute, im Terminal des Beraters. "
                f"{wartet}Danach steht das Aussehen in Worten in {worte_datei(auftrag)}.")
    return (f"Das Zeichenmodell malt jetzt drei Entwürfe, rund drei Minuten, im Terminal des Beraters. {wartet}Danach "
            f"wählt der Mensch. {_wahl(wurzel)}")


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
        auftrag_aus(text)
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
    """Der Mensch hat gewählt: eine Nummer der letzten Runde, ein eigenes Bild oder comfyui, das neueste von dort."""
    da_ = mit_entwuerfen(wurzel)
    if re.fullmatch(r"\d+", was):
        if not da_:
            sag(f"Es gibt noch keine Entwürfe. Zuerst zeichnen: {kitpfade.PYTHON} {VERB} design {auftragsdatei(wurzel)}")
            return EXIT_FALSCH
        ordner, stand = da_[-1]
        nummern = [e["nr"] for e in stand["entwuerfe"]]
        if int(was) not in nummern:
            sag(f"In {im_projekt(wurzel, ordner)} gibt es Entwurf {' und '.join(str(n) for n in nummern)}, nicht {was}.")
            return EXIT_FALSCH
        return _fahren(wurzel, "lies", im_projekt(wurzel, ordner), int(was), sag)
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
    _stand_schreiben(ordner, {"titel": da_[-1][1]["titel"] if da_ else bild.stem, "grund": "", "offen": False,
                              "entwuerfe": [{"nr": 1, "richtung": "eigenes Bild", "bild": "1.png", "s": 0}]})
    sag(f"{bild} ist jetzt Entwurf 1 in {im_projekt(wurzel, ordner)}.")
    return _fahren(wurzel, "lies", im_projekt(wurzel, ordner), 1, sag)


def auftragsdatei(wurzel):
    """Wohin der Berater seinen Auftrag schreibt, als Pfad im Projekt."""
    return im_projekt(wurzel, strom.notizen(wurzel) / ORDNER / "auftrag.md")


def hilfe(wurzel, sag=sag_):
    """Was es gibt, was fehlt und wie es weitergeht, für Mensch und Berater."""
    grund, ruf = comfyui.geeignet(), f"{kitpfade.PYTHON} {VERB}"
    sag("Spezialist design: Ein eigenes Zeichenmodell malt drei Entwürfe einer Webseite, auf dieser Maschine, in rund drei "
        "Minuten. Der Mensch wählt einen im Browser, und die Kaskade baut danach.")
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
        worte = sorted(p.name for p in ordner.glob("worte-*.md"))
        sag(f"Letzte Runde: {im_projekt(wurzel, ordner)}, „{stand['titel']}“, "
            + ", ".join(f"{e['nr']}: {e['richtung']}" for e in stand["entwuerfe"])
            + (f"; gewählt und in Worten: {', '.join(worte)}" if worte else "; noch keiner gewählt"))
    sag("So geht es, Schritt für Schritt:\n"
        f"1. Schreib {auftragsdatei(wurzel)} in der Form unten: die Wünsche des Menschen in seinen Worten, den Inhalt mit "
        "den echten Texten der Seite. Fehlt ein Text, etwa der Satz zu einer Karte, bleibt er weg.\n"
        f"2. {ruf} design {auftragsdatei(wurzel)}, genau so, ohne nohup und ohne &: Der Befehl kommt gleich zurück, "
        "gezeichnet wird im Terminal des Beraters, und deine nächste Anfrage wartet so lange.\n"
        f"3. Der Mensch nennt eine Nummer: {ruf} nimm <Nummer>, auch wenn er etwas daran anders will; das änderst du "
        "danach in Worten. Gefällt ihm keiner, schreibst du seine Wünsche dazu und lässt noch einmal zeichnen. Hat er "
        "selbst eines gezeichnet: nimm comfyui, das neueste von dort, oder nimm <Bild.png>.\n"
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


def auftrag_holen(wurzel, nr=None):
    """(Der Auftrag fürs Zeichenmodell, woher er kommt): der des Entwurfs nr aus der letzten Runde des Projekts, ohne
    Nummer der des gewählten, sonst des ersten; gibt es keinen, das Beispiel. None, wenn es nr nicht gibt."""
    for ordner in reversed(runden(wurzel)):
        da = sorted(int(p.stem) for p in ordner.glob("*.json") if p.stem.isdigit())
        if not da:
            continue
        gewaehlt = [n for n in da if (ordner / f"worte-{n}.md").is_file()]
        welcher = nr if nr is not None else (gewaehlt or da)[0]
        if welcher not in da:
            return None
        return ((ordner / f"{welcher}.json").read_text(encoding="utf-8"),
                f"Entwurf {welcher} aus {im_projekt(wurzel, ordner)}")
    return (json.dumps(BEISPIEL, ensure_ascii=False, indent=1), "einem Beispiel") if nr is None else None


def von_hand(wurzel, nr=None, sag=sag_):
    """Der Mensch zeichnet selbst: ComfyUI im Browser, mit dem Auftrag dieses Entwurfs im Feld."""
    auftrag = auftrag_holen(wurzel, nr)
    if auftrag is None:
        sag(f"Entwurf {nr} gibt es in der letzten Runde nicht.")
        return EXIT_FALSCH
    return comfyui.starten(*auftrag, sag)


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
    if was == "comfyui" and (not rest or len(rest) == 1 and rest[0].isdigit()):
        return von_hand(wurzel, int(rest[0]) if rest else None)
    if was == "zeichne" and len(rest) == 1:  # die zwei ruft nur der Vermittler (aufruf)
        return zeichne(wurzel, rest[0])
    if was == "lies" and len(rest) == 2 and rest[1].isdigit():
        return lies(wurzel, rest[0], int(rest[1]))
    print(f"So nicht: spezialist {' '.join(werte)}. Ohne Angabe zeigt es, was geht.")
    return EXIT_AUFRUF
