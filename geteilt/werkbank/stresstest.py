"""Stresstest (K27, BL-35): Karte, Prozessor, Arbeitsspeicher, Platte und Mischlast, je an- und abwählbar, mit Lage
vorab, Messkern im Hintergrund, Urteil grün oder rot und Bericht unter <Notizordner>/stresstest/. Maßstab ist je
Kennzahl der erste frühere Lauf der Maschine im Verlauf."""
import json
import os
import statistics
import subprocess
import sys
import threading
import time
import tomllib
from datetime import datetime
from pathlib import Path

import hwinfo
import kartenlast
import kitpfade
import last
import lmsteuerung
import messkern
from modellwahl import MODELL_TURBO, MODELL_GROSS, kurzname

KOMPONENTEN = ("karte", "prozessor", "speicher", "platte", "misch")
ALLEIN = ("lage", "fenster")
GEWICHT = {"karte": 10, "prozessor": 3, "speicher": 3, "platte": 1, "misch": 3}
MINUTEN = 20
VORGABE = {"abfall_prozent": 10, "geteilt_gb": 1, "hwinfo": ""}


class StresstestFalsch(Exception):
    """Exit 3: Auswahl, Minuten oder werkbank.toml [stresstest] nicht in Ordnung."""


def auswahl(namen):
    """Die Komponenten in der Folge von KOMPONENTEN; ohne Namen alle, doppelte zählen einmal. lage und fenster gehen
    nur allein; ein unbekannter Name ist ein Fehler."""
    namen = list(dict.fromkeys(namen))
    falsch = [n for n in namen if n not in KOMPONENTEN + ALLEIN]
    if falsch:
        raise StresstestFalsch(f"unbekannt: {', '.join(falsch)}; erlaubt: {', '.join(KOMPONENTEN + ALLEIN)}")
    if len(namen) > 1 and any(n in ALLEIN for n in namen):
        raise StresstestFalsch("lage und fenster nur allein")
    if not namen:
        return list(KOMPONENTEN)
    return [n for n in KOMPONENTEN + ALLEIN if n in namen]


def zeitplan(komponenten, minuten=MINUTEN):
    """Je Komponente (Name, Sekunden): die Minuten nach GEWICHT auf die gewählten verteilt."""
    summe = sum(GEWICHT[k] for k in komponenten)
    return [(k, minuten * 60 * GEWICHT[k] / summe) for k in komponenten]


def grenzen(wurzel):
    """Die Grenzen aus werkbank.toml, Tabelle [stresstest]: abfall_prozent (über 0 bis 100), geteilt_gb (über 0 bis
    1000) und hwinfo (Pfad zur CSV von HWiNFO64, leer heißt ohne); was fehlt, aus VORGABE, ebenso ohne Datei oder
    Tabelle. Ein anderer Name, ein falscher Typ oder ein Wert außerhalb ist ein Fehler."""
    pfad = Path(wurzel) / "werkbank.toml"
    if not pfad.exists():
        return dict(VORGABE)
    try:
        tabelle = tomllib.loads(pfad.read_text(encoding="utf-8-sig")).get("stresstest", {})
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as fehler:
        raise StresstestFalsch(f"werkbank.toml nicht lesbar: {fehler}")
    if not isinstance(tabelle, dict):
        raise StresstestFalsch("werkbank.toml: stresstest ist keine Tabelle")
    ergebnis = dict(VORGABE)
    for name, wert in tabelle.items():
        if name not in VORGABE:
            raise StresstestFalsch(f"werkbank.toml [stresstest]: unbekannt: {name}")
        if name == "hwinfo":
            if not isinstance(wert, str):
                raise StresstestFalsch("werkbank.toml [stresstest]: hwinfo ist kein Text")
        else:
            oben = 100 if name == "abfall_prozent" else 1000
            if isinstance(wert, bool) or not isinstance(wert, (int, float)) or not 0 < wert <= oben:
                raise StresstestFalsch(f"werkbank.toml [stresstest]: {name} = {wert!r}, erlaubt über 0 bis {oben}")
        ergebnis[name] = wert
    return ergebnis


PYTHON_LANGSAM_S = 0.3


def lm_studio_version():
    """Die Version von LM Studio aus resources/app/package.json unter LOCALAPPDATA/Programs/LM Studio (Windows);
    sonst unbekannt."""
    paket = (Path(os.environ.get("LOCALAPPDATA") or "-") / "Programs" / "LM Studio" / "resources" / "app"
             / "package.json")
    try:
        return str(json.loads(paket.read_text(encoding="utf-8"))["version"])
    except (OSError, ValueError, KeyError, TypeError):
        return "unbekannt"


def lage():
    """Die Lage vorab, ohne Last, als Liste (Prüfung, Wert, Hinweis): ob ein Werkbank-Lauf die Sperre hält, ob die
    AMD-Software läuft (nur Windows), freier Grafikspeicher (nvidia-smi), Version von LM Studio und wie lange ein
    Python-Start dauert (Mittel aus drei, ab PYTHON_LANGSAM_S ein Hinweis)."""
    zeilen = []
    sperre = lmsteuerung._sperre_nehmen(lmsteuerung.sperrdatei())
    if sperre is None:
        zeilen.append(("Werkbank-Lauf", "läuft", "erst nach seinem Ende starten"))
    else:
        lmsteuerung._sperre_geben(sperre)
        zeilen.append(("Werkbank-Lauf", "keiner", ""))
    if messkern.WINDOWS:
        try:
            r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq RadeonSoftware.exe", "/NH"], capture_output=True,
                               text=True, errors="replace", timeout=60)
            amd = "radeonsoftware.exe" in r.stdout.lower()
        except (OSError, subprocess.SubprocessError):
            amd = None
        wert = "nicht geprüft" if amd is None else "läuft" if amd else "läuft nicht"
        zeilen.append(("AMD-Software", wert,
                       "Python startet langsam; beenden: Stop-Process -Name RadeonSoftware, cncmd" if amd else ""))
    probe = messkern.einmal()
    if probe is None or probe["speicher"] is None or probe["speicher_gesamt"] is None:
        zeilen.append(("Grafikspeicher frei", "nicht gemessen", "nvidia-smi fehlt oder meldet nichts"))
    else:
        frei = probe["speicher_gesamt"] - probe["speicher"]
        zeilen.append(("Grafikspeicher frei", f"{frei:.0f} von {probe['speicher_gesamt']:.0f} MiB", ""))
    zeilen.append(("LM Studio", lm_studio_version(), ""))
    dauer = []
    for _ in range(3):
        start = time.monotonic()
        subprocess.run([sys.executable, "-I", "-c", "pass"], capture_output=True)
        dauer.append(time.monotonic() - start)
    mittel = sum(dauer) / len(dauer)
    zeilen.append(("Python-Start", f"{mittel:.2f} s",
                   "langsam; läuft die AMD-Software?" if mittel >= PYTHON_LANGSAM_S else ""))
    return zeilen


def lage_text(zeilen):
    """Die Lage als Tabelle in Markdown."""
    return "| Prüfung | Wert | Hinweis |\n|---|---|---|\n" + "".join(f"| {p} | {w} | {h} |\n" for p, w, h in zeilen)


def hwinfo_lage(pfad):
    """Die Zeile der Lage zum Protokoll von HWiNFO64 (K28, Lücke aus K27) als (Prüfung, Wert, Hinweis): ohne Pfad
    nicht eingerichtet, mit dem Hinweis auf werkbank.toml; liegt am Pfad eine Datei, liegt am Pfad mit ihrer Größe
    in Byte; sonst fehlt, mit dem Hinweis auf Logging Start nach diesem Pfad."""
    if not pfad:
        return ("HWiNFO-Protokoll", "nicht eingerichtet", "werkbank.toml [stresstest] hwinfo")
    groesse = hwinfo.groesse(pfad) if Path(pfad).is_file() else None
    if groesse is None:
        return ("HWiNFO-Protokoll", "fehlt", f"in HWiNFO64 Logging Start nach {pfad}")
    return ("HWiNFO-Protokoll", f"liegt am Pfad ({groesse} Byte)", "")


TEMPO = (("einlesen", "prompt_token", "einlesen_s"), ("schreiben", "ausgabe_token", "erzeugen_s"))


def _abfall(werte):
    """Abfall in Prozent vom Median des ersten zum Median des letzten Drittels, je mindestens ein Wert; None unter
    zwei Werten oder bei einem Anfang ohne Tempo."""
    if len(werte) < 2:
        return None
    n = max(1, len(werte) // 3)
    anfang, ende = statistics.median(werte[:n]), statistics.median(werte[-n:])
    return round(100 * (1 - ende / anfang), 1) if anfang > 0 else None


def _tempo(eintraege, menge, zeit):
    """Je Eintrag menge geteilt durch zeit, nur wo beide Zahlen sind und zeit über 0 liegt."""
    return [e[menge] / e[zeit] for e in eintraege
            if isinstance(e.get(menge), (int, float)) and isinstance(e.get(zeit), (int, float)) and e[zeit] > 0]


def pruefe_karte(phase, anfragen, fehler, grenze):
    """Die Prüfungen der Anfragen einer Phase: je Modell Tempo beim Einlesen und Schreiben in Token je Sekunde (rot
    bei einem Abfall über grenze Prozent im Lauf; liefert _abfall None, heißt der Grund kein Abfall messbar),
    Antworten (nie rot: unbrauchbare nur als Hinweis mit Anteil, K28) und Fehler (rot bei jedem aus fehler oder den
    Anfragen, auch wenn keine Anfrage lief). Liefert (Prüfungen, Kennzahlen): prüfungen als Liste (Phase, Prüfung,
    rot, Grund), Kennzahlen als dict Name zu Median, etwa karte.schreiben.Turbo."""
    pruefungen, kennzahlen = [], {}
    for modell in dict.fromkeys(a["modell"] for a in anfragen):
        eigene = [a for a in anfragen if a["modell"] == modell]
        for art, menge, zeit in TEMPO:
            werte = _tempo(eigene, menge, zeit)
            if not werte:
                continue
            name = f"{phase}.{art}.{kurzname(modell)}"
            kennzahlen[name] = round(statistics.median(werte), 1)
            abfall = _abfall(werte)
            text = "kein Abfall messbar" if abfall is None else f"Abfall im Lauf {abfall} %"
            pruefungen.append((phase, f"Tempo {art} {kurzname(modell)}", abfall is not None and abfall > grenze,
                               f"{kennzahlen[name]} Token/s, {text}"))
    unbrauchbar = [a["unbrauchbar"] for a in anfragen if a["unbrauchbar"]]
    grund = f"{len(unbrauchbar)} von {len(anfragen)} unbrauchbar"
    if unbrauchbar:
        grund += f" ({round(100 * len(unbrauchbar) / len(anfragen))} %), nur Hinweis: {unbrauchbar[0]}"
    pruefungen.append((phase, "Antworten", False, grund))
    alle = list(fehler) + [a["fehler"] for a in anfragen if a["fehler"]]
    if not anfragen and not alle:
        alle = ["keine Anfrage gelaufen"]
    pruefungen.append((phase, "Fehler", bool(alle), alle[0] if alle else "keine"))
    return pruefungen, kennzahlen


def pruefe_messkern(phase, proben, von, bis):
    """Die Prüfungen der Karte zwischen von und bis aus den Proben des Messkerns: Hitze und Strombremse, je rot ab
    einer Probe; die Leistungsgrenze nie rot, ab einer Probe mit Anteil als Hinweis (K28: unter Volllast normal).
    Ohne Proben eine Prüfung Messkern, nicht gemessen (rot ist None). Liefert (Prüfungen, messkern.zusammenfassen)."""
    s = messkern.zusammenfassen(proben, von, bis)
    if not s["anzahl"]:
        return [(phase, "Messkern", None, "keine Proben von nvidia-smi")], s
    pruefungen = [(phase, name, s[schluessel] > 0, f"{s[schluessel]} von {s['anzahl']} Proben")
                  for name, schluessel in (("Hitze", "hitze"), ("Strombremse", "strombremse"))]
    grund = f"{s['leistungsgrenze']} von {s['anzahl']} Proben"
    if s["leistungsgrenze"]:
        grund += f" ({round(100 * s['leistungsgrenze'] / s['anzahl'])} %), nur Hinweis"
    pruefungen.append((phase, "Leistungsgrenze", False, grund))
    return pruefungen, s


def pruefe_auslagern(phase, proben, von, bis, geteilt_gb):
    """Auslagern zwischen von und bis aus den Proben (Zeit, messkern.auslagern): rot, wenn der geteilte Grafikspeicher
    des Modells geteilt_gb erreicht; dazu die Kerne des Modells aus der Rechenzeit zwischen erster und letzter Probe
    desselben Prozesses. Ohne Proben nicht gemessen (rot ist None)."""
    teil = [(t, p) for t, p in proben if von <= t <= bis and p]
    if not teil:
        return [(phase, "Auslagern", None, "nicht gemessen")]
    geteilt = max(p["geteilt"] for _, p in teil) / (1 << 30)
    (t0, a), (t1, b) = teil[0], teil[-1]
    kerne = (b["cpu_ms"] - a["cpu_ms"]) / 1000 / (t1 - t0) if a["pid"] == b["pid"] and t1 > t0 else None
    text = f"geteilt bis {geteilt:.2f} GB" + ("" if kerne is None else f", {kerne:.1f} Kerne")
    return [(phase, "Auslagern", geteilt >= geteilt_gb, text)]


LAST = (("rechnen", 1, "Ketten/s"), ("speicher", 1 << 30, "GB/s"))


def pruefe_last(phase, meldungen, grenze):
    """Die Prüfungen der Lastprozesse einer Phase: je art aus LAST Tempo je Prozess (rechnen in Ketten je Sekunde,
    speicher in GB je Sekunde, die Meldungen nach Beginn geordnet), rot bei einem Abfall über grenze Prozent im Lauf,
    und Fehler, rot ab einem; jeder Absturz ist rot. Liefert (Prüfungen, Kennzahlen) wie pruefe_karte, etwa
    prozessor.rechnen."""
    pruefungen, kennzahlen = [], {}
    for art, teiler, einheit in LAST:
        eigene = sorted((m for m in meldungen if m["art"] == art), key=lambda m: m["von"])
        if not eigene:
            continue
        werte = [m["menge"] / teiler / (m["bis"] - m["von"]) for m in eigene if m["bis"] > m["von"]]
        if werte:
            name = f"{phase}.{art}"
            kennzahlen[name] = round(statistics.median(werte), 2)
            abfall = _abfall(werte)
            text = "-" if abfall is None else abfall
            pruefungen.append((phase, f"Tempo {art}", abfall is not None and abfall > grenze,
                               f"{kennzahlen[name]} {einheit} je Prozess, Abfall im Lauf {text} %"))
        falsch = sum(m["fehler"] for m in eigene)
        pruefungen.append((phase, f"Fehler {art}", falsch > 0, f"{falsch} falsch"))
    abstuerze = sum(1 for m in meldungen if m["art"] == "absturz")
    if abstuerze:
        pruefungen.append((phase, "Absturz", True, f"{abstuerze} Prozess(e) endeten mit einem Fehler"))
    return pruefungen, kennzahlen


def pruefe_platte(phase, ergebnis):
    """Die Prüfung der Platte aus last.platte (schreiben, lesen, fehler): rot ab einem Fehler; der Grund nennt
    Schreiben und Lesen in MB je Sekunde, Lesen meist aus dem Zwischenspeicher. Liefert (Prüfungen, Kennzahlen):
    ohne Fehler platte_schreiben und platte_lesen, etwa platte.platte_schreiben, mit Fehler keine."""
    schreiben, lesen, fehler = ergebnis
    s, l = round(schreiben / 1e6, 1), round(lesen / 1e6, 1)
    kennzahlen = {} if fehler else {f"{phase}.platte_schreiben": s, f"{phase}.platte_lesen": l}
    grund = (fehler[0] if fehler else "keine") + (f"; schreiben {s} MB/s, lesen {l} MB/s"
                                                   " (meist aus dem Zwischenspeicher)")
    return [(phase, "Fehler Platte", bool(fehler), grund)], kennzahlen


def pruefe_hwinfo(pfad, ab):
    """Die Prüfungen aus dem HWiNFO-Protokoll ab Byte ab (hwinfo.lies, hwinfo.pruefen): je Eintrag aus rot eine rote
    Prüfung, sonst eine grüne mit der Zahl der Zeilen. Ohne Pfad, ohne Datei beim Start oder ohne neue Zeilen eine
    Prüfung HWiNFO, nicht gemessen (rot ist None). Liefert (Prüfungen, Befund aus hwinfo.pruefen oder None)."""
    if not pfad:
        return [("lauf", "HWiNFO", None, "nicht eingerichtet (werkbank.toml [stresstest] hwinfo)")], None
    if ab is None:
        return [("lauf", "HWiNFO", None, f"kein Protokoll beim Start: {pfad} (Logging Start?)")], None
    kopf, zeilen = hwinfo.lies(pfad, ab)
    if not zeilen:
        return [("lauf", "HWiNFO", None, f"keine neuen Zeilen in {pfad} (Logging Start?)")], None
    befund = hwinfo.pruefen(kopf, zeilen)
    if befund["rot"]:
        return [("lauf", "HWiNFO", True, text) for text in befund["rot"]], befund
    return [("lauf", "HWiNFO", False, f"{len(zeilen)} Zeilen, kein Drosseln, keine Warnung, kein Fehler")], befund


NUR_HINWEIS = ("platte_schreiben", "platte_lesen")  # K29 (Lücke aus K28): das Plattentempo streut über die Grenze


KARTENWERTE = ("einlesen", "schreiben")  # K31: das Tempo des Modells hängt an der Karte


def vergleich(kennzahlen, verlauf, grenze, karte=None):
    """Je Kennzahl der Vergleich mit dem ersten früheren Lauf, der sie hat (Maßstab der Maschine), und dem letzten:
    Liste (Name, jetzt, erster, letzter, rot). Ein Kartenwert, dessen zweiter Teil im Namen in KARTENWERTE steht,
    zählt nur gegen Läufe mit derselben karte im Verlauf (K31); ein Lauf ohne karte zählt als None. rot ist True,
    wenn jetzt mehr als grenze Prozent unter dem ersten liegt, nie bei einer Kennzahl, deren Name auf einen Eintrag
    aus NUR_HINWEIS endet (K29: das zeigt hinweise); ohne früheren Wert sind erster und letzter None, und rot ist
    None."""
    zeilen = []
    for name, jetzt in kennzahlen.items():
        teile = name.split(".")
        kartenwert = len(teile) > 1 and teile[1] in KARTENWERTE
        frueher = [e["kennzahlen"][name] for e in verlauf
                   if isinstance(e, dict) and isinstance(e.get("kennzahlen"), dict)
                   and (not kartenwert or e.get("karte") == karte)
                   and not isinstance(e["kennzahlen"].get(name), bool)
                   and isinstance(e["kennzahlen"].get(name), (int, float))]
        if not frueher:
            zeilen.append((name, jetzt, None, None, None))
            continue
        erster, letzter = frueher[0], frueher[-1]
        rot = name.rsplit(".", 1)[-1] not in NUR_HINWEIS and erster > 0 and jetzt < erster * (1 - grenze / 100)
        zeilen.append((name, jetzt, erster, letzter, rot))
    return zeilen


def hinweise(vergleiche, grenze):
    """Je Kennzahl aus vergleiche, deren Name auf einen Eintrag aus NUR_HINWEIS endet und deren Wert mehr als grenze
    Prozent unter dem ersten Lauf liegt, eine Prüfung (vergleich, Plattentempo, False, Grund) (K29, Lücke aus K28):
    nie rot; der Grund nennt Name, Wert, Anteil und ersten Lauf in MB je Sekunde und nur Hinweis."""
    pruefungen = []
    for name, jetzt, erster, _letzter, _rot in vergleiche:
        if name.rsplit(".", 1)[-1] in NUR_HINWEIS and erster and jetzt < erster * (1 - grenze / 100):
            anteil = round(100 * (1 - jetzt / erster), 1)
            pruefungen.append(("vergleich", "Plattentempo", False,
                               f"{name} {jetzt} MB/s, {anteil} % unter dem ersten Lauf ({erster} MB/s), nur Hinweis"))
    return pruefungen


def verlauf_pfad():
    """Der Verlauf der Maschine, eine Zeile JSON je Lauf: WERKBANK_VERLAUF, Vorgabe ~/.werkbank/stresstest.jsonl (im
    Kit unter WERKBANK_HEIM, Welle S5d)."""
    return Path(os.environ.get("WERKBANK_VERLAUF") or kitpfade.heim() / "stresstest.jsonl")


def verlauf_lesen():
    """Die früheren Läufe in ihrer Folge; eine Zeile, die kein JSON-Objekt ist, zählt nicht. Ohne Datei leer."""
    try:
        text = verlauf_pfad().read_text(encoding="utf-8")
    except OSError:
        return []
    laeufe = []
    for zeile in text.splitlines():
        try:
            eintrag = json.loads(zeile)
        except ValueError:
            continue
        if isinstance(eintrag, dict):
            laeufe.append(eintrag)
    return laeufe


def verlauf_schreiben(eintrag):
    """Hängt eintrag als eine Zeile JSON an den Verlauf und legt den Ordner an."""
    pfad = verlauf_pfad()
    pfad.parent.mkdir(parents=True, exist_ok=True)
    with open(pfad, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(eintrag, ensure_ascii=False) + "\n")


def _w(wert):
    return "-" if wert is None else wert


def _urteil(rot, ohne="nicht gemessen"):
    return ohne if rot is None else "rot" if rot else "grün"


def bericht(kopf, pruefungen, vergleiche, karten, befund):
    """Der Bericht in Markdown: Titel mit GRÜN oder ROT, dann Komponenten, Minuten und Maßstab aus kopf; darunter die
    Karte aus kopf und der Maßstab ihrer Kartenwerte, der erste Lauf derselben Karte (K31; ohne karte unbekannt);
    Lage; Urteil je Prüfung, die roten zuerst; Kennzahlen jetzt, erster und letzter Lauf; die Karte je Phase aus dem
    Messkern; Temperaturen aus HWiNFO, wenn befund da ist. ROT heißt: eine Prüfung oder ein Vergleich ist rot."""
    rot = any(p[2] for p in pruefungen) or any(v[4] for v in vergleiche)
    massstab = f"erster Lauf {kopf['erster']}" if kopf["erster"] else "dieser Lauf ist der erste"
    massstab_karte = (f"erster Lauf dieser Karte {kopf['erster_karte']}" if kopf.get("erster_karte")
                      else "dieser Lauf ist der erste dieser Karte")
    teile = [f"# Stresstest {kopf['zeit']}: {'ROT' if rot else 'GRÜN'}\n\n",
             f"Komponenten: {', '.join(kopf['komponenten'])}; {kopf['minuten']} Minuten; Maßstab: {massstab}\n\n",
             f"Karte: {kopf.get('karte') or 'unbekannt'}; Maßstab der Kartenwerte: {massstab_karte}\n\n",
             "## Lage\n\n", lage_text(kopf["lage"]),
             "\n## Urteil\n\n| Phase | Prüfung | Urteil | Grund |\n|---|---|---|---|\n"]
    for ph, name, r, grund in sorted(pruefungen, key=lambda p: p[2] is not True):
        teile.append(f"| {ph} | {name} | {_urteil(r)} | {grund} |\n")
    teile.append("\n## Kennzahlen\n\n| Kennzahl | jetzt | erster Lauf | letzter Lauf | Urteil |\n"
                 "|---|---|---|---|---|\n")
    for name, jetzt, erster, letzter, r in vergleiche:
        teile.append(f"| {name} | {jetzt} | {_w(erster)} | {_w(letzter)} | {_urteil(r, 'kein Vergleich')} |\n")
    teile.append("\n## Karte\n\n| Phase | Proben | Auslastung % | Temperatur Spitze | Leistung Mittel / Spitze W "
                 "| Takt MHz |\n|---|---|---|---|---|---|\n")
    for ph, s in karten:
        teile.append(f"| {ph} | {s['anzahl']} | {_w(s['auslastung_mittel'])} | {_w(s['temperatur_spitze'])} | "
                     f"{_w(s['leistung_mittel'])} / {_w(s['leistung_spitze'])} | {_w(s['takt_mittel'])} |\n")
    teile.append("\nStrom: nur die Karte gemessen, der Rest der Maschine nicht.\n")
    if befund:
        teile.append("\n## HWiNFO\n\n| Sensor | Spitze °C |\n|---|---|\n")
        for name, wert in befund["temperaturen"]:
            teile.append(f"| {name} | {_w(wert)} |\n")
    return "".join(teile)


MODELLE = (MODELL_TURBO, MODELL_GROSS)


def phase(name, sekunden, sitzung, url):
    """Eine Phase nach Name: karte über kartenlast.karte mit MODELLE; prozessor je Kern ein Rechner und speicher je
    Kern ein Füller (last.last); platte über last.platte; misch alles zugleich: die Karte mit MODELLE[0] in einem
    Faden, die Platte in einem zweiten, dazu halb so viele Rechner wie Kerne und Füller für den Rest. Liefert ein
    dict mit name, von und bis (time.monotonic), anfragen, meldungen, platte (None ohne) und fehler."""
    von = time.monotonic()
    ergebnis = {"name": name, "anfragen": [], "meldungen": [], "platte": None, "fehler": []}
    kerne = os.cpu_count() or 2
    if name == "karte":
        ergebnis["anfragen"], _laden, ergebnis["fehler"] = kartenlast.karte(url, sitzung, sekunden, MODELLE)
    elif name == "prozessor":
        ergebnis["meldungen"] = last.last(sekunden, rechner=kerne)
    elif name == "speicher":
        ergebnis["meldungen"] = last.last(sekunden, fueller=kerne)
    elif name == "platte":
        ergebnis["platte"] = last.platte(sekunden)
    else:
        try:
            sitzung.modell(MODELLE[0])
        except lmsteuerung.LmStudioFehler as grund:
            ergebnis["fehler"].append(f"{MODELLE[0]}: {grund}")
        karte, platte = [], []
        faden_fehler = []

        def _platte_faden():
            try:
                platte.append(last.platte(sekunden))
            except Exception as e:
                faden_fehler.append(e)

        def _karte_faden():
            try:
                karte.extend(kartenlast.anfragen(url, MODELLE[0], sekunden))
            except Exception as e:
                faden_fehler.append(e)

        faeden = [threading.Thread(target=_platte_faden, daemon=True)]
        if not ergebnis["fehler"]:
            faeden.append(threading.Thread(target=_karte_faden, daemon=True))
        for f in faeden:
            f.start()
        ergebnis["meldungen"] = last.last(sekunden, rechner=kerne // 2, fueller=kerne - kerne // 2)
        for f in faeden:
            f.join()
        if faden_fehler:
            raise faden_fehler[0]
        ergebnis["anfragen"] = karte
        ergebnis["platte"] = platte[0] if platte else None
    ergebnis["von"], ergebnis["bis"] = von, time.monotonic()
    return ergebnis


def fenster(wurzel):
    """stresstest fenster (K27): entlädt mit dem Schlussbefehl die Modelle der Werkbank, hält die Sperre und startet
    pruefstand/fenster.py mit dem Python aus pruefstand/.venv, ohne Umleitung (Strg+C entlädt dort selbst). Liefert
    (Exit-Code des Skripts, Meldung mit dem neuesten Ergebnis unter pruefstand/ergebnisse/); fehlt der Prüfstand:
    (3, Grund); ist die Sperre belegt: (4, Grund). Die Werkbank des Kits bringt den Prüfstand nicht mit (Entscheid
    des Owners vor Welle S5d: Die Messung braucht das Python-Paket von LM Studio, Windows und ein festes Modell und
    bleibt in `Feld H`); ein Projekt mit eigenem Prüfstand fährt sie wie bisher."""
    wurzel = Path(wurzel)
    skript = wurzel / "pruefstand" / "fenster.py"
    python = wurzel / "pruefstand" / ".venv" / ("Scripts/python.exe" if messkern.WINDOWS else "bin/python")
    if not skript.is_file() or not python.is_file():
        return 3, (f"Fenster messen braucht {skript} und {python}; in diesem Projekt fehlt der Prüfstand. "
                   "Die Werkbank des Kits bringt ihn nicht mit: Die Messung braucht das Python-Paket von LM Studio, "
                   "Windows und ein festes Modell (Kit-BL-383)")
    lmsteuerung.schluss()
    sperre = lmsteuerung._sperre_nehmen(lmsteuerung.sperrdatei())
    if sperre is None:
        return 4, "ein anderer Werkbank-Lauf nutzt LM Studio; danach erneut starten"
    try:
        code = subprocess.run([str(python), "-I", str(skript)], cwd=str(wurzel)).returncode
    finally:
        lmsteuerung._sperre_geben(sperre)
    ergebnisse = sorted((wurzel / "pruefstand" / "ergebnisse").glob("fenster-*.md"))
    return code, f"Fenster messen: Exit {code}, Ergebnis {ergebnisse[-1] if ergebnisse else 'keins'}"


AUSLAGERN_S = 30
LAST_VERSION = 2  # K29 (Lücke aus K28): steigt, wenn eine Kaskade die Last ändert; 2 seit K28


def lauf(wurzel, namen, minuten=MINUTEN):
    """Ein Stresstest (K27): lage oder fenster allein; sonst die Lage, dann die Phasen nach zeitplan unter einer
    Sitzung, mit dem Messkern und alle AUSLAGERN_S Sekunden einer Probe zum Auslagern im Hintergrund. Danach die
    Prüfungen, der Vergleich mit dem Verlauf, der Bericht unter <Notizordner>/stresstest/ und eine Zeile im Verlauf.
    Die Lage endet mit hwinfo_lage, auch bei lage allein, und steht vor der Last auf stdout (K28, Lücke aus K27).
    Verglichen wird nur mit früheren Läufen, deren Zeile im Verlauf unter last die LAST_VERSION trägt; die Zeile
    dieses Laufs trägt sie auch. Kopf und Zeile tragen die Karte aus messkern.karte_name, Kartenwerte zählen nur
    gegen Läufe derselben Karte, und erster_karte im Kopf ist der erste von ihnen (K31). Ein Plattentempo unter dem
    ersten Lauf steht nur als Hinweis im Urteil (hinweise; K29, Lücken aus K28). Liefert (code, meldung): 0 grün, 6
    rot. Wirft StresstestFalsch, auch bei Minuten außerhalb von über 0 bis 600, lmsteuerung.LmStudioFehler und
    OSError (Platte, Bericht, Verlauf)."""
    komponenten = auswahl(namen)
    if komponenten == ["lage"]:
        text = lage_text(lage() + [hwinfo_lage(grenzen(wurzel)["hwinfo"])])
        return 0, text
    if komponenten == ["fenster"]:
        return fenster(wurzel)
    if isinstance(minuten, bool) or not isinstance(minuten, (int, float)) or not 0 < minuten <= 600:
        raise StresstestFalsch(f"--minuten {minuten!r}: erlaubt über 0 bis 600")
    if lmsteuerung.HOSTER != "lmstudio":  # Welle S30: die Last auf der Karte kommt über lms
        raise StresstestFalsch(f"stresstest lädt über lms und braucht LM Studio als Hoster, eingestellt ist "
                               f"{lmsteuerung.HOSTER_NAME} (werkbank.py einstellen)")
    g = grenzen(wurzel)
    kopf = {"zeit": datetime.now().astimezone().isoformat(timespec="seconds"), "komponenten": komponenten,
            "minuten": minuten, "lage": lage() + [hwinfo_lage(g["hwinfo"])], "karte": messkern.karte_name()}
    print("Lage vor der Last:\n" + lage_text(kopf["lage"]), flush=True)
    ab = hwinfo.groesse(g["hwinfo"]) if g["hwinfo"] and Path(g["hwinfo"]).is_file() else None
    url = os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL
    phasen, ausgelagert, halt = [], [], threading.Event()

    def proben_auslagern():
        while not halt.is_set():
            ausgelagert.append((time.monotonic(), messkern.auslagern()))
            halt.wait(AUSLAGERN_S)

    with lmsteuerung.Sitzung(url=url) as sitzung, messkern.Karte() as mess:
        threading.Thread(target=proben_auslagern, daemon=True).start()
        try:
            for name, sekunden in zeitplan(komponenten, minuten):
                phasen.append(phase(name, sekunden, sitzung, url))
        finally:
            halt.set()
    pruefungen, kennzahlen, karten = [], {}, []
    for p in phasen:
        if p["name"] in ("karte", "misch"):
            neu, zahlen = pruefe_karte(p["name"], p["anfragen"], p["fehler"], g["abfall_prozent"])
            pruefungen += neu
            kennzahlen.update(zahlen)
            neu, s = pruefe_messkern(p["name"], mess.proben, p["von"], p["bis"])
            pruefungen += neu
            karten.append((p["name"], s))
            pruefungen += pruefe_auslagern(p["name"], ausgelagert, p["von"], p["bis"], g["geteilt_gb"])
        if p["meldungen"]:
            neu, zahlen = pruefe_last(p["name"], p["meldungen"], g["abfall_prozent"])
            pruefungen += neu
            kennzahlen.update(zahlen)
        if p["platte"] is not None:
            neu, zahlen = pruefe_platte(p["name"], p["platte"])
            pruefungen += neu
            kennzahlen.update(zahlen)
    neu, befund = pruefe_hwinfo(g["hwinfo"], ab)
    pruefungen += neu
    verlauf = [e for e in verlauf_lesen() if e.get("last") == LAST_VERSION]
    vergleiche = vergleich(kennzahlen, verlauf, g["abfall_prozent"], kopf["karte"])
    pruefungen += hinweise(vergleiche, g["abfall_prozent"])
    kopf["erster"] = verlauf[0].get("zeit") if verlauf else None
    kopf["erster_karte"] = next((e.get("zeit") for e in verlauf if e.get("karte") == kopf["karte"]), None)
    text = bericht(kopf, pruefungen, vergleiche, karten, befund)
    rot = any(p[2] for p in pruefungen) or any(v[4] for v in vergleiche)
    ordner = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "stresstest"
    ordner.mkdir(parents=True, exist_ok=True)
    pfad = ordner / f"{datetime.now():%Y%m%d-%H%M%S}.md"
    pfad.write_text(text, encoding="utf-8", newline="\n")
    verlauf_schreiben({"zeit": kopf["zeit"], "last": LAST_VERSION, "komponenten": komponenten, "minuten": minuten,
                       "rot": rot, "kennzahlen": kennzahlen, "karte": kopf["karte"]})
    return (6 if rot else 0), f"Stresstest {'rot' if rot else 'grün'}: {pfad}"
