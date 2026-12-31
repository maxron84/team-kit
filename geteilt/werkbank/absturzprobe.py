"""Welle S90 (Kit-BL-627, Kit-BL-629): Das Kit ruft jede Seite selbst auf und findet, womit sie abstürzt.

DER ANLASS (2026-12-27, Handabnahme und Frank-Fix in `Feld N`)
    Der Owner fand drei Fehler, die keine Prüfrolle gemeldet hatte, darunter: Eine sehr große Zahl ließ eine Seite
    abstürzen, und ohne die Datenbank zeigte eine Seite nur HTTP ERROR 500. Frank behob beides in elf Minuten, aber nur
    für das gemeldete Beispiel: Dieselbe Zahl mit Minus stürzte danach immer noch ab, und die zweite Seite ohne
    Datenbank ebenso. Beim Nachstellen verlor der Berater rund vier Minuten mit eigenen Skripten, eines davon an der
    Datenbank des Owners.

WAS DER OWNER SAGTE
    „Vor allem was erheblich Verzögerungen wie heute angeht, und allgemeine unnötige Verzögerungen, das ist selbstredend
    zu beheben.“ Und am 2026-12-27: „Ohne weitere Nachfrage einschließlich update alles abarbeiten, so dass ich dann
    sofort im Projekt weitermachen kann.“

    Welle S91 (Kit-BL-640): In der Handabnahme davor lehnte eine Seite eine Zahl ab, weil der Punkt der Tausender
    fehlte. Keine Rolle hatte es gemeldet, denn abgestürzt war nichts.

WAS DAS MODUL TUT, ohne Modell, in einer Kopie, mit Datenbanken zum Wegwerfen
    probe: jede Seite unter src/ öffnen, ihre Verweise und Formulare lesen, jedes Formular richtig ausfüllen und dann
        ein Feld nach dem anderen mit einem extremen Wert; dazu jede Seite und jedes Formular ohne Datenbank. Ein
        Absturz ist, was PHP als Fatal error meldet: Der Mensch sieht nur HTTP ERROR 500. Seit Welle S91 bekommt
        ein Feld für Beträge dazu dieselbe Zahl in jeder üblichen Schreibweise (WEISEN): Nimmt die Seite eine an und
        eine andere nicht, oder speichert sie etwas anderes, ist auch das ein Fund. Nur ihn prüft das Modell gegen den
        Auftrag gegen (sweep.gegenprobe), denn der kann eine Schreibweise ausschließen.
    melden: je Ursache ein Fund im Beutebuch mit dem Test, den das Kit selbst schreibt (Reproducer), für Frank. Harry
        beginnt damit, und nach einem Frank-Fix läuft es noch einmal: Was dann noch abstürzt, behebt Frank gleich mit.
    seite_main: das Verb werkbank.py seite, mit dem der Berater einen gemeldeten Fehler in Sekunden nachstellt.

    Eine App in Flutter bedient seit Welle S93 (Kit-BL-657) appprobe.py, eine Seite in JavaScript seit Welle S105
    (Kit-BL-722) seitenprobe.py; das Melden, harry, nach_fix und das Verb absturzprobe hier gelten für alle.
    Welle S105 (Kit-BL-719): Leitet eine Seite mit einem Text weiter (/index.php?meldung=…), den die Zielseite nirgends
    liest, sieht der Mensch ihn nie; auch das ist ein Fund (_verloren). Welle S107 (Kit-BL-733): Ebenso eine Seite, zu
    der von der Startseite aus kein Verweis und kein Knopf führt (_ohne_zugang): Niemand findet sie.
    Welle S123 (Kit-BL-780): Das Verb absturzprobe nennt zu jedem Fund die Zeile Probe: <Titel>. Schreibt der Berater
    sie in frankfix.md, behebt Frank ihn mit dem Test, den das Kit schon hat (frankfix.Probe). Vorher galt der Test nur
    bei Harry und nach einem Fix; meldete der Mensch dasselbe, schrieb das Modell einen eigenen.

GRENZEN
    Nur Projekte in PHP, JavaScript und Flutter. Anmeldung und Datei-Upload kennt die Probe nicht. Eine Seite, die ein Programm
    startet, eine Mail schickt oder einen Dienst im Netz fragt, ruft sie nicht auf (draussen): Das finge die Kopie nicht
    auf. Sie läuft höchstens ZEIT_S Sekunden und legt höchstens HOECHSTENS Funde an; ein Fund, den der Mensch auf
    überholt setzte, kommt nicht wieder.
"""
import contextlib
import difflib
import itertools
import os
import posixpath
import re
import shlex
import sys
import textwrap
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import date
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

import altbestand
import appprobe
import bausteine
import kitpfade
import phpteile
import seitenprobe
import selbstpruefung
import wege

ZEIT_S = 90
FRIST_S = 20  # so lange darf eine Seite brauchen
HOECHSTENS = 5
PROBE = "Probe:"  # Welle S123 (Kit-BL-780): so nennt frankfix.md einen Fund der Probe
FAELLE = 8  # so viele Werte zeigt der Test eines Funds
NEBENHER = min(12, max(2, (os.cpu_count() or 2) - 2))
ZAHLEN = ("0", "-1", "30000000", "-30000000", "3000000000", "-3000000000", "9" * 20, "-" + "9" * 20, "0,001", "1e9")
TEXTE = ("", "abc", "<b>'\"&;--</b>", "Grüße 🎉", "x" * 300, "x" * 70000)
TAGE = ("2026-02-30", "0000-00-00", "0001-01-01", "9999-12-31", "25:99")
VERWEISE = ("", "0", "-1", "abc", "9" * 20)
FEHLT, LISTE = "(das Feld fehlt)", "(eine Liste statt eines Werts)"
TEXTE_FASSEN = {"tinytext": 255, "text": 65535}
WEISEN = ("1234", "1234,00", "1.234,00")  # dieselbe Zahl, wie Menschen sie tippen; die erste angenommene ist das Muster
_BETRAG = re.compile(r"-?[\d.]+,\d\d")  # ein Feld, das so einen Wert annimmt, ist eins für Beträge
_ZEITSTEMPEL = re.compile(r"\d{4}-\d\d-\d\d[ T]\d\d:\d\d(:\d\d(\.\d+)?)?")
FREI = ("text", "search", "number", "date", "month", "week", "time", "datetime-local", "email", "url", "tel",
        "password", "textarea", "range", "color")
KEINE_DB = "Die Datenbank ist nicht erreichbar."
_LADEN = re.compile(r"""(?:require|include)(?:_once)?\s*\(?\s*(?:__DIR__\s*\.\s*)?['"]([^'"]+)['"]""")
# Was außerhalb der Kopie ankommt, gelesen in der Maske von phpteile: ein Programm, eine Mail, ein Dienst
_DRAUSSEN = re.compile(r"(?<![\w$>:])(?:exec|shell_exec|system|passthru|popen|proc_open|pcntl_exec|mail|mb_send_mail|"
                       r"curl_exec|curl_multi_exec|p?fsockopen|stream_socket_client|ftp_(?:ssl_)?connect)\s*\(|"
                       r"\bnew\s+\\?SoapClient\b|`", re.IGNORECASE)
_HOLEN = re.compile(r"(?<![\w$>:])(?:file_get_contents|fopen|readfile|file|copy|get_headers|simplexml_load_file)\s*\(",
                    re.IGNORECASE)
# Welle S105 (Kit-BL-719): header('Location: /index.php?meldung=' . rawurlencode('Gelöscht.'), true, 303);
_WEITER = re.compile(r"""(?<![\w$>:])header\s*\(\s*['"]Location:\s*(?P<ziel>[^?'"\s]*)\?(?P<rest>[^;]*);""",
                     re.IGNORECASE)
_MITGIBT = re.compile(r"""(?:^|&)(?P<name>[\w-]+)=(?:['"]\s*\.\s*(?:raw)?urlencode\s*\(\s*"""
                      r"""(?:(?P<q>['"])(?P<text>.*?)(?P=q)|(?P<wert>\$[^()]*))\s*\)|(?P<fest>[^&'"$]+))""",
                      re.IGNORECASE)
_MELDUNG = re.compile(r"meldung|hinweis|nachricht|text|info", re.IGNORECASE)
STEHT_DA = "Das steht hier."
LOESCHT = "löscht schon, wenn jemand die Adresse öffnet"
START = "/index.php"
# Welle S107 (Kit-BL-733): Was der Mensch als Seite sieht; Seiten, die mit Absicht nur ihre Adresse hat; und der Satz im
# Auftrag, der sagt, dass es so sein soll
_ANSICHT = re.compile(r"<!doctype\s+html|<html\b|<body\b|<h1\b|<form\b", re.IGNORECASE)
_NUR_ADRESSE = re.compile(r"\d{3}$|fehler|error|install|setup|einricht", re.IGNORECASE)
_SO_GEWOLLT = re.compile(r"(?:kein\w*|ohne|nicht) (?:Verweis|Link|verlinkt)|(?:nur|direkt) über (?:ihre|die) Adresse"
                         r"|Adresse (?:ein|von Hand)", re.IGNORECASE)
_FATAL = re.compile(r"PHP (?:Fatal|Parse|Core|Compile) error:\s+(?:Uncaught (?P<klasse>[\w\\]+): )?(?P<text>.*?) in "
                    r"(?P<datei>/[^\s:]+)(?::| on line )(?P<zeile>\d+)", re.DOTALL)


# --- Was auf einer Seite steht ---------------------------------------------------------------------------------------

@dataclass
class Feld:
    name: str
    art: str
    wert: str = ""
    auswahl: list = field(default_factory=list)

    @property
    def frei(self):
        """Ob der Mensch hier selbst etwas eintippt."""
        return self.art in FREI


@dataclass
class Formular:
    pfad: str  # wohin es geht, mit seiner Abfrage
    post: bool
    felder: list

    @property
    def schluessel(self):
        teil = urllib.parse.urlsplit(self.pfad)
        return (teil.path, tuple(sorted(k for k, _ in urllib.parse.parse_qsl(teil.query, True))), self.post,
                tuple(f.name for f in self.felder))


class _Leser(HTMLParser):
    """Verweise und Formulare einer Seite, dazu ihr sichtbarer Text."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.verweise, self.formulare, self.text = [], [], []
        self._form = self._auswahl = self._textfeld = None
        self._still = 0

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag in ("script", "style", "title"):
            self._still += 1
        if tag == "a" and a.get("href"):
            self.verweise.append(a["href"])
        elif tag == "form":
            self._form = {"action": a.get("action", ""), "post": a.get("method", "get").lower() == "post", "felder": []}
        elif self._form is not None and a.get("name") and tag in ("input", "textarea", "select", "button"):
            art = {"textarea": "textarea", "select": "select"}.get(tag, a.get("type", "submit" if tag == "button"
                                                                              else "text").lower())
            f = Feld(a["name"], art, a.get("value", ""))
            if art in ("radio", "checkbox"):
                f.wert = f.wert or "on"
                if any(x.name == f.name for x in self._form["felder"]):
                    return
            self._form["felder"].append(f)
            self._auswahl = f if tag == "select" else self._auswahl
            self._textfeld = f if tag == "textarea" else self._textfeld
        elif tag == "option" and self._auswahl is not None:
            self._auswahl.auswahl.append(a.get("value", ""))
            if "selected" in a:
                self._auswahl.wert = a.get("value", "")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "title"):
            self._still = max(0, self._still - 1)
        elif tag == "form" and self._form is not None:
            self.formulare.append(self._form)
            self._form = None
        elif tag == "select":
            self._auswahl = None
        elif tag == "textarea":
            self._textfeld = None

    def handle_data(self, data):
        if self._textfeld is not None:
            self._textfeld.wert += data
        elif not self._still and data.strip():
            self.text.append(" ".join(data.split()))


def lesen(html):
    leser = _Leser()
    leser.feed(html)
    leser.close()
    return leser


# --- Die Seiten des Projekts -----------------------------------------------------------------------------------------

def _dateien(ort):
    src = Path(ort) / kitpfade.produktivcode()
    return {p.resolve(): altbestand._lesen(p) for p in sorted(src.rglob("*.php"))}


def _laedt(pfad, text):
    return {(pfad.parent / m.lstrip("/")).resolve() for m in _LADEN.findall(text)}


def seiten(ort):
    """Die Seiten unter src/ als Pfade im Browser (/index.php): jede Datei mit HTML oder Anweisungen, die keine andere
    lädt."""
    alle = _dateien(ort)
    geladen = {g for p, t in alle.items() for g in _laedt(p, t)}
    src = (Path(ort) / kitpfade.produktivcode()).resolve()
    return ["/" + p.relative_to(src).as_posix() for p, t in alle.items() if p not in geladen and phpteile.ist_seite(t)]


def geladen(ort, seite):
    """Die Dateien, die eine Seite lädt, auch über andere, relativ zur Wurzel; die Seite selbst zuerst."""
    alle, wurzel = _dateien(ort), Path(ort).resolve()
    erste = (wurzel / kitpfade.produktivcode() / seite.lstrip("/")).resolve()
    offen, gesehen = [erste], []
    while offen:
        p = offen.pop(0)
        if p in gesehen or p not in alle:
            continue
        gesehen.append(p)
        offen += sorted(_laedt(p, alle[p]))
    return [p.relative_to(wurzel).as_posix() for p in gesehen]


def _verloren(ort, vorhanden):
    """Welle S105 (Kit-BL-719): Eine Seite leitet mit einem Text weiter, und die Zielseite liest ihn nirgends. Je
    Zielseite und Angabe einmal; nur Text für Menschen, denn ein Kürzel wie ?ok=1 sagt nicht, was dort stehen soll."""
    ergebnis = {}
    for von in vorhanden:
        text = altbestand._lesen(Path(ort) / kitpfade.produktivcode() / von.lstrip("/"))
        for m in _WEITER.finditer(text):
            seite = posixpath.normpath(posixpath.join(posixpath.dirname(von), m["ziel"] or posixpath.basename(von)))
            seite = "/index.php" if seite == "/" else seite
            if seite not in vorhanden:
                continue
            ziel = "\n".join(altbestand._lesen(Path(ort) / d) for d in geladen(ort, seite))
            for g in _MITGIBT.finditer(m["rest"]):
                name, wert = g["name"], g["text"] or urllib.parse.unquote_plus(g["fest"] or "")
                mensch = " " in wert or wert[-1:] in ("!", ".") if wert else _MELDUNG.search(name)
                # class="meldung" im HTML liest nichts: Dahinter steht kein =
                if mensch and not re.search(rf"""(?<!=)['"]{re.escape(name)}['"]|_GET\s*(?:\)|as\b)|QUERY_STRING""",
                                            ziel):
                    wert = STEHT_DA if not wert or re.search(r"""[$<>&'"{}\\]""", wert) else wert
                    fall = Fall(f"{seite}?{name}={urllib.parse.quote(wert)}", None, name, wert)
                    ergebnis.setdefault((seite, name), Absturz("verloren", seite, ("", "", "", 0), [fall], muster=von))
    return list(ergebnis.values())


def _nennt(text, seite):
    """Ob ein Quelltext eine Seite nennt: ihren Dateinamen, ihren Namen ohne .php zwischen Anführungszeichen (eine Liste
    von Verweisen) oder bei der index.php eines Ordners den Ordner."""
    ordner, _, datei = seite.rpartition("/")
    stamm = datei.removesuffix(".php")
    muster = rf"(?<![\w-]){re.escape(stamm)}\.php\b|['\"/]{re.escape(stamm)}['\"?]"
    if stamm == "index":
        muster = (rf"{re.escape(ordner.rsplit('/', 1)[-1])}/(?:index\.php|['\"?])" if ordner else
                  r"(?<![\w/-])/?index\.php\b")
    return re.search(muster, text) is not None


def _ohne_zugang(ort, alle):
    """Welle S107 (Kit-BL-733): die Seiten, zu denen von der Startseite aus nichts führt, auch nicht über andere Seiten.
    In der Sprachrunde gab es „Neues Rezept“, und kein Verweis führte hin: Alle Tests riefen die Seite selbst auf. Was
    eine Seite nur im Quelltext nennt, zählt als Weg; eine Seite ohne HTML, eine Fehlerseite und eine, die der Auftrag
    ohne Verweis will, ist kein Fund. Fehlt der Zugang zu mehreren, die einander nennen, ist es einer."""
    src = Path(ort) / kitpfade.produktivcode()
    skripte = "".join(altbestand._lesen(p) for p in sorted(src.rglob("*.js")))
    texte = {s: skripte + "\n".join(altbestand._lesen(Path(ort) / d) for d in geladen(ort, s)) for s in alle}
    start = START if START in texte else ""
    if start and not _ANSICHT.search(texte[start]):  # sie leitet nur weiter
        ziele = [s for s in alle if s != start and _nennt(texte[start], s)]
        start = ziele[0] if len(ziele) == 1 else ""
    if not start:
        return []

    def erreicht(da):
        offen = list(da)
        while offen:
            text = texte[offen.pop()]
            neu = [s for s in alle if s not in da and _nennt(text, s)]
            da |= set(neu)
            offen += neu
        return da
    da, ergebnis = erreicht({start}), []
    auftraege = "\n".join(map(altbestand._lesen, sorted((Path(ort) / "plans").rglob("auftrag.md")))).splitlines()
    fehlt_ = [s for s in alle if s not in da and _ANSICHT.search(texte[s])
              and not _NUR_ADRESSE.search(s.rsplit("/", 1)[-1].removesuffix(".php"))
              and not any(_SO_GEWOLLT.search(z) and _nennt(z, s) for z in auftraege)]
    # die zuerst, die keine andere nennt: Mit ihr sind oft auch die übrigen da
    for s in sorted(fehlt_, key=lambda s: any(_nennt(texte[x], s) for x in fehlt_ if x != s)):
        if s not in da:
            da = erreicht(da | {s})
            name = re.search(r"<h1[^>]*>\s*([^<{$]+?)\s*</h1>|<title>\s*([^<{$]+?)\s*</title>", texte[s])
            ergebnis.append(Absturz("zugang", s, ("", "", "", 0), [Fall(s)], muster=start,
                                    satz=unescape(next(filter(None, name.groups()))) if name else ""))
    return ergebnis


def gehalten(wurzel, a):
    """Ob ein vorhandener Test die Adresse, die schon beim Öffnen löscht, selbst so aufruft (Welle S107, Kit-BL-733).
    Dann hält er daran fest: plan stellte sie um, und bestand_vorab nahm es wegen des Tests wieder zurück."""
    if getattr(a, "art", "") != "adresse":
        return False
    seite, felder = re.escape(a.seite), "|".join(map(re.escape, re.split(r", | und ", a.faelle[0].feld)))
    ruf = re.compile(rf"""["']{seite}\?[^"']*\b(?:{felder})=|"""
                     rf"""["']{seite}["']\s*,\s*get\s*=\s*\{{[^}}]*["'](?:{felder})["']""")
    return any(ruf.search(altbestand._lesen(p)) for p in sorted((Path(wurzel) / "tests").rglob("test_*.py")))


def draussen(ort, seite):
    """Ob eine Seite etwas anstößt, das außerhalb der Kopie ankommt: ein Programm, eine Mail, einen Dienst im Netz."""
    for datei in geladen(ort, seite):
        text = altbestand._lesen(Path(ort) / datei)
        try:
            maske, ketten = phpteile.maske(text), phpteile.zeichenketten(text)
        except phpteile.TeilFalsch:
            continue
        if _DRAUSSEN.search(maske) or (_HOLEN.search(maske)
                                       and any(re.match(r"\s*(?:https?|ftp)://", k) for k in ketten)):
            return True
    return False


# --- Ein Aufruf und sein Absturz --------------------------------------------------------------------------------------

@dataclass
class Fall:
    """Ein Aufruf: vorher (Aufrufe, die Daten anlegen), pfad mit Abfrage, post oder None, das Feld mit dem Wert, um den
    es geht, und danach: die Seite, die nach diesem Aufruf abstürzt."""
    pfad: str
    post: dict | None = None
    feld: str = ""
    wert: str = ""
    frei: bool = False
    vorher: list = field(default_factory=list)
    danach: str = ""
    grund: tuple = ()  # (Klasse, Meldung, Datei, Zeile)
    status: int = 0


class Lauf:
    """Die Aufrufe einer Probe: die Brücke zu PHP mit der Kopie ort, der Weg zu den Tabellen, die Uhr."""

    def __init__(self, ort, zeit_s=ZEIT_S):
        self.ort, self.b, self.aufrufe = Path(ort).resolve(), altbestand.bruecke(ort), 0
        self.stumm = set()  # Seiten, die einmal nicht antworteten; noch einmal warten hieße, die Zeit zu verbrauchen
        self.b.FRIST_S = FRIST_S
        self.ende = time.monotonic() + zeit_s
        self.weg = None
        if altbestand._wege(self.ort):
            with self.b.datenbank() as db:
                self.weg = altbestand.weg(self.b, self.ort, db)

    @contextlib.contextmanager
    def datenbank(self, vorher=()):
        """Eine Datenbank mit den Tabellen des Projekts und dem, was die Aufrufe vorher anlegen; None ohne Tabellen."""
        if self.weg is None:
            yield None
            return
        with self.b.datenbank() as db:
            altbestand.gehen(self.b, self.weg, db)
            for pfad, post in vorher:
                self.ruf(pfad, post, db)
            yield db

    def ruf(self, pfad, post, db):
        """(Antwort oder None, Absturz oder None); ein Absturz ist (Klasse, Meldung, Datei, Zeile)."""
        if _seite(pfad) in self.stumm:
            return None, None
        self.aufrufe += 1
        try:
            return self.b.seite(pfad, post=post, db=db), None
        except self.b.PhpFehler as e:
            m = _FATAL.search("\n".join(e.meldungen))
            if m is None:
                return e.antwort, None  # eine Warnung: Der Mensch sieht die Seite
            datei = m["datei"].replace(f"{self.ort}/", "")
            return e.antwort, (m["klasse"] or "Fatal error", " ".join(m["text"].split()), datei, int(m["zeile"]))
        except (RuntimeError, OSError, ValueError):
            self.stumm.add(_seite(pfad))
            return None, None

    def alle(self, faelle, db):
        """Ruft jeden Fall auf, mehrere zugleich, und trägt Status und Absturz ein."""
        def einer(fall):
            if time.monotonic() > self.ende:
                return
            antwort, absturz = self.ruf(fall.pfad, fall.post, db)
            fall.status, fall.grund = antwort.status if antwort else 0, absturz or ()
        with ThreadPoolExecutor(NEBENHER) as gruppe:
            list(gruppe.map(einer, faelle))
        return faelle

    def zeilen(self, db):
        """Was in der Datenbank steht: je Tabelle ihre Zeilen."""
        return {} if db is None else {t: self.b.abfrage(db, f"SELECT * FROM `{t}`")
                                      for t in altbestand._tabellen(self.b, db)}


# --- Rundgang: Seiten, Verweise, Formulare ---------------------------------------------------------------------------

def _eigen(ziel, von, vorhanden):
    """Der Pfad eines Verweises oder Formulars, mit Abfrage, wenn er auf eine Seite des Projekts zeigt; sonst None."""
    teil = urllib.parse.urlsplit(urllib.parse.urljoin(f"http://x{von}", ziel or von))
    pfad = teil.path if not teil.path.endswith("/") else teil.path + "index.php"
    if teil.netloc != "x" or teil.scheme != "http" or pfad not in vorhanden:
        return None
    return pfad + (f"?{teil.query}" if teil.query else "")


def _formulare(seite, pfad, vorhanden):
    """Die Formulare einer gelesenen Seite, die an eine Seite des Projekts gehen, ohne die mit Datei-Upload."""
    ergebnis = []
    for f in seite.formulare:
        ziel = _eigen(f["action"], pfad, vorhanden)
        if ziel and f["felder"] and not any(x.art == "file" for x in f["felder"]):
            ergebnis.append(Formular(ziel, f["post"], f["felder"]))
    return ergebnis


def rundgang(lauf, db, vorhanden):
    """Öffnet jede Seite und folgt ihren Verweisen: (Fälle je geöffneter Seite, Formulare, alle Verweise)."""
    offen, gesehen, faelle, formulare, verweise = list(vorhanden), set(), [], {}, set()
    while offen and len(faelle) < 60:
        runde = []
        for pfad in offen:
            teil = urllib.parse.urlsplit(pfad)
            schluessel = (teil.path, tuple(sorted(k for k, _ in urllib.parse.parse_qsl(teil.query, True))))
            if schluessel not in gesehen:
                gesehen.add(schluessel)
                runde.append(pfad)
        offen = []
        with ThreadPoolExecutor(NEBENHER) as gruppe:
            antworten = list(gruppe.map(lambda p: lauf.ruf(p, None, db), runde))
        for pfad, (antwort, absturz) in zip(runde, antworten):
            faelle.append(Fall(pfad, grund=absturz or (), status=antwort.status if antwort else 0))
            if absturz or antwort is None:
                continue
            seite = lesen(antwort.html)
            ziele = [z for z in (_eigen(v, pfad, vorhanden) for v in seite.verweise) if z]
            offen += ziele
            verweise.update(ziele)
            for f in _formulare(seite, pfad, vorhanden):
                formulare.setdefault(f.schluessel, f)
    return faelle, formulare, verweise


def _aufruf(formular, werte):
    """(Pfad, post) für ein Formular mit diesen Werten (Liste von Paaren)."""
    if formular.post:
        return formular.pfad, dict(werte)
    ohne = formular.pfad.split("?")[0]
    return ohne + "?" + urllib.parse.urlencode(werte), None


def _kandidaten(feld):
    """Übliche Werte für ein Feld, der wahrscheinlichste zuerst."""
    heute = date.today().isoformat()
    fest = {"date": heute, "month": heute[:7], "time": "10:30", "datetime-local": f"{heute}T10:30", "week": "2026-W10",
            "email": "test@example.org", "url": "https://example.org/", "color": "#336699", "number": "7", "range": "7"}
    if feld.art == "select":
        return [feld.wert or next((w for w in feld.auswahl if w), "")]
    if not feld.frei:
        return [feld.wert]
    if feld.wert.strip():
        return [feld.wert.strip()]
    if feld.art in fest:
        return [fest[feld.art]]
    if re.search(r"betrag|summe|preis|cent|euro|kosten|anzahl|menge|zahl|nummer|jahr|tage|stunden|minuten|grenze",
                 feld.name, re.IGNORECASE):
        return ["12,34", "7", "Test"]
    if re.search(r"datum|tag|date", feld.name, re.IGNORECASE):
        return [heute, "Test", "7"]
    return ["Test", "7", "12,34", heute, "10:30", "test@example.org"]


def richtig(lauf, formular, vorher):
    """Die Werte, mit denen das Formular durchgeht (weiterleitet oder etwas speichert), und ob es dabei Zeilen anlegt:
    (Werte als Liste von Paaren, angenommen, legt an)."""
    listen = [_kandidaten(f) for f in formular.felder]
    wahlen = sorted(itertools.islice(itertools.product(*(list(enumerate(x)) for x in listen)), 400),
                    key=lambda w: sum(i for i, _ in w))[:48]
    versuche = [[(f.name, w) for f, (_, w) in zip(formular.felder, wahl)] for wahl in wahlen]

    def einer(werte):
        if time.monotonic() > lauf.ende:
            return False, False
        with lauf.datenbank(vorher) as db:
            davor = lauf.zeilen(db)
            antwort, absturz = lauf.ruf(*_aufruf(formular, werte), db)
            danach = lauf.zeilen(db)
        gut = antwort is not None and not absturz and (300 <= antwort.status < 400
                                                       or (antwort.status < 300 and davor != danach))
        return gut, sum(map(len, danach.values())) > sum(map(len, davor.values()))
    # meist stimmt gleich der erste; die übrigen mehrere zugleich
    for gruppe in [versuche[:1]] + [versuche[k:k + NEBENHER] for k in range(1, len(versuche), NEBENHER)]:
        with ThreadPoolExecutor(NEBENHER) as faeden:
            for werte, (gut, neu) in zip(gruppe, faeden.map(einer, gruppe)):
                if gut:
                    return werte, True, neu
    return versuche[0], False, False


def _mit(werte, name, wert):
    """Die Werte mit einem anderen für name: fehlt er, als Liste oder als Text."""
    if wert == FEHLT:
        return [(n, w) for n, w in werte if n != name]
    if wert == LISTE:
        return [(f"{n}[]", "x") if n == name else (n, w) for n, w in werte]
    return [(n, wert if n == name else w) for n, w in werte]


def faelle_formular(formular, werte, vorher):
    """Je Feld ein Fall mit jedem extremen Wert, die übrigen Felder richtig."""
    faelle = []
    for f in formular.felder:
        for wert in (*ZAHLEN, *TEXTE, *TAGE) if f.frei else VERWEISE:
            pfad, post = _aufruf(formular, _mit(werte, f.name, wert))
            faelle.append(Fall(pfad, post, f.name, wert, f.frei, list(vorher)))
        for wert in (FEHLT, LISTE):
            pfad, post = _aufruf(formular, _mit(werte, f.name, wert))
            faelle.append(Fall(pfad, post, f.name, wert, False, list(vorher)))
    return faelle


def faelle_verweis(pfad, vorher):
    """Je Angabe hinter dem ? eines Verweises die Werte aus VERWEISE, dazu ohne sie."""
    ohne, _, abfrage = pfad.partition("?")
    werte = urllib.parse.parse_qsl(abfrage, True)
    faelle = []
    for name, _ in werte:
        for wert in (*VERWEISE, FEHLT, LISTE):
            rest = urllib.parse.urlencode(_mit(werte, name, wert))
            faelle.append(Fall(ohne + (f"?{rest}" if rest else ""), None, name, wert, False, list(vorher)))
    return faelle


# --- Die Probe -------------------------------------------------------------------------------------------------------

@dataclass
class Absturz:
    """Eine Ursache: art (oeffnen, eingabe, verweis, danach, ohne-db; ohne Absturz seit Welle S91 schreibweise und seit
    S105 verloren und adresse, seit S107 zugang), die Seite, die abstürzt, der Grund und die Fälle, die ihn zeigen."""
    art: str
    seite: str
    grund: tuple
    faelle: list
    abgelehnt: int = 422  # der Status, mit dem die Seite andere falsche Eingaben ablehnt
    satz: str = KEINE_DB
    streng: bool = False  # das Formular leitet weiter, wenn es stimmt: Dann zeigt es sonst eine Meldung
    speichert: bool = False  # und legt dabei Zeilen an
    muster: str = ""  # schreibweise: die Zahl, wie die Seite sie annimmt; verloren: die Seite, die weiterleitet;
    # zugang: die Startseite
    still: bool = False  # schreibweise: Sie nimmt die andere an, speichert aber etwas anderes

    anlegen: str = ""  # die Zeile, mit der ein Test die Tabellen anlegt
    dateien: list = field(default_factory=list)  # wo der Fix hingehört
    grenze: str = ""  # was die Spalte fasst

    @property
    def seiten(self):
        """Die Seiten, die abstürzen, jede einmal."""
        return [self.seite] if self.art == "danach" else list(dict.fromkeys(_seite(f.pfad) for f in self.faelle))

    @property
    def schwer(self):
        fest = {"oeffnen": 0, "danach": 1, "ohne-db": 3, "schreibweise": 1 if self.still else 3, "verloren": 3,
                "adresse": 1, "zugang": 1}
        return fest.get(self.art, 2 if any(f.frei for f in self.faelle) else 4)

    @property
    def schweregrad(self):
        return ("kritisch", "hoch", "mittel", "mittel", "klein")[self.schwer]


def _ursache(fall):
    """Der Grund ohne die Werte, die geschickt wurden: Zwei Fälle mit derselben Ursache sind ein Fund."""
    klasse, text, datei, _ = fall.grund
    if len(fall.wert) > 1:
        text = text.replace(fall.wert, "…")
    return klasse, re.sub(r"\d+", "#", text)[:200], datei


def _seite(pfad):
    return pfad.split("?")[0]


def _gruppen(faelle):
    """Die Fälle je Ursache: derselbe Grund ohne die geschickten Werte, oder dasselbe Feld an derselben Stelle im Code
    (ein Datum, das sich nicht lesen lässt, nennt in jeder Meldung etwas anderes)."""
    gruppen = []
    for f in faelle:
        seite = _seite(f.pfad)
        marken = {(seite, *_ursache(f)), (seite, f.grund[0], *f.grund[2:], f.feld)}
        dieselben = [g for g in gruppen if g[0] & marken]
        gruppen = [g for g in gruppen if not g[0] & marken]
        gruppen.append((marken.union(*(g[0] for g in dieselben)), [x for g in dieselben for x in g[1]] + [f]))
    return [liste for _, liste in gruppen]


def probe(wurzel, zeit_s=ZEIT_S, stufen=None):
    """(Abstürze, die schwersten zuerst; ein Satz zum Lauf). In einer Kopie des Arbeitsbaums. stufen (planer._stufen,
    Kit-BL-718): die Vorlagen eines Plans, den noch niemand gebaut hat; sie stehen in der Kopie."""
    with bausteine.kopie(wurzel) as ort:
        grund = selbstpruefung._vorlagen_einsetzen(ort, stufen or ())
        if grund:
            return [], f"Absturzprobe: {appprobe.NICHT}, {grund}"
        alle = seiten(ort)
        vorhanden = [s for s in alle if not draussen(ort, s)]
        ohne = (f"; nicht aufgerufen, weil dort ein Programm startet, eine Mail abgeht oder ein Dienst gefragt wird: "
                f"{_und([s for s in alle if s not in vorhanden])}" if len(vorhanden) < len(alle) else "")
        if not vorhanden:
            return [], "Absturzprobe: keine Seite unter src/" + ohne
        beginn, lauf = time.monotonic(), Lauf(ort, zeit_s)
        vorher, formulare, seiten_, verweise = [], {}, {}, set()
        for _ in range(3):  # was ein Formular anlegt, bringt neue Verweise und Formulare
            with lauf.datenbank(vorher) as db:
                faelle, gefunden, ziele = rundgang(lauf, db, vorhanden)
            verweise |= ziele
            for f in faelle:  # zuerst mit leeren Tabellen, danach mit dem, was die Formulare anlegten
                f.vorher = list(vorher)
                if f.pfad not in seiten_ or (f.grund and not seiten_[f.pfad].grund):
                    seiten_[f.pfad] = f
            neue = {k: f for k, f in gefunden.items() if k not in formulare}
            if not neue:
                break
            for k, f in neue.items():
                werte, gut, legt_an = richtig(lauf, f, vorher)
                formulare[k] = (f, werte, gut, legt_an, list(vorher))
                if gut and legt_an:
                    vorher.append(_aufruf(f, werte))
        # eine Seite, auf die nur Verweise mit Angabe zeigen (/aendern.php?id=1), öffnet niemand ohne sie
        nur_mit = {_seite(z) for z in verweise if "?" in z} - verweise
        for s in nur_mit:
            seiten_.pop(s, None)
        abstuerze = _eingaben(lauf, formulare, seiten_, vorher, [s for s in vorhanden if s not in nur_mit])
        if lauf.weg is not None:
            abstuerze += _ohne_datenbank(lauf, formulare, seiten_)
        abstuerze, weisen, verloren = _einmal(abstuerze), _schreibweisen(lauf, formulare), _verloren(ort, vorhanden)
        adressen = _adressen(lauf, formulare, seiten_, vorher) if stufen else []
        zugang = _ohne_zugang(ort, alle)
        for a in abstuerze + weisen + verloren + adressen + zugang:
            a.anlegen, a.dateien, a.grenze = _anlegen(ort, lauf.weg), _dateien_des_fixes(ort, a), _grenze(lauf, a)
        satz = (f"Absturzprobe: {len(vorhanden)} {'Seite' if len(vorhanden) == 1 else 'Seiten'}, {len(formulare)} "
                f"{'Formular' if len(formulare) == 1 else 'Formulare'}, {lauf.aufrufe} Aufrufe in "
                f"{round(time.monotonic() - beginn)} s, "
                + (f"{len(abstuerze)} {'Ursache' if len(abstuerze) == 1 else 'Ursachen'} für einen Absturz" if abstuerze
                   else "kein Absturz")
                + (f"; dieselbe Zahl gilt nicht in jeder üblichen Schreibweise: "
                   f"{_und([f'{a.seite}, {a.faelle[0].feld}' for a in weisen])}" if weisen else "")
                + (f"; diesen Text sieht niemand: {_und([f'{a.seite}, {a.faelle[0].feld}' for a in verloren])}"
                   if verloren else "")
                + (f"; schon das Öffnen dieser Adresse löscht: {_und([a.faelle[0].pfad for a in adressen])}"
                   if adressen else "")
                + (f"; dorthin führt kein Verweis: {_und([a.seite for a in zugang])}" if zugang else ""))
        if lauf.stumm:
            satz += f"; ohne Antwort in {FRIST_S} s: {_und(sorted(lauf.stumm))}, dort ist der Rest nicht geprüft"
        if time.monotonic() > lauf.ende:
            satz += f"; nach {zeit_s} s beendet, der Rest ist nicht geprüft"
        return abstuerze + weisen + verloren + adressen + zugang, satz + ohne


def _einmal(abstuerze):
    """Je Seite, Stelle im Code und Feld einmal, die schwersten zuerst; stürzt eine Seite schon beim Öffnen ab, sind
    ihre Eingaben mit derselben Stelle derselbe Fund."""
    gesehen, ergebnis = set(), []
    for a in sorted(abstuerze, key=lambda a: a.schwer):
        stelle = (a.seite, a.grund[0], *a.grund[2:])
        k = (*stelle, *sorted({f.feld for f in a.faelle}))
        if a.art != "ohne-db" and ((*stelle, "") in gesehen or k in gesehen):
            continue
        gesehen.add(k)
        gleich = next((b for b in ergebnis if _gleiche_ursache(a, b)), None)
        if gleich is None:
            ergebnis.append(a)
        else:
            gleich.faelle = gleich.faelle[:FAELLE // 2] + a.faelle[:FAELLE // 2]
            gleich.streng, gleich.speichert = gleich.streng and a.streng, gleich.speichert or a.speichert
    return ergebnis


def _gleiche_ursache(a, b):
    """Zwei Seiten, eine Ursache: dieselben Felder scheitern mit derselben Meldung in derselben Datei, etwa beim Anlegen
    und beim Ändern. Ein Fund mit den Fällen beider Seiten, denn eine Prüfung behebt beide."""
    return (a.art == b.art in ("eingabe", "verweis") and a.abgelehnt == b.abgelehnt
            and {f.feld for f in a.faelle} == {f.feld for f in b.faelle}
            and _ursache(a.faelle[0]) == _ursache(b.faelle[0]))


def _eingaben(lauf, formulare, seiten_, vorher, vorhanden):
    """Die Abstürze beim Öffnen, durch eine Eingabe, einen Verweis oder durch das, was eine Eingabe hinterlässt."""
    ergebnis = [Absturz("oeffnen", _seite(f.pfad), f.grund, [f]) for f in seiten_.values() if f.grund]
    gruppen = [(f, gut, legt_an, faelle_formular(f, werte, davor), davor)
               for f, werte, gut, legt_an, davor in formulare.values()]
    gruppen += [(None, False, False, faelle_verweis(p, vorher), vorher) for p in seiten_ if "?" in p]
    for formular, gut, legt_an, faelle, davor in gruppen:
        with lauf.datenbank(davor) as db:
            lauf.alle(faelle, db)
            spaeter = [f for f in lauf.alle([Fall(p) for p in vorhanden], db) if f.grund] if formular else []
        statusse = [f.status for f in faelle if not f.grund and f.status and not 300 <= f.status < 400]
        abgelehnt = max(set(statusse), key=statusse.count) if statusse else 422
        art = "eingabe" if formular and formular.post else "verweis"
        for liste in _gruppen([f for f in faelle if f.grund]):
            liste = _zeigen_wieder(lauf, _auswahl(liste))
            if liste:
                streng = art == "eingabe" and gut and all(f.frei for f in liste)
                ergebnis.append(Absturz(art, _seite(liste[0].pfad), liste[0].grund, liste, abgelehnt, streng=streng,
                                        speichert=streng and legt_an))
        ergebnis += _danach(lauf, [f for f in faelle if 200 <= f.status < 400 and not f.grund], spaeter)
    return ergebnis


def _auswahl(faelle):
    """Höchstens FAELLE Fälle: was der Mensch eintippen kann zuerst, je Feld gleich viele, kurze Werte vor langen."""
    je = {}
    for f in sorted(faelle, key=lambda f: (not f.frei, len(f.wert) > 100)):
        je.setdefault(f.feld, []).append(f)
    return [f for reihe in itertools.zip_longest(*je.values()) for f in reihe if f][:FAELLE]


def _zeigt(lauf, fall):
    """Ob der Fall in einer frischen Datenbank wieder abstürzt, zuerst ohne die Aufrufe vorher; danach steht in
    fall.vorher nur, was er braucht. Nach der Frist nicht mehr."""
    for vorher in ([], fall.vorher) if fall.vorher else ([],):
        if time.monotonic() > lauf.ende:
            return False
        with lauf.datenbank(vorher) as db:
            antwort, absturz = lauf.ruf(fall.pfad, fall.post, db)
            if fall.danach and not absturz:
                absturz = lauf.ruf(fall.danach, None, db)[1]
        if absturz:
            fall.vorher, fall.grund = list(vorher), absturz
            return True
    return False


def _zeigen_wieder(lauf, faelle):
    """Die Fälle, die _zeigt bestätigt, mehrere zugleich, jeder mit seiner Datenbank."""
    with ThreadPoolExecutor(NEBENHER) as gruppe:
        return [f for f, ja in zip(faelle, gruppe.map(lambda f: _zeigt(lauf, f), faelle)) if ja]


def _danach(lauf, angenommen, spaeter):
    """Stürzt eine Seite nach den Eingaben ab: welche der angenommenen es war, je Seite ein Absturz."""
    ergebnis = []
    for kaputt in spaeter:
        liste = _zeigen_wieder(lauf, [Fall(f.pfad, f.post, f.feld, f.wert, f.frei, f.vorher, kaputt.pfad)
                                      for f in angenommen])
        if liste:
            ergebnis.append(Absturz("danach", kaputt.pfad, liste[0].grund, _auswahl(liste)))
    return ergebnis


def _schreibweisen(lauf, formulare):
    """Welle S91 (Kit-BL-640): Jedes Feld für Beträge bekommt dieselbe Zahl in WEISEN, je in einer frischen Datenbank.
    Ein Fund je Feld, wenn die Seite eine Schreibweise annimmt und eine andere ablehnt oder als andere Zahl speichert;
    der stille Fehler geht vor. Lehnt sie alle ab, liegt es an der Zahl, etwa an einer Grenze, und es ist keiner."""
    ergebnis = []
    for formular, werte, gut, _, davor in formulare.values():
        felder = [f for f in formular.felder if f.frei and _BETRAG.fullmatch(dict(werte).get(f.name, ""))]
        for f in felder if gut and formular.post and lauf.weg is not None else ():
            faelle = [Fall(*_aufruf(formular, _mit(werte, f.name, w)), f.name, w, True, list(davor)) for w in WEISEN]

            def einer(fall):
                """Was danach in der Datenbank steht, ohne Zeitstempel; None, wenn die Seite den Wert ablehnt."""
                with lauf.datenbank(fall.vorher) as db:
                    vorher = lauf.zeilen(db)
                    antwort, absturz = lauf.ruf(fall.pfad, fall.post, db)
                    danach = lauf.zeilen(db)
                fall.status, fall.grund = antwort.status if antwort else 0, absturz or ()
                return None if danach == vorher else {
                    t: [{k: v for k, v in z.items() if not _ZEITSTEMPEL.fullmatch(str(v))} for z in zeilen_]
                    for t, zeilen_ in danach.items()}
            if time.monotonic() > lauf.ende:
                return ergebnis
            with ThreadPoolExecutor(len(WEISEN)) as gruppe:
                stand = list(gruppe.map(einer, faelle))
            muster = next((i for i, s in enumerate(stand) if s is not None), None)
            if muster is None or any(x.grund or not x.status for x in faelle):  # den Absturz meldet _eingaben
                continue
            still = [x for x, s in zip(faelle, stand) if s is not None and s != stand[muster]]
            falsch = still or [x for x, s in zip(faelle, stand) if s is None]
            if falsch:
                ergebnis.append(Absturz("schreibweise", _seite(formular.pfad), ("", "", "", 0), falsch,
                                        muster=WEISEN[muster], still=bool(still)))
    return ergebnis


def _adressen(lauf, formulare, seiten_, vorher):
    """Welle S105 (Kit-BL-721): die Adressen, bei denen schon das Öffnen etwas löscht, Verweise und Formulare mit GET,
    je Seite und Angaben einmal. In der Sprachrunde löschte /index.php?loeschen=1 ein Rezept, auch beim Neuladen. Nur
    für die Vorlagen eines Plans: Nach dem Bau halten die Tests der Stufe an der Adresse fest."""
    if lauf.weg is None or not vorher:
        return []
    adressen = sorted({p for p in seiten_ if "?" in p}
                      | {_aufruf(f, werte)[0] for f, werte, *_ in formulare.values() if not f.post})

    def loescht(pfad):
        if time.monotonic() > lauf.ende:
            return False
        with lauf.datenbank(vorher) as db:
            davor = lauf.zeilen(db)
            lauf.ruf(pfad, None, db)
            danach = lauf.zeilen(db)
        return any(len(danach.get(t, ())) < len(zeilen_) for t, zeilen_ in davor.items())
    with ThreadPoolExecutor(NEBENHER) as gruppe:
        treffer = [p for p, ja in zip(adressen, gruppe.map(loescht, adressen)) if ja]
    ergebnis = {}
    for pfad in treffer:
        angaben = urllib.parse.parse_qsl(pfad.partition("?")[2], True)
        fall = Fall(pfad, None, _und([n for n, _ in angaben]), angaben[-1][1], False, list(vorher))
        ergebnis.setdefault((_seite(pfad), fall.feld), Absturz("adresse", _seite(pfad), ("", "", "", 0), [fall]))
    return list(ergebnis.values())


def _ohne_datenbank(lauf, formulare, seiten_):
    """Jede Seite und jedes Formular, richtig ausgefüllt, ohne Datenbank: ein Absturz für alle, die abstürzen; satz ist,
    was eine andere Seite des Projekts dann schon sagt."""
    faelle = {}
    for pfad, post in [(p, None) for p in seiten_] + [_aufruf(f, werte) for f, werte, *_ in formulare.values()]:
        faelle.setdefault((_seite(pfad), post is None), Fall(pfad, post))
    faelle, satz = list(faelle.values()), KEINE_DB
    for f in faelle:
        antwort, absturz = lauf.ruf(f.pfad, f.post, None)
        f.grund = absturz or ()
        if antwort is not None and not absturz:
            m = re.search(r"[^.·]*Datenbank[^.·]*(?:nicht|kein)[^.·]*\.?", " · ".join(lesen(antwort.html).text))
            satz = m.group(0).strip() if m else satz
    kaputt = [f for f in faelle if f.grund and f.grund[0] == "PDOException"]
    erste = list(dict.fromkeys(_seite(f.pfad) for f in kaputt))[:HOECHSTENS]  # mehr trägt ein Fix nicht auf einmal
    kaputt = [f for f in kaputt if _seite(f.pfad) in erste]
    return [Absturz("ohne-db", _seite(kaputt[0].pfad), kaputt[0].grund, kaputt, satz=satz)] if kaputt else []


# --- Der Fund und sein Test ------------------------------------------------------------------------------------------

def _anlegen(ort, weg):
    """Der Aufruf, mit dem ein Test die Tabellen anlegt: schema_anlegen, wenn es das gibt, sonst der Weg der Probe."""
    if weg is None:
        return ""
    schema = next(([w] for ws in altbestand._wege(ort) for w in ws if w[1] == altbestand.ANLEGEN), weg)
    return "".join(f'        rufe("{d}", "{n}"{", DB" if mit_pdo else ""}, db=db)\n' for d, n, mit_pdo in schema)


def _dateien_des_fixes(ort, a):
    """Wo der Fix hingehört: ohne Datenbank die Seiten; bei einer Eingabe die Seite und die Prüfungen, die sie lädt
    (logik/); sonst die Seite mit allem, was sie lädt; nach einer Eingabe dazu die Seite der Eingabe."""
    if a.art in ("ohne-db", "verloren"):
        return list(dict.fromkeys(geladen(ort, _seite(f.pfad))[0] for f in a.faelle))
    if a.art == "zugang":  # die Startseite, dahinter, was sie an Verweisen lädt, etwa ein gemeinsamer Kopf
        erste, *weitere = geladen(ort, a.muster)
        return [erste] + [d for d in weitere if re.search(r"<a\s", altbestand._lesen(Path(ort) / d))]
    if a.art == "adresse":  # die Seite, die löscht, und jede, die dorthin verweist
        ziel = re.compile(rf"""(?:href|action)\s*=\s*["'][^"']*{re.escape(a.seite.rsplit("/", 1)[-1])}""")
        andere = [s for s in seiten(ort) if ziel.search(altbestand._lesen(Path(ort) / geladen(ort, s)[0]))]
        return list(dict.fromkeys(geladen(ort, s)[0] for s in [a.seite, *andere]
                                  if a.faelle[0].feld in altbestand._lesen(Path(ort) / geladen(ort, s)[0])))
    if a.art in ("eingabe", "schreibweise"):
        je = [geladen(ort, s) for s in a.seiten]
        return list(dict.fromkeys([d[0] for d in je] + [x for d in je for x in d[1:] if "/logik/" in x]))
    alle = list(dict.fromkeys(x for s in a.seiten for x in geladen(ort, s)))
    if a.art == "danach":
        eingabe = geladen(ort, _seite(a.faelle[0].pfad))
        return list(dict.fromkeys(eingabe[:1] + [d for d in eingabe[1:] if "/logik/" in d] + alle))
    return alle


def _grenze(lauf, a):
    """Was die Spalte fasst, an der es scheiterte, wenn MariaDB sie nennt; sonst leer."""
    m = re.search(r"for column '(\w+)'|column '(\w+)'", a.grund[1])
    if not m or lauf.weg is None:
        return ""
    with lauf.datenbank() as db:
        typen = lauf.b.abfrage(db, "SELECT table_name AS t, column_type AS typ FROM information_schema.columns WHERE "
                                   "table_schema = DATABASE() AND column_name = ?", m.group(1) or m.group(2))
    if len(typen) != 1:
        return ""
    typ, name = typen[0]["typ"].lower(), f"{typen[0]['t']}.{m.group(1) or m.group(2)}"
    art = re.match(r"[a-z]+", typ).group(0)
    if art in altbestand._GANZ:
        weite = 2 ** (8 * altbestand._GANZ[art])
        von, bis = (0, weite - 1) if "unsigned" in typ else (-weite // 2, weite // 2 - 1)
        return f"Die Spalte {name} ist {art.upper()} und fasst {von} bis {bis}."
    if art in TEXTE_FASSEN:  # Welle S105 (Kit-BL-718)
        return (f"Die Spalte {name} ist {art.upper()} und fasst {TEXTE_FASSEN[art]} Bytes (strlen), ein Umlaut zählt "
                "zwei.")
    laenge = re.search(r"\((\d+)\)", typ)
    return f"Die Spalte {name} fasst {laenge.group(1)} Zeichen." if art in ("varchar", "char") and laenge else ""


def _und(liste):
    liste = list(dict.fromkeys(liste))
    return liste[0] if len(liste) == 1 else ", ".join(liste[:-1]) + f" und {liste[-1]}"


def _zeige(wert):
    """Ein Wert für Menschen: lange als Länge."""
    return f"{len(wert)} Zeichen" if len(wert) > 60 else (wert or "(leer)")


def titel(a):
    felder = _und([f.feld for f in a.faelle]) if a.faelle[0].feld else ""
    namen, tut = _und(a.seiten), "stürzt" if len(a.seiten) == 1 else "stürzen"
    if a.art == "ohne-db":
        return f"Ohne Datenbank {tut} {namen} ab"
    if a.art == "verloren":
        return f"{namen} zeigt den Text nicht, mit dem {a.muster} weiterleitet: {felder}"
    if a.art == "adresse":
        return f"{namen} {LOESCHT}: {a.faelle[0].pfad}"
    if a.art == "zugang":
        return f"Zu {namen} führt kein Verweis und kein Knopf"
    if a.art == "schreibweise":
        werte = _und([f.wert for f in a.faelle])
        return (f"{namen} speichert {werte} im Feld {felder} als eine andere Zahl als {a.muster}" if a.still else
                f"{namen} lehnt im Feld {felder} {werte} ab, {a.muster} nicht")
    wert = f"Werten für {felder}" if a.faelle[0].frei or a.art == "eingabe" else f"Angaben für {felder} in der Adresse"
    return {"oeffnen": f"{namen} {tut} beim Öffnen ab",
            "danach": f"{namen} {tut} ab, wenn {felder} vorher einen extremen Wert bekam"
            }.get(a.art, f"{namen} {tut} bei manchen {wert} ab")


def _schritt(f):
    if f.post is None:
        return f"{f.pfad} öffnen" + (f" ({f.feld} = {_zeige(f.wert)})" if f.feld else "")
    return f"{_seite(f.pfad)} ausfüllen und abschicken: " + ", ".join(f"{k} = {_zeige(v)}" for k, v in f.post.items())


def fund(a):
    """Der Fund in der Form von sweep.block: was die Seite tut und was gelten muss."""
    if a.art == "schreibweise":
        return _fund_weisen(a)
    if a.art == "verloren":
        return _fund_verloren(a)
    if a.art == "adresse":
        return _fund_adresse(a)
    if a.art == "zugang":
        return _fund_zugang(a)
    f, seite, mehrere = a.faelle[0], _und(a.seiten), len(a.seiten) > 1 and a.art != "ohne-db"
    klasse, text, datei, zeile = a.grund
    schritte = [_schritt(Fall(p, post)) for p, post in f.vorher]
    schritte += (["Den Server von MariaDB anhalten"] if a.art == "ohne-db" else []) + [_schritt(f)]
    schritte += [f"{f.danach} öffnen"] if f.danach else []
    andere = [(f"{_seite(x.pfad)} mit " if mehrere else "") + f"{x.feld} = {_zeige(x.wert)}"
              for x in a.faelle if x.feld]
    real = [f"Im Browser steht nur HTTP ERROR 500, denn PHP bricht ab: {klasse}: {text[:300]} ({datei}, Zeile "
            f"{zeile})."]
    if andere:
        real.append(f"So geht es mit: {'; '.join(andere)}.")
    if a.grenze:
        real.append(a.grenze)
    zusagen = {
        "eingabe": (f"Keine Eingabe lässt {seite} abstürzen",
                    [f"Die Seite zeigt das Formular noch einmal (Status {a.abgelehnt}) mit einer Meldung, die sagt, "
                     "was an der Eingabe falsch ist, wie bei jeder anderen falschen Eingabe, und speichert nichts; "
                     "oder sie nimmt den Wert an und speichert ihn.",
                     "Die Prüfung gilt für beide Grenzen, nach oben und nach unten, und steht bei den übrigen unter "
                     "logik/."] if a.streng else
                    ["Die Seite prüft, was sie bekommt, bevor sie damit rechnet oder es speichert, und sagt, was nicht "
                     "stimmt."]),
        "verweis": (f"Keine Angabe in der Adresse lässt {seite} abstürzen",
                    ["Die Seite prüft die Angabe; passt sie nicht, sagt sie es oder zeigt, was sie ohne sie zeigt."]),
        "oeffnen": (f"{seite} öffnet sich", ["Die Seite zeigt ihren Inhalt."]),
        "danach": (f"{seite} zeigt alles an, was {_seite(f.pfad)} annimmt",
                   [f"Entweder lehnt {_seite(f.pfad)} den Wert mit einer Meldung ab, oder {seite} kommt mit ihm "
                    "zurecht."]),
        "ohne-db": ("Ohne Datenbank steht da, was los ist",
                    [f"Jede Seite zeigt dann den Satz „{a.satz}“ und sonst keinen Fehler von PHP. So: try {{ $db = "
                     "verbindung(); } catch (PDOException) { http_response_code(503); exit('" + a.satz + "'); }, nur "
                     "diese eine Zeile im try; ein anderer Fehler der Datenbank bleibt laut (Karte fehler)."]),
    }[a.art]
    return {"titel": titel(a), "Schweregrad": a.schweregrad, "Reproschritte":
            [f"{i}. {s}" for i, s in enumerate(schritte, 1)] if len(schritte) > 1 else schritte,
            "Erwartung": [f'Zusicherung "{zusagen[0]}": {zusagen[1][0]}', *zusagen[1][1:]], "Realität": real}


def _fund_weisen(a):
    """Wie fund, für dieselbe Zahl in anderer Schreibweise (Welle S91, Kit-BL-640)."""
    f, werte = a.faelle[0], _und([x.wert for x in a.faelle])
    schritte = [_schritt(Fall(p, post)) for p, post in f.vorher]
    schritte += [_schritt(Fall(f.pfad, {**f.post, f.feld: w})) for w in (a.muster, f.wert)]
    tut = ("nimmt sie an, speichert aber eine andere Zahl. Der Mensch merkt es nicht." if a.still else
           f"lehnt sie ab (Status {f.status}).")
    return {"titel": titel(a), "Schweregrad": a.schweregrad,
            "Reproschritte": [f"{i}. {s}" for i, s in enumerate(schritte, 1)],
            "Erwartung": [f'Zusicherung "Eine Zahl gilt in jeder üblichen Schreibweise": {werte} speichert dasselbe '
                          f"wie {a.muster}.", "Was umwandelt, steht bei den übrigen Prüfungen unter logik/ und nimmt "
                          "die Punkte der Tausender nur an ihrer Stelle an."],
            "Realität": [f"Dieselbe Zahl, anders getippt: {f.feld} = {a.muster} nimmt die Seite an und speichert sie; "
                         f"{f.feld} = {werte} {tut}"]}


def _fund_verloren(a):
    """Wie fund, für einen Text, den die Zielseite nicht liest (Welle S105, Kit-BL-719)."""
    f = a.faelle[0]
    return {"titel": titel(a), "Schweregrad": a.schweregrad,
            "Reproschritte": [f"{f.pfad} öffnen, wohin {a.muster} weiterleitet ({f.feld} = {_zeige(f.wert)})"],
            "Erwartung": [f'Zusicherung "Was {a.muster} mitgibt, sieht der Mensch": {a.seite} liest {f.feld} aus $_GET '
                          "und zeigt den Text oben auf der Seite, durch htmlspecialchars; fehlt er oder ist er keine "
                          "Zeichenkette, steht dort nichts."],
            "Realität": [f"{a.muster} leitet nach {a.seite}?{f.feld}=… weiter, damit dort ein Text für den Menschen "
                         f"steht. {a.seite} liest {f.feld} aber nirgends, und der Mensch sieht ihn nie."]}


def _fund_adresse(a):
    """Wie fund, für eine Adresse, die schon beim Öffnen löscht (Welle S105, Kit-BL-721)."""
    f = a.faelle[0]
    return {"titel": titel(a), "Schweregrad": a.schweregrad,
            "Reproschritte": [_schritt(Fall(p, post)) + "." for p, post in f.vorher] + [f"{f.pfad} öffnen."],
            "Erwartung": ['Zusicherung "Eine Adresse löscht nichts": Gelöscht wird nur mit POST. Der Knopf steht in '
                          f'<form method="post" action="{a.seite}">, {f.feld} als verstecktes Feld darin, kein Verweis '
                          f"und kein GET; {a.seite} löscht nur bei $_SERVER['REQUEST_METHOD'] === 'POST', liest "
                          f"{f.feld} aus $_POST und leitet danach mit 303 weiter."],
            "Realität": ["Wer die Adresse nur öffnet, löscht den Eintrag: beim Neuladen, über einen geteilten Link "
                         "oder wenn der Browser die Seite im Voraus lädt."]}


def _fund_zugang(a):
    """Wie fund, für eine Seite, zu der nichts führt (Welle S107, Kit-BL-733)."""
    name = a.satz or a.seite.rsplit("/", 1)[-1].removesuffix(".php")
    return {"titel": titel(a), "Schweregrad": a.schweregrad,
            "Reproschritte": [f"1. {a.muster} öffnen.", f"2. Von dort aus nach „{name}“ ({a.seite}) kommen, nur mit "
                              "Klicken."],
            "Erwartung": ['Zusicherung "Jede Seite ist von der Startseite aus zu erreichen": '
                          f'{a.muster} trägt oben einen Verweis dorthin, <a href="{a.seite}">{name}</a>, auch wenn '
                          "noch nichts eingetragen ist. Sonst bleibt alles, wie es ist."],
            "Realität": [f"Weder {a.muster} noch eine Seite, die von dort aus zu erreichen ist, nennt {a.seite}. Der "
                         "Mensch müsste die Adresse kennen und eintippen."]}


def _literal(wert):
    """Ein Text als Python; ein langer aus lauter gleichen Zeichen als "x" * 300."""
    if len(wert) > 60 and len(set(wert)) == 1:
        return f'"{wert[0]}" * {len(wert)}'
    return '"' + repr(wert)[1:-1].replace('"', '\\"').replace("\\'", "'") + '"'


def _dict(post):
    return "None" if post is None else "{" + ", ".join(f"{_literal(k)}: {_literal(v)}" for k, v in post.items()) + "}"


SICHTBAR = '''

def sichtbar(html):
    """Was der Mensch auf der Seite liest."""
    return " ".join(re.sub(r"<[^>]*>", " ", html).split())


def zeilen(db):
    """Was in der Datenbank steht."""
    namen = [name for zeile in abfrage(db, "SHOW TABLES") for name in zeile.values()]
    return {name: abfrage(db, f"SELECT * FROM `{name}`") for name in namen}
'''


def reproducer(a, hm):
    """Der Reproducer: rot, solange eine Seite mit einem der Fälle abstürzt. Je Fall die Seite, die Werte und, wenn er
    das braucht, was vorher in der Datenbank steht (davor)."""
    if a.art == "schreibweise":
        return _reproducer_weisen(a, hm)
    if a.art == "verloren":
        return _reproducer_verloren(a, hm)
    if a.art == "zugang":
        return _reproducer_zugang(a, hm)
    vorher = []
    for f in a.faelle:
        if f.vorher and f.vorher not in vorher:
            vorher.append(f.vorher)
    namen_davor = ["DAVOR"] if len(vorher) == 1 else [f"DAVOR_{i}" for i in range(1, len(vorher) + 1)]
    mit_post = any(f.post is not None for f in a.faelle)
    schickt, db = ", post=eingabe" if mit_post else "", ", db=db" if a.anlegen else ""
    spalten = ["davor"] * bool(vorher) + ["pfad"] + ["eingabe"] * mit_post

    def zeile(f):
        werte = ([namen_davor[vorher.index(f.vorher)] if f.vorher else "[]"] * bool(vorher) + [_literal(f.pfad)]
                 + [_dict(f.post)] * mit_post)
        return f"    ({', '.join(werte)}),\n" if len(werte) > 1 else f"    {werte[0]},\n"

    laden, dazu, doc = {"seite"}, "", ""
    stamm = "_".join(re.sub(r"\W+", "_", s.rsplit("/", 1)[-1].removesuffix(".php")).strip("_").lower() or "seite"
                     for s in a.seiten)
    if a.art == "ohne-db":
        name, db, laden = "ohne_datenbank_steht_da_was_los_ist", "", laden | {"PhpFehler"}
        doc = '    """Ohne db= ist keine Datenbank erreichbar, wie wenn MariaDB beim Menschen nicht läuft."""\n'
        rumpf = ["try:", f"    html = seite(pfad{schickt}).html", "except PhpFehler as absturz:",
                 '    html = f"HTTP ERROR 500: {absturz}"', f"assert {_literal(a.satz)} in html"]
    elif a.streng and a.anlegen:
        name, laden, dazu = f"{stamm}_stuerzt_mit_keiner_eingabe_ab", laden | {"abfrage"}, SICHTBAR
        gespeichert = 'assert zeilen(db) != vorher, "weitergeleitet, aber nichts gespeichert"'
        rumpf = ["formular, vorher = seite(pfad, db=db), zeilen(db)", "antwort = seite(pfad, post=eingabe, db=db)",
                 "if 300 <= antwort.status < 400:", f"    {gespeichert if a.speichert else 'return'}", "else:",
                 f"    assert antwort.status == {a.abgelehnt}",
                 '    assert zeilen(db) == vorher, "abgelehnt, aber etwas gespeichert"',
                 '    assert sichtbar(antwort.html) != sichtbar(formular.html), "abgelehnt, aber ohne Meldung"']
    elif a.art == "danach":
        name = f"{stamm}_zeigt_was_die_eingabe_annimmt"
        rumpf = [f"seite(pfad{schickt}{db})", f"assert seite({_literal(a.faelle[0].danach)}{db}).status < 500"]
    else:
        name = f"{stamm}_{'stuerzt_mit_keiner_eingabe_ab' if a.faelle[0].feld else 'oeffnet_sich'}"
        rumpf = [f"assert seite(pfad{schickt}{db}).status < 500"]
    ein = "    "
    if db:
        laden |= {"datenbank"} | {n for n in ("rufe", "DB") if re.search(rf"\b{n}\b", a.anlegen)}
        ein = " " * 8
        doc += "    with datenbank() as db:\n" + a.anlegen
        if vorher:
            doc += "        for erst, werte in davor:\n            seite(erst, post=werte, db=db)\n"
    kopf = textwrap.fill(f'"""Reproducer zu {hm}, geschrieben von der Absturzprobe des Kits (Kit-BL-627): '
                         f'{titel(a)}."""', 118, break_on_hyphens=False, break_long_words=False) + "\n"
    konstanten = "".join(f"\n{n} = [" + ", ".join(f"({_literal(p)}, {_dict(post)})" for p, post in v) + "]\n"
                         for n, v in zip(namen_davor, vorher))
    reihe = ", ".join(sorted(laden, key=lambda n: (0 if n.isupper() else 1 if n[0].isupper() else 2, n)))
    return (kopf + ("import re\n\n" if dazu else "") + f"import pytest\nfrom phpbruecke import {reihe}\n" + konstanten
            + dazu + f'\n\n@pytest.mark.parametrize("{", ".join(spalten)}", [\n' + "".join(map(zeile, a.faelle))
            + f"])\ndef test_{name}({', '.join(spalten)}):\n" + doc + "".join(f"{ein}{z}\n" for z in rumpf))


def _reproducer_verloren(a, hm):
    """Wie reproducer, für einen Text, den die Zielseite nicht liest: Danach steht er da."""
    f, db = a.faelle[0], ", db=db" if a.anlegen else ""
    stamm = re.sub(r"\W+", "_", a.seite.rsplit("/", 1)[-1].removesuffix(".php")).strip("_").lower() or "seite"
    laden = {"seite"} | ({"datenbank"} if db else set()) | {
        n for n in ("rufe", "DB") if re.search(rf"\b{n}\b", a.anlegen)}
    reihe = ", ".join(sorted(laden, key=lambda n: (0 if n.isupper() else 2, n)))
    kopf = textwrap.fill(f'"""Reproducer zu {hm}, geschrieben von der Absturzprobe des Kits (Kit-BL-719): '
                         f'{titel(a)}."""', 118, break_on_hyphens=False, break_long_words=False) + "\n"
    ein = " " * (8 if db else 4)
    return (kopf + f"from phpbruecke import {reihe}\n\n\ndef test_{stamm}_zeigt_den_text_der_weiterleitung():\n"
            + ("    with datenbank() as db:\n" + a.anlegen if db else "")
            + f"{ein}assert {_literal(f.wert)} in seite({_literal(f.pfad)}{db}).html\n"
            + f"{ein}assert {_literal(f.wert)} not in seite({_literal(a.seite)}{db}).html\n")


def _reproducer_zugang(a, hm):
    """Wie reproducer, für eine Seite, zu der nichts führt: Danach trägt die Startseite den Verweis (Kit-BL-733)."""
    db = ", db=db" if a.anlegen else ""
    stamm = re.sub(r"\W+", "_", a.seite.removesuffix(".php")).strip("_").lower()
    laden = {"seite"} | ({"datenbank"} if db else set()) | {
        n for n in ("rufe", "DB") if re.search(rf"\b{n}\b", a.anlegen)}
    reihe = ", ".join(sorted(laden, key=lambda n: (0 if n.isupper() else 2, n)))
    kopf = textwrap.fill(f'"""Reproducer zu {hm}, geschrieben von der Absturzprobe des Kits (Kit-BL-733): '
                         f'{titel(a)}."""', 118, break_on_hyphens=False, break_long_words=False) + "\n"
    ein, ziel = " " * (8 if db else 4), a.seite.removesuffix("index.php").strip("/").rsplit("/", 1)[-1]
    return (kopf + f"from phpbruecke import {reihe}\n\n\ndef test_ein_verweis_fuehrt_zu_{stamm}():\n"
            + ("    with datenbank() as db:\n" + a.anlegen if db else "")
            + f"{ein}html = seite({_literal(a.muster)}{db}).html\n    assert {_literal(ziel)} in html\n")


def _reproducer_weisen(a, hm):
    """Wie reproducer, für dieselbe Zahl in anderer Schreibweise: Danach steht dasselbe in der Datenbank."""
    f = a.faelle[0]
    stamm = re.sub(r"\W+", "_", a.seite.rsplit("/", 1)[-1].removesuffix(".php")).strip("_").lower() or "seite"
    laden = {"abfrage", "datenbank", "seite"} | {n for n in ("rufe", "DB") if re.search(rf"\b{n}\b", a.anlegen)}
    kopf = textwrap.fill(f'"""Reproducer zu {hm}, geschrieben von der Absturzprobe des Kits (Kit-BL-640): '
                         f'{titel(a)}."""', 118, break_on_hyphens=False, break_long_words=False) + "\n"
    davor = "".join(f"        seite({_literal(p)}, post={_dict(post)}, db=db)\n" for p, post in f.vorher)
    reihe = ", ".join(sorted(laden, key=lambda n: (0 if n.isupper() else 2, n)))
    zeilen_ = SICHTBAR.split("\n\n\ndef zeilen(db):", 1)[1]
    return (kopf + f"import re\n\nimport pytest\nfrom phpbruecke import {reihe}\n\nEINGABE = {_dict(f.post)}\n\n\n"
            f"def zeilen(db):{zeilen_}\n\n"
            "def gespeichert(wert):\n"
            '    """Was danach in der Datenbank steht, ohne Zeitstempel; None, wenn die Seite den Wert ablehnt."""\n'
            "    with datenbank() as db:\n" + a.anlegen + davor +
            "        vorher = zeilen(db)\n"
            f"        seite({_literal(f.pfad)}, post={{**EINGABE, {_literal(f.feld)}: wert}}, db=db)\n"
            "        danach = zeilen(db)\n"
            '    zeit = re.compile(r"\\d{4}-\\d\\d-\\d\\d[ T]\\d\\d:.*")\n'
            "    ohne = {name: [{k: v for k, v in z.items() if not zeit.fullmatch(str(v))} for z in liste]\n"
            "            for name, liste in danach.items()}\n"
            "    return None if danach == vorher else ohne\n\n\n"
            f'@pytest.mark.parametrize("wert", [{", ".join(_literal(x.wert) for x in a.faelle)}])\n'
            f"def test_{stamm}_nimmt_dieselbe_zahl_in_jeder_ueblichen_schreibweise(wert):\n"
            f"    muster = gespeichert({_literal(a.muster)})\n"
            "    assert muster is not None and gespeichert(wert) == muster\n")


# --- Melden: Harry, nach einem Frank-Fix, von Hand -------------------------------------------------------------------

def _von(a):
    """Das Modul, das zu diesem Absturz Titel, Fund und Test schreibt: appprobe für eine App in Flutter, seitenprobe für
    eine Seite in JavaScript, sonst das hier."""
    return next((m for m in (appprobe, seitenprobe) if isinstance(a, m.Panne)), sys.modules[__name__])


def _bekannt(wurzel):
    """Die Titel der Funde aus Beutebuch und Archiv, die nicht erledigt sind: offen, beim Menschen oder überholt."""
    titel_ = set()
    for datei in (kitpfade.beutebuch(), kitpfade.beutebuch_archiv()):
        for block in re.split(r"(?m)^(?=### )", altbestand._lesen(Path(wurzel) / datei)):
            kopf = re.match(r"### HM-\d+ — (.+)", block)
            status = re.search(r"(?m)^- \*\*Status\*\*:\s*(.+)$", block)
            if kopf and not (status and status.group(1).startswith("erledigt")):
                titel_.add(kopf.group(1).strip())
    return titel_


def neue(wurzel, abstuerze):
    """Die Abstürze, zu denen es keinen Fund gibt, den jemand noch bearbeitet oder der überholt ist."""
    titel_, ergebnis = _bekannt(wurzel), []
    ohne = {s for t in titel_ if t.startswith("Ohne Datenbank stürz") for s in re.findall(r"/[\w/.-]+\.php", t)}
    for a in abstuerze:
        if a.art == "ohne-db":
            a.faelle = [f for f in a.faelle if _seite(f.pfad) not in ohne]
            if not a.faelle:
                continue
        if _von(a).titel(a) not in titel_:
            ergebnis.append(a)
    return ergebnis


def _worte(text):
    """Ein Text zum Vergleichen: ohne Satz- und Anführungszeichen, groß wie klein."""
    return " ".join(re.findall(r"\w+", text.casefold()))


def titel_von(a):
    """Der Titel eines Funds der Probe, gleich aus welcher."""
    return _von(a).titel(a)


def aehnlich(titel_, titel_liste):
    """Welcher Titel der Liste gemeint ist, seine Stelle oder None (Welle S123, Kit-BL-780): derselbe, auch mit anderen
    Zeichen oder einem Tippfehler, solange kein zweiter so ähnlich heißt."""
    worte, alle = _worte(titel_), [_worte(t) for t in titel_liste]
    nah = [worte] if worte in alle else difflib.get_close_matches(worte, dict.fromkeys(alle), 2, 0.85)
    return alle.index(nah[0]) if len(nah) == 1 else None


def gemeint(abstuerze, titel_):
    """Der Fund der Probe, den eine Zeile Probe: in frankfix.md meint, oder None."""
    i = aehnlich(titel_, [titel_von(a) for a in abstuerze])
    return None if i is None else abstuerze[i]


def genannt(a, text):
    """Ob ein Text den Titel eines Funds, mit oder ohne die Seite davor, oder einen seiner Sätze wörtlich nennt."""
    titel_, worte = titel_von(a), f" {_worte(text)} "
    saetze = [titel_, re.sub(r"^[\w./-]+: ", "", titel_), *_von(a).fund(a)["Realität"]]
    return any(f" {_worte(s)} " in worte for s in saetze if len(s.split()) > 3)


def fuer_frank(titel_):
    """Was der Berater in frankfix.md schreibt, damit Frank genau das behebt (Welle S123, Kit-BL-780). Zu einem Block
    in eigenen Worten schreibt das Modell den Test, und wie eine Seite aussieht, weiß es nicht."""
    return (f"Soll Frank es ohne Kaskade beheben: in {kitpfade.planordner()}/frankfix.md je Fehler genau eine dieser "
            "Zeilen, ohne Block; den Test dazu hat das Kit schon (Kit-BL-780):\n"
            + "\n".join(f"{PROBE} {t}" for t in titel_))


def anlegen(wurzel, a, angreifer, stand):
    """Trägt den Absturz als Fund ins Beutebuch ein, legt Franks Auftrag mit dem Test des Kits an und committet: (HM-<n>
    oder None, Satz)."""
    import frank
    import sweep
    wurzel = Path(wurzel)
    hm, buch = sweep.next_id(wurzel), wurzel / frank.BEUTEBUCH
    ziel, titel_ = sweep.ziel(hm, a.dateien), _von(a).titel(a)
    block = sweep.block(hm, "harry", _von(a).fund(a), a.dateien, ziel, stand, angreifer=angreifer)
    buch.write_text(sweep.anhaengen(buch.read_text(encoding="utf-8"), block), encoding="utf-8", newline="\n")
    try:
        f = frank.fund(buch.read_text(encoding="utf-8"), hm)
        code, meldung = frank.auftrag_anlegen(wurzel, f, *frank.pruefe(f, wurzel), test=_von(a).reproducer(a, hm))
        if code == 0:
            bausteine.committe(wurzel, [frank.BEUTEBUCH], f"docs(beute): Absturzprobe: {hm} — {titel_}")
            return hm, f"Fund {hm}: {titel_}"
    except frank.FrankFalsch as e:
        meldung = str(e)
    except BaseException:
        bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", frank.BEUTEBUCH)
        raise
    bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", frank.BEUTEBUCH)
    return None, f"{titel_}: kein Fund, {' '.join(meldung.split())[:300]}"


def _pruefen(wurzel, plan=None, alle=False):
    """(neue Abstürze, Satz) oder ([], Grund), wenn die Probe nicht läuft; sie hält nie einen Lauf auf. plan: die
    Kaskade, die Harry prüft; in Flutter und JavaScript muss danach noch da sein, was das Programm davor speicherte.
    alle: auch, was schon im Beutebuch steht."""
    bl = "Kit-BL-627"
    try:
        stack = wege.stack_oder_python(wurzel)
        if stack == "flutter":
            bl = "Kit-BL-657"
            abstuerze, satz = appprobe.probe(wurzel, plan)
        elif stack == "js":
            bl = "Kit-BL-722"
            abstuerze, satz = seitenprobe.probe(wurzel, plan)
        elif stack == "php":
            grund = altbestand.fehlt()
            if grund:
                return [], f"Absturzprobe: nicht gelaufen, {grund} ({bl})"
            abstuerze, satz = probe(wurzel)
        else:
            return [], ""
        offen = abstuerze if alle else neue(wurzel, abstuerze)
        if len(offen) < len(abstuerze):
            da = len(abstuerze) - len(offen)
            satz += f"; {da} davon {'steht' if da == 1 else 'stehen'} schon im Beutebuch"
        return offen, f"{satz} ({bl})" if satz else ""
    except Exception as e:  # auch PhpFehler der eigenen Brücke
        return [], f"Absturzprobe: nicht gelaufen, {type(e).__name__}: {' '.join(str(e).split())[:200]} ({bl})"


def harry(wurzel, plan):
    """Harrys erster Schritt (sweep.sweep): die Absturzprobe, je Ursache ein Fund für Frank. Druckt ihre Zeilen und
    liefert die Zahl der Funde."""
    offen, satz = _pruefen(wurzel, plan)
    if satz:
        print(satz, flush=True)
    funde, geprueft = 0, []
    for a in offen:
        grund = _gegen_den_auftrag(wurzel, plan, a) if a.art == "schreibweise" else ""
        if grund:
            print(f"Absturzprobe: „{titel(a)}“ gilt nicht: {grund}", flush=True)
        else:
            geprueft.append(a)
    offen = geprueft
    for a in offen[:HOECHSTENS]:
        hm, zeile = anlegen(wurzel, a, "Harry (lokal), Absturzprobe des Kits",
                            f"lokal (werkbank.py harry), Absturzprobe zu {plan}")
        funde += hm is not None
        print(f"Absturzprobe: {zeile}", flush=True)
    if len(offen) > HOECHSTENS:
        print(f"Absturzprobe: {len(offen) - HOECHSTENS} weitere Abstürze meldet der nächste Lauf", flush=True)
    return funde


def _gegen_den_auftrag(wurzel, plan, a):
    """Warum ein Fund zu einer Schreibweise nicht gilt (Welle S91, Kit-BL-640), nach sweep.gegenprobe: Der Auftrag darf
    eine ausschließen. Leer, wenn er gilt. Ohne LM Studio gilt er nicht; Harrys erster Punkt hält dann ohnehin."""
    import lmrest
    import lmsteuerung
    import sweep
    f = fund(a)
    meldung = f"### {f['titel']}\n" + "\n".join(f"- **{k}**: {' '.join(f[k])}" for k in ("Reproschritte", "Erwartung",
                                                                                      "Realität"))
    inhalte = {d: (Path(wurzel) / d).read_text(encoding="utf-8") for d in a.dateien}
    try:
        gilt, satz = sweep.gegenprobe(wurzel, "harry", plan, "schreibweise",
                                      os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL, meldung, inhalte)
    except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as e:
        return f"nicht gegengeprüft, LM Studio: {e}"
    return "" if gilt else satz or "die Gegenprobe nennt keinen Grund"


def nach_fix(wurzel, beheben, hoechstens=3):
    """Nach einem Frank-Fix (frankfix.main): Was jetzt noch abstürzt, behebt Frank gleich mit, höchstens so viele.
    beheben ist frankfix.beheben. Liefert (behobene HM-<n>, ob alles behoben ist)."""
    behoben, alles = [], True
    for _ in range(2):
        offen, satz = _pruefen(wurzel)
        offen = [a for a in offen if a.art != "schreibweise"]  # die prüft Harry gegen den Auftrag gegen
        if satz:
            tut = {"App-Probe": "bedient das Kit die App", "Seitenprobe": "bedient das Kit jede Seite"}.get(
                satz.split(":")[0], "ruft das Kit jede Seite auf")
            print(f"Nach dem Fix {tut}: {satz}", flush=True)
        platz = hoechstens - len(behoben)
        for a in offen[:platz]:
            hm, zeile = anlegen(wurzel, a, "Absturzprobe des Kits (lokal, Frank-Fix)",
                                "Absturzprobe nach dem Frank-Fix (werkbank.py frankfix)")
            print(f"Absturzprobe: {zeile}", flush=True)
            if hm is None:
                alles = False
                continue
            code, meldung, status = beheben(wurzel, hm)
            print(f"Absturzprobe: {hm}, {status or 'Status unbekannt'}\n{meldung}", flush=True)
            if status.startswith("erledigt"):
                behoben.append(hm)
            else:
                return behoben, False
        if len(offen) > platz:
            print(f"Absturzprobe: {len(offen) - platz} weitere Abstürze meldet Harry in der nächsten Kaskade",
                  flush=True)
        if not offen or len(behoben) >= hoechstens:
            break
    return behoben, alles


def nach_frank(wurzel, hoechstens=3):
    """In der Kaskade nach einem Fund von Frank (werkbank.py frank HM-<n>; Welle S123, Kit-BL-779): Ist keiner mehr in
    Arbeit, sieht das Kit noch einmal hin, ob bei einem Fix etwas anderes kaputtging, und trägt es ein; die nächste
    Runde der Kaskade behebt es. Je Kaskade höchstens so viele, sonst drehte sie sich im Kreis. Hält nie einen Lauf auf.
    Liefert die Zahl der neuen Funde."""
    import frank
    wurzel = Path(wurzel)
    plan, buch = (altbestand._lesen(wurzel / d) for d in (".ralph-plan", frank.BEUTEBUCH))
    plan = plan.strip()
    angreifer = f"Absturzprobe des Kits (lokal, nach Franks Fixen zu {plan})"  # der Stand ändert sich mit dem Status
    platz = hoechstens - buch.count(angreifer)
    if not plan or platz < 1 or frank.offene(buch, (frank.OFFEN, frank.FIX_PLAN, frank.AN_AXEL)):
        return 0
    offen, satz = _pruefen(wurzel, plan)
    offen = [a for a in offen if a.art != "schreibweise"]  # die prüft Harry gegen den Auftrag gegen
    if satz:
        print(f"Nach Franks Fixen sieht das Kit noch einmal hin: {satz}", flush=True)
    funde = 0
    for a in offen[:platz]:
        try:
            hm, zeile = anlegen(wurzel, a, angreifer, "Absturzprobe nach Franks Fixen (werkbank.py frank)")
        except Exception as e:  # der Fix davor steht und bleibt
            hm, zeile = None, f"nicht eingetragen, {type(e).__name__}: {' '.join(str(e).split())[:200]}"
        funde += hm is not None
        print(f"Absturzprobe: {zeile}", flush=True)
    if len(offen) > platz:
        print(f"Absturzprobe: {len(offen) - platz} weitere meldet Harry in der nächsten Kaskade", flush=True)
    return funde


# --- Die Verben seite und absturzprobe -------------------------------------------------------------------------------

AUFRUF = ("Aufruf: werkbank.py seite <Seite> [<Feld>=<Wert> …] [<Seite> …] [--ohne-datenbank], etwa: werkbank.py seite "
          "/neu.php betrag=30000000")


def main(wurzel):
    """Das Verb werkbank.py absturzprobe: die Liste, ohne etwas einzutragen. Exit 0: nichts gefunden, 6: mindestens ein
    Absturz oder eine abgelehnte Schreibweise, 3: nicht gelaufen."""
    if wege.stack_oder_python(wurzel) in ("flutter", "js"):
        return _app_main(wurzel)
    grund = altbestand.fehlt()
    if grund or not seiten(wurzel):
        print(f"werkbank: absturzprobe: {grund or 'keine Seite in PHP unter src/'}", file=sys.stderr)
        return 3
    abstuerze, satz = probe(wurzel)
    print(satz)
    for a in abstuerze:
        f = fund(a)
        print(f"- {f['titel']} ({f['Schweregrad']}). {' '.join(f['Realität'])}")
        x = a.faelle[0]
        werte = " ".join(f"{k}={shlex.quote(v)}" for k, v in (x.post or {}).items()
                         if (k == x.feld or not x.feld) and len(v) < 60)
        print(f"  Nachstellen: werkbank.py seite {x.pfad} {werte}".rstrip()
              + (" --ohne-datenbank" if a.art == "ohne-db" else "") + (f" {x.danach}" if x.danach else ""))
    if abstuerze:
        print(fuer_frank([titel(a) for a in abstuerze]))
    return 6 if abstuerze else 0


def _app_main(wurzel):
    """main für eine App in Flutter und eine Seite in JavaScript; vor welcher Kaskade die Daten der App stammen, die
    noch da sein müssen, sagt .ralph-plan."""
    plan = altbestand._lesen(Path(wurzel) / ".ralph-plan").strip()
    modul, leer = ((seitenprobe, "noch keine Seite unter src/") if wege.stack_oder_python(wurzel) == "js" else
                   (appprobe, "noch keine App, src/main.dart fehlt"))
    pannen, satz = modul.probe(wurzel, plan or None)
    if not satz or "nicht gelaufen" in satz:
        print(f"werkbank: absturzprobe: {satz or leer}", file=sys.stderr)
        return 3
    print(satz)
    for p in pannen:
        f = modul.fund(p)
        print(f"- {f['titel']} ({f['Schweregrad']}). {' '.join(f['Realität'])}")
        print("  Nachstellen: " + " → ".join(re.sub(r"^\d+\. ", "", s) for s in f["Reproschritte"]))
    if pannen:
        print(fuer_frank([modul.titel(p) for p in pannen]))
    return 6 if pannen else 0


def seite_main(werte, wurzel, ohne=False):
    """Das Verb werkbank.py seite: ruft Seiten nacheinander auf, wie der Mensch im Browser, in einer Kopie mit einer
    Datenbank zum Wegwerfen, und sagt, was er sieht. Felder, die der Aufruf nicht nennt, füllt es richtig aus."""
    aufrufe = []
    for w in werte:
        if w.startswith("/"):
            aufrufe.append((w, []))
        elif "=" in w and aufrufe:
            aufrufe[-1][1].append(tuple(w.split("=", 1)))
        else:
            aufrufe = []
            break
    if not aufrufe:
        print(f"werkbank: seite: {AUFRUF}", file=sys.stderr)
        return 2
    grund = altbestand.fehlt()
    if grund:
        print(f"werkbank: seite: {grund}", file=sys.stderr)
        return 3
    with bausteine.kopie(wurzel) as ort:
        vorhanden = seiten(ort)
        fremd = [p for p, _ in aufrufe if _seite(p) not in vorhanden and p != "/"]
        if fremd:
            print(f"werkbank: seite: {fremd[0]} gibt es nicht; es gibt {', '.join(vorhanden) or 'keine'}",
                  file=sys.stderr)
            return 2
        lauf = Lauf(ort)
        print("Nachgestellt in einer Kopie, " + ("ohne Datenbank, als liefe MariaDB nicht" if ohne else
                                                 "mit einer leeren Datenbank zum Wegwerfen")
              + "; die des Menschen bleibt unberührt (Kit-BL-629).")
        bisher = []
        with lauf.datenbank() as db:
            schlimm = [_zeigen(lauf, pfad, paare, None if ohne else db, vorhanden, bisher) for pfad, paare in aufrufe]
    return 6 if any(schlimm) else 0


def _ausfuellen(lauf, pfad, paare, db, vorhanden, bisher):
    """Der Aufruf für das Formular auf der Seite pfad mit den Werten paare: (Pfad, post, die Felder, die das Kit richtig
    ausfüllt). Ohne ein passendes Formular gehen nur die Werte aus paare ab."""
    with contextlib.nullcontext(db) if db is not None else lauf.datenbank(bisher) as hier:
        antwort, _ = lauf.ruf(pfad, None, hier)
    namen = {k.removesuffix("[]") for k, _ in paare}
    formular = next((f for f in _formulare(lesen(antwort.html if antwort else ""), pfad, vorhanden)
                     if namen <= {x.name for x in f.felder}), None)
    if formular is None:
        return pfad, dict(paare), []
    if draussen(lauf.ort, _seite(formular.pfad)):  # nur der eine Aufruf, um den es geht
        werte = [(f.name, _kandidaten(f)[0]) for f in formular.felder]
    else:
        werte = richtig(lauf, formular, bisher)[0]
    fuer = [(k, v) for k, v in werte if k not in namen]
    return (*_aufruf(formular, fuer + paare), fuer)


def _zeigen(lauf, pfad, paare, db, vorhanden, bisher):
    """Ein Aufruf für seite_main; True, wenn die Seite abstürzt. bisher sind die Aufrufe davor, die etwas schickten."""
    post, dazu = None, ""
    if paare:
        pfad, post, fuer = _ausfuellen(lauf, pfad, paare, db, vorhanden, bisher)
        dazu = f" (vom Kit ausgefüllt: {', '.join(f'{k}={_zeige(v)}' for k, v in fuer)})" if fuer else ""
    davor = lauf.zeilen(db)
    antwort, absturz = lauf.ruf(pfad, post, db)
    if post is not None and not absturz:
        bisher.append((pfad, post))
    print(f"{pfad}" + (f" abgeschickt mit {', '.join(f'{k}={_zeige(v)}' for k, v in post.items())}{dazu}"
                       if post is not None else " geöffnet") + ":")
    if absturz:
        klasse, text, datei, zeile = absturz
        print(f"  Absturz, im Browser steht nur HTTP ERROR 500. {klasse}: {text[:400]} ({datei}, Zeile {zeile})")
        return True
    if antwort is None:
        print(f"  keine Antwort in {FRIST_S} s")
        return True
    weiter = antwort.weiter
    print(f"  Status {antwort.status}" + (f", weiter zu {weiter}" if weiter else "") + "."
          + ("" if weiter else f" Im Browser steht: {' · '.join(lesen(antwort.html).text)[:1500]}"))
    if db is not None and post is not None:
        danach = lauf.zeilen(db)
        neu = [f"{t}: " + ", ".join(f"{k}={_zeige(str(v))}" for k, v in z.items()) for t, zeilen_ in danach.items()
               for z in zeilen_ if z not in davor.get(t, [])]
        weg = sum(z not in danach.get(t, []) for t, zeilen_ in davor.items() for z in zeilen_)
        print("  In der Datenbank neu: " + ("; ".join(neu[:5]) or "nichts")
              + (f"; nicht mehr da: {weg}" if weg else ""))
    ziel = _eigen(weiter, _seite(pfad), vorhanden) if weiter else None
    return _zeigen(lauf, ziel, [], db, vorhanden, bisher) if ziel else False
