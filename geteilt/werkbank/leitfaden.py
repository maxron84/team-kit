"""Der Leitfaden zum Ausprobieren (Welle S118, Kit-BL-754): die Schritte der Handabnahme für den Menschen, in einer
Datei, die immer am selben Ort liegt, von selbst aufgeht und sich jederzeit zurückholen lässt.

DER ANLASS
    Der Owner am 2026-12-30, wörtlich: „Bei den Handabnahmen ist häufig bis immer das Problem, dass ich keinen Leitfaden
    bekomme, oder nicht weiß wo ich ihn finde.“ Die Schritte waren da, zweimal: im Chat, in einer Nachricht über mehrere
    Bildschirme, von der nur das Ende mit A, B und C zu sehen war, und in kaskade-<N>-handabnahme.md. Den Namen dieser
    Datei sagte ihm niemand, und ihr Kopf spricht den Berater an.

WAS HIER GESCHIEHT, ohne Modell
    Passen die Schritte, die der Berater schrieb (handabnahme.py), macht das Kit daraus <Notizordner>/leitfaden.md: was
    neu ist, wo der Mensch tippt, je Schritt eine Überschrift, was er eintippt in einem Kasten zum Kopieren, was er dann
    sieht, und am Ende A, B und C. Der Ordner ist einer, den Git nicht kennt: Der Leitfaden lässt keinen Lauf anhalten.
    Dann öffnet das Kit ihn im Editor. Im Chat steht nur noch, wo er liegt; einen Pfad, der allein in Backticks steht,
    macht Cline anklickbar (gelesen in Cline 4.1.30: nur Buchstaben ohne Umlaute, Ziffern, _, -, . und /).

    werkbank.py leitfaden holt ihn wieder. Im Terminal des Menschen steht dann auch der Text; der Berater bekommt nur
    gesagt, wo er liegt, sonst schriebe er ihn wieder in den Chat.
"""
import os
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import handabnahme
import handprobe
import kitpfade
import strom

EXIT_OK = 0
DATEINAME = "leitfaden.md"
BEFEHL = f"{kitpfade.PYTHON} team/werkbank/werkbank.py leitfaden"
# Leer: der Editor, den kitpfade.editor nennt; aus: das Kit öffnet nichts (Tests); sonst ein anderes Programm
EDITOR = "WERKBANK_EDITOR"
OEFFNEN_S = 5  # mit der Probe (handprobe.FRIST_S) zusammen unter den 30 s, nach denen Cline einen Befehl beendet
NUR_ENTER = "(nur Enter)"

_NUMMER = re.compile(r"^\d+[.)][ \t]+")
_WORT = re.compile(r"`([^`]+)`")
# Was zwischen zwei Eingaben stehen darf, ohne dass es dem Menschen fehlt, wenn sie untereinander im Kasten stehen
_DAZWISCHEN = re.compile(r"(?:[\s,;.:–—-]|\b(?:und|dann|danach|zuletzt|jeweils|jedes Mal|mit|ein|drückst|"
                         r"die Eingabetaste|Enter|nur)\b)*", re.I)


def pfad(wurzel):
    """Der Leitfaden unter wurzel, immer derselbe Ort."""
    return strom.notizen(wurzel) / DATEINAME


def name(wurzel):
    """Sein Pfad, wie der Mensch ihn liest und anklickt: relativ zur Wurzel, mit /."""
    ziel = pfad(wurzel)
    try:
        return ziel.resolve().relative_to(Path(wurzel).resolve()).as_posix()
    except ValueError:  # der Notizordner liegt außerhalb des Projekts
        return ziel.as_posix()


# --- Der Text ---------------------------------------------------------------------------------------------------------

def _kasten(zeilen):
    return "\n".join(["```text", *zeilen, "```"])


def _getippt(zeile):
    """Die Eingaben einer Zeile „Du tippst: `1`, `Milch`“ oder ihrer Fortsetzung; None, wenn dazwischen mehr steht als
    Komma und dann: Das bleibt dann, wie der Berater es schrieb."""
    woerter = [w.strip() for w in _WORT.findall(zeile)]
    if not _DAZWISCHEN.fullmatch(_WORT.sub(" ", zeile)):
        return None
    if not woerter and "enter" in zeile.lower():
        return [NUR_ENTER]
    return [NUR_ENTER if w.lower() == "enter" else w for w in woerter]


def _tippen(eingaben):
    if eingaben == [NUR_ENTER]:
        return ["Du drückst nur Enter."]
    return ["Du tippst, nach jeder Zeile Enter:" if len(eingaben) > 1 else "Du tippst, dann Enter:", _kasten(eingaben)]


def punkt(roh):
    """Ein Schritt des Beraters ohne seine Nummer, in Absätzen: was der Mensch tippt, in einem Kasten untereinander,
    einen Befehl mitten im Satz noch einmal zum Kopieren, und was er sieht, in einem eigenen Absatz."""
    erste, _, rest = _NUMMER.sub("", roh.strip("\n")).partition("\n")
    zeilen = [erste, *textwrap.dedent(rest).split("\n")]
    eigene_kaesten = "```" in roh
    bloecke, absatz, i = [], [], 0

    def fertig():
        if absatz:
            bloecke.append("\n".join(absatz))
            absatz.clear()

    while i < len(zeilen):
        zeile = zeilen[i].rstrip()
        i += 1
        if zeile.strip().startswith("```"):
            fertig()
            zaun = [zeile.strip()]
            while i < len(zeilen) and not zeilen[i].strip().startswith("```"):
                zaun.append(zeilen[i].rstrip())
                i += 1
            i += 1
            bloecke.append("\n".join([zaun[0], *textwrap.dedent("\n".join(zaun[1:])).split("\n"), "```"]))
            continue
        if not zeile.strip():
            fertig()
            continue
        m = handprobe._ZEILE.match(zeile)
        if m:
            fertig()
        eingaben = _getippt(m.group(2)) if m and m.group(1) == "tippst" else None
        if eingaben:
            while i < len(zeilen) and _WORT.search(zeilen[i]) and not handprobe._ZEILE.match(zeilen[i]) \
                    and _getippt(zeilen[i]):
                eingaben += _getippt(zeilen[i])
                i += 1
            bloecke.extend(_tippen(eingaben))
            continue
        absatz.append(zeile)
        befehle = [] if eigene_kaesten or m else handabnahme._BEFEHL_IM_SATZ.findall(zeile)
        if befehle:
            fertig()
            bloecke.append(_kasten(befehle))
    fertig()
    return "\n\n".join(bloecke)


def schritte(text):
    """(was vor dem ersten Schritt steht, die Schritte) aus dem Text einer Handabnahme; ohne Nummern ein Schritt."""
    teil = handabnahme._unter_schritte(text).strip("\n")
    alle = handprobe._punkte(teil)
    if not alle:
        return "", [teil] if handabnahme.schritte(text) else []
    return teil[:teil.index(alle[0])].strip(), alle


def _neu(wurzel, h):
    """Je Kaskade, die der Leitfaden umfasst, was sie zusagte: ihr Titel und die Zeile Auftrag."""
    zu, saetze = handabnahme.geschlossene(wurzel), []
    for k in h["umfasst"] or [h["n"]]:
        werte = handabnahme.kopf(handabnahme._lesen(Path(wurzel) / zu[k][:-3] / "auftrag.md")) if zu.get(k) else {}
        if werte.get("Auftrag"):
            saetze.append(f"- **{werte.get('Plan', f'Kaskade {k}')}:** {werte['Auftrag']}")
    return "\n".join(saetze)


def _titel(h):
    return f"# Leitfaden: {handabnahme.umfang(h)} ausprobieren"


def text(wurzel, h):
    """Der Leitfaden zur Handabnahme h (handabnahme.lage); leer, solange sie keinen Schritt trägt."""
    vorweg, alle = schritte(handabnahme._lesen(Path(wurzel) / h["datei"]))
    if not alle:
        return ""
    editor = "VS Code" if kitpfade.editor() == "code" else "VSCodium"
    neu = _neu(wurzel, h)
    teile = [_titel(h), "Schöner zu lesen mit Strg+Umschalt+V."]
    if h["buchstabe"] == "C":
        teile.append("**Auf später verschoben.** Du kannst es jederzeit nachholen.")
    elif h["buchstabe"]:
        teile.append(f"**Schon erledigt.** Deine Antwort war: „{h['antwort'][:300]}“")
    if neu:
        teile += ["**Das ist neu:**", neu]
    if h["befund"]:
        teile.append(f"**Beim letzten Mal fandest du:** „{h['befund'][:300]}“ Schau, ob das jetzt passt.")
    teile += ["## So geht es",
              f"1. Öffne ein neues Terminal: in {editor} oben im Menü „Terminal“, dann „Neues Terminal“. Das Terminal "
              "des Beraters lässt du laufen.\n"
              "2. Mach die Schritte der Reihe nach. Was in einem Kasten steht, tippst du oder kopierst es.\n"
              "3. Sag dem Berater danach in Cline, wie es war; was du ihm schreibst, steht ganz unten."]
    if vorweg:
        teile.append(vorweg)
    for nr, roh in enumerate(alle, 1):
        teile += [f"## Schritt {nr} von {len(alle)}", punkt(roh)]
    teile += ["## Wie war es?", "Schreib dem Berater in Cline einen Buchstaben:",
              "\n".join(f"- {a.replace('schreib mir', 'schreib ihm')}" for a in handabnahme.ANTWORTEN),
              "Oder füg dort ein, was du siehst: die Ausgabe aus dem Terminal oder ein Bildschirmfoto (Druck-Taste, "
              "dann in Cline Strg+V). Er vergleicht es mit dem, was du sehen sollst.",
              "---",
              f"Dieser Leitfaden liegt immer hier: `{name(wurzel)}`. Ist er zu, öffnet ihn dieser Befehl in deinem "
              "Terminal:",
              _kasten([BEFEHL])]
    return "\n\n".join(teile) + "\n"


def nachricht(wurzel, h, zahl, offen):
    """Was der Berater dem Menschen schreibt, so kurz, dass alles auf einmal zu sehen ist: wo der Leitfaden liegt, das
    Diagramm, die Frage. Jeder Pfad steht allein in Backticks: Dann kann er ihn anklicken."""
    import diagramm  # erst hier geladen: diagramm nutzt handabnahme
    wo = ("Er ist in deinem Editor schon offen. Ist er zu, klick den Namen an." if offen else
          "Klick den Namen an, dann geht er auf.")
    wie = "1 Schritt" if zahl == 1 else f"{zahl} Schritte"
    return "\n".join([
        f"**Kaskade {h['n']} ist fertig: Probier aus, was gebaut ist, bevor die nächste beginnt.**",
        "",
        f"**Dein Leitfaden:** `{name(wurzel)}` ({wie}). {wo} Er sagt dir der Reihe nach, was du tust und was du dann "
        "siehst.",
        "",
        f"**So sieht dein Programm jetzt aus:** `{diagramm.pfad()}` anklicken, dann Strg+K V. Grün ist, was neu ist: "
        "(das Neue daran, in ein bis zwei Sätzen)",
        "",
        "**Wie war es?**",
        *(f"- {a}" for a in handabnahme.ANTWORTEN),
        "",
        handabnahme.EINFUEGEN])


# --- Schreiben und öffnen ---------------------------------------------------------------------------------------------

def schreiben(wurzel, h):
    """Schreibt den Leitfaden zu h, wenn sich etwas ändert, und liefert die Zahl seiner Schritte; 0 ohne Schritte."""
    inhalt = text(wurzel, h)
    ziel = pfad(wurzel)
    if inhalt and handabnahme._lesen(ziel) != inhalt:
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(inhalt, encoding="utf-8")
    return len(schritte(handabnahme._lesen(Path(wurzel) / h["datei"]))[1])


def fertig(wurzel, h):
    """Ob der Leitfaden zu h daliegt, so wie ihn die Schritte heute ergeben: handabnahme schreibt ihn erst, wenn sie
    passen."""
    return bool(handabnahme._lesen(pfad(wurzel))) and handabnahme._lesen(pfad(wurzel)) == text(wurzel, h)


def erledigt(wurzel, h):
    """Nach der Antwort des Menschen: Der Leitfaden liegt noch da, vielleicht offen im Editor, und sagt es jetzt auch.
    Der einer anderen Kaskade bleibt, wie er ist."""
    if handabnahme._lesen(pfad(wurzel)).startswith(_titel(h) + "\n"):
        schreiben(wurzel, h)


def _bildschirm():
    """Ob der Editor der Maschine hier ein Fenster hat (Welle S119, Kit-BL-762). Unter Linux sagt es die Umgebung: Ohne
    Anmeldung am Bildschirm, etwa über ssh, endet codium mit 0 und öffnet nichts; am Exit ist es nicht zu sehen."""
    return sys.platform in ("win32", "darwin") or any(os.environ.get(n) for n in ("WAYLAND_DISPLAY", "DISPLAY"))


def oeffnen(wurzel):
    """Öffnet den Leitfaden im Editor des Menschen, im Fenster mit diesem Projekt; False, wenn das nicht ging. In einem
    Test öffnet sich nichts, außer er nennt selbst ein Programm."""
    wunsch = os.environ.get(EDITOR, "")
    if wunsch == "aus" or (not wunsch and ("PYTEST_CURRENT_TEST" in os.environ or not _bildschirm())):
        return False
    programm = shutil.which(wunsch or kitpfade.editor())
    if not programm or not pfad(wurzel).is_file():
        return False
    try:
        r = subprocess.run([programm, "-r", name(wurzel)], cwd=wurzel, stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=OEFFNEN_S,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.SubprocessError):
        return False
    return r.returncode == 0


def zeile(wurzel, h):
    """Die Zeile für stand, solange die Handabnahme h offen ist und der Leitfaden daliegt; sonst leer."""
    if not h["noetig"] or not fertig(wurzel, h):
        return ""
    return (f"Leitfaden für den Menschen: {name(wurzel)}. Findet er ihn nicht, fährst du werkbank.py leitfaden; es "
            "öffnet ihn in seinem Editor (Kit-BL-754).")


# --- Das Verb ---------------------------------------------------------------------------------------------------------

def _letzte(wurzel):
    """Die Lage der jüngsten Handabnahme, die Schritte trägt; None ohne."""
    for k in sorted(handabnahme.geschlossene(wurzel), reverse=True):
        if schritte(handabnahme._lesen(Path(wurzel) / handabnahme.datei(k)))[1]:
            return handabnahme.lage(wurzel, k)
    return None


def _am_bildschirm():
    """Ob ein Mensch im Terminal zusieht. Einen Befehl des Beraters startet Cline ohne Terminal oder, je nach
    Einstellung, in einem eigenen; dort setzt es CLINE_ACTIVE (gelesen in Cline 4.1.30)."""
    return sys.stdout.isatty() and not os.environ.get("CLINE_ACTIVE")


def main(wurzel=None):
    """Das Verb werkbank.py leitfaden: öffnet den Leitfaden im Editor und zeigt ihn im Terminal; ist gerade nichts
    auszuprobieren, den letzten. Immer Exit 0: Es gibt eine Auskunft, keinen Fehler."""
    wurzel = Path(wurzel or Path.cwd())
    h = handabnahme.lage(wurzel)
    if h is None:
        print("Es gibt noch nichts auszuprobieren: Der Leitfaden kommt, wenn eine Kaskade gebaut und abgeschlossen "
              "ist.")
        return EXIT_OK
    if h["noetig"] and handabnahme.ohne_app(wurzel):
        print("Es gibt noch nichts auszuprobieren: Die App lässt sich noch nicht starten.")
        return EXIT_OK
    if h["noetig"] and not fertig(wurzel, h):
        print(f"Der Leitfaden für {handabnahme.umfang(h)} ist noch nicht fertig; der Berater schreibt ihn nach dem "
              f"Abschluss. Kommt nichts, schreib ihm in Cline: „Weiter mit K{h['n']}.“")
        return EXIT_OK
    if not h["noetig"]:
        h = _letzte(wurzel)
        if h is None:
            print("Gerade gibt es nichts auszuprobieren, und einen Leitfaden von früher gibt es auch nicht.")
            return EXIT_OK
        print("Gerade gibt es nichts Neues auszuprobieren. Das ist der letzte Leitfaden.")
        schreiben(wurzel, h)
    print(f"Leitfaden: {name(wurzel)} — " + ("eben im Editor geöffnet." if oeffnen(wurzel) else
                                             f"so öffnest du ihn: {kitpfade.editor()} {name(wurzel)}"))
    if _am_bildschirm():
        print()
        print(text(wurzel, h), end="")
    else:
        print(f"Sag dem Menschen in einem Satz, wo er liegt: `{name(wurzel)}`, zum Anklicken. Die Schritte wiederholst "
              "du im Chat nicht (Kit-BL-754).")
    return EXIT_OK
