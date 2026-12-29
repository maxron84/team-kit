"""Die Brücke von pytest zu Flutter (vom T.E.A.M.-Kit, Kit-BL-396, Welle S92). Nicht von Hand ändern: Ein Update des
Kits legt sie neu ab.

Die Tests des Projekts bleiben pytest; sie rufen Funktionen in Dart auf und bedienen die App wie ein Mensch, ohne Handy
und ohne Fenster:

    from flutterbruecke import DartFehler, app, merker, objekt, rufe, zeige

    def test_eine_aufgabe_kommt_ans_ende():
        assert rufe("src/logik/aufgaben.dart", "hinzufuegen", [], " Milch ") == [{"text": "Milch", "erledigt": False}]

    def test_ohne_text():
        with pytest.raises(DartFehler, match="ArgumentError"):
            rufe("src/logik/aufgaben.dart", "hinzufuegen", [], " ")

    def test_die_liste_merkt_sich_eine_aufgabe():
        liste = objekt("src/logik/liste.dart", "Liste")
        liste.dazu("Milch")
        assert liste.aufgaben == [{"text": "Milch", "erledigt": False}]

    def test_eine_aufgabe_bleibt_nach_dem_neustart():
        with app() as a:
            a.tippe("Neue Aufgabe", "Milch")
            a.druecke("Hinzufügen")
            assert a.zeigt("Milch")
            a.neustart()
            assert a.zeigt("Milch")

    def test_loeschen_meldet_die_zeile():
        aufgaben = [{"text": "Brot", "erledigt": False}, {"text": "Milch", "erledigt": True}]
        with zeige("src/oberflaeche/aufgaben_liste.dart", "AufgabenListe", aufgaben=aufgaben,
                   beiHaken=merker("haken"), beiLoeschen=merker("löschen")) as a:
            a.druecke("Löschen", bei="Milch")
            assert a.aufrufe["löschen"] == [[1]]

rufe(datei, name, …): eine Funktion, eine Konstante oder Klasse.methode; bei einer Methode des Objekts ist das erste
Argument das Objekt. Argumente gehen als JSON hin: Zahlen, Texte, True/False, None, Listen, dicts, dazu date und
datetime; aus einem Text wird DateTime, der Wert eines enum oder ein TextEditingController mit diesem Text, aus einem
dict ein Objekt (über fromJson, sonst über den Konstruktor), je nachdem, was der Parameter verlangt. Zurück kommt ein
Objekt als dict (toJson, sonst seine Felder), ein enum als sein Name, DateTime als Text ("2026-12-27T00:00:00.000"),
eine Farbe als "#RRGGBB". Ein Future wird abgewartet. Wirft die Funktion, kommt DartFehler mit klasse, meldung und ort.

o = objekt(datei, "Klasse", …): ein Objekt, das bis zum Ende des Tests seinen Zustand behält, für eine Klasse, deren
Methoden sie selbst ändern: o.methode(…) ruft auf, o.feld liest, o.feld = wert setzt. Das geht für Dateien ohne Flutter,
also in src/logik/.

with app() as a: startet src/main.dart auf einem Handy (412 × 915 Punkte; app(groesse=(915, 412)) ist es quer).
with zeige(datei, "Widget", name=wert) as a: zeigt nur dieses Widget; für einen Rückruf steht merker("name"), seine
Aufrufe stehen in a.aufrufe["name"], je Aufruf die Liste der Argumente (merker("name", ergebnis=True) gibt True zurück).

app(), zeige() und neustart() warten, bis die App geladen hat. Mit laedt=True nicht: Das Gerät antwortet erst nach
a.geladen(). So sieht ein Test die App in dem Augenblick, in dem sie noch lädt:

    def test_beim_laden_ist_nichts_zu_druecken():
        with app(laedt=True) as a:
            assert not a.aktiv("Hinzufügen")
            a.geladen()
            assert a.aktiv("Hinzufügen")

app(langsam=True) ist ein langsames Handy: Bis gespeichert ist, tippt ein Mensch schon das zweite Mal. Erst wenn die App
das Feld vor dem await leert, trägt ein doppelter Tipp nichts doppelt ein:

    def test_doppelt_getippt_steht_es_einmal_da():
        with app(langsam=True) as a:
            a.tippe("Neue Aufgabe", "Milch")
            a.druecke("Hinzufügen", mal=2)
            assert a.texte().count("Milch") == 1

Jeder Test beginnt mit einem leeren Gerät; was der Code speichert (shared_preferences), bleibt bis zum Ende des Tests:
auch von rufe zu app und nach a.neustart(). gespeichert() liest es als dict, ablegen({"schluessel": wert}) legt etwas
hin; app(gespeichert={…}) und a.gespeichert() tun dasselbe. So bekommt ein Test unlesbare oder alte Daten, ohne den
Schlüssel zu kennen:

    def test_unlesbare_daten():
        rufe("src/daten/speicher.dart", "speichern", [])
        ablegen({k: "kaputt" for k in gespeichert()})
        with pytest.raises(DartFehler, match="FormatException"):
            rufe("src/daten/speicher.dart", "laden")

Was man tut und sieht, steht an a. Einen Baustein nennt man mit seinem Text, dem Tooltip eines Symbols, der Beschriftung
eines Felds oder "#name" für ValueKey('name'); gibt es ihn mehrfach, sagt bei="Milch" (derselben Zeile) oder nr=0,
welcher:

    a.druecke(was)  a.schalte("Milch") → der Haken in dieser Zeile  a.halte(was)  a.tippe(feld, text)  a.bestaetige()
    a.druecke(was, mal=2) → zweimal so schnell hintereinander, wie ein Mensch doppelt tippt; nach jedem anderen Aufruf
        ist die App wieder ruhig, ein Dialog also schon zu
    a.waehle_tag(date(2027, 1, 7)) → im offenen Kalender diesen Tag wählen und OK drücken
    a.wische("links", was)  a.ziehe(was, auf="Brot")  a.zurueck()  a.neustart()  a.warte(sekunden)
    a.zeigt(was) → True/False   a.texte() → alle Texte auf dem Bildschirm von oben nach unten
    a.haken("Milch") → ob er gesetzt ist   a.feld(name) → der Text im Feld   a.fehler(name) → die Meldung darunter
    a.aktiv(was) → ob man es drücken kann   a.kopiert() → der Text, den die App zuletzt kopierte
    a.stil(was) → {"durchgestrichen": …, "fett": …, "farbe": "#RRGGBB", …}   a.bild("pfad.png")
    a.lage(was) → {"links": …, "oben": …, "rechts": …, "unten": …, "breite": …, "hoehe": …} in Punkten, bei einem Knopf
        die ganze Fläche, auf die man tippt; a.lage("Milch", haken=True) → der Haken in dieser Zeile

Ist etwas nicht zu sehen, das der Test drücken will, oder reagiert dort nichts, ist das ein AssertionError; er sagt, was
zu sehen ist. Wirft der Code dabei eine Ausnahme oder passt etwas nicht auf den Bildschirm (Ueberlauf), kommt
DartFehler; lief die App schon, sagt er auch, dass es am Code liegt und nicht am Test.

Was die Brücke nicht übertragen kann, ist BrueckenFehler: Das liegt am Aufruf des Tests, nicht am Code. Lässt sich der
Code nicht übersetzen, bricht die App ab oder läuft der Code länger als FRIST_S Sekunden, kommt RuntimeError mit „die
Brücke zu Flutter scheiterte“ und dem Grund; für die Werkbank ist das ein Fehler des Codes, wie DartFehler.

Die App läuft in einer eigenen Werkstatt außerhalb des Projekts (~/.cache/flutterbruecke, FLUTTERBRUECKE_ORDNER nennt
einen anderen Ordner); der erste Lauf dauert einige Sekunden länger.
"""
import ast
import atexit
import contextlib
import datetime
import hashlib
import json
import math
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

HIER = Path(__file__).resolve().parent
WURZEL = HIER.parent
QUELLE = "src"  # der Ordner des Codes; in der Werkstatt heißt er lib, wie Flutter es verlangt
START = "main.dart"
FRIST_S = 60
START_S = 300  # der erste Lauf übersetzt Flutter selbst
HANDY = (412, 915)
SCHEITERT = "die Brücke zu Flutter scheiterte: "
PASST_NICHT = "passt nicht zum Aufruf im Test"
# Welle S93 (Kit-BL-661): plan liest diesen Satz (selbstpruefung.BEIM_BEDIENEN) und lässt den Test dann, wie er ist.
BEIM_BEDIENEN = "das geschah beim Bedienen der App und liegt am Code, nicht am Test"


class BrueckenFehler(ValueError):
    """Der Aufruf des Tests passt nicht: ein Argument, das die Brücke nicht trägt, oder eine Datei, die es nicht gibt;
    das liegt am Test, nicht am Code."""


class DartFehler(Exception):
    """Der Code warf eine Ausnahme oder etwas passt nicht auf den Bildschirm: klasse (etwa "ArgumentError", "TypeError"
    oder "Ueberlauf"), meldung, ort (etwa "src/logik/aufgaben.dart:12") und dateien, durch die der Aufruf ging.
    bedient: Die App lief schon, und kein Wert aus dem Test steckt darin; dann steht BEIM_BEDIENEN dahinter."""

    def __init__(self, klasse, meldung, ort="", dateien=(), bedient=False):
        self.klasse, self.meldung, self.ort, self.dateien = klasse, meldung, ort, list(dateien)
        super().__init__(klasse + (f": {meldung}" if meldung else "") + (f" ({ort})" if ort else "")
                         + (f"; {BEIM_BEDIENEN}" if bedient else ""))


def merker(name, ergebnis=None):
    """Eine Funktion für einen Rückruf (onPressed, beiKlick …), die ihre Aufrufe merkt; sie stehen in a.aufrufe[name].
    ergebnis: was sie zurückgibt, True, False oder ein Text."""
    return {"$merker": name, "ergebnis": ergebnis}


def _nach_json(wert, pfad="Argument"):
    if isinstance(wert, _Objekt):
        return _nach_json(wert._frage(alles=True), pfad)
    if isinstance(wert, float) and not math.isfinite(wert):
        return {"$zahl": "NaN" if math.isnan(wert) else "INF" if wert > 0 else "-INF"}
    if wert is None or isinstance(wert, (bool, int, float, str)):
        return wert
    if isinstance(wert, (datetime.date, datetime.datetime)):
        return wert.isoformat()
    if isinstance(wert, datetime.timedelta):
        return wert.total_seconds()
    if isinstance(wert, (list, tuple)):
        return [_nach_json(w, f"{pfad}[{i}]") for i, w in enumerate(wert)]
    if isinstance(wert, dict):
        if not all(isinstance(k, (str, int)) for k in wert):
            raise BrueckenFehler(f"{pfad}: ein Schlüssel, der kein Text und keine Zahl ist, geht nicht über die Brücke")
        return {str(k): _nach_json(w, f"{pfad}[{k!r}]") for k, w in wert.items()}
    raise BrueckenFehler(f"{pfad}: {type(wert).__name__} geht nicht über die Brücke zu Flutter (nur Zahlen, Texte, "
                         "True/False, None, Listen, dicts, date, datetime, objekt und merker)")


def _fuers_geraet(werte):
    """Was auf dem Gerät liegen soll, je Schlüssel sein Wert. Ein dict und eine Liste, in der nicht nur Texte stehen,
    werden zu JSON: So speichert die App sie."""
    if not isinstance(werte, dict):
        raise BrueckenFehler('Was auf dem Gerät liegt, steht in einem dict: {"schluessel": wert}')
    raus = {}
    for k, w in _nach_json(werte, "gespeichert").items():
        if isinstance(w, dict) or isinstance(w, list) and not all(isinstance(x, str) for x in w):
            w = json.dumps(w, ensure_ascii=False)
        if w is not None:
            raus[k] = w
    return raus


def _aus_json(wert):
    if isinstance(wert, dict):
        if set(wert) == {"$zahl"}:
            return {"NaN": math.nan, "INF": math.inf, "-INF": -math.inf}[wert["$zahl"]]
        return {k: _aus_json(w) for k, w in wert.items()}
    if isinstance(wert, list):
        return [_aus_json(w) for w in wert]
    return wert


# --- Was im Code steht: Importe, Klassen, Funktionen -----------------------------------------------------------------

_STUECK = re.compile(r"""//[^\n]*|/\*|r'''|r\"\"\"|r'|r"|'''|\"\"\"|'|\"""")


def _maske(text):
    """Der Text, in dem Kommentare und der Inhalt der Zeichenketten Leerzeichen sind (Länge und Zeilen bleiben), samt
    dem Code in ${…}, der darin steht."""
    raus, i = list(text), 0

    def leer(von, bis):
        for k in range(von, min(bis, len(raus))):
            if raus[k] != "\n":
                raus[k] = " "

    while (m := _STUECK.search(text, i)):
        art, i = m.group(), m.end()
        if m.start() and art[0] == "r" and (text[m.start() - 1].isalnum() or text[m.start() - 1] in "_$"):
            i = m.start() + 1  # das r gehört zu einem Namen davor
            continue
        if art.startswith("//"):
            leer(m.start(), i)
            continue
        if art == "/*":
            tief = 1
            while tief and (n := re.compile(r"/\*|\*/").search(text, i)):
                tief, i = tief + (1 if n.group() == "/*" else -1), n.end()
            i = len(text) if tief else i
            leer(m.start(), i)
            continue
        ende, roh = art.lstrip("r"), art[0] == "r"
        while i < len(text) and not text.startswith(ende, i):
            if not roh and text[i] == "\\":
                i += 2
            elif not roh and text.startswith("${", i):
                tief, i = 1, i + 2
                while i < len(text) and tief:
                    if text[i] in "'\"":  # eine Zeichenkette im Code der Zeichenkette
                        q = text[i]
                        i += 1
                        while i < len(text) and text[i] != q:
                            i += 2 if text[i] == "\\" else 1
                    tief += {"{": 1, "}": -1}.get(text[i:i + 1], 0)
                    i += 1
            else:
                i += 1
        leer(m.start() + len(art), i)
        i += len(ende)
    return "".join(raus)


def _zu(maske, auf):
    """Der Index der Klammer, die die an auf schließt; -1, wenn keine."""
    paare, tief = {"(": ")", "{": "}", "[": "]"}, 0
    for i in range(auf, len(maske)):
        if maske[i] in paare:
            tief += 1
        elif maske[i] in ")}]":
            tief -= 1
            if not tief:
                return i
    return -1


def _teile(text, maske):
    """text an den Kommas zerlegt, die in keiner Klammer stehen (auch nicht in <…>), je Teil ohne Rand."""
    raus, tief, von = [], 0, 0
    for i, z in enumerate(maske):
        tief += 1 if z in "([{<" else -1 if z in ")]}" or z == ">" and maske[i - 1] != "=" else 0
        if z == "," and not tief:
            raus.append(text[von:i].strip())
            von = i + 1
    return [t for t in [*raus, text[von:].strip()] if t]


@dataclass
class _Datei:
    """Eine Datei des Codes: importe (Pfade im Projekt), pakete (fremde und dart:…), klassen ({Name: {"json": …,
    "bau": [(Name, benannt, Pflicht, Vorgabe)] oder None}}; ein Widget dazu "nimmt", die Namen seiner Werte),
    aufzaehlungen, funktionen, werte."""
    importe: list
    pakete: list
    klassen: dict
    aufzaehlungen: list
    funktionen: set
    werte: set


def _parameter(text, maske):
    """Die Parameter einer Liste als (Name, benannt, Pflicht, Vorgabe)."""
    raus = []
    for teil in _teile(text, maske):
        if teil[0] in "{[":
            innen = teil[1:-1]
            for (name, _, _, vorgabe), t in zip(_parameter(innen, _maske(innen)), _teile(innen, _maske(innen))):
                raus.append((name, teil[0] == "{", t.startswith("required "), vorgabe))
            continue
        links, gleich, vorgabe = teil.partition("=")
        name = re.findall(r"[A-Za-z_$][\w$]*", links)
        raus.append((name[-1] if name else "", False, True, vorgabe.strip() if gleich else None))
    return raus


def _lies(pfad, paket):
    text = pfad.read_text(encoding="utf-8", errors="replace")
    maske = _maske(text)
    datei = _Datei([], [], {}, [], set(), set())
    for m in re.finditer(r"^\s*(?:import|export|part)\s+(['\"])", maske, re.M):
        ziel = text[m.end():text.index(m.group(1), m.end())]
        if ziel.startswith(f"package:{paket}/"):
            datei.importe.append((WURZEL / QUELLE / ziel.split("/", 1)[1]).resolve())
        elif ziel.startswith(("package:", "dart:")):
            datei.pakete.append(ziel.split("/")[0].removeprefix("package:"))
        else:
            datei.importe.append((pfad.parent / ziel).resolve())
    tief, flach = 0, []  # flach: der Text der obersten Ebene; was in Klammern steht, ist leer
    for z in maske:
        tief -= z in ")}]"
        flach.append(z if not tief or z == "\n" else " ")
        tief += z in "({["
    flach = "".join(flach)
    for m in re.finditer(r"\benum\s+(\w+)", flach):
        datei.aufzaehlungen.append(m.group(1))
    for m in re.finditer(r"\b(?P<art>(?:(?:abstract|base|final|interface|sealed|mixin)\s+)*)class\s+(?P<name>\w+)"
                         r"(?P<rest>[^;{]*)\{", flach):
        name, ende = m["name"], _zu(maske, m.end() - 1)
        innen, imask = text[m.end():ende], maske[m.end():ende]
        bau = None
        for k in re.finditer(rf"(?<![\w.$]){name}\s*\(", imask):
            if imask[:k.start()].count("{") == imask[:k.start()].count("}") and \
                    imask[:k.start()].count("(") == imask[:k.start()].count(")"):
                zu = _zu(imask, k.end() - 1)
                bau = _parameter(innen[k.end():zu], imask[k.end():zu])
                break
        if re.search(r"\bextends\s+(?:State\b|\w*Widget\b)", m["rest"]):  # nur zum Anzeigen, nie ein Argument
            datei.klassen[name] = {"json": False, "bau": None, "nimmt": {p for p, *_ in bau or ()}}
            continue
        json_ = re.search(rf"\b{name}\.fromJson\s*\(|\bstatic\b[^;{{(]*\bfromJson\s*\(", imask)
        datei.klassen[name] = {"json": bool(json_),
                               "bau": None if "abstract" in m["art"] or "sealed" in m["art"] else bau if bau is not None
                               else None if re.search(rf"(?<![\w.$]){name}\.\w+\s*\(", imask) else []}
    ohne = re.sub(r"\b(?:enum|class|mixin|extension|typedef|import|export|part)\b[^;{]*(?:;|\{\s*\})", " ", flach)
    for m in re.finditer(r"\b([A-Za-z]\w*)\s*(?:<[^()]*>)?\s*\(", ohne):
        datei.funktionen.add(m.group(1))
    for m in re.finditer(r"\bget\s+([A-Za-z]\w*)|\b([A-Za-z]\w*)\s*(?==[^=>]|;)", ohne):
        datei.werte.add(m.group(1) or m.group(2))
    return datei


class _Code:
    """Der Code des Projekts, wie er gerade dasteht."""

    def __init__(self, paket):
        self.paket = paket
        self.dateien = {}

    def __getitem__(self, pfad):
        if pfad not in self.dateien:
            self.dateien[pfad] = _lies(pfad, self.paket)
        return self.dateien[pfad]

    def huelle(self, pfad):
        """pfad und alles, was er mitbringt, in der Folge der Importe."""
        raus, offen = [], [pfad]
        while offen:
            p = offen.pop()
            if p not in raus and p.is_file():
                raus.append(p)
                offen += reversed(self[p].importe)
        return raus

    def pakete(self, pfad):
        return {n for p in self.huelle(pfad) for n in self[p].pakete}


# --- Die Werkstatt: der Ordner, in dem Flutter die App übersetzt ------------------------------------------------------

def _flutter():
    """Der Ordner von Flutter: FLUTTER_ROOT, sonst der von flutter im PATH, sonst ~/development/flutter (die Vorgabe
    der Anleitung von Flutter); nie der, den die Tests des Kits als nicht da nennen (KIT_FREMDES_FLUTTER)."""
    gefunden, fremd = shutil.which("flutter"), os.environ.get("KIT_FREMDES_FLUTTER")
    for ort in (os.environ.get("FLUTTER_ROOT"), gefunden and Path(gefunden).resolve().parent.parent,
                Path.home() / "development" / "flutter", Path.home() / "flutter"):
        if ort and str(ort) != fremd and (Path(ort) / "bin" / "cache" / "dart-sdk").is_dir():
            return Path(ort)
    raise RuntimeError("Flutter fehlt: flutter ist nicht im PATH")


def _sperre(datei):
    """Ob die offene Datei jetzt diesem Lauf gehört; mit seinem Ende gibt das System sie frei."""
    try:
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(datei.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(datei, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def _schreibe(ziel, inhalt):
    """Schreibt nur, was sich änderte: Flutter übersetzt neu, was ein neues Datum hat."""
    if ziel.is_file() and ziel.read_bytes() == inhalt:
        return
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_bytes(inhalt)


def _ende_des_logs(text, zeilen=8):
    return " ".join(" ".join(z.split()) for z in [z for z in text.splitlines() if z.strip()][-zeilen:])[-900:]


class _Werkstatt:
    """Ein Ordner außerhalb des Projekts mit einer Kopie des Codes, je Stand von pubspec.yaml und je Lauf zugleich ein
    eigener; er bleibt liegen, damit der nächste Lauf nur übersetzt, was sich änderte."""
    ALT_S = 14 * 24 * 3600

    def __init__(self):
        self.flutter = _flutter()
        try:
            self.angabe = (WURZEL / "pubspec.yaml").read_bytes()
        except OSError:
            raise RuntimeError(SCHEITERT + "pubspec.yaml fehlt im Projekt") from None
        name = re.search(rb"^name:\s*['\"]?(\w+)", self.angabe, re.M)
        if not name:
            raise RuntimeError(SCHEITERT + "in pubspec.yaml steht kein name:")
        self.paket = name.group(1).decode()
        self.ordner = None
        self.sperre = None

    def bereit(self):
        """Der Ordner mit den Paketen des Projekts, beim ersten Mal eingerichtet."""
        if self.ordner:
            return self.ordner
        schloss = WURZEL / "pubspec.lock"
        teile = [self.angabe, schloss.read_bytes() if schloss.is_file() else b"", str(self.flutter).encode()]
        with contextlib.suppress(OSError):
            teile.append((self.flutter / "bin" / "cache" / "flutter.version.json").read_bytes())
        grund = Path(os.environ.get("FLUTTERBRUECKE_ORDNER") or Path(
            os.environ.get("XDG_CACHE_HOME") or os.environ.get("LOCALAPPDATA") or Path.home() / ".cache")
            / "flutterbruecke")
        basis = grund / hashlib.sha256(b"\0".join(teile)).hexdigest()[:16]
        if not basis.is_dir():
            basis.mkdir(parents=True, exist_ok=True)
            for alt in grund.iterdir():  # Werkstätten, die seit zwei Wochen niemand brauchte
                if alt.is_dir() and time.time() - alt.stat().st_mtime > self.ALT_S:
                    shutil.rmtree(alt, ignore_errors=True)
        os.utime(basis)
        nr = 0
        while not self.sperre:
            nr += 1
            ordner = basis / str(nr)
            ordner.mkdir(exist_ok=True)
            datei = open(ordner / "sperre", "a")
            if _sperre(datei):
                self.sperre = datei
            else:
                datei.close()
        if not (ordner / ".dart_tool" / "package_config.json").is_file():
            _schreibe(ordner / "pubspec.yaml", self.angabe)
            if schloss.is_file():
                _schreibe(ordner / "pubspec.lock", schloss.read_bytes())
            lauf = subprocess.run(self.befehl("pub", "get", "--offline"), cwd=ordner, env=self.umgebung(ordner),
                                  stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=START_S, check=False)
            if lauf.returncode != 0:
                raise RuntimeError(SCHEITERT + "die Pakete aus pubspec.yaml sind nicht da; einmal im Projekt: flutter "
                                   f"pub get ({_ende_des_logs(lauf.stdout + lauf.stderr)})")
        self.ordner = ordner
        return ordner

    def befehl(self, *args):
        return [str(self.flutter / "bin" / ("flutter.bat" if os.name == "nt" else "flutter")), "--no-version-check",
                "--suppress-analytics", *args]

    def umgebung(self, ordner):
        """TMPDIR in der Werkstatt: Was ein abgeschossener Lauf liegen lässt, räumt der nächste weg."""
        temp = ordner / "tmp"
        temp.mkdir(exist_ok=True)
        return {**os.environ, "TMPDIR": str(temp), "FLUTTER_SUPPRESS_ANALYTICS": "true",
                "FLUTTER_ROOT": str(self.flutter), "FLUTTERBRUECKE_PAKET": self.paket}

    def abgleichen(self):
        """src/ als lib/ in die Werkstatt, dazu die Bilder und Schriften aus pubspec.yaml; der Stand als Hash."""
        ordner, stand = self.bereit(), hashlib.sha256()
        quellen = {(ordner / "lib" / p.relative_to(WURZEL / QUELLE)): p
                   for p in sorted((WURZEL / QUELLE).rglob("*")) if p.is_file()}
        for m in re.finditer(r"^\s*-\s*(?:asset:\s*)?([\w./ -]+?)\s*$", self.angabe.decode("utf-8", "replace"), re.M):
            ziel = WURZEL / m.group(1)
            for p in [ziel] if ziel.is_file() else sorted(ziel.glob("**/*")) if ziel.is_dir() else []:
                if p.is_file():
                    quellen[ordner / p.relative_to(WURZEL)] = p
        for ziel, quelle in quellen.items():
            inhalt = quelle.read_bytes()
            stand.update(str(ziel).encode() + b"\0" + inhalt + b"\0")
            _schreibe(ziel, inhalt)
        for alt in [p for p in (ordner / "lib").rglob("*") if p.is_file() and p not in quellen]:
            alt.unlink()
        return stand.hexdigest()

    def frei(self):
        """Gibt den Ordner her, auch im selben Prozess: Was darin schon übersetzt ist, spart der Nächste sich."""
        if self.sperre:
            self.sperre.close()
        self.ordner = self.sperre = None


# --- Die App in einem laufenden flutter test --------------------------------------------------------------------------

@dataclass(frozen=True)
class _Bedarf:
    """Ein Aufruf aus einem Test, für den der Treiber eine Zeile Code braucht: Datei, Name, wie viele Argumente der
    Reihe nach und welche mit Namen."""
    datei: str
    name: str
    zahl: int = 0
    benannt: tuple = ()

    @property
    def stueck(self):
        return f"{self.datei}|{self.name}|{self.zahl}|{','.join(self.benannt)}"


def _aufrufe_im_test(pfad):
    """Welche Dateien und Namen ein Test an app, zeige und rufe gibt, soweit sie im Test als Text stehen: So startet der
    Treiber einmal für alle, statt bei jedem neuen Aufruf."""
    try:
        baum = ast.parse(pfad.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError):
        return []
    fest = {ziel.id: k.value.value for k in baum.body if isinstance(k, ast.Assign) and isinstance(k.value, ast.Constant)
            for ziel in k.targets if isinstance(ziel, ast.Name)}
    raus = []
    for k in ast.walk(baum):
        if not isinstance(k, ast.Call):
            continue
        art = k.func.id if isinstance(k.func, ast.Name) else k.func.attr if isinstance(k.func, ast.Attribute) else ""
        if art == "app":
            raus.append(_Bedarf(f"{QUELLE}/{START}", "main"))
        if art not in ("zeige", "rufe") or len(k.args) < 2 or any(isinstance(a, ast.Starred) for a in k.args):
            continue
        datei, name = (a.value if isinstance(a, ast.Constant) else fest.get(getattr(a, "id", None)) for a in k.args[:2])
        if isinstance(datei, str) and isinstance(name, str) and all(w.arg for w in k.keywords):
            raus.append(_Bedarf(datei, name, len(k.args) - 2, tuple(sorted(w.arg for w in k.keywords))))
    return raus


SPEICHER = """
Completer<void>? _tor; // solange es zu ist, antwortet der Speicher nicht: Die App lädt noch
var _gefragt = 0;

void _ladenHalten() {
  _tor = Completer<void>();
  _gefragt = 0;
}

int? _ladenWeiter() {
  if (_tor == null) return null;
  _tor!.complete();
  _tor = null;
  return _gefragt;
}

Future<T> _sobaldOffen<T>(Future<T> Function() lies) {
  final tor = _tor, wert = lies(); // der Stand vom Augenblick der Frage, wie auf dem Gerät
  if (tor == null) return wert;
  _gefragt++;
  return tor.future.then((_) => wert);
}

var _dauert = Duration.zero; // wie lange das Gerät zum Speichern braucht
var _offen = 0;

void _langsam(bool ja) => _dauert = Duration(milliseconds: ja ? 400 : 0);

bool _speichert() => _offen > 0;

Future<bool> _geschrieben(Future<bool> da) async { // der Wert liegt gleich da, die App erfährt es erst nach _dauert
  if (_dauert == Duration.zero) return da;
  _offen++;
  final ja = await da;
  await Future<void>.delayed(_dauert);
  _offen--;
  return ja;
}

final class _Geraet extends InMemorySharedPreferencesAsync {
  _Geraet() : super.empty();
  @override
  Future<bool> setString(String k, String v, SharedPreferencesOptions o) => _geschrieben(super.setString(k, v, o));
  @override
  Future<bool> setBool(String k, bool v, SharedPreferencesOptions o) => _geschrieben(super.setBool(k, v, o));
  @override
  Future<bool> setInt(String k, int v, SharedPreferencesOptions o) => _geschrieben(super.setInt(k, v, o));
  @override
  Future<bool> setDouble(String k, double v, SharedPreferencesOptions o) => _geschrieben(super.setDouble(k, v, o));
  @override
  Future<bool> setStringList(String k, List<String> v, SharedPreferencesOptions o) =>
      _geschrieben(super.setStringList(k, v, o));
  @override
  Future<bool> clear(ClearPreferencesParameters p, SharedPreferencesOptions o) => _geschrieben(super.clear(p, o));
  @override
  Future<String?> getString(String k, SharedPreferencesOptions o) => _sobaldOffen(() => super.getString(k, o));
  @override
  Future<bool?> getBool(String k, SharedPreferencesOptions o) => _sobaldOffen(() => super.getBool(k, o));
  @override
  Future<int?> getInt(String k, SharedPreferencesOptions o) => _sobaldOffen(() => super.getInt(k, o));
  @override
  Future<double?> getDouble(String k, SharedPreferencesOptions o) => _sobaldOffen(() => super.getDouble(k, o));
  @override
  Future<List<String>?> getStringList(String k, SharedPreferencesOptions o) =>
      _sobaldOffen(() => super.getStringList(k, o));
  @override
  Future<Set<String>> getKeys(GetPreferencesParameters p, SharedPreferencesOptions o) =>
      _sobaldOffen(() => super.getKeys(p, o));
  @override
  Future<Map<String, Object>> getPreferences(GetPreferencesParameters p, SharedPreferencesOptions o) =>
      _sobaldOffen(() => super.getPreferences(p, o));
  Future<Map<String, Object>> alles() => super.getPreferences(const GetPreferencesParameters(filter: _alles), _so);
}

final class _AltesGeraet extends InMemorySharedPreferencesStore {
  _AltesGeraet(super.data) : super.withData();
  @override
  Future<bool> setValue(String art, String k, Object v) => _geschrieben(super.setValue(art, k, v));
  @override
  Future<bool> remove(String k) => _geschrieben(super.remove(k));
  @override
  Future<Map<String, Object>> getAllWithParameters(GetAllParameters p) =>
      _sobaldOffen(() => super.getAllWithParameters(p));
  Future<Map<String, Object>> alles() =>
      super.getAllWithParameters(GetAllParameters(filter: PreferencesFilter(prefix: 'flutter.')));
}

final _speicher = _Geraet();
var _altes = _AltesGeraet({});
const _so = SharedPreferencesOptions();
const _alles = PreferencesFilters();

void _speicherSetzen(Map<String, Object> werte) {
  SharedPreferencesAsyncPlatform.instance = _speicher;
  _speicher.clear(const ClearPreferencesParameters(filter: _alles), _so);
  for (final MapEntry(:key, :value) in werte.entries) {
    switch (value) {
      case String():
        _speicher.setString(key, value, _so);
      case int():
        _speicher.setInt(key, value, _so);
      case double():
        _speicher.setDouble(key, value, _so);
      case bool():
        _speicher.setBool(key, value, _so);
      case List<String>():
        _speicher.setStringList(key, value, _so);
    }
  }
  SharedPreferences.resetStatic();
  SharedPreferencesStorePlatform.instance = _altes = _AltesGeraet({
    for (final e in werte.entries) 'flutter.${e.key}': e.value,
  });
}

Future<Map<String, Object?>> _speicherLesen() async => {
  for (final e in (await _altes.alles()).entries) e.key.replaceFirst('flutter.', ''): e.value,
  ...await _speicher.alles(),
};
"""
SPEICHER_IMPORTE = """import 'dart:async';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:shared_preferences_platform_interface/in_memory_shared_preferences_async.dart';
import 'package:shared_preferences_platform_interface/shared_preferences_async_platform_interface.dart';
import 'package:shared_preferences_platform_interface/shared_preferences_platform_interface.dart';
import 'package:shared_preferences_platform_interface/types.dart';
"""

# Endet der Lauf von pytest, wie auch immer, endet flutter test mit allem, was es startete: Die Shell davor liest aus
# einer Leitung, die nur dieser Lauf offen hält (wie der Server der Brücke zu PHP, Kit-BL-643).
WACHE = """exec 3<&0
"$@" 3<&- </dev/null &
kind=$!
(read -r x <&3; kill -9 "-$$") &
wache=$!
wait "$kind"
code=$?
kill "$wache" 2>/dev/null
exit "$code"
"""


class _Uebersetzt(Exception):
    """Der Treiber ließ sich nicht übersetzen: [(Datei ab der Werkstatt, Zeile, Spalte, Meldung)]."""

    def __init__(self, fehler, log):
        super().__init__(log)
        self.fehler, self.log = fehler, log


class _Treiber:
    """Der laufende flutter test; er nimmt Befehle an, bis pytest endet."""

    def __init__(self, werkstatt, quelltext):
        ordner = werkstatt.bereit()
        _schreibe(ordner / "test" / "flutterbruecke_app.dart", (HIER / "flutterbruecke_app.dart").read_bytes())
        _schreibe(ordner / "test" / "treiber_test.dart", quelltext.encode())
        self.temp = ordner / "tmp"
        shutil.rmtree(self.temp, ignore_errors=True)
        self.log = ordner / "treiber.log"
        befehl = werkstatt.befehl("test", "--no-pub", "--timeout", "none", "--reporter", "expanded",
                                  "test/treiber_test.dart")
        if os.name != "nt":
            befehl = ["sh", "-c", WACHE, "flutterbruecke", *befehl]
        with socket.socket() as horcher, open(self.log, "wb") as aus:
            horcher.bind(("127.0.0.1", 0))
            horcher.listen(1)
            horcher.settimeout(0.1)
            umgebung = {**werkstatt.umgebung(ordner),
                        "FLUTTERBRUECKE_LEITUNG": str(horcher.getsockname()[1])}
            self.prozess = subprocess.Popen(befehl, cwd=ordner, env=umgebung, stdin=subprocess.PIPE, stdout=aus,
                                            stderr=subprocess.STDOUT, start_new_session=True)
            ende = time.monotonic() + START_S
            while True:
                try:
                    self.leitung, _ = horcher.accept()
                    break
                except TimeoutError:
                    if self.prozess.poll() is None and time.monotonic() < ende:
                        continue
                    self.schluss()
                    log = self.log.read_text(encoding="utf-8", errors="replace")
                    raise _Uebersetzt(_fehler_im_log(log), log) from None
        self.antworten = self.leitung.makefile("r", encoding="utf-8", newline="\n")
        self.test = None  # der Test, dessen Gerät gerade offen ist
        self.offen = False  # ob ein with app() läuft

    def frage(self, befehl):
        """Ein Befehl, eine Antwort; bricht die App ab oder hängt sie, ist der Treiber zu Ende."""
        self.leitung.settimeout(FRIST_S + befehl.get("sekunden", 0))
        try:
            self.leitung.sendall(json.dumps(befehl).encode() + b"\n")
            zeile = self.antworten.readline()
        except TimeoutError:
            self.schluss()
            raise RuntimeError(SCHEITERT + f"Der Code lief länger als {FRIST_S} s, etwa eine Schleife, die nie endet") \
                from None
        except OSError:
            zeile = ""
        if not zeile:
            self.schluss()
            log = self.log.read_text(encoding="utf-8", errors="replace")
            raise RuntimeError(SCHEITERT + "Die App brach ab: " + _ende_des_logs(log))
        return _aus_json(json.loads(zeile))

    def laeuft(self):
        return self.prozess.poll() is None

    def schluss(self):
        with contextlib.suppress(AttributeError, OSError):
            self.leitung.close()
        with contextlib.suppress(OSError):
            self.prozess.stdin.close()
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.prozess.pid)], capture_output=True, check=False)
        try:
            self.prozess.wait(timeout=10)
        except subprocess.TimeoutExpired:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(self.prozess.pid, signal.SIGKILL)
            self.prozess.wait()
        shutil.rmtree(self.temp, ignore_errors=True)  # 150 MB, die der nächste Start ohnehin neu schreibt


_FEHLER = re.compile(r"^(?:file://\S*/)?((?:lib|test)/\S+\.dart):(\d+):(\d+): Error: (.*)$", re.M)


def _fehler_im_log(log):
    return [(m[1], int(m[2]), int(m[3]), m[4].strip()) for m in _FEHLER.finditer(log)]


class _Bruecke:
    """Was ein Lauf von pytest offen hält: die Werkstatt, den Treiber und das Gerät des laufenden Tests."""

    def __init__(self):
        self.werkstatt = _Werkstatt()
        self.treiber = None
        self.quellen = None  # Namen, Zeiten und Größen der Dateien in src/, für die der Treiber gilt
        self.stand = None
        self.code = None
        self.bedarf = []
        self.schlecht = {}  # Stück → Meldung: was sich am Stand nicht übersetzen lässt
        self.gescheitert = {}  # Quelltext → Meldung: womit der Treiber am Stand gar nicht startet
        self.ablage = None  # (Test, Werte): was ablegen hinlegte, bevor der Test ein Gerät hatte
        self.reine = {}  # je Datei der Prozess für reines Dart, je Test neue
        self.reine_test = None
        atexit.register(self.ende)

    def ende(self):
        for p in (self.treiber, *self.reine.values()):
            if p:
                p.schluss()
        self.treiber, self.reine = None, {}

    def frei(self):
        """Das Ende für immer: Auch die Werkstatt gehört dem Nächsten."""
        self.ende()
        atexit.unregister(self.ende)
        self.werkstatt.frei()
        self.quellen = None

    def _quellen(self):
        return tuple((str(p), s.st_mtime_ns, s.st_size) for p in sorted((WURZEL / QUELLE).rglob("*.dart"))
                     for s in [p.stat()])

    def _frisch(self):
        """Ob der Code seit dem letzten Mal derselbe ist; sonst beginnt alles neu."""
        jetzt = self._quellen()
        if jetzt != self.quellen:
            self.ende()
            self.quellen, self.stand, self.code = jetzt, None, _Code(self.werkstatt.paket)
            self.schlecht, self.gescheitert = {}, {}

    def datei(self, name):
        """Der Pfad einer Datei des Codes; BrueckenFehler, wenn es sie nicht gibt oder sie nicht in src/ liegt."""
        pfad = (WURZEL / name).resolve()
        if not pfad.is_file():
            raise BrueckenFehler(f"{name}: die Datei gibt es nicht")
        if (WURZEL / QUELLE).resolve() not in pfad.parents or pfad.suffix != ".dart":
            raise BrueckenFehler(f"{name}: die Brücke ruft nur Code aus {QUELLE}/ auf")
        self._frisch()
        return pfad

    def braucht_flutter(self, pfad):
        """Ob die Datei Flutter mitbringt, selbst oder über einen Import; dann läuft sie in der App."""
        fremd = {p for p in self.code.pakete(pfad) if not p.startswith("dart:")}
        if "dart:ui" in self.code.pakete(pfad) or fremd & {"flutter", "material_ui", "cupertino_ui"}:
            return True
        if not fremd:
            return False
        graph = json.loads((self.werkstatt.bereit() / ".dart_tool" / "package_graph.json").read_text())
        kanten = {p["name"]: p.get("dependencies", []) for p in graph["packages"]}
        gesehen, offen = set(), list(fremd)
        while offen:
            if (p := offen.pop()) not in gesehen:
                gesehen.add(p)
                offen += kanten.get(p, [])
        return "flutter" in gesehen

    # --- der erzeugte Teil des Treibers ---------------------------------------------------------------------------

    def _zeile(self, b, prefix):
        werte = [f"w({i})" for i in range(b.zahl)] + [f"{n}: w('{n}')" for n in b.benannt]
        datei = self.code[(WURZEL / b.datei).resolve()]
        name = b.name
        if name in datei.funktionen or name in datei.klassen or "." in name:
            return f"{prefix}.{name}({', '.join(werte)})"
        return f"{prefix}.{name}"

    def _typ(self, name, k, datei, prefix):
        """Die Zeile, die aus einem dict ein Objekt der Klasse macht; fehlt ein Wert, gilt die Vorgabe des
        Konstruktors."""
        klasse = f"{prefix[datei]}.{name}"
        if k["json"]:
            return f"typ<{klasse}>((v) => {klasse}.fromJson((v! as Map).cast<String, dynamic>()));"
        von = {n: prefix[p] for p in reversed(self.code.huelle(datei)) for d in [self.code[p]]
               for n in (*d.klassen, *d.aufzaehlungen, *d.funktionen, *d.werte)}
        teile = []
        for p, benannt, pflicht, vorgabe in k["bau"]:
            wert = f"w('{p}')"
            if not pflicht and vorgabe is not None:  # Stufe.mittel aus der Datei heißt im Treiber d1.Stufe.mittel
                genau = re.sub(r"(?<![\w.$'\"])[A-Za-z]\w*", lambda m: f"{von[m[0]]}.{m[0]}" if m[0] in von else m[0],
                               vorgabe)
                wert = f"w.hat('{p}') ? {wert} : {genau}"
            teile.append(f"{p}: {wert}" if benannt else wert)
        return (f"typ<{klasse}>((v) {{ final w = Werte(const [], (v! as Map).cast<String, Object?>()); "
                f"return {klasse}({', '.join(teile)}); }});")

    def _quelltext(self, wahl, ohne):
        """Die Datei treiber_test.dart für diese Aufrufe und je Zeile, wofür sie steht."""
        dateien = []
        for b in wahl:
            dateien += [p for p in self.code.huelle((WURZEL / b.datei).resolve()) if p not in dateien]
        prefix = {p: f"d{i}" for i, p in enumerate(dateien)}
        speicher = re.search(rb"^\s+shared_preferences\s*:", self.werkstatt.angabe, re.M)
        neu = re.search(rb"^\s+material_ui\s*:", self.werkstatt.angabe, re.M)
        zeilen = ["// Erzeugt von flutterbruecke.py, nicht von Hand ändern.", "// ignore_for_file: type=lint"]
        zeilen += [f"import 'package:{'material_ui/material_ui' if neu else 'flutter/material'}.dart' as m;"]
        zeilen += SPEICHER_IMPORTE.splitlines() if speicher else []
        zeilen += [f"import 'package:{self.werkstatt.paket}/{p.relative_to((WURZEL / QUELLE).resolve()).as_posix()}' "
                   f"as {prefix[p]};" for p in dateien]
        zeilen += ["import 'flutterbruecke_app.dart';", *(SPEICHER.splitlines() if speicher else [])]
        wofuer = {}
        zeilen += ["void main() => treiber(Teile(", "  stuecke: {"]
        for b in wahl:
            zeilen.append(f"    r'{b.stueck}': (w) => {self._zeile(b, prefix[(WURZEL / b.datei).resolve()])},")
            wofuer[len(zeilen)] = b.stueck
        zeilen += ["  },", "  typen: () {"]
        for p in dateien:
            klassen = {n: self._typ(n, k, p, prefix) for n, k in self.code[p].klassen.items()
                       if not n.startswith("_") and (k["json"] or k["bau"])}
            klassen |= {n: f"typ<{prefix[p]}.{n}>((v) => {prefix[p]}.{n}.values.byName(v! as String));"
                        for n in self.code[p].aufzaehlungen if not n.startswith("_")}
            for n, zeile in klassen.items():
                if f"{p}|{n}" not in ohne:
                    zeilen.append("    " + zeile)
                    wofuer[len(zeilen)] = f"{p}|{n}"
        # Wie die App im Gerüst: Was Flutter selbst beschriftet, etwa den Kalender, ist deutsch
        deutsch = ("locale: const m.Locale('de'), supportedLocales: const [m.Locale('de')], "
                   "localizationsDelegates: m.GlobalMaterialLocalizations.delegates, ") if neu else ""
        zeilen += ["  },", f"  huelle: (kind) => m.MaterialApp({deutsch}home: m.Scaffold(body: kind)),"]
        if speicher:
            zeilen += ["  speicherSetzen: _speicherSetzen,", "  speicherNeuLesen: SharedPreferences.resetStatic,",
                       "  speicherLesen: _speicherLesen,", "  ladenHalten: _ladenHalten,",
                       "  ladenWeiter: _ladenWeiter,", "  langsam: _langsam,", "  speichert: _speichert,"]
        return "\n".join([*zeilen, "));", ""]), wofuer

    def _aussicht(self, b):
        """Ob es zu diesem Aufruf Code gibt; ein Test für etwas, das noch keiner schrieb, hält die anderen nicht auf."""
        pfad = (WURZEL / b.datei).resolve()
        if not pfad.is_file() or pfad.suffix != ".dart" or (WURZEL / QUELLE).resolve() not in pfad.parents:
            return False
        d, name = self.code[pfad], b.name.split(".")[0]
        return name in d.funktionen or name in d.klassen or name in d.werte

    def nimmt(self, datei, widget, name):
        """Ob das Widget einen Wert mit diesem Namen nimmt."""
        pfad = self.datei(datei)  # liest den Code; beim ersten Aufruf eines Laufs gibt es ihn vorher nicht
        return name in self.code[pfad].klassen.get(widget, {}).get("nimmt", ())

    def app(self, noetig):
        """Der laufende Treiber, der noetig kennt."""
        self._frisch()
        if noetig.stueck in self.schlecht:  # die laufende App bleibt für die anderen Tests
            raise RuntimeError(SCHEITERT + self.schlecht[noetig.stueck])
        if self.treiber and not self.treiber.laeuft():
            self.treiber = None
        if self.treiber and noetig in self.bedarf:
            return self.treiber
        if self.treiber:
            self.treiber.schluss()
            self.treiber = None
        self.stand = self.stand or self.werkstatt.abgleichen()
        merkzettel = self.werkstatt.ordner / "schlecht.json"
        with contextlib.suppress(OSError, ValueError):
            alt = json.loads(merkzettel.read_text(encoding="utf-8"))
            if alt.get("stand") == self.stand:
                self.schlecht = {**alt["schlecht"], **self.schlecht}
        alle = [noetig, *(b for pfad in sorted(HIER.glob("test_*.py")) for b in _aufrufe_im_test(pfad)
                          if self._aussicht(b) and self.braucht_flutter((WURZEL / b.datei).resolve())
                          or b.name == "main" and self._aussicht(b))]
        alle = sorted(dict.fromkeys([*alle, *self.bedarf]), key=lambda b: b.stueck)
        nur = False
        while True:
            if noetig.stueck in self.schlecht:
                raise RuntimeError(SCHEITERT + self.schlecht[noetig.stueck])
            wahl = [noetig] if nur else [b for b in alle if b.stueck not in self.schlecht]
            text, wofuer = self._quelltext(wahl, self.schlecht)
            if text in self.gescheitert:
                raise RuntimeError(self.gescheitert[text])
            try:
                self.treiber = _Treiber(self.werkstatt, text)
                self.bedarf = wahl
                return self.treiber
            except _Uebersetzt as e:
                neu = self._zuordnen(e.fehler, wahl, wofuer)
                if neu:
                    self.schlecht |= neu
                    with contextlib.suppress(OSError):
                        merkzettel.write_text(json.dumps({"stand": self.stand, "schlecht": self.schlecht}),
                                              encoding="utf-8")
                elif nur or len(wahl) == 1:
                    self.gescheitert[text] = SCHEITERT + _ende_des_logs(e.log)
                    raise RuntimeError(self.gescheitert[text]) from None
                nur = nur or not neu

    def _zuordnen(self, fehler, wahl, wofuer):
        """Welche Aufrufe an welchem Fehler scheitern: am eigenen oder an einer Datei, die sie mitbringen."""
        neu = {}
        for datei, zeile, spalte, meldung in fehler:
            if datei.startswith("lib/"):
                pfad = (WURZEL / QUELLE / datei[4:]).resolve()
                text = f"{QUELLE}/{datei[4:]}:{zeile}:{spalte}: {meldung}"
                for b in wahl:
                    if b.stueck not in neu and pfad in self.code.huelle((WURZEL / b.datei).resolve()):
                        neu[b.stueck] = text
            elif zeile in wofuer and wofuer[zeile] not in neu:
                stueck = wofuer[zeile]
                neu[stueck] = f"{' '.join(stueck.split('|')[:2])} {PASST_NICHT}: {meldung}"
        return neu

    # --- das Gerät eines Tests --------------------------------------------------------------------------------------

    def laufendes(self):
        """Der Treiber, wenn der laufende Test darin schon ein Gerät hat; sonst None."""
        t = self.treiber
        return t if t and t.laeuft() and t.test == _test() else None

    def geraet(self, noetig):
        """Der Treiber mit dem Gerät des laufenden Tests: Beginnt ein neuer Test, ist es leer. Braucht ein Aufruf, den
        _aufrufe_im_test nicht fand, mitten im Test einen neuen Treiber, zieht das Gespeicherte mit um."""
        test, vorher = _test(), self.treiber
        liegt = self.ablage[1] if self.ablage and self.ablage[0] == test else {}
        eigenes = self.laufendes()
        if eigenes and noetig not in self.bedarf and noetig.stueck not in self.schlecht:
            if eigenes.offen:
                raise BrueckenFehler(f"{noetig.name} aus {noetig.datei} ruft der Test erst, wenn die App schon läuft; "
                                     "schreib Datei und Name als Text in den Aufruf, dann kennt ihn die Brücke vorher")
            liegt = _werte(eigenes.frage({"tu": "gespeichert"}))
        t = self.app(noetig)
        if t is not vorher or t.test != test:
            if t.test is not None:
                t.frage({"tu": "ende"})
            t.test, t.offen, self.ablage = test, False, None
            t.frage({"tu": "geraet", "breite": HANDY[0], "hoehe": HANDY[1], "speicher": liegt})
        return t

    def aussortieren(self, t):
        """Beendet einen Treiber, in dem Reste einer App hängen: Sie brach beim Beenden ab, und jeder Test danach wäre
        rot, auch ein richtiger. Was auf dem Gerät liegt, zieht in den nächsten um."""
        self.ablage = (t.test, _werte(t.frage({"tu": "gespeichert"})))
        t.schluss()

    def rein(self, pfad):
        """Der Prozess für reines Dart, je Test und je Datei ein neuer: Von einem Test zum nächsten bleibt nichts."""
        if self.reine_test != _test():
            for p in self.reine.values():
                p.schluss()
            self.reine, self.reine_test = {}, _test()
        if pfad not in self.reine or not self.reine[pfad].laeuft():
            if alt := self.reine.pop(pfad, None):
                alt.schluss()
            self.reine[pfad] = _Rein(self.werkstatt, self.code, pfad)
        return self.reine[pfad]


class _Rein:
    """Ein Prozess von dart mit einer Datei ohne Flutter (flutterbruecke_rufe.dart): Er liest sie, wo sie liegt."""

    def __init__(self, werkstatt, code, pfad):
        eigen = {"name": werkstatt.paket, "rootUri": WURZEL.as_uri() + "/", "packageUri": QUELLE + "/"}
        fremd = [p for p in code.pakete(pfad) if not p.startswith("dart:")]
        angabe = {"configVersion": 2, "packages": [eigen]}
        if fremd:
            angabe = json.loads((werkstatt.bereit() / ".dart_tool" / "package_config.json").read_text())
            angabe["packages"] = [eigen if p["name"] == werkstatt.paket else p for p in angabe["packages"]]
        self.ordner = Path(tempfile.mkdtemp(prefix="flutterbruecke-"))
        (self.ordner / "package_config.json").write_text(json.dumps(angabe))
        ziel = f"package:{werkstatt.paket}/{pfad.relative_to((WURZEL / QUELLE).resolve()).as_posix()}"
        dart = werkstatt.flutter / "bin" / "cache" / "dart-sdk" / "bin" / ("dart.exe" if os.name == "nt" else "dart")
        self.fehlerlog = open(self.ordner / "fehler.log", "w+", encoding="utf-8", errors="replace")
        self.prozess = subprocess.Popen(
            [str(dart), f"--packages={self.ordner / 'package_config.json'}", str(HIER / "flutterbruecke_rufe.dart"),
             ziel],
            cwd=WURZEL, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.fehlerlog, text=True,
            encoding="utf-8", errors="replace", start_new_session=True,
            env={**os.environ, "DART_SUPPRESS_ANALYTICS": "true"})
        antwort = self._lies()
        if not antwort.get("laedt"):
            self.schluss()
            raise RuntimeError(SCHEITERT + _meldung_zum_code(antwort.get("text", ""), werkstatt.paket))

    def laeuft(self):
        return self.prozess.poll() is None

    def _lies(self):
        """Die nächste Zeile; hängt der Code, endet der Prozess nach FRIST_S Sekunden."""
        import threading
        zu_spaet = threading.Event()

        def ab():
            zu_spaet.set()
            self._toete()
        uhr = threading.Timer(FRIST_S, ab)
        uhr.start()
        try:
            zeile = self.prozess.stdout.readline()
        finally:
            uhr.cancel()
        if zeile:
            return _aus_json(json.loads(zeile))
        self.prozess.wait()
        self.fehlerlog.seek(0)
        log = self.fehlerlog.read()
        self.schluss()
        if zu_spaet.is_set():
            raise RuntimeError(SCHEITERT + f"Der Code lief länger als {FRIST_S} s, etwa eine Schleife, die nie endet")
        raise RuntimeError(SCHEITERT + "Dart brach ab: " + _ende_des_logs(log))

    def frage(self, befehl):
        with contextlib.suppress(OSError):
            self.prozess.stdin.write(json.dumps(befehl) + "\n")
            self.prozess.stdin.flush()
        return self._lies()

    def _toete(self):
        with contextlib.suppress(OSError):
            if os.name == "nt":
                self.prozess.kill()
            else:
                os.killpg(self.prozess.pid, signal.SIGKILL)

    def schluss(self):
        self._toete()
        self.prozess.wait()
        for f in (self.prozess.stdin, self.prozess.stdout, self.fehlerlog):
            with contextlib.suppress(OSError):
                f.close()
        shutil.rmtree(self.ordner, ignore_errors=True)


def _meldung_zum_code(text, paket):
    """Die erste Zeile mit einem Fehler des Übersetzers, der Ort ab src/."""
    m = re.search(rf"^(?:\S*?package:{paket}/|(?:\S*/)?{QUELLE}/)(\S+?\.dart):(\d+):(\d+): Error: (.*)$", text, re.M)
    return f"{QUELLE}/{m[1]}:{m[2]}:{m[3]}: {m[4]}" if m else _ende_des_logs(text)


def _test():
    """Der laufende Test, wie pytest ihn nennt."""
    return os.environ.get("PYTEST_CURRENT_TEST", "").rsplit(" ", 1)[0]


_LAUF = []


def _bruecke():
    if not _LAUF:
        _LAUF.append(_Bruecke())
    return _LAUF[0]


def _werte(antwort, bedient=False):
    """Das Ergebnis einer Antwort, oder die Ausnahme, die sie trägt; bedient wie bei DartFehler."""
    if "aufruf" in antwort:
        raise BrueckenFehler(antwort["aufruf"])
    fehler = antwort.get("fehler")
    if fehler:
        erster = fehler[0] if isinstance(fehler, list) else {"art": fehler, **antwort}
        raise DartFehler(erster["art"], erster["text"], erster.get("ort", ""), erster.get("dateien", ()), bedient)
    if "fehlt" in antwort:
        raise AssertionError(antwort["fehlt"])
    return antwort.get("wert")


def rufe(datei, name, /, *argumente, **benannt):
    """Ruft name aus datei (ab der Wurzel des Projekts, etwa "src/logik/aufgaben.dart") auf: eine Funktion, eine
    Konstante oder Klasse.methode; ihr Ergebnis oder DartFehler. Stehen die Argumente als eine Liste da und passt der
    Aufruf so nicht, gilt ihr Inhalt: rufe(…, "dazu", [zettel, "Milch"])."""
    return _auch_als_liste(_rufe, argumente, datei, name, benannt)


def objekt(datei, name, /, *argumente, **benannt):
    """Ein Objekt aus datei, das bis zum Ende des Tests seinen Zustand behält; name ist seine Klasse, ein benannter
    Konstruktor (Liste.leer) oder eine Funktion, die es liefert. Danach ruft o.methode(…) eine Methode auf, o.feld liest
    ein Feld und o.feld = wert setzt es. Für eine Klasse, deren Methoden nichts zurückgeben, weil sie sich selbst
    ändert."""
    return _auch_als_liste(_objekt, argumente, datei, name, benannt)


def _auch_als_liste(tu, argumente, datei, name, benannt):
    try:
        return tu(datei, name, argumente, benannt)
    except (BrueckenFehler, RuntimeError) as fehler:
        if len(argumente) != 1 or not isinstance(argumente[0], (list, tuple)) or not (
                isinstance(fehler, BrueckenFehler) or PASST_NICHT in str(fehler)):
            raise
        with contextlib.suppress(BrueckenFehler):
            return tu(datei, name, argumente[0], benannt)
        raise


def _hin(argumente, benannt):
    """Die Argumente eines Aufrufs, wie sie über die Brücke gehen."""
    return {"args": [_nach_json(a, f"Argument {i + 1}") for i, a in enumerate(argumente)],
            "benannt": {k: _nach_json(v, k) for k, v in benannt.items()}}


def _aus_reinem(name, antwort):
    """Das Ergebnis eines Aufrufs in reinem Dart. Ein TypeError ohne Ort im Code ist ein Argument der falschen Art: Der
    Code lief nie, der Fehler liegt am Test."""
    if antwort.get("fehler") == "TypeError" and not antwort.get("ort"):
        raise BrueckenFehler(f"{name}: {antwort['text']}")
    return _werte(antwort)


def _objekt(datei, name, argumente, benannt):
    b = _bruecke()
    pfad = b.datei(datei)
    if b.braucht_flutter(pfad):
        raise BrueckenFehler(f"{datei} bringt Flutter mit; ein Objekt daraus hält die Brücke nicht fest. Prüf es über "
                             "die Seite (app, zeige) oder eine Funktion (rufe)")
    prozess = b.rein(pfad)
    return _Objekt(prozess, _aus_reinem(name, prozess.frage({"neu": name, **_hin(argumente, benannt)})))


class _Objekt:
    """Ein Objekt des Codes, das im Prozess der Brücke liegt (objekt); gleich ist es dem dict seiner Felder."""

    def __init__(self, prozess, da):
        self.__dict__.update(_prozess=prozess, _da=da)

    def _frage(self, ruf="", args=(), benannt=None, **mehr):
        name = f"{self._da['klasse']}.{ruf or mehr.get('setze', '')}"
        if not self._prozess.laeuft():
            raise BrueckenFehler(f"{name}: das Objekt gibt es nicht mehr; es gilt nur in dem Test, der es anlegt")
        return _aus_reinem(name, self._prozess.frage(
            {"an": self._da["nr"], "ruf": ruf, **_hin(args, benannt or {}), **mehr}))

    def __getattr__(self, name):
        da = self.__dict__.get("_da")
        if da is None or name.startswith("__"):  # danach sehen Python und pytest selbst
            raise AttributeError(name)
        if name in da["methoden"]:
            return lambda *args, **benannt: self._frage(name, args, benannt)
        if name in da["felder"]:
            return self._frage(name)
        hat = ", ".join([*(f"{m}(…)" for m in da["methoden"]), *da["felder"]])
        raise BrueckenFehler(f"{da['klasse']} hat kein öffentliches {name}; es hat {hat or 'nichts'}")

    def __setattr__(self, name, wert):
        self._frage(setze=name, args=(wert,))

    def __eq__(self, anderes):
        return self._frage(alles=True) == anderes

    def __repr__(self):
        return f"{self._da['klasse']}{self._frage(alles=True) if self._prozess.laeuft() else ''}"


def _rufe(datei, name, argumente, benannt):
    b = _bruecke()
    pfad = b.datei(datei)
    if not b.braucht_flutter(pfad):
        return _aus_reinem(name, b.rein(pfad).frage({"ruf": name, **_hin(argumente, benannt)}))
    hin = _hin(argumente, benannt)
    args, mit = hin["args"], hin["benannt"]
    if not b._aussicht(_Bedarf(datei, name)):
        raise BrueckenFehler(f"{name} gibt es in {datei} nicht")
    bedarf = _Bedarf(datei, name, len(args), tuple(sorted(mit)))
    antwort = b.geraet(bedarf).frage({"tu": "rufe", "stueck": bedarf.stueck, "name": name, "args": args,
                                      "benannt": mit})
    return _werte(antwort)


def gespeichert():
    """Was in diesem Test auf dem Gerät liegt, als dict: je Schlüssel sein Wert; leer, wenn noch nichts da ist."""
    b = _bruecke()
    if t := b.laufendes():
        return _werte(t.frage({"tu": "gespeichert"}))
    return dict(b.ablage[1]) if b.ablage and b.ablage[0] == _test() else {}


def ablegen(werte):
    """Danach liegt genau das auf dem Gerät dieses Tests, als hätte die App es gespeichert, je Schlüssel ein Text, eine
    Zahl, True/False oder eine Liste von Texten; alles andere wird zu JSON. ablegen({}) leert es."""
    b, neu = _bruecke(), _fuers_geraet(werte)
    if t := b.laufendes():
        _werte(t.frage({"tu": "ablegen", "speicher": neu}))
    else:
        b.ablage = _test(), neu


class _Aufrufe(dict):
    """Je Merker seine Aufrufe; ein Merker ohne Aufruf hat die leere Liste."""

    def __missing__(self, name):
        return []


class App:
    """Die App auf dem Gerät (siehe oben)."""

    def __init__(self, treiber):
        self._treiber = treiber
        self._texte = []
        self._bedient = False
        self.aufrufe = _Aufrufe()

    def _tu(self, tu, **angaben):
        antwort = self._treiber.frage({"tu": tu, **{k: _nach_json(v, k) for k, v in angaben.items() if v is not None}})
        self._texte = antwort.get("texte", self._texte)
        self.aufrufe = _Aufrufe(antwort.get("aufrufe", {}))
        return _werte(antwort, self._bedient)

    def __repr__(self):
        return "App, zu sehen: " + (", ".join(f"„{t}“" for t in self._texte) or "kein Text")

    def druecke(self, was, bei=None, nr=None, mal=1):
        """Mit mal=2 zweimal so schnell hintereinander, wie ein Mensch doppelt tippt."""
        if isinstance(mal, bool) or not isinstance(mal, int) or not 1 <= mal <= 5:
            raise BrueckenFehler(f"mal ist eine Zahl von 1 bis 5, nicht {mal!r}")
        self._tu("druecke", was=was, bei=bei, nr=nr, mal=mal if mal > 1 else None)

    def halte(self, was, bei=None, nr=None):
        """Lange drücken."""
        self._tu("halte", was=was, bei=bei, nr=nr)

    def tippe(self, feld, text):
        """Schreibt text in das Feld (und ersetzt, was darin steht); danach ist die Tastatur offen."""
        self._tu("tippe", feld=feld, text=text)

    def bestaetige(self, feld=None):
        """Die Taste Fertig der Tastatur, im Feld, in dem man zuletzt schrieb."""
        self._tu("bestaetige", feld=feld)

    def waehle_tag(self, tag):
        """Wählt im offenen Kalender diesen Tag, gleich welcher Monat zu sehen ist, und bestätigt mit OK."""
        if not isinstance(tag, datetime.date):
            raise BrueckenFehler(f"waehle_tag braucht einen Tag, etwa date(2027, 1, 7), nicht {tag!r}")
        self._tu("waehle_tag", tag=datetime.date(tag.year, tag.month, tag.day))

    def wische(self, richtung, was=None, bei=None, nr=None):
        """Wischt nach "links", "rechts", "hoch" oder "runter", auf dem genannten Baustein oder in der Mitte."""
        self._tu("wische", richtung=richtung, was=was, bei=bei, nr=nr)

    def ziehe(self, was, auf):
        """Hält die Zeile mit was fest und zieht sie auf den Platz der Zeile mit auf (umsortieren)."""
        self._tu("ziehe", was=was, auf=auf)

    def rolle(self, was, bei=None, nr=None):
        """Rollt, bis es zu sehen ist (druecke tut das von selbst)."""
        self._tu("rolle", was=was, bei=bei, nr=nr)

    def zurueck(self):
        """Die Taste Zurück des Handys: schließt die Tastatur, sonst die Seite."""
        self._tu("zurueck")

    def neustart(self, laedt=False):
        """Beendet die App und startet sie neu; was sie speicherte, ist noch da. Mit laedt=True lädt sie es noch, bis
        geladen()."""
        self._tu("neustart", laedt=laedt)

    def geladen(self):
        """Nach laedt=True: Jetzt antwortet das Gerät, und die App hat ihre Daten."""
        self._tu("geladen")

    def warte(self, sekunden):
        """Lässt Zeit vergehen, etwa bis eine Meldung verschwindet; der Test selbst wartet nicht."""
        self._tu("warte", sekunden=sekunden)

    def zeigt(self, was):
        """Ob es auf dem Bildschirm zu sehen ist, ohne zu rollen."""
        return self._tu("zeigt", was=was)

    def texte(self):
        """Alle Texte auf dem Bildschirm, von oben nach unten."""
        self._tu("texte")
        return list(self._texte)

    def schalte(self, was, bei=None, nr=None):
        """Drückt auf den Haken, Schalter oder Knopf zur Wahl in der Zeile mit diesem Text."""
        self._tu("schalte", was=was, bei=bei, nr=nr)

    def haken(self, was, bei=None, nr=None):
        """Ob der Haken oder Schalter in der Zeile mit diesem Text gesetzt ist."""
        return self._tu("haken", was=was, bei=bei, nr=nr)["an"]

    def aktiv(self, was, bei=None, nr=None):
        """Ob man den Knopf drücken oder das Feld ändern kann."""
        return self._tu("aktiv", was=was, bei=bei, nr=nr)

    def stil(self, was, bei=None, nr=None):
        """Wie der Text aussieht: durchgestrichen, unterstrichen, fett, kursiv, groesse, farbe."""
        return self._tu("stil", was=was, bei=bei, nr=nr)

    def lage(self, was, bei=None, nr=None, haken=False):
        """Wo es steht und wie groß es ist: links, oben, rechts, unten, breite und hoehe in Punkten; bei einem Knopf die
        ganze Fläche zum Tippen, bei einem Feld das ganze Feld, sonst der Text. Mit haken=True der Haken oder Schalter
        in der Zeile mit diesem Text (Welle S98, Kit-BL-690)."""
        return self._tu("lage", was=was, bei=bei, nr=nr, haken=True if haken else None)

    def feld(self, name):
        """Der Text in einem Feld."""
        return self._tu("feld", feld=name)["inhalt"]

    def fehler(self, feld):
        """Die Meldung unter einem Feld (errorText); None, wenn dort keine steht."""
        return self._tu("feld", feld=feld)["fehler"]

    def bedienbar(self):
        """Alles, was man bedienen kann und was zu sehen ist, je Eintrag ein dict mit art (feld, knopf, haken, wischbar,
        ziehbar, kalender), name, nr (wenn es den Namen mehrfach gibt) und aktiv; ein feld mit label, hinweis und
        inhalt, ein haken mit gesetzt."""
        return self._tu("bedienbar")

    def veraltet(self):
        """Was auf dem Bildschirm nicht mehr stimmt, je Eintrag ein Satz; leer, wenn alles stimmt. Dazu zeichnet die App
        ihre Seiten neu, wie beim Drehen des Handys; was sie weiß, bleibt. Steht dann etwas anderes da, hat sie nicht
        gezeigt, was sich geändert hat (Kit-BL-676)."""
        return [f"{was}: {wie}" for was, wie in self._veraltet()]

    def _stand(self, tu="bedienbar"):
        """(Was zu sehen und zu bedienen ist, ohne den Platz auf dem Bildschirm; die Texte in ihrer Folge)."""
        teile = [tuple((k, w) for k, w in t.items() if k not in ("x", "y")) for t in self._tu(tu)]
        return Counter([*teile, *(("text", t) for t in self._texte)]), list(self._texte)

    def _veraltet(self, genau=True):
        """[(was, wie)], das Wichtigste zuerst. genau: Was jedes Mal anders ist, eine Uhr oder etwas Zufälliges, zählt
        nicht; das kostet eine Sekunde, wenn sich etwas unterscheidet."""
        vorher, folge = self._stand()
        neu, folge_neu = self._stand("zeichne_neu")
        if neu == vorher and folge_neu == folge:
            return []
        self._tu("ruhe")  # lädt die App beim Zeichnen etwas, ist es jetzt wieder da
        danach, folge_danach = self._stand()
        dazu, weg = (neu - vorher) & (danach - vorher), (vorher - neu) & (vorher - danach)
        if not dazu and not weg and (danach != vorher or folge_danach == folge):
            return []
        if genau:
            time.sleep(1.1)
            self._stand("zeichne_neu")
            self._tu("ruhe")
            if self._stand()[0] - danach:
                return []
        return _was_anders_ist(dazu, weg) or [("Die Reihenfolge", "neu gezeichnet eine andere")]

    def kopiert(self):
        """Der Text, den die App zuletzt in die Zwischenablage legte; None, wenn sie nichts kopierte."""
        return self._tu("kopiert")

    def gespeichert(self):
        """Was auf dem Gerät gespeichert ist, als dict."""
        return self._tu("gespeichert")

    def groesse(self, breite, hoehe):
        """Ein anderer Bildschirm, etwa quer: a.groesse(915, 412)."""
        self._tu("groesse", breite=breite, hoehe=hoehe)

    def bild(self, pfad):
        """Ein Bild des Bildschirms als PNG."""
        self._tu("bild", pfad=str(Path(pfad).resolve()))


def _was_anders_ist(dazu, weg):
    """[(was, wie)] für App.veraltet aus dem, was neu gezeichnet dazukommt, und dem, was fehlt: erst was der Mensch
    nicht mehr bedienen kann, dann was er nicht sieht."""
    def teile(stand):
        return sorted((dict(t) for t in stand if t[0] != "text"),
                      key=lambda t: ("feld knopf haken".find(t["art"]) % 99, str(t)))

    def wer(t):
        return t.get("name") or t.get("label") or t.get("hinweis") or t.get("key") or ""

    def zitat(text):
        return f"„{text}“" if text else "nichts"
    raus, erklaert = [], set()
    for alt in teile(weg):
        gleiche = [t for t in teile(dazu) if (t["art"], wer(t)) == (alt["art"], wer(alt))]
        neu = next((t for t in gleiche if t.get("nr") == alt.get("nr")), gleiche[0] if len(gleiche) == 1 else alt)
        was = {"feld": "Feld", "haken": "Haken bei"}.get(alt["art"], "Knopf") + f" „{wer(alt)}“" * bool(wer(alt))
        if alt.get("inhalt") != neu.get("inhalt"):
            raus.append((was, f"darin steht {zitat(alt['inhalt'])}, neu gezeichnet {zitat(neu['inhalt'])}"))
            erklaert |= {alt["inhalt"], neu["inhalt"], alt["hinweis"]}
        elif alt.get("fehler") != neu.get("fehler"):
            raus.append((was, f"darunter steht {zitat(alt['fehler'])}, neu gezeichnet {zitat(neu['fehler'])}"))
            erklaert |= {alt["fehler"], neu["fehler"]}
        elif alt.get("aktiv") != neu.get("aktiv"):
            raus.append((was, "gesperrt, neu gezeichnet nicht" if neu["aktiv"] else
                         "nicht gesperrt, neu gezeichnet schon"))
        elif alt.get("gesetzt") != neu.get("gesetzt"):
            raus.append((was, "gesetzt, neu gezeichnet nicht" if alt["gesetzt"] else
                         "nicht gesetzt, neu gezeichnet schon"))
    kommt, geht = ([t[1] for t in stand if t[0] == "text" and t[1] not in erklaert] for stand in (dazu, weg))
    if len(kommt) == len(geht) == 1:
        return raus + [(zitat(geht[0]), f"neu gezeichnet {zitat(kommt[0])}")]
    raus += [(zitat(t), "nicht zu sehen, neu gezeichnet schon") for t in kommt]
    raus += [(zitat(t), "noch zu sehen, neu gezeichnet nicht mehr") for t in geht]
    return raus or [(f"„{wer(t)}“", f"{wie} zu bedienen, neu gezeichnet {nun}") for stand, wie, nun in
                    ((dazu, "nicht", "schon"), (weg, "noch", "nicht mehr")) for t in teile(stand)]


@contextlib.contextmanager
def _offen(bedarf, tu, befehl, gespeichert, groesse, langsam=False):
    b = _bruecke()
    b.datei(bedarf.datei)
    if not b._aussicht(bedarf):
        raise BrueckenFehler(f"{bedarf.name} gibt es in {bedarf.datei} nicht")
    t = b.geraet(bedarf)
    if t.offen:
        raise BrueckenFehler("Es läuft schon eine App; ein with app() oder with zeige() je Zeit")
    geraet = {"tu": "geraet", "breite": groesse[0], "hoehe": groesse[1], "langsam": langsam}
    if gespeichert is not None:
        geraet["speicher"] = _fuers_geraet(gespeichert)
    t.frage(geraet)
    t.offen = True
    a = App(t)
    try:
        a._tu(tu, stueck=bedarf.stueck, name=bedarf.name, **befehl)
        a._bedient = not befehl.get("args") and not befehl.get("benannt")
        yield a
    finally:
        t.offen = False
        if t.laeuft():
            with contextlib.suppress(RuntimeError):
                if t.frage({"tu": "ab"}).get("wert"):
                    b.aussortieren(t)


def app(gespeichert=None, groesse=HANDY, laedt=False, langsam=False):
    """with app() as a: startet die App (src/main.dart); gespeichert: was vorher auf dem Gerät liegt; laedt=True: Es
    antwortet erst nach a.geladen(); langsam=True: Speichern dauert so lange wie auf einem langsamen Handy."""
    return _offen(_Bedarf(f"{QUELLE}/{START}", "main"), "start", {"laedt": laedt}, gespeichert, groesse, langsam)


def zeige(datei, widget, /, *argumente, **benannt):
    """with zeige("src/oberflaeche/liste.dart", "Liste", eintraege=[…]) as a: zeigt nur dieses Widget; laedt=True und
    langsam=True wie bei app, außer das Widget hat selbst einen Wert, der so heißt."""
    wie = {n: benannt.pop(n) for n in ("laedt", "langsam") if n in benannt and not _bruecke().nimmt(datei, widget, n)}
    werte = {"args": list(argumente), "benannt": benannt, "laedt": wie.get("laedt", False)}
    bedarf = _Bedarf(datei, widget, len(argumente), tuple(sorted(benannt)))
    return _offen(bedarf, "zeige", werte, None, HANDY, wie.get("langsam", False))


if __name__ == "__main__":  # die Werkstatt vorab einrichten, damit der erste Test nicht darauf wartet
    print(_bruecke().werkstatt.bereit())
    sys.exit(0)
