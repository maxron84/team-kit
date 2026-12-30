"""Die Brücke von pytest zu PowerShell (vom T.E.A.M.-Kit, Kit-BL-387, Welle S110). Nicht von Hand ändern: Ein Update des
Kits legt sie neu ab.

Die Tests des Projekts bleiben pytest; sie rufen eine Funktion einer Datei in PowerShell auf, bedienen ein Menü mit
vorgegebenen Antworten oder starten das ganze Programm:

    from pwshbruecke import PwshFehler, bediene, liste, rufe, starte

    def test_eine_zahl_aus_text():
        assert rufe("src/logik/zahlen.ps1", "ConvertTo-Zahl", "3.5") == 3.5
        assert rufe("src/logik/zahlen.ps1", "ConvertTo-Zahl", Text="-2") == -2

    def test_kein_text():
        with pytest.raises(PwshFehler, match="FormatException: keine Zahl: zwölf"):
            rufe("src/logik/zahlen.ps1", "ConvertTo-Zahl", "zwölf")

    def test_die_variablen():
        assert liste("src/logik/ausdruck.ps1", "Get-Buchstabe", "A UND NICHT A") == ["A"]

    def test_das_menue():
        lauf = bediene("src/oberflaeche/menue.ps1", "Start-Menue", eingabe=["1", "ende"])
        assert "Bis bald!" in lauf.ausgabe

    def test_das_programm():
        lauf = starte("src/rechner.ps1", "addiere", "2", "3")
        assert (lauf.code, lauf.ausgabe, lauf.fehler) == (0, "5\\n", "")

rufe(datei, funktion, *werte, **schalter): werte sind die Argumente der Reihe nach, schalter die mit Namen (Text="-2"
ist -Text '-2', Kurz=True ist -Kurz). Argumente und Ergebnis gehen als JSON hin und her: Zahlen, Texte, True/False, None,
Listen und dicts (in PowerShell Hashtables); objekt(Name="Ada") ist ein [pscustomobject], date(1985, 12, 5) und
datetime(…) aus dem Modul datetime ein [datetime], auch in einem Objekt oder einer Liste. Zurück kommt, was ein Aufrufer
in PowerShell bekäme: nichts ist None, ein Wert ist der Wert, mehrere sind eine Liste. Ein [pscustomobject], eine
Hashtable und ein Objekt einer Klasse kommen als dict, ein enum als sein Name, ein Datum als Text ("2026-12-29T10:00:00").

liste(…) ist rufe für eine Funktion, die eine Liste liefert, immer als Liste: PowerShell gibt eine Liste mit einem
Eintrag sonst als Einzelwert zurück und eine leere als nichts.

Wirft die Funktion, kommt PwshFehler mit klasse (etwa "FormatException"; bei throw 'Text' "RuntimeException") und meldung;
auch ein Fehler, nach dem PowerShell sonst einfach weitermacht, zählt so. Jeder Aufruf beginnt mit leerem Gedächtnis:
Nichts bleibt von einem Aufruf zum nächsten. Er läuft im Ordner, in dem der Test gerade steht (monkeypatch.chdir), mit
seinen Umgebungsvariablen (monkeypatch.setenv) und mit deutschen Zahlen und Daten wie auf einem deutschen Windows.

bediene(datei, funktion, *werte, eingabe=[…], **schalter) ruft eine Funktion, die mit dem Menschen redet: Jedes Read-Host
bekommt die nächste Antwort aus eingabe. Lauf hat wert (die Rückgabe), ausgabe (alles, was im Fenster stünde, samt den
Fragen), rot (was davon rot dasteht, Write-Host … -ForegroundColor Red; jede andere Farbe: lauf.farbe("Green")) und offen
(Antworten, nach denen niemand fragte). In ausgabe stehen keine Steuerzeichen für Farben. Fragt der Code öfter, kommt
PwshFehler, auch wenn er ihn fängt. Start-Sleep wartet hier nicht, und Clear-Host löscht nichts.

rohr=[…] gibt rufe, liste und bediene Werte durch das Rohr: rufe(datei, "Measure-Wort", rohr=["a b", "a"]) ist
'a b', 'a' | Measure-Wort.

starte(datei, *werte, eingabe="1\\nende\\n") startet das Programm als eigenen Prozess, wie der Mensch in seinem Terminal:
Prozess hat code (der Exit-Code), ausgabe und fehler (die beiden Ausgaben, jede Zeile mit \\n am Ende). Die Frage eines
Read-Host schreibt PowerShell dabei nicht in die Ausgabe, nur die Antwort: Wer Fragen prüft, nimmt bediene. Das Programm
starten dauert eine halbe Sekunde, ein rufe Millisekunden.

Was die Brücke nicht übertragen kann (etwa ein set oder bytes), ist BrueckenFehler: Das liegt am Aufruf des Tests, nicht
am Code. Bricht pwsh selbst ab oder läuft der Code länger als FRIST_S Sekunden, kommt RuntimeError mit „die Brücke zu
PowerShell scheiterte“ und dem Grund; für die Werkbank ist das ein Fehler des Codes, wie PwshFehler.
"""
import atexit
import datetime
import json
import math
import os
import secrets
import shutil
import socket
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
BRUECKE = Path(__file__).resolve().with_name("pwshbruecke.ps1")
FRIST_S = 60
_OHNE_FENSTER = getattr(subprocess, "CREATE_NO_WINDOW", 0)
_STILL = {"NO_COLOR": "1", "POWERSHELL_TELEMETRY_OPTOUT": "1", "POWERSHELL_UPDATECHECK": "Off"}


class BrueckenFehler(ValueError):
    """Die Brücke kann den Aufruf nicht übertragen: ein Argument, das sie nicht trägt, oder eine Datei, die es nicht
    gibt; das liegt am Test, nicht am Code."""


class PwshFehler(Exception):
    """Der Code in PowerShell warf oder meldete einen Fehler: klasse (etwa "FormatException"), meldung, datei und zeile
    der Stelle und stellen, die Zeilen im Projekt auf dem Weg dorthin, die innerste zuerst."""

    def __init__(self, klasse, meldung, datei="", zeile=0, stellen=()):
        self.klasse, self.meldung, self.datei, self.zeile = klasse, meldung, datei, zeile
        self.stellen = list(stellen)
        stelle = f" ({Path(datei).name}:{zeile})" if datei else ""
        super().__init__(f"{klasse}: {meldung}{stelle}")


@dataclass
class Lauf:
    """Was bediene liefert: wert (die Rückgabe der Funktion), ausgabe (was im Fenster stünde, samt den Fragen), offen
    (die Antworten aus eingabe, nach denen niemand fragte), farben (je Write-Host mit einer Farbe sie und der Text) und
    teile (ausgabe zerlegt: was vor der ersten Antwort dasteht, dann je Antwort, was mit ihr dazukam)."""
    wert: object = None
    ausgabe: str = ""
    offen: list = field(default_factory=list)
    farben: list = field(default_factory=list)
    teile: list = field(default_factory=list)

    def farbe(self, name):
        """Alles, was in dieser Farbe dasteht ("Red", "Green" …), in seiner Folge; leer, wenn nichts."""
        return "".join(text for farbe, text in self.farben if farbe.lower() == str(name).lower())

    @property
    def rot(self):
        """Alles, was rot dasteht: farbe("Red")."""
        return self.farbe("Red")


@dataclass
class _Ablauf(Lauf):
    """Was _spiele liefert: ein Lauf, dazu ende: fragt (das Programm wartet auf die nächste Antwort), beendet oder die
    Meldung, mit der es abbrach; und code, der Exit-Code, wenn es sich beendete."""
    ende: str = ""
    code: int = 0


@dataclass
class Prozess:
    """Was starte liefert: code (der Exit-Code), ausgabe und fehler (Standardausgabe und Fehlerausgabe)."""
    code: int
    ausgabe: str
    fehler: str


def objekt(**felder):
    """Ein [pscustomobject] mit diesen Feldern als Argument, etwa objekt(Name="Ada", Alter=36)."""
    return {"$objekt": felder}


def _pwsh():
    pwsh = shutil.which("pwsh")
    if not pwsh:
        raise RuntimeError("die Brücke zu PowerShell scheiterte: pwsh ist nicht im PATH (PowerShell 7)")
    return pwsh


def _text(wert):
    """Ein Text für JSON. Sieht er aus wie Tag und Uhrzeit, geht er in zwei Stücken hinüber: ConvertFrom-Json machte
    sonst ein Datum daraus, und beim Code käme „12/29/2026 10:00:00“ an."""
    return {"$text": [wert[:10], wert[10:]]} if wert[10:11] == "T" or wert.startswith("/Date(") else wert


def _nach_json(wert, pfad="Argument"):
    """Ein Argument für JSON: NaN, INF und ein Datum in eigener Form; was JSON nicht trägt, ist BrueckenFehler."""
    if isinstance(wert, float) and (math.isnan(wert) or math.isinf(wert)):
        return {"$zahl": "NaN" if math.isnan(wert) else ("INF" if wert > 0 else "-INF")}
    if isinstance(wert, str):
        return _text(wert)
    if wert is None or isinstance(wert, (bool, int, float)):
        return wert
    if isinstance(wert, datetime.date):  # auch ein datetime
        if getattr(wert, "tzinfo", None):
            raise BrueckenFehler(f"{pfad}: ein Datum mit Zeitzone geht nicht über die Brücke; nimm eins ohne")
        return {"$datum": wert.isoformat()}
    if isinstance(wert, (list, tuple)):
        return [_nach_json(w, f"{pfad}[{i}]") for i, w in enumerate(wert)]
    if isinstance(wert, dict):
        if not all(isinstance(k, (str, int)) for k in wert):
            raise BrueckenFehler(f"{pfad}: ein Schlüssel, der kein Text und keine Zahl ist, geht nicht über die Brücke")
        return {str(k): _nach_json(w, f"{pfad}[{k!r}]") for k, w in wert.items()}
    raise BrueckenFehler(f"{pfad}: {type(wert).__name__} geht nicht über die Brücke zu PowerShell (nur Zahlen, Texte, "
                         "True/False, None, date, datetime, Listen, dicts und objekt(…))")


def _aus_json(wert):
    if isinstance(wert, dict):
        if set(wert) == {"$zahl"}:
            return {"NaN": math.nan, "INF": math.inf, "-INF": -math.inf}[wert["$zahl"]]
        if set(wert) == {"$ganz"}:  # [bigint]
            return int(wert["$ganz"])
        return {k: _aus_json(w) for k, w in wert.items()}
    if isinstance(wert, list):
        return [_aus_json(w) for w in wert]
    return wert


# --- Ein pwsh für den ganzen Testlauf ---------------------------------------------------------------------------------

class _Dienst:
    """Ein Prozess von pwsh, der auf Aufträge wartet (pwshbruecke.ps1). Er meldet sich über eine Verbindung auf diesem
    Rechner, mit einem Wort, das nur er kennt, und endet mit ihr: auch, wenn der Testlauf abgeschossen wird."""

    def __init__(self):
        wort = secrets.token_hex(16)
        with socket.socket() as horcher:
            horcher.bind(("127.0.0.1", 0))
            horcher.listen(1)
            horcher.settimeout(FRIST_S)
            self.prozess = subprocess.Popen(
                [_pwsh(), "-NoLogo", "-NoProfile", "-NonInteractive", "-File", str(BRUECKE),
                 str(horcher.getsockname()[1])], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL, env={**os.environ, **_STILL}, creationflags=_OHNE_FENSTER)
            try:
                self.prozess.stdin.write(wort.encode() + b"\n")
                self.prozess.stdin.close()
                self.leitung, _ = horcher.accept()
            except OSError as e:
                self.ende()
                raise RuntimeError(f"die Brücke zu PowerShell scheiterte: pwsh meldete sich nicht ({e})") from None
        self.leitung.settimeout(FRIST_S + 10)  # starte wartet in der Brücke FRIST_S auf das Programm
        self.leser = self.leitung.makefile("rb")
        if self.leser.readline().strip() != wort.encode():
            self.ende()
            raise RuntimeError("die Brücke zu PowerShell scheiterte: Es meldete sich ein fremdes Programm")

    def frage(self, auftrag, frist=None):
        """Schickt einen Auftrag und liefert die Antwort als dict; bei einem Abbruch oder nach der Frist (Vorgabe
        FRIST_S) RuntimeError."""
        self.leitung.settimeout(frist or FRIST_S + 10)  # starte wartet in der Brücke FRIST_S auf das Programm
        try:
            self.leitung.sendall(json.dumps(auftrag).encode() + b"\n")
            zeile = self.leser.readline()
        except TimeoutError:
            self.ende()
            raise RuntimeError("die Brücke zu PowerShell scheiterte: der Code lief länger als "
                               f"{frist or FRIST_S:.0f} s") from None
        except OSError as e:
            self.ende()
            raise RuntimeError(f"die Brücke zu PowerShell scheiterte: {e}") from None
        if not zeile.strip():
            self.ende()
            raise RuntimeError(f"die Brücke zu PowerShell scheiterte: pwsh endete mitten im Aufruf "
                               f"(Code {self.prozess.returncode})")
        return json.loads(zeile)

    def ende(self):
        for teil in ("leser", "leitung"):
            if hasattr(self, teil):
                getattr(self, teil).close()
        try:
            self.prozess.wait(timeout=0.5 if hasattr(self, "leser") else 0)
        except subprocess.TimeoutExpired:
            self.prozess.kill()
            self.prozess.wait(timeout=10)
        if self in _DIENST:
            _DIENST.remove(self)


_DIENST = []


def _ende():
    for dienst in list(_DIENST):
        dienst.ende()


def _frage(auftrag, frist=None):
    if not _DIENST:
        _DIENST.append(_Dienst())
        atexit.unregister(_ende)
        atexit.register(_ende)
    return _DIENST[0].frage(auftrag, frist)


def _aufruf(datei, funktion, werte, schalter, rohr, eingabe):
    pfad = (WURZEL / datei).resolve()
    if not pfad.is_file():
        raise BrueckenFehler(f"{datei}: die Datei gibt es nicht")
    if isinstance(eingabe, str):
        eingabe = eingabe.splitlines()
    antwort = _frage({
        "datei": str(pfad), "wurzel": str(WURZEL), "funktion": funktion, "werte": _nach_json(list(werte)),
        "schalter": {n: _nach_json(w, n) for n, w in schalter.items()},
        "rohr": None if rohr is None else _nach_json(list(rohr), "rohr"), "eingabe": [_text(str(e)) for e in eingabe],
        "ordner": os.getcwd(), "umgebung": {n: _text(w) for n, w in os.environ.items()}})
    if antwort.get("bruecke"):
        raise BrueckenFehler(antwort["bruecke"])
    if antwort.get("fehler"):
        f = antwort["fehler"]
        raise PwshFehler(f["klasse"], f["meldung"], f.get("datei", ""), f.get("zeile", 0), f.get("stellen", ()))
    return antwort


def _wert(antwort):
    werte = _aus_json(antwort["wert"])
    return None if not werte else werte[0] if len(werte) == 1 else werte


def rufe(datei, funktion, *werte, rohr=None, **schalter):
    """Ruft funktion aus datei (relativ zur Wurzel des Projekts); ihr Ergebnis oder PwshFehler."""
    return _wert(_aufruf(datei, funktion, werte, schalter, rohr, ()))


def liste(datei, funktion, *werte, rohr=None, **schalter):
    """Wie rufe, das Ergebnis immer als Liste: leer, wenn nichts kommt, mit einem Eintrag, wenn ein Wert kommt."""
    werte_ = _aus_json(_aufruf(datei, funktion, werte, schalter, rohr, ())["wert"])
    # return , $liste gibt die Liste als einen Wert zurück
    return werte_[0] if len(werte_) == 1 and isinstance(werte_[0], list) else werte_


def bediene(datei, funktion, *werte, eingabe=(), rohr=None, **schalter):
    """Ruft eine Funktion, die mit dem Menschen redet; jedes Read-Host bekommt die nächste Antwort aus eingabe. Lauf."""
    antwort = _aufruf(datei, funktion, werte, schalter, rohr, eingabe)
    return Lauf(_wert(antwort), antwort["ausgabe"], antwort["offen"], antwort["farben"], antwort["teile"])


def _spiele(datei, eingabe=(), werte=(), schalter=None, ordner=None, umgebung=None, frist=None):
    """Lässt ein ganzes Programm ablaufen, wie der Mensch es startet, und tippt eingabe der Reihe nach ein; anders als bei
    starte stehen auch die Fragen in der Ausgabe, und nach der letzten Antwort oder nach frist Sekunden ist Schluss.
    _Ablauf. Nicht für Tests: So spielt die Werkbank die Schritte einer Handabnahme durch (handprobe.py, Welle S117,
    Kit-BL-752)."""
    antwort = _frage({
        "datei": str((WURZEL / datei).resolve()), "wurzel": str(WURZEL), "funktion": "", "werte": _nach_json(list(werte)),
        "schalter": {n: _nach_json(w, n) for n, w in (schalter or {}).items()}, "rohr": None,
        "eingabe": [_text(str(e)) for e in eingabe], "ordner": str(ordner or os.getcwd()),
        "umgebung": {n: _text(w) for n, w in (umgebung or os.environ).items()}}, frist)
    if antwort.get("bruecke"):
        raise BrueckenFehler(antwort["bruecke"])
    fehler = antwort.get("fehler") or {}
    ende = ("beendet" if not fehler else "fragt" if fehler["meldung"].startswith("Der Code fragt noch einmal") else
            f"{fehler['klasse']}: {fehler['meldung']}")
    return _Ablauf(None, antwort["ausgabe"], antwort["offen"], antwort["farben"], antwort["teile"], ende, antwort["code"])


def starte(datei, *werte, eingabe=""):
    """Startet das Programm als eigenen Prozess mit diesen Argumenten; eingabe tippt jemand der Reihe nach (Text mit
    Zeilenenden oder eine Liste von Antworten). Prozess."""
    pfad = (WURZEL / datei).resolve()
    if not pfad.is_file():
        raise BrueckenFehler(f"{datei}: die Datei gibt es nicht")
    if not all(isinstance(w, (str, int, float)) and not isinstance(w, bool) for w in werte):
        raise BrueckenFehler("starte nimmt nur Texte und Zahlen, wie die Kommandozeile")
    antwort = _frage({
        "pwsh": _pwsh(), "datei": str(pfad), "werte": [_text(str(w)) for w in werte], "ordner": os.getcwd(),
        "eingabe": _text(eingabe if isinstance(eingabe, str) else "".join(f"{e}\n" for e in eingabe)),
        "umgebung": {n: _text(w) for n, w in os.environ.items()}, "frist": FRIST_S})
    if antwort.get("bruecke"):
        raise BrueckenFehler(antwort["bruecke"])
    if antwort.get("frist"):
        raise RuntimeError(f"die Brücke zu PowerShell scheiterte: {datei} lief länger als {FRIST_S} s; fragt es noch "
                           "etwas, wofür eingabe keine Antwort hat?")
    aus, fehler = (antwort[t].replace("\r\n", "\n") for t in ("ausgabe", "fehlerausgabe"))
    return Prozess(antwort["code"], aus, fehler)
