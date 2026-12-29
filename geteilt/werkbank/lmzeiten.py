"""Wann LM Studio aus war (Welle S53, Kit-BL-523): Endet der Berater (Strg+C oder nach LEERLAUF_ENDE_S ohne Anfrage),
stoppt das Kit den Server von LM Studio, den es für ihn gestartet hatte; startet er wieder und fand den Server aus,
läuft LM Studio von da an. Beides steht als eine Zeile JSON in <Notizordner>/consultant/lm-studio.jsonl, relativ zur
Wurzel des Projekts (ein absolutes WERKBANK_NOTIZEN gilt, wie es ist).

Im Feld (`Feld K`, 2026-12-19) beendete der Owner den Berater um 12:41 für die Handabnahme von Kaskade 13, damit kein
Modell geladen sei; das Kit stoppte dabei auch den Server, und sein Programm fand um 12:42 keinen. Der Hinweis des
Kits beim Neustart um 12:43 sagte nur „bis eben“; um 14:07, nach dem Ende im Leerlauf um 13:19, bezog der Berater
denselben Hinweis auf die Handabnahme von 12:43. Mit den Zeiten aus dieser Datei sagen der Hinweis und stand, von wann
bis wann LM Studio aus war.

Ohne Modell, ohne Netz; ein Fehler beim Schreiben hält den Berater nie an."""
import json
import os
import re
from datetime import datetime, timedelta
from pathlib import Path

import kitpfade

# Welle S61 (Kit-BL-545): Woran man im Code eines Programms erkennt, dass es LM Studio oder einen anderen Server eines
# Modells anspricht. Im Feld fragte der Berater nach „keine Reaktion“ bei einem Programm mit sqlite, ob es auch ohne
# LM Studio gehen soll, und die nächste Kaskade bekam dieses Ziel; das Programm hatte mit LM Studio nichts zu tun.
MODELL_MARKEN = re.compile(r"1234|lm[ _-]?studio|\blms\b|/v1/(?:chat|completions|models)|openai|ollama|llama|"
                           r"WERKBANK_URL|anthropic|openrouter", re.I)

DATEI = "lm-studio.jsonl"
ZEILEN_HOECHSTENS = 200
RUECKBLICK = timedelta(hours=12)
FENSTER_HOECHSTENS = 6


def programm_nutzt_modell(wurzel):
    """True, wenn der Code des Programms (Produktivcode und weiterer Code, Dateien .py, .sh, seit Welle S75d .js und
    seit S90 .php, seit S92 .dart, seit S110 .ps1) LM Studio oder einen Server eines Modells anspricht (MODELL_MARKEN); False ohne
    solchen Code."""
    wurzel = Path(wurzel)
    orte = [wurzel / kitpfade.produktivcode(), *(wurzel / o for o in kitpfade.weiterer_code())]
    for ort in orte:
        dateien = [ort] if ort.is_file() else (sorted(ort.rglob("*")) if ort.is_dir() else [])
        for pfad in dateien:
            if pfad.suffix not in (".py", ".sh", ".js", ".php", ".dart", ".ps1") or "__pycache__" in pfad.parts:
                continue
            try:
                if MODELL_MARKEN.search(pfad.read_text(encoding="utf-8", errors="replace")):
                    return True
            except OSError:
                continue
    return False


def datei(wurzel):
    """Der Pfad der Datei: <Wurzel>/<WERKBANK_NOTIZEN oder notizen>/consultant/lm-studio.jsonl."""
    return Path(wurzel) / (os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "consultant" / DATEI


def _jetzt(jetzt):
    return (jetzt or datetime.now()).replace(microsecond=0)


def _anhaengen(wurzel, eintrag):
    pfad = datei(wurzel)
    try:
        pfad.parent.mkdir(parents=True, exist_ok=True)
        zeilen = pfad.read_text(encoding="utf-8").splitlines() if pfad.exists() else []
        zeilen = (zeilen + [json.dumps(eintrag, ensure_ascii=False)])[-ZEILEN_HOECHSTENS:]
        pfad.write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    except OSError:
        pass


def aus_merken(wurzel, grund, minuten=None, jetzt=None):
    """Das Kit hat den Server eben gestoppt: grund „beendet“ (Strg+C) oder „leerlauf“ (nach minuten ohne Anfrage)."""
    eintrag = {"aus": _jetzt(jetzt).isoformat(), "grund": grund}
    if minuten:
        eintrag["minuten"] = int(minuten)
    _anhaengen(wurzel, eintrag)


def an_merken(wurzel, jetzt=None):
    """Der Berater startete eben und fand den Server aus; das Kit hat ihn gestartet."""
    _anhaengen(wurzel, {"an": _jetzt(jetzt).isoformat()})


def _zeit(wert):
    try:
        return datetime.fromisoformat(wert).replace(tzinfo=None) if isinstance(wert, str) else None
    except ValueError:
        return None


def fenster(wurzel):
    """Die Zeiten, in denen LM Studio aus war, in ihrer Folge: je ein dict mit aus, an (datetime; an None, solange
    nichts danach lief), grund und minuten. Ein Start ohne Ende davor gilt nicht (wann es aus ging, weiß das Kit
    nicht); ein Ende, auf das ein weiteres Ende folgt, ohne dass ein Start den Server aus fand, auch nicht (wann es
    wieder lief, weiß das Kit nicht)."""
    try:
        zeilen = datei(wurzel).read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    liste = []
    for zeile in zeilen:
        try:
            eintrag = json.loads(zeile)
        except ValueError:
            continue
        if not isinstance(eintrag, dict):
            continue
        aus, an = _zeit(eintrag.get("aus")), _zeit(eintrag.get("an"))
        if aus:
            if liste and liste[-1]["an"] is None:
                liste.pop()
            liste.append({"aus": aus, "an": None, "grund": str(eintrag.get("grund") or ""),
                          "minuten": eintrag.get("minuten")})
        elif an and liste and liste[-1]["an"] is None:
            liste[-1]["an"] = an
    return liste


def bis_eben(wurzel, start, rueckblick=RUECKBLICK):
    """Für den Hinweis beim Start: die Zeiten bis start, höchstens rueckblick zurück und FENSTER_HOECHSTENS; [], wenn
    die letzte nicht mit start endet (dann weiß das Kit nicht, seit wann LM Studio aus war)."""
    liste = [f for f in fenster(wurzel) if f["an"] and f["an"] <= start and f["an"] >= start - rueckblick]
    if not liste or liste[-1]["an"] != start.replace(microsecond=0):
        return []
    return liste[-FENSTER_HOECHSTENS:]


def zwischen(wurzel, von, bis):
    """Die Zeiten, die zwischen von und bis liegen oder hineinreichen (eine offene reicht bis jetzt)."""
    jetzt = datetime.now()
    return [f for f in fenster(wurzel) if f["aus"] < bis and (f["an"] or jetzt) > von][-FENSTER_HOECHSTENS:]


def _uhr(zeit, heute):
    return zeit.strftime("%H:%M") if zeit.date() == heute else zeit.strftime("%d.%m. %H:%M")


def warum(f):
    """Der Grund in Worten, an den Berater gerichtet."""
    if f["grund"] == "leerlauf":
        return f"weil du dich nach {f.get('minuten') or 30} Minuten ohne Anfrage beendet hattest"
    return "weil der Mensch dich beendet hatte"


def satz(liste, start=None, heute=None):
    """„von 12:41 bis 12:43, weil der Mensch dich beendet hatte, und von 13:19 bis zu deinem Start um 14:07, weil …“;
    eine Zeit, die mit start endet, „bis zu deinem Start um …“, eine offene „seit …“."""
    heute = heute or (start or datetime.now()).date()
    teile = []
    for f in liste:
        if f["an"] is None:
            teil = f"seit {_uhr(f['aus'], heute)}"
        elif start is not None and f["an"] == start.replace(microsecond=0):
            teil = f"von {_uhr(f['aus'], heute)} bis zu deinem Start um {_uhr(f['an'], heute)}"
        else:
            teil = f"von {_uhr(f['aus'], heute)} bis {_uhr(f['an'], heute)}"
        teile.append(f"{teil}, {warum(f)}")
    return teile[0] if len(teile) == 1 else ", ".join(teile[:-1]) + ", und " + teile[-1]
