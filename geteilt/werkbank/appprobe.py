"""Welle S93 (Kit-BL-657): Das Kit bedient die App in Flutter selbst und findet, womit sie abstürzt.

DER ANLASS (2026-12-27, Probe des Kits: eine Todoliste, gebaut nur mit dem lokalen Modell)
    Harry fand einen echten Fehler: Wer „Eintragen“ drückt, bevor die App ihre Liste geladen hat, trifft auf eine Liste,
    die es noch nicht gibt. Den Test dazu konnte der Testschreiber nicht schreiben, denn die Brücke wartete immer, bis
    geladen war. Nach vier Minuten kam ein Test, den kein Fix grün machen kann; Frank und Axel verloren daran noch
    einmal Minuten. In PHP ruft das Kit seit Welle S90 jede Seite selbst auf (absturzprobe.py): in Sekunden, ohne
    Modell, und den Test schreibt es gleich dazu. In Flutter tat es das nicht.

WAS DER OWNER SAGTE
    „Training des Teamkits nimmst du selbständig vor, soweit ich weiß kommen Dart und Flutter dran.“ Und: „Vor allem was
    erheblich Verzögerungen wie heute angeht, und allgemeine unnötige Verzögerungen, das ist selbstredend zu beheben.“

WAS DAS MODUL TUT, ohne Modell, in einer Kopie, über die Brücke der Tests (flutterbruecke.py), je Durchgang auf einem
leeren Gerät
    Gehen: von der ersten Seite aus jeden Knopf drücken, jeden Haken setzen, jede Zeile wischen, Felder ausfüllen und
        abschicken, zurückgehen, bis es nichts Neues zu sehen gibt; danach mit drei Einträgen, zwei davon gleich.
    Eingeben: jedes Feld mit extremen Werten (EXTREM), darunter ein langer Text; dann ein Neustart.
    Laden: dasselbe, bevor das Gerät antwortet (app(laedt=True)). Nichts darf abstürzen und nichts verloren gehen.
    Doppelt tippen: schnell zweimal auf jeden Knopf, der etwas speichert, auf einem schnellen und auf einem langsamen
        Handy (Kit-BL-678). Kommt nicht dasselbe heraus, wartet die App auf das Speichern, ehe sie das Feld leert, und
        „Milch kaufen“ steht zweimal da.
    Daten: was gespeichert war, unlesbar; und was die App vor der Kaskade speicherte, in der App von danach. Ist davon
        etwas nirgends mehr zu sehen, ist das ein Fund: Sonst verliert der Mensch mit dem Update, was er eintrug.
    Klein: dieselben Wege auf einem kleinen Handy und quer; passt dort etwas nicht, meldet Flutter einen Überlauf.
    Neu zeichnen, am Ende jedes Durchgangs (Kit-BL-676): Steht danach etwas anderes da, hat die App nicht gezeigt, was
        sich geändert hat. Im Plan zum ersten Satz des Owners blieb „Eintragen“ so für immer gesperrt; nichts stürzte
        ab, und die Probe sagte „kein Fehler“.
    Je Ursache ein Fund mit dem Test, den das Kit selbst schreibt. Melden, Harry, nach einem Frank-Fix und das Verb
    absturzprobe laufen über absturzprobe.py. Seit Kit-BL-675 bedient sie die App auch schon aus einem Plan, bevor
    etwas gebaut ist (planer.app_vorab).

GRENZEN
    Was die Brücke nicht bedient (Kamera, Karten, Benachrichtigungen), sieht die Probe nicht; ein Fehler, weil ein
    Dienst des Handys im Test fehlt (FREMD), zählt nicht. Ein Durchgang dauert rund 0,1 s; GERAETE laufen zugleich,
    alles zusammen höchstens ZEIT_S.
"""
import contextlib
import importlib.util
import io
import itertools
import json
import os
import queue
import re
import subprocess
import sys
import tarfile
import tempfile
import textwrap
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from pathlib import Path

import bausteine
import kitpfade
import selbstpruefung

ZEIT_S = 90  # drei Kaskaden weit, mit mehreren Listen und einem Dialog, brauchte eine App 47 s
FRIST_S = 15  # so lange darf ein Handgriff dauern
GERAETE = min(4, max(1, (os.cpu_count() or 2) // 4))
ANSICHTEN = 40  # so viele verschiedene Ansichten geht ein Rundgang höchstens ab
KLEIN, QUER = (360, 640), (915, 412)
HEUTE, NICHT = "HEAD", "nicht gelaufen"
WERT = "Milch kaufen"
# Was ein Mensch einträgt: je Reihe der übliche Wert, ein zweiter Eintrag und zwei von vor der Kaskade
REIHEN = ((WERT, "Brot holen", "Fahrrad putzen", "Oma anrufen"), ("12", "34", "56", "78"),
          ("24.12.2026", "31.12.2026", "07.01.2027", "08.01.2027"), ("10:30", "11:45", "12:15", "13:20"),
          ("anna@example.org", "emil@example.org", "otto@example.org", "ida@example.org"))
SATZ = "Unterlagen für die Steuer zusammensuchen, kopieren, abschicken und danach alles in den Ordner heften."
LANG = " ".join([SATZ] * 2)
EXTREM = (LANG, "   ", "x" * 120, "Grüße 🎉 <b>&\"'", "0", "-1", "9" * 20, "1,5", "abc", "31.02.2026")
FREMD = re.compile(r"MissingPluginException|NetworkImageLoadException|HttpException|SocketException|"
                   r"Unable to load asset|PlatformException")
ARTEN = {"start": "kritisch", "altdaten": "kritisch", "bedienen": "hoch", "verloren": "hoch", "haengt": "hoch",
         "veraltet": "hoch", "laden": "mittel", "doppelt": "mittel", "eingabe": "mittel", "unlesbar": "mittel",
         "ueberlauf": "klein"}


# --- Ein Handgriff, ein Durchgang ------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Griff:
    """Ein Handgriff an der App: die Methode der Brücke (druecke, tippe …) mit ihren Angaben."""
    tu: str
    angaben: tuple = ()
    nr: int | None = None
    laedt: bool = False  # nur bei neustart
    mal: int = 1  # nur bei druecke

    def tun(self, a):
        dazu = {} if self.nr is None else {"nr": self.nr}
        dazu |= {"laedt": True} if self.laedt else {"mal": self.mal} if self.mal > 1 else {}
        getattr(a, self.tu)(*self.angaben, **dazu)

    @property
    def werte(self):
        """Die Angaben als Python, wie sie im Test stehen."""
        werte = [f"date({w.year}, {w.month}, {w.day})" if isinstance(w, date) else _literal(w) for w in self.angaben]
        werte += ([] if self.nr is None else [f"nr={self.nr}"]) + [f"mal={self.mal}"] * (self.mal > 1)
        return ", ".join(werte + ["laedt=True"] * self.laedt)

    @property
    def satz(self):
        """Der Handgriff in den Worten eines Menschen."""
        was = f"„{self.angaben[-1]}“" if self.angaben else ""
        if self.nr is not None:
            was += f" (das {self.nr + 1}. von oben)"
        if self.tu == "tippe":
            wo = f"das Feld „{self.angaben[0]}“" if self.angaben[0] else "das Feld"
            return f"in {wo} {_zeige(self.angaben[1])} eintippen"
        return {"druecke": f"{was} drücken" if self.mal == 1 else f"schnell doppelt auf {was} tippen",
                "schalte": f"den Haken bei {was} drücken", "halte": f"{was} lange drücken",
                "wische": f"{was} nach {self.angaben[0] if self.angaben else ''} wischen",
                "ziehe": f"„{self.angaben[0] if self.angaben else ''}“ auf den Platz von {was} ziehen",
                "bestaetige": "auf der Tastatur Fertig drücken", "zurueck": "Zurück drücken",
                "neustart": "die App schließen und wieder öffnen" + (", aber sie lädt noch" if self.laedt else ""),
                "geladen": "warten, bis die App geladen hat", "waehle_tag": "im Kalender einen Tag wählen"}[self.tu]


NEUSTART, GELADEN = Griff("neustart"), Griff("geladen")


@dataclass
class Lauf:
    """Ein Durchgang: die Handgriffe, was vorher auf dem Gerät liegt, seine Größe und ob die App noch lädt. gefuellt:
    die Handgriffe, mit denen speicher auf das Gerät kam. genau: ob eine Uhr oder etwas Zufälliges auszuschließen
    ist. langsam: ob das Gerät zum Speichern länger braucht als ein Finger zum zweiten Tippen."""
    griffe: tuple = ()
    speicher: dict | None = None
    groesse: tuple = ()
    laedt: bool = False
    gefuellt: tuple = ()
    genau: bool = False
    langsam: bool = False


@dataclass
class Bild:
    """Was am Ende eines Durchgangs zu sehen ist. fehler: der Absturz, ueberlauf: was nicht auf den Bildschirm passt,
    veraltet: was die Seite nicht zeigt, obwohl es sich geändert hat, alle drei als DartFehler; geht: ob jeder
    Handgriff möglich war und nichts abstürzte; teuer: Die App ließ sich danach nicht einmal beenden, das Gerät braucht
    einen neuen Prozess, rund 3 s."""
    teile: list = field(default_factory=list)
    texte: list = field(default_factory=list)
    speicher: dict = field(default_factory=dict)
    fehler: Exception | None = None
    ueberlauf: Exception | None = None
    veraltet: Exception | None = None
    geht: bool = True
    grund: str = ""
    teuer: bool = False

    @property
    def ansicht(self):
        """Woran man die Ansicht wiedererkennt: was sich bedienen lässt, gleich wie oft."""
        return frozenset((t["art"], _name(t), t.get("aktiv"), bool(t.get("inhalt"))) for t in self.teile)

    @property
    def liste(self):
        """Die Texte, die nicht in einem Feld stehen."""
        inhalte = [t["inhalt"] for t in self.teile if t["art"] == "feld"]
        return [t for t in self.texte if self.texte.count(t) > inhalte.count(t)]

    @property
    def maengel(self):
        """Was daran ein Fund ist. Nach einem Absturz läuft der Bildschirm oft auch über: Das zählt nicht noch
        einmal."""
        return [self.fehler] if self.fehler else [f for f in (self.ueberlauf, self.veraltet) if f]


class ZeitUm(Exception):
    """Die Zeit der Probe ist um; der Rest bleibt ungeprüft."""


class Geraet:
    """Ein Gerät mit der App aus ort, bedient über eine eigene Fassung der Brücke."""

    def __init__(self, ort, name):
        pfad = Path(__file__).resolve().parent / "flutter" / "flutterbruecke.py"
        spec = importlib.util.spec_from_file_location(f"werkbank_flutterbruecke_{name}", pfad)
        self.b = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = self.b
        spec.loader.exec_module(self.b)
        self.b.WURZEL, self.b.FRIST_S = Path(ort).resolve(), FRIST_S
        self.nr, self.ueberlauf = 0, []
        self.b._test = lambda: f"App-Probe {self.nr}"  # ein neuer Name, ein leeres Gerät
        self._werte, self.b._werte = self.b._werte, self._ohne_ueberlauf

    def _ohne_ueberlauf(self, antwort, *mehr):
        """Ein Überlauf beendet den Durchgang nicht: Die App läuft weiter, und was danach abstürzt, zählt auch."""
        fehler = antwort.get("fehler")
        if isinstance(fehler, list):
            self.ueberlauf += [f for f in fehler if f["art"] == "Ueberlauf"]
            rest = [f for f in fehler if f["art"] != "Ueberlauf" and not FREMD.search(f"{f['art']} {f['text']}")]
            antwort = {**antwort, "fehler": rest}
        return self._werte(antwort, *mehr)

    def _veraltet(self, a, lauf):
        """Was die Seite am Ende eines Durchgangs nicht zeigt, obwohl es sich geändert hat (App.veraltet der Brücke),
        als DartFehler, sonst None. Sein ort ist die Ursache: das Feld oder der Knopf, sonst der letzte Handgriff."""
        zuviel = len(self.ueberlauf)
        try:
            anders = a._veraltet(lauf.genau)
        except self.b.DartFehler as e:
            satz = f"Zeichnet die App alles neu, etwa beim Drehen des Handys, stürzt sie ab: {e.klasse}: {e.meldung}"
            return self.b.DartFehler("veraltet", satz, e.ort, e.dateien)
        finally:
            del self.ueberlauf[zuviel:]  # was erst jetzt überläuft, zeigt der Test zu diesem Durchgang nicht
        if not anders:
            return None
        was, wie = anders[0]
        ort = was
        if eingetragen(was) or not was.startswith(("Feld", "Knopf")):
            zuletzt = [str(w) for g in lauf.griffe[-1:] for w in (g.tu, *g.angaben[:1])]
            ort = " ".join(["nach", *(w for w in zuletzt if not eingetragen(w))])
        return self.b.DartFehler("veraltet", f"Die Seite zeigt einen alten Stand, {was}: {wie}", ort)

    def spiele(self, lauf):
        """Ein Durchgang auf einem leeren Gerät."""
        self.nr, self.ueberlauf, bild = self.nr + 1, [], Bild()
        try:
            with self.b.app(gespeichert=lauf.speicher, groesse=lauf.groesse or self.b.HANDY, laedt=lauf.laedt,
                            langsam=lauf.langsam) as a:
                for griff in lauf.griffe:
                    griff.tun(a)
                bild.teile, bild.texte, bild.speicher = a.bedienbar(), a.texte(), a.gespeichert()
                bild.veraltet = self._veraltet(a, lauf)
        except self.b.DartFehler as e:
            bild.fehler, bild.geht = e, False
        except (AssertionError, self.b.BrueckenFehler) as e:  # nicht zu sehen, oder es geht hier nicht
            bild.geht, bild.grund = False, str(e)
        except RuntimeError as e:
            bild.geht, bild.grund = False, str(e)
            if "länger als" in str(e):
                bild.fehler = self.b.DartFehler("Schleife", f"Der Code lief länger als {FRIST_S} s")
        treiber = self.b._bruecke().treiber
        bild.teuer = treiber is not None and not treiber.laeuft()
        if self.ueberlauf:
            f = self.ueberlauf[0]
            bild.ueberlauf = self.b.DartFehler(f["art"], f["text"], f["ort"], f["dateien"])
        return bild

    def schluss(self):
        """Welle S105 (Kit-BL-713): Ein Plan prüft die App nach jeder Stufe, alles in einem Prozess. Behielte ein Gerät
        seine Werkstatt, begänne jedes der nächsten Probe in einer leeren: 90 MB und ein kalter Start."""
        for bruecke in self.b._LAUF:
            bruecke.frei()


class Geraete:
    """Mehrere Geräte mit derselben App: Ein Durchgang nimmt das nächste freie. Das erste übersetzt sie, die anderen
    starten nebenher."""

    def __init__(self, ort, name="neu", zahl=None):
        self.alle, self.frei, self.durchgaenge, self.bis = [], queue.Queue(), 0, time.monotonic() + 600
        self.gruppe = ThreadPoolExecutor(zahl or GERAETE)
        self.start = self._dazu(ort, f"{name}_1")
        if self.start.geht:
            self.weitere = [threading.Thread(target=self._dazu, args=(ort, f"{name}_{i}"), daemon=True)
                            for i in range(2, (zahl or GERAETE) + 1)]
        else:
            self.weitere = []
        for t in self.weitere:
            t.start()

    def _dazu(self, ort, name):
        g = Geraet(ort, name)
        self.alle.append(g)
        bild = g.spiele(Lauf())
        self.frei.put(g)
        return bild

    def spiele(self, lauf):
        g = self.frei.get()
        try:
            if time.monotonic() > self.bis:
                raise ZeitUm
            self.durchgaenge += 1
            return g.spiele(lauf)
        finally:
            self.frei.put(g)

    def schluss(self):
        for t in self.weitere:
            t.join()
        self.gruppe.shutdown()
        for g in self.alle:
            g.schluss()


# --- Was man von einer Ansicht aus tun kann --------------------------------------------------------------------------

def _name(teil):
    if teil["art"] != "feld":
        return teil.get("name")
    return teil["label"] or teil["hinweis"] or (f"#{teil['key']}" if teil["key"] else None)


def _ueblich(name):
    """Was ein Mensch in ein Feld mit diesem Namen tippt, das Wahrscheinlichste zuerst."""
    text, zahl, tag, zeit, mail = (reihe[0] for reihe in REIHEN)
    for muster, wert in ((r"mail", mail), (r"uhr|zeit", zeit), (r"datum|\btag\b|fällig|\bbis\b|termin|geburt", tag),
                         (r"zahl|menge|preis|betrag|euro|jahr|stück|nummer|alter|gewicht|dauer|minute|stunde|punkte|"
                          r"größe|temperatur|kilometer|schritte|liter|gläser", zahl)):
        if re.search(muster, name or "", re.IGNORECASE):
            return [wert, text]
    return [text, zahl, tag]


def eingetragen(name):
    """Ob der Name aus dem stammt, was die Probe eintippt: eine Zeile mit einem Eintrag. Was so kurz ist wie 0, steht
    auch sonst da."""
    return any(w in name for reihe in (*REIHEN, [w for w in EXTREM if len(w.strip()) > 3]) for w in reihe)


def _ausfuellen(bild):
    """Jedes Feld mit dem üblichsten Wert."""
    return tuple(Griff("tippe", (_name(t), _ueblich(_name(t))[0])) for t in bild.teile
                 if t["art"] == "feld" and t["aktiv"])


def folgen(bild, tief):
    """Was der Mensch als Nächstes tun kann, je Eintrag eine Folge von Handgriffen. tief: ob er schon etwas tat. Ein
    gesperrter Knopf geht vielleicht, wenn die Felder ausgefüllt sind."""
    raus, fuellen, je = [], _ausfuellen(bild), {}
    for t in bild.teile:
        if t["art"] == "kalender":
            raus.append((Griff("waehle_tag", (date.today() + timedelta(days=1),)),))
        elif t["art"] == "knopf" and _name(t) is not None and not t["aktiv"]:
            raus += [(*fuellen, Griff("druecke", (_name(t),), t["nr"]))] if fuellen else []
        elif t["art"] != "feld" and _name(t) is not None and t["aktiv"]:
            je.setdefault((t["art"], _name(t)), []).append(t["nr"])
    for (art, name), liste in je.items():
        for nr in dict.fromkeys((liste[0], liste[-1])):  # von vielen gleichen der erste und der letzte
            if art == "knopf":
                druck = Griff("druecke", (name,), nr)
                raus += [(druck,)] + ([(*fuellen, druck)] if fuellen else [])
                if eingetragen(name):
                    raus.append((Griff("halte", (name,), nr),))
            elif art == "haken":
                raus.append((Griff("schalte", (name,), nr),))
            elif art == "wischbar":
                raus += [(Griff("wische", (richtung, name), nr),) for richtung in ("links", "rechts")]
    ziehbar = [name for (art, name), liste in je.items() if art == "ziehbar" and len(liste) == 1]
    if len(ziehbar) > 1:
        raus += [(Griff("ziehe", (ziehbar[0], ziehbar[-1])),), (Griff("ziehe", (ziehbar[-1], ziehbar[0])),)]
    if fuellen:
        raus.append((*fuellen, Griff("bestaetige")))
    return raus + ([(Griff("zurueck"),)] if tief else [])


def variante(weg, i):
    """Der Weg mit den i-ten Werten der REIHEN in den Feldern."""
    anders = {reihe[0]: reihe[i] for reihe in REIHEN}
    return tuple(Griff("tippe", (g.angaben[0], anders.get(g.angaben[1], g.angaben[1]))) if g.tu == "tippe" else g
                 for g in weg)


def getippt(weg):
    return [g.angaben[1] for g in weg if g.tu == "tippe"]


def taten(griffe):
    """Je Handgriff, der nicht tippt: er und die Felder, in die der Mensch direkt davor tippte."""
    raus, felder = [], ()
    for g in griffe:
        if g.tu == "tippe":
            felder += (g.angaben[0],)
        else:
            raus.append((felder, g.tu, g.angaben))
            felder = ()
    return raus


def _steht(text, texte):
    return any(text in t for t in texte)


def neues(weg, bild):
    """Woran der Rundgang sieht, dass ein Weg etwas Neues zeigt: die Ansicht; dass Eingetipptes jetzt dasteht, und wie
    es dorthin kam; was auf dem Gerät liegt. Sind die Zeilen einer Liste nur Text, ändert ein Eintrag die Ansicht
    nicht."""
    tat = [t for t in taten(weg)[-1:] if t[0] and any(_steht(x, bild.liste) for x in getippt(weg))]
    return {bild.ansicht, *tat, ("Gerät", *sorted(bild.speicher))}


# --- Die Probe -------------------------------------------------------------------------------------------------------

@dataclass
class Panne:
    """Eine Ursache: art (Schlüssel von ARTEN), klasse, meldung und ort des Fehlers, die Dateien auf dem Weg dorthin und
    die Durchgänge, die ihn zeigen, der kürzeste zuerst. weg: Texte, die danach fehlen. zahlen: Texte, die nicht so
    oft dastehen, wie sie sollen: (Text, soll, ist)."""
    art: str
    klasse: str
    meldung: str
    ort: str
    dateien: list
    laeufe: list
    weg: tuple = ()
    zahlen: tuple = ()

    @property
    def schweregrad(self):
        return ARTEN[self.art]


class Probe:
    """Alle Durchgänge einer App und die Pannen, die sie zeigen."""

    def __init__(self, geraete):
        self.g, self.pannen, self.ansichten = geraete, {}, set()
        self.teuer = {}  # was der Mensch zuletzt tat (taten) → wie oft danach ein neuer Prozess nötig war

    def spiele(self, lauf):
        """Ein Durchgang; keiner mehr, wenn eine Tat darin die App schon zweimal so abstürzen ließ, dass das Gerät
        einen neuen Prozess brauchte: Es ist dieselbe Ursache, und die Zeit fehlte dem Rest der App."""
        if not lauf.laedt and any(self.teuer.get(t, 0) > 1 for t in taten(lauf.griffe)):
            return Bild(geht=False)
        bild = self.g.spiele(lauf)
        if bild.teuer and not lauf.laedt:
            for tat in taten(lauf.griffe)[-1:]:
                self.teuer[tat] = self.teuer.get(tat, 0) + 1
        return bild

    def melde(self, art, lauf, fehler, weg=(), zahlen=()):
        """Hält einen Durchgang fest, der scheitert; dieselbe Stelle im Code ist dieselbe Ursache."""
        art = {"Ueberlauf": "ueberlauf", "Schleife": "haengt", "veraltet": "veraltet"}.get(fehler.klasse, art)
        stelle = art if weg else (fehler.klasse, fehler.ort or re.sub(r"\d+(\.\d+)?", "#", fehler.meldung))
        panne = self.pannen.setdefault(stelle, Panne(art, fehler.klasse, fehler.meldung, fehler.ort, [], [],
                                                     tuple(weg), tuple(zahlen)))
        if len(weg) > len(panne.weg):  # der Weg, auf dem am meisten fehlt
            panne.weg, panne.laeufe = tuple(weg), []
        if tuple(weg) == panne.weg:  # auf einem anderen fehlt nicht, was der Test hinter dem Fund sucht
            panne.laeufe.append(lauf)
        panne.dateien += [d for d in fehler.dateien if d not in panne.dateien]

    def alle(self, art, laeufe):
        """Durchgänge, so viele zugleich, wie es Geräte gibt; jeder Mangel (Bild.maengel) ist eine Panne. Ihre Bilder in
        derselben Folge."""
        bilder = list(self.g.gruppe.map(self.spiele, laeufe))
        for lauf, bild in zip(laeufe, bilder):
            for fehler in bild.maengel:
                self.melde(art, lauf, fehler)
        if any(p.art == "haengt" for p in self.pannen.values()):
            raise ZeitUm  # jeder weitere Weg in die Schleife kostete FRIST_S
        return bilder

    def rundgang(self, art="bedienen", speicher=None, gefuellt=(), tiefe=4, groesse=(), hoechstens=ANSICHTEN):
        """Von der ersten Seite aus alles, was man tun kann, kürzeste Wege zuerst, bis es nichts Neues zu sehen gibt:
        [(Handgriffe, Bild)] je Ansicht (neues)."""
        wege, gesehen, raus = [()], set(), []
        for tief in range(tiefe + 1):
            bilder = self.alle(art if tief or art != "bedienen" else "start",
                               [Lauf(w, speicher, groesse, gefuellt=gefuellt) for w in wege])
            neu = []
            for weg, bild in zip(wege, bilder):
                if bild.geht and len(raus) < hoechstens and not neues(weg, bild) <= gesehen:
                    gesehen |= neues(weg, bild)
                    raus.append((weg, bild))
                    neu += [weg + folge for folge in folgen(bild, bool(weg))]
            wege = neu
            if not wege:
                break
        self.ansichten |= {bild.ansicht for _, bild in raus}
        return raus

    @staticmethod
    def abschicken(wege):
        """Die Wege, auf denen ein Mensch etwas eintippt und dann etwas drückt, je Felder und Knopf der kürzeste."""
        raus = {}
        for weg, _ in wege:
            ende = max((i for i, g in enumerate(weg) if g.tu == "tippe"), default=len(weg))
            if ende + 1 < len(weg):
                felder = tuple(g.angaben[0] for g in weg[:ende + 1] if g.tu == "tippe")
                raus.setdefault((felder, weg[ende + 1]), weg[:ende + 2])
        return list(raus.values())

    def eintrag(self, wege):
        """Der kürzeste Weg, nach dem etwas Eingetipptes auf dem Gerät liegt und zu sehen ist, sonst None. Geht mit dem
        Üblichen keiner, versucht er andere Werte in den Feldern."""
        def gut(weg, bild):
            return bild.geht and bild.speicher and any(_steht(t, bild.liste) for t in getippt(weg))
        for weg, bild in wege:
            if gut(weg, bild):
                return weg
        versuche = []
        for weg in {w[:i] for w, _ in wege for i in range(1, len(w) + 1)} | set(self.abschicken(wege)):
            stellen = [i for i, g in enumerate(weg) if g.tu == "tippe"]
            for wahl in list(itertools.product(*(_ueblich(weg[i].angaben[0]) for i in stellen)))[1:9]:
                neu = list(weg)
                for i, wert in zip(stellen, wahl):
                    neu[i] = Griff("tippe", (weg[i].angaben[0], wert))
                versuche.append(tuple(neu))
        versuche = sorted(versuche, key=lambda w: (len(w), str(w)))[:60]
        for weg, bild in zip(versuche, self.alle("bedienen", [Lauf(w) for w in versuche])):
            if gut(weg, bild):
                return weg
        return None

    def eingaben(self, wege):
        """Jedes Feld mit jedem extremen Wert, die übrigen üblich; was die App annimmt, übersteht auch den Neustart."""
        neu = [(*weg[:i], Griff("tippe", (griff.angaben[0], wert)), *weg[i + 1:]) for weg in self.abschicken(wege)
               for i, griff in enumerate(weg) if griff.tu == "tippe" for wert in EXTREM]
        bilder = self.alle("eingabe", [Lauf(w) for w in neu])
        self.alle("eingabe", [Lauf((*w, NEUSTART)) for w, b in zip(neu, bilder) if b.geht and b.speicher])

    def laden(self, eintrag):
        """Dasselbe, solange das Gerät noch nicht geantwortet hat: Nichts stürzt ab, und nichts geht verloren, weder der
        neue Eintrag noch der, der schon da war."""
        bild, danach = self.alle("laden", [Lauf(laedt=True), Lauf((GELADEN,), laedt=True)])
        if not bild.geht or not danach.geht:
            return  # die App liest nichts vom Gerät
        wege = folgen(bild, False)
        bilder = self.alle("laden", [Lauf((*w, GELADEN), laedt=True) for w in wege])
        davor = variante(eintrag, 1) if eintrag else ()
        for weg, erst in zip(wege, bilder):
            if not eintrag or not erst.geht or weg[0].tu != "tippe":
                continue
            lauf = Lauf((*davor, Griff("neustart", laedt=True), *weg, GELADEN))
            soll, ist, spaeter = self.alle("laden", [Lauf((*davor, NEUSTART, *weg, NEUSTART)), lauf,
                                                     Lauf((*lauf.griffe, NEUSTART))])
            fehlt = [t for t in getippt((*weg, *davor)) if _steht(t, soll.liste)
                     and (not _steht(t, ist.texte) or _steht(t, ist.liste) and not _steht(t, spaeter.texte))]
            if soll.geht and ist.geht and spaeter.geht and fehlt:
                self.melde("verloren", lauf, self.g.alle[0].b.DartFehler("verloren", ", ".join(fehlt)), fehlt)

    def doppelt(self, wege):
        """Schnell zweimal auf jeden Knopf, der etwas speichert: Danach liegt auf einem langsamen Handy dasselbe wie auf
        einem schnellen (Kit-BL-678). wege: ein Rundgang ab dem leeren Gerät."""
        bilder, erste = dict(wege), {}
        for weg, bild in wege:
            davor = next((bilder[weg[:i]] for i in reversed(range(len(weg))) if weg[:i] in bilder), bild)
            if weg and weg[-1].tu == "druecke" and bild.speicher != davor.speicher:
                erste.setdefault(weg[-1].angaben, (*weg[:-1], replace(weg[-1], mal=2), NEUSTART))
        anders = self._je_geraet(erste.values())
        noch = self._je_geraet(anders)  # was nur einmal anders ist, war eine Uhr oder etwas Zufälliges
        for griffe, alle in anders.items():
            zahlen = [z for z in alle if z in noch.get(griffe, ())]
            if zahlen:
                text, soll, ist = zahlen[0]
                fehler = self.g.alle[0].b.DartFehler("doppelt", f"„{text}“ steht danach {_oft(ist)} da statt "
                                                     f"{_oft(soll)}", f"Knopf „{griffe[-2].angaben[-1]}“")
                self.melde("doppelt", Lauf(griffe, langsam=True), fehler, zahlen=zahlen)

    def _je_geraet(self, alle):
        """{Handgriffe: [(Text, soll, ist)]}, wo auf einem langsamen Handy am Ende etwas anderes steht als auf einem
        schnellen; was der Mensch eintrug, zuerst."""
        alle, raus = list(alle), {}
        bilder = self.alle("bedienen", [Lauf(griffe, langsam=ja) for ja in (False, True) for griffe in alle])
        for griffe, schnell, langsam in zip(alle, bilder, bilder[len(alle):]):
            soll, ist = Counter(schnell.texte), Counter(langsam.texte)
            if schnell.geht and langsam.geht and soll != ist:
                texte = sorted(soll | ist, key=lambda t: (t != WERT, not eingetragen(t), t))
                raus[griffe] = [(t, soll[t], ist[t]) for t in texte if soll[t] != ist[t]]
        return raus

    def unlesbar(self, speicher, eintrag):
        """Kann die App nicht lesen, was auf dem Gerät liegt, startet sie trotzdem, und der Mensch kann wieder etwas
        eintragen."""
        self.rundgang("unlesbar", speicher, tiefe=1, hoechstens=3)
        lauf = Lauf(eintrag or (), speicher)
        bild, soll = self.alle("unlesbar", [lauf, Lauf(lauf.griffe)])
        fehlt = [t for t in getippt(lauf.griffe) if _steht(t, soll.liste) and not _steht(t, bild.liste)]
        if fehlt and bild.fehler is None:
            self.melde("unlesbar", lauf, self.g.alle[0].b.DartFehler("verloren", ", ".join(fehlt)), fehlt)

    def klein(self, wege, speicher, gefuellt):
        """Die Ansichten auf einem kleinen Handy und, ohne Tastatur, quer."""
        self.alle("ueberlauf", [Lauf(weg, groesse=KLEIN) for weg, _ in wege]
                  + [Lauf(weg, speicher, QUER, gefuellt=gefuellt) for weg, _ in wege
                     if not any(g.tu == "tippe" for g in weg)])


def probe(wurzel, plan=None, zeit_s=None, stufen=None):
    """(Pannen, die schwersten zuerst; ein Satz zum Lauf). In einer Kopie des Arbeitsbaums; plan: die Kaskade, vor der
    die Daten stammen, die danach noch da sein müssen. stufen (planer._stufen, Kit-BL-675): die Vorlagen eines Plans,
    den noch niemand gebaut hat; sie stehen in der Kopie, und die Daten stammen aus der App, wie sie heute ist."""
    beginn, zeit_s, start = time.monotonic(), zeit_s or ZEIT_S, Path(kitpfade.produktivcode()) / "main.dart"
    if not stufen and not (Path(wurzel) / start).is_file():
        return [], ""  # noch keine App
    with bausteine.kopie(wurzel) as ort, _frueher(wurzel, HEUTE if stufen else plan) as frueher:
        grund = selbstpruefung._vorlagen_einsetzen(ort, stufen or ())
        if grund:
            return [], f"App-Probe: {NICHT}, {grund}"
        if not (Path(ort) / start).is_file():
            return [], ""  # auch der Plan baut noch keine
        geraete = Geraete(ort)
        p, um = Probe(geraete), False
        try:
            if not geraete.start.geht and geraete.start.fehler is None:
                return [], f"App-Probe: {NICHT}, {geraete.start.grund[:300]}"
            geraete.bis = time.monotonic() + zeit_s
            try:
                _alles(p, frueher)
            except ZeitUm:
                um = True
            geraete.bis = time.monotonic() + 15
            with ThreadPoolExecutor(GERAETE) as gruppe:
                pannen = list(p.pannen.values())
                pannen = [x for x, ja in zip(pannen, gruppe.map(lambda x: _bestaetigt(p, x), pannen)) if ja]
        finally:
            geraete.schluss()
        # Stürzt sie beim Neuzeichnen an einer Stelle ab, an der es auch ohne geschieht, ist es dieselbe Ursache
        anders = {x.ort for x in pannen if x.art != "veraltet"}
        pannen = sorted((x for x in pannen if x.art != "veraltet" or x.ort not in anders),
                        key=lambda x: list(ARTEN).index(x.art))
        for x in pannen:
            x.dateien = _dateien(ort, x)
    um = um and not any(x.art == "haengt" for x in pannen)
    satz = (f"App-Probe: {_mal(len(p.ansichten), 'Ansicht', 'Ansichten')}, "
            f"{_mal(geraete.durchgaenge, 'Durchgang', 'Durchgänge')} in {round(time.monotonic() - beginn)} s, "
            + (_mal(len(pannen), "Fehler", "Fehler") if pannen else "kein Fehler"))
    return pannen, satz + (f"; nach {zeit_s} s beendet, der Rest ist nicht geprüft" if um else "")


def _alles(p, frueher):
    """Die Schritte aus dem Kopf dieser Datei; was dem Menschen am meisten schadet, zuerst."""
    wege = p.rundgang()
    if not wege:
        return  # sie startet nicht
    leer, weg, speicher, gefuellt = list(wege), p.eintrag(wege), None, ()
    for folge in ((0, 1, 0), (0,)) if weg else ():  # drei Einträge, zwei davon gleich
        gefuellt = sum((variante(weg, i) for i in folge), ())
        bild, = p.alle("bedienen", [Lauf(gefuellt)])
        if bild.geht:
            speicher = bild.speicher
            break
    else:  # nichts einzutippen, etwa ein Zähler
        gefuellt, speicher = next(((w, b.speicher) for w, b in wege if b.speicher), ((), None))
    if speicher:
        wege += p.rundgang(speicher=speicher, gefuellt=gefuellt, tiefe=2)
        if weg and any(t["art"] == "ziehbar" for t in bild.teile):
            paar = variante(weg, 0) + variante(weg, 1)
            texte = [t for t in getippt(paar) if _steht(t, bild.liste)]
            p.alle("bedienen", [Lauf((*paar, Griff("ziehe", z))) for z in ((texte[0], texte[-1]),
                                                                           (texte[-1], texte[0]))])
    _altdaten(p, frueher)
    p.laden(weg)
    p.doppelt(leer)
    p.eingaben(wege)
    for k, w in (speicher or {}).items():
        if isinstance(w, str):
            p.unlesbar({**speicher, k: "kaputt"}, weg)
    p.klein(wege, speicher, gefuellt)
    if weg:
        lang = tuple(Griff("tippe", (g.angaben[0], LANG)) if WERT in g.angaben else g for g in weg)
        bild, = p.alle("eingabe", [Lauf(lang)])
        if bild.geht and bild.speicher:
            p.rundgang("eingabe", bild.speicher, lang, tiefe=1, groesse=KLEIN)


def _bestaetigt(p, panne):
    """Ob einer der kürzesten Durchgänge noch einmal dasselbe zeigt; danach stehen nur solche in laeufe. Lag etwas auf
    dem Gerät, tut er, wenn das reicht, was es dorthin brachte: So steht im Test kein Datenformat."""
    laeufe = sorted(panne.laeufe, key=lambda x: (bool(x.groesse), len(x.griffe) + len(x.gefuellt),
                                                 max(map(len, getippt(x.griffe)), default=0)))[:4]
    if panne.weg or panne.zahlen or panne.art == "haengt":
        panne.laeufe = laeufe[:1]
        return True
    raus = []
    for lauf in laeufe:
        moeglich = [lauf]
        if lauf.gefuellt and panne.art != "altdaten":
            moeglich = [Lauf((*lauf.gefuellt, *mitte, *lauf.griffe), None, lauf.groesse) for mitte in ((), (NEUSTART,))]
            moeglich.append(lauf)
        with contextlib.suppress(ZeitUm):
            for x in moeglich:
                if any(f.klasse == panne.klasse for f in p.g.spiele(replace(x, genau=True)).maengel):
                    raus.append(x)
                    break
    panne.laeufe = raus[:3]
    return bool(raus)


# --- Was vor der Kaskade gespeichert war -----------------------------------------------------------------------------

def _stand_vor(wurzel, plan, ort):
    """Legt das Projekt, wie es war, als der Plan der Kaskade dazukam (HEUTE: wie es committet ist), in den Ordner ort;
    ob es da eine App gab."""
    sha = plan if plan == HEUTE else bausteine.vor_dem_plan(wurzel, plan)
    start = f"{kitpfade.produktivcode()}/main.dart"
    if not sha or not bausteine.git(wurzel, "ls-tree", "--name-only", sha, "--", start):
        return False
    inhalt = subprocess.run(["git", "-C", str(wurzel), "archive", "--format=tar", sha], capture_output=True, check=True)
    with tarfile.open(fileobj=io.BytesIO(inhalt.stdout)) as tar:
        tar.extractall(ort, filter="data")
    return True


@contextlib.contextmanager
def _frueher(wurzel, plan):
    """Was die App von vor der Kaskade speichert, wenn der Mensch zwei Sachen einträgt oder, ohne Feld, etwas drückt,
    ermittelt nebenher: ein Aufruf, der es liefert, (Lauf, die Texte darin), oder None, wenn es keine gab, sie nicht
    lief oder nichts speicherte."""
    if not plan:
        yield lambda: None
        return
    ergebnis = []

    def ermitteln():
        with tempfile.TemporaryDirectory(prefix="werkbank-kopie-", ignore_cleanup_errors=True) as ort:
            if not _stand_vor(wurzel, plan, ort):
                return
            geraete = Geraete(ort, "alt", 1)
            try:
                geraete.bis = time.monotonic() + ZEIT_S
                p = Probe(geraete)
                wege = p.rundgang(tiefe=2, hoechstens=12)
                weg = p.eintrag(wege)
                for folge in ((2, 3), (2,)) if weg else ():
                    griffe = sum((variante(weg, i) for i in folge), ())
                    bild = geraete.spiele(Lauf(griffe))
                    da = [t for t in getippt(griffe) if _steht(t, bild.liste)]
                    if bild.geht and da:
                        ergebnis.append((Lauf((), bild.speicher, gefuellt=griffe), da))
                        return
                ergebnis.extend([(Lauf((), b.speicher, gefuellt=w), []) for w, b in wege if b.speicher][:1])
            finally:
                geraete.schluss()

    def still():
        with contextlib.suppress(ZeitUm, RuntimeError, OSError, tarfile.TarError, bausteine.BausteinFehler,
                                 subprocess.CalledProcessError):  # dann gibt es nichts zu vergleichen
            ermitteln()
    faden = threading.Thread(target=still, daemon=True)
    faden.start()

    def liefere():
        faden.join()
        return ergebnis[0] if ergebnis else None
    try:
        yield liefere
    finally:
        faden.join()


def _altdaten(p, frueher):
    """Was die App von vor der Kaskade speicherte, ist in der von danach noch zu sehen: auf der ersten Seite oder
    höchstens zwei Handgriffe weiter; nichts davon stürzt ab."""
    alt = frueher()
    if alt is None:
        return
    lauf, texte = alt
    vorher = len(p.pannen)
    wege = p.rundgang("altdaten", lauf.speicher, lauf.gefuellt, tiefe=2, hoechstens=12)
    fehlt = [t for t in texte if not any(_steht(t, bild.texte) for _, bild in wege)]
    if fehlt and len(p.pannen) == vorher:  # stürzt sie mit den alten Daten ab, ist das der Fund
        p.melde("altdaten", lauf, p.g.alle[0].b.DartFehler("verloren", ", ".join(fehlt)), fehlt)


# --- Der Fund und sein Test ------------------------------------------------------------------------------------------

def _mal(n, eins, viele):
    return f"{n} {eins if n == 1 else viele}"


def _oft(n):
    return {0: "gar nicht", 1: "einmal", 2: "zweimal"}.get(n, f"{n}-mal")


def _und(liste):
    return liste[0] if len(liste) == 1 else ", ".join(liste[:-1]) + f" und {liste[-1]}"


def _zeige(wert):
    if not wert.strip():
        return "nur Leerzeichen"
    return f"einen langen Text ({len(wert)} Zeichen)" if len(wert) > 60 else f"„{wert}“"


def _literal(wert):
    """Ein Wert als Python; lauter gleiche Zeichen als "x" * 120, der lange Text als LANG."""
    if wert == LANG:
        return "LANG"
    if isinstance(wert, str) and len(wert) > 60 and len(set(wert)) == 1:
        return f'"{wert[0]}" * {len(wert)}'
    return json.dumps(wert, ensure_ascii=False) if isinstance(wert, str) else repr(wert)


def _speicher_literal(werte):
    """Was auf dem Gerät liegt, als Python in Zeilen, die niemand umbrechen muss."""
    raus = "{" + ", ".join(f"{_literal(k)}: {_literal(w)}" for k, w in werte.items()) + "}"
    if len(raus) <= 90:
        return raus
    zeilen = []
    for k, w in werte.items():
        text = _literal(w)
        if isinstance(w, str) and len(text) > 90:
            text = "(" + "\n        ".join(_literal(w[i:i + 80]) for i in range(0, len(w), 80)) + ")"
        zeilen.append(f"    {_literal(k)}:\n        {text},\n")
    return "{\n" + "".join(zeilen) + "}"


def _dateien(ort, panne):
    """Wo der Fix hingehört, höchstens vier Dateien: durch die der Aufruf ging; bei Daten dazu, was sie liest; geht
    etwas verloren oder nennt der Fehler keine Datei, die Seiten, die laden."""
    alle = {p.relative_to(ort).as_posix(): p.read_text(encoding="utf-8", errors="replace")
            for p in sorted((Path(ort) / kitpfade.produktivcode()).rglob("*.dart"))}
    muster = {"altdaten": r"jsonDecode|fromJson\(|SharedPreferences", "verloren": r"void initState\(\)",
              "unlesbar": r"void initState\(\)|jsonDecode|SharedPreferences"}.get(panne.art)
    da = [d for d in panne.dateien if d in alle and not d.endswith("/main.dart")]
    if panne.art in ("veraltet", "doppelt"):  # wo der Knopf oder das Feld steht, dann, was der Mensch zuletzt benutzte
        worte = re.findall("„(.+?)“", panne.ort) + [str(w) for g in panne.laeufe[0].griffe[-1:] for w in g.angaben if w]
        da += [d for w in worte for d, text in alle.items() if re.search(rf"['\"]{re.escape(w)}['\"]", text)]
        da = list(dict.fromkeys(da))
    da += [d for d, text in alle.items() if muster and re.search(muster, text) and d not in da]
    for ersatz in (r"void initState\(\)", r"extends State(ful|less)Widget", ""):
        da = da or [d for d, text in alle.items() if re.search(ersatz, text)]
    return da[:4]


def titel(panne):
    lauf = panne.laeufe[0]
    griffe = [g for g in lauf.griffe if g not in (GELADEN, NEUSTART) and not g.laedt]
    tat = griffe[-1].satz if griffe else "der Start"
    extrem = [g for g in griffe if g.tu == "tippe" and g.angaben[1] in EXTREM]
    if panne.art == "ueberlauf":
        satz = ("Ein langer Text" if any(len(g.angaben[1]) > 60 for g in extrem) else
                "Auf einem quer gehaltenen Handy etwas" if lauf.groesse == QUER else
                "Auf einem kleinen Handy etwas" if lauf.groesse else "Etwas") + " passt nicht auf den Bildschirm"
        satz = satz.replace("Handy etwas passt nicht", "Handy passt etwas nicht")
    elif panne.art == "altdaten":
        satz = "Was vor dieser Kaskade gespeichert war, " + ("ist danach nicht mehr zu sehen" if panne.weg else
                                                            "lässt die App abstürzen")
    elif panne.art == "veraltet":
        satz = panne.meldung
    elif panne.art == "doppelt":
        satz = f"Wer auf einem langsamen Handy {tat.removesuffix('tippen')}tippt: {panne.meldung}"
    elif panne.art in ("bedienen", "eingabe") and extrem:
        satz = f"Die App stürzt ab, wenn im Feld „{extrem[-1].angaben[0]}“ {_zeige(extrem[-1].angaben[1])} steht"
        satz = satz.replace("einen langen Text", "ein langer Text")
    else:
        satz = {"start": "Die App stürzt beim Start ab",
                "unlesbar": "Kann die App ihre Daten nicht lesen, " + ("lässt sich nichts mehr eintragen" if panne.weg
                                                                      else "stürzt sie ab"),
                "verloren": "Was man eintippt, bevor die App geladen hat, geht verloren oder löscht andere Einträge",
                "laden": f"Bevor die App geladen hat, stürzt sie ab: {tat}",
                "haengt": f"Die App hängt: {tat}"}.get(panne.art, f"Die App stürzt ab: {tat}")
    return f"{Path(panne.dateien[0]).name}: {satz}" if panne.dateien else satz


NUR_LADEN = ("Bis geladen ist, zeigt die Seite nur den Ladekreis: kein Feld und keinen Knopf, oder beides ist gesperrt "
             "(Karte zustand).")
ZUSAGEN = {
    "start": ("Die App startet", ["Sie zeigt ihre erste Seite."]),
    "laden": ("Solange die App lädt, stürzt sie nicht ab", [NUR_LADEN]),
    "verloren": ("Was man eintippt, geht nicht verloren", [NUR_LADEN, "Dann überschreibt niemand, was noch lädt."]),
    "altdaten": ("Was der Mensch vor dem Update eintrug, ist danach noch da",
                 ["Die App liest auch die Form von früher, zeigt, was darin steht, und speichert es in der neuen.",
                  "Ein Feld, das es früher nicht gab, bekommt eine Vorgabe; der Schlüssel von früher bleibt, oder sein "
                  "Inhalt wird einmal übernommen (Karte speicher)."]),
    "doppelt": ("Ein langsames Handy ändert nichts am Ergebnis",
                ["Die App zeigt zuerst den neuen Stand (setState), leert das Feld und schließt den Dialog; erst danach "
                 "wartet sie mit await auf das Speichern (Karte eingaben)."]),
    "unlesbar": ("Unlesbare Daten halten die App nicht auf",
                 ["Sie startet, sagt mit einem Satz, dass die Daten nicht lesbar sind, lässt sie auf dem Gerät liegen "
                  "und beginnt leer (Karte speicher)."]),
    "ueberlauf": ("Alles passt auf den Bildschirm",
                  ["Ein langer Text bricht um oder endet mit …: In einer Row steht er in Expanded, dazu maxLines und "
                   "TextOverflow.ellipsis.", "Was höher ist als der Bildschirm, rollt (Karte oberflaeche)."]),
    "eingabe": ("Keine Eingabe lässt die App abstürzen",
                ["Die App sagt am Feld, was nicht stimmt, und trägt nichts ein, oder sie nimmt den Wert an und zeigt "
                 "ihn (Karte eingaben)."]),
    "haengt": ("Die App antwortet", ["Jede Schleife endet."]),
    "veraltet": ("Die Seite zeigt immer den neuesten Stand",
                 ["Was ein Handgriff ändert, ist danach gleich zu sehen: Die Änderung steht in setState.",
                  "Hängt etwas vom Text in einem Feld ab, etwa ob ein Knopf gesperrt ist, zeichnet es ein "
                  "ListenableBuilder mit dem Controller als listenable, oder onChanged ruft setState (Karte eingaben).",
                  "Ein TextEditingController entsteht einmal im State, nie in build."]),
    "bedienen": ("Jeder Handgriff geht ohne Absturz",
                 ["Die App tut, was der Mensch wollte, oder sagt, warum nicht. Zurück und ein Tipp neben den Dialog "
                  "heißen nein (Karte dialoge)."]),
}
WISCHEN = ("onDismissed nimmt die Zeile sofort aus der Liste, mit setState und vor jedem await; ihr key ist ein Wert, "
           "den nur diese Zeile hat, nie der Text: Zwei Einträge dürfen gleich heißen.")


def _schritte(lauf):
    start = "Die App starten, auf dem Gerät liegt noch nichts"
    if lauf.speicher and not lauf.gefuellt:
        start = "Die App starten; was auf dem Gerät liegt, kann sie nicht lesen"
    if lauf.groesse:
        start += f"; der Bildschirm hat {lauf.groesse[0]} × {lauf.groesse[1]} Punkte"
    start += "; das Handy speichert langsam" * lauf.langsam
    return [start + ("; das Gerät antwortet noch nicht, die App lädt" if lauf.laedt else ""),
            *(g.satz[0].upper() + g.satz[1:] for g in (*lauf.gefuellt, *lauf.griffe))]


def fund(panne):
    """Der Fund in der Form von sweep.block: was die App tut und was gelten muss."""
    lauf, (zusage, saetze) = panne.laeufe[0], ZUSAGEN[panne.art]
    schritte, ort = _schritte(lauf), f" ({panne.ort})" if panne.ort else ""
    if panne.art == "altdaten":
        schritte = ["In der App, wie sie vor dieser Kaskade war: " + "; ".join(g.satz for g in lauf.gefuellt),
                    "Die App von heute mit diesen Daten öffnen",
                    *(g.satz[0].upper() + g.satz[1:] for g in lauf.griffe)]
    if panne.weg:
        real = [f"{_und([f'„{t}“' for t in panne.weg])} {'ist' if len(panne.weg) == 1 else 'sind'} danach nicht "
                + {"altdaten": "mehr da, auch nicht zwei Handgriffe weiter.", "verloren": "mehr da."}.get(
                    panne.art, "zu sehen: Die App nimmt nichts mehr an, auch nicht nach einem Neustart.")]
    elif panne.art == "ueberlauf":
        real = [f"Flutter meldet: {panne.meldung}{ort}. Was darüber hinausgeht, sieht der Mensch nicht."]
    elif panne.art == "veraltet":
        real = [f"{panne.meldung}. Bis die Seite aus einem anderen Grund neu zeichnet, bleibt das so."]
    elif panne.art == "doppelt":
        real = [f"{panne.meldung}. Speichert das Handy schnell, fällt es nicht auf: Der zweite Tipp kommt, während die "
                "App noch auf das Speichern wartet, und alles geschieht noch einmal mit dem alten Stand."]
    else:
        meldung = " ".join(panne.meldung.split())[:300]
        real = [f"Dart bricht ab: {panne.klasse}: {meldung}{ort}. Der Mensch sieht, dass nichts geschieht oder ein "
                "Teil der Seite grau bleibt."]
    andere = [" → ".join(_schritte(x)[1:]) for x in panne.laeufe[1:] if x.griffe or x.gefuellt]
    if andere:
        real.append(f"Ebenso: {'; '.join(andere)}.")
    saetze = [*saetze, WISCHEN] if "Dismissible" in panne.meldung else saetze
    return {"titel": titel(panne), "Schweregrad": panne.schweregrad,
            "Reproschritte": [f"{i}. {s}" for i, s in enumerate(schritte, 1)] if len(schritte) > 1 else schritte,
            "Erwartung": [f'Zusicherung "{zusage}": {saetze[0]}', *saetze[1:]], "Realität": real}


VERSUCHE = '''

def versuche(tu, *angaben, **dazu):
    """Ob es ging. Gesperrt oder nicht zu sehen ist in Ordnung; nur ein Absturz macht den Test rot."""
    try:
        tu(*angaben, **dazu)
    except AssertionError:
        return False
    return True
'''
ZU_SEHEN = '''

def zu_sehen(text, weg=()):
    """Ob der Text auf der ersten Seite steht oder höchstens zwei Knöpfe weiter."""
    with app(gespeichert=FRUEHER) as a:
        for name, nr in weg:
            a.druecke(name, nr=nr)
        if any(text in t for t in a.texte()):
            return True
        knoepfe = [(k["name"], k["nr"]) for k in a.bedienbar() if k["art"] == "knopf" and k["name"] and k["aktiv"]]
    return len(weg) < 2 and any(zu_sehen(text, (*weg, k)) for k in knoepfe)
'''
NAMEN = {"start": "die_app_startet", "altdaten": "alte_daten_halten_die_app_nicht_auf",
         "bedienen": "es_geht_ohne_absturz", "verloren": "beim_laden_geht_nichts_verloren",
         "haengt": "die_app_antwortet", "veraltet": "die_seite_zeigt_den_neuesten_stand",
         "doppelt": "schnell_doppelt_getippt_kommt_dasselbe_heraus",
         "laden": "beim_laden_stuerzt_nichts_ab", "eingabe": "keine_eingabe_laesst_die_app_abstuerzen",
         "unlesbar": "unlesbare_daten_halten_die_app_nicht_auf", "ueberlauf": "alles_passt_auf_den_bildschirm"}


def _zeile(griff):
    """Der Handgriff im Test. Was nach dem Fix gesperrt oder nicht zu sehen sein darf, ist ein Versuch."""
    if griff.tu in ("geladen", "neustart"):
        return f"a.{griff.tu}({griff.werte})"
    return f"versuche(a.{griff.tu}{', ' * bool(griff.werte)}{griff.werte})"


def reproducer(panne, hm):
    """Der Test zum Fund: rot, solange die App auf einem dieser Wege abstürzt, etwas verliert oder Altes zeigt."""
    kopf = textwrap.fill(f'"""Reproducer zu {hm}, geschrieben von der App-Probe des Kits (Kit-BL-657): '
                         f'{titel(panne)}."""', 118, break_on_hyphens=False, break_long_words=False) + "\n"
    if panne.art == "altdaten" and panne.weg:
        return (f"{kopf}import pytest\nfrom flutterbruecke import app\n\n# So speicherte die App vor dieser Kaskade\n"
                f"FRUEHER = {_speicher_literal(panne.laeufe[0].speicher)}\n{ZU_SEHEN}\n\n"
                f'@pytest.mark.parametrize("text", [{", ".join(_literal(t) for t in panne.weg)}])\n'
                "def test_was_frueher_gespeichert_war_ist_noch_da(text):\n    assert zu_sehen(text)\n")
    tests, oben, liegt = [], "", []
    for i, lauf in enumerate(panne.laeufe, 1):
        wie = [f"groesse={lauf.groesse}"] * bool(lauf.groesse) + ["laedt=True"] * lauf.laedt
        wie += ["langsam=True"] * lauf.langsam
        if lauf.speicher:
            if lauf.speicher not in liegt:
                liegt.append(lauf.speicher)
                oben += f"\nGERAET_{len(liegt)} = {_speicher_literal(lauf.speicher)}\n"
            wie.insert(0, f"gespeichert=GERAET_{liegt.index(lauf.speicher) + 1}")
        zeilen = [_zeile(g) for g in lauf.griffe] or ["a.texte()"]
        if panne.art == "verloren":  # nur was sich eintippen ließ, muss danach noch da sein, im Feld oder in der Liste
            stelle = next(k for k, g in enumerate(lauf.griffe) if g.laedt) + 1
            zeilen[stelle] = "getippt = " + zeilen[stelle]
            beim_laden = getippt(lauf.griffe[stelle:])
            zeilen += [f"assert {'not getippt or ' * (t in beim_laden)}any({_literal(t)} in t for t in a.texte())"
                       for t in panne.weg]
        elif panne.art == "veraltet":
            zeilen = [*map(_zeile, lauf.griffe), "assert a.veraltet() == []"]
        elif panne.art == "doppelt":
            zeilen = [*map(_zeile, lauf.griffe), "texte = a.texte()"]
            zeilen += [f"assert texte.count({_literal(t)}) == {soll}" for t, soll, _ in panne.zahlen[:3]]
        elif panne.weg:
            zeilen = [f"a.{g.tu}({g.werte})" for g in lauf.griffe]
            zeilen += [f"assert any({_literal(t)} in t for t in a.texte())" for t in panne.weg]
        tests.append(f"\n\ndef test_{NAMEN[panne.art]}{f'_{i}' if len(panne.laeufe) > 1 else ''}():\n"
                     f"    with app({', '.join(wie)}) as a:\n" + "".join(f"        {z}\n" for z in zeilen))
    text = "".join(tests)
    if re.search(r"\bLANG\b", text):
        oben = f'\nSATZ = "{SATZ}"\nLANG = f"{{SATZ}} {{SATZ}}"\n' + oben
    return (kopf + ("from datetime import date\n\n" if " date(" in text else "") + "from flutterbruecke import app\n"
            + oben + (VERSUCHE if "versuche(" in text else "") + text)
