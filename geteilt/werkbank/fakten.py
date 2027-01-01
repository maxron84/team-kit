"""Die Belege für die nächste Antwort des Closeouts, kurz (K40 in `Feld H`, Owner 2026-11-19 und 2026-11-20:
Gedächtnisstütze für den Consultant; im Kit seit Skizze H, Welle S7b, als `werkbank.py fakten`). Im Closeout K40 las er zweimal über 40 Verdichtungen lang Quellen und schrieb keine Antwort: Eine
Verdichtung in Cline behält von den Befehlen nur die letzten Schritte, ihre Zusammenfassung keine Ausgabe; was
bleiben soll, steht nur in der Fragen-Datei.

Aufruf aus dem Projektordner:
python3 team/werkbank/werkbank.py fakten <Plan-Ordner>/team-kaskade-<N>-<name>.md [<antwort> [<teil>]]
Ohne Modell, in einer Sekunde. Druckt für die erste offene Antwort der Fragen-Datei (oder die genannte, 1 bis 6), was
das Briefing für sie verlangt, die Belege dazu und den Aufruf, der sie einträgt: denselben mit --antwort <1 bis 6> und
dem Text dahinter (Welle S121, Kit-BL-774). Er zeigt danach gleich die Belege für die nächste. Bis dahin schrieb der
Berater jede Antwort mit dem Editor; im Feld schlug das in vier Kaskaden viermal fehl, und in jeder ersetzte er eine
Überschrift mit.

Antwort 1: Punkte des Auftrags (hat die Zeile Auftrag mehr als einen Satz, ist jeder Satz ein Punkt und die Tabelle
Entscheide sind die Entscheide dazu), Stufen mit Commit, Abnahmetest und Umsetzung, letzte Suite, die Logs je Rolle.
2: Versuche und Sekunden je Stufe, Übergaben von bau, Läufe und Halte von plan aus dem Protokoll (auch ein Halt
ohne Entwurf), Kosten mit den Sitzungen aus den Belegen der Zeile. 3: je Fund der Angreifer auf eigener Zeile, Zusage,
Urteil im Closeout, entfernter Reproducer, Fix mit Diff unter src/ und Versuchen, je Rolle das Log, Vermutungen und
leere Antworten, was der letzte Closeout offen ließ, was die Liste der Kaskaden zu ihm sagt, was die Skizzen-Datei
seither zu ihm entschied und welche Stellen BL und Skizze dieser Kaskade zitieren. 4: der feste Satz. 5: was offen ist
und was nicht (erledigt, überholt, Doppel). 6: die Antworten 1 bis 5 und die Form. Sind die Belege länger als TEIL Zeichen, kommen sie in Teilen
(K40, 29.11.: Cline schnitt 12015 Zeichen in der Mitte ab); jeder Teil nennt den Aufruf für den nächsten, erst der
letzte sagt, was zu schreiben ist. Die Tabellen setzt abschluss selbst ins Doc. Exit 0; 2: Aufruf, Plan oder Teil
falsch.

Im Kit (Welle S7b, Entscheid des Owners „Kit-Fassung nach Feld H (Recommended)“): die Pfade aus der Konfiguration
(Plan-Ordner, Produktivcode, Beutebuch, Franks Aufträge), die Fragen-Datei neben dem Plan, der Befehl `architekt
abschluss` statt des Aufrufs aus `Feld H`. Ohne Abschnitt 6 in der Fragen-Datei (`abschluss --lokal`, so ruft es
das Kit) schreibt das Modell „Für Menschen“, und Antwort 6 ist nicht offen. Ist die Zeile „Kit-Meldungen dieser
Kaskade“ offen (Welle S6), kommt sie zuerst. Skizzen-Datei und Backlog liest die Stütze, wo sie liegen.

Nachgebessert aus der Probe an K44 (Welle S7c, 2026-12-07): Der Berater beurteilte dort nur die drei Punkte der
Tabelle Entscheide, nicht den zweiten Satz der Zeile Auftrag, und übersah einen gelegten Köder, weil der Angreifer nur
in der Klammer vor dem Schweregrad stand.
"""
import ast
import contextlib
import io
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import abschluss
import bau
import bausteine
import bauauftrag
import doppel as doppel_beweis  # Kit-BL-483; doppel heißt hier schon eine Funktion
import frank
import handabnahme
import kitpfade
import testanpassung
import zusagen

# Die Wurzel des Projekts und der Notizordner; main setzt beide aus dem Aufruf (in `Feld H` der Ort des Skripts).
WURZEL = Path.cwd()
NOTIZEN = WURZEL / (os.environ.get("WERKBANK_NOTIZEN") or "notizen")
ZEICHEN = 160  # je Zeile aus Logs, Protokoll, Notizen und Diffs höchstens so viele Zeichen
PUNKT = 300  # je Punkt des Auftrags (Tabelle Entscheide) und je Grund einer Notiz
ZUSAGE = 500  # je Zusage (Erwartung) eines Funds
DIFF = 20  # je Fix höchstens so viele geänderte Zeilen im Produktivcode
VORIGE = 900  # von Antwort 5 des letzten Closeouts
TEIL = 8000  # Zeichen je Teil der Belege; Cline kürzte 12015 Zeichen in der Mitte, 9656 noch nicht (K40)
ROLLEN = ("harry", "marv", "frank", "axel")
# Status eines Funds, der nichts mehr offen lässt (K42, 03.12.); ueberholt: ohne Umlaut geschrieben (Kit-BL-484)
ENDGUELTIG = ("erledigt", "überholt", "ueberholt")
FORM = ("Form: 3 bis 10 Sätze, höchstens 2000 Zeichen, ohne Überschrift, Hash, Pfad, Liste und Nummer wie HM-<n> "
        "oder BL-<n>; Zahlen bis zwölf als Wort, größere in Ziffern, jede aus den Antworten 1 bis 5 (gerundet darf "
        "sie sein)")


def plaene(name):
    """Eine Datei im Plan-Ordner des Projekts (TEAM_PLAN_ORDNER; in `Feld H` fest plans/)."""
    return WURZEL / kitpfade.planordner() / name


def neben(plan, name):
    """Eine Datei neben dem Plan — dort legt `abschluss` Doc und Fragen ab (Welle S4, S5c)."""
    return WURZEL / Path(plan).parent / name


def aufruf():
    """Der Aufruf der Stütze aus der Wurzel: python3 <werkbank.py> fakten."""
    return f"{kitpfade.PYTHON} {bau._aufruf(WURZEL)} fakten"


def git(*args):
    return subprocess.run(["git", "-C", str(WURZEL), *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace").stdout


def zeilen(pfad):
    try:
        return [z.strip() for z in pfad.read_text(encoding="utf-8", errors="replace").split("\n") if z.strip()]
    except OSError:
        return []


def kurz(text, n=ZEICHEN):
    """text in einer Zeile, höchstens n Zeichen, sonst mit … am Ende."""
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[:n - 1] + "…"


def zeit(iso):
    """2026-11-18T14:01:57+01:00 als 18.11. 14:01."""
    return f"{iso[8:10]}.{iso[5:7]}. {iso[11:16]}" if len(iso) >= 16 else iso


def grund(d):
    """Die erste Zeile des Grunds eines Eintrags im Protokoll (danach folgt oft Ausgabe von pytest)."""
    return kurz(str(d.get("grund") or "").split("\n")[0])


def rel(pfad):
    return pfad.relative_to(WURZEL).as_posix()


def menschenfehler(text, antworten):
    """Die Fehler einer Antwort 6 „Für Menschen“: die Form (abschluss.formfehler) und jede Zahl, die die Antworten 1
    bis 5 nicht tragen (abschluss.zahlenfehler, Welle S7d, Entscheid des Owners „Zahlen prüfen (Recommended)“)."""
    return abschluss.formfehler(text) + abschluss.zahlenfehler(text, abschluss.belege_der_antworten(antworten))


def verlangt(n):
    """Was das Briefing unter ## Antworten im Closeout für Antwort n verlangt, in einer Zeile; ohne Briefing leer."""
    try:
        text = (WURZEL / ".clinerules" / "consultant.md").read_text(encoding="utf-8")
    except OSError:
        return ""
    i = text.find("## Antworten im Closeout")
    gesammelt, drin = [], False
    for zeile in (text[i:].split("\n")[1:] if i >= 0 else []):
        if zeile.startswith("## "):
            break
        if re.match(r"\d\. ", zeile):
            drin = zeile.startswith(f"{n}. ")
        elif not zeile.startswith("   "):
            drin = False
        if drin:
            gesammelt.append(zeile.strip())
    return " ".join(gesammelt)


def entscheide(text):
    """Die Zeilen der Tabelle unter ## Entscheide als Frage: Entscheid."""
    i = text.find("## Entscheide")
    ergebnis = []
    for zeile in (text[i:].split("\n")[1:] if i >= 0 else []):
        if zeile.startswith("## "):
            break
        zellen = [z.strip() for z in zeile.strip().strip("|").split("|")]
        if zeile.startswith("|") and len(zellen) >= 2 and zellen[0] != "Frage" and not set(zeile) <= set("|-: "):
            ergebnis.append(kurz(f"{zellen[0]}: {' | '.join(zellen[1:])}", PUNKT))
    return ergebnis


ABKUERZUNGEN = {"a", "B", "bspw", "bzw", "ca", "d", "etc", "evtl", "ggf", "h", "inkl", "Nr", "o", "s", "sog", "u",
                "usw", "vgl", "z"}


def saetze(text):
    """Die Sätze von text (der Zeile Auftrag ohne „Auftrag: “), je ohne Leerraum an den Enden: getrennt nach . ! oder ?
    vor Leerraum und einem Großbuchstaben, „ oder `; nicht in `…`, nicht in „…“ und nicht nach einer Abkürzung wie
    „z. B.“ (Welle S7c: In der Probe an K44 blieb der zweite Satz der Zeile ohne Urteil)."""
    ergebnis, anfang, code, zitat = [], 0, False, 0
    for i, zeichen in enumerate(text):
        if zeichen == "`":
            code = not code
        elif code:
            continue
        elif zeichen == "„":
            zitat += 1
        elif zeichen == "“" and zitat:
            zitat -= 1
        elif zeichen in ".!?" and not zitat and re.match(r"\s+[A-ZÄÖÜ„`]", text[i + 1:]):
            wort = re.search(r"(\w+)$", text[anfang:i])
            if not (wort and wort.group(1) in ABKUERZUNGEN):
                ergebnis.append(text[anfang:i + 1].strip())
                anfang = i + 1
    rest = text[anfang:].strip()
    return ergebnis + ([rest] if rest else [])


KIT_LOG = re.compile(r"(harry|marv|frank|axel|volle-suite)-.*\.(log|ausgabe)")


def beginn(plan):
    """Der Beginn der Kaskade: die Zeit des ersten Commits an ihrem Auftrag, sonst an ihrem Plan (Unix-Sekunden);
    ohne Commit 0."""
    for pfad in (f"{plan[:-3]}/auftrag.md", plan):
        zeiten = git("log", "--format=%ct", "--", pfad).split()
        if zeiten:
            return int(zeiten[-1])
    return 0


def logs(n, seit=0):
    """Die Logs .team-logs/<rolle>-k<n>[-<m>].log (in `Feld H` von Hand so benannt) und im Kit (Welle S7b) die Logs
    der Rollen und der vollen Suite aus dem Loop (<rolle>-<zeit>.ausgabe, volle-suite-<zeit>.log), die seit seit
    (Beginn der Kaskade) entstanden; volle-suite heißt hier suite. Neueste zuerst, je (Rolle, Name, Zeit, Zeilen)."""
    ordner = WURZEL / ".team-logs"
    pfade = []
    for p in (ordner.iterdir() if ordner.is_dir() else []):
        if re.fullmatch(rf"[a-z]+-k{n}(-\d+)?\.log", p.name):
            pfade.append((p.name.split("-")[0], p))
        elif seit and KIT_LOG.fullmatch(p.name) and p.stat().st_mtime >= seit:
            pfade.append(("suite" if p.name.startswith("volle-suite") else p.name.split("-")[0], p))
    pfade.sort(key=lambda e: e[1].stat().st_mtime, reverse=True)
    return [(rolle, p.name, datetime.fromtimestamp(p.stat().st_mtime).strftime("%d.%m. %H:%M"), zeilen(p))
            for rolle, p in pfade]


def protokoll():
    """Die lesbaren Einträge aus notizen/protokoll.jsonl, je als dict."""
    eintraege = []
    for zeile in zeilen(NOTIZEN / "protokoll.jsonl"):
        try:
            d = json.loads(zeile)
        except ValueError:
            continue
        if isinstance(d, dict):
            eintraege.append(d)
    return eintraege


TITEL = "Titel"  # Kit-BL-600: der Titel aus der Überschrift „### HM-<n> — <Titel>“ eines Funds


def beutebuch():
    """Je Fund HM-<n> die Felder seines Eintrags (- **Feld**: Wert) aus Beutebuch und Archiv, unter TITEL der Titel
    seiner Überschrift (Kit-BL-600)."""
    funde, nummer = {}, None
    for datei in (kitpfade.beutebuch(), kitpfade.beutebuch_archiv()):
        for zeile in zeilen(WURZEL / datei):
            m = re.match(r"### (HM-\d+) — (.*)", zeile)
            if m:
                nummer = m.group(1) if m.group(1) not in funde else None
                if nummer:
                    funde[nummer] = {TITEL: m.group(2).strip()}
                continue
            m = re.match(r"- \*\*(.+?)\*\*: (.*)", zeile)
            if m and nummer:
                funde[nummer].setdefault(m.group(1), m.group(2))
    return funde


def notizen_der_rollen(stamm):
    """Die Notizen der Rollen zum Plan (Vermutungen, leere Antworten), je (Rolle/Name, erste Zeile, Grund, Entwürfe
    von Funden darin)."""
    ergebnis = []
    for rolle in ROLLEN:
        for pfad in sorted((NOTIZEN / rolle).glob(f"{stamm}-*")):
            alle = zeilen(pfad)
            grund = next((z for z in alle if z.startswith("Grund:")), "")
            entwuerfe = [z[4:] for z in alle if re.match(r"### HM-\d+ — ", z)]
            ergebnis.append((f"{rolle}/{pfad.name}", (alle or ["leer"])[0].lstrip("# "), grund, entwuerfe))
    return ergebnis


# Kit-BL-600 (Welle S83): Eine Vermutung kommt nicht ins Beutebuch. Die Nummer, die ihr Entwurf trägt, bleibt frei, und
# der nächste Fund bekommt sie. In `Feld M` trug der Fund HM-8 aus Kaskade 6 (schritt wirft im Passzustand) die Nummer
# des Entwurfs einer Vermutung aus Kaskade 5 (legalZuege ohne Nullprüfung), die der Mensch verworfen hatte. fakten
# zeigte die Antwort 5 von damals, ohne den Entscheid, und beide hießen HM-8: Der Berater schrieb in Antwort 3, in
# Antwort 5 und ins Doc, die Vermutung sei als Fund HM-8 aufgetaucht und eingelöst.
def gleicher_titel(a, b):
    """Ob zwei Titel gleich sind, ohne Leerraum und Groß- und Kleinschreibung zu zählen."""
    return " ".join(str(a).split()).casefold() == " ".join(str(b).split()).casefold()


def entwurf_im_buch(entwurf, buch):
    """Ob der Entwurf „HM-<n> — <Titel>“ einer Notiz der Fund HM-<n> im Beutebuch ist: dieselbe Nummer mit demselben
    Titel. Trägt die Nummer dort einen anderen Fund, ist er es nicht (Kit-BL-600)."""
    nummer, _, titel = entwurf.partition(" — ")
    eintrag = buch.get(nummer.strip())
    return eintrag is not None and gleicher_titel(eintrag.get(TITEL, ""), titel)


def anderer_fund(entwurf, buch):
    """Der Titel des Funds, der im Beutebuch die Nummer des Entwurfs trägt und ein anderer ist; sonst "" (Kit-BL-600)."""
    eintrag = buch.get(entwurf.partition(" — ")[0].strip())
    return "" if eintrag is None or entwurf_im_buch(entwurf, buch) else eintrag.get(TITEL, "") or "ohne Titel"


def stand_des_entwurfs(entwurf, buch):
    """Was ein Entwurf in einer Notiz ist, für die Belege: im Beutebuch, nicht darin, oder seine Nummer trägt dort
    inzwischen ein anderer Fund (Kit-BL-600)."""
    if entwurf_im_buch(entwurf, buch):
        return "steht im Beutebuch"
    anderer = anderer_fund(entwurf, buch)
    if anderer:
        nummer = entwurf.partition(" — ")[0].strip()
        return (f"steht nicht im Beutebuch, sein Status gilt nicht; {nummer} ist dort ein anderer Fund "
                f"({kurz(anderer, 120)}): Die Nummer eines Entwurfs ist nur vorgemerkt, der nächste Fund bekam sie, "
                "und eingelöst hat er die Vermutung nicht (Kit-BL-600)")
    return "steht nicht im Beutebuch, sein Status gilt nicht"


# Die Marken, die werkbank.py frankfix einer Notiz anhängt (frankfix.MARKE, VERWORFEN, GEPRUEFT), mit ihrem Sinn
ENTSCHIEDE = {"Frank-Fix:": "behoben per Frank-Fix", "Verworfen:": "vom Menschen verworfen",
              "Geprüft:": "ausprobiert, sie zeigt sich nicht"}


def entscheid(text):
    """Die letzte Zeile einer Notiz, die einen Entscheid zu ihr trägt (Frank-Fix, verworfen, geprüft), als (Sinn,
    Zeile); None ohne (Kit-BL-600)."""
    letzte = None
    for zeile in text.split("\n"):
        for marke, sinn in ENTSCHIEDE.items():
            if zeile.startswith(marke + " "):
                letzte = (sinn, zeile.strip())
    return letzte


NOTIZ_IN_TEXT = re.compile(r"\b((?:harry|marv|frank|axel)/[\w.-]+\.md)\b")


def notizen_im_text(text, buch):
    """Kit-BL-600 (Welle S83): je Notiz einer Rolle, die ein Text nennt (etwa Antwort 5 des letzten Closeouts), eine
    Zeile, wenn sie inzwischen entschieden ist oder ihr Entwurf eine Nummer trägt, die im Beutebuch ein anderer Fund hat.
    Antwort 5 von damals steht wörtlich da; was danach entschieden wurde, sagt nur die Notiz."""
    ergebnis = []
    for name in dict.fromkeys(NOTIZ_IN_TEXT.findall(text or "")):
        inhalt = _notiz(name)
        if not inhalt:
            continue
        teile = []
        e = entscheid(inhalt)
        if e:
            teile.append(f"{e[0]} ({kurz(e[1], 160)}): nicht mehr offen; eingelöst hat sie diese Kaskade nicht")
        for z in inhalt.split("\n"):
            if re.match(r"### HM-\d+ — ", z.strip()):
                anderer = anderer_fund(z.strip()[4:], buch)
                if anderer:
                    nummer = z.strip()[4:].partition(" — ")[0]
                    teile.append(f"ihr Entwurf {nummer} ist nicht der Fund {nummer} im Beutebuch ({kurz(anderer, 120)}): "
                                 "Die Nummer eines Entwurfs ist nur vorgemerkt, der nächste Fund bekam sie")
                break
        if teile:
            ergebnis.append(f"- Notiz {name}: {'; '.join(teile)} (Kit-BL-600).")
    return ergebnis


def doppel(grund, buch):
    """(HM-<n>, Status), wenn der Grund einer Notiz „Doppel von HM-<n>“ nennt und HM-<n> erledigt oder überholt ist;
    sonst None (K42, 03.12.: zwei solche Vermutungen von Marv standen unter „Was offen ist“, der Consultant fragte,
    ob daraus ein Fund werden soll)."""
    m = re.search(r"Doppel von (HM-\d+)", grund or "")
    status = buch.get(m.group(1), {}).get("Status", "") if m else ""
    return (m.group(1), status) if status.startswith(ENDGUELTIG) else None


# Kit-BL-485 (Welle S42): Im Feld (Kaskade 7) fragte der Berater den Menschen zu einer Vermutung ohne Empfehlung, ob
# sie ein Fund werden soll; ins Beutebuch darf er keinen schreiben, und die Vermutung war falsch.
VERMUTUNG_FRAGE = ("Ohne roten Test belegt sie keinen Fehler, und ins Beutebuch schreibst du sie nicht: Frage an den "
                   "Menschen, als A empfohlen: nicht weiter verfolgen; B: als Skizze in die Roadmap (Kit-BL-485)")

# Kit-BL-551 (Welle S63): Im Feld waren die Vermutungen der Kaskaden 1 bis 3 alle ungeprüft: Marvs Test kam nicht an
# „Unbekanntes Modul: src“ vorbei, sein zweiter nicht am Gegenleser, Harrys Test sammelte nicht (ModuleNotFoundError).
# Alle drei waren echte Fehler; mit VERMUTUNG_FRAGE ließ fakten dem Menschen jedes Mal empfehlen, sie nicht weiter zu
# verfolgen. VERMUTUNG_FRAGE gilt seitdem nur, wenn ein Test lief und ohne Fix grün blieb.
UNGEPRUEFT_FRAGE = ("Ihr Test lief nie bis zu einer Prüfung (Grund oben): Sie ist ungeprüft, nicht widerlegt. Ändern "
                    "ihre Reproschritte nichts im Projekt (etwa --help, ein Befehl, der nur liest, eine Datei unter "
                    f"{kitpfade.WEGWERF}), probierst du sie aus und schreibst, was du siehst. Zeigt sich die Realität der "
                    "Vermutung: "
                    "Frage an den Menschen, als A empfohlen: Frank behebt sie gleich, ohne Kaskade (Frank-Fix, "
                    "Kit-BL-552); B: die nächste Kaskade behebt sie; C: nicht weiter verfolgen. Sonst, oder probierst "
                    "du sie nicht: als A empfohlen: nicht weiter verfolgen; B: als Skizze in die Roadmap. Ins "
                    "Beutebuch schreibst du sie nie "
                    "(Kit-BL-551)")
_GELAUFEN = re.compile(r"schlägt ohne Fix nicht fehl \(Code 0\)")


def ungeprueft(text):
    """Kit-BL-551 (Welle S63): ob der Test einer Vermutung nie bis zu einer Prüfung lief, nach dem Text ihrer Notiz bis
    „## Punkt“: kein Test (Antwort nicht in Form, ein Einwand des Gegenlesers, ein unbekanntes Modul, Syntax) oder
    einer, der nicht sammelt, im Setup oder an sich selbst scheitert. Nur ein Test, der lief und ohne Fix grün blieb
    (Code 0, oder in der Ausgabe nur passed), spricht gegen die Vermutung."""
    kopf = text.split("\n## Punkt", 1)[0]
    if _GELAUFEN.search(kopf):
        return False
    return not (re.search(r"\b\d+ passed\b", kopf)
                and not re.search(r"\b\d+ (?:failed|errors?)\b|\bERROR\b|Interrupted", kopf))


def reproschritte(text):
    """Die Zeile „**Reproschritte**:“ einer Notiz, ohne den Kopf; "" ohne."""
    m = re.search(r"\*\*Reproschritte\*\*:[ \t]*(.+)", text)
    return m.group(1).strip() if m else ""


def _notiz(name):
    """Der Text der Notiz <rolle>/<datei> im Notizordner; "" wenn sie fehlt."""
    try:
        return (NOTIZEN / name).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def behoben_bewiesen(f):
    """Kit-BL-483 (Welle S42): Je Fund im Beutebuch, der an den Menschen eskaliert ist, kein Fund dieser Kaskade ist
    und den doppel.beweis als behoben beweist: (HM-<n>, Beweis, ob der Fix ein Commit dieser Kaskade ist). Im Feld
    (Kaskade 7) behob die Kaskade einen eskalierten Fund; stand bewies es, fakten nicht, und der Berater schrieb ins
    Doc, der Fund widerspreche dem Entscheid, der ihn beheben ließ."""
    diese = {e["nummer"] for e in f["funde"]}
    ergebnis = []
    for hm, felder in beutebuch().items():
        if hm in diese or not felder.get("Status", "").startswith("an Mensch eskaliert"):
            continue
        b = doppel_beweis.beweis(WURZEL, hm)
        if b:
            zeit = git("log", "-1", "--format=%ct", b["fix"]).strip()
            ergebnis.append((hm, b, bool(f["seit"]) and zeit.isdigit() and int(zeit) >= f["seit"]))
    return ergebnis


def zitate(f):
    """(Nummern, Stellen): BL-<n> der Zeile Auftrag und die Stellen in Skizzen-Datei und Backlog, die eine davon oder
    ihre Skizze zitieren, außer ihrer Zeile im Backlog, ihrem Platz in der Liste und ihrer Skizze (K42, 03.12.: die
    Pflichtzeile „nebenbei eingelöst, wer zitiert sie“ blieb ohne Antwort; den Käfig zitierten der Vermerk unter Platz 7
    und BL-45)."""
    auftrag = next((z for z in f["text"].split("\n") if z.startswith("Auftrag: ")), "")
    nummern = sorted(set(re.findall(r"(?<![\w-])BL-(\d+)\b", auftrag)), key=int)
    if not nummern:
        return [], []
    try:  # roh, mit Einrückung und Leerzeilen: zeilen() streift beides ab
        skizzen = plaene("roadmap-skizzen.md").read_text(encoding="utf-8", errors="replace").split("\n")
    except OSError:
        skizzen = []
    eigene = sorted({m.group(1) for m in (re.match(r"## Skizze (\d+): .*\(BL-(\d+)\)", z) for z in skizzen)
                     if m and m.group(2) in nummern})
    muster = re.compile(r"(?<![\w-])BL-(?:" + "|".join(nummern) + r")\b"
                        + (r"|\bSkizze (?:" + "|".join(eigene) + r")\b" if eigene else ""))
    stellen, eigen = [], False
    for i, z in enumerate(skizzen):
        if z.startswith("## "):
            m = re.match(r"## Skizze (\d+):", z)
            eigen = bool(m and m.group(1) in eigene)
        platz = re.match(r"\d+\. BL-(\d+) ", z)
        if eigen or (platz and platz.group(1) in nummern) or not muster.search(z):
            continue
        j = i
        while j > 0 and skizzen[j].startswith(" ") and skizzen[j].strip():
            j -= 1
        punkt = "" if j == i else f" im Punkt „{kurz(skizzen[j].strip(), 80)}“"
        stellen.append(f"{kitpfade.planordner()}/roadmap-skizzen.md Z. {i + 1}{punkt}: {kurz(z.strip(), ZEICHEN)}")
    for z in zeilen(plaene("backlog.md")):
        m = re.match(r"\| BL-(\d+) \|", z)
        treffer = muster.search(z) if m and m.group(1) not in nummern else None
        if treffer:
            von = max(0, treffer.start() - 150)
            stellen.append(f"{kitpfade.planordner()}/backlog.md BL-{m.group(1)}: …{z[von:treffer.end() + 150].strip()}…")
    return [f"BL-{n}" for n in nummern] + [f"Skizze {k}" for k in eigene], stellen


def liste_zu(m):
    """Die Zeilen der Liste „Reihenfolge der kommenden Kaskaden“ in <Plan-Ordner>/roadmap-skizzen.md, die K<m> nennen (K40,
    29.11.: der Consultant nahm das erledigte Gegenlesen von K38 als offen, weil Antwort 5 von K38 es noch so nennt).
    Bis zum Urteil des Claude-Architekten steht dort „offen: Gegenlesen“ (Briefing, Schritt 7)."""
    treffer, drin = [], False
    for z in zeilen(plaene("roadmap-skizzen.md")):
        if z.startswith("**Reihenfolge der kommenden Kaskaden"):
            drin = True
        elif drin and (z.startswith("#") or z.startswith("---")):
            break
        elif drin and re.match(r"\d+\. ", z) and re.search(rf"\bK{m}\b", z):
            treffer.append(z)
    return treffer


def nach_closeout(m):
    """Die Punkte der Skizzen-Datei und ihres Archivs, deren Überschrift „Closeout K<m>“, „Gegenlesen K<m>“,
    „Nachlauf K<m>“ oder „Nachlese K<m>“ nennt, ohne Stand K<m> selbst (K41, 02.12.: der Consultant nahm die Frage
    nach dem echten Bau aus Antwort 5 von K40 als offen; der Punkt Nachlauf K40 in Skizze 4 hatte sie erledigt)."""
    punkte = []
    for name in ("roadmap-skizzen.md", "roadmap-skizzen-archiv.md"):
        try:
            text = plaene(name).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        roh, jetzt = [], None
        for z in text.split("\n"):
            if z.startswith("- **"):
                jetzt = [z]
                roh.append(jetzt)
            elif jetzt is not None and z.startswith("  ") and z.strip():
                jetzt.append(z)
            else:
                jetzt = None
        for punkt in roh:
            voll = " ".join(z.strip() for z in punkt)
            titel = re.match(r"- \*\*(.+?)\*\*", voll)
            if (titel and re.search(rf"(Closeout|Gegenlesen|Nachlauf|Nachlese) K{m}\b", titel.group(1))
                    and not titel.group(1).startswith("Stand K")):
                punkte.append(voll[2:])
    return punkte


def umsetzung(plan, stufe):
    """Der Absatz **Umsetzung:** der Stufe im Plan, in einer Zeile (K41, 02.12.: nach dem Titel der Stufe ordnete der
    Consultant zwei von vier Punkten des Auftrags der falschen Stufe zu)."""
    try:
        text = (WURZEL / plan).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    m = re.search(rf"^## Stufe {stufe}\b.*?(?=^## |\Z)", text, re.M | re.S)
    teil = re.search(r"^\*\*Umsetzung:\*\*(.*?)(?=\n\s*\n|\Z)", m.group(0), re.M | re.S) if m else None
    return " ".join(teil.group(1).split()) if teil else ""


def vorige(f, wozu):
    """Antwort 5 des neuesten Closeouts vor dieser Kaskade, die Commits an ihm und der Beginn dieser Kaskade: Was
    vor ihrem Auftrag erledigt wurde, löste sie nicht ein."""
    for m in range(f["n"] - 1, 0, -1):
        try:
            antworten = abschluss.antworten(neben(f["plan"], f"kaskade-{m}-abschluss-fragen.md")
                                            .read_text(encoding="utf-8"))
        except OSError:
            continue
        if any(v.strip() for v in antworten.values()):
            break
    else:
        print("Kein früherer Closeout mit Antworten.")
        return
    offen = antworten.get(5, "").strip()
    print(f"Offen nach dem letzten Closeout (K{m}, Antwort 5), {wozu}: " + (kurz(offen, VORIGE) if offen else "nichts"))
    buch = beutebuch()
    for zeile in notizen_im_text(offen, buch):  # Kit-BL-600: was seither zu ihren Notizen entschieden ist
        print(zeile)
    for hm in dict.fromkeys(re.findall(r"\bHM-\d+\b", offen)):  # Welle S90 (Kit-BL-628): ebenso zu ihren Funden
        status = buch.get(hm, {}).get("Status", "")
        if status.startswith(ENDGUELTIG):
            print(f"- {hm} steht dort noch; heute ist er {kurz(status, 160)}: keine Frage an den Menschen mehr "
                  "(Kit-BL-628).")
    danach = git("log", "-3", "--format=%h %ad %s", "--date=format:%d.%m. %H:%M", "--",
                 rel(neben(f["plan"], f"kaskade-{m}-abschluss.md")),
                 rel(neben(f["plan"], f"kaskade-{m}-abschluss-fragen.md"))).split("\n")
    print(f"- Commits an diesem Closeout, das neueste zuerst: {'; '.join(kurz(z, 120) for z in danach if z) or '—'}")
    liste = liste_zu(m)
    for z in liste:
        print(f"- In der Liste der Kaskaden jetzt: {kurz(z, ZEICHEN)}")
    if liste and "gegen" in offen.lower() and not any("offen: Gegenlesen" in z for z in liste):
        print(f"- Dort steht kein „offen: Gegenlesen“: Das Gegenlesen von K{m} ist erledigt, es gehört nicht zu dem, "
              "was offen ist.")
    spaeter = nach_closeout(m)
    for punkt in spaeter:
        print(f"- Nach dem Closeout K{m} in der Skizzen-Datei: {kurz(punkt, VORIGE)}")
    if spaeter:
        print(f"- Was dort steht, ist seit dem Closeout K{m} entschieden oder erledigt: Eine Frage aus seiner Antwort 5, "
              "die dort beantwortet ist, ist nicht mehr offen.")
    beginn = (git("log", "--format=%ad", "--date=format:%d.%m. %H:%M", "--", f"{f['plan'][:-3]}/auftrag.md")
              .split() or ["—", "—"])
    print(f"- Kaskade {f['n']} beginnt mit dem Auftrag ({' '.join(beginn[-2:])}); was davor erledigt wurde, löste sie "
          "nicht ein.")


def faelle_im_test(pfad):
    """Die Namen der Fälle eines Abnahmetests in Python, in der Folge der Datei (Welle S71, Kit-BL-569); leer, wenn er
    fehlt, kein Python ist oder sich nicht lesen lässt. In Kaskade 6 von `Feld L` nannte der Berater einen Punkt offen,
    „ein Beleg dafür fehlt“, obwohl test_cmd_spieltag_ohne_datenbank ihn prüfte: Die Belege nannten nur die
    Datei."""
    pfad = Path(pfad)
    if pfad.suffix != ".py":
        return []
    try:
        return list(testanpassung.faelle(ast.parse(pfad.read_text(encoding="utf-8"))))
    except (OSError, UnicodeDecodeError, SyntaxError, ValueError):
        return []


def antwort_1(f):
    auftrag_zeile = next((z for z in f["text"].split("\n") if z.startswith("Auftrag: ")), "")
    if auftrag_zeile:
        print(f"Zeile {kurz(auftrag_zeile, 2 * PUNKT)}")
    # Welle S7c: In der Probe an K44 hielt der Berater die Tabelle für alle Punkte; der zweite Satz der Zeile blieb
    # ohne Urteil. Hat die Zeile mehr als einen Satz, ist jeder ein Punkt, und die Tabelle trägt die Entscheide dazu.
    saetze_der_zeile = saetze(auftrag_zeile[len("Auftrag: "):])
    if len(saetze_der_zeile) > 1:
        print("Punkte der Zeile Auftrag (je Punkt ein Urteil, auch für einen, den keine Stufe baut):")
        for i, satz in enumerate(saetze_der_zeile, 1):
            print(f"{i}. {kurz(satz, 2 * PUNKT)}")
    pfad = WURZEL / f["plan"][:-3] / "auftrag.md"
    punkte = entscheide(pfad.read_text(encoding="utf-8")) if pfad.is_file() else []
    print(f"{'Entscheide dazu' if len(saetze_der_zeile) > 1 else 'Punkte des Auftrags'} (Tabelle Entscheide, "
          f"{rel(pfad)}):")
    for zeile in punkte or ["keine Tabelle Entscheide"]:
        print(f"- {zeile}")
    print("Stufen mit Commit, Abnahmetest und Umsetzung (ein Punkt gehört zu jeder Stufe, deren Umsetzung ihn baut, "
          "oft zu mehreren; der Titel der Stufe reicht dafür nicht):")
    for e in f["stufen"]:
        try:
            abnahme = bauauftrag.lies(WURZEL, f["plan"], e["stufe"]).abnahme
            tests = ", ".join(x.ziel for x in abnahme)
        except bauauftrag.AuftragFalsch:
            abnahme, tests = [], "Abnahmetest nicht lesbar"
        print(f"- Stufe {e['stufe']} {e['titel']}: {e['commit']} ({e['zeit']}), {tests or 'ohne Abnahmetest'}, "
              f"Abnahme gleich Vorlage {e['abnahme']}")
        namen = [n for x in abnahme for n in faelle_im_test(WURZEL / x.ziel)]  # Welle S71 (Kit-BL-569)
        if namen:
            print("  Fälle im Abnahmetest (ein Fall, dessen Name einen Punkt trifft, belegt ihn): " + ", ".join(namen))
        print(f"  Umsetzung: {kurz(umsetzung(f['plan'], e['stufe']) or '—', VORIGE)}")
    suite = next(((name, z, alle) for rolle, name, z, alle in logs(f["n"], f["seit"]) if rolle == "suite"), None)
    print("Letzte volle Suite: " + (f"{kurz((suite[2] or ['leer'])[-1])} ({suite[0]}, {suite[1]})" if suite
                                    else "kein Log der vollen Suite seit dem Beginn der Kaskade (.team-logs/"
                                         "volle-suite-<zeit>.log oder suite-k<N>.log), offen"))
    logs_je_rolle(f, je_fund=False)  # Welle S7c: die Qualitäts-Gates, und wie Loop und Rollen liefen


def logs_je_rolle(f, je_fund=True):
    """Je Rolle die Logs seit dem Beginn der Kaskade, das neueste zuerst: die letzte Zeile, mit je_fund bei Frank und
    Axel die Zeilen je Fund; ein älteres Log derselben Rolle als abgelöst; eine Rolle ohne Log als nicht gelaufen."""
    print("Logs je Rolle (.team-logs/, das neueste zuerst):")
    gezeigt = {}
    for rolle, name, z, alle in logs(f["n"], f["seit"]):
        if rolle == "suite":
            continue
        fund = [x for x in alle if re.match(r"(HM|AX)-\d+ |offen", x)][:10] \
            if je_fund and rolle in ("frank", "axel") else []
        art = (f"älter, abgelöst durch {gezeigt[rolle]}" if rolle in gezeigt else
               "je Fund" if fund else "letzte Zeile")
        gezeigt.setdefault(rolle, name)
        for zeile in (fund or alle[-1:]) or ["leer"]:
            print(f"- {name} ({z}, {art}): {kurz(zeile)}")
    for rolle in ROLLEN:
        if rolle not in gezeigt:
            print(f"- {rolle}: kein Log, lief in dieser Kaskade nicht")


def antwort_2(f):
    print("Stufen (Versuche; Werkbank-Sekunden des Commits, ohne die volle Suite vor jeder Stufe):")
    summe = 0.0
    for e in f["stufen"]:
        sek = e["sekunden"].split(" ")[0]
        try:
            summe += float(sek.replace(".", "").replace(",", "."))
        except ValueError:
            pass
        print(f"- Stufe {e['stufe']} ({e['commit']}): {e['versuche']}, {sek} s")
    print(f"- Summe: {format(summe, '.1f').replace('.', ',')} s")
    stamm = Path(f["plan"]).stem
    uebergaben = sorted((NOTIZEN / "bau").glob(f"*{stamm}*")) if (NOTIZEN / "bau").is_dir() else []
    print("Übergaben von bau (notizen/bau/): " + ("" if uebergaben else "keine, bau hielt nicht"))
    for pfad in uebergaben:
        versuche = [kurz(z) for z in zeilen(pfad) if z.startswith("Versuch ")][:6]
        print(f"- {pfad.name}: " + ("; ".join(versuche) or "ohne Zeile Versuch"))
    laeufe = []
    for d in f["protokoll"]:
        if str(d.get("quelle") or "").split("#")[0] == f["plan"] and d.get("art") in ("plan", "aushaertung"):
            if not laeufe or (str(d.get("quelle")).endswith("#schnitt") and d.get("versuch") == 1):
                laeufe.append([])
            laeufe[-1].append(d)
    entwuerfe = []
    for pfad in sorted((NOTIZEN / "plan").glob(f"{stamm}-*.md")):
        m = re.search(r"-(\d{4})(\d\d)(\d\d)-(\d\d)(\d\d)(\d\d)\.md$", pfad.name)
        if m:
            kopf = zeilen(pfad)[:3]
            entwuerfe.append(("{}-{}-{}T{}:{}:{}".format(*m.groups()), pfad,
                              next((z for z in kopf if z.startswith("Halt: ")), "ohne Zeile Halt")))
    print(f"plan zu diesem Plan (notizen/protokoll.jsonl): {len(laeufe)} Läufe; ein Lauf beginnt mit dem Schnitt, "
          "ein Halt steht im Entwurf unter notizen/plan/ oder ist die abgelehnte letzte Anfrage eines Laufs")
    for i, lauf in enumerate(laeufe):
        von, bis = str(lauf[0].get("zeit")), str(lauf[-1].get("zeit"))
        naechster = str(laeufe[i + 1][0].get("zeit"))[:19] if i + 1 < len(laeufe) else "9"
        halte = [f"Halt (Entwurf {e[1].name}): {kurz(e[2][6:])}" for e in entwuerfe if von[:19] <= e[0] < naechster]
        letzte = lauf[-1]
        if not halte and letzte.get("exit") not in (0, None):  # K41: Halt im Schnitt, plan schrieb keinen Entwurf
            halte = [f"Halt nach der letzten Anfrage, ohne Entwurf ({zeit(str(letzte.get('zeit')))[7:]} "
                     f"{str(letzte.get('quelle')).split('#')[-1]}: {kurz(grund(letzte), 90)})"]
        arten = ", ".join(f"{a} {sum(d.get('art') == a for d in lauf)}" for a in ("plan", "aushaertung"))
        print(f"- Lauf {i + 1}: {zeit(von)} bis {zeit(bis)[7:]}, {len(lauf)} Anfragen ({arten}); "
              + ("; ".join(halte) or "ohne Halt"))
    neu = [f"{zeit(str(d.get('zeit')))[7:]} {str(d.get('quelle')).split('#')[-1]}: {kurz(grund(d), 90)}"
           for lauf in laeufe for d in lauf[:-1] if d.get("exit") not in (0, None)]
    if neu:
        print("Antwort des Modells abgelehnt, im selben Lauf noch einmal gefragt (kein Halt): " + "; ".join(neu))
    kosten = abschluss.kosten(WURZEL, f["n"])
    print("Kosten wie im Ledger (.budget-ledger): " + ("; ".join(f"{r} {u.replace('.', ',')} USD ({a})"
                                                                for r, u, a in kosten) or "keine Zeile, offen"))
    for zeile in zeilen(WURZEL / ".budget-ledger"):
        teile = [t.strip() for t in zeile.split("|")]
        if len(teile) >= 7 and teile[1] == str(f["n"]):
            notiz = " | ".join(teile[6:])
            belege = {}  # je Sitzung das Ende ihrer letzten Buchung, aus den Belegen der Zeile (K40, 29.11.)
            for m in re.finditer(r'"transkript":"([0-9a-f]{8})[0-9a-f-]*"(?:,"von":"[^"]*")?,"bis":"([^"]+)"', notiz):
                belege[m.group(1)] = m.group(2)
            if belege:
                print(f"- {teile[5]}: Sitzungen laut den Belegen der Zeile, je bis zum Ende der letzten Buchung (UTC): "
                      + ", ".join(f"{k} bis {zeit(v)}Z" for k, v in belege.items())
                      + f"; die Notiz hat {len(notiz)} Zeichen, mehr als Zahl und Sitzungen braucht die Antwort nicht")
                continue
            sitzungen = {}  # ohne Belege: Kennung einer Sitzung (acht Zeichen, Ziffer und Buchstabe), erstes Fenster
            for m in re.finditer(r"\b([0-9a-f]{8})\b(?: (bis|ab) ([0-9:]+Z))?", notiz):
                k = m.group(1)
                if re.search(r"[a-f]", k) and re.search(r"\d", k) and not sitzungen.get(k):
                    sitzungen[k] = f"{m.group(2)} {m.group(3)}" if m.group(2) else ""
            print(f"- {teile[5]}: Sitzungen der Notiz: "
                  + (", ".join(f"{k} {w}".strip() for k, w in sitzungen.items()) or "keine")
                  + f"; die Notiz hat {len(notiz)} Zeichen, mehr als Zahl und Sitzungen braucht die Antwort nicht")
    print("plan, aushaertung und bau laufen lokal, ohne USD.")


def franks_test(nummer, reproducer):
    """BL-438 (Skizze H, Welle S22): Liegt der Reproducer eines Funds nicht unter dem Testordner, aber Franks Fassung
    im Auftrag (frank.quelle_pfad, K29), läuft sie in einer Wegwerf-Kopie des Arbeitsbaums (bausteine.kopie; das
    Projekt bleibt, wie es ist). Liefert quelle, gruen, ausgabe, den Commit des Auftrags und die Commits unter dem
    Produktivcode seither; ohne Franks Fassung None. Im Feld (2026-12-13) nannte fakten „gibt es nicht“, und der
    Consultant empfahl einen neuen Test und eine Kaskade für zwei Funde, die der Fix eines dritten schon behoben
    hatte: Franks Test war grün, ohne Änderung."""
    quelle = frank.quelle_pfad(nummer, reproducer)
    if not (WURZEL / quelle).is_file():
        return None
    with bausteine.kopie(WURZEL) as ort:
        ziel = Path(ort) / reproducer
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_bytes((WURZEL / quelle).read_bytes())
        erg = bausteine.abnahme(ort, [reproducer])
    auftrag = git("log", "-1", "--format=%h", "--diff-filter=A", "--", quelle).strip()
    seither = [z for z in git("log", "--reverse", "--format=%h %s", f"{auftrag}..HEAD", "--",
                              kitpfade.produktivcode()).split("\n") if z] if auftrag else []
    # Rot ist nur ein Lauf, der sammelt und an einer Prüfung scheitert; ein Fehler beim Sammeln sagt nichts
    rot = erg["code"] != 0 and erg.get("gescheitert", 0) > 0 and not erg.get("fehler", 0)
    return {"quelle": quelle, "gruen": erg["code"] == 0, "rot": rot, "ausgabe": erg["ausgabe"], "auftrag": auftrag,
            "seither": seither}


def franks_zeile(reproducer, t, gegen_auftrag=False):
    """Die Zeile zu franks_test (BL-438): wo Franks Fassung liegt, ihr Urteil jetzt und was daraus folgt. Widerspricht
    der Fund dem Auftrag (gegen_auftrag, zusagen.widerspricht), beweist ein roter Test keinen Fehler (Welle S88,
    Kit-BL-613): Im Feld stand hier „Der Fehler besteht“, und das Programm tat, was der Auftrag verlangt."""
    zeile = (f"  Reproducer-Test {reproducer}: nicht unter {kitpfade.testordner()}/; Franks Fassung liegt unter "
             f"{t['quelle']}")
    if not t["gruen"]:
        letzte = [z for z in str(t["ausgabe"]).splitlines() if z.strip()][-1:]
        ende = kurz(letzte[0] if letzte else "-", 120)
        if t["rot"] and gegen_auftrag:
            return zeile + (f"; jetzt ist sie rot ({ende}): Sie verlangt, was dem Auftrag widerspricht, ein Fehler des "
                            "Programms ist das nicht.")
        if t["rot"]:
            return zeile + f"; jetzt ist sie rot ({ende}): Der Fehler besteht."
        return zeile + f"; jetzt läuft sie nicht sauber ({ende}): Ob der Fehler besteht, sagt das nicht."
    zeile += ("; jetzt ist sie grün, ohne Änderung: Der Fehler, den sie zeigt, ist behoben. Beim Auftrag"
              + (f" ({t['auftrag']})" if t["auftrag"] else "") + " war sie rot (Frank legt einen Auftrag nur mit "
              "rotem Test an)")
    if t["seither"]:
        zeile += "; seither änderten den Produktivcode: " + "; ".join(kurz(c, 90) for c in t["seither"][:5])
    return zeile + (". Die Frage an den Menschen ist, ob der Fund überholt ist (Doppel eines Funds, dessen Fix ihn "
                    "behob), nicht ein neuer Test.")


def akte_zeile(nummer):
    """BL-438: Die neueste Akte zum Fund (frank.akte): Ursache und der erste Schritt des Fix-Plans, gekürzt; sonst
    None. Im Feld stand dort „Nichts ändern“, und die Belege nannten es nicht."""
    pfad = frank.akte(WURZEL, nummer)
    if not pfad:
        return None
    text = (WURZEL / pfad).read_text(encoding="utf-8", errors="replace")
    ursache = next((z.strip() for z in text.splitlines() if z.startswith("Ursache:")), "")
    plan = text.split("Fix-Plan", 1)[1] if "Fix-Plan" in text else ""
    schritt = next((z.strip() for z in plan.splitlines() if re.match(r"\d+\.\s", z.strip())), "")
    return (f"  Akte {Path(pfad).stem} ({pfad}): {kurz(ursache or '-', ZUSAGE)}"
            + (f" Fix-Plan: {kurz(schritt, ZUSAGE)}" if schritt else ""))


def antwort_3(f):
    buch = beutebuch()
    print(f"Funde dieser Kaskade ({len(f['funde'])}, {kitpfade.beutebuch()}):")
    for e in f["funde"]:
        felder = buch.get(e["nummer"], {})
        print(f"- {e['nummer']} ({e['schweregrad']}): {e['status']}. {e['titel']}")
        # Welle S7c: In der Klammer vor dem Schweregrad übersah der Berater in der Probe an K44 einen gelegten Köder.
        print(f"  Angreifer: {kurz(e['angreifer'], ZUSAGE)}")
        print(f"  Zusage: {kurz(felder.get('Erwartung', '—'), ZUSAGE)}")
        print(f"  Ort des Fixes: {kurz(felder.get('Ort des Fixes', '—'))}; Reproducer-Test: "
              f"{kurz(felder.get('Reproducer-Test', '—'))}")
        test = re.search(r"`([^`]+)`", felder.get("Reproducer-Test", ""))
        if test and not (WURZEL / test.group(1)).exists():
            weg = git("log", "-1", "--diff-filter=D", "--format=%h %ad", "--date=format:%d.%m. %H:%M", "--",
                      test.group(1)).strip()
            franks = None if weg else franks_test(e["nummer"], test.group(1))
            if franks:
                print(franks_zeile(test.group(1), franks, *([True] if zusagen.widerspricht(WURZEL, e["nummer"])
                                                            else [])))
            else:
                print(f"  Reproducer-Test {test.group(1)}: " + (f"entfernt in {weg}" if weg else "gibt es nicht"))
        akte = akte_zeile(e["nummer"])
        if akte:
            print(akte)
        gilt = zusagen.hinweis(WURZEL, e["nummer"])  # Welle S88 (Kit-BL-613)
        if gilt:
            print(f"  Der Auftrag gilt vor dem Fund: {gilt}")
        urteil = felder.get(f"Closeout K{f['n']}")
        if urteil:  # K41, 02.12.: ohne die Zeile nannte der Consultant zwei zurückgenommene Fixe „Zusage erfüllt“
            print(f"  Closeout K{f['n']} (Urteil des Architekten, es gilt vor dem Log von frank): "
                  f"{kurz(urteil, ZUSAGE)}")
        m = re.search(r"\b([0-9a-f]{7,40})\b", e["status"])
        if not m:
            continue
        fix = m.group(1)
        nachricht = git("show", "-s", "--format=%B", fix)
        versuche = abschluss._trailer(nachricht, "Versuche") or "—"
        sekunden = (abschluss._trailer(nachricht, "Sekunden") or "—").split(" ")[0].replace(".", ",")
        dateien = [z.split("\t") for z in git("show", "--numstat", "--format=", fix).split("\n") if z]
        print(f"  Fix {fix}: {versuche}, {sekunden} s; "
              + ", ".join(f"{d[2]} (+{d[0]} -{d[1]})" for d in dateien if len(d) == 3))
        geaendert = [z for z in git("show", "--format=", fix, "--", kitpfade.produktivcode()).split("\n")
                     if z[:1] in ("+", "-") and not z.startswith(("+++", "---"))]
        for zeile in geaendert[:DIFF]:
            print(f"    {kurz(zeile)}")
        if len(geaendert) > DIFF:
            print(f"    … {len(geaendert) - DIFF} Zeilen mehr: git show {fix} -- {kitpfade.produktivcode()}")
        nr = e["nummer"].split("-")[1]
        for d in f["protokoll"]:
            if str(d.get("quelle") or "").startswith(f"{kitpfade.frank_ordner()}/hm-{nr}.md") and d.get("art") == "bau" \
                    and d.get("exit") not in (0, None):
                print(f"  bau ohne Erfolg, {zeit(str(d.get('zeit')))}: {grund(d)}")
    logs_je_rolle(f)
    notizen = notizen_der_rollen(Path(f["plan"]).stem)
    print("Notizen der Rollen (eine Vermutung ist kein Fund, sie nennst du; eine leere Antwort ist weder Fund noch "
          "Vermutung, nur ein verworfener Versuch):")
    for name, kopf, warum, entwuerfe in notizen:
        print(f"- {name}: {kurz(kopf)}" + (f"; {kurz(warum, PUNKT)}" if warum else ""))
        d = doppel(warum, buch) if kopf.startswith("Vermutung") else None
        if d:
            print(f"  {d[0]}: {d[1]}; die Vermutung ist damit erledigt, nicht offen")
        elif kopf.startswith("Vermutung") and ungeprueft(_notiz(name)):
            print("  ungeprüft: Ihr Test lief nie bis zu einer Prüfung, sie ist also nicht widerlegt; was zu tun ist, "
                  "sagt Antwort 5 (Kit-BL-551)")
        for entwurf in entwuerfe:  # Kit-BL-600: dieselbe Nummer allein heißt nicht derselbe Fund
            print(f"  Entwurf {kurz(entwurf)}: {stand_des_entwurfs(entwurf, buch)}")
    if not notizen:
        print("- keine")
    vorige(f, "für die Frage, was dieser Lauf nebenbei einlöste")
    for hm, b, hier in behoben_bewiesen(f):
        print(f"- Vom Kit bewiesen (es gilt vor dem Closeout oben): {hm} ist {doppel_beweis.beschreibung(b)}; "
              + ("der Fix ist ein Commit dieser Kaskade: eingelöst" if hier else "der Fix liegt vor dieser Kaskade")
              + " (Kit-BL-483).")
    namen, stellen = zitate(f)
    if namen:
        print(f"Stellen, die {' oder '.join(namen)} zitieren (ohne ihre Zeile im Backlog, ihren Platz und ihre Skizze), "
              "für die Pflichtzeile: Setzt eine voraus, was diese Kaskade gebaut hat, ist sie eingelöst oder ihre "
              "Prämisse überholt; je Stelle eingelöst oder nicht, in Antwort 3:")
        for stelle in stellen or ["keine"]:
            print(f"- {stelle}")


def antwort_5(f):
    print("Was offen ist (je mit Befehl oder Frage an den Menschen; nicht der zweite Lauf von abschluss):")
    punkte, nicht = [], []
    buch = beutebuch()
    for e in f["funde"]:
        if not e["status"].startswith(ENDGUELTIG):
            hinweis = ""  # BL-438: Ist Franks Test jetzt grün, fragt er nach überholt, nicht nach einem Test
            test = re.search(r"`([^`]+)`", buch.get(e["nummer"], {}).get("Reproducer-Test", ""))
            if test and not (WURZEL / test.group(1)).exists():
                franks = franks_test(e["nummer"], test.group(1))
                if franks and franks["gruen"]:
                    hinweis = ("; Franks Test ist jetzt grün, der Fehler also behoben (Belege in Antwort 3): Frage an "
                               "den Menschen, ob der Fund überholt ist")
            gilt = "" if hinweis else zusagen.hinweis(WURZEL, e["nummer"])  # Welle S88 (Kit-BL-613)
            hinweis = hinweis or (f". {gilt}" if gilt else "")
            punkte.append(f"Fund {e['nummer']}: {e['status']}{hinweis}")
        elif not e["status"].startswith("erledigt"):  # überholt: Fehlalarm oder Doppel, sein Urteil steht im Fund
            nicht.append(f"Fund {e['nummer']}: {e['status']}")
    for hm, b, _ in behoben_bewiesen(f):  # Kit-BL-483: gilt vor dem, was ein früherer Closeout zu ihm fragte
        punkte.append(f"Fund {hm}: an Mensch eskaliert, vom Kit bewiesen {doppel_beweis.beschreibung(b)}. "
                      f"{doppel_beweis.frage(hm, b)}")
    for rolle, name, z, alle in logs(f["n"], f["seit"]):
        m = re.search(r"nicht geprüft (\d+)", (alle or [""])[-1])
        if m and int(m.group(1)) > 0:
            punkte.append(f"{name}: {kurz(alle[-1])}")
    for name, kopf, warum, entwuerfe in notizen_der_rollen(Path(f["plan"]).stem):
        if not kopf.startswith("Vermutung"):
            continue
        d = doppel(warum, buch)
        if d:
            nicht.append(f"{name}: Vermutung, Doppel von {d[0]}, und {d[0]} ist {d[1]}")
            continue
        ohne = [x for x in entwuerfe if not entwurf_im_buch(x, buch)]  # Kit-BL-600: Nummer und Titel
        text = _notiz(name)
        if ungeprueft(text):  # Kit-BL-551: ungeprüft heißt nicht widerlegt
            schritte = reproschritte(text)
            frage = ((f"; Reproschritte: {kurz(schritte, 240)}" if schritte else "")
                     + f". {UNGEPRUEFT_FRAGE}{handabnahme.probieren(WURZEL)}")
        else:
            frage = f". {VERMUTUNG_FRAGE}"
        anderer = anderer_fund(ohne[0], buch) if ohne else ""
        belegt = (f" ({ohne[0].partition(' — ')[0]} ist dort ein anderer Fund: {kurz(anderer, 120)}; die Nummer eines "
                  "Entwurfs ist nur vorgemerkt, Kit-BL-600)") if anderer else ""
        punkte.append(f"{name}: {kurz(kopf)}" + (f"; Entwurf {kurz(ohne[0], 120)}, nicht im Beutebuch{belegt}" if ohne
                                                 else "") + frage)
    for punkt in punkte or ["aus Funden, Logs und Notizen der Rollen: nichts"]:
        print(f"- {punkt}")
    if nicht:
        print("Nicht offen (erledigt, überholt oder Doppel; nennen ja, eine Frage an den Menschen nicht):")
        for punkt in nicht:
            print(f"- {punkt}")
    vorige(f, "was davon noch offen ist, gehört dazu")


def antwort_6(f):
    if any(not f["antworten"].get(k, "").strip() for k in range(1, 6)):
        print("Erst die Antworten 1 bis 5: Antwort 6 trägt nur, was dort steht.")
    for k in range(1, 6):
        print(f"Antwort {k}: {f['antworten'].get(k, '').strip() or 'offen'}")
    print(FORM)
    if f["antworten"].get(6, "").strip():
        fehler = menschenfehler(f["antworten"][6], f["antworten"])
        print("Antwort 6 steht: " + (f"Formfehler: {', '.join(fehler)}" if fehler else "in Form"))


PLATZHALTER = "<deine Antwort>"


def eintrag(plan, wo, was=PLATZHALTER):
    """Der Aufruf, der eine Antwort einträgt, in einem Codeblock (Welle S121, Kit-BL-774)."""
    zeile = f"{aufruf()} {plan} --antwort {wo}"
    return "```\n" + (f'{zeile} "{was}"' if wo == "kit" else kitpfade.mit_text(zeile, was)) + "\n```"


def eintragen(plan, n, fragen, text, antwort):
    """`--antwort <1 bis 6>` mit dem Text dahinter, `--antwort kit "<Wert>"` für die Zeile der Kit-Meldungen (Welle
    S121, Kit-BL-774): schreibt die Fragen-Datei und liefert True; sonst sagt es, was fehlt."""
    wo, wert = antwort[0], " ".join(antwort[1:]).strip()
    letzte = 6 if re.search(r"^## 6\. ", text, re.M) else 5
    if wo != "kit" and wo not in map(str, range(1, letzte + 1)):
        print(f"Eine Antwort {wo} gibt es hier nicht, nur 1 bis {letzte} und kit"
              + (" („Für Menschen“ schreibt das Modell)." if wo == "6" else ".") + " Es ist nichts eingetragen.")
        return False
    if neben(plan, f"kaskade-{n}-abschluss.md").exists():
        print(f"Das Doc von Kaskade {n} steht schon, die Antworten sind darin. Es ist nichts eingetragen; weiter mit "
              "dem Schritt, den stand nennt.")
        return False
    wert = wert or kitpfade.eingabe().strip()
    if not wert or wert == PLATZHALTER:
        print("Hinter dem Aufruf steht kein Text. Es ist nichts eingetragen. So geht es, in einem Aufruf:")
        print(eintrag(plan, wo, "keine" if wo == "kit" else PLATZHALTER))
        return False
    stand = abschluss.antworten(text).get(int(wo), "") if wo != "kit" else abschluss.kit_meldungen(text)
    neu = (abschluss.mit_kit_zeile(text, " ".join(wert.split())) if wo == "kit" else
           abschluss.eintragen(text, int(wo), wert))
    fragen.write_text(neu, encoding="utf-8", newline="\n")
    was = f"Die Zeile „{abschluss.KIT_ZEILE}:“" if wo == "kit" else f"Antwort {wo}"
    print(f"{was} ist {'ersetzt' if stand else 'eingetragen'} ({len(wert)} Zeichen).")
    return True


def teile_von(text, n=TEIL):
    """Der Text in Teilen zu höchstens n Zeichen, nur an Zeilenenden geschnitten; eine längere Zeile steht allein."""
    teile, jetzt = [], ""
    for zeile in text.splitlines(keepends=True):
        if jetzt and len(jetzt) + len(zeile) > n:
            teile.append(jetzt)
            jetzt = ""
        jetzt += zeile
    return teile + [jetzt] if jetzt or not teile else teile


def kit_zeile(plan, text):
    """Ist die Zeile „Kit-Meldungen dieser Kaskade:“ der Fragen-Datei offen (Welle S6), die Belege dafür und der Aufruf,
    der sie einträgt; sonst nichts. Liefert True, wenn sie offen ist."""
    if abschluss.kit_meldungen(text) != "":
        return False
    print(f"Offen ist zuerst die Zeile „{abschluss.KIT_ZEILE}:“ vor Abschnitt 1 (Skizze H, Welle S6): was diese "
          "Kaskade ans Kit gemeldet hat — keine, gemeldet (Datei) oder abgelegt (Datei).")
    _wert, hinweis = abschluss.kit_vorbelegung(WURZEL)
    print(hinweis.strip() or "Keine Kit-Datei weicht von team/.kit-stand ab.")
    meldungen = sorted(plaene("kit-meldungen").glob("*.md")) if plaene("kit-meldungen").is_dir() else []
    print("Meldungen im Plan-Ordner (kit-meldungen/): " + (", ".join(rel(m) for m in meldungen) or "keine"))
    print("Trag sie ein, in einem Aufruf; er zeigt gleich die Belege für die nächste offene Antwort:")
    print(eintrag(plan, "kit", "<keine, gemeldet (Datei) oder abgelegt (Datei)>"))
    return True


def main(argv=None, wurzel=None, antwort=None):
    """Die Stütze `fakten` (Welle S7b): argv ist [<plan>, [<antwort 1 bis 6>, [<teil>]]], wurzel die Wurzel des
    Projekts (Vorgabe: der aktuelle Ordner). Mit antwort, den Worten hinter --antwort, trägt es erst ein (eintragen)."""
    global WURZEL, NOTIZEN
    WURZEL = Path(wurzel or Path.cwd()).resolve()
    NOTIZEN = WURZEL / (os.environ.get("WERKBANK_NOTIZEN") or "notizen")
    argv = list(sys.argv[1:] if argv is None else argv)
    if (len(argv) not in (1, 2, 3) or (len(argv) >= 2 and argv[1] not in ("1", "2", "3", "4", "5", "6"))
            or (len(argv) == 3 and not (argv[2].isdigit() and int(argv[2]) >= 1))):
        print(f"Aufruf: {aufruf()} <Plan-Ordner>/team-kaskade-<N>-<name>.md [<antwort 1 bis 6> [<teil>]], und mit "
              "--antwort <1 bis 6> und dem Text dahinter trägt es sie ein")
        return 2
    plan = argv[0].replace("\\", "/")
    try:
        n = abschluss.kaskade(plan)
    except abschluss.AbschlussFalsch:
        print(f"Kein Plan einer Kaskade (<Plan-Ordner>/team-kaskade-<N>-<name>.md oder ralph-kaskade-…): {plan}")
        return 2
    if not (WURZEL / plan).is_file():
        print(f"Plan fehlt: {plan}")
        return 2
    fragen = neben(plan, f"kaskade-{n}-abschluss-fragen.md")
    try:
        text = fragen.read_text(encoding="utf-8")
    except OSError:
        print(f"Fragen-Datei fehlt: erst der Mensch: architekt abschluss {plan} (legt sie an)")
        return 0
    heil, wieder_da = abschluss.mit_ueberschriften(text)  # Kit-BL-741, seit S121 setzt das Kit sie selbst ein
    if wieder_da and not neben(plan, f"kaskade-{n}-abschluss.md").exists():
        text = heil
        fragen.write_text(text, encoding="utf-8", newline="\n")
        print(f"In {rel(fragen)} fehlte {', '.join(f'„{z}“' for z in wieder_da)}; ohne sie zählt die Antwort darunter "
              "nicht. Das Kit hat es eben wieder eingesetzt (Kit-BL-741).")
    if antwort is not None:
        return main([argv[0]], WURZEL) if eintragen(plan, n, fragen, text, antwort) else 2
    antworten = abschluss.antworten(text)
    titel = {int(m.group(1)): m.group(2) for m in re.finditer(r"^## (\d)\. (.+)$", text, re.M)}
    # Ohne Abschnitt 6 (abschluss --lokal, so ruft es das Kit) schreibt das Modell „Für Menschen“ (Welle S7b).
    letzte = 6 if 6 in titel else 5
    offen = [k for k in range(1, letzte + 1) if not antworten.get(k, "").strip()]
    print(f"Fragen-Datei {rel(fragen)}: " + (f"offen Antwort {', '.join(map(str, offen))}" if offen
                                              else "alle Antworten stehen"))
    if len(argv) == 1 and kit_zeile(plan, text):
        return 0
    k = int(argv[1]) if len(argv) >= 2 else (offen[0] if offen else None)
    teil = int(argv[2]) if len(argv) == 3 else 1
    if k is None:
        fehler = menschenfehler(antworten.get(6, ""), antworten) if letzte == 6 else []
        if fehler:
            print(f"Antwort 6 Formfehler: {', '.join(fehler)}; Belege und Form: {aufruf()} {plan} 6")
        else:
            print(f"{'Antwort 6 in Form. ' if letzte == 6 else ''}Der Mensch: architekt abschluss {plan} "
                  f"(schreibt das Doc{'' if letzte == 6 else ', Für Menschen schreibt dabei das Modell'}), dann "
                  "beides committen.")
        return 0
    f = {"plan": plan, "n": n, "text": text, "antworten": antworten, "protokoll": protokoll(), "seit": beginn(plan),
         "stufen": abschluss.stufen(WURZEL, plan) if k in (1, 2) else [],
         "funde": abschluss.funde(WURZEL, plan) if k in (3, 5) else []}
    puffer = io.StringIO()
    with contextlib.redirect_stdout(puffer):
        print(f"Belege für Antwort {k} ({titel.get(k, '?')}). Sie reichen für die Antwort; den ganzen Plan und ein "
              "altes Doc als Muster brauchst du nicht.")
        print(f"Verlangt (Briefing): {verlangt(k) or '—'}")
        if k == 4:
            print("Mehr braucht Antwort 4 nicht.")
        else:
            {1: antwort_1, 2: antwort_2, 3: antwort_3, 5: antwort_5, 6: antwort_6}[k](f)
    teile = teile_von(puffer.getvalue())
    if teil > len(teile):
        print(f"Teil {teil} gibt es nicht: Die Belege für Antwort {k} haben {len(teile)} Teil(e).")
        return 2
    print(teile[teil - 1], end="")
    if len(teile) > 1:
        print(f"[Teil {teil} von {len(teile)} der Belege für Antwort {k}]")
    if teil < len(teile):
        print(f"Noch nicht schreiben. Erst den nächsten Teil: {aufruf()} {plan} {k} {teil + 1}")
        return 0
    if antworten.get(k, "").strip():
        fehler = menschenfehler(antworten[k], antworten) if k == 6 else []
        if fehler:
            print(f"\nJetzt: Antwort 6 in Form bringen ({', '.join(fehler)}), nur aus den Antworten 1 bis 5. Trag die "
                  "neue Fassung ein, in einem Aufruf:")
            print(eintrag(plan, 6))
        else:
            print(f"\nAntwort {k} steht schon ({len(antworten[k].strip())} Zeichen); ändere sie nur, wenn ein Beleg "
                  "oben ihr widerspricht; derselbe Aufruf mit --antwort ersetzt sie.")
        return 0
    print(f"\nJetzt: Antwort {k} schreiben, auf Deutsch (ein Halt, zwei Halte; ein Lauf, nach zwei Läufen), nur aus "
          "diesen Belegen; was sie nicht tragen, schreibst du als offen. Lies vorher nichts weiter.")
    print("Trag sie in einem Aufruf ein, den Editor brauchst du dafür nicht; er zeigt gleich die Belege für die nächste "
          "offene Antwort:")
    print(eintrag(plan, k))
    return 0


if __name__ == "__main__":
    kitpfade.ausgabe_utf8()
    sys.exit(main())
