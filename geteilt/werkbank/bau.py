"""Bau: eine Stufe eines Plans vom lokalen Modell bauen lassen, in bis zu VERSUCHE Versuchen, mit
einem Commit oder einem Übergabe-Bericht."""

import ast
import hashlib
import os
import re
import shutil
import sys
import tempfile
import time
import tokenize
from datetime import datetime
from pathlib import Path

import aenderung
import altbestand
import bashteile
import bauauftrag
import bausteine
import dartguete
import dartteile
import datenbank
import guete
import jsteile
import phpteile
import lmrest
import lmsteuerung
import nachtrag
import nachzug
import openrouter
import kitpfade
import protokoll
import pwshteile
import strom
import teile
import testanpassung
import wege
import wissen
from modellwahl import MODELL_TURBO, MODELL_GROSS, kurzname

PROGRAMM = "werkbank"
DENKSTUFE = "medium"
VERSUCHE = 5
VERSUCHE_IMMER = 3
DENKSTUFE_KNAPP = "low"

EXIT_OK = 0
EXIT_PROGRAMMFEHLER = 1
EXIT_AUFRUF = 2
EXIT_ABGELEHNT = 3
EXIT_LMSTUDIO = 4
EXIT_UEBERGABE = 6
EXIT_ZU_LANG = 7
EXIT_ABGEBROCHEN = 130

AUSGABE_ENDE_ZEICHEN = 3000


class Ablehnung(Exception):
    """Exit 3: der Auftrag wird abgelehnt, bevor das Modell gefragt wird."""


class Uebergabe(Exception):
    """Exit 6: kein Versuch grün, die Wiederholung passt nicht, oder der Commit wurde abgelehnt."""


class ZuLang(Exception):
    """Exit 7 (K25, BL-34): die Antwort ist auch in Teilen leer oder abgeschnitten."""

    def __init__(self, msg, versuch=None):
        super().__init__(msg)
        v = versuch if versuch is not None else getattr(_Versuch, "_aktuell", None)
        if v is not None:
            v.ende = time.monotonic()


class _Gescheitert(Exception):
    """Ein Versuch ist gescheitert; der nächste darf kommen."""


class _Versuch:
    """Was ein Versuch erlebt hat — Quelle für Protokollzeile, Trailer und Bericht."""
    _aktuell = None

    def __init__(self, nummer, laden_s):
        self.nummer = nummer
        self.laden_s = laden_s
        self.denkstufe = DENKSTUFE
        self.modell = None
        self.start = time.monotonic()
        self.ende = None
        self.ergebnis = None
        self.messung = None
        self.diff = ""
        self.ausgabe = ""
        self.grund = None
        self.max_tokens = None
        self.pruefen_s = 0.0
        self.anfrage_s = 0.0
        _Versuch._aktuell = self

    def sekunden(self):
        return (self.ende if self.ende is not None else time.monotonic()) - self.start


def _log(text):
    """Entscheidungspunkte des Laufs, feste Marke `[bau]` (Auswertung: Protokoll ab Stufe 6)."""
    sys.stderr.write(f"[bau] {text}\n")


def _stdout(text):
    sys.stdout.flush()
    sys.stdout.buffer.write(text.encode("utf-8"))
    sys.stdout.buffer.flush()


def _klartext(zeile):
    """Eine Zeile im Klartext auf stdout (UTF-8); nie ein Grund zum Scheitern."""
    try:
        _stdout(zeile + "\n")
    except (OSError, ValueError, AttributeError):  # AttributeError: stdout geschlossen (None)
        pass


def _kopf(wurzel):
    try:
        return bausteine.git(wurzel, "rev-parse", "HEAD").strip()
    except bausteine.BausteinFehler:
        return ""


def _stand(wurzel):
    """Der Stand, für den ein grüner Lauf der Suite gilt: Repo-Ordner, die Dateien von HEAD, sys.executable,
    PYTHON*-Variablen. None, wenn Git scheitert. CHANGELOG, Beutebuch, Akten und der Plan-Ordner zählen nur, wenn ein
    Test einen davon nennt (Welle S98, Kit-BL-697): Nach jeder Stufe schreibt das T.E.A.M. ins CHANGELOG, und der
    gemerkte Lauf galt danach nicht mehr."""
    try:
        dateien = bausteine.git(wurzel, "ls-tree", "-r", "HEAD").splitlines()
    except bausteine.BausteinFehler:
        return None
    neben = [kitpfade.changelog(), kitpfade.beutebuch(), kitpfade.beutebuch_archiv(), kitpfade.ermittlungsakten(),
             kitpfade.planordner()]
    if not _nennt_einen(Path(wurzel) / kitpfade.testordner(), [Path(n).name for n in neben]):
        dateien = [z for z in dateien if not any(
            (p := z.split("\t", 1)[-1]).casefold() == n.casefold() or kitpfade.unter(p, n) for n in neben)]
    baum = hashlib.sha256("\n".join(dateien).encode("utf-8", "replace")).hexdigest()
    zeilen = [str(Path(wurzel).resolve()), baum, sys.executable]
    zeilen.extend(f"{k}={v}" for k, v in sorted(os.environ.items()) if k.startswith("PYTHON"))
    return "\n".join(zeilen) + "\n"


def _nennt_einen(ordner, namen):
    """Ob eine Datei in Python unter ordner einen der Namen als Wort trägt."""
    muster = re.compile("|".join(rf"(?<!\w){re.escape(n)}(?!\w)" for n in namen if n) or r"(?!)")
    return any(muster.search(p.read_text(encoding="utf-8", errors="replace")) for p in ordner.rglob("*.py")
               if p.is_file())


def gemerkt(wurzel):
    """Ob die volle Suite für genau diesen Stand schon grün lief; neben HEAD liegt dann nichts (Welle S98,
    Kit-BL-697)."""
    stand = _stand(wurzel)
    return stand is not None and _merk_lesen() == stand and not bausteine.unsauber(wurzel)


def merken(wurzel):
    """Die volle Suite lief gerade grün: für HEAD merken, wenn nichts daneben liegt (Welle S98, Kit-BL-697)."""
    stand = _stand(wurzel)
    if stand is not None and not bausteine.unsauber(wurzel):
        _merk_schreiben(stand)


def _merkpfad():
    """Pfad der Merkdatei: <Notizordner>/bau/bestand.txt."""
    return Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "bau" / "bestand.txt"


def _merk_lesen():
    """Inhalt der Merkdatei oder None (fehlt, unlesbar, kein File)."""
    pfad = _merkpfad()
    if not pfad.is_file():
        return None
    try:
        return pfad.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def _merk_schreiben(stand):
    """Stand in die Merkdatei schreiben; nie ein Grund zum Scheitern."""
    try:
        pfad = _merkpfad()
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(stand, encoding="utf-8")
    except OSError as fehler:
        sys.stderr.write(f"{PROGRAMM}: bau: Bestand nicht gemerkt: {fehler}\n")


def _fehlende_ordner(wurzel, pfad):
    fehlend = []
    ordner = (Path(wurzel) / pfad).parent
    while not ordner.exists():
        fehlend.append(str(ordner))
        ordner = ordner.parent
    return fehlend


def _utf8_lesbar(pfad):
    try:
        Path(pfad).read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    return True


def _zustand_pruefen(wurzel, auftrag):
    """Schritt 2: Liste aller Gründe, aus denen der Zustand nicht passt (leer = in Ordnung)."""
    probleme = [f"Baum nicht sauber: {z}" for z in bausteine.unsauber(wurzel)]
    for schluessel in ("aendern", "lesen"):
        for pfad in getattr(auftrag, schluessel):
            if not bausteine.versioniert(wurzel, pfad):
                probleme.append(f"{schluessel}: {pfad} ist nicht versioniert")
            elif not _utf8_lesbar(wurzel / pfad):
                probleme.append(f"{schluessel}: {pfad} ist nicht als UTF-8 lesbar")
    for pfad in auftrag.neu:
        if os.path.lexists(wurzel / pfad):
            probleme.append(f"neu: {pfad} existiert schon")
        elif bausteine.ignoriert(wurzel, pfad):
            probleme.append(f"neu: {pfad} steht im .gitignore, der Commit könnte ihn nicht aufnehmen")
    for a in auftrag.abnahme:
        if os.path.lexists(wurzel / a.ziel):
            probleme.append(f"abnahme: Ziel {a.ziel} existiert schon")
        elif bausteine.ignoriert(wurzel, a.ziel):
            probleme.append(f"abnahme: Ziel {a.ziel} steht im .gitignore, der Commit könnte es nicht aufnehmen")
        if not bausteine.versioniert(wurzel, a.quelle):
            probleme.append(f"abnahme: Quelle {a.quelle} ist nicht versioniert")
        elif not bausteine.unveraendert(wurzel, a.quelle):
            probleme.append(f"abnahme: Quelle {a.quelle} ist gegen HEAD geändert")
        elif not _utf8_lesbar(wurzel / a.quelle):
            probleme.append(f"abnahme: Quelle {a.quelle} ist nicht als UTF-8 lesbar")
    for b in getattr(auftrag, "bestand", []):  # Welle S29 (Kit-BL-453)
        if not bausteine.versioniert(wurzel, b.ziel):
            probleme.append(f"bestand: Ziel {b.ziel} ist nicht versioniert")
        if not bausteine.versioniert(wurzel, b.quelle):
            probleme.append(f"bestand: Quelle {b.quelle} ist nicht versioniert")
        elif not bausteine.unveraendert(wurzel, b.quelle):
            probleme.append(f"bestand: Quelle {b.quelle} ist gegen HEAD geändert")
        elif not _utf8_lesbar(wurzel / b.quelle):
            probleme.append(f"bestand: Quelle {b.quelle} ist nicht als UTF-8 lesbar")
    for pfad in getattr(auftrag, "weg", []):  # Welle S134 (Kit-BL-813); was schon fehlt, ist in Ordnung
        if (wurzel / pfad).is_file() and not bausteine.versioniert(wurzel, pfad):
            probleme.append(f"weg: {pfad} ist nicht versioniert, gelöscht wäre es für immer")
    probleme.extend(f"Commit nicht möglich: {g}" for g in bausteine.commit_hindernisse(wurzel))
    return probleme


def _hat_nichtnotiz_dateien(wurzel, relativ):
    """Versionierte Datei im Ordner, die keine Punktdatei ist (HM-33)?"""
    try:
        aus = bausteine.git(wurzel, "ls-files", "--", relativ)
    except bausteine.BausteinFehler:
        return False
    return any(not Path(z).name.startswith(".") for z in aus.splitlines() if z.strip())


def _anlegbarkeit(ordner):
    """None, wenn `ordner` ein Ordner ist oder angelegt werden kann; sonst der Grund (HM-34)."""
    nah = ordner
    while not nah.exists():
        if nah.parent == nah:
            return "kein Elternordner vorhanden"
        nah = nah.parent
    if not nah.is_dir():
        return f"{nah} ist eine Datei"
    # os.access sieht unter Windows die Zugriffsrechte von Ordnern nicht (HM-35): wirklich eine Probedatei anlegen.
    # Kein tempfile: das versucht unter Windows bei PermissionError tausende Namen nacheinander.
    probe = nah / f".werkbank-probe-{os.getpid()}-{time.monotonic_ns()}"
    try:
        os.close(os.open(probe, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        probe.unlink()
    except OSError as e:
        return f"{nah} ist nicht beschreibbar ({e.strerror or e})"
    return None


def _notizordner_pruefen(wurzel):
    """Prüft, ob der Notizordner im Repo liegt und neue Dateien darin ignoriert werden (BL-7, HM-27, HM-30).
    Gibt (Ordner, Grund, Rat) bei Ablehnung zurück, sonst None."""
    ordner = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen").resolve()
    wurzel_r = Path(wurzel).resolve()
    # Protokoll und Bericht sind Zusagen des Laufs: der Ordner muss anlegbar sein (HM-34).
    anlegbar = _anlegbarkeit(ordner)
    if anlegbar is not None:
        return ordner, f"kann nicht angelegt werden ({anlegbar})",                "WERKBANK_NOTIZEN auf einen beschreibbaren Ordner setzen"
    if not ordner.is_relative_to(wurzel_r):
        return None
    relativ = ordner.relative_to(wurzel_r).as_posix()
    # Nur das Protokoll wird angehängt, also geändert; Berichte und Ablage sind immer neue Dateien (HM-32):
    # ein versioniertes .gitkeep o. Ä. im Ordner fasst der Lauf nie an.
    if bausteine.hat_versioniertes(wurzel_r, f"{relativ}/{protokoll.DATEINAME}"):
        return ordner, "liegt im Repo und enthält versionierte Dateien, der Lauf würde sie ändern", \
               "WERKBANK_NOTIZEN außerhalb des Repos setzen oder die Dateien darin aus dem Index nehmen (git rm --cached)"
    # Wurzel oder Ordner mit versioniertem Inhalt (außer Punktdateien wie .gitkeep) ist kein Notizordner (HM-33):
    # weder „git rm --cached“ noch „in die .gitignore eintragen“ wäre hier ein Rat, der nicht schadet.
    if relativ == "." or _hat_nichtnotiz_dateien(wurzel_r, relativ):
        return ordner, "liegt im Repo und ist kein Notizordner (Wurzel oder Ordner mit versioniertem Inhalt)", \
               "WERKBANK_NOTIZEN außerhalb des Repos setzen"
    proben = [protokoll.DATEINAME, "bau/x.md", "bau/x-zurueckgelegt/x", "bau/bestand.txt", "strom/x.md"]
    for probe in proben:
        ergebnis = bausteine.ignoriert_oder_fehler(wurzel_r, f"{relativ}/{probe}")
        if ergebnis is False:
            return ordner, f"liegt im Repo und ist nicht ignoriert ({relativ}/{probe})", \
                   f"WERKBANK_NOTIZEN außerhalb des Repos setzen oder den Ordner in die .gitignore eintragen: /{relativ}/"
        if ergebnis is not True:
            return ordner, f"liegt im Repo und Git konnte nicht prüfen, ob er ignoriert wird ({ergebnis})", \
                   "WERKBANK_NOTIZEN außerhalb des Repos setzen"
    return None


class _Schloss:
    """Lauf-Schloss im Git-Ordner (HM-18, HM-29): höchstens ein bau je Repo, bevor irgendetwas
    geprüft, geschrieben oder zurückgesetzt wird. Dateisperre des Betriebssystems wie die
    Maschinensperre (HM-2): sie löst sich bei Absturz selbst, die Datei darf liegen bleiben."""

    def __init__(self, wurzel):
        self.pfad = None
        self.gehalten = False
        self._datei = None
        try:
            ordner = bausteine.git(wurzel, "rev-parse", "--absolute-git-dir").strip()
        except bausteine.BausteinFehler:
            return
        self.pfad = Path(ordner) / "werkbank-bau.lock"

    def nehmen(self):
        """Wirft `Ablehnung`, wenn ein anderer Lauf das Schloss hält."""
        if self.pfad is None:
            return
        try:
            datei = lmsteuerung._sperre_nehmen(self.pfad)
        except OSError as fehler:
            raise Ablehnung(f"Lauf-Schloss nicht anlegbar: {fehler}") from None
        if datei is None:
            raise Ablehnung(f"Lauf-Schloss: ein anderer bau läuft in diesem Repo ({self.pfad}); "
                            f"endet er, ist das Schloss von selbst frei")
        self._datei = datei
        self.gehalten = True
        _log(f"schloss genommen pid={os.getpid()}")

    def freigeben(self):
        if self.gehalten:
            self.gehalten = False
            datei, self._datei = self._datei, None
            lmsteuerung._sperre_geben(datei)


class _Lauf:
    """Was der Lauf angefasst hat, damit „zurück“ genau das wieder herstellt."""

    def __init__(self, wurzel, auftrag):
        self.wurzel = Path(wurzel)
        self.auftrag = auftrag
        self.modell = MODELL_TURBO
        self.modelle = []
        # Welle S134 (Kit-BL-813): Was wegfällt, kommt bei einem Fehler zurück wie eine geänderte Datei
        self.aendern = list(auftrag.aendern) + [d for d in getattr(auftrag, "weg", []) if (self.wurzel / d).is_file()]
        self.neu = list(auftrag.neu)
        self.ziele = [a.ziel for a in auftrag.abnahme]
        # Welle S29 (Kit-BL-453): vorhandene Tests in der Fassung des Plans; zurück kommen sie wie jede fremde
        # versionierte Datei (fremde_zurueck), das Modell ändert sie nie (wende_an kennt nur aendern und neu)
        self.bestand = [b.ziel for b in getattr(auftrag, "bestand", [])]
        self.pfade = self.aendern + self.neu + self.ziele + self.bestand
        self.nachgezogen = []  # Welle S92a (Kit-BL-654): was _nachziehen in anderen Dateien der App schrieb
        self.stand = None
        self.kopf = _kopf(self.wurzel)
        self.eigener_kopf = None
        self.start = time.monotonic()
        self.beginn = datetime.now()
        self.zurueckgelegt = []
        self.versuche = []
        self.laden_s = None
        self.text = None
        self.bestand_s = 0.0
        self.rot_s = 0.0
        self.entfernt = False
        self.anbieter = None
        self.steht = ""  # Welle S126 (Kit-BL-791): warum die Stufe ohne Modell gebaut ist (_steht_schon)

    def festhalten(self):
        """Nach der Prüfung des Zustands: die Bytes von `aendern` und die Ordner, die fehlen."""
        stand = aenderung.Stand()
        for pfad in self.aendern:
            stand.vorher[pfad] = (self.wurzel / pfad).read_bytes()
        for pfad in self.neu + self.ziele:
            stand.neu.append(pfad)
            for o in _fehlende_ordner(self.wurzel, pfad):
                if o not in stand.ordner:
                    stand.ordner.append(o)
        self.stand = stand

    def zurueck(self):
        """Dateien aus `aendern` mit ihren Bytes, `neu` und Abnahmeziele gelöscht, Index auf HEAD.
        Was Tests im Lauf angelegt haben (der Baum war sauber), wird mit entfernt."""
        if self.stand is None:
            return
        try:
            self.kopf_zurueck()
        except bausteine.BausteinFehler as fehler:
            sys.stderr.write(f"{PROGRAMM}: bau: HEAD nicht zurückgesetzt: {fehler}\n")
        try:
            bausteine.index_zuruecksetzen(self.wurzel, self.pfade)
        except bausteine.BausteinFehler:
            pass
        self.fremde_zurueck()
        aenderung.zuruecksetzen(self.wurzel, self.stand)
        self.unversioniertes_ablegen()

    def ablage(self):
        """Ordner dieses Laufs für zurückgelegte Dateien (Zeit des Laufbeginns, ein Ordner je Lauf)."""
        notizen = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen")
        stamm = f"{Path(self.auftrag.plan).stem}-stufe-{self.auftrag.stufe}-{self.beginn:%Y%m%d-%H%M%S}"
        return notizen / "bau" / f"{stamm}-zurueckgelegt"

    def unversioniertes_ablegen(self):
        """Was nach `aenderung.zuruecksetzen` unversioniert und nicht ignoriert übrig ist, kennt der
        Lauf nicht (der Baum war sauber: Test, Modell oder Mensch, HM-21). Es wird nicht gelöscht,
        sondern mit seinem Pfad unter `ablage()` abgelegt; ein vorhandener Pfad bleibt, die neue
        Fassung bekommt ein Suffix `.2`, `.3` …"""
        try:
            fremd = bausteine.git(self.wurzel, "ls-files", "--others", "--exclude-standard", "-z")
        except bausteine.BausteinFehler:
            return
        ziel_wurzel = self.ablage()
        gesperrt = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen").resolve()
        for pfad in filter(None, fremd.split("\0")):
            quelle = self.wurzel / pfad
            if quelle.resolve().is_relative_to(gesperrt):
                continue  # frühere Ablagen und Berichte nie in sich selbst legen
            ziel = ziel_wurzel / pfad
            n = 1
            while os.path.lexists(ziel):
                n += 1
                ziel = ziel_wurzel / f"{pfad}.{n}"
            try:
                ziel.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(quelle), str(ziel))
            except OSError as fehler:
                sys.stderr.write(f"{PROGRAMM}: bau: {pfad} nicht zurückgelegt: {fehler}\n")
                continue
            self.zurueckgelegt.append(pfad)
            _log(f"zurückgelegt: {pfad}")

    def fremde_zurueck(self):
        """Versionierte Dateien außerhalb von `aendern`, die im Lauf geändert oder gelöscht wurden
        (Import, Test), kommen per Checkout aus dem Index zurück (HM-12); der Baum war sauber."""
        try:
            geaendert = bausteine.git(self.wurzel, "diff", "--name-only", "-z").split("\0")
        except bausteine.BausteinFehler:
            return
        eigene = {os.path.normcase(Path(p).as_posix()) for p in self.aendern}
        for pfad in filter(None, geaendert):
            if os.path.normcase(pfad) in eigene:
                continue
            try:
                bausteine.git(self.wurzel, "checkout", "-q", "--", pfad)
                _log(f"fremde datei zurück: {pfad}")
            except bausteine.BausteinFehler as fehler:
                sys.stderr.write(f"{PROGRAMM}: bau: {pfad} nicht zurückgesetzt: {fehler}\n")

    def neu_beginnen(self):
        """Jeder Versuch beginnt auf dem Stand nach Schritt 4: `aendern` wie im Commit, keine
        Datei aus `neu`, die Abnahmeziele frisch eingelegt."""
        self.zurueck()
        for a in list(self.auftrag.abnahme) + list(getattr(self.auftrag, "bestand", [])):
            ziel = self.wurzel / a.ziel
            ziel.parent.mkdir(parents=True, exist_ok=True)
            ziel.write_bytes((self.wurzel / a.quelle).read_bytes())

    def diff(self):
        """Was der Versuch an `aendern` und `neu` geändert hat (ohne die Abnahmeziele)."""
        stand = aenderung.Stand()
        stand.vorher = self.stand.vorher
        stand.neu = list(self.neu)
        return aenderung.diff(self.wurzel, stand)

    def committet(self):
        """Nur der Commit von `bausteine.committe` zählt als „fertig“."""
        return self.eigener_kopf is not None and _kopf(self.wurzel) == self.eigener_kopf

    def fremd_bewegt(self):
        """`HEAD` steht woanders als vor dem Lauf, ohne dass es unser Commit wäre (HM-11)."""
        kopf = _kopf(self.wurzel)
        return kopf != self.kopf and kopf != self.eigener_kopf

    def kopf_zurueck(self):
        """Einen fremden Commit abräumen: `HEAD`, Index und Arbeitskopie wieder auf den Stand vor dem Lauf."""
        if self.kopf and self.fremd_bewegt():
            _log(f"fremder commit: HEAD {_kopf(self.wurzel)[:10]} -> zurück auf {self.kopf[:10]}")
            bausteine.git(self.wurzel, "reset", "-q", "--hard", self.kopf)


def _auftragszeile(text, passt, modell):
    byte = len(text.encode("utf-8"))
    token = bauauftrag.schaetze(text)
    grenze = bauauftrag.GRENZE[modell if modell is not None else MODELL_GROSS]
    ende = "passt" if passt else "zu groß"
    return f"Auftrag: {byte} Byte, geschätzt {token} Token, Grenze {grenze} — {ende}"


def _nachricht(auftrag, laden_s, versuche, modelle):
    """Sekunden, Token und USD sind die Summe aller Versuche des Laufs; USD nur auf dem entfernten Weg, Strom nur mit
    einer Karte, die ihn zählt (Welle S91, Kit-BL-422)."""
    erg = [v.messung for v in versuche if v.messung is not None]
    einlesen = sum(e.einlesen_s for e in erg)
    erzeugen = sum(e.erzeugen_s for e in erg)
    pruefen = sum(v.pruefen_s for v in versuche)
    gesamt = laden_s + einlesen + erzeugen + pruefen
    modell_str = ", ".join(modelle)
    entfernt = any(m.startswith("openrouter/") for m in modelle)
    usd = sum(getattr(e, "usd", 0.0) for e in erg)
    ohne = len(versuche) - len(erg)  # Abbruch, Frist, HTTP-Fehler: keine Messung, USD nicht bekannt (HM-89)
    weg = f"entfernt über OpenRouter — {usd:.4f} USD" if entfernt else "lokal — nicht in USD"
    verbrauch = strom.commitzeile()  # Welle S91 (Kit-BL-422): die Zeile im Protokoll holt es danach ab
    # Frank lokal (BL-25): ein Plan unter <Plan-Ordner>/frank/ ist ein Fund, kein Stufenplan
    if kitpfade.unter(str(auftrag.plan), f"{kitpfade.planordner()}/frank"):
        kopf = f"{kitpfade.fix_praefix()}: {auftrag.titel}"
    else:
        kopf = f"feat(stufe{auftrag.stufe}): {auftrag.titel}"
    return (
        f"{kopf}\n\n"
        f"Gebaut von der Werkbank mit {modell_str}, {weg}.\n\n"
        f"Werkbank-Plan: {auftrag.plan}, Stufe {auftrag.stufe}\n"
        f"Werkbank-Modell: {modell_str}\n"
        f"Werkbank-Versuche: {len(versuche)} von {VERSUCHE}\n"
        f"Werkbank-Sekunden: {gesamt:.1f} (laden {laden_s:.1f}, einlesen {einlesen:.1f}, "
        f"erzeugen {erzeugen:.1f}, pruefen {pruefen:.1f})\n"
        f"Werkbank-Token: prompt {sum(e.prompt_token for e in erg)}, "
        f"ausgabe {sum(e.ausgabe_token for e in erg)}, denken {sum(e.denk_token for e in erg)}\n"
        + (f"Werkbank-Strom: {verbrauch}\n" if verbrauch else "")
        + (f"Werkbank-USD: {usd:.4f}\n" if entfernt else "")
        + (f"Werkbank-Ohne-Messung: {ohne}\n" if entfernt and ohne else "")
    )


def _ende(text):
    text = text.strip()
    if len(text) > AUSGABE_ENDE_ZEICHEN:
        return "…" + text[-AUSGABE_ENDE_ZEICHEN:]
    return text


WORAN_ZEICHEN = 300


def rote_tests(ausgabe, zeichen=WORAN_ZEICHEN):
    """Welle S48 (Kit-BL-503): die roten Tests aus der Ausgabe von pytest (die Zeilen FAILED und ERROR der
    Kurzfassung, ohne den Grund dahinter) und woran sie rot sind (die Zeilen E, ohne Leerraum), als ein Satz; leer,
    wenn pytest keine nennt. Im Feld begann der Grund „Bestand rot“ mitten in einer Zeile aus dem Ende der Ausgabe,
    und stand zeigte davon nur ein Stück Assertion: Der Berater musste das Protokoll selbst lesen und die Suite
    fahren."""
    faelle = []
    for zeile in ausgabe.splitlines():
        if zeile.startswith(("FAILED ", "ERROR ")):
            fall = zeile.split(" ", 1)[1].split(" - ", 1)[0].strip()
            if fall and fall not in faelle:
                faelle.append(fall)
    if not faelle:
        return ""
    woran = " | ".join(" ".join(z[1:].split()) for z in ausgabe.splitlines() if z.startswith("E ") and z[1:].strip())
    satz = f"{len(faelle)} rot: {', '.join(faelle[:5])}" + (" …" if len(faelle) > 5 else "")
    if woran:
        satz += f"; woran: {woran[:zeichen]}" + ("…" if len(woran) > zeichen else "")
    return satz


def _tests_der_aenderung(wurzel, pfade, stack="python"):
    """Testdateien als Text relativ zur Wurzel mit `/`: die geänderten Tests, je geänderter Datei
    <Test-Ordner>/test_<stamm>.py und dazu jede Testdatei unter dem Test-Ordner, die einen geänderten Stamm
    lädt (K22; der Test-Ordner aus TEAM_TEST_ORDNER, Vorgabe tests).
    In einer anderen Sprache aus wege.SPRACHEN (Welle S8a, Bash): je geänderter Datei mit ihrer Endung
    test_<stamm>.py, auch mit _ statt -, und jede Testdatei, die <stamm><endung> nennt; die Tests bleiben pytest.
    In Flutter (Welle S92, Kit-BL-396) auch jede, die eine geänderte Datei nur über andere lädt (_dart_huelle).
    Bei dart: je geänderter lib/<stamm>.dart die Datei test/<stamm>_test.dart, dazu jede
    geänderte Testdatei unter test/."""
    wurzel = Path(wurzel)
    if stack == "dart":
        resultat = []
        gesehen = set()
        for pfad in pfade:
            p = Path(pfad)
            if p.parent.as_posix() == "test" and p.name.endswith("_test.dart"):
                ziel = pfad
            elif p.parent.as_posix() == "lib" and p.suffix == ".dart":
                ziel = f"test/{p.stem}_test.dart"
            else:
                continue
            if ziel in gesehen:
                continue
            if not (wurzel / ziel).is_file():
                continue
            gesehen.add(ziel)
            resultat.append(ziel)
        return resultat
    resultat = []
    gesehen = set()
    staemme = set()
    tests = kitpfade.testordner()
    sprache = wege.sprache(stack) or wege.SPRACHEN["python"]
    for pfad in pfade:
        p = Path(pfad)
        if p.suffix == ".py" and p.parent.as_posix() == tests and p.name.startswith("test_"):
            ziele = [pfad]
        elif p.suffix != sprache.endung:
            continue
        else:
            unter = p.stem.replace("-", "_")
            ziele = list(dict.fromkeys([f"{tests}/test_{p.stem}.py", f"{tests}/test_{unter}.py"]))
            staemme.add(p.stem)
        for ziel in ziele:
            if ziel in gesehen or not (wurzel / ziel).is_file():
                continue
            gesehen.add(ziel)
            resultat.append(ziel)
    if staemme and (wurzel / tests).is_dir():
        namen = {f"{s}{sprache.endung}" for s in staemme}
        in_dart = {str(p) for p in pfade if str(p).endswith(".dart")} if sprache.name == "flutter" else set()
        for datei in sorted((wurzel / tests).glob("test_*.py")):
            ziel = f"{tests}/{datei.name}"
            if ziel in gesehen:
                continue
            if (_laedt(datei, staemme) if sprache.name == "python" else _nennt(datei, namen)
                    or bool(in_dart) and bool(in_dart & _dart_des_tests(wurzel, datei))):
                gesehen.add(ziel)
                resultat.append(ziel)
    return resultat


def _nennt(datei, namen):
    """Nennt die Datei einen der Dateinamen (etwa status.sh), nicht als Teil eines längeren Namens (Welle S8a)?"""
    try:
        text = datei.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    return any(re.search(rf"(?<![\w.-]){re.escape(name)}(?![\w.-])", text) for name in namen)


_DART_IMPORT = re.compile(r"""^[ \t]*(?:import|export|part)\s+['"](?!package:|dart:)([^'"]+\.dart)['"]""", re.MULTILINE)


def _dart_huelle(wurzel, pfade):
    """Welle S92 (Kit-BL-396): die Dateien in Dart unter pfade und alles, was sie über import, export und part mit einem
    relativen Pfad laden, relativ zur Wurzel mit /. Dart übersetzt sie zusammen: Verlangt ein Konstruktor einen
    Parameter mehr, bricht auch der Test einer Seite, die ihn nur über eine andere Datei benutzt."""
    gesehen, offen = set(), list(pfade)
    while offen:
        pfad = offen.pop()
        if pfad in gesehen:
            continue
        try:
            text = (Path(wurzel) / pfad).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        gesehen.add(pfad)
        ordner = Path(pfad).parent.as_posix()
        offen += [os.path.normpath(f"{ordner}/{ziel}").replace(os.sep, "/") for ziel in _DART_IMPORT.findall(text)]
    return gesehen


def _dart_des_tests(wurzel, datei):
    """Die Dateien in Dart, die ein Test über die Brücke lädt (Welle S92): die er nennt, bei app( die Startdatei
    main.dart, und was sie laden (_dart_huelle)."""
    try:
        text = datei.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return set()
    genannt = set(re.findall(r"[\w./-]+\.dart\b", text))
    if re.search(r"(?<![\w.])app\(", text):
        genannt.add(f"{kitpfade.produktivcode()}/main.dart")
    return _dart_huelle(wurzel, genannt)


def _importe_richten(wurzel, pfade):
    """Welle S92 (Kit-BL-396): Material kommt in Flutter seit 3.50 aus package:material_ui, und das Modell schreibt noch
    den alten Import, oft neben dem neuen; die zwei tragen dieselben Namen, und nichts lässt sich übersetzen. Das
    richtet die Werkbank selbst, statt einen Versuch daran zu verlieren."""
    for pfad in pfade:
        datei = Path(wurzel) / pfad
        if datei.suffix != ".dart" or not datei.is_file():
            continue
        alt = datei.read_bytes().decode("utf-8", "replace")
        neu = dartteile.importe_richten(alt)
        if neu != alt:
            datei.write_bytes(neu.encode("utf-8"))
            _log(f"importe gerichtet: {pfad}")


def _spaetere_dateien(wurzel, auftrag):
    """Die Dateien, die eine spätere Stufe desselben Plans ändert."""
    dateien, stufe = set(), auftrag.stufe
    while True:
        stufe += 1
        try:
            dateien.update(bauauftrag.lies(Path(wurzel), auftrag.plan, stufe).aendern)
        except bauauftrag.AuftragFalsch:
            return dateien


def _nachziehen(lauf, nr):
    """Welle S92a (Kit-BL-654): Gibt ein Widget über einen Rückruf mehr mit als bisher, zieht die Werkbank die Dateien
    nach, die ihn übergeben und die eine spätere Stufe des Plans ändert (nachzug.nachziehen): Bis dahin nehmen sie den
    neuen Wert nur entgegen, und die App läuft weiter. Sie gehören danach zu diesem Lauf (lauf.nachgezogen) und in
    seinen Commit; vor dem nächsten Versuch kommen sie zurück wie jede fremde Datei. Die Stufe, die eine solche Datei
    selbst ändert, übergibt wieder ihre eigene Funktion: Steht die Zeile des Kits danach noch da, ist der Versuch
    gescheitert, sonst ginge der Wert still verloren. Ein Plan mit nur einer Stufe (Frank) zieht nichts nach."""
    lauf.nachgezogen = []
    dateien = [d for d in lauf.aendern if d.endswith(".dart")]
    if not dateien:
        return
    spaeter = _spaetere_dateien(lauf.wurzel, lauf.auftrag)
    for datei in [d for d in dateien if d not in spaeter and lauf.auftrag.stufe > 1]:
        zeile = nachzug.noch_da((lauf.wurzel / datei).read_text(encoding="utf-8", errors="replace"))
        if zeile:
            raise _Gescheitert(f"Versuch {nr}: {datei}: In der Zeile {zeile} bleibt der neue Wert liegen. Sie stand "
                               "nur bis zu dieser Stufe so da; übergib dort die Funktion selbst, wie im Code der "
                               "Aufgabe, und nimm den neuen Wert in ihr an")
    for datei in dateien if spaeter else ():
        try:
            getan, _ = nachzug.nachziehen(lauf.wurzel, datei, spaeter - {datei})
        except dartguete.OhneDart as fehler:
            _log(f"nichts nachgezogen: {fehler}")
            return
        lauf.nachgezogen += [d for d in getan if d not in lauf.nachgezogen]
    if lauf.nachgezogen:
        lauf.pfade = list(dict.fromkeys([*lauf.pfade, *lauf.nachgezogen]))
        _log(f"versuch={nr} nachgezogen: {', '.join(lauf.nachgezogen)}")


def _syntaxfehler(wurzel, pfade, stack):
    """Die Meldung der Syntaxprüfung der Sprache (bash -n, Welle S8a) für die erste geänderte Datei mit ihrer
    Endung, die sie nicht besteht, in einer Zeile; leer, wenn alle bestehen, die Sprache keine Prüfung hat oder ihr
    Programm fehlt (dann sagt es das Log)."""
    sprache = wege.sprache(stack)
    if not sprache or not sprache.syntax:
        return ""
    befehl = list(sprache.syntax)
    if sprache.name == "flutter":  # auch wenn das Terminal Flutter noch nicht kennt (Welle S105)
        befehl[0] = dartteile.dart() or befehl[0]
    if not shutil.which(befehl[0]):
        _log(f"syntax uebersprungen: {sprache.syntax[0]} fehlt")
        return ""
    for pfad in pfade:
        if Path(pfad).suffix != sprache.endung or not (Path(wurzel) / pfad).is_file():
            continue
        code, aus, _ = bausteine.pruefe(wurzel, [*befehl, pfad], bausteine.FRIST_SMOKE_S, rein=False)
        if code != 0:
            meldung = "; ".join(z.strip() for z in aus.splitlines() if z.strip())
            # Bei PowerShell sagte der Befehl dem Modell nichts: Es ist der Prüfer der Werkbank (Welle S110, Kit-BL-387)
            name = sprache.projekt if sprache.name == "pwsh" else " ".join(sprache.syntax)
            return f"{name} {pfad}: {meldung or f'Code {code}'}"
    return ""


def _tote_importe(wurzel, lauf):
    """Welle S134 (Kit-BL-829): nimmt aus den geänderten Dateien, was nur der alte Code lud
    (selbstpruefung.ohne_tote_importe). Sonst scheiterte ein Versuch nur daran, dass so ein import stehen blieb."""
    import selbstpruefung  # spät wie in _nach_der_vorlage
    alte = getattr(getattr(lauf, "stand", None), "vorher", {})  # ein Lauf aus einem älteren Test hat keinen stand
    for datei in lauf.aendern:
        pfad = wurzel / datei
        if datei not in alte or testanpassung.ist_test(datei) or not pfad.is_file():
            continue
        roh = pfad.read_bytes()
        vorher, jetzt = (b.decode("utf-8", "replace").replace("\r\n", "\n") for b in (alte[datei], roh))
        neu = selbstpruefung.ohne_tote_importe(datei, vorher, jetzt, selbstpruefung.leser(wurzel))
        if neu != jetzt:
            pfad.write_bytes((neu.replace("\n", "\r\n") if b"\r\n" in roh else neu).encode("utf-8"))


def _guetefehler(wurzel, lauf, stack):
    """Die neuen Befunde der Mindestqualität (Welle S9c, guete.neue) in den geänderten und neuen Dateien der Sprache,
    je Datei ein Teil (guete.meldung), getrennt mit " | "; leer, wenn keine neuen da sind oder die Sprache keine
    Prüfung hat. Konnte das Werkzeug nicht prüfen, sagt es das Log, und es zählt nur, was die Werkbank selbst sieht
    (guete.selbst, Welle S105). Alt ist, was die Datei vor der Stufe schon hatte (lauf.stand.vorher)."""
    sprache = wege.sprache(stack)
    if not sprache or not sprache.guete:
        return ""
    meldungen, gesagt = [], set()
    for pfad in [*lauf.aendern, *lauf.neu]:
        if Path(pfad).suffix != sprache.endung or not (Path(wurzel) / pfad).is_file():
            continue
        vorher = lauf.stand.vorher.get(pfad) if pfad in lauf.aendern else None
        neu, hinweis = guete.neue(sprache, wurzel, pfad, vorher)
        if hinweis and not (hinweis in gesagt and guete.programm(sprache) is None):
            _log(f"guete uebersprungen: {hinweis}")
            gesagt.add(hinweis)
        if neu:
            meldungen.append(guete.meldung(sprache.guete[0], pfad, neu))
    return " | ".join(meldungen)


def _einstieg_ohne_start(wurzel, lauf, stack):
    """Die neuen Module in Python mit main auf oberster Ebene, aber ohne den Startblock if __name__ == "__main__":
    (Welle S60, Kit-BL-541). Im Feld legte Kaskade 1 so einen Einstieg an: Die Abnahmetests rufen main([...]) direkt
    und waren grün, `python3 src/liga.py start` tat nichts, und erst die Handabnahme fand es („Keine Reaktion und
    keine neue Datei“)."""
    if stack != "python":
        return []

    def lage(text):  # (hat main, hat den Startblock); None, wenn es kein Python ist
        try:
            baum = ast.parse(text)
        except (SyntaxError, ValueError):
            return None
        return (any(isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef)) and k.name == "main" for k in baum.body),
                any(teile._ist_start(k) for k in baum.body))

    fehlt, aendern = [], list(getattr(lauf, "aendern", []))  # ein Lauf aus einem älteren Test hat nur neu
    for pfad in [*aendern, *lauf.neu]:
        if Path(pfad).suffix != ".py" or Path(pfad).name.startswith("test_"):
            continue
        try:
            jetzt = lage((Path(wurzel) / pfad).read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
        if not jetzt or not jetzt[0] or jetzt[1]:
            continue
        # Welle S61 (Kit-BL-541): auch eine geänderte Datei, wenn die Stufe main neu bringt oder den Startblock nimmt;
        # im Feld kam main in Stufe 3 in eine Datei aus Stufe 1, ohne Startblock. Fehlte er vorher schon neben main,
        # bleibt es dabei (etwa ein Modul, das ein Paket über __main__.py startet).
        vorher = lauf.stand.vorher.get(pfad) if pfad in aendern else None
        alt = lage(vorher.decode("utf-8", "replace")) if vorher is not None else None
        if alt is None or not alt[0] or alt[1]:
            fehlt.append(pfad)
    return fehlt


def _laedt(datei, staemme):
    """Lädt die Datei einen der Stämme? Eine Zeile import <stamm> oder from <stamm> import (K22)."""
    try:
        with datei.open("rb") as f:
            kodierung = tokenize.detect_encoding(f.readline)[0]
    except (OSError, SyntaxError):
        return False
    try:
        text = datei.read_text(encoding=kodierung)
    except (OSError, UnicodeDecodeError, LookupError):
        return False
    for zeile in text.splitlines():
        teile = zeile.replace(",", " ").split()
        if len(teile) >= 2 and teile[0] == "import" and any(t.split(".")[0] in staemme for t in teile[1:]):
            return True
        if len(teile) >= 2 and teile[0] == "from" and teile[1].split(".")[0] in staemme:
            return True
    return False


TEIL = """
=== TEIL {k} VON {n} ===
Die Antwort war zweimal leer oder abgeschnitten, deshalb geht die Aufgabe in Teilen. Ändere in diesem Teil nur: {namen}. Die anderen Teile ändern: {rest}. Antworte nur mit den Änderungsblöcken dieses Teils.
"""


def _teile(lauf, v, text, url):
    """Ein Versuch in Teilen (K25, BL-34): je Gruppe aus v.teile ein Auftrag, der Text des Versuchs mit TEIL am Ende.
    Die Antworten hintereinander sind die Antwort des Versuchs, Token und Sekunden summiert. Bleibt ein Teil leer oder
    abgeschnitten: ZuLang."""
    anbieter = getattr(lauf, "anbieter", None)
    texte = []
    summe = dict.fromkeys(("prompt_token", "ausgabe_token", "denk_token", "einlesen_s", "erzeugen_s", "usd"), 0)
    for k, gruppe in enumerate(v.teile, 1):
        rest = [name for g in v.teile if g is not gruppe for name in g]
        teil = text + TEIL.format(k=k, n=len(v.teile), namen=", ".join(gruppe), rest=", ".join(rest) or "nichts")
        grenze = max(bauauftrag.max_tokens(teil, lauf.modell), bauauftrag.AUSGABE_TOKEN)
        _klartext(f"> Teil {k} von {len(v.teile)}: {', '.join(gruppe)}")
        try:
            if anbieter is None:
                erg = lmrest.auftrag(url, lauf.modell, teil, max_tokens=grenze, denkstufe=v.denkstufe)
            else:
                erg = lmrest.auftrag(url, anbieter.modell_id, teil, max_tokens=grenze, denkstufe=v.denkstufe,
                                     schluessel=anbieter.schluessel, zusatz=openrouter.zusatz(v.denkstufe))
        except lmrest.AntwortUnbrauchbar as grund:
            v.messung = grund.ergebnis
            raise ZuLang(f"Versuch {v.nummer}, Teil {k} von {len(v.teile)} ({', '.join(gruppe)}): "
                         f"Antwort unbrauchbar: {grund}") from None
        texte.append(erg.text)
        for name in summe:
            summe[name] += getattr(erg, name, 0) or 0
    return lmrest.Ergebnis(text="\n\n".join(texte), stopgrund="stop", **summe)


def _versuch(lauf, v, text, rot, url):
    """Ein Versuch (Schritt 8) und, wenn grün, der Commit (Schritt 9); Exit 0, `_Gescheitert`
    für einen Fehler des Modells, `Uebergabe`, wenn Git den Commit ablehnt."""
    wurzel = lauf.wurzel
    nr = v.nummer
    anbieter = getattr(lauf, "anbieter", None)
    stack = getattr(lauf, "stack", "python")
    v.modell = lauf.modell if anbieter is None else anbieter.name
    v.max_tokens = bauauftrag.max_tokens(text, lauf.modell)
    _log(f"versuch={nr} anfrage token={bauauftrag.schaetze(text)} max_tokens={v.max_tokens}")
    _klartext(f"> Versuch {nr} von {VERSUCHE}: Modell schreibt …")
    anfrage_start = time.monotonic()
    try:
        if getattr(v, "teile", None):
            ergebnis = _teile(lauf, v, text, url)
        elif anbieter is None:
            ergebnis = lmrest.auftrag(url, lauf.modell, text, max_tokens=v.max_tokens,
                                      denkstufe=v.denkstufe)
        else:
            ergebnis = lmrest.auftrag(url, anbieter.modell_id, text, max_tokens=v.max_tokens,
                                      denkstufe=v.denkstufe, schluessel=anbieter.schluessel,
                                      zusatz=openrouter.zusatz(v.denkstufe))
    except lmrest.AntwortUnbrauchbar as grund:
        v.messung = grund.ergebnis
        raise _Gescheitert(f"Versuch {nr}: Antwort unbrauchbar: {grund}") from None
    finally:
        # HM-50: auch Server weg (Exit 4) und Strg+C (130) zählen die Zeit im Modell
        v.anfrage_s = time.monotonic() - anfrage_start
    v.ergebnis = ergebnis
    v.messung = ergebnis
    _klartext(f"> Antwort nach {round(v.anfrage_s)} s, Prüfung läuft …")
    _log(f"versuch={nr} antwort token={ergebnis.ausgabe_token} stopp={ergebnis.stopgrund}")
    try:
        bloecke = aenderung.lies(ergebnis.text)
        aenderung.wende_an(wurzel, bloecke, lauf.aendern, lauf.neu)
    except aenderung.Unbrauchbar as grund:
        raise _Gescheitert(f"Versuch {nr}: {grund}") from None
    if stack == "flutter":
        _importe_richten(wurzel, [*lauf.aendern, *lauf.neu])
        _nachziehen(lauf, nr)
    _tote_importe(wurzel, lauf)
    namen = getattr(getattr(lauf, "auftrag", None), "funktionen", None) or []
    # Welle S8b2: in einem Skript in Bash nach seinen Teilen (bashteile), in Python nach dem Syntaxbaum (teile)
    pruefer = {".py": teile.ausserhalb, ".sh": bashteile.ausserhalb, ".js": jsteile.ausserhalb,  # Welle S75a: .js
               ".php": phpteile.ausserhalb,  # Welle S84a (Kit-BL-582); eine Seite ist ein Ganzes (Kit-BL-635)
               ".dart": dartteile.ausserhalb,  # Welle S92 (Kit-BL-396); das native dart kennt kein funktion:
               ".ps1": pwshteile.ausserhalb}  # Welle S110 (Kit-BL-387); ein Programm ist ein Ganzes
    fremd = [p for p in lauf.aendern if namen and Path(p).suffix in pruefer and not testanpassung.ist_test(p)
             and pruefer[Path(p).suffix](lauf.stand.vorher[p].decode("utf-8", "replace"),
                                         (wurzel / p).read_text(encoding="utf-8", errors="replace"), namen)]
    if fremd:
        # Welle S18 (Kit-BL-429): In Bash gibt es keine import-Zeilen, und was start ist, sagt die Meldung dazu
        if all(Path(p).suffix == ".sh" for p in fremd):
            rat = (f"ändere nur diese Teile; start ist der Startblock: der Block im Wächter {bashteile.WAECHTER} … fi "
                   "und alles nach der letzten Funktion")
        else:
            rat = "ändere nur diese Funktionen und import-Zeilen"
        raise _Gescheitert(f"Versuch {nr}: geändert außerhalb von funktion: {', '.join(namen)} (in "
                           f"{', '.join(fremd)}); {rat}")
    # Welle S18 (Kit-BL-429): In Bash bleibt der Startblock am Ende; eine neue Funktion dahinter wäre beim Aufruf noch
    # nicht definiert, und die Selbstprüfung des Plans setzt sie davor (bashteile.einsetzen)
    for p in lauf.aendern:
        if Path(p).suffix == ".sh" and p in lauf.stand.vorher:
            name = bashteile.hinter_dem_startblock(lauf.stand.vorher[p].decode("utf-8", "replace"),
                                                   (wurzel / p).read_text(encoding="utf-8", errors="replace"))
            if name:
                raise _Gescheitert(f"Versuch {nr}: {p}: die Funktion {name} steht hinter dem Startblock; neue "
                                   f"Funktionen kommen davor, vor die Zeile {bashteile.WAECHTER}")
    # Welle S102 (BL-417): Ein Fix schaltete in drei Funktionen mit set +e den Abbruch für das ganze Skript ab
    for p in (p for p in [*lauf.aendern, *lauf.neu] if Path(p).suffix == ".sh"):
        vorher = bashteile.ohne_abbruch((lauf.stand.vorher.get(p) or b"").decode("utf-8", "replace"))
        jetzt = bashteile.ohne_abbruch((wurzel / p).read_text(encoding="utf-8", errors="replace"))
        dazu = [n for n in jetzt if n not in vorher]
        if dazu:
            raise _Gescheitert(f"Versuch {nr}: {p}: set +e in der Funktion {dazu[0]} schaltet den Abbruch bei Fehlern "
                               "für das ganze Skript ab, auch nach ihrem Ende. Fang den einen Fehler, mit dem du "
                               "rechnest: if ! befehl; then … fi")
    v.diff = lauf.diff()
    ziele = lauf.ziele
    start = time.monotonic()
    try:
        # Welle S8a: Bash zuerst mit bash -n — die Meldung ist für das Modell klarer als ein roter Test
        syntax = _syntaxfehler(wurzel, list(lauf.aendern) + list(lauf.neu), stack)
        if syntax:
            raise _Gescheitert(f"Versuch {nr}: Syntax: {syntax}")
        # Welle S70 (Kit-BL-567): ein Test, den der Mensch für einen Frank-Fix freigab, nur wo der Fix ihn rot macht
        for p in [p for p in lauf.aendern if testanpassung.ist_test(p) and p in lauf.stand.vorher]:
            fassungen = (lauf.stand.vorher[p].decode("utf-8", "replace"),
                         (wurzel / p).read_text(encoding="utf-8", errors="replace"))
            grund = (testanpassung.pruefen(wurzel, p, *fassungen)
                     or testanpassung.wortlaut_weg(wurzel, p, *fassungen))  # Welle S116 (Kit-BL-743)
            if grund:
                raise _Gescheitert(f"Versuch {nr}: {p}: {grund} (Kit-BL-567)")
        # Welle S9c: die Mindestqualität (shellcheck, ruff) — es zählt nur, was diese Änderung neu hineinbringt
        befunde = _guetefehler(wurzel, lauf, stack)
        if befunde:
            raise _Gescheitert(f"Versuch {nr}: Mindestqualität, neu durch diese Änderung: {befunde}")
        ohne_start = _einstieg_ohne_start(wurzel, lauf, stack)  # Welle S60 (Kit-BL-541)
        if ohne_start:
            raise _Gescheitert(f"Versuch {nr}: {', '.join(ohne_start)}: main ohne Startblock, so tut der Aufruf "
                               'nichts; ans Ende der Datei gehört if __name__ == "__main__": und darin '
                               "sys.exit(main()), mit import sys (Karte geruest)")
        # Welle S90 (Kit-BL-626): Eine geänderte Tabelle kommt auch in der Datenbank an, die der Mensch schon hat
        tabellen = altbestand.pruefe(wurzel, lauf.aendern) if stack == "php" else ""
        if tabellen:
            raise _Gescheitert(f"Versuch {nr}: {tabellen}")
        nach = bausteine.abnahme(wurzel, ziele, stack=stack)
        v.ausgabe = nach["ausgabe"]
        if nach["code"] != 0:
            raise _Gescheitert(f"Versuch {nr}: Abnahme bleibt rot (Code {nach['code']})\n"
                               f"{_ende(nach['ausgabe'])}")
        if nach["uebersprungen"]:
            raise _Gescheitert(f"Versuch {nr}: Abnahme grün, aber {nach['uebersprungen']} Test(s) "
                               "übersprungen oder als xfail gezählt")
        if nach["bestanden"] < 1:
            raise _Gescheitert(f"Versuch {nr}: Abnahme grün, aber kein Test bestanden")
        if stack == "dart":
            if rot.get("sammelfehler", False):
                if nach["gesammelt"] < rot["gesammelt"]:
                    raise _Gescheitert(f"Versuch {nr}: Abnahme sammelt {nach['gesammelt']} Tests, der "
                                       f"Rot-Lauf (Sammelfehler) sammelte schon {rot['gesammelt']}")
            elif rot["gesammelt"] > 0 and nach["gesammelt"] != rot["gesammelt"]:
                raise _Gescheitert(f"Versuch {nr}: Abnahme sammelt {nach['gesammelt']} Tests, der "
                                   f"Rot-Lauf sammelte {rot['gesammelt']}")
        else:
            if not rot.get("sammelfehler", rot["code"] == 2) and rot["code"] == 1 and rot["gesammelt"] > 0 and nach["gesammelt"] != rot["gesammelt"]:
                raise _Gescheitert(f"Versuch {nr}: Abnahme sammelt {nach['gesammelt']} Tests, der "
                                   f"Rot-Lauf sammelte {rot['gesammelt']}")
            if rot.get("sammelfehler", rot["code"] == 2) and nach["gesammelt"] < rot["gesammelt"]:
                raise _Gescheitert(f"Versuch {nr}: Abnahme sammelt {nach['gesammelt']} Tests, der "
                                   f"Rot-Lauf (Sammelfehler) sammelte schon {rot['gesammelt']}")
        dateien = _tests_der_aenderung(wurzel, [*lauf.aendern, *lauf.neu, *getattr(lauf, "bestand", []),
                                                *getattr(lauf, "nachgezogen", [])], stack)
        if dateien:
            if stack == "dart":
                code, aus, _ = bausteine.pruefe(wurzel, [stack, "test", *dateien],
                                                bausteine.FRIST_SMOKE_S, rein=False)
                v.ausgabe = aus
                if code != 0:
                    raise _Gescheitert(f"Versuch {nr}: Abnahme grün, aber die Tests der geänderten "
                                       f"Dateien sind rot (Code {code})\n{_ende(aus)}")
            else:
                with bausteine.kopie(wurzel) as ort:  # K30: auch diese Tests laufen in der Wegwerf-Kopie
                    code, aus, _ = bausteine.pruefe(ort, [sys.executable, "-m", "pytest", "-q", *dateien],
                                                    bausteine.FRIST_SMOKE_S, rein=False)
                v.ausgabe = aus
                if code == 5:  # pytest: nichts gesammelt, also nichts zu prüfen (HM-47)
                    _log(f"versuch={nr} geaenderte tests leer dateien={len(dateien)}")
                elif code != 0:
                    raise _Gescheitert(f"Versuch {nr}: Abnahme grün, aber die Tests der geänderten "
                                       f"Dateien sind rot (Code {code})\n{_ende(aus)}")
        ganz = _ganze_suite(wurzel, v, dateien, stack)
    finally:
        v.pruefen_s += time.monotonic() - start
    _log(f"versuch={nr} gruen")

    if lauf.fremd_bewegt():
        raise RuntimeError("HEAD wurde während der Prüfung von etwas anderem als der Werkbank "
                           "bewegt (fremder Commit)")
    pfade = (list(lauf.aendern) + [p for p in lauf.neu if (wurzel / p).exists()] + list(ziele)
             + list(getattr(lauf, "bestand", []))  # Welle S29; ältere Attrappen von lauf kennen es nicht
             + list(getattr(lauf, "nachgezogen", [])))  # Welle S92a (Kit-BL-654)
    try:
        lauf.eigener_kopf = bausteine.committe(wurzel, pfade,
                                               _nachricht(lauf.auftrag, lauf.laden_s, lauf.versuche, lauf.modelle))
    except bausteine.BausteinFehler as grund:
        v.grund = f"Commit abgelehnt: {grund}"
        raise Uebergabe(v.grund) from None
    _log("commit gemacht")
    rest = bausteine.unsauber(wurzel)
    if rest:
        _log("nicht im Commit: " + "; ".join(rest))
    elif ganz:  # HM-46: gemerkt wird nur nach einem vollen Lauf; den gibt es seit Welle S98 vor dem Commit
        merken(wurzel)
    return EXIT_OK


def _ganze_suite(wurzel, v, gelaufen, stack):
    """Welle S98 (Kit-BL-697): die volle Suite gleich nach der grünen Abnahme, wenn es Tests gibt, die in diesem Versuch
    nicht liefen (gelaufen: die Tests der geänderten Dateien). Rot heißt: Der Versuch ist gescheitert, und das Modell
    bekommt den Grund. Vorher zeigte sich das erst vor der nächsten Stufe, als „Bestand rot“, und der ganze Lauf hielt
    an. Ein Test, der nur manchmal rot ist, zählt nicht: Es gilt ein zweiter Lauf. Liefert, ob alles lief und grün ist;
    dafür entfällt der Lauf vor der nächsten Stufe (merken)."""
    if not bausteine.mit_pytest(stack):
        return False
    ordner = wurzel / kitpfade.testordner()
    alle = {p.relative_to(wurzel).as_posix() for p in ordner.rglob("test_*.py")}
    if not alle - set(gelaufen):
        return True
    for _ in range(2):
        code, aus, _ = bausteine.smoke_test(wurzel, stack)
        if code not in (1, 2):
            return code == 0
    v.ausgabe = aus
    raise _Gescheitert(f"Versuch {v.nummer}: Abnahme grün, aber andere Tests des Projekts sind jetzt rot (Code {code})"
                       f"; was sie prüfen, gilt weiter. {rote_tests(aus)}\n{_ende(aus)}")


def _reihe(lauf, text, rot, url, sitzung):
    """Schritt 8: höchstens VERSUCHE Versuche, jeder auf dem Stand nach Schritt 4. Nach einem
    Fehlschlag bekommt der nächste den Auftrag mit dem Wiederholungsteil; passt der nicht unter
    die Grenze, endet die Reihe mit diesem Grund — nichts wird gekürzt."""
    anfrage = text
    laden_s_naechster = lauf.laden_s
    denkstufe = DENKSTUFE
    teile_ = None
    for nr in range(1, VERSUCHE + 1):
        v = _Versuch(nr, laden_s_naechster)
        v.denkstufe = denkstufe
        v.teile = teile_
        laden_s_naechster = None
        lauf.versuche.append(v)
        if nr > 1:
            lauf.neu_beginnen()
        try:
            return _versuch(lauf, v, anfrage, rot, url)
        except _Gescheitert as grund:
            v.grund = str(grund)
            v.ende = time.monotonic()
            _log(f"versuch={nr} gescheitert: {v.grund.splitlines()[0]}")
            _klartext("> " + v.grund.splitlines()[0])
        if nr == VERSUCHE:
            raise Uebergabe(v.grund)
        gruende = [x.grund for x in lauf.versuche]
        gruppen = teile.gruppen(getattr(getattr(lauf, "auftrag", None), "funktionen", None) or [])
        zweimal = len(lauf.versuche) >= 2 and all(
            x.messung is not None and x.grund.startswith(f"Versuch {x.nummer}: Antwort unbrauchbar")
            for x in lauf.versuche[-2:])
        if teile_ is None and zweimal and len(gruppen) >= 2:
            teile_ = gruppen
            _klartext(f"> Zweimal leer oder abgeschnitten: der nächste Versuch geht in {len(gruppen)} Teilen")
        elif nr >= VERSUCHE_IMMER and not bauauftrag.neuer_fehler(gruende):
            _log(f"versuch={nr} fehler wie zuvor, keine weitere wiederholung")
            raise Uebergabe(v.grund)
        anfrage = bauauftrag.wiederholung(text, v.ergebnis.text if v.ergebnis else "", v.grund,
                                          gruende[:-1])
        # HM-82: `low` nur nach abgeschnittener oder leerer Antwort (lmrest hängt dann das Ergebnis
        # an); HTTP-Fehler, kaputtes JSON, Strom ohne [DONE], Timeout haben mit dem Denken nichts zu tun
        unbrauchbar = (v.grund.startswith(f"Versuch {nr}: Antwort unbrauchbar")
                       and v.messung is not None)
        denkstufe = DENKSTUFE_KNAPP if unbrauchbar else DENKSTUFE
        fest = getattr(lauf, "fest", None)
        if fest:
            ziel = fest if bauauftrag.passt(anfrage, fest) else None
        else:
            ziel = bauauftrag.modell_fuer(anfrage)
        if ziel is None:
            grenze = bauauftrag.GRENZE[fest or MODELL_GROSS]
            _log(f"wiederholung token={bauauftrag.schaetze(anfrage)} grenze={grenze} passt=False modell=-")
            zeile = _auftragszeile(anfrage, False, fest)
            raise Uebergabe(f"Wiederholung zu groß, die Reihe endet nach Versuch {nr}: {zeile}\n"
                            f"Grund des Versuchs {nr}: {v.grund}")
        if bauauftrag.GRENZE[ziel] > bauauftrag.GRENZE[lauf.modell]:
            _klartext(f"> Wiederholung passt nicht ins Turbo, das {kurzname(ziel)}-Modell wird geladen …")
            start = time.monotonic()
            try:
                laden_s_naechster = sitzung.modell(ziel)
            except BaseException:
                # HM-57: die Zeit im Laden zählt auch bei Fehler oder Strg+C (wie die Anfragezeit, HM-50)
                gebraucht = time.monotonic() - start
                lauf.laden_s += gebraucht
                v.laden_s = (v.laden_s or 0.0) + gebraucht
                raise
            lauf.modell = ziel
            lauf.modelle.append(ziel)
            lauf.laden_s += laden_s_naechster
        _log(f"wiederholung token={bauauftrag.schaetze(anfrage)} grenze={bauauftrag.GRENZE[lauf.modell]} passt=True modell={lauf.modell}")


def _festes_modell(entfernt=False):
    """Das Modell aus WERKBANK_MODELL (K28, BL-35): bau nimmt es in jedem Versuch und wechselt nie; leer heißt None,
    bau wählt wie bisher nach Größe. Steht der Schlüssel nicht in lmsteuerung.FENSTER, kommt sein Fenster aus LM
    Studio (lmsteuerung.fenster des geladenen Modells) und steht danach in FENSTER und in bauauftrag.GRENZE. Wirft
    Ablehnung mit entfernt und wenn LM Studio kein Fenster meldet."""
    fest = (os.environ.get("WERKBANK_MODELL") or "").strip()
    if not fest:
        return None
    if entfernt:
        raise Ablehnung("WERKBANK_MODELL gilt nur lokal, nicht mit --entfernt")
    if fest not in lmsteuerung.FENSTER:
        if lmsteuerung.HOSTER == "lmstudio":
            fenster = lmsteuerung.fenster(lmsteuerung.finde_lms(), fest)
        else:  # Welle S30: vLLM nennt das Fenster unter /v1/models
            try:
                url = os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL
                fenster = lmsteuerung.angebotene_modelle(url).get(fest)
            except lmsteuerung.LmStudioFehler:
                fenster = None
        if fenster is None:
            raise Ablehnung(f"WERKBANK_MODELL {fest}: in {lmsteuerung.HOSTER_NAME} nicht geladen, das Fenster ist "
                            "unbekannt")
        lmsteuerung.FENSTER[fest] = fenster
    if fest not in bauauftrag.GRENZE:
        bauauftrag.GRENZE[fest] = lmsteuerung.FENSTER[fest] - bauauftrag.AUSGABE_TOKEN
    return fest


_WAS_DER_FUND_SAGT = re.compile(r"^- \*\*(?:Reproschritte|Erwartung|Realität)\*\*:.*?(?=^- \*\*|\Z)", re.M | re.S)
NUR_DER_FUND = "Dein Fix ändert nur, was der Fund verlangt; den übrigen Code baust du nicht nach der Karte um.\n"


def mit_karte(wurzel, auftrag, text, ausgabe, sprache, modell):
    """Die Anfrage text für einen Fix von Frank mit der Karte, die zum Fund passt (wissen.zum_fund), vor der Aufgabe;
    für jede andere Stufe, ohne passende Karte und wenn sie damit nicht mehr ins Modell passt, text, wie er ist.

    Welle S93 (Kit-BL-672): Eine Stufe bringt ihren Code aus dem Plan mit, und Planer wie Testschreiber haben ihre
    Karten. Nur Frank schrieb ohne. In der Generalprobe zu Flutter brachte sein „Rückgängig“ eine gelöschte Aufgabe
    ohne ihren Haken zurück, und die Meldung blieb für immer stehen; beides steht in der Karte `dialoge`."""
    if not kitpfade.unter(getattr(auftrag, "plan", ""), kitpfade.frank_ordner()):
        return text
    fund = "".join(m.group(0) for m in _WAS_DER_FUND_SAGT.finditer(auftrag.aufgabe))
    try:
        karten = wissen.zum_fund(sprache, auftrag.titel, fund, ausgabe, auftrag.aendern + auftrag.neu)
    except wissen.WissenFalsch as fehler:
        _log(f"ohne karte: {fehler}")
        return text
    if not karten:
        return text
    da = bausteine.git(wurzel, "ls-files").splitlines()
    abschnitt = wissen.abschnitt(karten, sprache, wissen.praefix(wurzel), wissen.fremde(karten, da))
    mit = text.replace("\n=== AUFGABE ===\n", f"{abschnitt}{NUR_DER_FUND}\n=== AUFGABE ===\n", 1)
    if not bauauftrag.passt(mit, modell):
        return text
    _log(f"karte wissen/{sprache}/{karten[0][0].datei}")
    return mit


# Welle S126 (Kit-BL-791): Beim Bau einer Stufe schrieb das Modell die zwei Zeilen der nächsten gleich mit. Deren Test
# war danach grün, bevor sie an der Reihe war, und die Kaskade hielt an (Exit 47), obwohl alles stimmte.
VOM_PLANER = "- Geschrieben von werkbank.py plan mit "  # aus planer.plan_text
SCHON_DA = ("Der Code dieser Stufe stand nach der Stufe davor schon da, Zeile für Zeile wie im Plan. Neu ist nur ihr "
            "Test; ein Modell lief nicht (Kit-BL-791).")
EINGESETZT = ("Was diese Stufe bringt, stand nach der Stufe davor schon da, nur anders geschrieben. Das Kit hat den Code "
              "aus dem Plan eingesetzt, und alle Tests sind grün; ein Modell lief nicht (Kit-BL-791).")
_CODEZAUN = re.compile(r"^(`{3,})[^\n]*\n(.*?)^\1[ \t]*$", re.M | re.S)


def _nach_der_vorlage(wurzel, auftrag):
    """Der Text der Datei, die die Stufe ändert, mit ihrer Vorlage aus dem Plan darin, eingesetzt wie in der
    Selbstprüfung von plan. None, wenn das nicht geht oder nichts belegt: ein Fund (Frank), eine neue oder mehrere
    Dateien, nicht genau eine Vorlage, eine, die sich nicht einsetzen lässt, oder ein Plan von Hand. Nur von einem
    Plan aus werkbank.py plan steht fest, dass der Test der Stufe ohne sie rot war (planer.ueberfluessig_halt,
    Kit-BL-448)."""
    import selbstpruefung  # spät wie planer in _steht_schon: Nur dieser Weg braucht sie
    zaeune = _CODEZAUN.findall(auftrag.aufgabe)
    if (len(auftrag.aendern) != 1 or auftrag.neu or len(zaeune) != 1
            or kitpfade.unter(str(auftrag.plan), kitpfade.frank_ordner())
            or VOM_PLANER not in (wurzel / auftrag.plan).read_text(encoding="utf-8", errors="replace")):
        return None
    datei = auftrag.aendern[0]
    with tempfile.TemporaryDirectory(prefix="werkbank-vorlage-") as ort:
        ziel = Path(ort) / datei
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_bytes((wurzel / datei).read_bytes())
        if selbstpruefung._vorlagen_einsetzen(ort, [(datei, zaeune[0][1], False)]):
            return None
        return ziel.read_text(encoding="utf-8")


def _steht_schon(lauf, stack, rot):
    """Welle S126 (Kit-BL-791): Die Abnahmetests der Stufe sind grün, bevor das Modell sie baut (rot: ihr Lauf). Steht
    ihre Vorlage schon im Code, bis auf Kommentare und Leerraum, ist sie gebaut. Steht dasselbe in anderen Worten da,
    oder sieht kein Test den Unterschied, setzt das Kit die Vorlage ein; dann muss jede Prüfung einer Stufe und die
    ganze Suite grün sein, ebenso, wenn die Stufe einen vorhandenen Test in neuer Fassung mitbringt. Ein
    übersprungener Test belegt nichts. Liefert den Satz für Commit und Protokoll, sonst leer: Dann lehnt bau ab wie
    bisher und setzt den Baum zurück."""
    wurzel, auftrag = lauf.wurzel, lauf.auftrag
    nachher = None if rot["uebersprungen"] or rot["bestanden"] < 1 else _nach_der_vorlage(wurzel, auftrag)
    if nachher is None:
        return ""
    import planer  # spät: planer lädt bau
    datei, fehler = auftrag.aendern[0], ""
    roh = (wurzel / datei).read_bytes()
    gleich = planer._kern(roh.decode("utf-8").replace("\r\n", "\n"), datei) == planer._kern(nachher, datei)
    if gleich and not lauf.bestand:
        return SCHON_DA
    if not gleich:
        text = nachher.replace("\n", "\r\n") if b"\r\n" in roh else nachher
        (wurzel / datei).write_bytes(text.encode("utf-8"))
        fehler = (_syntaxfehler(wurzel, lauf.aendern, stack) or _guetefehler(wurzel, lauf, stack)
                  or (altbestand.pruefe(wurzel, lauf.aendern) if stack == "php" else ""))
    if not fehler:
        code, aus, _ = bausteine.smoke_test(wurzel, stack=stack)
        fehler = "" if code == 0 else rote_tests(aus) or f"Suite Code {code}"
    if fehler:
        _log(f"stufe steht nicht schon: {fehler.splitlines()[0]}")
        return ""
    return SCHON_DA if gleich else EINGESETZT


# Welle S134 (Kit-BL-813): In `Feld Q` ließ ein Auftrag zwei Module wegfallen. Dafür gab es keine Stufe; das Modell
# schrieb aendern: und als Code einen Kommentar. Löschen kann das Kit ohne Modell, und besser
GELOESCHT = ("Was wegfällt, hat das Kit selbst gelöscht, und alle Tests sind grün; ein Modell lief nicht (Kit-BL-813): "
             "{weg}")


def _faellt_weg(lauf, stack, trocken):
    """Die Stufe löscht die Dateien aus weg: und nimmt den Befehl mit, der eine noch lädt (wegfall.loeschen); ihre Tests
    liegen schon da. Danach ist jede Prüfung einer Stufe und die ganze Suite grün, sonst steht alles wieder da, und der
    Mensch liest den Grund."""
    import wegfall  # spät wie planer in _steht_schon
    wurzel, auftrag = lauf.wurzel, lauf.auftrag
    weg = [d for d in auftrag.weg if (wurzel / d).is_file()]
    if trocken:
        _stdout(f"Das Kit löscht ohne Modell: {', '.join(weg) or 'nichts mehr, es ist alles schon weg'}")
        lauf.zurueck()
        return EXIT_OK
    try:
        lader = wegfall.loeschen(wurzel, weg)
    except wegfall.NochGebraucht as grund:
        raise Uebergabe(f"{grund}; gelöscht ist nichts (Kit-BL-813)") from None
    fehler = _syntaxfehler(wurzel, lader, stack)
    if not fehler:
        code, aus, _ = bausteine.smoke_test(wurzel, stack=stack)
        fehler = "" if code == 0 else rote_tests(aus) or f"Suite Code {code}"
    if fehler:
        raise Uebergabe(f"Ohne {', '.join(weg)} läuft nicht mehr alles: {fehler} (Kit-BL-813)")
    code = _ohne_modell(lauf, GELOESCHT.format(weg=", ".join(weg) or "nichts, es war schon alles weg"),
                        f"> Stufe {auftrag.stufe}: Das Kit löscht {len(weg)} Datei{'en' * (len(weg) != 1)}", lader)
    wegfall.leere_ordner(wurzel, weg)
    return code


def _ohne_modell(lauf, satz, zeile=None, dazu=()):
    """Der Commit einer Stufe, die schon steht (_steht_schon): ihre Tests und, wenn das Kit ihn einsetzte, ihr Code,
    mit demselben Betreff und derselben Zeile Werkbank-Plan wie nach dem Modell. So zählen sie Loop, stand und
    Abschluss als gebaut. Mit zeile und dazu, weiteren Dateien im Commit, auch die Stufe, die nur löscht (_faellt_weg)."""
    wurzel, auftrag = lauf.wurzel, lauf.auftrag
    lauf.steht, lauf.modell = satz, None
    _klartext(zeile or f"> Stufe {auftrag.stufe} steht schon: " + (
        "nur ihr Test kommt dazu" if satz == SCHON_DA else "das Kit setzt den Code aus dem Plan ein"))
    sekunden, verbrauch = time.monotonic() - lauf.start, strom.commitzeile()
    try:
        lauf.eigener_kopf = bausteine.committe(wurzel, [*lauf.aendern, *dazu, *lauf.ziele, *lauf.bestand], (
            f"feat(stufe{auftrag.stufe}): {auftrag.titel}\n\n{satz}\n\n"
            f"Werkbank-Plan: {auftrag.plan}, Stufe {auftrag.stufe}\n"
            f"Werkbank-Versuche: 0 von {VERSUCHE}\n"
            f"Werkbank-Sekunden: {sekunden:.1f} (laden 0.0, einlesen 0.0, erzeugen 0.0, pruefen {sekunden:.1f})\n"
            + (f"Werkbank-Strom: {verbrauch}\n" if verbrauch else "")))
    except bausteine.BausteinFehler as grund:
        raise Uebergabe(f"Commit abgelehnt: {grund}") from None
    _log("commit ohne modell gemacht")
    if not bausteine.unsauber(wurzel):  # alles war grün, der Bestand vorher und die Tests der Stufe
        merken(wurzel)
    return EXIT_OK


def _alte_tests_nachtragen(wurzel, auftrag, lauf):
    """Welle S127 (Kit-BL-793): alte Tests, die der Auftrag als geändert nennt und der Plan nicht mitbringt, passt das
    Modell jetzt an (nachtrag.nachtragen). Sie gelten danach wie Zeilen bestand: aus dem Plan; ihre Quelle liegt bei den
    Notizen."""
    notizen = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen")
    url = os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL
    try:
        neu = nachtrag.nachtragen(wurzel, auftrag, url, notizen, _klartext)
    except nachtrag.NichtAngepasst as grund:
        raise Uebergabe(str(grund)) from None
    if not neu:
        return
    ordner = notizen / "bau" / f"{Path(auftrag.plan).stem}-stufe-{auftrag.stufe}-{lauf.beginn:%Y%m%d-%H%M%S}-alte-tests"
    auftrag.bestand.extend(nachtrag.ablegen(neu, ordner))
    lauf.bestand.extend(neu)
    lauf.pfade.extend(neu)
    _klartext(f"> Angepasst, im Commit der Stufe dabei: {', '.join(neu)} (Kit-BL-793)")


def _ablauf(wurzel, auftrag, lauf, trocken):
    stack = getattr(lauf, "stack", "python")
    probleme = _zustand_pruefen(wurzel, auftrag)
    if probleme:
        raise Ablehnung("Zustand passt nicht:\n  - " + "\n  - ".join(probleme))
    _log("zustand ok")

    lauf.festhalten()
    stand = _stand(wurzel)
    if stand is not None and _merk_lesen() == stand:
        _log("bestand gruen (gemerkt)")
        if not trocken:
            _klartext("> Bestand grün (gemerkt, ohne Testlauf)")
    else:
        if not trocken:
            _klartext("> Bestand: volle Testsuite läuft …")
        start = time.monotonic()
        code, aus, _ = bausteine.smoke_test(wurzel, stack=stack)
        lauf.bestand_s = time.monotonic() - start
        # Im Kit (Welle S5a): Ein frisches Projekt hat noch keinen Test — pytest endet dann mit 5 („no tests
        # ran“), oder mit 4, wenn der Test-Ordner noch gar nicht da ist (Git legt leere Ordner nicht an). Ein
        # leerer Bestand ist nicht rot; die Abnahmetests der Stufe sind dann die ersten Tests. Seit Welle S17
        # (Kit-BL-428) gilt das für jeden Stack, dessen Tests pytest fährt, auch bash: Ein frisches Projekt mit
        # stack = "bash" lehnte die erste Stufe sonst mit „Bestand rot (Code 5)“ ab, bevor das Modell lief.
        leer = bausteine.mit_pytest(stack) and (
            code == bausteine.PYTEST_KEINE_TESTS
            or (code == bausteine.PYTEST_AUFRUF_FALSCH and not (wurzel / kitpfade.testordner()).exists()))
        if code == bausteine.CODE_FRIST:  # Welle S98 (Kit-BL-697): nicht rot, nur zu langsam
            raise Ablehnung(f"Die Testsuite war nach {bausteine.FRIST_SMOKE_S // 60} Minuten nicht fertig und wurde "
                            f"beendet; ein Test hängt oder ist sehr langsam.\n{_ende(aus)}")
        # Welle S127 (Kit-BL-794): Die Tests verlangen schon, was die Stufe bringt
        vorweg = code == 1 and nachtrag.moeglich(stack) and nachtrag.vorweg(wurzel, auftrag)
        if code != 0 and not leer and not vorweg:
            satz = rote_tests(aus)  # Welle S48 (Kit-BL-503): vorn, was rot ist und woran
            import frankfix  # spät: frankfix lädt frank, und frank lädt bau
            weg = frankfix.rot_weg(aus, wurzel)  # Welle S105 (Kit-BL-699)
            raise Ablehnung(f"Bestand rot (Code {code}):\n" + (f"{satz}\n" if satz else "")
                            + (f"{weg}\n" if weg else "") + _ende(aus))
        _log("bestand leer" if leer else "bestand rot, mit der vorlage gruen" if vorweg else "bestand gruen")
        if not trocken:
            _klartext("> Bestand leer (noch keine Tests) — gilt als grün" if leer
                      else "> Rote Tests verlangen schon, was diese Stufe bringt; mit ihr sind alle grün (Kit-BL-794)"
                      if vorweg else f"> Bestand grün ({round(lauf.bestand_s)} s)")
        if stand is not None and not trocken and not vorweg:
            _merk_schreiben(stand)

    if not trocken and nachtrag.moeglich(stack):
        _alte_tests_nachtragen(wurzel, auftrag, lauf)

    for a in list(auftrag.abnahme) + list(getattr(auftrag, "bestand", [])):  # bestand: Welle S29
        ziel = wurzel / a.ziel
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_bytes((wurzel / a.quelle).read_bytes())
    if getattr(auftrag, "weg", None):  # Welle S134 (Kit-BL-813); ältere Attrappen kennen es nicht
        return _faellt_weg(lauf, stack, trocken)
    rot_start = time.monotonic()
    rot = bausteine.abnahme(wurzel, lauf.ziele, stack=stack)
    lauf.rot_s = time.monotonic() - rot_start
    if stack == "dart":
        if rot["code"] == 0:
            raise Ablehnung("Abnahmetests ohne Änderung grün — sie prüfen nichts, oder die Stufe ist "
                            "schon gebaut")
        if rot["code"] not in (1, 2, 3, 5):
            raise Ablehnung(f"Abnahmetests enden mit Code {rot['code']}:\n{_ende(rot['ausgabe'])}")
        if rot["gesammelt"] == 0:
            raise Ablehnung("keine Tests gesammelt")
    else:
        if rot["code"] == 0:
            satz = "" if trocken else _steht_schon(lauf, stack, rot)  # Welle S126 (Kit-BL-791)
            if satz:
                return _ohne_modell(lauf, satz)
            raise Ablehnung("Abnahmetests ohne Änderung grün — sie prüfen nichts, oder die Stufe ist "
                            "schon gebaut")
        if rot["code"] == 5:
            raise Ablehnung("keine Tests gesammelt")
        if rot["code"] not in (1, 2):
            raise Ablehnung(f"Abnahmetests enden mit Code {rot['code']}:\n{_ende(rot['ausgabe'])}")
    _log(f"abnahme rot code={rot['code']} gesammelt={rot['gesammelt']}")

    inhalte = {}
    for pfad in list(auftrag.lesen) + list(auftrag.aendern) + lauf.ziele:
        inhalte[pfad] = (wurzel / pfad).read_bytes()
    text = bauauftrag.baue(auftrag, inhalte, rot["ausgabe"].replace("\r\n", "\n"), stack)
    lauf.fest = _festes_modell(getattr(lauf, "entfernt", False))
    modell = lauf.fest or bauauftrag.modell_fuer(text)
    if modell is not None:
        text = mit_karte(wurzel, auftrag, text, rot["ausgabe"], stack, modell)
    if modell is None:
        passt = False
        grenze = bauauftrag.GRENZE[MODELL_GROSS]
    else:
        passt = bauauftrag.passt(text, modell)
        grenze = bauauftrag.GRENZE[modell]
        lauf.modell = modell
    zeile = _auftragszeile(text, passt, modell)
    _log(f"auftrag token={bauauftrag.schaetze(text)} grenze={grenze} passt={passt} modell={modell if modell is not None else '-'}")
    lauf.text = text

    if trocken:
        _stdout(zeile + "\n\n" + text)
        if not passt:
            raise Ablehnung("Auftrag zu groß: " + zeile)
        lauf.zurueck()
        return EXIT_OK
    if not passt:
        raise Ablehnung("Auftrag zu groß: " + zeile)

    if getattr(lauf, "entfernt", False):
        with openrouter.Sitzung(wurzel) as sitzung:
            _klartext(f"> Entfernt über OpenRouter: {sitzung.modell_id}")
            lauf.anbieter = sitzung
            lauf.modell = MODELL_GROSS
            lauf.laden_s = 0.0
            lauf.modelle.append(sitzung.name)
            return _reihe(lauf, text, rot, sitzung.url, sitzung)
    url = os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL
    with lmsteuerung.Sitzung(url=url) as sitzung:
        if lauf.modell in set(getattr(sitzung, "vorher", ())) | set(getattr(sitzung, "benutzt", ())):
            _klartext(f"> Schon geladen: {kurzname(lauf.modell)}")
        else:
            _klartext("> Modell wird geladen \u2026")
        start = time.monotonic()
        try:
            lauf.laden_s = sitzung.modell(lauf.modell)
        except BaseException:
            # HM-58: die Zeit im ersten Laden zählt auch bei Fehler oder Strg+C (wie HM-57 in der Wiederholung)
            lauf.laden_s = time.monotonic() - start
            raise
        lauf.modelle.append(lauf.modell)
        return _reihe(lauf, text, rot, url, sitzung)


def baue_stufe(plan, stufe, trocken=False, wurzel=None, entfernt=False):
    """Baut Stufe `stufe` aus `plan` im Git-Repo des aktuellen Ordners; liefert den Exit-Code."""
    wurzel = Path(wurzel) if wurzel else Path(os.getcwd())
    try:
        if not bausteine.ist_wurzel(wurzel):
            sys.stderr.write(f"{PROGRAMM}: bau: der Arbeitsordner ist nicht die Wurzel eines Git-Repos: "
                             f"{wurzel}\n")
            return EXIT_AUFRUF
    except FileNotFoundError as fehler:
        sys.stderr.write(f"{PROGRAMM}: bau: git fehlt: {fehler}\n")
        return EXIT_AUFRUF

    try:
        stack_wert = wege.stack(wurzel)
    except wege.WegFalsch as fehler:
        sys.stderr.write(f"{PROGRAMM}: bau: {fehler}\n")
        return EXIT_ABGELEHNT
    alte = wege.alte_wege(wurzel)
    if alte:
        sys.stderr.write(f"{PROGRAMM}: bau: Hinweis: {alte}\n")
    # Welle S75a: die Brücke zum Testlauf
    vorbereitet = {"js": jsteile, "php": phpteile, "flutter": dartteile, "pwsh": pwshteile}
    if stack_wert in vorbereitet:  # in JavaScript dazu package.json, in Flutter das Gerüst (Welle S92, Kit-BL-396)
        fehlt = vorbereitet[stack_wert].vorbereitung(wurzel, kitpfade.testordner())
        if fehlt:
            sys.stderr.write(f"{PROGRAMM}: bau: abgelehnt: {fehlt}\n")
            return EXIT_ABGELEHNT

    try:
        auftrag = bauauftrag.lies(wurzel, plan, stufe, stack_wert)
    except bauauftrag.AuftragFalsch as grund:
        sys.stderr.write(f"{PROGRAMM}: bau: {grund}\n")
        return EXIT_AUFRUF

    notiz_ablehnung = _notizordner_pruefen(wurzel)
    if notiz_ablehnung is not None:
        notiz_ordner, notiz_grund, notiz_rat = notiz_ablehnung
        sys.stderr.write(
            f"{PROGRAMM}: bau: abgelehnt: Notizordner {notiz_ordner} {notiz_grund} — "
            f"{notiz_rat}\n"
        )
        return EXIT_ABGELEHNT

    lauf = _Lauf(wurzel, auftrag)
    lauf.entfernt = entfernt or openrouter.an()  # Schalter WERKBANK_OPENROUTER wie --entfernt (Owner 2026-11-20)
    lauf.stack = stack_wert
    if stack_wert == "dart" and getattr(auftrag, "funktionen", None):
        sys.stderr.write(f"{PROGRAMM}: bau: funktion: nur für Python, nicht für stack {stack_wert}\n")
        return EXIT_AUFRUF
    schloss = _Schloss(wurzel)
    grund_text = None
    bericht = None
    try:
        schloss.nehmen()
        if stack_wert == "php" and not trocken:  # Welle S91 (Kit-BL-641): bevor neuer Code sie anfasst
            gesichert = datenbank.vor_kaskade(wurzel, plan, stufe)
            if gesichert:
                _klartext(f"> {gesichert}")
        code = _ablauf(wurzel, auftrag, lauf, trocken)
        grund_text = lauf.steht or None
    except Ablehnung as grund:
        grund_text = str(grund)
        code = _scheitern(lauf, EXIT_ABGELEHNT, f"abgelehnt: {grund}")
    except ZuLang as grund:
        grund_text = str(grund)
        code = _scheitern(lauf, EXIT_ZU_LANG, f"zu lang, auch in Teilen; an den Menschen übergeben, Baum zurückgesetzt: {grund}")
        if not trocken:
            bericht = _bericht_schreiben(lauf, auftrag, grund_text, EXIT_ZU_LANG)
            if bericht:
                grund_text = f"{grund_text}\nBericht: {bericht}"
    except Uebergabe as grund:
        grund_text = str(grund)
        code = _scheitern(lauf, EXIT_UEBERGABE, f"übergeben an den Menschen, Baum zurückgesetzt: {grund}")
        if not trocken:
            bericht = _bericht_schreiben(lauf, auftrag, grund_text)
            if bericht:
                grund_text = f"{grund_text}\nBericht: {bericht}"
    except (lmsteuerung.LmStudioFehler, lmrest.ServerNichtErreichbar) as grund:
        grund_text = str(grund)
        code = _scheitern(lauf, EXIT_LMSTUDIO, f"LM Studio: {grund}")
    except openrouter.OpenRouterFalsch as grund:
        grund_text = str(grund)
        code = _scheitern(lauf, EXIT_ABGELEHNT, f"abgelehnt: {grund}")
    except openrouter.OpenRouterWeg as grund:
        grund_text = str(grund)
        code = _scheitern(lauf, EXIT_LMSTUDIO, f"OpenRouter: {grund}")
    except KeyboardInterrupt:
        grund_text = "abgebrochen (Strg+C)"
        code = _scheitern(lauf, EXIT_ABGEBROCHEN, grund_text)
    except Exception as fehler:
        grund_text = f"Programmfehler: {fehler!r}"
        code = _scheitern(lauf, EXIT_PROGRAMMFEHLER, grund_text)
    finally:
        schloss.freigeben()
    if lauf.zurueckgelegt:
        grund_text = f"{grund_text or ''}\nzurückgelegt nach: {lauf.ablage()}".strip()
    if not trocken:
        _protokollieren(lauf, auftrag, code, grund_text)
        for zeile in _zusammenfassung(lauf, auftrag, code, grund_text, bericht):
            _klartext(zeile)
    return code


def _protokollieren(lauf, auftrag, code, grund):
    """Eine Zeile je Versuch (ohne Versuch: eine Zeile je Lauf) nach dem Zurücksetzen (sonst räumte
    es die Datei mit weg); die letzte Zeile trägt den Ausgang des Laufs. Nie ein Grund zum
    Scheitern."""
    quelle = f"{auftrag.plan}#stufe-{auftrag.stufe}"
    ergebnis = "ok" if code == EXIT_OK else "abgelehnt" if code == EXIT_ABGELEHNT else "fehler"
    commit = lauf.eigener_kopf if lauf.committet() else None
    zeilen = []
    for i, v in enumerate(lauf.versuche):
        letzter = i == len(lauf.versuche) - 1
        werte = dict(
            quelle=quelle, art="bau", modell=v.modell, versuch=v.nummer,
            ergebnis=ergebnis if letzter else "fehler", grund=grund if letzter else v.grund,
            exit=code if letzter else EXIT_UEBERGABE, commit=commit if letzter else None,
            sekunden=round(v.sekunden(), 2),
        )
        if v.laden_s is not None:
            werte["laden_s"] = round(v.laden_s, 2)
        if v.messung is not None:
            e = v.messung
            werte.update(einlesen_s=round(e.einlesen_s, 2), erzeugen_s=round(e.erzeugen_s, 2),
                         prompt_token=e.prompt_token, ausgabe_token=e.ausgabe_token,
                         denk_token=e.denk_token)
        zeilen.append(werte)
    if not zeilen:
        modell = lauf.modell
        if getattr(lauf, "entfernt", False):  # HM-91: der entfernte Weg, auch wenn die Sitzung nie öffnete
            anbieter = getattr(lauf, "anbieter", None)
            try:
                modell = anbieter.name if anbieter is not None else "openrouter/" + openrouter.einstellung(lauf.wurzel)
            except Exception:
                modell = "openrouter/"
        werte = dict(quelle=quelle, art="bau", modell=modell, ergebnis=ergebnis, grund=grund,
                     exit=code, sekunden=round(time.monotonic() - lauf.start, 2), commit=commit)
        if lauf.laden_s is not None:
            werte["laden_s"] = round(lauf.laden_s, 2)
        zeilen.append(werte)
    ordner = os.environ.get("WERKBANK_NOTIZEN") or "notizen"
    for werte in zeilen:
        try:
            protokoll.anhaengen(ordner, **werte)
        except OSError as fehler:
            sys.stderr.write(f"{PROGRAMM}: bau: Protokoll nicht geschrieben: {fehler}\n")
            return
        _log(f"protokoll ergebnis={werte['ergebnis']} exit={werte['exit']} versuch={werte.get('versuch')} "
             f"commit={werte['commit'] or '-'}")


def _zusammenfassung(lauf, auftrag, code, grund, bericht):
    """Die Zeilen der Klartext-Zusammenfassung nach dem Lauf."""
    entfernt = getattr(lauf, "entfernt", False)
    zeilen = [""]
    try:  # HM-52: ein stehender Commit gehört in die Zusammenfassung, auch nach Fehler/Strg+C
        steht = code != EXIT_OK and lauf.committet()
    except Exception:
        steht = False
    if code == EXIT_OK and getattr(lauf, "steht", ""):  # Welle S126 (Kit-BL-791)
        schon = "stand schon, " if lauf.steht in (SCHON_DA, EINGESETZT) else ""
        zeilen.append(f"Ergebnis: Stufe {auftrag.stufe} {schon}ohne Modell gebaut, Commit {lauf.eigener_kopf[:7]}")
    elif code == EXIT_OK:
        zeilen.append(f"Ergebnis: Stufe {auftrag.stufe} gebaut, Commit {lauf.eigener_kopf[:7]}")
    elif steht and code == EXIT_ABGEBROCHEN:
        zeilen.append(f"Ergebnis: Stufe {auftrag.stufe} gebaut, Commit {lauf.eigener_kopf[:7]}, "
                      "danach abgebrochen (Strg+C)")
    elif steht and code == EXIT_PROGRAMMFEHLER:
        zeilen.append(f"Ergebnis: Stufe {auftrag.stufe} gebaut, Commit {lauf.eigener_kopf[:7]}, "
                      "danach Fehler")
    elif code == EXIT_ABGELEHNT:
        zeilen.append("Ergebnis: abgelehnt, bevor das Modell lief")
    elif code == EXIT_LMSTUDIO:
        zeilen.append("Ergebnis: Fehler bei OpenRouter, nichts gebaut" if entfernt else "Ergebnis: Fehler bei LM Studio, nichts gebaut")
    elif code == EXIT_UEBERGABE:
        zeilen.append("Ergebnis: nicht gebaut, an dich übergeben; Baum zurückgesetzt")
    elif code == EXIT_ZU_LANG:
        zeilen.append("Ergebnis: nicht gebaut, die Antwort passt auch in Teilen nicht; an dich übergeben, Baum "
                      "zurückgesetzt")
    elif code == EXIT_ABGEBROCHEN:
        zeilen.append("Ergebnis: abgebrochen (Strg+C)")
    else:
        zeilen.append("Ergebnis: Programmfehler der Werkbank")
    if code in (EXIT_ABGELEHNT, EXIT_LMSTUDIO, EXIT_UEBERGABE, EXIT_ZU_LANG, EXIT_PROGRAMMFEHLER) and grund:
        erste = grund.splitlines()[0]
        if erste.endswith(":"):
            erste = erste[:-1]
        zeilen.append(f"Grund: {erste}")
    if lauf.versuche or lauf.laden_s is not None:
        gesamt = round(time.monotonic() - lauf.start)
        if gesamt >= 60:
            gesamt_str = f"{gesamt // 60} min {gesamt % 60} s"
        else:
            gesamt_str = f"{gesamt} s"
        t = round(lauf.bestand_s + lauf.rot_s + sum(v.pruefen_s for v in lauf.versuche))
        m = round((lauf.laden_s or 0.0) + sum(v.anfrage_s for v in lauf.versuche))
        zeilen.append(f"Dauer: {gesamt_str} (Tests {t} s, Modell {m} s)")
        if lauf.versuche:
            zeilen.append(f"Versuche: {len(lauf.versuche)} von {VERSUCHE}")
            if entfernt:
                usd = sum(getattr(v.messung, "usd", 0.0) for v in lauf.versuche if v.messung is not None)
                ohne = sum(1 for v in lauf.versuche if v.messung is None)
                zeilen.append(f"Kosten: {usd:.4f} USD bei OpenRouter"
                              + (f" (ohne {ohne} Versuch(e) ohne Messung)" if ohne else ""))
    if code == EXIT_OK:
        zeilen.append("Weiter: nächste Stufe, nach der Kette volle Suite")
    elif code == EXIT_ABGELEHNT:
        if grund and grund.startswith("Bestand rot"):
            zeilen.append("Weiter: Suite reparieren, dann neu starten")
        else:
            zeilen.append("Weiter: Grund beheben, dann neu starten")
    elif code == EXIT_LMSTUDIO:
        zeilen.append("Weiter: OpenRouter prüfen (werkbank.py openrouter), dann neu starten" if entfernt else "Weiter: LM Studio prüfen, dann neu starten")
    elif code in (EXIT_UEBERGABE, EXIT_ZU_LANG):
        if bericht:
            zeilen.append(f"Weiter: Bericht lesen: {bericht}")
        else:
            zeilen.append("Weiter: den Grund oben lesen")
    elif steht and code in (EXIT_ABGEBROCHEN, EXIT_PROGRAMMFEHLER):
        zeilen.append("Weiter: den Commit prüfen, nicht neu starten; Einzelheiten stehen oben")
    elif code == EXIT_ABGEBROCHEN:
        zeilen.append("Weiter: neu starten, wenn du willst")
    else:
        zeilen.append("Weiter: den Fehler melden; Einzelheiten stehen oben")
    return zeilen


def _fenced(inhalt, sprache=""):
    return bauauftrag.umzaeunen(inhalt.replace("\r\n", "\n"), sprache)


def _aufruf(wurzel):
    """Der Pfad von werkbank.py, wie man ihn aus der Wurzel ruft (in einem Projekt
    team/werkbank/werkbank.py); liegt die Werkbank ausserhalb, der volle Pfad."""
    datei = Path(__file__).resolve().parent / "werkbank.py"
    try:
        return datei.relative_to(Path(wurzel).resolve()).as_posix()
    except ValueError:
        return datei.as_posix()


def _bericht_text(lauf, auftrag, grund, zeit, code=EXIT_UEBERGABE):
    versuche = lauf.versuche
    erste = next((v.ergebnis for v in versuche if v.ergebnis is not None), None)
    gemessen = f"{erste.prompt_token} Token (Versuch 1)" if erste else "nicht gemessen (keine Antwort)"
    sekunden = sum(v.sekunden() for v in versuche) + (lauf.laden_s or 0.0)
    plan = auftrag.plan
    teile = [
        f"# Übergabe: {plan}, Stufe {auftrag.stufe} — {auftrag.titel}\n\n",
        "Die Werkbank hat diese Stufe nicht gebaut. Baum und Index stehen wieder auf dem Stand vor "
        "dem Aufruf; dieser Bericht ist für die Handanalyse.\n\n",
        "## Kopf\n\n",
        f"- Plan: {plan}\n- Stufe: {auftrag.stufe} — {auftrag.titel}\n"
        f"- Zeit: {zeit.isoformat(timespec='seconds')}\n"
        f"- Modell: {', '.join(lauf.modelle)}\n- Denkstufe: {DENKSTUFE}\n"
        f"- max_tokens: {versuche[0].max_tokens if versuche and versuche[0].max_tokens else bauauftrag.max_tokens(lauf.text, lauf.modell)}"
        " (Versuch 1)\n"
        f"- Ergebnis: Exit {code}, {len(versuche)} von {VERSUCHE} Versuchen, nicht grün\n"
        f"- Commit, auf den der Baum zurückgesetzt ist: {lauf.kopf or '(keiner)'}\n"
        f"- Auftragsgröße: geschätzt {bauauftrag.schaetze(lauf.text)} Token "
        f"({len(lauf.text.encode('utf-8'))} Byte), gemessen {gemessen}\n"
        f"- Sekunden: {sekunden:.1f}\n\n",
        "## Letzter Grund\n\n", _fenced(grund),
        *(["\n## Zurückgelegte Dateien\n\n"
           f"Nicht vom Lauf angelegt, deshalb nicht gelöscht, sondern unter `{lauf.ablage()}` abgelegt:\n\n"
           + "".join(f"- {p}\n" for p in lauf.zurueckgelegt)] if lauf.zurueckgelegt else []),
        "\n## Was du jetzt tun kannst\n\n",
        f"- `python {_aufruf(getattr(lauf, 'wurzel', None) or os.getcwd())} bau {plan} {auftrag.stufe} --trocken` "
        "zeigt Schätzung und "
        "Auftrag, ohne das Modell zu fragen.\n"
        "- Die Stufe kleiner schneiden: weniger Dateien in `aendern`, ein engerer Zusammenhang in "
        "`lesen`.\n"
        "- `lesen` ändern: fehlt dem Modell eine Datei, oder lenkt eine ab?\n"
        "- Von Hand bauen: die Abnahmetests der Stufe liegen im Plan-Ordner; ein entferntes Modell "
        "kommt nicht ins Spiel.\n\n",
    ]
    for v in versuche:
        teile.append(f"## Versuch {v.nummer}\n\n")
        teile.append("Grund:\n\n" + _fenced(v.grund or grund))
        teile.append("\nAntwort des Modells:\n\n" + _fenced(v.ergebnis.text if v.ergebnis
                                                          else "(keine Antwort)"))
        messung = getattr(v, "messung", None)
        roh = getattr(messung, "roh", "") if v.ergebnis is None and messung is not None else ""
        denken = getattr(messung, "denken", "") if v.ergebnis is None and messung is not None else ""
        if roh or denken:
            teile.append("\nRohtext vor dem Bereinigen:\n\n" + _fenced(roh or "(leer)"))
            teile.append("\nEnde des Denkens:\n\n" + _fenced(denken or "(leer)"))
        teile.append("\nAngewendeter Diff:\n\n" + _fenced(v.diff or "(nichts angewendet)", "diff"))
        teile.append("\nTestausgabe:\n\n" + _fenced(v.ausgabe or "(keine)") + "\n")
    teile.append("## Der erste Auftrag, wörtlich\n\n" + _fenced(lauf.text, "text"))
    return "".join(teile)


def _bericht_schreiben(lauf, auftrag, grund, code=EXIT_UEBERGABE):
    """Der Übergabe-Bericht für den Menschen unter <WERKBANK_NOTIZEN>/bau/; liefert den Pfad oder `None`.
    Nach dem Zurücksetzen, sonst räumte es die Datei mit weg."""
    if not lauf.versuche or lauf.text is None:
        return None
    zeit = datetime.now().astimezone()
    ordner = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "bau"
    stamm = f"{Path(auftrag.plan).stem}-stufe-{auftrag.stufe}-{zeit.strftime('%Y%m%d-%H%M%S')}"
    try:
        ordner.mkdir(parents=True, exist_ok=True)
        for n in range(1, 100):
            pfad = ordner / (f"{stamm}.md" if n == 1 else f"{stamm}-{n}.md")
            try:
                with open(pfad, "x", encoding="utf-8", newline="\n") as f:
                    f.write(_bericht_text(lauf, auftrag, grund, zeit, code))
                break
            except FileExistsError:
                continue
        else:
            raise OSError("zu viele Berichte in derselben Sekunde")
    except OSError as fehler:
        sys.stderr.write(f"{PROGRAMM}: bau: Bericht nicht geschrieben: {fehler}\n")
        return None
    sys.stderr.write(f"{PROGRAMM}: bau: Bericht: {pfad}\n")
    return str(pfad)


def _scheitern(lauf, code, text):
    """Ausgang ohne Exit 0: ist `HEAD` schon weiter, war der Commit fertig — sonst alles zurück."""
    if lauf is not None:
        if lauf.committet():
            sys.stderr.write(f"{PROGRAMM}: bau: {text}\n{PROGRAMM}: bau: der Commit steht, nichts zurückgesetzt\n")
            return code
        try:
            lauf.zurueck()
        except BaseException as fehler:
            sys.stderr.write(f"{PROGRAMM}: bau: Zurücksetzen gescheitert: {fehler!r}\n")
    sys.stderr.write(f"{PROGRAMM}: bau: {text}\n")
    return code
