"""Anfragen zugleich und im Voraus (Welle S96, Kit-BL-694).

WARUM
    Der Owner am 2026-12-28: „Sicherstellen, dass CPU und GPU jeweils passend ausgelastet werden“, „Vor allem CPU bei
    Langläufen bitte gründlich untersuchen.“ Gemessen: In den langen Läufen schrieb das Modell 94 % der Zeit eine
    Antwort nach der anderen, die CPU wartete; und während das Kit auf der CPU Tests fuhr, stand die Karte. Mit drei
    Anfragen zugleich schafft sie 186 statt 107 Token/s.

WIE
    plan und die Prüfrollen laufen weiter Schritt für Schritt, in derselben Folge und mit denselben Zeilen im
    Protokoll. Daneben stellt je ein Faden (eine Kette: der Test einer Stufe samt Gegenleser, ein Punkt von Harry)
    dieselben Anfragen schon vorher (Betrieb.voraus). Kommt der Lauf an eine Anfrage, die es schon gibt, nimmt er ihre
    Antwort oder wartet auf sie, sonst fragt er selbst (Betrieb.auftrag). Der Schlüssel ist der ganze Text der Anfrage
    mit Denkstufe und Denkgrenze: Hat sich etwas geändert, passt keine alte Antwort, und der Lauf fragt neu. Eine Kette
    schreibt nie eine Datei.
    - Vorrang hat der Lauf: Braucht er einen Platz und ist keiner frei, weicht die jüngste Anfrage im Voraus und kommt
      später noch einmal dran.
    - Das Fenster gilt für alle Anfragen zusammen. Wird es eng, weicht ebenso die jüngste.
    - Passt eine Anfrage nicht in das Fenster des Turbos, lädt der Betrieb das Modell mit dem großen Fenster, dann geht
      es wieder eine nach der anderen.
    - Nur auf diesem Rechner oder mit vLLM, nie über OpenRouter. WERKBANK_ZUGLEICH=1 schaltet es ab: Dann läuft alles
      wie bis Welle S95.
"""

import contextlib
import threading
import time

import bauauftrag
import ladung
import lmrest
import lmsteuerung
import meldung
from modellwahl import MODELL_GROSS, MODELL_TURBO

RAND = 1024  # Token, die im gemeinsamen Fenster frei bleiben
ANLAUF = 6000  # so viele Token Antwort muss eine Anfrage beim Start mindestens vor sich haben
NEU_PRUEFEN_S = 600  # nach so langer Ruhe nachsehen, ob das Modell noch geladen ist (lmsteuerung.LEERLAUF_S)
ENDE_S = 3  # so lange wartet das Ende auf die Fäden

_FADEN = threading.local()  # kette: die Kette, die dieser Faden fährt; der Lauf selbst hat keine
_BETRIEB = None  # der eine Betrieb dieses Prozesses


class _Vorbei(Exception):
    """Diese Kette braucht niemand mehr."""


class _Kette:
    def __init__(self, name, erste, rang):
        self.name, self.erste, self.rang, self.vorbei = name, erste, rang, False


class _Antwort:
    """Eine Anfrage und was aus ihr wurde. kette ist None, wenn der Lauf selbst fragt; vorne heißt, er wartet darauf;
    weg, sie kam nicht zustande, wer sie braucht, fragt selbst."""

    def __init__(self, kette):
        self.kette, self.vorne = kette, kette is None
        self.fertig, self.ergebnis, self.fehler = threading.Event(), None, None
        self.weg = self.verbraucht = False

    def rang(self):
        return (0, 0) if self.vorne else (1, self.kette.rang)


class Betrieb:
    """Die gemeinsame Sitzung eines Laufs mit mehreren Plätzen: verteilt sie an den Lauf und die Ketten."""

    def __init__(self, url, sitzung, plaetze):
        self.url, self.sitzung, self.plaetze = url, sitzung, plaetze
        self.takt = threading.Condition()
        self.geladen, self.laedt, self.zuletzt, self.stand = MODELL_TURBO, False, time.monotonic(), 0
        self.laufend, self.wartend = {}, []  # {Begleiter: (_Antwort, Token des Textes)}; _Antwort ohne Platz
        self.antworten, self.ketten, self.faeden = {}, {}, []
        self.zu_ende = False

    # --- Ketten ------------------------------------------------------------------------------------------------------

    def voraus(self, name, erste, funktion, rang):
        """Fährt funktion in einem eigenen Faden; ihre Anfragen gelten im Voraus. erste ist der Text ihrer ersten
        Anfrage: Läuft unter name schon eine Kette mit demselben, bleibt sie; eine mit einem anderen endet. Der kleinste
        rang kommt zuerst dran."""
        with self.takt:
            alt = self.ketten.get(name)
            if self.zu_ende or alt is not None and alt.erste == erste:
                return
            if alt is not None:
                alt.vorbei = True
                for b, (a, _) in self.laufend.items():
                    if a.kette is alt and not a.vorne:
                        b.abbrechen()
                self.takt.notify_all()
            kette = self.ketten[name] = _Kette(name, erste, rang)
        faden = threading.Thread(target=self._fahren, args=(kette, funktion), daemon=True)
        self.faeden.append(faden)
        faden.start()

    def begonnen(self, name):
        """Ob das Modell an der ersten Anfrage der Kette name gerade schreibt oder sie schon beantwortet hat."""
        with self.takt:
            kette, laufend = self.ketten.get(name), [a for a, _ in self.laufend.values()]
            return kette is not None and any(a.ergebnis is not None or a in laufend for s, a in self.antworten.items()
                                             if a.kette is kette and s[0] == kette.erste)

    def _fahren(self, kette, funktion):
        _FADEN.kette = kette
        try:
            funktion()
        except (_Vorbei, lmrest.LmRestFehler, lmsteuerung.LmStudioFehler):
            pass  # der Lauf fragt selbst und sieht den Fehler
        except Exception as fehler:
            meldung.warnung("modell", f"im Voraus: {kette.name}: {type(fehler).__name__}: {fehler}")

    def vorab(self, text):
        """Die Antwort, die es zu diesem Text im Voraus gibt, auch wenn sie erst noch fertig wird; sie bleibt für den
        Lauf da. None, wenn es keine gibt oder sie scheiterte."""
        with self.takt:
            a = next((a for s, a in self.antworten.items() if s[0] == text and not a.weg and not a.verbraucht), None)
            if a is None:
                return None
            a.vorne = True
            self.takt.notify_all()
        while not a.fertig.wait(0.5):
            if self.zu_ende:
                return None
        return a.ergebnis

    # --- Anfragen ----------------------------------------------------------------------------------------------------

    def auftrag(self, modell, text, **werte):
        """Wie lmrest.auftrag, für den Lauf und die Ketten: die Antwort im Voraus, sonst selbst gefragt."""
        kette = getattr(_FADEN, "kette", None)
        schluessel = (text, werte.get("denkstufe"), lmrest._GRENZE["denken"])
        while True:
            with self.takt:
                a = self.antworten.get(schluessel)
                eigen = a is None or a.weg or (a.verbraucht and kette is None)
                if eigen:
                    a = self.antworten[schluessel] = _Antwort(kette)
                elif kette is None:
                    a.vorne = True
                    self.takt.notify_all()
            if eigen:
                return self._fragen(a, text, werte)
            while not a.fertig.wait(0.5):
                if self.zu_ende:
                    raise _Vorbei
            if a.weg:
                continue
            if kette is None:
                a.verbraucht = True
            if a.fehler is not None:
                raise a.fehler
            return a.ergebnis

    def _fragen(self, a, text, werte):
        token = bauauftrag.schaetze(text)
        name = MODELL_TURBO if token <= bauauftrag.GRENZE[MODELL_TURBO] else MODELL_GROSS
        wieder = True
        try:
            if a.kette is not None and name != MODELL_TURBO:
                raise _Vorbei  # so groß fragt nur der Lauf selbst
            while True:
                b, stand = self._platz(a, name, token)
                rest = lmsteuerung.FENSTER[name] - token
                try:
                    a.ergebnis = lmrest.auftrag(self.url, name, text, begleiter=b,
                                                **dict(werte, max_tokens=min(werte.get("max_tokens") or rest, rest)))
                    return a.ergebnis
                except lmrest.Abgebrochen:  # ein anderer brauchte den Platz: später noch einmal
                    self._noch_gebraucht(a)
                except (lmrest.AntwortUnbrauchbar, lmrest.ServerNichtErreichbar) as fehler:
                    if not (wieder and getattr(fehler, "ergebnis", None) is None and self._abgestuerzt(name, stand)):
                        a.fehler = fehler if isinstance(fehler, lmrest.AntwortUnbrauchbar) else None
                        raise
                    wieder = False
                finally:
                    with self.takt:
                        self.laufend.pop(b, None)
                        self.zuletzt = time.monotonic()
                        self.takt.notify_all()
        finally:
            a.weg = a.ergebnis is None and a.fehler is None
            a.verbraucht = a.verbraucht or a.kette is None
            a.fertig.set()

    def _noch_gebraucht(self, a):
        if self.zu_ende or a.kette is not None and a.kette.vorbei and not a.vorne:
            raise _Vorbei

    def _abgestuerzt(self, name, stand):
        """Ob das Modell seit dem Stand stand weg ist, weil die Karte voll war; dann lädt _platz es neu."""
        with self.takt:
            if self.stand != stand:  # eine andere Anfrage hat es schon gemerkt
                return True
            if not self.sitzung.abgestuerzt(name):
                return False
            self.stand, self.geladen = self.stand + 1, None
            return True

    # --- Plätze ------------------------------------------------------------------------------------------------------

    def _platz(self, a, name, token):
        """Wartet auf einen Platz für a und lädt dafür, was fehlt; liefert (Begleiter, Stand des Modells)."""
        with self.takt:
            self.wartend.append(a)
            try:
                while True:
                    self._noch_gebraucht(a)
                    if not self.laedt and a is min(self.wartend, key=_Antwort.rang) and self._frei(a, name, token):
                        if self.geladen != name or (not self.laufend
                                                    and time.monotonic() - self.zuletzt > NEU_PRUEFEN_S):
                            self._laden(name)
                            continue
                        b = lmrest.Begleiter("" if a.kette is None else f"im Voraus: {a.kette.name}")
                        b.bei_stueck = lambda: self._eng(b)
                        self.laufend[b] = (a, token)
                        return b, self.stand
                    self.takt.wait(0.5)
            finally:
                self.wartend.remove(a)

    def _frei(self, a, name, token):
        """Ob a jetzt laufen kann; braucht es der Lauf und geht es nicht, macht eine Anfrage im Voraus Platz."""
        if self.geladen != name:
            if self.laufend and a.vorne:
                self._weichen(alle=True)
            return not self.laufend
        voll = len(self.laufend) >= self.plaetze or self.laufend and (
            self._belegt() + token + ANLAUF * (len(self.laufend) + 1) > lmsteuerung.FENSTER[name] - RAND)
        if voll and a.vorne:
            self._weichen()
        return not voll

    def _belegt(self):
        return sum(token + b.stuecke for b, (_, token) in self.laufend.items())

    def _weichen(self, alle=False):
        """Bricht die jüngste Anfrage im Voraus ab, auf die der Lauf nicht wartet, oder alle solchen."""
        if any(b.abgebrochen for b in self.laufend) and not alle:
            return  # eine geht schon
        junge = sorted((b for b, (a, _) in self.laufend.items() if not a.vorne and not b.abgebrochen),
                       key=lambda b: b.stuecke)
        for b in junge if alle else junge[:1]:
            b.abbrechen()

    def _eng(self, b):
        if b.stuecke % 32 == 0:
            with self.takt:
                if len(self.laufend) > 1 and self.geladen and (
                        self._belegt() > lmsteuerung.FENSTER[self.geladen] - RAND):
                    self._weichen()

    def _laden(self, name):
        """Lädt name (unter takt gerufen, solange keine Anfrage läuft); andere dürfen inzwischen warten."""
        self.laedt = True
        self.takt.release()
        try:
            self.sitzung.modell(name)
            plaetze = self.sitzung.plaetze(name)
        finally:
            self.takt.acquire()
            self.laedt = False
            self.takt.notify_all()
        self.geladen, self.plaetze, self.zuletzt, self.stand = name, plaetze, time.monotonic(), self.stand + 1

    def beenden(self):
        """Bricht alles ab, was noch im Voraus läuft."""
        with self.takt:
            self.zu_ende = True
            for b in self.laufend:
                b.abbrechen()
            self.takt.notify_all()
        ende = time.monotonic() + ENDE_S
        for faden in self.faeden:
            faden.join(max(0.0, ende - time.monotonic()))


class _Teil:
    """Die Sitzung eines Schritts, solange ein Betrieb läuft: Sperre und Modell hält der Betrieb."""

    def __init__(self, sitzung):
        self.echt = sitzung

    def __enter__(self):
        return self

    def __exit__(self, art, wert, spur):
        if art is not None and issubclass(art, KeyboardInterrupt):
            self.echt.abbruch()
        return False

    def modell(self, schluessel):
        return 0.0  # geladen wird je Anfrage

    def abbruch(self):
        self.echt.abbruch()


def laeuft():
    """Der Betrieb dieses Prozesses; None ohne einen."""
    return _BETRIEB


def teil():
    """Die Sitzung für einen Schritt im laufenden Betrieb; None ohne einen."""
    return _Teil(_BETRIEB.sitzung) if _BETRIEB is not None else None


@contextlib.contextmanager
def betrieb(url):
    """Hält für einen ganzen Lauf eine Sitzung mit mehreren Plätzen und liefert den Betrieb. Geht nur eine Anfrage nach
    der anderen (WERKBANK_ZUGLEICH=1, OpenRouter, eine volle Karte) oder fehlt LM Studio, liefert es None, und der Lauf
    arbeitet wie bis Welle S95, mit denselben Meldungen."""
    global _BETRIEB
    import openrouter  # spät: openrouter fragt über dieses Modul
    if _BETRIEB is not None or ladung.plaetze_soll() < 2 or openrouter.an():
        yield None
        return
    with contextlib.ExitStack() as stapel:
        try:
            sitzung = stapel.enter_context(lmsteuerung.Sitzung(url=url))
            sitzung.modell(MODELL_TURBO)
            plaetze = sitzung.plaetze(MODELL_TURBO)
        except lmsteuerung.LmStudioFehler:
            plaetze = 0
        if plaetze < 2:
            stapel.close()
            yield None
            return
        b = _BETRIEB = Betrieb(url, sitzung, plaetze)
        try:
            yield b
        finally:
            _BETRIEB = None
            b.beenden()
