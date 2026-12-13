"""Benchmark (K28, BL-35): kurz 18 Aufgaben, je Benchmark die ersten drei der Stichprobe aus K5, lang alle 120. Jedes
Modell löst jede Aufgabe allein, mit einem inneren bau, das WERKBANK_MODELL festhält. Bericht je Modell unter
<Notizordner>/benchmark/, Verlauf der Maschine in benchmark.jsonl neben dem Verlauf des Stresstests."""
import json
import math
import os
import sys
import time
import tomllib
from datetime import datetime
from pathlib import Path

import kitpfade
import lmsteuerung
import messkern
import stresstest
from modellwahl import MODELL_TURBO, MODELL_GROSS, kurzname

ARTEN = ("kurz", "lang")
KURZ_JE = 3
ALIAS = {"turbo": MODELL_TURBO, "72k": MODELL_GROSS}
STROMPREIS = 0.35


class BenchmarkFalsch(Exception):
    """Exit 3: Art, Modell, Messstand, werkbank.toml [benchmark] nicht in Ordnung oder ein Modell schon geladen."""


def waehle(stichprobe, art):
    """Die Einträge der Stichprobe für art: kurz je Benchmark die ersten KURZ_JE in ihrer Folge, gezogen wie die
    Stichprobe aus K5; lang alle. Eine andere Art ist ein Fehler."""
    if art not in ARTEN:
        raise BenchmarkFalsch(f"Art {art!r}: erlaubt kurz oder lang")
    if art == "lang":
        return list(stichprobe)
    gezaehlt, gewaehlt = {}, []
    for eintrag in stichprobe:
        n = gezaehlt.get(eintrag["benchmark"], 0)
        if n < KURZ_JE:
            gewaehlt.append(eintrag)
            gezaehlt[eintrag["benchmark"]] = n + 1
    return gewaehlt


def modelle(namen):
    """Die Modelle des Laufs in ihrer Folge: ohne Namen Turbo und 72K; turbo und 72k, groß oder klein geschrieben,
    stehen für diese zwei, jeder andere Name ist ein Schlüssel aus LM Studio; doppelte zählen einmal. Ein leerer Name
    oder einer mit Leerraum ist ein Fehler."""
    if not namen:
        return [MODELL_TURBO, MODELL_GROSS]
    gewaehlt = []
    for name in namen:
        if not name or any(z.isspace() for z in name):
            raise BenchmarkFalsch(f"Modell {name!r}: ein Schlüssel aus LM Studio, ohne Leerraum")
        schluessel = ALIAS.get(name.lower(), name)
        if schluessel not in gewaehlt:
            gewaehlt.append(schluessel)
    return gewaehlt


def strompreis(wurzel):
    """Der Strompreis in Euro je kWh aus werkbank.toml, Tabelle [benchmark], Schlüssel strompreis (über 0 bis 10);
    ohne Datei, Tabelle oder Schlüssel STROMPREIS. Ein anderer Schlüssel, ein falscher Typ oder ein Wert außerhalb ist
    ein Fehler."""
    pfad = Path(wurzel) / "werkbank.toml"
    if not pfad.exists():
        return STROMPREIS
    try:
        tabelle = tomllib.loads(pfad.read_text(encoding="utf-8-sig")).get("benchmark", {})
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as fehler:
        raise BenchmarkFalsch(f"werkbank.toml nicht lesbar: {fehler}")
    if not isinstance(tabelle, dict):
        raise BenchmarkFalsch("werkbank.toml: benchmark ist keine Tabelle")
    falsch = [name for name in tabelle if name != "strompreis"]
    if falsch:
        raise BenchmarkFalsch(f"werkbank.toml [benchmark]: unbekannt: {', '.join(falsch)}")
    preis = tabelle.get("strompreis", STROMPREIS)
    if isinstance(preis, bool) or not isinstance(preis, (int, float)) or not 0 < preis <= 10:
        raise BenchmarkFalsch(f"werkbank.toml [benchmark]: strompreis = {preis!r}, erlaubt über 0 bis 10")
    return preis


def wh(proben, von, bis):
    """Die Energie der Karte zwischen von und bis in Wh aus den Proben des Messkerns (messkern.zusammenfassen):
    mittlere Leistung mal Dauer, auf drei Stellen gerundet; None ohne Probe mit Leistung."""
    mittel = messkern.zusammenfassen(proben, von, bis)["leistung_mittel"]
    return None if mittel is None else round(mittel * (bis - von) / 3600, 3)


def _teilen(oben, unten, stellen=1):
    """oben durch unten, gerundet; None ohne oben oder ohne unten."""
    return None if oben is None or not unten else round(oben / unten, stellen)


def auswerten(zeilen, preis):
    """Die Kennzahlen eines Modells aus seinen Zeilen, je Aufgabe eine (aus messen._ein_lauf, dazu zu_gross und wh),
    als dict: aufgaben; geloest (Exit 0); zu_gross (Auftrag über dem Fenster); versuche; minuten; auftrag, ausgabe und
    denken als Summe der Token; denkanteil in Prozent der Ausgabe; token_je_geloeste (Auftrag und Ausgabe); einlesen
    und schreiben in Token je Sekunde; erstes_stueck in Sekunden je Versuch; leer und abgeschnitten (Versuche); wh als
    Summe, nur wenn jede Zeile eine Zahl hat; wh_je_geloeste und cent_je_geloeste mit preis in Euro je kWh. Ohne
    Teiler oder ohne Messung ist ein Wert None."""
    def summe(feld):
        return sum(z.get(feld) or 0 for z in zeilen)

    geloest = sum(1 for z in zeilen if z.get("exit") == 0)
    werte = [z.get("wh") for z in zeilen]
    energie = round(sum(werte), 3) if werte and all(isinstance(w, (int, float)) for w in werte) else None
    auftrag, ausgabe = summe("prompt_token"), summe("ausgabe_token")
    return {"aufgaben": len(zeilen), "geloest": geloest, "zu_gross": sum(1 for z in zeilen if z.get("zu_gross")),
            "versuche": summe("versuche"), "minuten": round(summe("sekunden") / 60, 1),
            "auftrag": auftrag, "ausgabe": ausgabe, "denken": summe("denk_token"),
            "denkanteil": _teilen(100 * summe("denk_token"), ausgabe),
            "token_je_geloeste": _teilen(auftrag + ausgabe, geloest, 0),
            "einlesen": _teilen(auftrag, summe("einlesen_s")), "schreiben": _teilen(ausgabe, summe("erzeugen_s")),
            "erstes_stueck": _teilen(summe("einlesen_s"), summe("versuche"), 2),
            "leer": summe("leer"), "abgeschnitten": summe("abgeschnitten"), "wh": energie,
            "wh_je_geloeste": _teilen(energie, geloest, 3),
            "cent_je_geloeste": _teilen(None if energie is None else energie * preis / 10, geloest, 3)}


VERGLEICH = ("geloest", "minuten", "einlesen", "schreiben", "token_je_geloeste", "wh_je_geloeste", "cent_je_geloeste")


def verlauf_pfad():
    """Der Verlauf des Benchmarks: benchmark.jsonl neben dem Verlauf des Stresstests (stresstest.verlauf_pfad, also
    WERKBANK_VERLAUF, Vorgabe ~/.werkbank/), eine Zeile JSON je Modell und Lauf."""
    return stresstest.verlauf_pfad().with_name("benchmark.jsonl")


def verlauf_lesen():
    """Die früheren Läufe in ihrer Folge; eine Zeile, die kein JSON-Objekt ist, zählt nicht. Ohne Datei leer."""
    try:
        text = verlauf_pfad().read_text(encoding="utf-8")
    except OSError:
        return []
    eintraege = []
    for zeile in text.splitlines():
        try:
            eintrag = json.loads(zeile)
        except ValueError:
            continue
        if isinstance(eintrag, dict):
            eintraege.append(eintrag)
    return eintraege


def verlauf_schreiben(eintrag):
    """Hängt eintrag als eine Zeile JSON an den Verlauf und legt den Ordner an."""
    pfad = verlauf_pfad()
    pfad.parent.mkdir(parents=True, exist_ok=True)
    with open(pfad, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(eintrag, ensure_ascii=False) + "\n")


def _zahl(wert):
    """Eine endliche Zahl, kein Wahrheitswert."""
    return isinstance(wert, (int, float)) and not isinstance(wert, bool) and math.isfinite(wert)


def vergleich(art, modell, kennzahlen, verlauf, karte=None):
    """Je Name aus VERGLEICH die Zeile (Name, jetzt, erster, letzter): jetzt aus kennzahlen, erster und letzter aus
    den früheren Läufen derselben Art, desselben Modells und derselben karte im Verlauf (K31; ein Lauf ohne karte
    zählt als None). Ohne früheren Lauf und für einen Wert, der keine endliche Zahl ist, steht None."""
    frueher = [e["kennzahlen"] for e in verlauf if e.get("art") == art and e.get("modell") == modell
               and e.get("karte") == karte and isinstance(e.get("kennzahlen"), dict)]
    zeilen = []
    for name in VERGLEICH:
        jetzt = kennzahlen.get(name)
        werte = [k.get(name) if _zahl(k.get(name)) else None for k in frueher]
        zeilen.append((name, jetzt if _zahl(jetzt) else None, werte[0] if werte else None, werte[-1] if werte else None))
    return zeilen


def rangliste(art, modelle_, verlauf, karte=None):
    """Die anderen Modelle derselben Art und derselben karte aus dem Verlauf (K31; ein Lauf ohne karte zählt als
    None), je mit ihrem letzten Lauf, in der Folge ihres ersten Auftretens: Liste von (Modell, Zeit, Kennzahlen). Die
    Modelle in modelle_ fehlen, ebenso Einträge ohne Text in modell oder ohne dict in kennzahlen."""
    letzte = {}
    for e in verlauf:
        modell = e.get("modell")
        if (e.get("art") == art and isinstance(modell, str) and modell not in modelle_ and e.get("karte") == karte
                and isinstance(e.get("kennzahlen"), dict)):
            letzte[modell] = e
    return [(modell, str(e.get("zeit")), e["kennzahlen"]) for modell, e in letzte.items()]


ZEILEN = (("Fenster", "fenster"), ("gelöst", "geloest"), ("über dem Fenster", "zu_gross"), ("Versuche", "versuche"),
          ("Minuten", "minuten"), ("Token im Auftrag", "auftrag"), ("Token der Ausgabe", "ausgabe"),
          ("Token im Denken", "denken"), ("Denkanteil %", "denkanteil"),
          ("Token je gelöste Aufgabe", "token_je_geloeste"), ("Einlesen Token/s", "einlesen"),
          ("Schreiben Token/s", "schreiben"), ("Erstes Stück s", "erstes_stueck"), ("Antworten leer", "leer"),
          ("Antworten abgeschnitten", "abgeschnitten"), ("Wh", "wh"), ("Wh je gelöste Aufgabe", "wh_je_geloeste"),
          ("Cent je gelöste Aufgabe", "cent_je_geloeste"))


def _w(wert):
    """Eine Zelle: - für None, sonst der Wert."""
    return "-" if wert is None else wert


def _n(wert):
    """Eine Zelle aus dem Verlauf: eine endliche Zahl, sonst -."""
    return wert if _zahl(wert) else "-"


def _aufgabe(zeile):
    """Die Zelle einer Aufgabe: gelöst mit Sekunden, zu groß oder Exit mit Sekunden."""
    if zeile.get("zu_gross"):
        return "zu groß"
    art = "gelöst" if zeile.get("exit") == 0 else f"Exit {zeile.get('exit')}"
    return f"{art}, {_w(zeile.get('sekunden'))} s"


def bericht(kopf, ergebnisse, zeilen, vergleiche, andere):
    """Der Bericht in Markdown: Titel mit art und zeit aus kopf; Modelle, Aufgaben je Modell, Strompreis, Karte; je Paar
    aus ZEILEN eine Zeile mit einer Spalte je Modell, gelöst als k von n; je Modell der Vergleich (vergleich) mit dem
    ersten und letzten früheren Lauf; die anderen Modelle (rangliste) mit ihrem letzten Lauf, sonst keine; je Aufgabe
    eine Zeile mit _aufgabe je Modell. ergebnisse, zeilen und vergleiche sind dicts mit dem Modell als Schlüssel."""
    modelle_ = kopf["modelle"]
    namen = [kurzname(m) for m in modelle_]
    spalten = " | ".join(namen)
    teile = [f"# Benchmark {kopf['art']} {kopf['zeit']}\n\n",
             f"Modelle: {', '.join(namen)}; {kopf['aufgaben']} Aufgaben je Modell; Strompreis {kopf['preis']} Euro "
             "je kWh, gemessen nur die Karte\n\n",
             f"Karte: {kopf.get('karte') or 'unbekannt'}; verglichen nur mit Läufen dieser Karte\n\n",
             f"## Ergebnis\n\n| Kennzahl | {spalten} |\n|---|" + "---|" * len(modelle_) + "\n"]
    for titel, schluessel in ZEILEN:
        werte = [f"{ergebnisse[m]['geloest']} von {ergebnisse[m]['aufgaben']}" if schluessel == "geloest"
                 else str(_w(ergebnisse[m].get(schluessel))) for m in modelle_]
        teile.append(f"| {titel} | {' | '.join(werte)} |\n")
    for m in modelle_:
        teile.append(f"\n## Vergleich {kurzname(m)}\n\n| Kennzahl | jetzt | erster Lauf | letzter Lauf |\n"
                     "|---|---|---|---|\n")
        for name, jetzt, erster, letzter in vergleiche[m]:
            titel = next((t for t, s in ZEILEN if s == name), name)
            teile.append(f"| {titel} | {_w(jetzt)} | {_w(erster)} | {_w(letzter)} |\n")
    teile.append(f"\n## Andere Modelle, letzter Lauf {kopf['art']}\n\n")
    if not andere:
        teile.append("keine\n")
    else:
        teile.append("| Modell | Zeit | gelöst | Minuten | Schreiben Token/s | Wh je gelöste Aufgabe |\n"
                     "|---|---|---|---|---|---|\n")
        for m, zeit, k in andere:
            teile.append(f"| {kurzname(m)} | {zeit} | {_n(k.get('geloest'))} von {_n(k.get('aufgaben'))} | "
                         f"{_n(k.get('minuten'))} | {_n(k.get('schreiben'))} | {_n(k.get('wh_je_geloeste'))} |\n")
    teile.append(f"\n## Aufgaben\n\n| Aufgabe | {spalten} |\n|---|" + "---|" * len(modelle_) + "\n")
    for i, z in enumerate(zeilen[modelle_[0]]):
        werte = [_aufgabe(zeilen[m][i]) for m in modelle_]
        teile.append(f"| {z.get('benchmark')}/{z.get('name')} | {' | '.join(werte)} |\n")
    return "".join(teile)


MESSSTAND = Path(__file__).resolve().parent / "messstand"


def laden(wurzel, art):
    """Die Aufgaben für art aus dem Messstand (K5; im Kit seit Welle S5d neben der Werkbank, MESSSTAND): die
    Stichprobe aus seinem Ordner ergebnisse/ über messen.lies_stichprobe, gewählt mit waehle, die Daten unter
    <WERKBANK_HEIM>/benchmarks über messstand._lade. Liefert (Aufgaben in der Folge von waehle, messen._ein_lauf,
    messen._innen_uebernehmen). Fehlt der Messstand, ist die Stichprobe nicht lesbar, fehlen Daten oder eine
    Aufgabe darin: BenchmarkFalsch. wurzel ist die Wurzel des Projekts; der Messstand hängt nicht mehr an ihr."""
    ordner = MESSSTAND
    if not (ordner / "messstand.py").is_file():
        raise BenchmarkFalsch(f"Benchmark braucht {ordner}; in diesem Projekt fehlt der Messstand")
    if str(ordner) not in sys.path:
        sys.path.insert(0, str(ordner))
    import messen
    import messstand
    try:
        vorgabe = messstand.vorgabe()
        auswahl = waehle(messen.lies_stichprobe(Path(vorgabe["stichprobe"])), art)
        namen = list(dict.fromkeys(e["benchmark"] for e in auswahl))
        geladen = messstand._lade(namen, Path(vorgabe["daten"]))
    except messstand.Aufruf as fehler:
        raise BenchmarkFalsch(f"Messstand: {fehler}; die Daten lädt werkbank.py benchmark laden") from None
    except (messen.Eingabe, messstand.modell.Datenfehler) as fehler:
        raise BenchmarkFalsch(f"Messstand: {fehler}") from None
    nach_name = {(b, a.name): a for b, liste in geladen for a in liste}
    fehlt = [f"{e['benchmark']}/{e['name']}" for e in auswahl if (e["benchmark"], e["name"]) not in nach_name]
    if fehlt:
        raise BenchmarkFalsch("Aufgaben fehlen in den Daten: " + ", ".join(fehlt))
    return [nach_name[(e["benchmark"], e["name"])] for e in auswahl], messen._ein_lauf, messen._innen_uebernehmen


def lauf(wurzel, art, namen):
    """Ein Benchmark (K28, BL-35): art kurz oder lang, die Modelle aus modelle(namen), der Strompreis, die Aufgaben aus
    laden. Unter einer Sitzung und dem Messkern je Modell erst sitzung.modell und sein Fenster aus LM Studio
    (lmsteuerung.fenster), dann jede Aufgabe mit einem inneren bau über messen._ein_lauf mit WERKBANK_MODELL, danach
    messen._innen_uebernehmen; je Aufgabe eine Zeile auf stdout. Die Zeile der Aufgabe bekommt modell, zu_gross (Exit
    3, Auftrag zu groß) und wh. Danach je Modell auswerten, vergleich und rangliste gegen den Verlauf, nur mit Läufen
    derselben Karte aus messkern.karte_name (K31), der Bericht unter <Notizordner>/benchmark/ mit der Karte im Kopf
    und je Modell eine Zeile im Verlauf mit der Karte. Liefert (0, Meldung mit dem Bericht). Wirft BenchmarkFalsch,
    auch wenn vorher schon ein Modell geladen ist, lmsteuerung.LmStudioFehler bei Exit 4 eines inneren bau und
    KeyboardInterrupt bei Exit 130."""
    if art not in ARTEN:
        raise BenchmarkFalsch(f"Art {art!r}: erlaubt kurz oder lang")
    if lmsteuerung.HOSTER != "lmstudio":  # Welle S30: der Benchmark lädt und misst je Modell über lms
        raise BenchmarkFalsch(f"benchmark lädt jedes Modell über lms und braucht LM Studio als Hoster, eingestellt ist "
                              f"{lmsteuerung.HOSTER_NAME} (werkbank.py einstellen)")
    gewaehlt, preis = modelle(namen), strompreis(wurzel)
    aufgaben, ein_lauf, innen = laden(wurzel, art)
    arbeit = kitpfade.heim() / "arbeit" / "benchmark"  # im Kit je Maschine (Welle S5d), in `Feld H` unter pruefstand/
    url = os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL
    zeit = datetime.now().astimezone().isoformat(timespec="seconds")
    karte = messkern.karte_name()
    zeilen, fenster, gesamt = {}, {}, len(gewaehlt) * len(aufgaben)
    with lmsteuerung.Sitzung(url=url) as sitzung, messkern.Karte() as mess:
        if sitzung.vorher:
            raise BenchmarkFalsch("in LM Studio ist schon ein Modell geladen: " + ", ".join(sorted(sitzung.vorher))
                                  + "; erst entladen")
        for nummer, modell in enumerate(gewaehlt, 1):
            sitzung.modell(modell)
            fenster[modell] = lmsteuerung.fenster(sitzung.lms, modell)
            zeilen[modell] = []
            for a in aufgaben:
                von = time.monotonic()
                code, err, zeile = ein_lauf(a, nummer, arbeit, {"WERKBANK_MODELL": modell})
                bis = time.monotonic()
                innen(sitzung, arbeit / "messen" / "bau.sperre")
                if zeile is None:
                    if code == 130:
                        raise KeyboardInterrupt
                    raise lmsteuerung.LmStudioFehler(f"bau endete mit Exit {code} ({a.benchmark}/{a.name})")
                zeile.update(modell=modell, zu_gross=code == 3 and "Auftrag zu gro" in err,
                             wh=wh(mess.proben, von, bis))
                zeilen[modell].append(zeile)
                fertig = sum(len(z) for z in zeilen.values())
                print(f"[benchmark] {kurzname(modell)} {a.benchmark}/{a.name}: Exit {code}, {zeile.get('sekunden')} s "
                      f"({fertig}/{gesamt})", flush=True)
    verlauf = verlauf_lesen()
    ergebnisse = {m: dict(auswerten(zeilen[m], preis), fenster=fenster[m]) for m in gewaehlt}
    vergleiche = {m: vergleich(art, m, ergebnisse[m], verlauf, karte) for m in gewaehlt}
    kopf = {"zeit": zeit, "art": art, "modelle": gewaehlt, "aufgaben": len(aufgaben), "preis": preis, "karte": karte}
    text = bericht(kopf, ergebnisse, zeilen, vergleiche, rangliste(art, gewaehlt, verlauf, karte))
    ordner = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "benchmark"
    ordner.mkdir(parents=True, exist_ok=True)
    pfad = ordner / f"{datetime.now():%Y%m%d-%H%M%S}.md"
    pfad.write_text(text, encoding="utf-8", newline="\n")
    for m in gewaehlt:
        verlauf_schreiben({"zeit": zeit, "art": art, "modell": m, "aufgaben": len(aufgaben),
                           "kennzahlen": ergebnisse[m], "karte": karte})
    return 0, f"Benchmark {art}: {pfad}"
