"""Stichprobe, Messlauf und Auswertung (Stufe 5)."""
import hashlib
import json
import os
import re
import statistics
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import aufgabe as modell
import bauauftrag
import kitpfade
import sieb

PROJEKT = Path(__file__).resolve().parent.parent  # der Ordner der Werkbank (in `Feld H` die Wurzel des Projekts)
BERICHT = re.compile(r"^werkbank: bau: Bericht: (.+)$", flags=re.M)


class Eingabe(Exception):
    """Exit 2: eine Datei fehlt oder ist kaputt; der Text nennt Datei und Zeile."""


def lies_json(pfad, was):
    try:
        return json.loads(Path(pfad).read_text(encoding="utf-8"))
    except OSError as fehler:
        raise Eingabe(f"{was} {pfad} nicht lesbar ({fehler.strerror})") from None
    except ValueError as fehler:
        raise Eingabe(f"{was} {pfad}: kein gültiges JSON ({fehler})") from None


def lies_messlauf(pfad, fehlt_ok):
    """Zeilen der Messlauf-Datei; eine Zeile ohne gültiges JSON ist Exit 2 mit der Zeilennummer."""
    pfad = Path(pfad)
    if not pfad.exists():
        if fehlt_ok:
            return []
        raise Eingabe(f"Messlauf {pfad} nicht gefunden")
    zeilen = []
    for nummer, text in enumerate(pfad.read_text(encoding="utf-8").split("\n"), 1):
        if not text.strip():
            continue
        try:
            eintrag = json.loads(text)
        except ValueError as fehler:
            raise Eingabe(f"{pfad} Zeile {nummer}: kein gültiges JSON ({fehler})") from None
        if not isinstance(eintrag, dict):
            raise Eingabe(f"{pfad} Zeile {nummer}: kein JSON-Objekt")
        if not all(isinstance(eintrag.get(f), (str, int, type(None))) for f in ("benchmark", "name", "lauf")):
            raise Eingabe(f"{pfad} Zeile {nummer}: 'benchmark', 'name' und 'lauf' müssen Text bzw. Zahl sein")
        zeilen.append(eintrag)
    return zeilen


def _pruefe_aufgaben(daten, pfad, was):
    """Jeder Eintrag ein Objekt mit Text in `benchmark` und `name`; sonst Exit 2 mit Datei und Nummer."""
    if not isinstance(daten, dict) or not isinstance(daten.get("aufgaben"), list):
        raise Eingabe(f"{was} {pfad}: Feld 'aufgaben' fehlt")
    for nummer, e in enumerate(daten["aufgaben"], 1):
        if not (isinstance(e, dict) and isinstance(e.get("benchmark"), str) and isinstance(e.get("name"), str)):
            raise Eingabe(f"{was} {pfad}: Eintrag {nummer} ist kein Objekt mit Text in 'benchmark' und 'name'")
    return daten["aufgaben"]


def lies_stichprobe(pfad):
    aufgaben = _pruefe_aufgaben(lies_json(pfad, "Stichprobe"), pfad, "Stichprobe")
    erlaubt = (bauauftrag.MODELL_TURBO, bauauftrag.MODELL_GROSS)
    for nummer, e in enumerate(aufgaben, 1):
        m = e.get("modell")
        if m is not None and not (isinstance(m, str) and m in erlaubt):
            raise Eingabe(f"Stichprobe {pfad}: Eintrag {nummer}: 'modell' muss fehlen oder eines von "
                          f"{', '.join(erlaubt)} sein")
    return aufgaben


# --- Stichprobe -----------------------------------------------------------------------------------

def _sha(a):
    return hashlib.sha256(f"{a['benchmark']}/{a['name']}".encode()).hexdigest()


def stichprobe(sieb_datei, ziel, anzahl):
    daten = lies_json(sieb_datei, "Sieb")
    _pruefe_aufgaben(daten, sieb_datei, "Sieb")
    je_benchmark = {}
    for a in daten["aufgaben"]:
        liste = je_benchmark.setdefault(a["benchmark"], [])
        if a.get("tauglich"):
            liste.append(a)
    gewaehlt, zeilen = [], []
    for name, tauglich in je_benchmark.items():
        gruppen = {}
        for a in tauglich:
            gruppen.setdefault(a.get("teil") or "", []).append(a)
        folgen = [sorted(gruppen[t], key=_sha) for t in sorted(gruppen)]
        genommen = []
        for runde in range(max((len(f) for f in folgen), default=0)):
            for f in folgen:
                if runde < len(f) and len(genommen) < anzahl:
                    genommen.append(f[runde])
        for a in genommen:
            eintrag = {k: a.get(k) for k in ("benchmark", "name", "art", "teil")}
            if isinstance(a.get("token"), int):
                eintrag["modell"] = bauauftrag.modell_fuer_token(a["token"])
            gewaehlt.append(eintrag)
        zeilen.append(f"{name}: {len(genommen)} von {len(tauglich)} tauglichen")
    try:
        stand = subprocess.run(["git", "-C", str(PROJEKT), "rev-parse", "--short", "HEAD"], capture_output=True,
                               text=True).stdout.strip() or "unbekannt"
    except OSError:
        stand = "unbekannt"
    inhalt = {"stand": stand, "zeit": datetime.now().astimezone().isoformat(timespec="seconds"),
              "sieb": str(sieb_datei), "anzahl": anzahl, "aufgaben": gewaehlt}
    ziel = Path(ziel)
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(json.dumps(inhalt, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return zeilen


# --- Messlauf -------------------------------------------------------------------------------------

def _summe(zeilen, feld):
    return sum(z.get(feld) or 0 for z in zeilen)


def _lauf_umgebung(notizen, sperre, extra):
    # Im Kit ohne die Ordner des Projekts (Welle S5d): Die Aufgabe ist ein eigenes Repo mit src/, tests/, plans/.
    env = {k: v for k, v in kitpfade.ohne_projekt(os.environ).items()
           if k.upper() not in ("PYTHONPATH", "WERKBANK_NOTIZEN", "WERKBANK_SPERRE")}
    env.update(WERKBANK_NOTIZEN=str(notizen), WERKBANK_SPERRE=str(sperre), PYTHONIOENCODING="utf-8:replace")
    env.update({k: str(v) for k, v in extra.items()})
    return env


def _antworten(zeilen, art):
    """Wie viele Versuche in zeilen, dem Protokoll des inneren bau, mit einer unbrauchbaren Antwort der Art art
    endeten (K28), etwa leere Antwort oder Antwort abgeschnitten: Ihr Grund nennt Antwort unbrauchbar und art."""
    return sum(1 for z in zeilen if isinstance(z.get("grund"), str) and "Antwort unbrauchbar" in z["grund"]
               and art in z["grund"])


def _ein_lauf(a, nummer, arbeit, env_extra):
    """Ein frisches Repo, ein `bau`; liefert (exit, stderr, Zeile ohne Identität) oder (exit, stderr, None) bei
    4/130. Die Zeile zählt mit _antworten auch leere und abgeschnittene Antworten (K28)."""
    import protokoll
    wurzel = arbeit / "messen" / a.benchmark / a.name
    repo, notizen = wurzel / f"lauf-{nummer}", wurzel / f"notizen-{nummer}"
    sieb._loeschen(repo)
    sieb._loeschen(notizen)
    modell.baue_repo(a, repo)
    start = time.monotonic()
    env = _lauf_umgebung(notizen, arbeit / "messen" / "bau.sperre", env_extra)
    code, _aus, err = sieb._bau(repo, env, False)
    sekunden = round(time.monotonic() - start, 1)
    if code in (4, 130):
        return code, err, None
    zeilen = [z for z in protokoll.lies(notizen) if z.get("art") == "bau"]
    bericht = BERICHT.search(err)
    return code, err, {
        "benchmark": a.benchmark, "name": a.name, "art": a.art, "teil": a.teil, "lauf": nummer, "exit": code,
        "sekunden": sekunden, "versuche": sum(1 for z in zeilen if z.get("versuch") is not None),
        "laden_s": round(_summe(zeilen, "laden_s"), 2), "einlesen_s": round(_summe(zeilen, "einlesen_s"), 2),
        "erzeugen_s": round(_summe(zeilen, "erzeugen_s"), 2), "prompt_token": _summe(zeilen, "prompt_token"),
        "ausgabe_token": _summe(zeilen, "ausgabe_token"), "denk_token": _summe(zeilen, "denk_token"),
        "leer": _antworten(zeilen, "leere Antwort"), "abgeschnitten": _antworten(zeilen, "Antwort abgeschnitten"),
        "commit": zeilen[-1].get("commit") if zeilen else None,
        "modell": zeilen[-1].get("modell") if zeilen else None,
        "bericht": bericht.group(1).strip() if bericht else None,
        "zeit": datetime.now().astimezone().isoformat(timespec="seconds")}


def _anhaengen(pfad, zeile):
    pfad = Path(pfad)
    pfad.parent.mkdir(parents=True, exist_ok=True)
    luecke = pfad.exists() and pfad.stat().st_size > 0 and not pfad.read_bytes().endswith(b"\n")
    with open(pfad, "a", encoding="utf-8", newline="\n") as f:
        f.write(("\n" if luecke else "") + json.dumps(zeile, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def _innen_uebernehmen(sitzung, sperre):
    """Übernimmt die Zustandsdatei des inneren bau neben sperre (K27, Lücke aus K26): jedes Modell darin unter
    geladen kommt zu sitzung.benutzt; jedes unter verdraengt, das nicht in sitzung.benutzt steht, kommt zu
    sitzung.zurueck (K28, Lücke aus K27); jedes je einmal. Die Sitzung schreibt ihre Zustandsdatei, die innere ist
    danach weg. So kennt der Schlussbefehl auch ein Modell, das ein inneres bau geladen hat, und lädt ein Modell
    zurück, das einem inneren bau weichen musste. Fehlt die innere Datei, bleibt alles, wie es ist; ist sie nicht
    lesbar oder nicht in Form, zählt sie als leer."""
    pfad = Path(sperre).with_suffix(".json")
    if not pfad.exists():
        return
    try:
        daten = json.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        daten = {}
    if not isinstance(daten, dict):
        daten = {}
    geladen, verdraengt = daten.get("geladen"), daten.get("verdraengt")
    for schluessel in geladen if isinstance(geladen, list) else []:
        if isinstance(schluessel, str) and schluessel not in sitzung.benutzt:
            sitzung.benutzt.append(schluessel)
    for schluessel in verdraengt if isinstance(verdraengt, list) else []:
        if isinstance(schluessel, str) and schluessel not in sitzung.benutzt and schluessel not in sitzung.zurueck:
            sitzung.zurueck.append(schluessel)
    sitzung._merken()
    pfad.unlink(missing_ok=True)


def messen(auswahl, aufgaben_von, messlauf, arbeit, laeufe, selbsttest, melde, ausgabe):
    """`auswahl`: Liste der Stichproben-Einträge; `aufgaben_von`: Name → geladene Aufgaben (nach Datenprüfung).
    Liefert den Exit-Code (0/1); 3, 4 und 130 als Ausnahme."""
    import lmsteuerung
    from modellwahl import MODELL_TURBO, MODELL_GROSS

    fertig = {(z.get("benchmark"), z.get("name"), z.get("lauf")) for z in lies_messlauf(messlauf, True)}
    gesamt = len(auswahl) * laeufe
    offen = [(n, e) for n in range(1, laeufe + 1) for e in auswahl if (e["benchmark"], e["name"], n) not in fertig]
    if not offen:
        ausgabe("[messen] nichts offen")
        return 0
    nach_name = {(b, a.name): a for b, liste in aufgaben_von.items() for a in liste}
    for _n, e in offen:
        if (e["benchmark"], e["name"]) not in nach_name:
            raise Eingabe(f"unbekannte Aufgabe {e['benchmark']}/{e['name']} in der Stichprobe")
    bereit = sum(1 for e in auswahl for n in range(1, laeufe + 1) if (e["benchmark"], e["name"], n) in fertig)

    extra = {}
    if selbsttest:
        sys.path.insert(0, str(PROJEKT / "tests"))
        from attrappe_server import Attrappe, stueck
        import bau as werkbank_bau
        lms = PROJEKT / "tests" / "attrappe_lms.py"
        zustand = arbeit / "selbsttest-lms.json"
        arbeit.mkdir(parents=True, exist_ok=True)
        zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}), encoding="utf-8")
        os.environ["ATTRAPPE_LMS_ZUSTAND"] = str(zustand)
        sitzung = lmsteuerung.Sitzung(url=lmsteuerung.VORGABE_URL, lms=str(lms), erreichbar_fn=lambda _u: True)
        extra.update(WERKBANK_LMS=lms, ATTRAPPE_LMS_ZUSTAND=zustand)
    else:
        sitzung = lmsteuerung.Sitzung(url=os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL)

    versagt = []
    with sitzung:
        if sitzung.vorher:
            raise modell.Datenfehler("in LM Studio ist schon ein Modell geladen: "
                                     + ", ".join(sorted(sitzung.vorher)) + "; erst entladen")
        gruppen = {}
        for n, e in offen:
            m = e.get("modell") or MODELL_TURBO
            gruppen.setdefault(m, []).append((n, e))
        for mod in [MODELL_TURBO, MODELL_GROSS]:
            if mod not in gruppen:
                continue
            sitzung.modell(mod)
            melde(f"[messen] sitzung modell={mod} offen={len(gruppen[mod])} selbsttest={int(selbsttest)}")
            for nummer, e in gruppen[mod]:
                a = nach_name[(e["benchmark"], e["name"])]
                if selbsttest:
                    antwort, marke = modell.muster_antwort(a)
                    if antwort is None:
                        versagt.append(f"{a.benchmark}/{a.name} Lauf {nummer}: Muster nicht darstellbar ({marke})")
                        continue
                    strom = [stueck({"content": antwort}), stueck({}, finish="stop"),
                             stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                                           "completion_tokens_details": {"reasoning_tokens": 0}}),
                             b"data: [DONE]\n\n"]
                    with Attrappe("drehbuch", drehbuch=[strom] * (werkbank_bau.VERSUCHE + 1)) as server:
                        code, err, zeile = _ein_lauf(a, nummer, arbeit, dict(extra, WERKBANK_URL=server.url))
                else:
                    code, err, zeile = _ein_lauf(a, nummer, arbeit, extra)
                _innen_uebernehmen(sitzung, arbeit / "messen" / "bau.sperre")
                if zeile is None:
                    if code == 130:
                        raise KeyboardInterrupt
                    raise lmsteuerung.LmStudioFehler(
                        f"bau endete mit Exit 4 ({a.benchmark}/{a.name} Lauf {nummer}): {sieb._letzte_zeile(err)}")
                _anhaengen(messlauf, zeile)
                bereit += 1
                ausgabe(f"[messen] {a.benchmark}/{a.name} Lauf {nummer}/{laeufe}: Exit {code}, "
                        f"{zeile['versuche']} Versuch(e), {zeile['sekunden']:.1f} s ({bereit}/{gesamt})")
                if selbsttest and code != 0:
                    versagt.append(f"{a.benchmark}/{a.name} Lauf {nummer}: Exit {code}: {sieb._letzte_zeile(err)}")
    if versagt:
        sys.stderr.write("messstand: messen: Selbsttest nicht grün:\n" + "\n".join("- " + v for v in versagt) + "\n")
        return 1
    return 0


# --- Auswertung -----------------------------------------------------------------------------------

def _prozent(g, n):
    return f"{g} von {n} ({round(100 * g / n)} %)" if n else "0 von 0 (– %)"


def auswerten(messlauf, auswahl, laeufe):
    zeilen = lies_messlauf(messlauf, False)
    paare = {}
    for z in zeilen:
        nummer = z.get("lauf")
        if isinstance(nummer, int) and 1 <= nummer <= laeufe:
            paare.setdefault((z.get("benchmark"), z.get("name"), nummer), z)
    benchmarks = {}
    for e in auswahl:
        benchmarks.setdefault(e["benchmark"], []).append(e)
    kopf = "| Benchmark | Aufgaben | Läufe | gelöst | 5/5 | 0/5 | Versuche (gelöst) | Sekunden (Median) |"
    aus = [kopf, "|" + "---|" * 8]
    teile = []
    offen = 0
    messfehler = []
    for name, liste in benchmarks.items():
        läufe = [paare[(name, e["name"], n)] for e in liste for n in range(1, laeufe + 1)
                 if (name, e["name"], n) in paare]
        offen += len(liste) * laeufe - len(läufe)
        gelöst = [z for z in läufe if z.get("exit") == 0]
        alle = keiner = 0
        for e in liste:
            reihe = [paare.get((name, e["name"], n)) for n in range(1, laeufe + 1)]
            if all(reihe):
                ok = sum(1 for z in reihe if z.get("exit") == 0)
                alle += ok == laeufe
                keiner += ok == 0
        versuche = f"{statistics.mean(z.get('versuche') or 0 for z in gelöst):.1f}" if gelöst else "–"
        median = f"{statistics.median(z.get('sekunden') or 0 for z in läufe):.1f}" if läufe else "–"
        aus.append(f"| {name} | {len(liste)} | {len(läufe)} | {_prozent(len(gelöst), len(läufe))} | {alle} | "
                   f"{keiner} | {versuche} | {median} |")
        if any(e.get("teil") for e in liste):
            for teil in sorted({e.get("teil") or "" for e in liste}):
                mit = [z for e in liste if (e.get("teil") or "") == teil for n in range(1, laeufe + 1)
                       for z in [paare.get((name, e["name"], n))] if z]
                teile.append(f"| {name} | {teil} | {len(mit)} | {_prozent(sum(1 for z in mit if z.get('exit') == 0), len(mit))} |")
        messfehler += [f"- {name}/{z['name']} Lauf {z['lauf']}: Exit {z.get('exit')}"
                       for z in läufe if z.get("exit") not in (0, 6)]
    if teile:
        aus += ["", "| Benchmark | Teil | Läufe | gelöst |", "|" + "---|" * 4] + teile
    aus += ["", "Messfehler:" if messfehler else "Messfehler: keine"] + messfehler
    aus += ["", f"Offen: {offen} Läufe"]
    return aus
