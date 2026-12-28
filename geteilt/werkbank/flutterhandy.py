"""Nachsehen, was auf dem Handy los ist (Skizze H, Welle S94, Kit-BL-682).

DER ANLASS
    Am 2026-12-28 lief zum ersten Mal die App eines Feldes auf einem virtuellen Handy. Der Berater sah davon nichts: Der
    Mensch musste ihm beschreiben, was dort steht, und einen Fehler zeigte nur das Terminal, aus dem die App gestartet
    war. Google hat dafür `android init`: Es legt eine lange Anleitung in jedes KI-Programm der Maschine, auch in
    solche, mit denen das local kit nichts zu tun hat, und lässt das Modell selbst Pakete laden. Das Kit nimmt davon
    nur, was hier hilft: hinsehen.

WAS ES TUT
    `python3 team/werkbank/werkbank.py handy` im Ordner des Projekts, ohne Modell, in ein paar Sekunden. Es sieht nur
    hin: Es startet nichts, tippt nichts an und ändert auf dem Handy nichts.

    1. Das Handy: das, auf dem die App ist, das echte vor dem virtuellen.
    2. Der Bildschirm als Text, von oben nach unten: Felder und was darin steht, Knöpfe, Kästchen an oder aus. Nur die
       App selbst: Liegt ein anderes Fenster vorn, liest es den Bildschirm gar nicht erst. Ein Kennwort bleibt
       verborgen.
    3. Ein Bild davon in notizen/handy.png, für das, was kein Text ist, etwa Farben. git sieht den Ordner nicht.
    4. Die Fehler, die die App gemeldet hat, seit ihrem letzten Start und in dem davor: je die Meldung, das Stück der
       Seite und die Stellen in src/. Sie stehen im Protokoll des Handys, bis es ausgeht, auch nach einem Absturz.
    5. Ob der Code neuer ist als die App auf dem Handy: Dann zeigt sie vielleicht noch den alten Stand.

    Exit 0 nachgesehen · 1 es läuft kein Handy, oder die App ist nicht darauf · 2 Aufruf falsch oder kein Projekt in
    Flutter.
"""
import os
import re
import subprocess
import time
from pathlib import Path
from xml.etree import ElementTree

import flutterapp
import strom

EXIT_OK, EXIT_NICHT_DA = 0, 1
BILD = "handy.png"
FRIST_S = 12  # je Frage an das Handy; Cline beendet den ganzen Befehl nach 30 s
STUECKE, FEHLER, FEHLER_DAVOR, STELLEN = 60, 5, 3, 3  # so viele davon stehen höchstens da
ZEICHEN = 200  # so viel von einem Text der App; eine lange Notiz läse sonst niemand zu Ende
ARTEN = {"EditText": "Feld", "Button": "Knopf", "CheckBox": "Kästchen", "RadioButton": "Auswahl", "Switch": "Schalter",
         "SeekBar": "Regler", "ImageView": "Bild"}
AUCH_OHNE_NAMEN = ("Feld", "Knopf", "Kästchen", "Auswahl", "Schalter", "Regler")
# Eine Zeile aus dem Protokoll des Handys (logcat -v threadtime -v uid): Uhrzeit, Besitzer, Prozess, Stufe, Marke, Text
ZEILE = re.compile(r"\S+ (\d\d:\d\d:\d\d)\.\d+ +(\S+) +(\d+) +\d+ ([VDIWEF]) (\S+) *: ?(.*)")
# Womit ein Fehler je Marke anfängt; HART: damit ist die App ganz abgestürzt
ANFANG = {"flutter": re.compile(r"══╡ |\[ERROR:flutter/\S+\] |Another exception was thrown: "),
          "AndroidRuntime": re.compile("FATAL EXCEPTION"), "libc": re.compile("Fatal signal ")}
HART = ("AndroidRuntime", "libc")
EINE_ZEILE = re.compile("Another exception was thrown: |Fatal signal ")

KEIN_HANDY = """\
Es läuft kein virtuelles Handy, und am Kabel hängt keins. Der Mensch startet das virtuelle in seinem Terminal mit:
    {android}
Was die App im Browser zeigt, sieht nur er."""
NICHT_BEREIT = """\
Das Handy startet noch, oder es fragt gerade, ob dieser Computer darf (dort auf „Zulassen“ tippen). Danach denselben
Befehl noch einmal."""
APP_FEHLT = """\
Die App ist nicht auf dem Handy. Der Mensch bringt sie dorthin, in seinem Terminal, mit:
    {app}"""
VERALTET = """\
Achtung: Der Code hat sich geändert, seit die App auf das Handy kam. Ist sie nicht aus dem Terminal gestartet und dort
mit r neu geladen, zeigt sie noch den alten Stand. Den neuen bringt der Mensch dorthin mit:
    {app}"""


def app_kennung(wurzel):
    """Wie die App auf dem Handy heißt, etwa de.beispiel.meinprojekt; leer, wenn android/ es nicht sagt."""
    for name in ("build.gradle.kts", "build.gradle"):
        pfad = Path(wurzel) / "android" / "app" / name
        text = pfad.read_text(encoding="utf-8", errors="replace") if pfad.is_file() else ""
        m = re.search(r"""(?m)^\s*applicationId\s*=?\s*["']([\w.]+)["']""", text)
        if m:
            return m.group(1)
    return ""


class Handy:
    """Ein Handy, das läuft; jede Frage nur zum Lesen."""

    def __init__(self, adb, geraet):
        self.befehl, self.geraet = [str(adb), "-s", geraet], geraet

    def frage(self, *worte):
        return flutterapp._fahren([*self.befehl, *worte], FRIST_S)

    def besitzer(self, kennung):
        """Unter welcher Nummer die App dort läuft; leer, wenn sie nicht darauf ist."""
        text = self.frage("shell", "pm", "list", "packages", "-U", kennung)
        m = re.search(rf"(?m)^package:{re.escape(kennung)} uid:(\d+)", text)
        return m.group(1) if m else ""

    def seit(self, kennung):
        """Wann die App auf das Handy kam, in Sekunden seit 1970; None, wenn es das nicht sagt."""
        ort = re.search(r"package:(\S+)", self.frage("shell", "pm", "path", kennung))
        text = self.frage("shell", "stat", "-c", "%Y", ort.group(1)).strip() if ort else ""
        return int(text) if text.isdigit() else None

    def vorn(self, kennung):
        """Ob gerade ein Fenster der App vorn liegt: keine andere App, keine heruntergezogene Leiste, keine Sperre."""
        return bool(re.search(rf"mCurrentFocus=Window\{{\S+ \S+ {re.escape(kennung)}/",
                              self.frage("shell", "dumpsys", "window")))

    def seite(self, kennung):
        """Die Stücke der App auf dem Bildschirm; None, wenn etwas anderes vorn liegt; "" (nichts zu lesen), wenn sich
        der Bildschirm dauernd bewegt."""
        text = self.frage("exec-out", "uiautomator", "dump", "/dev/tty")
        m = re.search(r"<hierarchy.*</hierarchy>", text, re.S)
        try:
            knoten = list(ElementTree.fromstring(m.group(0)).iter("node")) if m else []
        except ElementTree.ParseError:
            knoten = []
        if not knoten:
            return ""
        if knoten[0].get("package") != kennung:
            return None
        return [s for s in map(_stueck, (k for k in knoten if k.get("package") == kennung)) if s]

    def bild(self, ziel):
        """Legt das Bild des Bildschirms ab; ob es ging."""
        try:
            lauf = subprocess.run([*self.befehl, "exec-out", "screencap", "-p"], stdin=subprocess.DEVNULL,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=FRIST_S, check=False)
            if not lauf.stdout.startswith(b"\x89PNG"):
                return False
            ziel.parent.mkdir(parents=True, exist_ok=True)
            ziel.write_bytes(lauf.stdout)
        except (OSError, subprocess.TimeoutExpired):
            return False
        return True


def _stueck(knoten):
    """Ein Stück der Seite, wie der Mensch es sieht, etwa „Knopf „Eintragen“, gesperrt“; leer, wenn es nichts zeigt."""
    def eine_zeile(roh):
        zeile = " / ".join(z.strip() for z in (roh or "").splitlines() if z.strip())
        return zeile if len(zeile) <= ZEICHEN else zeile[:ZEICHEN].rstrip() + " …"
    art = ARTEN.get(knoten.get("class", "").rpartition(".")[2], "")
    name, text = eine_zeile(knoten.get("content-desc")), eine_zeile(knoten.get("text"))
    zustand = []
    if art == "Feld":
        name = eine_zeile(knoten.get("hint")) or name
        zustand.append("leer" if not text else "ausgefüllt, der Inhalt ist verborgen"
                       if knoten.get("password") == "true" else f"darin „{text}“")
    else:
        name = name or text
    if not name and art not in AUCH_OHNE_NAMEN:
        return ""
    if knoten.get("checkable") == "true":
        zustand.append("an" if knoten.get("checked") == "true" else "aus")
    if knoten.get("selected") == "true":
        zustand.append("ausgewählt")
    if knoten.get("enabled") == "false":
        zustand.append("gesperrt")
    art = art or ("Knopf" if knoten.get("clickable") == "true" else "Text")
    return f"{art:<9} " + ", ".join(([f"„{name}“"] if name else [] if zustand else ["ohne Namen"]) + zustand)


def fehler(log, besitzer, lesbar):
    """Je Lauf der App, der letzte zuletzt, ihre Fehler: [[(Uhrzeit, wie oft, [Zeilen]), …], …]. lesbar: macht aus einer
    Zeile die mit den Pfaden, wie sie im Projekt heißen."""
    laeufe, offen = {}, {}
    for m in filter(None, map(ZEILE.match, log.splitlines())):
        zeit, wer, lauf, stufe, marke, text = m.groups()
        if wer != besitzer:
            continue
        bloecke = laeufe.setdefault(lauf, [])
        anfang, wo = ANFANG.get(marke), (lauf, marke, stufe)
        if anfang and anfang.match(text):
            offen[wo] = [lesbar(text)]
            bloecke.append((zeit, marke in HART, offen[wo]))
        elif text.startswith("════"):
            offen.pop(wo, None)
        elif wo in offen:
            offen[wo].append(lesbar(text))
        if EINE_ZEILE.match(text):
            offen.pop(wo, None)
    return [_gezaehlt((zeit, _kern(zeilen, hart)) for zeit, hart, zeilen in bloecke) for bloecke in laeufe.values()]


def _kern(zeilen, hart):
    """Was von einem Fehler zählt: die Meldung, das Stück der Seite, das ihn auslöst, die Stellen im Code der App."""
    meldung, seite, stellen = [], [], []
    for z in zeilen[1:] if zeilen[0].startswith("══╡") else zeilen:
        if not z.strip() or re.match(r"#\d+ |\s+at ", z):
            break
        if not re.match(r"Process: |FATAL EXCEPTION", z):
            meldung.append(re.sub(r"^\[ERROR:\S+\] |^Another exception was thrown: ", "", z).strip())
    for z in zeilen:
        ort = re.match(r"\s*([\w<>]+):(src/\S+\.dart:\d+)", z)
        if ort and not seite:
            seite.append(f"Stück der Seite: {ort.group(1)} ({ort.group(2)})")
        if re.match(r"#\d+ .*\(src/", z):
            stellen.append(re.sub(r"^#\d+ +", "Stelle: ", z).strip())
        if z.startswith("Caused by: "):
            meldung.append(z.strip())
    return (["Die App ist ganz abgestürzt:"] if hart else []) + meldung[:8] + seite + stellen[:STELLEN]


def _gezaehlt(bloecke):
    """Fehler, die sich wiederholen, einmal mit ihrer Zahl: Flutter schreibt nur den ersten ganz hin, jeden weiteren als
    einen Satz, und ein Fehler beim Zeichnen kommt mit jedem Bild wieder."""
    raus = []
    for zeit, zeilen in bloecke:
        gleich = next((f for f in raus if zeilen and set(zeilen) <= set(f[2])), None)
        if gleich:
            gleich[1] += 1
        elif zeilen:
            raus.append([zeit, 1, zeilen])
    return raus


def _fehler_zeigen(liste, hoechstens):
    for zeit, zahl, zeilen in liste[:hoechstens]:
        oft = f" ({zahl}-mal)" if zahl > 1 else ""
        flutterapp._sag(f"  {zeit}  {zeilen[0]}{oft}")
        for z in zeilen[1:]:
            flutterapp._sag(f"            {z}")
    if len(liste) > hoechstens:
        flutterapp._sag(f"  … und {len(liste) - hoechstens} weitere; meist folgen sie aus dem ersten.")


def _seite_zeigen(dran, kennung, wurzel, abgestuerzt):
    """Was auf dem Bildschirm steht, als Text und als Bild."""
    ziel = strom.notizen(wurzel) / BILD
    ziel.unlink(missing_ok=True)  # ein Bild vom letzten Mal zeigte einen alten Stand
    wo = "dem virtuellen Handy" if dran.geraet.startswith("emulator-") else "dem Handy am Kabel"
    seite = dran.seite(kennung) if dran.vorn(kennung) else None
    if seite == []:  # Android beschreibt den Bildschirm erst, seit es gefragt wird; gleich noch einmal
        time.sleep(1)
        seite = dran.seite(kennung)
    if seite is None:
        flutterapp._sag(f"Die App ist auf {wo}, liegt dort aber gerade nicht vorn. Was sonst zu sehen ist, liest das "
                        "Kit nicht." + ("" if abgestuerzt else "\nIst sie wieder offen, denselben Befehl noch einmal."))
        return
    if seite:
        flutterapp._sag(f"Das zeigt die App auf {wo}, von oben nach unten:")
        for stueck in seite[:STUECKE]:
            flutterapp._sag(f"  {stueck}")
        if len(seite) > STUECKE:
            flutterapp._sag(f"  … und {len(seite) - STUECKE} weitere")
    elif seite == "":
        flutterapp._sag(f"Auf {wo} bewegt sich dauernd etwas, darum kann Android den Bildschirm nicht als Text lesen.")
    else:
        flutterapp._sag(f"Die App ist offen auf {wo}, zeigt aber keinen Text, den Android lesen kann.\n"
                        "Ein rotes Feld mit gelber Schrift heißt: Dort ist der Code abgestürzt; der Fehler steht dann "
                        "hier unten.")
    if dran.vorn(kennung) and dran.bild(ziel):  # noch einmal: Das Lesen dauert, und ein Bild zeigte alles, was da ist
        flutterapp._sag(f"Ein Bild davon liegt in {ziel.relative_to(wurzel) if wurzel in ziel.parents else ziel}.")


def handy(argv, wurzel=None):
    """Der Befehl `werkbank.py handy`; der Exit-Code (siehe oben)."""
    wurzel = Path(wurzel or os.getcwd()).resolve()
    code = flutterapp._vorher("handy", argv, (), wurzel, braucht_flutter=False)
    if code is not None:
        return code
    adb, kennung = flutterapp._adb(flutterapp.sdk_ordner()), app_kennung(wurzel)
    angesteckt = flutterapp._am_rechner(adb)
    laufend = [Handy(adb, g) for g, zustand in sorted(angesteckt, key=lambda g: g[0].startswith("emulator-"))
               if zustand == "device"]
    if not laufend:
        flutterapp._sag(NICHT_BEREIT if angesteckt else KEIN_HANDY.format(android=flutterapp.zeile(wurzel, "android")))
        return EXIT_NICHT_DA
    dran, besitzer = next(((h, b) for h in laufend for b in [kennung and h.besitzer(kennung)] if b), (None, ""))
    if not dran:
        flutterapp._sag(APP_FEHLT.format(app=flutterapp.zeile(wurzel, "app")))
        return EXIT_NICHT_DA
    paket = flutterapp.paket(wurzel)
    laeufe = fehler(dran.frage("logcat", "-d", "-v", "threadtime", "-v", "uid"), besitzer,
                    lambda z: flutterapp.quelle(z, paket, wurzel))
    jetzt, davor = (laeufe[-1:] or [[]])[0], (laeufe[-2:-1] or [[]])[0]
    _seite_zeigen(dran, kennung, wurzel, any(z[0].endswith("abgestürzt:") for _, _, z in jetzt))
    if jetzt:
        flutterapp._sag("\nDiese Fehler hat die App seit ihrem letzten Start gemeldet:")
        _fehler_zeigen(jetzt, FEHLER)
    else:
        flutterapp._sag("\nEinen Fehler hat die App seit ihrem letzten Start nicht gemeldet.")
    if davor:
        flutterapp._sag("\nIm Lauf davor (vielleicht ist das schon behoben):")
        _fehler_zeigen(davor[-FEHLER_DAVOR:], FEHLER_DAVOR)
    seit = dran.seit(kennung)
    if seit and max((p.stat().st_mtime for p in (wurzel / "src").rglob("*.dart")), default=0) > seit:
        flutterapp._sag("\n" + VERALTET.format(app=flutterapp.zeile(wurzel, "app")))
    return EXIT_OK
