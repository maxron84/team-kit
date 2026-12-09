"""Wissen je Sprache (Skizze H, Welle S9a, Kit-BL-397): kurze Karten, die Berater und Planer gezielt nachschlagen.

Der Owner, wörtlich: „Mindestens eine gute bis sehr gute Programmierqualität gewährleisten können.“ Die Werkbank gibt
einem kleinen Modell eng geschnittene Aufgaben; wie es den Code schreibt — Gerüst, Fehler, Tests, Fallen —, hing
bisher am Modell. Die Karten legen fest, wie in diesem Projekt in einer Sprache programmiert wird, mit geprüften
Beispielen, und die Werkbank gibt sie jedem Modell mit, lokal wie über OpenRouter.

Ablage: je Sprache ein Ordner wissen/<sprache>/ neben diesem Modul — im Kit geteilt/werkbank/wissen/, in einem Projekt
team/werkbank/wissen/ (install --lokal legt ihn, das Update hält ihn aktuell). Darin INDEX, eine Tabelle
| Thema | Stichworte | Datei | mit je Karte einer Zeile, und die Karten: je ein Thema, höchstens GRENZE_KARTE_TOKEN,
die erste Zeile # <Thema>, dann die Abschnitte aus TEILE — die Regel, ein Beispiel, was man nicht tut. Jedes
Codebeispiel nennt seine Sprache im Zaun (bash oder python) und besteht deren Syntaxprüfung; das prüft
tests/test_kit_s9a_wissen.py für jede Karte.

Wer nachschlägt:
- der Berater mit werkbank.py wissen [<sprache> [<thema>]] (main): erst der Index, dann eine Karte, nie der ganze
  Ordner — so sagt es sein Briefing;
- plan in der Anfrage nach der Vorlage (auswahl, abschnitt): höchstens HOECHSTENS Karten, deren Stichworte in der Stufe
  (doppelt gezählt) und im Auftrag (einfach) stehen, zusammen höchstens GRENZE_ANFRAGE_TOKEN.
"""
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import bauauftrag
import wege

ORDNER = Path(__file__).resolve().parent / "wissen"
INDEX = "index.md"
TEILE = ("Regel", "Beispiel", "Nicht so")
HOECHSTENS = 3
GRENZE_KARTE_TOKEN = 1500
GRENZE_ANFRAGE_TOKEN = 4500
_ZEILE = re.compile(r"^\|(.*)\|$")
_CODE = re.compile(r"^(`{3,})[ \t]*([A-Za-z]*)[^\n]*\n(.*?)^\1[ \t]*$", re.M | re.S)


@dataclass(frozen=True)
class Karte:
    """Eine Zeile des Index: das Thema, seine Stichworte und die Datei der Karte (ohne Ordner)."""
    thema: str
    stichworte: tuple
    datei: str


class WissenFalsch(Exception):
    """Der Index einer Sprache passt nicht (Exit 3); der Text nennt Datei, Zeile und Grund."""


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
    """Der Text einer Karte, Zeilenenden LF."""
    return (Path(ORDNER) / sprache / karte.datei).read_text(encoding="utf-8").replace("\r\n", "\n")


def trifft(stichwort, text):
    """True, wenn das Stichwort in text am Anfang eines Worts steht (davor kein Buchstabe, keine Ziffer und kein _),
    groß oder klein geschrieben: Version trifft Debian-Version, apt trifft Adapter nicht."""
    return re.search(r"(?<!\w)" + re.escape(stichwort), text, re.I) is not None


def punkte(karte, auftrag, stufe):
    """Die Punkte einer Karte: je Stichwort, das in der Stufe steht, zwei, je Stichwort im Auftrag einen."""
    return sum(2 * trifft(w, stufe) + trifft(w, auftrag) for w in karte.stichworte)


def auswahl(sprache, auftrag, stufe, grenze=None, pflicht=()):
    """Die Karten für eine Anfrage, je (Karte, Text): zuerst die Karten aus pflicht (Dateien, in dieser Folge, gleich
    welche Punkte; Welle S10a: der Testschreiber bekommt immer die Karte zu den Tests), dann die übrigen nach Punkten
    (punkte), bei Gleichstand in der Folge des Index; nur Karten mit Punkten, zusammen höchstens HOECHSTENS. Eine
    Karte, mit der der Abschnitt (abschnitt) über grenze (Vorgabe GRENZE_ANFRAGE_TOKEN) käme, fällt aus, und die
    nächste wird versucht. Ohne Karten der Sprache keine; WissenFalsch aus index."""
    grenze = GRENZE_ANFRAGE_TOKEN if grenze is None else grenze
    karten = index(sprache)
    vorne = [k for datei in pflicht for k in karten if k.datei == datei]
    rang = sorted(((punkte(k, auftrag, stufe), i, k) for i, k in enumerate(karten) if k not in vorne),
                  key=lambda t: (-t[0], t[1]))
    gewaehlt = []
    for karte in vorne + [k for wert, _, k in rang if wert > 0]:
        if len(gewaehlt) >= HOECHSTENS:
            break
        kandidat = gewaehlt + [(karte, lesen(sprache, karte))]
        if bauauftrag.schaetze(abschnitt(kandidat, sprache)) <= grenze:
            gewaehlt = kandidat
    return gewaehlt


def abschnitt(karten, sprache):
    """Der Abschnitt der Anfrage: leer ohne Karte; sonst eine Leerzeile, === WISSEN ===, ein Satz, wofür die Karten
    gelten, und je Karte die Zeile --- wissen/<sprache>/<datei> --- mit ihrem Text."""
    if not karten:
        return ""
    name = getattr(wege.sprache(sprache), "projekt", sprache)
    teile = [f"\n=== WISSEN ===\nSo programmiert dieses Projekt in {name}: die Karten unten, gewählt nach den "
             "Stichworten dieser Stufe und des Auftrags. Halte dich an sie, wo sie deine Stufe betreffen; die Regeln "
             "oben und die Schnittstelle im Auftrag gehen vor.\n"]
    teile += [f"\n--- wissen/{sprache}/{k.datei} ---\n{text.rstrip()}\n" for k, text in karten]
    return "".join(teile)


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
    return f"python3 {rel} wissen"


def main(werte, wurzel=None):
    """Das Verb wissen (Welle S9a), ohne Modell: ohne Wert die Sprachen mit der Zahl ihrer Karten, mit einer Sprache
    ihr Index, mit Sprache und Thema die Karte, je unverändert auf stdout; Exit 0. Exit 2: mehr als zwei Werte, eine
    Sprache ohne Karten oder ein Thema ohne Karte — die Meldung auf stderr nennt, was es gibt, bei einem Thema auch
    die Karten, in deren Stichworten es steht. Exit 3: ein Index passt nicht (WissenFalsch)."""
    ruf = _aufruf(wurzel)
    if len(werte) > 2:
        print(f"werkbank: wissen: Aufruf: {ruf} [<sprache> [<thema>]]", file=sys.stderr)
        return 2
    try:
        da = sprachen()
        if not werte:
            zeilen = ["Wissen je Sprache, ohne Modell — so programmiert das Projekt in der Sprache:"]
            zeilen += [f"  {s:<10} {len(index(s))} Karten" for s in da] or ["  keine Karten"]
            zeilen.append(f"Weiter: {ruf} <sprache> zeigt den Index (je Karte Thema, Stichworte, Datei), "
                          f"{ruf} <sprache> <thema> eine Karte.")
            print("\n".join(zeilen))
            return 0
        sprache = werte[0].lower()
        if sprache not in da:
            print(f"werkbank: wissen: keine Karten für {werte[0]}; da sind: {', '.join(da) or 'keine'}",
                  file=sys.stderr)
            return 2
        if len(werte) == 1:
            sys.stdout.write((Path(ORDNER) / sprache / INDEX).read_text(encoding="utf-8").replace("\r\n", "\n"))
            return 0
        gefunden = karte(sprache, werte[1])
        if gefunden is None:
            karten = index(sprache)
            treffer = [k.datei[:-3] for k in karten if trifft(werte[1], f"{k.thema}, {', '.join(k.stichworte)}")]
            stichwort = f" Stichwort in: {', '.join(treffer)}." if treffer else ""
            print(f"werkbank: wissen: {sprache}: kein Thema „{werte[1]}“.{stichwort} Die Themen: "
                  f"{', '.join(k.datei[:-3] for k in karten)}. Der Index: {ruf} {sprache}", file=sys.stderr)
            return 2
        sys.stdout.write(gefunden[1])
        return 0
    except WissenFalsch as fehler:
        print(f"werkbank: wissen: {fehler}", file=sys.stderr)
        return 3
