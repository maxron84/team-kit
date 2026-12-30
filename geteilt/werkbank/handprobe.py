"""Die Schritte einer Handabnahme, vom Kit durchgespielt, bevor der Mensch sie bekommt (Welle S117, Kit-BL-752).

DER ANLASS
    Nach der ersten Kaskade eines Programms in PowerShell (Kit-BL-636) stand in einem Schritt ein Ergebnis, das der
    Berater im Kopf ausgerechnet hatte: Das Programm sagt dort zu Recht das Gegenteil. Wer so einen Schritt nachtippt,
    meldet einen Fehler, den es nicht gibt, oder er vergleicht nicht mehr genau und antwortet trotzdem mit A.

WAS HIER GESCHIEHT, ohne Modell, in einer Sekunde
    Unter jedem Schritt steht in eigenen Zeilen, was der Mensch tippt und was dann dasteht:

        2. Einen Posten eintragen.
           Du tippst: `1`, `Milch`, `3`
           Du siehst: „Gespeichert.“

    Das Kit startet das Programm über die Brücke (pwsh/pwshbruecke.py), tippt alles ein und sucht jeden Text in dem,
    was nach diesen Eingaben dasteht; Leerraum zählt als ein Leerzeichen, … und {name} stehen für alles. Ein zweiter
    Start im selben Ablauf findet, was der erste gespeichert hat. Ohne ein Programm fährt es die Befehle
    pwsh -Command "…".

WO ES LÄUFT
    In einer Kopie unter TEMP, die danach wegfällt: der Produktivcode und was er im Ordner des Projekts beim Namen
    nennt, etwa seine Daten; auch der Ordner des Benutzers ist ein leerer in dieser Kopie. Ein Programm, das mehr
    anfasst als den Menschen am Terminal und seine eigenen Dateien (pwshteile.fremdes: ein anderes Programm, das Netz,
    die Registry, ein fester Pfad), startet das Kit nicht, und sagt es; auch keins, das nur in einem echten Fenster geht
    ([Console]::Clear, $Host.UI.RawUI).
"""
import importlib.util
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import kitpfade
import pwshteile

FRIST_S = 15  # für alle Läufe zusammen: Cline beendet jeden Befehl des Beraters nach 30 s
ZEIGEN_ZEICHEN = 500
DATEN_HOECHSTENS = 20_000_000  # Bytes: Größeres im Ordner des Projekts kopiert die Probe nicht
HEIM = ("USERPROFILE", "HOME", "APPDATA", "LOCALAPPDATA", "TEMP", "TMP")
UTF8 = "[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false); "
BEISPIEL = "Du tippst: `1`, `Milch` und darunter Du siehst: „Gespeichert.“"

_ZEILE = re.compile(r"\s*(?:[-*]\s+|\d+[.)]\s+)?\**[Dd]u (tippst|siehst)\b\**\s*:?\**\s*(.*)")
_BEFEHL = re.compile(r"`(pwsh\s[^`]*)`")
_GETIPPT = re.compile(r"`([^`]*)`")
_GESEHEN = re.compile(r"„([^“”\"]+)[“”\"]|\"([^\"]+)\"|`([^`]+)`")
_FESTER_PFAD = re.compile(r"[A-Za-z]:[\\/]|\\\\|~[\\/]|/\w+/|\.\.[\\/]")
_STILL = ("-noprofile", "-nologo", "-noninteractive", "-nop", "-file", "-f")
_BRUECKE = []


# --- Was dasteht -----------------------------------------------------------------------------------------------------

def _punkte(schritte):
    """Die nummerierten Schritte, je einer mit allem darunter."""
    return [p for p in re.split(r"^(?=\d+[.)][ \t])", schritte, flags=re.M) if re.match(r"\d+[.)][ \t]", p)]


def ereignisse(punkt):
    """Was in einem Schritt der Reihe nach geschieht, als Paare: ("start", Befehl), ("tippst", Eingaben) und ("siehst",
    Texte). Eine Zeile unter Du tippst oder Du siehst gehört noch dazu, wenn sie kein Befehl ist."""
    folge, zaun, offen = [], False, ""
    for zeile in punkt.split("\n"):
        if zeile.strip().startswith("```"):
            zaun, offen = not zaun, ""
            continue
        if zaun:
            folge += [("start", zeile.strip())] if zeile.strip() else []
            continue
        m, woerter = _ZEILE.match(zeile), _GETIPPT.findall(zeile)
        if m:
            offen, zeile = m.groups()
            folge.append((offen, []))
            woerter = woerter or (["Enter"] if "Enter" in zeile else [])
        elif not offen or not zeile.strip() or _BEFEHL.search(zeile):
            offen = ""
            folge += [("start", b.strip()) for b in _BEFEHL.findall(zeile)]
            continue
        if offen == "siehst":
            folge[-1][1].extend(next(filter(None, t)) for t in _GESEHEN.findall(zeile))
            continue
        for wort in woerter:
            if wort.startswith("pwsh "):  # auch den Start tippt er
                folge += [("start", wort.strip()), ("tippst", [])]
            else:
                folge[-1][1].append("" if wort.strip().lower() == "enter" else wort)
    return [(art, wert) for art, wert in folge if art != "tippst" or wert]


def form(schritte):
    """Was den Schritten fehlt, damit das Kit sie durchspielen kann, je Schritt ein Satz."""
    fehlt = []
    for nr, punkt in enumerate(_punkte(schritte), 1):
        arten = {art: wert for art, wert in ereignisse(punkt)}
        was = ([] if "start" in arten or "tippst" in arten else ["was er tippt"]) + (
            [] if arten.get("siehst") else ["was er dann sieht, wörtlich"])
        if was:
            fehlt.append(f"Schritt {nr} sagt nicht {' und '.join(was)}, je in einer eigenen Zeile, etwa {BEISPIEL}")
    return fehlt


def laeufe(schritte):
    """Je Befehl ein Lauf, der Reihe nach: (Befehl, [(Nummer des Schritts, Eingaben, Texte)]). Was vor dem ersten Befehl
    steht, gehört zu einem Lauf mit leerem Befehl."""
    alle = []
    for nr, punkt in enumerate(_punkte(schritte), 1):
        getippt = []
        for art, wert in ereignisse(punkt):
            if art != "start" and not alle:
                alle.append(("", []))
            if art == "start" or art == "tippst":
                if getippt:  # getippt, ohne zu sagen, was dann dasteht
                    alle[-1][1].append((nr, getippt, []))
                getippt = [] if art == "start" else wert
                if art == "start":
                    alle.append((wert, []))
            else:
                alle[-1][1].append((nr, getippt, wert))
                getippt = []
        if getippt:
            alle[-1][1].append((nr, getippt, []))
    return alle


def _aufruf(befehl):
    """Ein Befehl als (Datei, Werte, Schalter), pwsh -Command "<Text>" als ("", [Text], {}); None, wenn es keiner von
    beiden ist."""
    ohne_datei = re.search(r"\s-c(?:ommand)?\s", befehl, re.I)
    try:
        teile = shlex.split(befehl if ohne_datei else befehl.replace("\\", "/"))
    except ValueError:
        return None
    if not teile or teile.pop(0).lower() not in ("pwsh", "pwsh.exe"):
        return None
    while teile and teile[0].lower() in _STILL:
        teile.pop(0)
    if ohne_datei:
        return ("", [" ".join(teile[1:])], {}) if len(teile) > 1 else None
    if not teile or not teile[0].lower().endswith(".ps1"):
        return None
    datei, werte, schalter = teile.pop(0).removeprefix("./"), [], {}
    while teile:
        wort = teile.pop(0)
        if re.match(r"-[A-Za-z]", wort):
            schalter[wort[1:].rstrip(":")] = teile.pop(0) if teile and not re.match(r"-[A-Za-z]", teile[0]) else True
        else:
            werte.append(wort)
    return datei, werte, schalter


# --- Der Lauf --------------------------------------------------------------------------------------------------------

def _bruecke(ort):
    """Die Brücke zu PowerShell aus pwsh/ mit ort als Wurzel, als eigenes Modul, nie das der Tests."""
    if not _BRUECKE:
        pfad = Path(__file__).resolve().parent / "pwsh" / "pwshbruecke.py"
        spec = importlib.util.spec_from_file_location("werkbank_pwshbruecke", pfad)
        modul = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = modul
        spec.loader.exec_module(modul)
        _BRUECKE.append(modul)
    _BRUECKE[0].WURZEL = Path(ort).resolve()
    return _BRUECKE[0]


def _groesse(pfad):
    return sum(p.stat().st_size for p in ([pfad] if pfad.is_file() else pfad.rglob("*")) if p.is_file())


def _kopie(wurzel, ort, code):
    """Kopiert den Produktivcode nach ort, dazu, was sein Text code im Ordner des Projekts beim Namen nennt."""
    src = kitpfade.produktivcode().strip("/")
    shutil.copytree(wurzel / src, ort / src)
    fremd = {"team", *(o.split("/")[0] for o in (src, kitpfade.testordner(), kitpfade.planordner()))}
    for p in wurzel.iterdir():
        if p.name.startswith(".git") or p.name in fremd or p.name not in code or _groesse(p) > DATEN_HOECHSTENS:
            continue
        if p.is_dir():
            shutil.copytree(p, ort / p.name)
        else:
            shutil.copy2(p, ort / p.name)


def _glatt(text):
    """Ein Text mit einem Leerzeichen für jeden Leerraum, ohne den Rand, den pwsh um eine Fehlermeldung zieht."""
    return " ".join(re.sub(r"\n\s+\|", " ", text).split())


def steht_da(text, ausgabe):
    """Ob text in ausgabe steht: Leerraum zählt als ein Leerzeichen, … und {name} stehen für alles."""
    stuecke = [re.escape(s.strip()) for s in re.split(r"…|\.\.\.|\{[^{}]*\}", _glatt(text)) if s.strip()]
    return bool(re.search(".*?".join(stuecke), _glatt(ausgabe)))


def _woerter(eingaben):
    return ", ".join(f"`{e or 'Enter'}`" for e in eingaben)


def _texte(texte):
    return ", ".join(f"„{t}“" for t in texte)


def _getippt(eingaben):
    return f"nach {_woerter(eingaben)}" if eingaben else "nach dem Start"


def _zaun(ausgabe):
    text = ausgabe.strip("\n")
    return "```\n" + (text[:ZEIGEN_ZEICHEN] + (" …" if len(text) > ZEIGEN_ZEICHEN else "") or "(nichts)") + "\n```"


def _ende(lauf):
    """Wie das Programm endete, als Halbsatz; leer, wenn es noch fragt."""
    if lauf.ende == "fragt":
        return ""
    if lauf.ende != "beendet":
        return f"bricht das Programm ab ({lauf.ende})"
    letzte = (lauf.rot.strip() or lauf.ausgabe.strip()).split("\n")[-1][:200]
    return f"endet das Programm mit Exit {lauf.code}: „{letzte}“" if lauf.code else "hört das Programm auf"


def _vergleiche(lauf, paare):
    """Die Funde zu einem Lauf: je Paar aus Eingaben und Texten, was nicht dasteht, und ein Ende, das niemand erwartet
    hat."""
    funde, k, fragt = [], 0, any(p[1] for p in paare)
    for i, (nr, eingaben, texte) in enumerate(paare):
        da = lauf.teile[k + 1:k + 1 + len(eingaben)] if eingaben else lauf.teile[k:k + 1]
        k += len(eingaben)
        fehlt = [t for t in texte if not steht_da(t, "".join(da))]
        if fehlt:
            funde.append(f"Schritt {nr}: {_getippt(eingaben)} steht {_texte(fehlt)} nicht da. Das Programm zeigt "
                         f"dort:\n{_zaun(''.join(da))}")
        danach = any(p[1] for p in paare[i + 1:])
        zu_frueh = len(lauf.teile) - 1 < k + danach
        if _ende(lauf) and (zu_frueh or (not danach and (lauf.ende != "beendet" or (lauf.code and fragt)))):
            rest = [e for p in paare[i:] for e in p[1]][len(da) if eingaben else 0:]
            funde.append(f"Schritt {nr}: {_getippt(eingaben[:len(da)] if eingaben else [])} {_ende(lauf)}"
                         + (f"; {_woerter(rest)} nimmt es nicht mehr an" if rest else "") + ".")
            break
    return funde


def _hindernis(wurzel, alle, texte):
    """Warum das Kit die Schritte nicht durchspielt; leer, wenn nichts dagegen spricht."""
    befehle = []
    for befehl, paare in alle:
        aufruf = _aufruf(befehl)
        if aufruf is None:
            return f"„{befehl}“ ist kein Aufruf des Programms" if befehl else (
                "vor dem ersten Eintippen fehlt der Start")
        if not aufruf[0]:
            befehle += aufruf[1]
        elif not (wurzel / aufruf[0]).is_file():
            return f"{aufruf[0]} gibt es nicht"
        pfade = [w for w in [*aufruf[1], *aufruf[2].values(), *(e for p in paare for e in p[1])]
                 if aufruf[0] and isinstance(w, str) and _FESTER_PFAD.match(w)]
        if pfade:
            return f"„{pfade[0]}“ liegt außerhalb der Kopie, in der es das Programm startet"
    fremd = pwshteile.fremdes([*texte, *befehle])
    return f"das Programm benutzt {', '.join(fremd[:4])}" if fremd else ""


def probiere(wurzel, schritte):
    """Spielt die Schritte durch: (Grund, Funde). Grund sagt, warum das Kit sie nicht durchspielte, sonst leer; Funde
    sind Sätze, je Stelle, an der nicht dasteht, was der Schritt verspricht."""
    wurzel, alle = Path(wurzel), laeufe(schritte)
    texte = [p.read_text(encoding="utf-8-sig", errors="replace")
             for p in sorted((wurzel / kitpfade.produktivcode()).rglob("*.ps1"))]
    try:
        grund = _hindernis(wurzel, alle, texte)
        if grund:
            return grund, []
        with tempfile.TemporaryDirectory(prefix="werkbank-kopie-", ignore_cleanup_errors=True) as ablage:
            ort = Path(ablage).resolve() / "heim" / "projekt"
            ort.mkdir(parents=True)
            _kopie(wurzel, ort, "\n".join(texte))
            return "", _durchspielen(ort, alle)
    except subprocess.TimeoutExpired as e:
        return f"der Befehl lief länger als {e.timeout:.0f} s", []
    except (pwshteile.TeilFalsch, RuntimeError, OSError) as e:
        return str(e).removeprefix("die Brücke zu PowerShell scheiterte: "), []


def _durchspielen(ort, alle):
    heim, ende = {n: str(ort.parent) for n in HEIM}, time.monotonic() + FRIST_S
    bruecke, funde = _bruecke(ort), []
    try:
        for befehl, paare in alle:
            datei, werte, schalter = _aufruf(befehl)
            frist = max(1.0, ende - time.monotonic())
            if datei:
                lauf = bruecke._spiele(datei, [e for p in paare for e in p[1]], werte, schalter, ort,
                                       {**os.environ, **heim}, frist)
                funde += _vergleiche(lauf, paare)
                continue
            _code, aus, fehler = pwshteile.prozess(
                [pwshteile.pwsh(), "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", UTF8 + werte[0]],
                frist=frist, dazu=heim, cwd=ort)
            for nr, _eingaben, gesehen in paare:
                fehlt = [t for t in gesehen if not steht_da(t, f"{aus}\n{fehler}")]
                if fehlt:
                    funde.append(f"Schritt {nr}: nach dem Befehl steht {_texte(fehlt)} nicht da. Er zeigt:\n"
                                 f"{_zaun(aus + fehler)}")
    finally:
        bruecke._ende()  # sein Ordner ist die Kopie, und die fällt gleich weg
    return [f.replace(f"{ort}{os.sep}", "") for f in funde]
