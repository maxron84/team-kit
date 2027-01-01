"""Steuerung von LM Studio ueber `lms`: Server und Modelle, mit Aufraeumen am Ende."""

import contextlib
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

import einstellungen
import kitpfade
import ladung
import meldung
import strom
from modellwahl import MODELL_128K, MODELL_TURBO, MODELL_GROSS

# Mindestfenster der festen Eintraege in LM Studio; kleiner heisst: falsch geladen (gemessen 2026-11-03).
# MODELL_128K laedt die Werkbank nie; er steht hier, damit er weicht, wenn sie die Karte braucht. Seit Welle S30
# (Kit-BL-455) kommen Fenster, Adresse, Hoster und Schluessel aus den Einstellungen dieses Rechners (werkbank.py
# einstellen); die Vorgabe ist die von vorher. Mit vLLM als Hoster laedt die Werkbank nichts: Der Server haelt das
# Modell bereit, die Sitzung prueft nur, dass er es anbietet, mit einem Fenster, das reicht.
_WERTE = einstellungen.geltend()[0]
FENSTER = {MODELL_128K: 131072, MODELL_TURBO: _WERTE["turbo_fenster"], MODELL_GROSS: _WERTE["fenster"]}

VORGABE_URL = _WERTE["adresse"]
HOSTER = _WERTE["hoster"]
HOSTER_NAME = einstellungen.HOSTER[HOSTER]
SCHLUESSEL = _WERTE["schluessel"]
ERREICHBAR_FRIST_S = 3
SERVERSTART_FRIST_S = 30
LEERLAUF_S = 900


class LmStudioFehler(Exception):
    """Exit 4: LM Studio nicht erreichbar und nicht startbar, oder `lms` nicht gefunden."""


def finde_lms(umgebung=None):
    umgebung = os.environ if umgebung is None else umgebung
    gesetzt = umgebung.get("WERKBANK_LMS")
    if gesetzt:
        if not Path(gesetzt).is_file():
            raise LmStudioFehler(f"lms nicht gefunden: {gesetzt} (WERKBANK_LMS pruefen)")
        return gesetzt
    gefunden = shutil.which("lms")
    if gefunden:
        return gefunden
    name = "lms.exe" if sys.platform == "win32" else "lms"
    heim = Path.home() / ".lmstudio" / "bin" / name
    if heim.is_file():
        return str(heim)
    raise LmStudioFehler("lms nicht gefunden; Pfad in WERKBANK_LMS setzen")


def _befehl(lms, *args):
    if str(lms).lower().endswith(".py"):
        return [sys.executable, str(lms), *args]
    return [str(lms), *args]


def _lms(lms, *args, pruefen=True):
    try:
        r = subprocess.run(_befehl(lms, *args), capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
    except OSError as fehler:
        raise LmStudioFehler(f"lms nicht startbar: {fehler}") from fehler
    if pruefen and r.returncode != 0:
        raise LmStudioFehler(
            f"lms {' '.join(args)} endete mit {r.returncode}: {(r.stderr or r.stdout).strip()}"
        )
    return r.stdout


def _modelle_anfrage(url):
    """GET /v1/models, mit dem Schluessel der Einstellungen, wenn einer gesetzt ist (Welle S30)."""
    kopf = {"Authorization": f"Bearer {SCHLUESSEL}"} if SCHLUESSEL else {}
    return urllib.request.Request(url.rstrip("/") + "/v1/models", headers=kopf)


def erreichbar(url):
    """Erreichbar heisst: GET /v1/models antwortet binnen 3 s mit HTTP 200."""
    try:
        with urllib.request.urlopen(_modelle_anfrage(url), timeout=ERREICHBAR_FRIST_S) as antwort:
            return antwort.status == 200
    except Exception:
        return False


def angebotene_modelle(url):
    """Was der Server unter /v1/models anbietet (Welle S30, fuer vLLM): {id: Fenster oder None}; vLLM nennt das
    Fenster als max_model_len. Wirft LmStudioFehler, wenn er nicht antwortet."""
    try:
        with urllib.request.urlopen(_modelle_anfrage(url), timeout=ERREICHBAR_FRIST_S) as antwort:
            daten = json.loads(antwort.read().decode("utf-8"))
    except Exception as fehler:
        raise LmStudioFehler(f"{HOSTER_NAME} antwortet nicht unter {url.rstrip('/')}/v1/models: {fehler}") from None
    angebot = {}
    for eintrag in daten.get("data", []) if isinstance(daten, dict) else []:
        if isinstance(eintrag, dict) and isinstance(eintrag.get("id"), str):
            fenster_dort = eintrag.get("max_model_len")
            ganz = isinstance(fenster_dort, int) and not isinstance(fenster_dort, bool)
            angebot[eintrag["id"]] = fenster_dort if ganz else None
    return angebot


def geladene(lms):
    """Was LM Studio geladen hat, als {Name: Eintrag aus lms ps --json}. Der Name ist der, unter dem die Werkbank das
    Modell kennt: sein identifier, wenn er einer ihrer eigenen ist (ein Zwilling, Welle S96), sonst sein modelKey."""
    try:
        daten = json.loads(_lms(lms, "ps", "--json") or "[]")
    except json.JSONDecodeError:
        return {}
    return {e["identifier"] if e.get("identifier") in FENSTER else e["modelKey"]: e
            for e in (daten if isinstance(daten, list) else []) if isinstance(e, dict) and e.get("modelKey")}


def geladene_modelle(lms):
    return list(geladene(lms))


def fenster(lms, schluessel):
    """`contextLength` des geladenen Modells `schluessel` aus `lms ps --json`, sonst None."""
    wert = geladene(lms).get(schluessel, {}).get("contextLength")
    return wert if isinstance(wert, int) and not isinstance(wert, bool) else None


def _fenster_pruefen(lms, schluessel):
    gebraucht = FENSTER.get(schluessel)
    if gebraucht is None:
        return
    gefunden = fenster(lms, schluessel)
    if gefunden is not None and gefunden > gebraucht:  # Welle S96 (Kit-BL-696): mehr da als verlangt, also nutzen
        FENSTER[schluessel] = gefunden
    if gefunden is None or gefunden < gebraucht:
        gefunden_text = "nicht gemeldet" if gefunden is None else str(gefunden)
        raise LmStudioFehler(
            f"Fenster von {schluessel} zu klein: gefunden {gefunden_text}, gebraucht {gebraucht}; "
            "in LM Studio entladen oder mit dem festen Eintrag laden")


def laden(lms, schluessel, leerlauf_s=None, form=None):
    """Laedt ausdruecklich; gibt die Sekunden zurueck. Mit leerlauf_s entlaedt LM Studio das Modell selbst, wenn es
    so viele Sekunden keine Anfrage bekam (--ttl, K26). form (ladung.Form, Welle S96) sagt, wie geladen wird; ohne sie
    der Eintrag, wie er ist."""
    start = time.monotonic()
    was, *angaben = form.argumente(schluessel) if form is not None else [schluessel]
    with strom.messen():  # Welle S91 (Kit-BL-422)
        _lms(lms, "load", was, "--yes", *angaben, *(["--ttl", str(leerlauf_s)] if leerlauf_s else []))
    return time.monotonic() - start


def formen(lms, schluessel, bild=False):
    """Wie die Werkbank schluessel laden kann, die beste Art zuerst (ladung.formen, Welle S96): der Turbo mit mehreren
    Anfragen zugleich, das Modell fuer grosse Anfragen und den Berater mit einer und dem ganzen Fenster."""
    if schluessel not in (MODELL_TURBO, MODELL_GROSS):
        return [ladung.Form(schluessel)]
    return ladung.formen(lms, schluessel, FENSTER[schluessel],
                         ladung.plaetze_soll() if schluessel == MODELL_TURBO else 1, MODELL_TURBO, bild)


def entladen(lms, schluessel):
    _lms(lms, "unload", schluessel)


def sprachmodelle(lms):
    """geladene ohne die Modelle, die nur Text in Zahlen verwandeln (embedding)."""
    return {n: e for n, e in geladene(lms).items() if e.get("type", "llm") == "llm"}


def was_laeuft(url=None):
    """Was gerade geladen ist, je Modell ein Satz für den Menschen (Welle S96, Kit-BL-696); leer, wenn nichts geladen
    ist, None, wenn der Server nicht läuft. Lädt und startet nichts."""
    url = url or os.environ.get("WERKBANK_URL") or VORGABE_URL
    if not erreichbar(url):
        return None
    try:
        if HOSTER != "lmstudio":
            return [ladung.satz({"modelKey": n, "contextLength": f, "parallel": ladung.plaetze_soll()})
                    for n, f in angebotene_modelle(url).items()]
        return [ladung.satz(e) for e in sprachmodelle(finde_lms()).values()]
    except LmStudioFehler:
        return None


def laufendes():
    """Für einstellen --laufendes (Kit-BL-696): (Name, Fenster) des Modells, das der Mensch in LM Studio geladen hat.
    Wirft LmStudioFehler mit dem Satz für ihn, wenn es keines oder mehrere gibt."""
    if HOSTER != "lmstudio":
        da = angebotene_modelle(os.environ.get("WERKBANK_URL") or VORGABE_URL)
    else:
        da = {n: e.get("contextLength") for n, e in sprachmodelle(finde_lms()).items()}
    if not da:
        raise LmStudioFehler(f"In {HOSTER_NAME} ist kein Modell geladen. Lade dort das, mit dem die Werkbank arbeiten "
                             "soll, dann noch einmal")
    if len(da) > 1:
        raise LmStudioFehler(f"In {HOSTER_NAME} sind mehrere Modelle geladen: {', '.join(sorted(da))}. Entlade alle "
                             "bis auf das, mit dem die Werkbank arbeiten soll, oder nenne es: modell=<Name>")
    return next(iter(da.items()))


def fenster_suchen(name):
    """Für einstellen (Kit-BL-696): das größte Fenster, mit dem name ganz auf die Karte passt, durch Laden gefunden
    (ladung.groesstes_fenster); None, wenn es keines gab. Vorher entlädt es, was die Werkbank geladen hat."""
    if HOSTER != "lmstudio":
        return angebotene_modelle(os.environ.get("WERKBANK_URL") or VORGABE_URL).get(name)
    schluss()
    with Sitzung() as sitzung:
        return ladung.groesstes_fenster(sitzung.lms, name, laden, entladen)


def sperrdatei():
    """Ort der Sperre: ein Server pro Maschine, also eine Sperre pro Maschine."""
    return Path(os.environ.get("WERKBANK_SPERRE")
                or Path(tempfile.gettempdir()) / "werkbank-lmstudio.lock")


def zustand_pfad():
    """Die Zustandsdatei neben der Sperre (K26, BL-33): dieselbe mit der Endung .json."""
    sperre = sperrdatei()
    if sperre.suffix.lower() == ".json":
        return sperre.with_name(sperre.name + ".zustand.json")
    return sperre.with_suffix(".json")


def zustand_lesen():
    """Welche Modelle die Werkbank geladen hat (geladen) und welche ihr weichen mussten (verdraengt), je eine Liste
    von Schluesseln. Fehlt die Datei: zwei leere Listen; ist sie nicht in Form, ebenso, mit einer Zeile auf stderr."""
    leer = {"geladen": [], "verdraengt": []}
    pfad = zustand_pfad()
    if not pfad.exists():
        return leer
    try:
        daten = json.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, ValueError) as fehler:
        sys.stderr.write(f"[lms] Zustand nicht lesbar, gilt als leer: {fehler}\n")
        return leer
    if not isinstance(daten, dict):
        sys.stderr.write("[lms] Zustand nicht in Form, gilt als leer\n")
        return leer
    return {k: [s for s in daten[k] if isinstance(s, str)] if isinstance(daten.get(k), list) else []
            for k in leer}


def zustand_schreiben(zustand):
    """Schreibt geladen und verdraengt in die Zustandsdatei; sind beide leer, ist die Datei danach weg."""
    pfad = zustand_pfad()
    geladen, verdraengt = list(zustand.get("geladen", [])), list(zustand.get("verdraengt", []))
    if not geladen and not verdraengt:
        pfad.unlink(missing_ok=True)
        return
    pfad.write_text(json.dumps({"geladen": geladen, "verdraengt": verdraengt}), encoding="utf-8")


def berater_laeuft(port=None):
    """BL-439 (Skizze H, Welle S22): Hört der Vermittler des Beraters auf 127.0.0.1 (consultant.PORT)? Solange er
    läuft, hält er die Sperre von LM Studio (consultant.lauf); dann ist er es, der einen Lauf aufhält."""
    if port is None:
        import consultant  # spät: consultant importiert lmsteuerung
        port = consultant.PORT
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.3):
            return True
    except OSError:
        return False


BERATER_FAEHRT = ("Bist du der Berater: Starte den Lauf nicht selbst; werkbank.py fahren fährt die Zeile von stand, "
                  "auf die Freigabe des Menschen (Kit-BL-482)")


def ruft_der_berater():
    """Welle S121 (Kit-BL-773): ob der Berater den Befehl fährt, nicht der Mensch: Cline setzt CLINE_ACTIVE für jeden."""
    return os.environ.get("CLINE_ACTIVE") == "true"


def belegt(pfad):
    """Die Meldung einer belegten Sperre (HM-2); läuft der Berater, nennt sie ihn und den Weg (BL-439). Im Feld
    (2026-12-13) ließ der Berater den Menschen den Abschluss fahren, während er selbst lief: Exit 4, über
    architekt.sh 42, und die Meldung nannte nur die Sperre. Seit Welle S42 (Kit-BL-482) sagt sie auch dem Berater
    den Weg: In Kaskade 7 startete er den zweiten Abschluss selbst, statt ihn mit werkbank.py fahren zu fahren, und
    las nur, er solle sich mit Strg+C beenden. Seit Welle S121 (Kit-BL-773) liest er nur noch seinen Weg: In `Feld Q`
    bat er den Menschen, ihn zu beenden, die Zeile abzutippen und ihn neu zu starten."""
    if ruft_der_berater() and berater_laeuft():
        return ("den Lauf startest du nicht selbst, und der Mensch muss nichts beenden und nichts abtippen: Ruf jetzt "
                f"{kitpfade.PYTHON} team/werkbank/werkbank.py fahren auf, allein in einem Aufruf; es fährt die Zeile von "
                "stand, auf seine Freigabe (Kit-BL-482, Kit-BL-773)")
    text = f"ein anderer Werkbank-Lauf nutzt LM Studio (Sperre {pfad}); danach erneut starten"
    if berater_laeuft():
        text += (". Der Berater läuft und hält die Sperre: Beende ihn mit Strg+C in seinem Terminal, fahre den "
                 f"Befehl noch einmal, dann starte den Berater neu. {BERATER_FAEHRT}")
    return text


def _sperre_nehmen(pfad):
    """Nicht blockierende Dateisperre; das Betriebssystem loest sie auch bei Absturz."""
    datei = open(pfad, "a+b")
    try:
        if sys.platform == "win32":
            import msvcrt
            datei.seek(0)
            msvcrt.locking(datei.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(datei.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        datei.close()
        return None
    return datei


def _sperre_geben(datei):
    try:
        if sys.platform == "win32":
            import msvcrt
            datei.seek(0)
            msvcrt.locking(datei.fileno(), msvcrt.LK_UNLCK, 1)
    except OSError:
        pass
    datei.close()


class Sitzung:
    """Haelt beim Eintritt den Zustand fest und stellt ihn beim Austritt wieder her."""

    def __init__(self, url=VORGABE_URL, lms=None, erreichbar_fn=None,
                 frist_s=SERVERSTART_FRIST_S, pause_s=0.5):
        self.url = url
        self._lms_wert = lms
        self._erreichbar = erreichbar_fn or erreichbar
        self.frist_s = frist_s
        self.pause_s = pause_s
        self.server_gestartet = False
        self.vorher = set()
        self.benutzt = []
        self.zurueck = []
        self._sperre = None
        self._abbruch = False
        self.bild = False  # Welle S96: ob die nächste Anfrage ein Bild trägt; dann lädt modell den Teil für Bilder mit
        self._gesagt = set()  # und welches Modell schon auf dem Bildschirm steht

    @property
    def lms(self):
        if self._lms_wert is None:
            self._lms_wert = finde_lms()
        return self._lms_wert

    def __enter__(self):
        # Zwei Laeufe teilen sich einen Server; der zweite wuerde ihn als fremd
        # uebernehmen und der erste ihn unter ihm abschalten (HM-2).
        pfad = sperrdatei()
        self._sperre = _sperre_nehmen(pfad)
        if self._sperre is None:
            sys.stderr.write("[sperre] belegt\n")
            raise LmStudioFehler(belegt(pfad))
        sys.stderr.write("[sperre] erhalten\n")
        try:
            self._eintreten()
            return self._zustand_uebernehmen()
        except BaseException:
            self._sperre_freigeben()
            raise

    def _sperre_freigeben(self):
        if self._sperre is not None:
            _sperre_geben(self._sperre)
            self._sperre = None

    def _eintreten(self):
        if HOSTER != "lmstudio":  # Welle S30: der Server haelt das Modell bereit, die Werkbank startet und laedt nichts
            if not self._erreichbar(self.url):
                raise LmStudioFehler(f"{HOSTER_NAME} nicht erreichbar: {self.url}; die Werkbank startet ihn nicht, "
                                     "starte ihn mit dem Modell")
            return self
        lms = self.lms
        if self._erreichbar(self.url):
            self.vorher = set(geladene_modelle(lms))
            return self
        if self.url.rstrip("/") != VORGABE_URL:
            raise LmStudioFehler(f"LM Studio nicht erreichbar: {self.url}")
        # Eigentum vor dem Aufruf vermerken: Strg+C mitten im Start laesst den Server
        # sonst zurueck (HM-5). Ein unnoetiges `server stop` ist harmlos.
        self.server_gestartet = True
        try:
            port = urllib.parse.urlsplit(VORGABE_URL).port or 1234  # Welle S30: der Port der Adresse
            _lms(lms, "server", "start", "--bind", "127.0.0.1", "--port", str(port))
            ende = time.monotonic() + self.frist_s
            while not self._erreichbar(self.url):
                if time.monotonic() >= ende:
                    raise LmStudioFehler(
                        f"LM Studio nach {self.frist_s} s nicht erreichbar")
                time.sleep(self.pause_s)
            self.vorher = set(geladene_modelle(lms))
        except BaseException:
            self._server_stoppen()
            raise
        return self

    def _zustand_uebernehmen(self):
        """Liest die Zustandsdatei (K26, BL-33): Modelle, die eine fruehere Sitzung der Werkbank geladen hat und die
        noch geladen sind, zaehlen als selbst geladen, nicht als vorher geladen; verdraengte kommen nach zurueck."""
        if HOSTER != "lmstudio":
            return self
        zustand = zustand_lesen()
        self.benutzt = [s for s in zustand["geladen"] if s in self.vorher]
        self.vorher -= set(self.benutzt)
        self.zurueck = list(zustand["verdraengt"])
        return self

    def _merken(self):
        """Schreibt benutzt und zurueck in die Zustandsdatei; wirft nie, ein Fehler steht auf stderr."""
        if HOSTER != "lmstudio":
            return
        try:
            zustand_schreiben({"geladen": self.benutzt, "verdraengt": self.zurueck})
        except OSError as fehler:
            sys.stderr.write(f"[lms] Zustand nicht geschrieben: {fehler}\n")

    def modell(self, schluessel):
        """Stellt sicher, dass `schluessel` geladen ist; gibt `laden_s` zurueck (0.0, wenn schon da). Selbst geladen
        heisst: mit LEERLAUF_S und in der Zustandsdatei; ist das Fenster zu klein, wird es gleich wieder entladen.
        Mit vLLM (Welle S30) nur die Pruefung, dass der Server das Modell anbietet, mit einem Fenster, das reicht."""
        if HOSTER != "lmstudio":
            angebot = angebotene_modelle(self.url)
            if schluessel not in angebot:
                raise LmStudioFehler(f"{HOSTER_NAME} unter {self.url} bietet {schluessel} nicht an, nur "
                                     f"{', '.join(sorted(angebot)) or 'nichts'}: Starte ihn mit diesem Modell oder "
                                     "stelle die Werkbank um (werkbank.py einstellen modell=<Name>)")
            gebraucht, gemeldet = FENSTER.get(schluessel), angebot[schluessel]
            if gebraucht and gemeldet and gemeldet > gebraucht:  # Welle S96 (Kit-BL-696): nutzen, was da ist
                FENSTER[schluessel] = gemeldet
            if gebraucht and gemeldet is not None and gemeldet < gebraucht:
                raise LmStudioFehler(f"Fenster von {schluessel} zu klein: {HOSTER_NAME} nennt {gemeldet}, gebraucht "
                                     f"{gebraucht} (werkbank.py einstellen fenster=<Zahl>)")
            return 0.0
        arten = formen(self.lms, schluessel, self.bild)
        geladen = geladene(self.lms)
        if schluessel in geladen and self._passt(geladen[schluessel], arten):
            self._fenster(schluessel)
            if not arten[0].schlicht:
                self._sagen(schluessel, geladen[schluessel], "schon geladen")
            return 0.0
        for anderes in list(self.benutzt):
            if anderes in geladen:  # Welle S96: auch dasselbe Modell, wenn es in einer schwächeren Form da ist
                entladen(self.lms, anderes)
            self.benutzt.remove(anderes)
        if schluessel in geladen and schluessel in self.vorher:  # von Hand geladen: kommt am Ende zurueck (K26)
            entladen(self.lms, schluessel)
            self.vorher.discard(schluessel)
            if schluessel not in self.zurueck:
                self.zurueck.append(schluessel)
        # Zwei grosse Modelle passen nicht auf die Karte: jedes andere geladene FENSTER-Modell weicht.
        # War es vorher geladen, kommt es beim Schlussbefehl oder bei Strg+C zurueck (K26).
        geladen = geladene_modelle(self.lms)
        for anderes in geladen:
            if anderes in FENSTER and anderes != schluessel:
                if anderes in self.vorher and anderes not in self.zurueck:
                    self.zurueck.append(anderes)
                    sys.stderr.write(f"[lms] entladen, war vorher geladen: {anderes}\n")
                entladen(self.lms, anderes)
        # Vor dem Laden vermerken: bricht Strg+C das Laden ab, laedt das Modell
        # evtl. im Hintergrund fertig und muss trotzdem entladen werden (HM-5).
        selbst = schluessel not in self.vorher
        if selbst:
            self.benutzt.append(schluessel)
        self._merken()
        dauer = self._laden(schluessel, LEERLAUF_S if selbst else None, arten)
        self._fenster(schluessel)
        return dauer

    def leeren(self):
        """Macht die Karte frei für ein Programm neben LM Studio, etwa das Zeichenmodell (Welle S132, Kit-BL-801):
        entlädt jedes geladene Modell. Was der Mensch geladen hatte, kommt wie sonst beim Schlussbefehl oder bei Strg+C
        zurück (K26)."""
        if HOSTER != "lmstudio":
            return
        for name in geladene_modelle(self.lms):
            entladen(self.lms, name)
            if name in self.vorher and name not in self.zurueck:
                self.zurueck.append(name)
        self.vorher.clear()
        self.benutzt.clear()
        self._gesagt.clear()
        self._merken()

    def _passt(self, eintrag, arten):
        """Ob das geladene Modell genügt: in der besten Art, die geht; mit einem Bild muss es Bilder sehen."""
        return eintrag.get("vision") is not False if self.bild else arten[0].gilt(eintrag)

    def _laden(self, schluessel, leerlauf_s, arten):
        """Lädt in der ersten Art, die geht (Welle S96, Kit-BL-694), und sagt, was jetzt da ist. Was vorher scheiterte,
        merkt sich ladung. Scheitert alles, kommt der letzte Fehler, mit dem Modell daneben, das den Platz nimmt."""
        start, erster = time.monotonic(), None
        for art in arten:
            try:
                laden(self.lms, schluessel, leerlauf_s, **({} if art.schlicht else {"form": art}))
            except LmStudioFehler as fehler:
                erster = erster or fehler
                if art is arten[-1]:
                    raise LmStudioFehler(f"{fehler}{self._fremd(schluessel)}") from None
                continue
            if erster is not None:
                ladung.merken(schluessel, art, erster)
            if not art.schlicht:
                self._gesagt.discard(schluessel)
                self._sagen(schluessel, geladene(self.lms).get(schluessel), "geladen")
            return time.monotonic() - start

    def _sagen(self, schluessel, eintrag, wie):
        """Einmal je Sitzung und Laden: welches Modell mit welchem Fenster da ist (Kit-BL-696)."""
        if eintrag and schluessel not in self._gesagt:
            self._gesagt.add(schluessel)
            meldung.info("modell", f"{wie}: {ladung.satz(eintrag)}")

    def _fremd(self, schluessel):
        """Der Satz, wenn ein Modell geladen ist, das nicht der Werkbank gehört und ihrem den Platz nimmt (Welle S96,
        Kit-BL-696); sonst leer."""
        try:
            andere = {n: e for n, e in geladene(self.lms).items() if n not in FENSTER}
        except LmStudioFehler:
            return ""
        if not andere:
            return ""
        name = next(iter(andere))
        return (f". In LM Studio ist {ladung.satz(andere[name])} geladen; daneben passt {schluessel} nicht auf die "
                "Karte. Entlade es dort, oder lass die Werkbank damit arbeiten: werkbank.py einstellen --laufendes "
                "(Kit-BL-696)")

    def plaetze(self, schluessel):
        """Wie viele Anfragen zugleich das geladene Modell annimmt (Welle S96), wie LM Studio es meldet; vLLM reiht
        selbst ein."""
        if HOSTER != "lmstudio":
            return ladung.plaetze_soll()
        wert = geladene(self.lms).get(schluessel, {}).get("parallel")
        return wert if isinstance(wert, int) and wert > 0 else 1

    def abgestuerzt(self, schluessel):
        """Nach einer Anfrage, die scheiterte (Welle S96): Ist das Modell weg, war die Karte voll. Dann merkt sich
        ladung die nächstschwächere Art, und modell lädt sie. True, wenn es so war."""
        if HOSTER != "lmstudio" or schluessel in geladene(self.lms):
            return False
        arten = formen(self.lms, schluessel, self.bild)
        if len(arten) > 1:
            ladung.merken(schluessel, arten[1], "das Modell fiel mitten in einer Anfrage aus")
            meldung.warnung("modell", f"{schluessel} fiel mitten in einer Anfrage aus, die Karte war voll. Die "
                                      "Werkbank lädt es eine Stufe kleiner und fragt noch einmal (Kit-BL-694).")
        return True

    def _fenster(self, schluessel):
        """_fenster_pruefen; ist das Fenster zu klein und das Modell selbst geladen, wird es vorher entladen."""
        try:
            _fenster_pruefen(self.lms, schluessel)
        except LmStudioFehler:
            if schluessel in self.benutzt:
                self.benutzt.remove(schluessel)
                try:
                    entladen(self.lms, schluessel)
                except LmStudioFehler:
                    pass
                self._merken()
            raise

    def abbruch(self):
        """Hat der Aufrufer Strg+C selbst abgefangen, raeumt der Austritt trotzdem auf wie bei Strg+C (K26)."""
        self._abbruch = True

    def _server_stoppen(self):
        if self.server_gestartet:
            try:
                _lms(self.lms, "server", "stop")
            except LmStudioFehler:
                pass
            self.server_gestartet = False

    def _aufraeumen(self):
        """Bei Strg+C wie der Schlussbefehl (K26): selbst geladene Modelle entladen, verdraengte ohne Leerlauf
        zurueckladen, die Zustandsdatei leeren, den selbst gestarteten Server stoppen; wirft nie (HM-56)."""
        if HOSTER != "lmstudio":
            return
        for schluessel in list(self.benutzt):
            try:
                entladen(self.lms, schluessel)
            except LmStudioFehler:
                pass
        self.benutzt.clear()
        for schluessel in list(self.zurueck):
            try:
                if schluessel not in geladene_modelle(self.lms):
                    laden(self.lms, schluessel)
                    sys.stderr.write(f"[lms] wieder geladen: {schluessel}\n")
            except LmStudioFehler as fehler:
                sys.stderr.write(f"[lms] nicht wieder geladen: {schluessel}: {fehler}\n")
        self.zurueck.clear()
        self._merken()
        self._server_stoppen()

    def __exit__(self, art, wert, spur):
        """Strg+C raeumt auf wie der Schlussbefehl, ebenso nach abbruch. Sonst, auch nach einem Fehler, bleiben die
        Modelle geladen und stehen in der Zustandsdatei (K26, BL-33); den selbst gestarteten Server stoppt der
        Austritt immer."""
        try:
            if self._abbruch or (art is not None and issubclass(art, KeyboardInterrupt)):
                self._aufraeumen()
            else:
                self._merken()
                self._server_stoppen()
        finally:
            self._sperre_freigeben()
        return False


@contextlib.contextmanager
def karte_frei(lms=None):
    """Für ein Programm, das die Karte ganz braucht und lange läuft, etwa ComfyUI (Welle S132, Kit-BL-801): hält die
    Sperre und entlädt jedes Modell, ohne den Server zu starten. Was der Mensch geladen hatte, kommt wie sonst beim
    Schlussbefehl zurück (K26)."""
    pfad = sperrdatei()
    sperre = _sperre_nehmen(pfad)
    if sperre is None:
        raise LmStudioFehler(belegt(pfad))
    try:
        if HOSTER == "lmstudio":
            lms, zustand = lms or finde_lms(), zustand_lesen()
            weg = geladene_modelle(lms)
            for name in weg:
                entladen(lms, name)
            fremd = [n for n in weg if n not in zustand["geladen"] and n not in zustand["verdraengt"]]
            zustand_schreiben({"geladen": [], "verdraengt": zustand["verdraengt"] + fremd})
        yield
    finally:
        _sperre_geben(sperre)


def schluss(lms=None):
    """Der Schlussbefehl (K26, BL-33), unter der Sperre: entlaedt jedes Modell, das die Werkbank geladen hat und das
    noch geladen ist, und laedt jedes ohne Leerlauf zurueck, das ihm weichen musste; danach ist die Zustandsdatei
    weg. Scheitert das Entladen, steht es auf stderr, und das Modell fehlt in der ersten Liste. Scheitert das
    Zurueckladen, steht es auf stderr. Liefert (entladen, zurueck), je eine Liste; mit vLLM (Welle S30) ist nichts
    zu entladen."""
    if HOSTER != "lmstudio":
        return [], []
    pfad = sperrdatei()
    sperre = _sperre_nehmen(pfad)
    if sperre is None:
        raise LmStudioFehler(belegt(pfad))
    try:
        lms = lms or finde_lms()
        zustand = zustand_lesen()
        geladen = geladene_modelle(lms)
        entladen_erfolgreich = []
        for schluessel in zustand["geladen"]:
            if schluessel not in geladen:
                continue
            try:
                entladen(lms, schluessel)
                entladen_erfolgreich.append(schluessel)
            except LmStudioFehler as fehler:
                sys.stderr.write(f"[lms] nicht entladen: {schluessel}: {fehler}\n")
        zurueck = []
        for schluessel in zustand["verdraengt"]:
            try:
                if schluessel not in geladene_modelle(lms):
                    laden(lms, schluessel)
                    zurueck.append(schluessel)
            except LmStudioFehler as fehler:
                sys.stderr.write(f"[lms] nicht wieder geladen: {schluessel}: {fehler}\n")
        zustand_schreiben({"geladen": [], "verdraengt": []})
        return entladen_erfolgreich, zurueck
    finally:
        _sperre_geben(sperre)
