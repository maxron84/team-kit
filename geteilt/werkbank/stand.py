"""Wo steht die laufende Kaskade — die Gedächtnisstütze des Beraters (Skizze H, Welle S7b; nach `pruefstand/stand.py`
aus `Feld H`, K40, Owner 2026-11-18). Ohne Modell, nur lesen, in einer Sekunde.

Aufruf aus der Wurzel des Projekts: python3 team/werkbank/werkbank.py stand

Druckt die Kaskade N des aktiven Plans (`.ralph-plan`), je Schritt des Ablaufs im Briefing, was es schon gibt (Auftrag,
Plan, Sequenz mit dem letzten Commit, gebaute Stufen, Fragen und Doc des Closeouts), dazu die offenen Funde im
Beutebuch, abweichende Kit-Dateien (Welle S6), den letzten Eintrag im Protokoll der Werkbank, den Arbeitsbaum, die
letzten Commits und den nächsten Schritt. In `Feld H` las die Stütze die Liste der Kaskaden in seiner Skizzen-Datei;
im Kit trägt `.ralph-plan` den Plan (Entscheid des Owners vor S7b: „Kit-Fassung nach Feld H (Recommended)“).
`.ralph-plan` entsteht erst mit der Sequenz; fehlt es, gilt der Plan zum Auftrag der höchsten Kaskade im Plan-Ordner
(Welle S7f, BL-392: In `Feld J` lag der Auftrag von Kaskade 1 committet, und stand nannte trotzdem Schritt 1).
Exit 0.

Welle S19 (Kit-BL-433): Kam nach dem letzten Halt im Protokoll ein Update des Kits (ein Commit an `team/.kit-stand`),
sagt `stand` das und nennt als nächsten Schritt den Neustart ab der Stufe in `.ralph-state`, mit Schritt 2 der Sequenz
(Schritt 1 setzt `.ralph-state` auf 1). Im Feld (2026-12-12) suchte der Berater nach dem Update fast zwei Stunden
die Ursache eines Halts, den das Update schon behoben hatte.

Welle S24 (Kit-BL-442, „proper guidance“): Ist die Kaskade aus `.ralph-plan` abgeschlossen (Doc da) und liegt der
Auftrag einer höheren, gilt die höhere. Bei jedem Fund, der an den Menschen ging, sagt `stand`, ob sein Fehler
behoben ist (doppel.beweis: Franks Test läuft in Kopien des Stands, ohne Modell, das Projekt bleibt unberührt), mit
dem Befehl, der den Status setzt. Gilt der Auftrag der Kaskade einem Fund, der behoben ist, ohne dass das Beutebuch
es sagt, und keinem offenen, sagt `stand` das, und der nächste Schritt ist, den Auftrag neu zu schneiden. Mit solchen
Funden braucht `stand` ein paar Sekunden.

Welle S25 (Kit-BL-444, Kit-BL-445): Liegt der Plan, ohne committet zu sein, und hat ein Lauf von `plan` danach seinen
Entwurf gesichert (das tut er nur, wenn er nicht grün endet), sagt `stand`: nie committen, verwerfen
(`werkbank.py verwerfen <plan>`). Im Feld stand dort „Plan committen; dann aushaertung“, und der Plan trug eine Stufe,
die eine Testdatei aus dem Startblock anlegt. Verlangt der Auftrag eine neue Testdatei, sagt `stand` auch das.

Seit Welle S134 (Kit-BL-817) gilt das auch für einen Plan, der schon committet ist, solange keine Stufe gebaut ist:
In `Feld Q` committete der Berater einen, dessen Lauf rot endete, und danach sah niemand mehr, dass er es war. Auch
aushaertung nimmt so einen nicht an.

Welle S27 (Kit-BL-447, BL-449, BL-450), aus Kaskade 2 im Feld: Steht in `.budget-ledger` eine Zeile uncommittet, sagt
der nächste Schritt, sie mit zu committen (die Startprüfung der Sequenz hielt daran mit Exit 3). Lehnte bau die
letzte offene Stufe ab, weil ihre Abnahmetests ohne Änderung grün sind, geht der Schritt zum Closeout statt zu einem
neuen Lauf der Sequenz (im Feld baute der Berater ihn trotzdem in den Befehl ein, Exit 47). Schritt 4 nennt die
Domäne aus der Konfiguration statt `<domaene>` (der Berater riet den Namen des Projekts).

Welle S37 (Kit-BL-463): Auch der Closeout hat eine Zeile (der Abschluss des Architekten, die Buchung samt Commit des
Ledgers), und vor jeder Zeile steht die Frage, ob der Berater sie selbst fährt (SELBST): Auf A, B oder ja ruft er
`werkbank.py fahren`, und sein Vermittler fährt sie im Terminal (consultant.Fahrer).

Welle S43 (Kit-BL-487): Nach der Buchung kommt Schritt 5, die Handabnahme (handabnahme.py): Hat die Kaskade den
Produktivcode geändert, probiert der Mensch aus, was gebaut ist, bevor die nächste beginnt. Hat die nächste schon
begonnen, aber noch keine Stufe gebaut, wartet sie, bis die Handabnahme eine Antwort trägt (A, B oder C).

Welle S44 (Kit-BL-488, Kit-BL-489): Hielt plan, weil Stufe 1 nichts Neues bringt (Kit-BL-448), nennt stand die grünen
Tests, zählt, wie oft das für diesen Auftrag geschah, und sagt: erst prüfen, ob das Verhalten schon steht; dann ist
der Auftrag hinfällig (werkbank.py verwerfen <auftrag>, Kit-BL-490). Stützt sich ein Auftrag auf eine Vermutung (eine
Notiz einer Prüfrolle ohne roten Test), nennt stand sie mit ihren Reproschritten: erst prüfen, dann planen. Im Feld
baute Kaskade 8 auf einer falschen Vermutung, plan hielt dreimal so, und der Berater schärfte zweimal den Auftrag.

Welle S46 (Kit-BL-494, Kit-BL-495): Vor der Frage zum Selbst-Fahren steht der Satz, den der Berater dem Menschen
sagt: wo die Kaskade steht, was der Lauf tut und wie lange er etwa dauert (was_jetzt_kommt). Im Feld stellte er nur
die vier Zeilen, und der Mensch musste nachfragen. Und vor dem Plan prüft stand den Auftrag mit den Regeln von plan
(planer.auftrag_lesen); ist er nicht in Form, sagt es das und nennt keine Zeile, bis er gerichtet ist.
"""
import json
import os
import re
import subprocess
import time
from datetime import datetime
from pathlib import Path

import abschluss
import aushaertung
import bausteine
import doppel
import handabnahme
import kitpfade
import legacy
import leitfaden
import lmsteuerung
import planer
import spezialist
import strom
import wege

ENDGUELTIG = ("erledigt", "überholt", "ueberholt")  # ueberholt: ohne Umlaut geschrieben (Kit-BL-484)


def _git(wurzel, *args):
    r = subprocess.run(["git", "-C", str(wurzel), *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    return r.stdout.strip() if r.returncode == 0 else ""


def commit(wurzel, pfad):
    """Der letzte Commit an pfad (Kurzhash, Zeit, Betreff), „nicht committet“ oder „nein“, wenn es ihn nicht gibt."""
    if not (Path(wurzel) / pfad).exists():
        return "nein"
    zeile = _git(wurzel, "log", "-1", "--format=%h %ad %s", "--date=format:%d.%m. %H:%M", "--", pfad)
    if not zeile:
        return "nicht committet"
    geaendert = _git(wurzel, "status", "--short", "--", pfad)
    return zeile[:100] + (" (geändert, nicht committet)" if geaendert else "")


def offene_funde(wurzel):
    """Je Fund im Beutebuch, der nicht erledigt oder überholt ist: (HM-<n>, Status)."""
    try:
        text = (Path(wurzel) / kitpfade.beutebuch()).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    funde, nummer = [], None
    for zeile in text.split("\n"):
        m = re.match(r"### (HM-\d+) — ", zeile)
        if m:
            nummer = m.group(1)
            continue
        m = re.match(r"- \*\*Status\*\*: (.*)", zeile)
        if m and nummer:
            if not m.group(1).strip().startswith(ENDGUELTIG):
                funde.append((nummer, m.group(1).strip()))
            nummer = None
    return funde


def seither_erledigt(wurzel, fragen):
    """Welle S90 (Kit-BL-628): je Fund, den Antwort 5 in fragen (den Fragen eines Closeouts) nennt und der heute laut
    Beutebuch oder Archiv erledigt oder überholt ist: (HM-<n>, Status). Antwort 5 bleibt stehen, wie sie geschrieben
    wurde. In `Feld N` stand ein Fund dort noch als offen, war seit zwei Stunden überholt, und der Berater legte ihn
    dem Menschen ein zweites Mal vor: zwei Fragen, fast sechs Minuten."""
    try:
        offen = abschluss.antworten((Path(wurzel) / fragen).read_text(encoding="utf-8", errors="replace")).get(5, "")
    except OSError:
        return []
    status = {}
    for datei in (kitpfade.beutebuch(), kitpfade.beutebuch_archiv()):
        try:
            text = (Path(wurzel) / datei).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for block in re.split(r"(?m)^(?=### )", text):
            kopf = re.match(r"### (HM-\d+) — ", block)
            wert = re.search(r"(?m)^- \*\*Status\*\*: *(.*)$", block)
            if kopf and wert:
                status.setdefault(kopf.group(1), wert.group(1).strip())
    return [(hm, status[hm]) for hm in dict.fromkeys(re.findall(r"\bHM-\d+\b", offen))
            if status.get(hm, "").startswith(ENDGUELTIG)]


def erledigt_satz(erledigt):
    """Der Satz hinter OFFEN_VORLEGEN zu seither_erledigt; leer ohne einen Fund."""
    if not erledigt:
        return ""
    liste = "; ".join(f"{hm}: {status}" for hm, status in erledigt)
    return (f" Schon erledigt, auch wenn Antwort 5 sie noch nennt: {liste}. Das legst du ihm nicht noch einmal vor "
            "(Kit-BL-628).")


def sonst_offen(status, pfade, stamm):
    """Die Pfade aus `git status --short`, die kein Schritt von stand nennt (Welle S36, Kit-BL-470): nicht
    .budget-ledger, nicht der Plan und sein Ordner (Auftrag, Sequenz, Skript, Abnahmetests), nicht Fragen und Doc. Im
    Feld lag eine Kit-Meldung uncommittet; der Berater ließ sie liegen, und der Start hielt daran an (Exit 42)."""
    eigen = {pfade["plan"], pfade["fragen"], pfade["doc"], ".budget-ledger"}
    offen = []
    for zeile in status.split("\n"):
        m = re.match(r"\s*\S{1,2}\s+(.+)$", zeile)  # _git schneidet das Leerzeichen vor der ersten Zeile ab
        if not m:
            continue
        pfad = m.group(1).split(" -> ", 1)[-1].strip().strip('"').rstrip("/")
        if pfad and pfad not in eigen and pfad != stamm and not pfad.startswith(stamm + "/"):
            offen.append(pfad)
    return offen


def entscheide(wurzel, auftrag, hoechstens=6):
    """Welle S38 (Kit-BL-477): die Zeilen unter „## Entscheide“ im Auftrag, höchstens hoechstens, je bis 160 Zeichen;
    ohne Auftrag oder Abschnitt leer. Im Feld empfahl der Berater für einen eskalierten Fund eine Kaskade, obwohl ein
    Entscheid im Auftrag ihm widersprach; stand nannte nur den Pfad des Auftrags."""
    try:
        text = (Path(wurzel) / auftrag).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    m = re.search(r"^## Entscheide[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    zeilen = [z.strip() for z in (m.group(1) if m else "").split("\n") if z.strip().startswith("- ")]
    return [z[:160] for z in zeilen[:hoechstens]]


def axels_befund(wurzel, hm):
    """Welle S38 (Kit-BL-477): die Zeile „Ursache: …“ aus Axels Akte zum Fund hm (Titel mit „(Bezug: HM-<n>)“), bis
    140 Zeichen, mit dem Namen der Akte; sonst leer."""
    ordner = Path(wurzel) / kitpfade.ermittlungsakten()
    for akte in sorted(ordner.glob("AX-*.md")) if ordner.is_dir() else []:
        try:
            text = akte.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if re.search(rf"\(Bezug: {re.escape(hm)}\)", text.split("\n", 1)[0]):
            m = re.search(r"^Ursache: .*$", text, re.M)
            return f"Akte {akte.stem}: {m.group(0)[:140]}" if m else ""
    return ""


def kaskaden_nummern(wurzel):
    """Die Nummern der Kaskaden im Plan-Ordner (Auftrag oder Plan), aufsteigend (Welle S38, Kit-BL-476)."""
    ordner = Path(wurzel) / kitpfade.planordner()
    nummern = set()
    for pfad in ordner.glob("team-kaskade-*") if ordner.is_dir() else []:
        m = re.match(r"team-kaskade-(\d+)-", pfad.name)
        if m:
            nummern.add(int(m.group(1)))
    return sorted(nummern)


def grund_kurz(e):
    """Welle S81 (Kit-BL-592): der Grund eines Eintrags für die Zeile in stand. Endete der Lauf mit einem Fehler, steht
    er ganz da, ohne das vorangestellte „Plan geschrieben: <Pfad>; “: Im Feld sah der Berater nach dem vierten Lauf
    nur „Abnahmetest St“, hielt den Halt für einen zufälligen Formfehler und riet, denselben Lauf noch einmal zu fahren;
    der Grund war ein falscher Pfad im Test. Sonst die ersten 80 Zeichen, wie bisher."""
    grund = str(e.get("grund") or "")
    if e.get("ergebnis") != "fehler":
        return grund[:80]
    return re.sub(r"^Plan geschrieben: \S+; ", "", grund)[:400]


def _sekunde(zeit):
    """Die Zeit eines Eintrags (ISO 8601) als Sekunden seit 1970; None, wenn sie nicht passt."""
    try:
        return datetime.fromisoformat(str(zeit)).timestamp()
    except ValueError:
        return None


def vor_dem_abbruch(wurzel, e):
    """Welle S82 (Kit-BL-595): Endete der letzte Lauf mit Strg+C (Exit 130), was in ihm vorher schiefging, als ein
    Satz: die Halte mit einem Exit außer 0 und 130 (Art, Teil nach # und Grund) und die unbrauchbaren Antworten des
    Modells (Notizen unter <Notizordner>/strom/ aus der Zeit des Laufs) mit ihrer Dauer. Leer, wenn der Eintrag nicht
    mit Exit 130 endet, ihm die Sekunden fehlen oder vorher nichts schiefging. Im Feld hielt der Mensch einen Lauf nach
    66 Minuten an; der Berater sah nur „abgebrochen (Strg+C)“, sagte ihm „kein Fehler“ und bot denselben Lauf an."""
    if not e or e.get("exit") != 130 or not isinstance(e.get("sekunden"), (int, float)):
        return ""
    ende = _sekunde(e.get("zeit"))
    if ende is None:
        return ""
    anfang = ende - float(e["sekunden"]) - 2
    notizen = Path(wurzel) / (os.environ.get("WERKBANK_NOTIZEN") or "notizen")
    halte = []
    try:
        zeilen = (notizen / "protokoll.jsonl").read_text(encoding="utf-8", errors="replace").split("\n")
    except OSError:
        zeilen = []
    for zeile in zeilen:
        try:
            d = json.loads(zeile)
        except ValueError:
            continue
        t = _sekunde(d.get("zeit")) if isinstance(d, dict) else None
        if t is None or not anfang <= t <= ende or d.get("exit") in (0, 130, None) or d.get("ergebnis") != "fehler":
            continue
        teil = str(d.get("quelle") or "").partition("#")[2] or str(d.get("quelle") or "")
        halte.append(f"{d.get('art')} {teil}: Exit {d.get('exit')} ({grund_kurz(d)[:120]})")
    leer, dauer = {}, 0.0
    for notiz in sorted((notizen / "strom").glob("*.md")) if (notizen / "strom").is_dir() else []:
        try:
            t = time.mktime(time.strptime(notiz.name[:15], "%Y%m%d-%H%M%S"))
            text = notiz.read_text(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            continue
        if not anfang <= t <= ende + 2:
            continue
        grund = re.search(r"^# Unbrauchbare Antwort: (.+)$", text, re.MULTILINE)
        sek = re.search(r"^- Dauer: ([\d.]+) s", text, re.MULTILINE)
        grund = grund.group(1).strip() if grund else "unbrauchbar"
        leer[grund] = leer.get(grund, 0) + 1
        dauer += float(sek.group(1)) if sek else 0.0
    if not halte and not leer:
        return ""
    teile = halte[:4] + [f"{k}× {g}" for g, k in leer.items()]
    summe = f", zusammen {dauer / 60:.0f} min" if leer and dauer >= 60 else ""
    return (f"Vor dem Strg+C ging im selben Lauf ({float(e['sekunden']) / 60:.0f} min) schief: {'; '.join(teile)}"
            f"{summe}. Sag dem Menschen das so; „kein Fehler“ stimmt nicht (Kit-BL-595).")


def letzter_eintrag():
    """Der letzte lesbare Eintrag im Protokoll der Werkbank (<Notizordner>/protokoll.jsonl), sonst None."""
    pfad = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "protokoll.jsonl"
    try:
        zeilen = pfad.read_text(encoding="utf-8", errors="replace").strip().split("\n")
    except OSError:
        return None
    for zeile in reversed(zeilen):
        try:
            d = json.loads(zeile)
        except ValueError:
            continue
        if isinstance(d, dict):
            return d
    return None


def stufen_im_plan(text):
    return len(re.findall(r"^## Stufe \d+", text, re.M))


KIT_STAND = "team/.kit-stand"


def update_nach_halt(wurzel, eintrag):
    """Kit-BL-433: Ist eintrag (der letzte im Protokoll) ein Halt, also kein ok, und liegt der letzte Commit an
    team/.kit-stand (den schreibt jedes Update) danach, dieser Commit als „<Kurzhash> <Zeit> <Betreff>“; sonst ""."""
    if not isinstance(eintrag, dict) or eintrag.get("ergebnis") in (None, "ok"):
        return ""
    try:
        halt = datetime.fromisoformat(str(eintrag.get("zeit"))).timestamp()
    except (TypeError, ValueError, OverflowError):
        return ""
    zeile = _git(wurzel, "log", "-1", "--format=%ct %h %ad %s", "--date=format:%d.%m. %H:%M", "--", KIT_STAND)
    zeit, _, rest = zeile.partition(" ")
    if not zeit.isdigit() or int(zeit) <= halt:
        return ""
    return rest[:100]


def kosten_gebucht(wurzel, n):
    """Ob .budget-ledger für Kaskade n schon eine Zeile trägt, die Rohlogs abgerechnet hat: roles oder ralph, wie
    „bereits gebucht“ in kosten.py (Kit-BL-295); die Zeilen des Architekten zählen nicht. Dann bucht team-status
    --rollen-abschluss n nicht noch einmal: Exit 1, „Es wird NICHTS geschrieben“, und die Meldung schlägt --addieren
    oder --ersetzen vor. In `Feld K` lag die Buchung von Kaskade 4 so uncommittet da, und stand nannte trotzdem das
    Buchen (Welle S34, Kit-BL-462)."""
    try:
        zeilen = (Path(wurzel) / ".budget-ledger").read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return False
    for zeile in zeilen:
        teile = [z.strip() for z in zeile.split("|")]
        if len(teile) > 5 and teile[1] == str(n) and teile[5] in ("roles", "ralph"):
            return True
    return False


def _angelegt_um(wurzel, pfad):
    """Die Unix-Zeit des letzten Commits, der pfad anlegte; 0, wenn Git ihn nicht kennt."""
    zeit = _git(wurzel, "log", "-1", "--format=%ct", "--diff-filter=A", "--", pfad)
    return int(zeit) if zeit.isdigit() else 0


def _geaendert_um(wurzel, pfad):
    """Die Unix-Zeit des letzten Commits, der pfad änderte; 0, wenn Git ihn nicht kennt (Welle S98)."""
    zeit = _git(wurzel, "log", "-1", "--format=%ct", "--", pfad)
    return int(zeit) if zeit.isdigit() else 0


def nichts_neues(wurzel, plan, seit=0):
    """Welle S44 (Kit-BL-488): Die Läufe von plan für den Plan plan seit seit (Unix-Zeit), die anhielten, weil eine
    Stufe nichts Neues bringt (planer.ueberfluessig_halt, Kit-BL-448): (Anzahl, Nummer der Stufe beim letzten oder
    None, ob der letzte Lauf von plan für diesen Plan so endete, was ihre Vorlage beim letzten änderte, ohne dass ein
    Test es sieht, sonst ""; das letzte seit Welle S98, Kit-BL-690). Im Feld hielt plan für Kaskade 8 dreimal so: Das
    Verhalten stand schon, weil die Vermutung falsch war, auf der der Auftrag beruhte."""
    pfad = Path(wurzel) / (os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "protokoll.jsonl"
    try:
        zeilen = pfad.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return 0, None, False, ""
    anzahl, stufe, letzter, ungesehen = 0, None, False, ""
    for zeile in zeilen:
        try:
            d = json.loads(zeile)
        except ValueError:
            continue
        if not isinstance(d, dict) or d.get("art") != "plan" or d.get("quelle") != plan:
            continue
        try:
            zeit = datetime.fromisoformat(str(d.get("zeit"))).timestamp()
        except (TypeError, ValueError, OverflowError):
            zeit = 0
        m = re.search(r"Stufe (\d+)(?: bringt nichts Neues|: Kein Test sieht, was ihre Vorlage ändert \((.+?)\)\.)",
                      str(d.get("grund") or ""))
        letzter = bool(m) and zeit >= seit  # Welle S98: ein Halt des Auftrags davor zählt nicht
        if letzter:
            anzahl, stufe, ungesehen = anzahl + 1, int(m.group(1)), m.group(2) or ""
    return anzahl, stufe, letzter, ungesehen


def gruene_tests(wurzel, stamm, stufe, hoechstens=8):
    """Welle S44 (Kit-BL-488): die Namen der Testfunktionen unter <stamm>/stufe-<stufe>/, die plan geschrieben hat
    (solange sie daliegen), höchstens hoechstens."""
    namen = []
    for datei in sorted((Path(wurzel) / stamm / f"stufe-{stufe}").rglob("test_*.py")):
        try:
            namen += re.findall(r"^def (test_\w+)", datei.read_text(encoding="utf-8", errors="replace"), re.M)
        except OSError:
            continue
    return namen[:hoechstens]


MESSBAR = ("im Auftrag unter Entscheide je gewünschter Änderung einen Satz, den man messen kann (wo, wie groß, welcher "
           "Text, welcher Wert), etwa „Der Knopf ‚Hinzufügen‘ steht unter dem Feld und ist so breit wie das Feld.“")


def schritt_ungesehen(plan, auftrag, ungesehen, anzahl):
    """Welle S98 (Kit-BL-690): der Schritt, wenn plan zuletzt hielt, weil kein Test sieht, was die Vorlage ändert, und
    der Plan noch daliegt. Im Feld wünschte sich der Mensch einen Umbau der Seite, stand sagte, das Verhalten stehe
    schon, und der Berater nannte den Umbau erfüllt."""
    text = (f"Schritt 2: Was der Auftrag verlangt, ist noch nicht gebaut: Die Vorlage ändert {ungesehen}, und kein "
            "Test sieht den Unterschied (Kit-BL-690). Sag dem Menschen also nie, es sei schon da, und nimm den Auftrag "
            f"nicht zurück. Der Weg: den Plan verwerfen (werkbank.py verwerfen {plan}), {MESSBAR}, committen; dann der "
            f"Mensch: architekt plan {auftrag}.")
    if anzahl > 1:
        text += (f" Es ist das {anzahl}. Mal für diesen Auftrag. Leg dem Menschen vor: A — noch einmal mit genaueren "
                 "Sätzen; B — die Änderung lassen und den Auftrag zurücknehmen; dazu ein Satz, dass das Kit sie nicht "
                 "prüfen kann, den er mit ./kit-melden.sh meldet.")
    return text


def schritt_nichts_neues(plan, auftrag, stufe, anzahl):
    """Welle S44 (Kit-BL-488): der Schritt, wenn plan zuletzt hielt, weil Stufe stufe nichts Neues bringt, und der Plan
    noch daliegt."""
    text = (f"Schritt 2: Erst prüfen, ob das Verhalten schon steht (Kit-BL-488). Lies die Abnahmetests unter "
            f"{plan[:-3]}/stufe-{stufe}/ (sie sind gegen den heutigen Code grün) und vergleich sie mit dem Auftrag; "
            f"danach den Plan verwerfen (werkbank.py verwerfen {plan}). "
            "Prüfen sie, was der Auftrag verlangt, steht es schon: Der Auftrag ist hinfällig; leg dem Menschen als A "
            f"vor, ihn zurückzunehmen (werkbank.py verwerfen {auftrag}, Kit-BL-490), keine Kaskade dafür. Nur wenn sie "
            "etwas anderes prüfen, richtest du den Auftrag mit ihm. Wie ein Test eine Stufe prüft (die Funktionen oder "
            "den Lauf des ganzen Skripts), legt das Kit fest, nicht der Auftrag: den Lauf nur in der Stufe, die den "
            "Startblock ändert (Welle S12a).")
    if anzahl > 1:
        text += (f" Es ist das {anzahl}. Mal für diesen Auftrag: Ein schärferer Auftrag hat es nicht geändert, das "
                 "Verhalten steht sehr wahrscheinlich schon.")
    return text


VERMUTUNG = re.compile(r"^#\s*Vermutung\b")


def vermutungen(wurzel, auftrag):
    """Welle S44 (Kit-BL-489): Je Notiz, die der Auftrag nennt (<Notizordner>/<rolle>/<name>.md) und deren erste Zeile
    mit „# Vermutung“ beginnt: (Pfad, Reproschritte aus der Zeile „**Reproschritte**:“, bis 240 Zeichen, sonst "");
    ohne eine solche Notiz, aber mit dem Wort Vermutung im Auftrag: [("", "")]. Im Feld beruhte der Auftrag von
    Kaskade 8 auf Marvs Vermutung zu Leerzeichen; ihre Reproschritte zeigten schon das erwartete Verhalten."""
    try:
        text = (Path(wurzel) / auftrag).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    ordner = {"notizen", (os.environ.get("WERKBANK_NOTIZEN") or "notizen").rstrip("/")}
    treffer = []
    for name in dict.fromkeys(re.findall(r"(?<![\w./-])([\w.-]+/[\w.-]+/[\w.-]+\.md)", text)):
        if name.split("/", 1)[0] not in ordner:
            continue
        try:
            notiz = (Path(wurzel) / name).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if VERMUTUNG.match(notiz):
            m = re.search(r"\*\*Reproschritte\*\*:\s*(.+)", notiz)
            treffer.append((name, m.group(1).strip()[:240] if m else ""))
    if not treffer and re.search(r"\bVermutung\b", text):
        treffer.append(("", ""))
    return treffer


def vermutung_satz(treffer, auftrag, probieren=""):
    """Welle S44 (Kit-BL-489): der Satz zu den Vermutungen, auf die sich der Auftrag stützt; leer ohne. probieren ist
    handabnahme.probieren (Welle S115): wie er in PowerShell eine Funktion aufruft."""
    if not treffer:
        return ""
    notizen = [n for n, _ in treffer if n]
    wege = [f"{n}: {r}" for n, r in treffer if n and r]
    return ("Der Auftrag stützt sich auf eine Vermutung ohne roten Test"
            + (f" ({', '.join(notizen)})" if notizen else "")
            + ". Bevor plan läuft, prüfst du sie" + (f" mit ihren Reproschritten ({'; '.join(wege)})" if wege else "")
            + f", in einem Ordner unter {kitpfade.WEGWERF}, mit Attrappen wie ein Test. Zeigt der Lauf schon das erwartete Verhalten, "
            "ist sie falsch: Leg dem Menschen als A vor, den Auftrag zurückzunehmen (werkbank.py verwerfen "
            f"{auftrag}), keine Kaskade dafür (Kit-BL-489).{probieren}")


# Kit-BL-485 (Welle S42): Am Ende von Kaskade 7 gab der Berater dem Menschen einen Befehl zum Abtippen und zwei Fragen
# ohne Empfehlung.
# Welle S53 (Kit-BL-521): Nach Kaskade 13 legte der Berater die Punkte als Tabelle mit den Spalten A, B, C vor (einer
# hatte kein C) und fuhr in derselben Nachricht die Handabnahme; danach fragte er drei Dinge auf einmal, das dritte
# ohne Nummer, mit „Bitte antworte auf 1, 2 und 3 (jeweils A, B oder C)“. Der Owner antwortete „B“ und schrieb dazu:
# „ergibt hier keinen Sinn“. Er antwortet mit einem Buchstaben; der muss eindeutig sein.
OFFEN_VORLEGEN = ("Bevor die nächste beginnt, legst du dem Menschen vor, was Antwort 5 offen lässt, eine Frage je "
                  "Nachricht, nur mit den Buchstaben, die es gibt, deine Empfehlung als A; sind es mehrere Punkte, "
                  "fragst du zuerst: A — alle wie empfohlen, B — einzeln (Kit-BL-521). Nach der Frage wartest du auf "
                  "seine Antwort; einen Befehl, den du darfst, fährst du danach selbst, abtippen lässt du ihn keinen "
                  "(Kit-BL-485).")

# Welle S118 (Kit-BL-756): Zwischen zwei Kaskaden meldete der Mensch einen Fehler, mit „es soll …“ dahinter. Hier stand
# nur, dass die nächste Kaskade beginnt. Der Berater schlug sie vor, und die Frage nach Frank stellte er nie.
WAS_KOMMT = ("Was dann kommt, sagt der Mensch. Meldet er einen Fehler, auch mit „es soll …“, fragst du ihn: A — Frank "
             "behebt es gleich (Frank-Fix); B — die nächste Kaskade behebt es; C — nicht weiter verfolgen "
             "(Kit-BL-756). Will er etwas Neues, beginnt die nächste Kaskade mit dem Auftrag (Kit-BL-462).")


def naechster_schritt(plan, da, gebaut, im_plan, offen_fragen, kit_offen, n, naechste="?", update="",
                      domaene="<domaene>", gebucht=False, hand=None, erledigt=(), leer=False):
    """Der nächste Schritt laut Briefing (Abschnitt Ablauf einer Kaskade), nach dem, was es schon gibt. Mit naechste
    (.ralph-state) und update (update_nach_halt) nennt er bei halb gebauter Kaskade den Neustart (Kit-BL-433); mit
    domaene (domaene) die Buchung der Kosten (Welle S27, Kit-BL-450); mit gebucht (kosten_gebucht) im Schritt 4 nur
    noch den Commit (Welle S34, Kit-BL-462); mit hand (handabnahme.lage dieser Kaskade) nach der Buchung Schritt 5, die
    Handabnahme, oder was ihre Antwort für den nächsten Auftrag heißt (Welle S43, Kit-BL-487); mit erledigt
    (seither_erledigt), was in Antwort 5 keine Frage mehr ist (Welle S90, Kit-BL-628). Mit leer (der Arbeitsbaum ist
    leer) sagt er, dass alles committet ist, statt „committen, falls nicht committet“ (Welle S124, Kit-BL-783)."""
    auftrag = f"{plan[:-3]}/auftrag.md"
    vorlegen = OFFEN_VORLEGEN + erledigt_satz(erledigt)
    offen_hand = bool(da["doc"] and hand and hand.get("noetig"))
    if offen_hand and gebucht:
        return handabnahme.schritt(hand, leer=leer)
    danach = ("Danach die Handabnahme (Schritt 5): Der Mensch probiert aus, was gebaut ist (Kit-BL-487)."
              if offen_hand else "Danach beginnt die nächste Kaskade mit dem Auftrag.")
    if da["doc"] and gebucht:
        # Welle S124 (Kit-BL-783): Nach dem Frank-Fix las der Berater „committen, falls nicht committet“ an einem leeren
        # Arbeitsbaum als „noch nicht committet“ und fragte den Menschen, ob er die Kaskade jetzt abschließen soll.
        rest = (f"Doc, Fragen und .budget-ledger sind committet: An Kaskade {n} ist nichts mehr zu tun."
                if leer else "Doc, Fragen und .budget-ledger committen, falls nicht committet: git add .budget-ledger "
                             "und ein Commit.")
        return (f"Schritt 4: Die Kosten von Kaskade {n} sind gebucht, nicht noch einmal buchen (auch nicht mit "
                f"--addieren oder --ersetzen). {rest} {WAS_KOMMT} "
                + vorlegen + (handabnahme.nachsatz(hand) if hand else ""))
    if da["doc"]:
        return (f"Schritt 4: Doc und Fragen committen, dann die Kosten buchen: team-status --rollen-abschluss "
                f"{n} {domaene}. Im selben Befehl git add .budget-ledger und ein Commit, sonst liegt der Ledger beim "
                f"nächsten Start offen (Kit-BL-459). {danach} "
                + vorlegen)
    if da["fragen"]:
        if kit_offen or offen_fragen:
            was = ([abschluss.KIT_ZEILE] if kit_offen else []) + [f"Antwort {k}" for k in offen_fragen]
            return (f"Schritt 4: offen {', '.join(was)}; werkbank.py fakten {plan} zeigt die Belege der ersten offenen, "
                    "sie gleich schreiben, dann derselbe Aufruf.")
        return f"Schritt 4: alle Antworten stehen; der Mensch: architekt abschluss {plan} (schreibt das Doc)."
    if im_plan and gebaut >= im_plan:
        return f"Schritt 4: Closeout; der Mensch: architekt abschluss {plan} (legt die Fragen an)."
    if da["sequenz"] and da.get("skript"):
        schritt = (f"Schritt 3: Die Sequenz fährt der Mensch mit einem Befehl, der Zeile unten; gebaut sind {gebaut} "
                   f"von {im_plan} Stufen. " + ("Plan, Abnahmetests, Sequenz und Skript sind committet." if leer else
                                                "Vorher Plan, Abnahmetests, Sequenz und Skript committen, falls nicht "
                                                "committet (Kit-BL-460)."))
        if gebaut and naechste.isdigit():
            schritt += f" Derselbe Befehl fährt ab Stufe {naechste} weiter, er lässt .ralph-state stehen."
        if update:
            schritt += (f" Der letzte Halt lief mit dem alten Kit, danach kam das Update ({update}): erst neu "
                        "starten; die Ursache nur suchen, wenn es wieder hält.")
        return schritt
    if da["sequenz"]:
        schritt = (f"Schritt 3: Die Sequenz fährt der Mensch ({plan[:-3]}/sequenz.md); gebaut sind {gebaut} von "
                   f"{im_plan} Stufen.")
        if gebaut and naechste.isdigit():
            schritt += (f" Weiter ab Stufe {naechste} nur mit Schritt 2 der Sequenz: Schritt 1 setzt .ralph-state "
                        "auf 1.")
        if update:
            schritt += (f" Der letzte Halt lief mit dem alten Kit, danach kam das Update ({update}): erst neu "
                        "starten; die Ursache nur suchen, wenn es wieder hält.")
        return schritt
    if da["plan"]:
        erst = ("Plan und Abnahmetests sind committet; jetzt" if leer else
                "Plan und Abnahmetests committen, falls nicht committet, dann")
        return (f"Schritt 3: Der Plan steht, seine Sequenz fehlt noch. {erst} die Aushärtung allein, die Zeile unten; "
                "ein neuer Plan ist dafür nicht nötig (Kit-BL-691).")
    if da["auftrag"]:
        # Welle S105 (Kit-BL-723): In der Sprachrunde las der Berater „falls nicht committet“, fing im Kopf mit dem Wunsch
        # von vorn an und schrieb den fertigen Auftrag fast noch einmal, zwei Minuten lang.
        erst = ("Auftrag committen, falls nicht committet; dann" if not da.get("auftrag_fertig") else
                "Der Auftrag ist fertig und committet, schreib ihn nicht noch einmal. Jetzt")
        return (f"Schritt 2: {erst} der Mensch: architekt plan {auftrag}, bei "
                f"Exit 0 gleich architekt aushaertung {plan}, in einem Befehl, der Zeile unten (Kit-BL-461).")
    return "Schritt 1: der Auftrag dieser Kaskade."


def naechster_befehl(plan, da, gebaut, im_plan):
    """Die Zeile, die der Berater dem Menschen zum nächsten Schritt wörtlich gibt (Welle S33), in der Folge von
    naechster_schritt: im Schritt 2 Plan und Aushärtung in einem Befehl (Kit-BL-461), im Schritt 3 die Sequenz als
    Skript (Kit-BL-460) oder, solange sie fehlt, die Aushärtung allein (Welle S98, Kit-BL-691); sonst leer, auch für
    eine Sequenz ohne Skript (ein Plan von vor S33)."""
    if da["doc"] or da["fragen"] or (im_plan and gebaut >= im_plan):
        return ""
    if da["sequenz"]:
        return aushaertung.befehl(plan) if da.get("skript") else ""
    if da["plan"]:
        return aushaertung.befehl_aushaertung(plan)
    return aushaertung.befehl_plan(plan) if da["auftrag"] else ""


def befehl_schluss(plan, da, gebaut, im_plan, offen_fragen, kit_offen, n, domaene_wert="<domaene>", gebucht=False):
    """Die Zeile zum Closeout (Welle S37, Kit-BL-463), in der Folge von naechster_schritt: der Abschluss des
    Architekten, wenn alle Stufen gebaut sind und die Fragen fehlen oder alle Antworten stehen, die Buchung samt Commit
    von .budget-ledger, wenn das Doc liegt und nichts gebucht ist; sonst leer. Damit fährt der Berater auf Freigabe
    die Kaskade bis zum Ende."""
    if da["doc"]:
        return "" if gebucht else aushaertung.befehl_buchen(n, domaene_wert)
    if da["fragen"]:
        return "" if kit_offen or offen_fragen else aushaertung.befehl_abschluss(plan)
    if im_plan and gebaut >= im_plan:
        return aushaertung.befehl_abschluss(plan)
    return ""


# Welle S37 (Kit-BL-463): Gesetzt, rechnet stand keinen Beweis in Kopien (doppel.beweis, doppel.auftrag_meldung). So
# braucht es für werkbank.py fahren eine Sekunde statt bis zu einer Minute; Cline bricht den Befehl nach 30 s ab. Die
# Beweise ändern die Zeile nur vor dem Plan, und den ganzen Stand hat der Berater vorher selbst gelesen.
OHNE_BEWEIS = "WERKBANK_STAND_OHNE_BEWEIS"

# Welle S37 (Kit-BL-463): Der Owner, 2026-12-14: „Ich möchte jetzt eine Option über die Hook oder wie auch immer, in
# der der Consultant die Option bei meiner Freigabe erhält, im Terminal die Befehle selbständig auszuführen, das
# Terminalerlebnis für den Nutzer soll wie vorher gleich bleiben!“ Die Antworten sind fest, das Kit liest sie
# (consultant.freigabe): A und ja fahren durch, B fährt einen Lauf.
FRAGE = "Soll ich den Befehl selbst im Terminal fahren?"
# Welle S39 (Kit-BL-478): Die Frage steht fett, je Antwort eine Zeile. Der Owner, 2026-12-15, als der Berater sie als
# einen Absatz stellte: „"Soll ich den Befehl fahren" das kann man auch ansehnlicher formatieren!“
ANTWORTEN = ("**A** — ja, und die Kaskade weiter bis zum Ende; ich halte nur an, wenn ich dich brauche.",
             "**B** — ja, nur diesen Lauf.",
             "**C** — nein, du fährst ihn selbst.")
FRAGE_BLOCK = f"**{FRAGE}**\n" + "\n".join(f"- {antwort}" for antwort in ANTWORTEN)
SELBST = ("Selbst fahren (Kit-BL-463): Vor dem Befehl fragst du den Menschen, genau in diesen vier Zeilen:\n"
          f"{FRAGE_BLOCK}\n"
          "Auf A, B oder ja: werkbank.py fahren, allein in einem Aufruf; auf C gibst du ihm die Zeile. Gilt seine "
          "Freigabe A dieser Kaskade noch (der letzte Hinweis des Kits sagt es), fragst du nicht noch einmal. Sonst "
          "fragst du immer: Sein A auf eine andere Frage, etwa wie etwas gebaut wird, ist keine Freigabe, und das Kit "
          "lehnt den Lauf dann ab (Kit-BL-637). Fragt er zurück, erklärst du es ihm und stellst die vier Zeilen noch "
          "einmal. Vor den vier Zeilen sagst du ihm, was jetzt kommt: den Satz aus der Zeile darüber (Kit-BL-494).")

# Welle S105 (Kit-BL-714): Gilt sein A noch (consultant.freigabe_gilt), steht statt der Frage nur das da. Im Probelauf
# las der Berater hier „bucht der Mensch die Kosten“ und die vier Zeilen und ließ den Menschen den Befehl abtippen.
SEIN_A_GILT = ("Sein A gilt noch, für die ganze Kaskade {n} (Kit-BL-714): Du fährst den Lauf selbst, mit werkbank.py "
               "fahren, allein in einem Aufruf. Frag nicht noch einmal, und gib ihm keinen Befehl.")


def mit_freigabe(schritt):
    """Der Schritt für einen Lauf, solange das A gilt: Es fährt der Berater, nicht der Mensch."""
    return (schritt.replace("Die Sequenz fährt der Mensch mit einem Befehl, der Zeile unten", "Die Sequenz fährst du")
            .replace("der Mensch: architekt", "du mit werkbank.py fahren: architekt")
            .replace(", in einem Befehl, der Zeile unten", ""))


# Welle S65 (Kit-BL-554): Vor dem ersten Frank-Fix im Feld stellte der Berater die Frage mit „ja, und die Kaskade
# weiter bis zum Ende“. Der Owner: „Die Antwort muss schon Frankfix spezifisch sein und nicht einfach generisch
# "Kaskade"“. Die Buchstaben bedeuten dasselbe wie oben (consultant.freigabe): A und ja fahren, B fährt einen Lauf.
FRAGE_FRANKFIX = "Soll ich den Frank-Fix selbst im Terminal fahren?"
ANTWORTEN_FRANKFIX = ("**A** — ja, fahr den Frank-Fix; ich halte nur an, wenn ich dich brauche, und sage dir danach je "
                      "Fehler, was herauskam.",
                      "**B** — ja, aber nur diesen Lauf; danach sage ich dir, wie er endete, und frage dich vor dem "
                      "nächsten wieder.",
                      "**C** — nein, du fährst ihn selbst.")
FRAGE_BLOCK_FRANKFIX = f"**{FRAGE_FRANKFIX}**\n" + "\n".join(f"- {antwort}" for antwort in ANTWORTEN_FRANKFIX)
SELBST_FRANKFIX = ("Selbst fahren (Kit-BL-463, Kit-BL-554): Vor dem Frank-Fix fragst du den Menschen, genau in diesen "
                   f"vier Zeilen:\n{FRAGE_BLOCK_FRANKFIX}\n"
                   "Auf A, B oder ja: werkbank.py fahren, allein in einem Aufruf; auf C gibst du ihm die Zeile. Sein A "
                   "auf eine andere Frage, etwa aus der Handabnahme, ist keine Freigabe (Kit-BL-637). Vor den vier "
                   "Zeilen sagst du ihm, was jetzt kommt: den Satz aus der Zeile darüber, mit den Fehlern aus der "
                   "Datei in je einer Zeile.")

# Welle S46 (Kit-BL-494): Im Feld stellte der Berater die Frage in ihren vier Zeilen und sonst nichts; der Mensch
# schrieb zurück: „Wo stehen wir? Was kommt jetzt als nächstes?“ und danach: „Unschöne Benutzererfahrung, ich musste
# extra nachfragen.“
WAS_JETZT = "Was jetzt kommt, sag es dem Menschen vor der Frage wörtlich (Kit-BL-494): "


def art_der_zeile(zeile, plan):
    """Welle S46 (Kit-BL-494): welche Zeile von stand das ist, wie consultant.art_der_zeile: plan, aushaertung (Welle
    S98), sequenz, abschluss, buchen, frankfix (Welle S64) oder ?."""
    if "werkbank.py frankfix" in zeile:
        return "frankfix"
    if zeile == aushaertung.befehl_plan(plan):
        return "plan"
    if zeile == aushaertung.befehl_aushaertung(plan):
        return "aushaertung"
    if zeile == aushaertung.befehl(plan):
        return "sequenz"
    if zeile == aushaertung.befehl_abschluss(plan):
        return "abschluss"
    return "buchen" if "--rollen-abschluss" in zeile else "?"


def was_jetzt_kommt(art, name, gebaut=0, im_plan=0, fragen=False):
    """Welle S46 (Kit-BL-494): der Satz, den der Berater dem Menschen vor der Frage zum Selbst-Fahren sagt: wo die
    Kaskade steht, was der Lauf tut und wie lange er etwa dauert; name ist „Kaskade <N> — <Titel>“ aus dem Kopf des
    Auftrags, fragen ob die Fragen des Abschlusses schon liegen."""
    if art == "plan":
        return (f"{name}: Der Auftrag steht. Als Nächstes schreibt das Modell den Plan, je Stufe einen Abnahmetest, "
                "und prüft ihn; das dauert meist fünf bis zwanzig Minuten, bei vielen Stufen länger.")
    if art == "aushaertung":
        return (f"{name}: Der Plan steht. Als Nächstes prüft das Kit ihn noch einmal und schreibt das Skript, mit dem "
                "das Team baut; das dauert meist Sekunden. Danach beginnt der Bau.")
    if art == "sequenz":
        if gebaut:
            lage = f"{gebaut} von {im_plan} Stufen sind gebaut. Als Nächstes baut das Team ab Stufe {gebaut + 1} weiter"
        else:
            lage = (f"Der Plan steht, {im_plan} {'Stufe' if im_plan == 1 else 'Stufen'}. Als Nächstes baut das Team "
                    "Stufe für Stufe")
        return (f"{name}: {lage}, danach suchen Harry und Marv Fehler, Frank behebt sie, und der Abschluss legt "
                "seine Fragen an; das dauert meist zehn bis dreißig Minuten, bei vielen Stufen oder Funden länger.")
    if art == "abschluss" and fragen:
        return (f"{name}: Die Antworten des Abschlusses stehen. Als Nächstes schreibt das Modell das Abschluss-Doc "
                "mit den Sätzen für Menschen; das dauert wenige Minuten.")
    if art == "abschluss":
        return (f"{name}: Alle Stufen sind gebaut. Als Nächstes legt der Abschluss seine Fragen an; das dauert "
                "wenige Minuten.")
    if art == "buchen":
        return (f"{name}: Das Abschluss-Doc steht. Als Nächstes werden die Kosten der Kaskade gebucht und committet; "
                "das dauert Sekunden.")
    return f"{name}: Als Nächstes der Lauf in der Zeile unten."


def frankfix_lage(wurzel, n, da, gebucht, hand, hand_vorher):
    """Welle S64 (Kit-BL-552): (Frank-Fix angelegt, committet, zwischen zwei Kaskaden). Zwischen heißt: Die Kaskade n
    ist abgeschlossen (Doc, Buchung) oder ihr Auftrag liegt ohne Plan. Sonst wartet ein Frank-Fix, denn ein Plan steht
    auf dem Code, wie er beim Planen war. Steht die Handabnahme noch aus, kommt er vor ihr (Welle S117, Kit-BL-752): Im
    Feld wartete er auf sie, und der Mensch probierte das Programm mit dem Fehler aus, dessen Fix er eben bestellt
    hatte. Ohne einen Frank-Fix bleibt die Handabnahme der nächste Schritt."""
    import frankfix  # spät: zieht fakten und sweep nach sich
    pfad = frankfix.pfad()
    angelegt = (Path(wurzel) / pfad).is_file()
    committet = angelegt and bool(_git(wurzel, "ls-files", "--", pfad)) and not _git(wurzel, "status", "--short",
                                                                                       "--", pfad)
    offen_hand = bool(hand_vorher or hand and hand["n"] == n and hand["noetig"])
    zwischen = ((bool(da["auftrag"] and not da["plan"]) or bool(da["doc"] and gebucht)) and (angelegt or not offen_hand)
                or (angelegt and frankfix.nur_rote(wurzel)))  # Welle S105 (Kit-BL-699)
    return angelegt, committet, zwischen


def ordnen_satz(wurzel, jetzt):
    """Welle S79 (Kit-BL-587): (Zeile, Vorsatz zum nächsten Schritt) über die Ordner in src/ in einem Projekt in
    JavaScript; beide leer, wenn nichts zu ordnen ist. Zwischen zwei Kaskaden (jetzt) fährt der Berater werkbank.py
    ordnen selbst, vor dem nächsten Auftrag; sonst nennt die Zeile nur, dass es kommt."""
    import ordnen  # spät: zieht aufbau_sprachen nach sich
    try:
        zuege = ordnen.zuege(wurzel)
    except (OSError, ValueError):
        return "", ""
    if not zuege:
        return "", ""
    namen = ", ".join(alt for alt, _ in zuege[:6]) + (" …" if len(zuege) > 6 else "")
    zeile = (f"Ordner in {kitpfade.produktivcode()}/ (Kit-BL-587): {len(zuege)} Datei(en) liegen noch direkt dort "
             f"({namen}); werkbank.py ordnen sortiert sie in Ordner nach Aufgabe"
             + ("." if jetzt else ", sobald diese Kaskade abgeschlossen ist."))
    vorsatz = ("Vorher die Ordner (Kit-BL-587): Erst committen, was offen ist (auch einen neuen Auftrag); dann fährst "
               "du werkbank.py ordnen selbst, ohne Frage. Es sortiert die Dateien in logik/, oberflaeche/ und stil/, "
               "passt Pfade, Tests und einen Auftrag ohne Plan an, prüft die Tests in einer Kopie und committet "
               "eigens; sind sie rot, ändert es nichts. Dem Menschen sagst du danach in einem Satz, was es tat. "
               "Danach: " if jetzt else "")
    return zeile, vorsatz


ROTE_TESTS = "Erst die roten Tests (Kit-BL-724)"


def schon_rot(wurzel, e):
    """Welle S105 (Kit-BL-724): die Testdateien, an denen der letzte Lauf (e, sein Eintrag im Protokoll) vor der ersten
    Stufe anhielt, weil sie ohne eine Kaskade rot sind, und die es jetzt noch sind (pytest in einer Kopie); leer, wenn
    es daran nicht lag, sie wieder grün sind oder schon ein Frank-Fix liegt. Im Probelauf stand hier weiter der Befehl
    für plan: Der Berater suchte fünf Minuten, was er tun soll, und derselbe Lauf hielt noch einmal an."""
    grund = str((e or {}).get("grund") or "")
    if (e or {}).get("art") not in ("plan", "bau") or not grund.startswith((planer.SCHON_ROT, "Bestand rot")):
        return []
    import frankfix  # spät: zieht fakten und sweep nach sich
    if (Path(wurzel) / frankfix.pfad()).is_file():
        return []
    dateien = [d for d in dict.fromkeys(re.findall(r"([^\s„“:]+\.py)(?=::|“)", grund)) if (Path(wurzel) / d).is_file()]
    if not dateien:
        return []
    erg = bausteine.abnahme(wurzel, dateien)
    noch = {f.split("::", 1)[0] for f in re.findall(r"^(?:FAILED|ERROR) (\S+)", erg["ausgabe"], re.MULTILINE)}
    return [d for d in dateien if d in noch] if erg["code"] else []


def stufe_macht_gruen(wurzel, plan, stufe):
    """Welle S127 (Kit-BL-794): ob die roten Tests mit der Vorlage der nächsten Stufe grün sind (nachtrag.vorweg, wie
    bau danach). Im Feld hatte der Berater sie auf das neue Aussehen gestellt, stand fragte „A oder B“, und beides
    führte zurück zum selben Halt."""
    import bauauftrag
    import nachtrag
    try:
        sprache = wege.stack(wurzel)
        return nachtrag.moeglich(sprache) and nachtrag.vorweg(wurzel, bauauftrag.lies(wurzel, plan, stufe, sprache))
    except (bauauftrag.AuftragFalsch, wege.WegFalsch):
        return False


def frankfix_satz(wurzel):
    """Welle S64 (Kit-BL-552): Was jetzt kommt, vor der Frage zum Selbst-Fahren eines Frank-Fixes."""
    import frankfix
    try:
        zahl = len(frankfix.lesen(wurzel))
    except frankfix.FrankfixFalsch:
        zahl = 0
    was = "ein Fehler" if zahl == 1 else f"{zahl} Fehler"
    heute = sum(bool(e.get("heute")) for e in frankfix.lesen(wurzel)) if zahl else 0
    if heute and heute == zahl:  # Welle S105 (Kit-BL-724)
        return (f"Frank-Fix ohne Kaskade, {'ein Test wird' if zahl == 1 else f'{zahl} Testdateien werden'} angepasst: "
                "Das Programm bleibt, wie es ist. Das Modell schreibt nur die roten Tests auf das um, was heute gilt, "
                "und das Kit prüft, dass sie genauso streng bleiben; das dauert je Testdatei etwa eine bis drei Minuten.")
    if zahl and frankfix.nur_rote(wurzel):  # Welle S105 (Kit-BL-699)
        return (f"Frank-Fix ohne Kaskade, {'ein roter Test' if zahl == 1 else f'{zahl} Testdateien mit roten Tests'}: "
                "Frank bringt den Code wieder in Ordnung und trägt CHANGELOG und Beutebuch ein; das dauert je "
                "Testdatei etwa zwei bis fünfzehn Minuten.")
    if zahl and all(e["art"] == "probe" for e in frankfix.lesen(wurzel)):  # Welle S123 (Kit-BL-780)
        return (f"Frank-Fix ohne Kaskade, {was}: Den Test dazu hat das Kit schon; Frank behebt "
                f"{'ihn' if zahl == 1 else 'einen nach dem anderen'} und trägt CHANGELOG und Beutebuch ein. Was die "
                "Probe danach noch zeigt, behebt er gleich mit, höchstens drei Fehler. Das dauert je Fehler etwa eine "
                "bis fünf Minuten.")
    return (f"Frank-Fix ohne Kaskade, {was}: Je Fehler schreibt das Modell erst einen Test, der ihn zeigt, dann "
            "behebt Frank ihn und trägt CHANGELOG und Beutebuch ein; das dauert je Fehler etwa fünf bis zwanzig "
            "Minuten.")


def kopf_fehler(wurzel, auftrag):
    """Welle S46 (Kit-BL-495): Was plan am Auftrag beanstanden würde, bevor es das Modell lädt (planer.auftrag_lesen:
    Ort, Kopf mit Plan, Typ, Auftrag und Vorbild, Rumpf); "" wenn er in Form ist. Im Feld begann der Kopf eines
    Auftrags mit „# Plan“ statt der Zeile „**Plan:** Kaskade <N> — …“, und stand nannte trotzdem den Befehl."""
    try:
        planer.auftrag_lesen(wurzel, auftrag)
    except planer.PlanFalsch as fehler:
        return str(fehler)
    return ""


def lage_aus_text(text):
    """Was die Ausgabe von stand für einen Lauf nennt (Kit-BL-463): Kaskade (Zahl oder None), Plan, der Text des
    nächsten Schritts und die Zeile für den Menschen (je "" ohne)."""
    lage = {"kaskade": None, "plan": "", "schritt": "", "zeile": ""}
    for zeile in (text or "").split("\n"):
        m = re.match(r"Kaskade (\d+): Plan (\S+) \(", zeile)
        if m and lage["kaskade"] is None:
            lage["kaskade"], lage["plan"] = int(m.group(1)), m.group(2)
        elif zeile.startswith("Nächster Schritt laut Briefing: "):
            lage["schritt"] = zeile.split(": ", 1)[1].strip()
        elif zeile.startswith("Befehl für den Menschen, wörtlich: "):
            lage["zeile"] = zeile.split(": ", 1)[1].strip()
    return lage


def plan_zum_auftrag(wurzel):
    """Der Plan zum Auftrag der höchsten Kaskade im Plan-Ordner: <plan-ordner>/team-kaskade-<N>-<name>/auftrag.md
    gibt <plan-ordner>/team-kaskade-<N>-<name>.md, relativ zur Wurzel mit `/`; ohne Auftrag leer (BL-392)."""
    wurzel = Path(wurzel)
    beste = None
    for auftrag in (wurzel / kitpfade.planordner()).glob("team-kaskade-*-*/auftrag.md"):
        m = re.match(r"team-kaskade-(\d+)-", auftrag.parent.name)
        if m and (beste is None or int(m.group(1)) > beste[0]):
            beste = (int(m.group(1)), auftrag.parent)
    return "" if beste is None else beste[1].relative_to(wurzel).as_posix() + ".md"


def roter_plan(wurzel, plan):
    """Der Entwurf, den ein Lauf von plan zuletzt im Notizordner sicherte (planer.entwurf), wenn er nicht älter ist als
    die Datei des Plans: Dann stammt der Plan aus einem Lauf, der nicht grün endete (Welle S25, Kit-BL-445); sonst
    leer. Ein grüner Lauf sichert keinen Entwurf, und einen neuen Plan schreibt plan erst, wenn der alte weg ist."""
    ordner = Path(wurzel) / (os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "plan"
    name = re.compile(rf"{re.escape(Path(plan).stem)}-\d{{8}}-\d{{6}}(?:-\d+)?\.md")
    try:
        geschrieben = (Path(wurzel) / plan).stat().st_mtime
        entwuerfe = sorted((e.stat().st_mtime, e.name) for e in ordner.iterdir() if name.fullmatch(e.name))
    except OSError:
        return ""
    if not entwuerfe or entwuerfe[-1][0] < geschrieben:
        return ""
    datei = ordner / entwuerfe[-1][1]
    try:
        return datei.relative_to(Path(wurzel)).as_posix()
    except ValueError:
        return datei.as_posix()


def domaene(wurzel):
    """Die Domäne für team-status --rollen-abschluss (Welle S27, Kit-BL-450): das erste Wort aus TEAM_DOMAENEN in der
    Umgebung, sonst aus der Vorgabe in team.config.sh, sonst die Spalte Domäne der letzten Zeile in .budget-ledger;
    sonst <domaene>. Im Feld stand hier <domaene>, und der Berater riet den Namen des Projekts."""
    werte = os.environ.get("TEAM_DOMAENEN", "").split()
    if werte:
        return werte[0]
    try:
        text = (Path(wurzel) / "team.config.sh").read_text(encoding="utf-8", errors="replace")
        m = re.search(r'^TEAM_DOMAENEN="\$\{TEAM_DOMAENEN:-([^}"]*)\}"', text, re.M)
        if m and m.group(1).split():
            return m.group(1).split()[0]
    except OSError:
        pass
    try:
        zeilen = (Path(wurzel) / ".budget-ledger").read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        zeilen = []
    for zeile in reversed(zeilen):
        teile = [z.strip() for z in zeile.split("|")]
        if len(teile) > 4 and re.fullmatch(r"[A-Za-z0-9_-]+", teile[4]):
            return teile[4]
    return "<domaene>"


def _neu_geplant(d, plan):
    """Welle S134 (Kit-BL-827): Ob der Eintrag d sagt, dass der Architekt plan neu schrieb; das tut er erst, wenn der alte
    weg ist. Was im Protokoll davor über Stufen mit diesem Namen steht, galt dem alten. In der Probe für ein Feldprojekt
    warf der Berater einen guten Plan weg: Am Morgen war der Bau des vorigen an einem alten Test gescheitert."""
    return d.get("art") == "plan" and (d.get("quelle") == f"{plan}#schnitt"
                                       or d.get("quelle") == plan and d.get("ergebnis") == "ok")


def bau_abgelehnt(wurzel, plan):
    """Die Stufe von plan, deren letzter Bau laut Protokoll abgelehnt wurde, weil ihre Abnahmetests ohne Änderung grün
    sind (bau: „Abnahmetests ohne Änderung grün“); sonst None (Welle S27, Kit-BL-449). Zählt nur der letzte Eintrag
    je Stufe: Ein späterer Bau, der durchging, hebt die Ablehnung auf."""
    pfad = Path(wurzel) / (os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "protokoll.jsonl"
    try:
        zeilen = pfad.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return None
    letzte = {}
    for zeile in zeilen:
        try:
            d = json.loads(zeile)
        except ValueError:
            continue
        quelle = str(d.get("quelle") or "") if isinstance(d, dict) else ""
        if quelle and _neu_geplant(d, plan):
            letzte = {}
        m = re.fullmatch(re.escape(plan) + r"#stufe-(\d+)", quelle)
        if m and d.get("art") == "bau":
            letzte[int(m.group(1))] = (d.get("ergebnis"), str(d.get("grund") or ""))
    abgelehnt = [nr for nr, (ergebnis, grund) in letzte.items()
                 if ergebnis == "abgelehnt" and grund.startswith("Abnahmetests ohne Änderung grün")]
    return max(abgelehnt) if abgelehnt else None


def bestand_rot(wurzel, plan, stufe):
    """Die Testdateien, an denen der letzte Bau der Stufe stufe von plan scheiterte, weil die Tests der geänderten
    Dateien rot waren (bau: „Abnahme grün, aber die Tests der geänderten Dateien sind rot“), aus dem Grund im
    Protokoll; sonst [] (Welle S29, Kit-BL-453: in `Feld K` hielt ein alter Test die Stufe dreimal auf)."""
    pfad = Path(wurzel) / (os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "protokoll.jsonl"
    try:
        zeilen = pfad.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    letzter = None
    for zeile in zeilen:
        try:
            d = json.loads(zeile)
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("art") == "bau" and d.get("quelle") == f"{plan}#stufe-{stufe}":
            letzter = d
        elif isinstance(d, dict) and _neu_geplant(d, plan):
            letzter = None
    grund = str((letzter or {}).get("grund") or "")
    # Seit Welle S98 fährt bau die ganze Suite und sagt es anders; bis S127 (Kit-BL-793) las stand das nicht
    if (letzter or {}).get("ergebnis") != "fehler" or not re.search(
            r"die Tests der geänderten Dateien sind rot|andere Tests des Projekts sind jetzt rot", grund):
        return []
    ordner = re.escape(kitpfade.testordner())
    return list(dict.fromkeys(re.findall(rf"(?<![\w./-])({ordner}/[\w./-]*?test_[\w-]+\.py)", grund))) or ["?"]


def naechste_kaskade(wurzel, plan, herkunft):
    """Ist die Kaskade von plan abgeschlossen (ihr Doc liegt) und liegt der Auftrag einer höheren, gilt die höhere
    (Welle S24, BL-442: Im Feld zeigte stand nach dem Abschluss weiter Kaskade 1, und der Auftrag der Kaskade 2 lag
    daneben). Liefert (plan, herkunft)."""
    hoeher = plan_zum_auftrag(wurzel)
    try:
        n, m = abschluss.kaskade(plan), abschluss.kaskade(hoeher) if hoeher else None
    except abschluss.AbschlussFalsch:
        return plan, herkunft
    if m is None or m <= n or not (Path(wurzel) / Path(plan).parent / f"kaskade-{n}-abschluss.md").exists():
        return plan, herkunft
    return hoeher, f"die nächste Kaskade; Kaskade {n} ist abgeschlossen, .ralph-plan zeigt noch auf sie"


def stand(wurzel):
    """Druckt den Stand (siehe oben) für das Projekt unter wurzel. Exit 0."""
    wurzel = Path(wurzel)
    zeiger = wurzel / ".ralph-plan"
    plan = zeiger.read_text(encoding="utf-8", errors="replace").strip().replace("\\", "/") if zeiger.is_file() else ""
    herkunft = "aus .ralph-plan"
    if not plan:
        plan = plan_zum_auftrag(wurzel)
        herkunft = ".ralph-plan fehlt; der Plan zum Auftrag der höchsten Kaskade"
    else:
        plan, herkunft = naechste_kaskade(wurzel, plan, herkunft)
    try:
        n = abschluss.kaskade(plan) if plan else None
    except abschluss.AbschlussFalsch:
        n = None
    if n is None:
        print(f"Kein aktiver Plan einer Kaskade in .ralph-plan ({plan or 'fehlt'}).")
        frei = planer.freie_nummer(wurzel)  # Welle S135 (Kit-BL-836): auch nach Tests, deren Plan fehlt
        print("Nächster Schritt laut Briefing: Schritt 1: der Auftrag unter "
              f"{kitpfade.planordner()}/team-kaskade-<N>-<name>/auftrag.md."
              + (f" <N> ist hier {frei}: Unter {kitpfade.testordner()}/ liegen schon Tests bis Kaskade {frei - 1}."
                 if frei - 1 > max(kaskaden_nummern(wurzel), default=0) else ""))
        if legacy.dateien(wurzel):  # Welle S120 (Kit-BL-763)
            print(legacy.satz(wurzel))
        entwuerfe = spezialist.zeile(wurzel)
        if entwuerfe:  # Welle S136 (Kit-BL-838)
            print(entwuerfe)
        return 0
    stamm = plan[:-3]
    pfade = {"auftrag": f"{stamm}/auftrag.md", "plan": plan, "sequenz": f"{stamm}/sequenz.md",
             "skript": f"{stamm}/{aushaertung.skriptname()}",
             "fragen": (Path(plan).parent / f"kaskade-{n}-abschluss-fragen.md").as_posix(),
             "doc": (Path(plan).parent / f"kaskade-{n}-abschluss.md").as_posix()}
    da = {k: (wurzel / p).exists() for k, p in pfade.items()}
    da["auftrag_fertig"] = (da["auftrag"] and not da["plan"]
                            and "nicht committet" not in commit(wurzel, pfade["auftrag"]))
    print(f"Kaskade {n}: Plan {plan} ({herkunft})")
    for k in ("auftrag", "plan", "sequenz") + (("skript",) if da["skript"] else ()):
        print(f"{k.capitalize()} {pfade[k]}: {commit(wurzel, pfade[k])}")
    text = (wurzel / plan).read_text(encoding="utf-8", errors="replace") if da["plan"] else ""
    gebaut = abschluss.gebaute_stufen(wurzel, plan) if da["plan"] else 0
    im_plan = stufen_im_plan(text)
    zustand = wurzel / ".ralph-state"
    naechste = zustand.read_text(encoding="utf-8", errors="replace").strip() if zustand.is_file() else "?"
    print(f"Stufen gebaut seit dem Plan: {gebaut} von {im_plan}; .ralph-state: {naechste}")
    entfiel = re.search(r"^- (Stufen? [\d, ]+ entfiel beim Planen: .*)$", text, re.M)
    if entfiel:  # Welle S38 (Kit-BL-474)
        print(f"Plan: {entfiel.group(1)} Den Plan deshalb nicht verwerfen.")
    kleinere = [k for k in kaskaden_nummern(wurzel) if k < n]
    if kleinere and n > kleinere[-1] + 1:  # Welle S38 (Kit-BL-476)
        # Welle S45 (Kit-BL-492): Im Feld las der Berater „Die nächste Kaskade trägt die 10“ als Auftrag, diese
        # umzubenennen, und benannte Kaskade 9 in 10 um.
        print(f"Kaskade {n} folgt auf Kaskade {kleinere[-1]}, die Nummern dazwischen fehlen. Das bleibt so und ist in "
              "Ordnung: Benenne keine Kaskade um, auch diese nicht (Kit-BL-492). Erst eine neue Kaskade nach ihr "
              f"trägt die {n + 1}, nie eine kleinere: stand folgt immer der höchsten Nummer (Kit-BL-476).")
    offen_fragen, kit_offen = [], False
    if da["fragen"]:
        fragen_text = (wurzel / pfade["fragen"]).read_text(encoding="utf-8", errors="replace")
        antworten = abschluss.antworten(fragen_text)
        letzte = 6 if re.search(r"^## 6\. ", fragen_text, re.M) else 5
        offen_fragen = [k for k in range(1, letzte + 1) if not antworten.get(k, "").strip()]
        kit_offen = abschluss.kit_meldungen(fragen_text) == ""
    print(f"Closeout: Fragen {'ja' if da['fragen'] else 'nein'}"
          + (f" (offen: {', '.join(([abschluss.KIT_ZEILE] if kit_offen else []) + [str(k) for k in offen_fragen])})"
             if kit_offen or offen_fragen else "") + f", Doc {'ja' if da['doc'] else 'nein'}")
    if da["doc"]:  # Welle S91 (Kit-BL-422): was die Kaskade an Strom gekostet hat
        kosten = strom.satz_kaskade(wurzel, n)
        if kosten:
            print(f"Strom der Kaskade {n}: {kosten}. Sag es dem Menschen in einem Satz, wenn du ihm die Kaskade "
                  "vorlegst; die ganze Aufstellung zeigt werkbank.py strom (Kit-BL-422).")
    eskaliert, auftrag_vor = False, {}
    beweisen = not os.environ.get(OHNE_BEWEIS)  # Kit-BL-463: werkbank.py fahren braucht die Kopien nicht
    for hm, status in offene_funde(wurzel):
        hoch = status.startswith("an Mensch eskaliert")
        b = doppel.beweis(wurzel, hm) if beweisen and hoch else None
        auftrag_gilt = gemeldet = ""
        if hoch and not b:  # Welle S88 (Kit-BL-613): der Fund gegen das, was der Auftrag wörtlich verlangt
            import zusagen  # spät: zieht frank und axel nach sich
            auftrag_gilt = zusagen.hinweis(wurzel, hm)
            gemeldet = "" if auftrag_gilt else zusagen.gemeldet(wurzel, hm)  # Welle S116 (Kit-BL-743)
        # Kit-BL-483 (Welle S42): Ein bewiesen behobener Fund braucht weder die Akte noch die Entscheide
        eskaliert = eskaliert or (hoch and not b and not auftrag_gilt and not gemeldet)
        befund = axels_befund(wurzel, hm) if hoch and not b and not auftrag_gilt else ""
        print(f"Offen im Beutebuch: {hm} ({status})" + (
            f" — {doppel.beschreibung(b)}. Vorschlag: werkbank.py doppel {hm} --setzen (setzt ihn auf überholt). "
            f"{doppel.frage(hm, b)}" if b else "") + (f" — {befund}" if befund else ""))
        if hoch and not b:  # Welle S70 (Kit-BL-567): ein Test als Ursache, den ein Frank-Fix auf Freigabe anpasst
            import frankfix  # spät: zieht fakten und sweep nach sich
            hinweis = "" if auftrag_gilt else frankfix.freigabe_hinweis(wurzel, hm)
            if auftrag_gilt:
                auftrag_vor[hm] = auftrag_gilt
                print(f"Kein Frank-Fix für {hm}: {auftrag_gilt}")
            elif hinweis:
                print(f"Frank-Fix mit Freigabe für {hm}: {hinweis}")
            elif frankfix.reproducer_akte(wurzel, hm):  # Welle S77b (Kit-BL-578): der Reproducer selbst
                print(f"Kein Frank-Fix mit Geänderte Datei für {hm}: {frankfix.weg_reproducer(wurzel, hm)}")
            elif gemeldet:
                print(f"Vom Menschen gemeldet: {gemeldet}")
    if eskaliert:
        print(f"Eskaliert: Jeden Fund vorher gegen die Entscheide im Auftrag ({pfade['auftrag']}) lesen. "
              "Widerspricht er einem, ist er kein Fehler des Produkts: dem Menschen vorschlagen, ihn auf überholt zu "
              "setzen, den Entscheid als Grund; keine Kaskade dafür (Kit-BL-471).")
        zeilen = entscheide(wurzel, pfade["auftrag"])
        if zeilen:  # Welle S38 (Kit-BL-477): die Entscheide gleich daneben
            print("Die Entscheide dort: " + " ".join(zeilen))
    hand = handabnahme.lage(wurzel)  # Welle S43 (Kit-BL-487): die höchste Kaskade mit Doc
    if hand and hand["n"] > n:
        hand = None
    if hand and (hand["n"] == n or hand["noetig"]):
        print(handabnahme.zeile(hand))
        bereit = leitfaden.zeile(wurzel, hand)  # Welle S118 (Kit-BL-754)
        if bereit:
            print(bereit)
    hand_vorher = bool(hand and hand["n"] < n and hand["noetig"] and not gebaut and not da["fragen"]
                       and not da["doc"])
    form = kopf_fehler(wurzel, pfade["auftrag"]) if da["auftrag"] and not da["plan"] else ""  # Kit-BL-495
    if form:
        print(f"Der Auftrag ist nicht in der Form, die plan verlangt: {form}. plan hielte gleich daran an "
              "(Kit-BL-495).")
    auftrag_satz = (doppel.auftrag_meldung(wurzel, pfade["auftrag"])
                    if beweisen and da["auftrag"] and not da["plan"] else "")
    if auftrag_satz:
        print(auftrag_satz)
    lose = da["plan"] and not _git(wurzel, "ls-files", "--", plan)
    test_satz = planer.testdatei_meldung(wurzel, pfade["auftrag"]) if da["auftrag"] and (lose or not da["plan"]) else ""
    if test_satz:
        print(test_satz)
    # Welle S67 (Kit-BL-560): ein Dienst im Netz ohne seine echte Antwort im Auftrag; plan hielte gleich daran an
    dienst_satz = planer.dienst_meldung(wurzel, pfade["auftrag"]) if da["auftrag"] and not da["plan"] else ""
    if dienst_satz:
        print(dienst_satz)
    alt_satz = planer.legacy_meldung(wurzel, pfade["auftrag"]) if da["auftrag"] and not da["plan"] else ""
    if alt_satz:  # Welle S121 (Kit-BL-771)
        print(alt_satz)
    rot = roter_plan(wurzel, plan) if da["plan"] and not gebaut else ""
    # Welle S44 (Kit-BL-488, Kit-BL-489): vor dem Bau, solange keine Stufe gebaut ist
    vor_dem_bau = da["auftrag"] and not gebaut and not da["fragen"] and not da["doc"]
    neues = (nichts_neues(wurzel, plan, _angelegt_um(wurzel, pfade["auftrag"])) if vor_dem_bau
             else (0, None, False, ""))
    halt_neues = neues[2] and (lose or not da["plan"])
    if halt_neues and neues[3]:  # Welle S98 (Kit-BL-690)
        print(f"Stufe {neues[1]}: Ihre Vorlage ändert {neues[3]}, aber kein Test sieht es; gebaut ist es nicht "
              "(Kit-BL-690).")
    elif halt_neues:
        namen = gruene_tests(wurzel, stamm, neues[1])
        print(f"Stufe {neues[1]} bringt nichts Neues (Kit-BL-448)" + (f", zum {neues[0]}. Mal für diesen Auftrag"
                                                                      if neues[0] > 1 else "")
              + ": Ihre Abnahmetests sind gegen den heutigen Code grün" + (f" ({', '.join(namen)})" if namen else "")
              + ". Prüfen sie, was der Auftrag verlangt, steht das Verhalten schon (Kit-BL-488).")
    vermutet = (vermutung_satz(vermutungen(wurzel, pfade["auftrag"]), pfade["auftrag"], handabnahme.probieren(wurzel))
                if vor_dem_bau else "")
    if vermutet:
        print(vermutet)
    vor_dem_closeout = da["sequenz"] and not da["fragen"] and not da["doc"] and im_plan and gebaut < im_plan
    abgelehnt = bau_abgelehnt(wurzel, plan) if vor_dem_closeout else None
    if abgelehnt is not None and abgelehnt != gebaut + 1:
        abgelehnt = None
    if abgelehnt:
        print(f"Stufe {abgelehnt}: bau lehnte sie ab, ihre Abnahmetests sind ohne Änderung grün (Protokoll). Steht ihr "
              "Verhalten schon, bringt sie nichts Neues; die Sequenz noch einmal zu fahren endet wieder so "
              "(Kit-BL-449).")
    bestand = bestand_rot(wurzel, plan, gebaut + 1) if vor_dem_closeout and not abgelehnt else []
    auftrag_text = ""
    if bestand and da["auftrag"]:
        auftrag_text = (wurzel / pfade["auftrag"]).read_text(encoding="utf-8", errors="replace")
        print(f"Stufe {gebaut + 1}: bau scheiterte an vorhandenen Tests ({', '.join(bestand)}): die Abnahme war grün, "
              "aber sie prüfen ein Verhalten, das die Stufe ändert. Nennt der Auftrag die Testdatei, passt "
              + ("plan sie an (Kit-BL-453)." if gebaut == 0 else "der nächste Lauf sie an (Kit-BL-793)."))
    ledger = bool(_git(wurzel, "status", "--short", "--", ".budget-ledger"))
    if rot:
        print(f"Der Plan ist nicht committet und stammt aus einem Lauf, der nicht grün endete (Entwurf {rot}): nie "
              "committen, verwerfen (Kit-BL-445)." if lose else
              f"Der Plan ist committet, stammt aber aus einem Lauf, der nicht grün endete (Entwurf {rot}): So baut ihn "
              "niemand zu Ende; verwerfen (Kit-BL-817).")
    _wert, hinweis = abschluss.kit_vorbelegung(wurzel)
    if hinweis:
        print(f"Kit-Stand: {hinweis.strip()}")
    e = letzter_eintrag()
    update = update_nach_halt(wurzel, e)
    rote = schon_rot(wurzel, e)  # Welle S105 (Kit-BL-724)
    if rote and vor_dem_closeout and stufe_macht_gruen(wurzel, plan, gebaut + 1):  # Welle S127 (Kit-BL-794)
        rote = []
        print(f"Die roten Tests verlangen schon, was Stufe {gebaut + 1} bringt; mit ihr sind alle grün. Die Sequenz baut "
              "sie (Kit-BL-794).")
    if e:
        print(f"Letzter Eintrag im Protokoll: {e.get('zeit')} {e.get('art')} {e.get('ergebnis')} Exit {e.get('exit')} "
              f"{grund_kurz(e)}")
        vorher = vor_dem_abbruch(wurzel, e)  # Welle S82 (Kit-BL-595)
        if vorher:
            print(vorher)
    if update:
        # Welle S52 (Kit-BL-519): Im Feld gab der Berater dem Owner danach Strg+C und die Zeile zum Abtippen
        print(f"Nach diesem Halt kam ein Update des Kits: {update}. Der Halt lief mit dem alten Kit. Den Lauf fährst "
              "du neu wie jeden, mit der Frage aus Selbst fahren; beenden muss der Mensch dich dafür nicht "
              "(Kit-BL-519).")
    geladen = None if os.environ.get(OHNE_BEWEIS) else lmsteuerung.was_laeuft()  # Welle S96 (Kit-BL-696)
    if geladen:
        print(f"In {lmsteuerung.HOSTER_NAME} geladen: {'; '.join(geladen)}")
    # Welle S136 (Kit-BL-838): Was seit der letzten abgeschlossenen gezeichnet ist, gehört zur nächsten, bis sie baut
    entwuerfe = (spezialist.zeile(wurzel, _angelegt_um(wurzel, (Path(plan).parent / "kaskade-*-abschluss.md").as_posix()))
                 if da["doc"] or not gebaut and not da["fragen"] else "")
    if entwuerfe:
        print(entwuerfe)
    status = _git(wurzel, "status", "--short")
    print("Arbeitsbaum: " + ("leer" if not status else "nicht leer: " + "; ".join(status.split("\n")[:5])))
    print("Letzte Commits:")
    for zeile in _git(wurzel, "log", "--format=%h %s", "-3").split("\n"):
        if zeile:
            print(zeile[:110])
    domaene_wert = domaene(wurzel)
    gebucht = bool(da["doc"]) and kosten_gebucht(wurzel, n)
    schritt = naechster_schritt(plan, da, gebaut, im_plan, offen_fragen, kit_offen, n, naechste, update,
                                domaene_wert, gebucht=gebucht, hand=hand if hand and hand["n"] == n else None,
                                erledigt=seither_erledigt(wurzel, pfade["fragen"]) if da["doc"] else (),
                                leer=not status)
    eigen = schritt
    if hand_vorher:  # Welle S43 (Kit-BL-487): Der Auftrag der nächsten liegt, die Handabnahme der vorigen fehlt
        schritt = handabnahme.schritt(hand, vor=n, leer=not status)
    elif rote:
        import frankfix  # spät: zieht fakten und sweep nach sich
        schritt = f"{ROTE_TESTS}: {frankfix.rot_frage(wurzel, rote)}."
    elif halt_neues and lose and neues[3]:  # Welle S98 (Kit-BL-690)
        schritt = schritt_ungesehen(plan, pfade["auftrag"], neues[3], neues[0])
    elif halt_neues and lose:  # Welle S44 (Kit-BL-488): der Plan liegt noch, ungrün
        schritt = schritt_nichts_neues(plan, pfade["auftrag"], neues[1], neues[0])
    elif auftrag_satz:
        schritt = ("Schritt 1: die behobenen Funde auf überholt setzen (werkbank.py doppel HM-<n> --setzen) und den "
                   "Auftrag mit dem Menschen neu schneiden, auf das, was noch fehlt; committen, erst dann architekt "
                   "plan.")
    elif rot and update and not test_satz:
        # Welle S134 (Kit-BL-826): In der Probe zerlegte der Berater auf „Hallo“ hin sieben Minuten lang den alten Plan und
        # schrieb den Auftrag um; mit dem neuen Kit gab es die Ursache nicht mehr
        schritt = (f"Schritt 2: den Plan verwerfen (werkbank.py verwerfen {plan}) und mit demselben Auftrag neu planen. Den "
                   "alten Entwurf liest du nicht, und die Ursache suchst du nicht: Der Halt lief mit dem alten Kit, und der "
                   "neue Lauf zeigt, ob es sie noch gibt. Das sagst du dem Menschen in einem Satz; dann der Mensch: "
                   f"architekt plan {pfade['auftrag']} (Kit-BL-826).")
    elif test_satz or rot:
        weg = f"den Plan verwerfen (werkbank.py verwerfen {plan}), " if lose or rot else ""
        schritt = (f"Schritt 1: {weg}den Auftrag ohne die Testdatei neu schreiben, das Verhalten bleibt stehen, und "
                   f"committen; dann der Mensch: architekt plan {pfade['auftrag']}." if test_satz else
                   f"Schritt 2: {weg}die Ursache aus dem Entwurf dem Menschen in einem Satz sagen; liegt sie im "
                   f"Auftrag, ihn mit ihm richten und committen; dann der Mensch: architekt plan {pfade['auftrag']}.")
    elif dienst_satz:
        schritt = ("Schritt 1: die echte Antwort des Dienstes in den Auftrag, unter Lage je Abruf ein Block, wie das "
                   "Briefing sagt: aus der Doku des Dienstes, sonst ruft der Mensch sie einmal ab; committen, dann der "
                   f"Mensch: architekt plan {pfade['auftrag']} (Kit-BL-560).")
    elif alt_satz:
        schritt = (f"Schritt 1: die Texte aus {kitpfade.LEGACY}/ wörtlich in den Auftrag, wie oben steht; committen, "
                   f"dann der Mensch: architekt plan {pfade['auftrag']} (Kit-BL-771).")
    elif abgelehnt and abgelehnt == im_plan:
        schritt = (f"Schritt 4: Stufe {abgelehnt} bringt nichts Neues, die Stufen davor sind gebaut; das dem "
                   f"Menschen in einem Satz sagen und den Closeout empfehlen, der Mensch: architekt abschluss {plan} "
                   "(legt die Fragen an). Die Sequenz nicht noch einmal fahren.")
    elif bestand and gebaut == 0 and all(d in auftrag_text for d in bestand):
        schritt = (f"Schritt 2: Der Auftrag nennt die Testdatei; der Plan ist veraltet, die Sequenz noch einmal "
                   "zu fahren endet wieder so, auch nach einem Update. Den Plan verwerfen "
                   f"(werkbank.py verwerfen {plan}; er ist committet, aber keine Stufe ist gebaut, verwerfen "
                   f"committet selbst), dann der Mensch: architekt plan {pfade['auftrag']}, danach die Aushärtung "
                   "und die Sequenz wie sonst (Kit-BL-452, Kit-BL-453).")
    elif bestand and gebaut == 0:
        schritt = (f"Schritt 2: dem Menschen in einem Satz sagen, welcher vorhandene Test die Stufe aufhält "
                   f"({', '.join(bestand)}) und was er prüft. Soll die Stufe das Verhalten mit Absicht ändern, die "
                   "Testdatei im Auftrag nennen (Geänderte Datei: <Pfad>) und committen; dann werkbank.py verwerfen "
                   f"{plan} und der Mensch: architekt plan {pfade['auftrag']}. Sonst ist der Plan falsch: dieselben "
                   "Schritte ohne die Testdatei (Kit-BL-453).")
    elif bestand and not all(d in auftrag_text for d in bestand):  # Welle S127 (Kit-BL-793)
        offen_ = [d for d in bestand if d not in auftrag_text]
        schritt = (f"Schritt 3: Stufe {gebaut + 1} ändert, was ein alter Test verlangt ({', '.join(offen_)}). Lies ihn, sag "
                   "dem Menschen in einem Satz ohne Dateinamen, was er verlangt und was die Stufe bringt, und frag ihn: A "
                   "(empfohlen, wenn der Auftrag es so will): Es gilt das Neue. Dann schreibst du in "
                   f"{pfade['auftrag']} unter Schnittstelle je Datei eine Zeile „- Geänderte Datei: `<Pfad>` — <was ab "
                   "jetzt gilt>“, committest sie und fährst dieselbe Sequenz; den Test passt der Lauf an, du nicht und "
                   "der Mensch auch nicht. B: Es gilt das Alte. Dann den Closeout, und ein neuer Auftrag sagt, was "
                   "bleibt (Kit-BL-793).")
    elif abgelehnt:
        schritt = (f"Schritt 3: Stufe {abgelehnt} bringt nichts Neues, danach folgen noch Stufen; die Sequenz "
                   "nicht noch einmal fahren, bau lehnt sie wieder ab. Dem Menschen die Lage in einem Satz vorlegen: "
                   "ein neuer Plan ohne die Stufe, mit einem Auftrag für das, was noch fehlt.")
    elif planer.OHNE_UMLAUTE in form:  # Welle S105 (Kit-BL-714)
        schritt = (f"Schritt 2: den Auftrag mit Umlauten schreiben ({form}); committen. Erst dann der Mensch: architekt "
                   f"plan {pfade['auftrag']}.")
    elif planer.VERGEBEN in form:  # Welle S135 (Kit-BL-836)
        schritt = f"Schritt 2: dem Auftrag eine freie Nummer geben ({form}). Danach noch einmal stand."
    elif form:  # Welle S46 (Kit-BL-495): erst den Auftrag richten, dann planen
        schritt = (f"Schritt 2: den Auftrag in die Form bringen, die plan verlangt ({form}): oben je eine Zeile "
                   f"**Plan:** Kaskade {n} — <Titel>, **Typ:** <Typ>, **Auftrag:** <was gebaut wird>, **Vorbild:** "
                   "<Vorbild>, dann eine Zeile ---, darunter Lage, Entscheide und Schnittstelle; committen. Erst dann "
                   f"der Mensch: architekt plan {pfade['auftrag']} (Kit-BL-495).")
    zeile = (naechster_befehl(plan, da, gebaut, im_plan) or befehl_schluss(
        plan, da, gebaut, im_plan, offen_fragen, kit_offen, n, domaene_wert, gebucht)) if schritt == eigen else ""
    # Welle S64 (Kit-BL-552): ein Frank-Fix ohne Kaskade geht zwischen zwei Kaskaden vor
    import frankfix
    fix_angelegt, fix_committet, zwischen = frankfix_lage(wurzel, n, da, gebucht, hand, hand_vorher)
    fix_zeile, vermutungen_zusatz = False, ""
    if fix_angelegt and zwischen and (schritt == eigen or hand_vorher):
        halt_fix = frankfix.vorpruefung(wurzel) if fix_committet else ""  # Welle S77b (Kit-BL-578)
        for hm, satz in auftrag_vor.items():  # Welle S88: derselbe Satz nicht zweimal
            halt_fix = halt_fix.replace(satz, f"Was du tust, steht oben unter „Kein Frank-Fix für {hm}“")
        if halt_fix:
            schritt = (f"Frank-Fix (Kit-BL-578): {frankfix.pfad()} hielte an der Startprüfung an (Exit 3), darum "
                       f"fährst du ihn nicht: {halt_fix}")
            zeile = ""
        elif fix_committet:
            schritt = (f"Frank-Fix (Kit-BL-552): Frank behebt, was in {frankfix.pfad()} steht, ohne Kaskade. Erst die "
                       "Frage zum Selbst-Fahren, dann werkbank.py fahren; danach sagst du dem Menschen je Fehler in "
                       "einem Satz, was herauskam (behoben mit Commit, oder warum nicht).")
            zeile, fix_zeile = frankfix.zeile(), True
        else:
            schritt = (f"Frank-Fix (Kit-BL-552): {frankfix.pfad()} committen (git add {frankfix.pfad()}, dann git "
                       "commit -m mit docs(plan): Frank-Fix angelegt), dann die Frage zum Selbst-Fahren.")
            zeile = ""
    elif fix_angelegt:
        print(f"Frank-Fix angelegt ({frankfix.pfad()}): Er kommt dran, wenn diese Kaskade abgeschlossen ist oder die "
              "nächste noch keinen Plan hat (Kit-BL-552).")
    elif zwischen and schritt == eigen:
        offen_vermutet = frankfix.offene_vermutungen(wurzel)
        if offen_vermutet:
            print("Vermutungen ohne Prüfung, ihr Test lief nie (Kit-BL-551, Kit-BL-552):")
            for name_, titel, repro in offen_vermutet:
                print(f"- {name_}: {titel}" + (f"; Reproschritte: {repro[:240]}" if repro else ""))
            vermutungen_zusatz = (" Vorher die Vermutungen ohne Prüfung (oben), eine nach der anderen: Ihre Reproschritte "
                        "probierst du aus, wenn sie nichts im Projekt ändern, und sagst dem Menschen, was du siehst. "
                        "Zeigt sich der Fehler: A — Frank behebt ihn gleich (Frank-Fix); B — die nächste Kaskade "
                        "behebt ihn; C — nicht weiter verfolgen. Auf A schreibst du in den Frank-Fix eine Zeile Aus: "
                        "<Notiz>, auf B kommt er in den Auftrag der nächsten Kaskade, auf C fährst du werkbank.py "
                        "frankfix --verwerfen <Notiz> (Kit-BL-552). Zeigt er sich nicht, fragst du nicht: Du fährst "
                        "werkbank.py frankfix --geprueft <Notiz> und sagst es dem Menschen in einem Satz "
                        "(Kit-BL-561)." + handabnahme.probieren(wurzel))
    # Welle S81 (Kit-BL-589): auch, wenn der Auftrag der nächsten Kaskade liegt und ihr Plan noch nicht
    ordnung = ordnen_satz(wurzel, zwischen and (bool(da["doc"]) or not da["plan"]) and not fix_angelegt
                          and schritt == eigen)
    if ordnung[0]:
        print(ordnung[0])
    if ordnung[1]:
        schritt = ordnung[1] + schritt
    if halt_neues and neues[3] and not da["plan"] and schritt == eigen:  # Welle S98 (Kit-BL-690): verworfen
        if nichts_neues(wurzel, plan, _geaendert_um(wurzel, pfade["auftrag"]))[0]:  # der Auftrag ist noch der alte
            schritt += (" Vorher: Der letzte Lauf von plan hielt, weil kein Test sieht, was die Vorlage ändert (oben); "
                        f"erst {MESSBAR}, und committen (Kit-BL-690).")
    elif halt_neues and not da["plan"] and schritt == eigen:  # Welle S44 (Kit-BL-488): verworfen, plan noch einmal?
        schritt += (" Vorher: Der letzte Lauf von plan hielt, weil Stufe 1 nichts Neues bringt (oben); erst prüfen, ob "
                    "das Verhalten schon steht. Steht es, ist der Auftrag hinfällig (werkbank.py verwerfen "
                    f"{pfade['auftrag']}); ein schärferer Auftrag ändert daran nichts (Kit-BL-488).")
    if vermutet and schritt == eigen and not da["plan"]:
        schritt += " Vorher die Vermutung prüfen (oben, Kit-BL-489)."
    if ledger:
        schritt += (" Dazu .budget-ledger committen: Die Läufe haben dort Zeilen gebucht, und die Startprüfung der "
                    "Sequenz hält an einem Baum an, der nicht leer ist (Exit 3, Kit-BL-447).")
    # je Datei, auch in einem neuen Ordner: Zusammengefasst stünde in einem frischen Projekt nur „plans“ da
    offen = sonst_offen(_git(wurzel, "status", "--short", "--untracked-files=all"), pfade, stamm) if status else []
    if offen:
        schritt += (f" Sonst noch offen im Baum: {', '.join(offen[:5])}{' …' if len(offen) > 5 else ''}. Vor dem "
                    "nächsten Lauf committen, eine Datei des Menschen erst auf seine Antwort; sonst hält die "
                    "Startprüfung an (Exit 3), nach einem Abbruch der Wiederanlauf (Exit 42, Kit-BL-470).")
    gilt = False
    if zeile and not fix_zeile and not os.environ.get(OHNE_BEWEIS):  # mit ihr fragt der Vermittler selbst
        import consultant
        gilt = consultant.freigabe_gilt(wurzel, n)
    print("Nächster Schritt laut Briefing: " + (mit_freigabe(schritt) if gilt else schritt) + vermutungen_zusatz)
    if zeile:
        try:  # Welle S46 (Kit-BL-494): der Satz vor der Frage
            name = handabnahme.kopf((wurzel / pfade["auftrag"]).read_text(encoding="utf-8", errors="replace")
                                    .replace("\r\n", "\n")).get("Plan") or f"Kaskade {n}"
        except OSError:
            name = f"Kaskade {n}"
        print((WAS_JETZT.replace(" vor der Frage", "") if gilt else WAS_JETZT) + (
            frankfix_satz(wurzel) if fix_zeile else
            was_jetzt_kommt(art_der_zeile(zeile, plan), name, gebaut, im_plan, da["fragen"])))
        if gilt:
            print(SEIN_A_GILT.format(n=n))
            return 0
        print(SELBST_FRANKFIX if fix_zeile else SELBST)
        print("Befehl für den Menschen, wörtlich: " + zeile)
    return 0
