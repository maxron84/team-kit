#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (geteilter Zustandscode, bewusst nicht portiert)
"""Beutebuch-Zustandsmaschine für die T.E.A.M.-Vollautomatik.

Parst und setzt die `- **Status**:`-Zeilen der `### HM-<Nr>`-Blöcke in
<Planordner>/beutebuch.md. Der Vorlagen-Block (## Vorlage) wird ignoriert.
Abgeschlossene Funde können nach <Planordner>/beutebuch-archiv.md rotiert
werden (Kaskade 22/Stufe 91) — beide Dateien zusammen bilden den vollständigen
HM-Nummernraum. Der Planordner kommt aus TEAM_PLAN_ORDNER (beide
team.config.* exportieren ihn), Rückfall `plans` (BL-342).

Aufrufe:
  beutebuch.py list [--alle] [--stand]
                                     → "HM-1<TAB>an Frank übergeben" je Zeile
                                       (--alle bezieht das Archiv mit ein;
                                       --stand haengt den Halbsatz der
                                       Stand-Zeile als dritte Spalte an)
  beutebuch.py first <status>       → erste HM-Nr mit diesem Status (Exit 1 = keiner)
  beutebuch.py set <HM-Nr> <status> [--stand <Halbsatz>]
                                     → Status-Zeile des Blocks ersetzen; die
                                       Stand-Zeile zieht mit (BL-277), mit
                                       --stand traegt sie den Halbsatz: was
                                       gebaut ist, was offen bleibt (BL-374)
  beutebuch.py count                → "an Frank übergeben<TAB>2" je Merkwort:
                                       der Status ohne seine Klammer, also
                                       "erledigt<TAB>140" statt je Hash eine
                                       Zeile (BL-381)
  beutebuch.py next-id              → nächste freie HM-Nr, Maximum über
                                       aktivem Buch UND Archiv (z. B. "HM-3")
  beutebuch.py dateien <HM-Nr> [--alle]
                                     → per Backtick referenzierte Dateipfade
                                       aus dem Block dieses Funds, eine je Zeile
                                       (Substanz-Anker für Frank, siehe HM-29);
                                       --alle sucht bei Nicht-Fund auch im Archiv
  beutebuch.py reproducer <HM-Nr> [--alle]
                                     → Pfad aus der Reproducer-Test-Zeile
  beutebuch.py lint [<HM-Nr>] [--alle]
                                     → prueft den Fundblock auf das, was die
                                       Fixphase gleich auswertet: Statuszeile
                                       parsbar UND ein Wert der Status-Kette,
                                       Dateipfad in Backticks, Reproducer-Zeile
                                       (Exit 3 = Maengel, auf stderr).
                                       OHNE Fundnummer wird JEDER Block
                                       geprueft, --alle bezieht das Archiv
                                       mit ein (BL-254). Dazu HINWEISE, die
                                       den Exit nicht aendern: ein Testbefehl
                                       ohne zitierte Ausgabe (BL-289)
  beutebuch.py archiviere [--dry-run]
                                     → verschiebt jeden Block mit Status
                                       'erledigt'/'überholt' wörtlich ans Ende
                                       von plans/beutebuch-archiv.md;
                                       --dry-run gibt nur die betroffenen
                                       Nummern aus, ändert keine Datei

`first`/`count`/`set` arbeiten unverändert nur auf dem aktiven Buch (dort
stehen die Fälle, die noch Arbeit bedeuten).

Optionale globale Flags (vor allem für Fixture-Tests, ersetzen die
Standardpfade auf die echten Dateien):
  --pfad DATEI          aktives Buch statt <Planordner>/beutebuch.md
  --archiv-pfad DATEI   Archiv statt <Planordner>/beutebuch-archiv.md

Fehlt das aktive Buch, meldet jedes Kommando das auf stderr (BL-342) —
Ausgabe und Exit bleiben die eines leeren Buchs.

Status-Vergleich bei first/count/archiviere: exakter Vergleich, außer der
gespeicherte Status beginnt mit dem gesuchten (deckt 'erledigt (Frank-Fix,
abc123)' ab).
"""
import os
import re
import sys
from pathlib import Path

# BL-133: Die AUSGABE dieses Werkzeugs ist UTF-8 — unabhaengig von der Locale
# des Wirts.
#
# Gelesen und geschrieben wird hier ueberall mit ausdruecklichem
# `encoding="utf-8"` (BL-113, BL-129). Fuer stdout/stderr galt weiter Pythons
# Default, und der ist unter Windows die ANSI-Codepage der Maschine — auf einem
# deutschen System cp1252. Ein "an Frank uebergeben" verliess das Werkzeug
# damit als cp1252-Bytes; jeder Aufrufer im Kit liest UTF-8 und bekam an der
# Stelle des Umlauts ein Ersatzzeichen. Der Vergleich mit dem Statuswert aus
# dem Beutebuch schlug dann fehl, und `frank.sh` meldete "Kein Fund mit Status
# 'an Frank uebergeben'" — vor einem Beutebuch, in dem genau der stand.
#
# Warum hier und nicht per PYTHONIOENCODING: Das muesste jeder Aufrufer setzen
# (lib.sh, lib.psm1, die Entrypoints, der Harnisch, der Mensch auf der
# Kommandozeile). Eine Zusicherung, die an fuenf Stellen wiederholt werden
# muss, ist eine, die eine Stelle vergisst.
for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError, OSError):
        # Ein umgelenkter Strom (pytest-capture) ist kein TextIOWrapper. Er
        # ist dann auch nicht das Problem, gegen das dieser Block steht.
        pass

# Diese Datei liegt in team/tools/ — zwei Ebenen unter der Projektwurzel.
# Ein .parent zu wenig ergab team/plans/beutebuch.md, also eine Datei, die es
# nie gibt: das Werkzeug meldete dann still "keine Funde", und die komplette
# Frank-/Axel-Fixphase lief an jedem übergebenen Fund vorbei (BL-1).
REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def plan_ordner():
    """Der konfigurierte Planordner, mit `plans` als Auslieferungswert.

    BL-342: Bis hierher stand `plans` fest verdrahtet — dieselbe Gattung wie
    BL-1, eine Ebene hoeher. In einem Projekt mit anderem Planordner fand das
    Werkzeug still keinen Fund: Frank meldete „nichts zu tun", der Sweep
    „keine neuen Funde", und die Fix-Phase lief an jedem Fund vorbei.
    `kosten.py`, `kit_meldung.py` und `schreibzone.py` lesen den Ordner seit
    BL-209; beide team.config.* exportieren ihn dafuer ausdruecklich.

    Dieselbe Regel wie `plan_ordner()` in kosten.py: gelesen aus der
    Umgebung, ein abschliessender Schraegstrich zaehlt nicht, leer heisst
    `plans`. Eine Kopie statt eines Imports, weil das Werkzeug allein
    lauffaehig bleiben muss (Fixtures kopieren es einzeln).
    """
    roh = os.environ.get("TEAM_PLAN_ORDNER", "").strip().rstrip("/")
    return roh or "plans"


BEUTEBUCH = REPO_ROOT / plan_ordner() / "beutebuch.md"
ARCHIV = REPO_ROOT / plan_ordner() / "beutebuch-archiv.md"
HM_RE = re.compile(r"^###\s+(HM-\d+)")
STATUS_RE = re.compile(r"^(-\s+\*\*Status\*\*:\s*)(.+?)\s*$")
# Der optionale `::…`-Teil fängt Pytest-Node-IDs (`datei.py::test_x`,
# `datei.py::test_x[param]`) und wird VERWORFEN — extrahiert wird nur der
# Dateipfad davor. Ohne ihn scheiterte der Match komplett, weil ":" nicht in der
# Zeichenklasse steht und der Regex Backticks an beiden Enden verlangt: eine so
# referenzierte Datei galt still als "nicht referenziert", der Substanz-Anker
# (team_diff_beruehrt_fund) verwarf jeden Fix, der nur sie berührte, und Frank
# lief in einen endlosen Rollback-Zyklus (im Feld BL-6, real 12,00 USD an HM-4).
DATEI_RE = re.compile(r"`([A-Za-z0-9_./-]+\.[A-Za-z0-9]+)(?:::[^`]*)?`")
# Die Pflichtzeile aus BL-15. Sie ist die EINZIGE Zeile im Fundblock, deren
# Zweck die Absicherung ist — deshalb ist ihr Pfad der richtige Anker fuer
# BL-28, waehrend "irgendeine im Block genannte Datei" auch die Produktivdatei
# treffen kann, die der Fix ohnehin anfasst.
REPRODUCER_RE = re.compile(r"^-\s+\*\*Reproducer-Test\*\*:\s*(.+?)\s*$")
# Die Status-Kette aus CLAUDE.md ("Status-Kette (Beutebuch/Backlog)"), also
# genau die Werte, die die Rollen setzen und suchen. Sie steht hier, weil ein
# Wert AUSSERHALB der Kette heute fuer jedes Werkzeug unsichtbar ist: `list`
# zeigt ihn an, `first` findet ihn nicht, die Rolle meldet "nichts zu tun" —
# und der bezahlte Lauf ist verbraucht, ohne dass irgendwo ein Widerspruch
# auftaucht (BL-115, im Feld an HM-106 passiert). `passt()` deckt dabei die
# Zusaetze ab, die Frank anhaengt ("erledigt (Frank-Fix, abc123)").
STATUS_KETTE = (
    "offen",
    "an Frank übergeben",
    "an Axel übergeben",
    "Fix-Plan liegt vor",
    "erledigt",
    "überholt",
    "an Mensch eskaliert",
)
# Nutzungszeile je Kommando mit Pflichtargument (BL-115).
NUTZUNG = {
    "first": "beutebuch.py first <status>",
    "dateien": "beutebuch.py dateien <HM-Nr> [--alle]",
    "reproducer": "beutebuch.py reproducer <HM-Nr> [--alle]",
    "lint": "beutebuch.py lint [<HM-Nr>] [--alle]",
    "set": "beutebuch.py set <HM-Nr> <status> [--stand <Halbsatz>]",
}


def _lies_zeilen(pfad):
    pfad = Path(pfad)
    if not pfad.is_file():
        return []
    return pfad.read_text(encoding="utf-8").splitlines()


def _schreibe(pfad, inhalt):
    """Schreibt eine Textdatei mit LF — auf JEDER Plattform (BL-137).

    `Path.write_text()` oeffnet im Textmodus mit `newline=None`, und der
    uebersetzt beim Schreiben jedes "\\n" in `os.linesep`, unter Windows also
    in "\\r\\n". Alle Schreibwege hier schreiben die Datei GANZ neu; betroffen
    waeren also nicht die geaenderten Zeilen, sondern alle. Ein einziges
    `beutebuch.py set HM-1 erledigt` haette das gesamte Beutebuch umgeruesst.

    Es ist zeichengleich der Fehler aus BL-129 — dort `os.fdopen(fd, "w")` in
    `kosten.py`. Dieselbe Schicht, dieselbe Vorgabe, dasselbe Byte; damals nur
    an der Stelle behoben, an der der Fund gemacht wurde.

    Anders als bei den Konfigurationen faengt hier nichts auf: Das Beutebuch
    liegt unter dem Plan-Ordner, dessen Name konfigurierbar ist. Das
    `.gitattributes`-Fragment aus BL-136 kann es nicht mit einer festen Regel
    treffen (nachgemessen im Feldprojekt: `attr/` leer) — was hier geschrieben
    wird, wird genau so eingecheckt.

    Beim Lesen gilt weiter `read_text` mit universal newlines. Ein Buch, das
    vor diesem Fix CRLF bekommen hat, wird dadurch beim naechsten Schreiben
    normalisiert statt vererbt.
    """
    pfad = Path(pfad)
    with pfad.open("w", encoding="utf-8", newline="") as fh:
        fh.write(inhalt)


def block_text(hm_soll, pfad=BEUTEBUCH):
    """Liefert den rohen Textblock '### HM-<n> …' bis vor den nächsten
    '### '/'## '-Header, oder None, wenn hm_soll dort nicht existiert."""
    zeilen = _lies_zeilen(pfad)
    start = None
    for i, zeile in enumerate(zeilen):
        m = HM_RE.match(zeile)
        if m and m.group(1) == hm_soll:
            start = i
            break
    if start is None:
        return None
    ende = len(zeilen)
    for j in range(start + 1, len(zeilen)):
        if zeilen[j].startswith("### ") or zeilen[j].startswith("## "):
            ende = j
            break
    return "\n".join(zeilen[start:ende])


def parse(pfad=BEUTEBUCH):
    """Liefert Liste (hm_id, status, status_zeilennr); Vorlagen-Block zählt nicht."""
    eintraege = []
    current, in_vorlage = None, False
    for nr, zeile in enumerate(_lies_zeilen(pfad)):
        if zeile.startswith("## "):
            in_vorlage = zeile.strip().lower().startswith("## vorlage")
            current = None
            continue
        if in_vorlage:
            continue
        m = HM_RE.match(zeile)
        if m:
            current = m.group(1)
            continue
        s = STATUS_RE.match(zeile)
        if s and current:
            eintraege.append((current, s.group(2), nr))
            current = None
    return eintraege


def passt(gespeichert: str, gesucht: str) -> bool:
    # BL-484: 'ueberholt' zählt als 'überholt', gespeichert wie gesucht
    gespeichert, gesucht = status_normal(gespeichert), status_normal(gesucht)
    return gespeichert == gesucht or gespeichert.startswith(gesucht)


def _blockbereiche(zeilen):
    """Liefert alle HM-Blöcke einer Zeilenliste als dicts mit hm/status/
    start/ende/core. `ende` ist EXKLUSIV, reicht bis zum nächsten
    '### '/'## '-Header (oder EOF) und schließt die trennende Leerzeile am
    Blockende mit ein -- so kann ein Block per zeilen[start:ende] sauber
    herausgeschnitten werden, ohne Lücken/Doppel-Leerzeilen zu hinterlassen.
    `core` ist derselbe Blockinhalt OHNE die trennenden Leerzeilen davor/
    danach -- das ist der Text, der (byte-gleich) archiviert wird."""
    n = len(zeilen)
    ergebnisse = []
    i = 0
    while i < n:
        m = HM_RE.match(zeilen[i])
        if not m:
            i += 1
            continue
        start = i
        j = i + 1
        while j < n and not (zeilen[j].startswith("### ") or zeilen[j].startswith("## ")):
            j += 1
        core_ende = j
        while core_ende > start + 1 and zeilen[core_ende - 1] == "":
            core_ende -= 1
        status = None
        for zeile in zeilen[start + 1:core_ende]:
            s = STATUS_RE.match(zeile)
            if s:
                status = s.group(2)
                break
        ergebnisse.append({
            "hm": m.group(1),
            "status": status,
            "start": start,
            "ende": j,
            "core": zeilen[start:core_ende],
        })
        i = j
    return ergebnisse


def bloecke(pfad):
    return _blockbereiche(_lies_zeilen(pfad))


def archiviere(aktiv_pfad=BEUTEBUCH, archiv_pfad=ARCHIV, dry_run=False):
    """Verschiebt jeden Block mit Status 'erledigt'/'überholt' wörtlich vom
    aktiven Buch ans Ende des Archivs. Gibt die Liste der verschobenen
    HM-IDs zurück. Ohne Treffer oder im --dry-run bleiben beide Dateien
    unangetastet (Idempotenz/Nebenwirkungsfreiheit)."""
    aktiv_pfad = Path(aktiv_pfad)
    zeilen = _lies_zeilen(aktiv_pfad)
    kandidaten = _blockbereiche(zeilen)
    verschieben = [
        b for b in kandidaten
        if b["status"] and (passt(b["status"], "erledigt") or passt(b["status"], "überholt"))
    ]
    if dry_run or not verschieben:
        return [b["hm"] for b in verschieben]

    entfernen = set()
    for b in verschieben:
        entfernen.update(range(b["start"], b["ende"]))
    neue_aktiv_zeilen = [z for i, z in enumerate(zeilen) if i not in entfernen]
    _schreibe(aktiv_pfad, "\n".join(neue_aktiv_zeilen) + "\n")

    archiv_pfad = Path(archiv_pfad)
    bestehend = archiv_pfad.read_text(encoding="utf-8").rstrip("\n") if archiv_pfad.is_file() else ""
    neue_bloecke = "\n\n".join("\n".join(b["core"]) for b in verschieben)
    inhalt = f"{bestehend}\n\n{neue_bloecke}\n" if bestehend else f"{neue_bloecke}\n"
    _schreibe(archiv_pfad, inhalt)

    return [b["hm"] for b in verschieben]


def _next_id(aktiv_pfad, archiv_pfad):
    nummern = [int(hm.split("-")[1]) for hm, _, _ in parse(aktiv_pfad)]
    nummern += [int(hm.split("-")[1]) for hm, _, _ in parse(archiv_pfad)]
    return f"HM-{max(nummern, default=0) + 1}"


def reproducer_pfad(text):
    """Pfad aus der `- **Reproducer-Test**:`-Zeile eines Fundblocks, oder None.

    Der Pfad MUSS in Backticks stehen (BL-15) — eine Zeile ohne Backticks ist
    fuer jedes Werkzeug unlesbar und gilt deshalb als nicht gesetzt."""
    for zeile in text.splitlines():
        m = REPRODUCER_RE.match(zeile)
        if not m:
            continue
        treffer = DATEI_RE.findall(m.group(1))
        return treffer[0] if treffer else None
    return None


def lint(hm_soll, pfad=BEUTEBUCH):
    """Prueft EINEN Fundblock auf genau das, was die Fixphase gleich auswerten
    wird. Liefert eine Liste von Maengeln (leer = brauchbar) oder None, wenn
    es den Fund nicht gibt.

    BL-29: Im Feld nannte ein Fundblock die Fundstelle als `pfad::testname` in
    Backticks. Der Substanz-Anker erkannte sie nicht als Datei, Franks
    inhaltlich KORREKTER Fix scheiterte am Anker und wurde zurueckgesetzt —
    der Fehlversuchszaehler stand danach auf 1, ohne dass Frank einen Fehler
    gemacht hatte. Kostenpunkt: ein vollstaendiger Frank-Lauf.

    Der gemeinsame Nenner mit BL-11 und BL-15: Der Fundblock ist ein
    MASCHINENLESBARES Dokument, wird aber von Harry, Marv und dem Architekten
    wie Prosa geschrieben — und niemand prueft ihn, bevor er Geld kostet.
    Prueflinge sind deshalb genau die drei Groessen, an denen die Fixphase
    entscheidet: Statuszeile parsbar, mindestens ein Dateipfad extrahierbar,
    Reproducer-Zeile vorhanden und in Backticks.

    Die Kostenlogik ist dieselbe wie bei BL-23: Pruefungen, die VOR dem
    bezahlten Aufruf laufen, sind die einzigen, die den Aufruf noch sparen
    koennen."""
    text = block_text(hm_soll, pfad)
    if text is None:
        return None
    return lint_text(text)


def lint_text(text):
    """Derselbe Pruefkatalog, auf einen bereits herausgeschnittenen Block.

    BL-254: Gebaut, damit `lint` ohne Fundnummer JEDEN Block pruefen kann, ohne
    die Datei je Fund erneut zu lesen. Der Katalog selbst ist unveraendert —
    was hier steht, hat die Fixphase gleich auszuwerten."""
    maengel = []
    status_treffer = [STATUS_RE.match(z) for z in text.splitlines()]
    status_treffer = [m for m in status_treffer if m]
    if not status_treffer:
        maengel.append(
            "keine parsbare `- **Status**:`-Zeile — die Fixphase findet den "
            "Fund nicht und kann seinen Status nicht fortschreiben.")
    else:
        wert = status_treffer[0].group(2)
        if not status_bekannt(status_normal(wert)):
            maengel.append(
                f"die Statuszeile traegt '{wert}' — das ist kein Wert der "
                f"Status-Kette ({', '.join(STATUS_KETTE)}). `first` findet den "
                f"Fund damit nicht, die Rolle meldet 'nichts zu tun', und der "
                f"Lauf ist verbraucht. Haeufigster Fall: der UEBERGANG statt "
                f"des Zielwerts eingetragen ('offen → an Frank übergeben' "
                f"statt 'an Frank übergeben').")
    if not DATEI_RE.findall(text):
        maengel.append(
            "kein Dateipfad in Backticks — der Substanz-Anker "
            "(team_diff_beruehrt_fund) kann keinen Fix als zum Fund gehoerig "
            "erkennen und wuerde JEDEN Fix zuruecknehmen.")
    zeilen = [z for z in text.splitlines() if REPRODUCER_RE.match(z)]
    if not zeilen:
        maengel.append(
            "keine `- **Reproducer-Test**:`-Zeile (Pflicht seit Kit-BL-15) — ohne "
            "sie kennt niemand den Namen, unter dem die Absicherung entstehen "
            "soll.")
    elif not reproducer_pfad(text):
        maengel.append(
            "die `- **Reproducer-Test**:`-Zeile nennt keinen Pfad in "
            "Backticks — fuer ein Werkzeug ist sie damit leer.")
    elif len(zeilen) > 1:
        # BL-210, zweiter Befund: Der Lint prueft das VORHANDENSEIN der Zeile,
        # nicht ihre EINDEUTIGKEIT. Im Feld hat ein zweiter Sweep die fehlende
        # Zeile eines fremden Fundes bemerkt und nachgetragen — ans Ende
        # SEINES EIGENEN Blocks. Der Block trug damit zwei Zeilen, eine davon
        # mit dem Testnamen eines fremden Fundes, und der Lint meldete beide
        # Funde folgerichtig falsch: sauber fuer den einen (er hat ja eine
        # Zeile), unbrauchbar fuer den anderen (dort fehlt sie weiter).
        #
        # `reproducer_pfad` nimmt die ERSTE Zeile. Welche das ist, entscheidet
        # damit die Reihenfolge im Block statt der Absicht — genau die Sorte
        # stiller Zuordnung, die BL-216 an anderer Stelle teuer gemacht hat.
        maengel.append(
            f"{len(zeilen)} `- **Reproducer-Test**:`-Zeilen in EINEM Fundblock "
            f"— es gilt die erste, die zweite ist unsichtbar. Haeufigster "
            f"Fall: Die Zeile eines FREMDEN Fundes wurde hier nachgetragen "
            f"(Kit-BL-210). Sie gehoert in den Block, zu dem sie gehoert.")
    return maengel


def lint_alle(pfade):
    """Prueft JEDEN Fundblock der angegebenen Dateien. Liefert [(hm, maengel)].

    BL-254, der Fund: Im Feld schrieb Frank einen regelkonformen Beifang-Fund
    MITTEN in den Block seines Vorgaengers — zwischen dessen vorletzten Absatz
    und seine `Reproducer-Test`-Zeile. Danach endete der fremde Fund ohne
    Pflichtzeile und der neue trug am Ende eine fremde. KEIN Zeichen ging
    verloren, der Diff sah aus wie Routine, und der Read-Only-Guard kann das
    prinzipiell nicht sehen: Er urteilt ueber SCHREIBZONEN, das Beutebuch ist
    fuer Frank eine erlaubte Datei, und die Lage eines Anhangs ist eine Frage
    der STRUKTUR, nicht des Pfades.

    Die Pruefung dagegen gab es laengst — sie war nur nicht ueber den Bestand
    zu fahren: `lint` verlangte eine Fundnummer, also prueft man den Fund, an
    den man gerade denkt. Der zerschnittene ist der andere.

    Nebenbefund derselben Meldung, gemessen an 141 Funden: `lint` kannte kein
    `--alle` und suchte nie im Archiv — 126 der 141 Funde (89 Prozent) waren
    damit unerreichbar, obwohl `archiviere` Bloecke WOERTLICH verschiebt, also
    auch einen bereits zerschnittenen."""
    ergebnis = []
    for pfad in pfade:
        for block in _blockbereiche(_lies_zeilen(pfad)):
            ergebnis.append((block["hm"], lint_text("\n".join(block["core"]))))
    return ergebnis


# BL-289: Ein Testbefehl in Backticks ist die Form, in der ein Fund das
# Ergebnis eines Befehls behauptet (im Feld: "`python -m pytest <datei> -q`
# zeigt den roten Fall"). Gesucht wird der BEFEHL, nicht das Wort: Der Laeufer
# muss am Anfang stehen oder nach einem Leerzeichen und darf nicht weiter-
# gehen — `pytest.raises`, `pytest.ini` und `test_pytest_x.py` sind Namen.
BACKTICK_RE = re.compile(r"`([^`\n]+)`")
TESTBEFEHL_RE = re.compile(
    r"(?:^|\s)(?:pytest|py\.test|unittest|npm\s+(?:run\s+)?test|"
    r"npx\s+(?:jest|vitest)|jest|vitest|dotnet\s+test|go\s+test|cargo\s+test|"
    r"mvn\s+test|\S*gradlew?\s+test|phpunit|rspec|Invoke-Pester|bats)(?:\s|$)")
# Eine zitierte Ausgabe: ein Codeblock oder ein Zitat im Fundblock.
ZITAT_RE = re.compile(r"^\s*(?:```|~~~|>)", re.MULTILINE)
# BL-373: Die zweite Form, die BL-289 ausdruecklich erlaubt — das Ergebnis als
# ERWARTUNG ("soll rot werden"), weil der Finder es nicht ausfuehren darf: Im
# Loop-Sweep startet das Red Team nur den Smoke-Test. Im Feld bekam jeder
# regelkonforme Fund mit Reproducer-Befehl den Hinweis, und der Stakeholder
# las ihn als Warnung ueber den Lauf. Steht eines dieser Worte in der Zeile des
# Befehls oder in der folgenden, entfaellt er.
ERWARTUNG_RE = re.compile(
    r"erwartung|erwartet|soll(?:te)?\s+rot|nicht\s+ausgef(?:ü|ue)hrt", re.I)
# Das Etikett eines Blockfelds (`- **Erwartung**: …`). In der FOLGENDEN Zeile
# zaehlt es nicht: Die Vorlage setzt das Feld `Erwartung` (das erwartete
# Verhalten des Produkts) direkt unter die Reproschritte — mit dem Etikett
# als Ausweis entfiele der Hinweis gerade im Feldfall aus BL-289.
FELD_ETIKETT_RE = re.compile(r"^\s*-\s+\*\*[^*\n]+\*\*:\s*")
# Nur VOR dem Fix ist der Hinweis etwas wert — ueber `--alle` liefe er sonst
# durch den ganzen erledigten Bestand.
HINWEIS_STATUS = ("offen", "an Frank übergeben", "an Axel übergeben")


def unbelegte_testbefehle(text):
    """Die Testbefehle eines Blocks (in Backticks), deren Ergebnis weder
    zitiert sein muss noch als Erwartung dasteht (BL-289, BL-373).

    Als Erwartung gilt ein Befehl, wenn in seiner Zeile oder in der folgenden
    "Erwartung", "erwartet", "soll rot" oder "nicht ausgefuehrt" steht — in
    der folgenden ohne das Etikett eines neuen Blockfelds (FELD_ETIKETT_RE).
    Je Befehl, nicht je Block: Nennt ein Fund einen Befehl als Erwartung und
    behauptet fuer einen zweiten ein Ergebnis, bleibt der zweite unbelegt."""
    zeilen = text.splitlines()
    unbelegt = []
    for i, zeile in enumerate(zeilen):
        befehle = [span for span in BACKTICK_RE.findall(zeile)
                   if TESTBEFEHL_RE.search(span)]
        if not befehle:
            continue
        folgende = (FELD_ETIKETT_RE.sub("", zeilen[i + 1], count=1)
                    if i + 1 < len(zeilen) else "")
        if ERWARTUNG_RE.search(zeile) or ERWARTUNG_RE.search(folgende):
            continue
        unbelegt.extend(befehle)
    return unbelegt


# BL-372: Ein Fund, der den Menschen braucht, hat im Loop keinen Ausgang. Im
# Feld stand "(nicht angelegt; Entscheid des Stakeholders nötig)" in der
# Reproducer-Zeile, der Status regelkonform auf 'an Frank übergeben'. Frank
# fand den Entscheid zu Recht nicht, die Fix-Phase rollte dreimal zurueck, und
# Axel ermittelte fuer 9,61 USD. Gelesen werden nur die Zeilen Reproducer-Test
# und Stand, dort nur der Text AUSSERHALB von Backticks: `test_hm3_probe.py`
# ist ein Name, kein Wort. "\bprobe" laesst die Gegenprobe aus — die ist
# Franks Arbeit, nicht die des Menschen.
MENSCH_RE = re.compile(r"entscheid|\bprobe|stakeholder|n(?:ö|oe)tig", re.I)


def braucht_den_menschen(text):
    """Das erste Wort aus MENSCH_RE in der Reproducer- oder Stand-Zeile eines
    Blocks, ausserhalb von Backticks — oder None (BL-372)."""
    for zeile in text.splitlines():
        if not (REPRODUCER_RE.match(zeile) or STAND_RE.match(zeile)):
            continue
        m = MENSCH_RE.search(BACKTICK_RE.sub("", zeile))
        if m:
            return m.group(0)
    return None


def hinweise_text(text):
    """Hinweise zu einem Fundblock, die den Exit NICHT aendern (BL-289).

    Der Feldfall: Harry behauptete einen roten Test, ohne ihn auszufuehren;
    die Herleitung aus dem Kontrollfluss uebersah eine Datendatei, und der
    Test war gruen. Frank baute trotzdem eine Absicherung (1,42 USD), der
    Architekt musste den Fund widerlegen.

    Ein Hinweis und kein Mangel, weil die Pruefung eine Heuristik ist: Ein
    Mangel sperrt den Fund fuer Frank (Exit 5), und ein gesperrter ECHTER Fund
    waere teurer als ein ueberlesener Hinweis."""
    status = next((m.group(2) for m in map(STATUS_RE.match, text.splitlines())
                   if m), None)
    if status is None or not any(passt(status, s) for s in HINWEIS_STATUS):
        return []
    hinweise = []
    if unbelegte_testbefehle(text) and not ZITAT_RE.search(text):
        hinweise.append(
            "Hinweis (sperrt nicht): Der Block nennt einen Testbefehl, zitiert "
            "aber keine Ausgabe. Ist er ausgefuehrt? Ein Befehlsergebnis wird "
            "belegt, nicht hergeleitet (Kit-BL-289) — im Feld war der "
            "behauptete rote Test gruen. Nicht ausgefuehrt: das Ergebnis als "
            "Erwartung schreiben (Kit-BL-373).")
    wort = braucht_den_menschen(text) if passt(status, "an Frank übergeben") else None
    if wort:
        hinweise.append(
            f"Hinweis (sperrt nicht): Der Fund ist an Frank übergeben, spricht "
            f"aber von \"{wort}\". Braucht sein Fix einen Entscheid oder einen "
            f"Lauf, den nur der Mensch liefern kann? Dann nicht an Frank: "
            f"Status 'offen', in der Stand-Zeile, was fehlt "
            f"(Ausschlusskriterium, Kit-BL-372) — im Feld kostete so ein Fund "
            f"drei Rollbacks und eine Ermittlung.")
    # BL-277: Datierte Nachtraege unten, aber eine aeltere (oder gar keine)
    # Stand-Zeile oben — dann liest die planende Rolle einen veralteten Kopf.
    zeilen = text.splitlines()
    nachtraege = [d for z in zeilen if NACHTRAG_RE.search(z)
                  for d in DATUM_RE.findall(z)]
    if nachtraege:
        juengster = max(nachtraege)
        stand = next((m.group(1) for m in map(STAND_DATUM_RE.match, zeilen)
                      if m), None)
        if stand is None:
            hinweise.append(
                f"Hinweis (sperrt nicht): Der Block hat datierte Nachtraege "
                f"(bis {juengster}), aber keine `- **Stand**:`-Zeile am Kopf. "
                f"Wer ihn von oben liest, haelt den Kopf fuer den Stand "
                f"(Kit-BL-277).")
        elif stand < juengster:
            hinweise.append(
                f"Hinweis (sperrt nicht): Die Stand-Zeile ({stand}) ist aelter "
                f"als der juengste Nachtrag ({juengster}) — Datum UND Halbsatz "
                f"nachziehen (Kit-BL-277).")
    return hinweise


STAND_RE = re.compile(r"^-\s+\*\*Stand\*\*:\s*(.*?)\s*$")


def _stand_halbsatz(hm, *pfade):
    """Der Text der Stand-Zeile eines Funds ohne Datum, oder "" (BL-372)."""
    for pfad in pfade:
        text = block_text(hm, pfad)
        if text is None:
            continue
        for zeile in text.splitlines():
            m = STAND_RE.match(zeile)
            if m:
                return re.sub(r"^\d{4}-\d{2}-\d{2}\s*—\s*", "", m.group(1))
        return ""
    return ""
STAND_DATUM_RE = re.compile(r"^-\s+\*\*Stand\*\*:\s*(\d{4}-\d{2}-\d{2})")
DATUM_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")
NACHTRAG_RE = re.compile(r"nachtrag", re.I)


def _stand_mitziehen(zeilen, status_zeile, status_neu, ende="\n", halbsatz=None):
    """BL-277: Ein Statuswechsel zieht die `Stand`-Zeile des Blocks mit.

    Ein Fundblock waechst nach unten und wird von oben gelesen. Im Feld wurde
    eine Kaskade auf dem Kopf eines 183 Zeilen langen Blocks geplant — dass
    die Haelfte seit neun Tagen gebaut war, stand in den Nachtraegen darunter.
    Eine Prompt-Auflage allein haelt das nicht: Besser ist, dass das Werkzeug
    die Zeile beim Schreiben selbst mitzieht. Fehlt sie, wird sie direkt unter
    der Statuszeile angelegt.

    BL-374: Mit Halbsatz traegt die Zeile ihn statt der Formel. Im Feld
    quittierte Frank einen bewusst offenen Rest im Halbsatz der Stand-Zeile,
    und das naechste `set` ueberschrieb ihn mit "Status auf … gesetzt" — die
    planende Rolle las danach einen erledigten Fund ohne Rest."""
    from datetime import date
    if halbsatz:
        text = f"- **Stand**: {date.today().isoformat()} — {halbsatz}"
    else:
        text = f"- **Stand**: {date.today().isoformat()} — Status auf '{status_neu}' gesetzt"
    j = status_zeile + 1
    while j < len(zeilen) and not (zeilen[j].startswith("### ")
                                   or zeilen[j].startswith("## ")):
        if STAND_RE.match(zeilen[j].rstrip("\n")):
            zeilen[j] = text + ("\n" if zeilen[j].endswith("\n") else "")
            return
        j += 1
    if ende:
        zeilen.insert(status_zeile + 1, text + "\n")
    else:
        # Die Statuszeile war die letzte der Datei, ohne Zeilenende.
        zeilen[status_zeile] += "\n"
        zeilen.insert(status_zeile + 1, text)


def status_bekannt(wert: str) -> bool:
    """Ist `wert` ein Wert der Status-Kette (mit erlaubtem Klammerzusatz)?

    Bewusst STRENGER als `passt()`. `passt()` vergleicht mit `startswith`, und
    genau daran waere die Pruefung vorbeigelaufen, fuer die sie gebaut ist:
    'offen → an Frank übergeben' BEGINNT mit 'offen' und saehe damit gueltig
    aus — waehrend `first 'an Frank übergeben'` den Fund nicht findet, was der
    ganze Punkt von BL-115 ist. Erlaubt ist deshalb nur der blanke Wert oder
    der Wert plus Klammerzusatz, wie Frank ihn schreibt:
    'erledigt (Frank-Fix, abc1234)'."""
    return any(wert == bekannt or wert.startswith(bekannt + " (")
               for bekannt in STATUS_KETTE)


# BL-484 (Skizze H, Welle S42): Im Feld setzte der Berater einen Fund mit `set HM-8 "ueberholt"`, ohne Umlaut.
# Der Wert lag außerhalb der Kette: stand nannte den Fund danach in jedem Lauf als offen. `set` schreibt seitdem
# die Schreibweise der Kette, und wer liest, nimmt die alte Schreibweise wie die richtige.
UMSCHRIFT = (("ueberholt", "überholt"), ("uebergeben", "übergeben"))


def status_normal(wert: str) -> str:
    """Die Schreibweise der Status-Kette für einen Wert ohne Umlaute ('ueberholt' → 'überholt',
    'an Frank uebergeben' → 'an Frank übergeben'); jeder andere Wert bleibt, wie er ist."""
    neu = wert
    for alt, echt in UMSCHRIFT:
        neu = neu.replace(alt, echt)
    return neu if neu != wert and status_bekannt(neu) else wert


def _arg(rest, idx, cmd):
    """Pflichtargument holen — oder Nutzungshinweis und Exit 2.

    BL-115(b): `beutebuch.py first` ohne Argument endete in `rest[0]`, also in
    einem IndexError-Traceback. Der Aufruf steht ausgerechnet am Anfang der
    Gegenprobe "ist mein Fund ueberhaupt auffindbar?" — dort sieht ein
    Traceback wie ein kaputtes Werkzeug aus, waehrend nur ein Argument fehlt.
    Exit 2 ist derselbe Code, den `_pop_flag` und das unbekannte Kommando
    schon fuer Bedienfehler benutzen."""
    if idx < len(rest):
        return rest[idx]
    print(f"FEHLER: Aufruf unvollstaendig. Nutzung: {NUTZUNG[cmd]}", file=sys.stderr)
    if cmd in ("first", "set"):
        print("  Statuswerte der Kette: " + ", ".join(STATUS_KETTE), file=sys.stderr)
    sys.exit(2)


def _fehlendes_buch_melden(pfad, eigens):
    """BL-342: Ein fehlendes Beutebuch wird GEMELDET, nicht als leeres gelesen.

    `_lies_zeilen` liefert fuer eine fehlende Datei eine leere Liste, und jede
    Antwort darauf — keine Funde, `first` mit Exit 1, `next-id` HM-1 — sieht
    aus wie ein leeres Buch. Das war der stille Pfad aus BL-1 und BL-342: Die
    Rolle meldete „nichts zu tun", und niemand erfuhr, dass sie an der
    falschen Stelle gesucht hatte.

    WARUM WARNUNG UND NICHT FEHLER: Die Rollen werten Exit und stdout dieses
    Werkzeugs aus, und ein neuer Exit-Code braeche sie, statt sie aufzuklaeren.
    `redteam.sh` liest `next-id` unter `set -e` — ein Exit ungleich 0 beendete
    den Sweep; `redteam.ps1` ruft `.Trim()` auf die Ausgabe, und eine leere
    waere dort unter 'Stop' ein Abbruch; `frank.*`, `axel.*` und die
    Vollautomatik lesen `first` ueber den Exit (1 = keiner) und `list` ueber
    stdout. Deshalb bleiben Ausgabe und Exit die eines leeren Buchs, und die
    Meldung geht auf stderr — dorthin, wo die Rollen-Skripte sie ins Log
    schreiben, solange sie stderr nicht ausdruecklich verwerfen.
    """
    pfad = Path(pfad)
    if pfad.is_file():
        return
    try:
        anzeige = pfad.resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        anzeige = pfad.as_posix()
    roh = os.environ.get("TEAM_PLAN_ORDNER", "").strip()
    if eigens:
        herkunft = "so mit --pfad angegeben"
    elif roh.rstrip("/"):
        herkunft = f"Planordner aus TEAM_PLAN_ORDNER ('{roh}')"
    else:
        herkunft = ("TEAM_PLAN_ORDNER ist nicht gesetzt, es gilt der "
                    "Auslieferungswert 'plans'")
    print(f"WARNUNG: Kein Beutebuch unter {anzeige} — {herkunft}. Die Antwort "
          f"gilt einem LEEREN Buch und heisst nicht 'keine Funde' (Kit-BL-342).",
          file=sys.stderr)


# Die Kommandos, die das aktive Buch lesen oder schreiben — also alle. Ein
# unbekanntes Kommando bekommt seine eigene Meldung, keine zweite dazu.
KOMMANDOS = ("list", "first", "count", "next-id", "dateien", "reproducer",
             "lint", "archiviere", "set")


def _pop_flag(argv, name):
    if name in argv:
        idx = argv.index(name)
        if idx + 1 >= len(argv):
            print(f"FEHLER: {name} braucht einen Wert.", file=sys.stderr)
            sys.exit(2)
        wert = argv[idx + 1]
        del argv[idx:idx + 2]
        return wert
    return None


# BL-329: die drei Schreibweisen der Hilfe wie bei kosten.py und den
# Entrypoints (BL-223) — an jeder Stelle, als exakter Token. Dann der
# Dateikopf, Exit 0, und sonst nichts: Hinter einem schreibenden Verb
# wird nichts geschrieben.
HILFE_SCHALTER = ("--hilfe", "--help", "-h")


def main() -> int:
    argv = sys.argv[1:]
    if any(a in HILFE_SCHALTER for a in argv):
        print(__doc__.strip())
        return 0
    eigener_pfad = _pop_flag(argv, "--pfad")
    aktiv_pfad = eigener_pfad or BEUTEBUCH
    archiv_pfad = _pop_flag(argv, "--archiv-pfad") or ARCHIV
    cmd = argv[0] if argv else "list"
    # BL-374: Bei `set` traegt --stand einen Wert, bei `list` ist es ein
    # Schalter (BL-372) — erst das Kommando, dann der Schalter. Der Halbsatz
    # ist eine Zeile im Fundblock: Leer waere er die Formel mit anderem Namen,
    # ein Zeilenumbruch zerschnitte den Block.
    halbsatz = _pop_flag(argv, "--stand") if cmd == "set" else None
    if halbsatz is not None:
        halbsatz = " ".join(halbsatz.split())
        if not halbsatz:
            print("FEHLER: --stand braucht einen Halbsatz (Kit-BL-374).",
                  file=sys.stderr)
            return 2
    rest = argv[1:]
    if cmd in KOMMANDOS:
        _fehlendes_buch_melden(aktiv_pfad, eigener_pfad is not None)

    if cmd == "list":
        eintraege = parse(aktiv_pfad)
        if "--alle" in rest:
            eintraege = eintraege + parse(archiv_pfad)
        if "--stand" in rest:
            # BL-372: Der Abschlussbericht nennt je Fund, der auf den Menschen
            # wartet, was fehlt — das steht im Halbsatz der Stand-Zeile.
            for hm, status, _ in eintraege:
                print(f"{hm}\t{status}\t{_stand_halbsatz(hm, aktiv_pfad, archiv_pfad)}")
            return 0
        for hm, status, _ in eintraege:
            print(f"{hm}\t{status}")
        return 0

    if cmd == "first":
        gesucht = _arg(rest, 0, "first")
        for hm, status, _ in parse(aktiv_pfad):
            if passt(status, gesucht):
                print(hm)
                return 0
        return 1

    if cmd == "count":
        # BL-381: gezaehlt wird je Merkwort, nicht je Status-Text. Ein
        # erledigter Fund heisst `erledigt (Frank-Fix, <hash>)` — im Feld
        # standen im Bericht 158 Zeilen mit "1" statt "erledigt 140". Die
        # Klammer bleibt im Buch; hier zaehlt der Teil davor.
        zaehler = {}
        for _, status, _ in parse(aktiv_pfad):
            merkwort = status.split(" (", 1)[0].strip() or status
            zaehler[merkwort] = zaehler.get(merkwort, 0) + 1
        for status, n in sorted(zaehler.items()):
            print(f"{status}\t{n}")
        return 0

    if cmd == "next-id":
        print(_next_id(aktiv_pfad, archiv_pfad))
        return 0

    if cmd == "dateien":
        hm_soll = _arg(rest, 0, "dateien")
        alle = "--alle" in rest
        text = block_text(hm_soll, aktiv_pfad)
        if text is None and alle:
            text = block_text(hm_soll, archiv_pfad)
        if text is None:
            print(f"FEHLER: {hm_soll} nicht im Beutebuch gefunden.", file=sys.stderr)
            return 1
        for pfad in sorted(set(DATEI_RE.findall(text))):
            print(pfad)
        return 0

    if cmd == "reproducer":
        # BL-28: Der Pfad aus der Reproducer-Test-Zeile, allein. Exit 1, wenn
        # der Fund fehlt oder die Zeile keinen Pfad in Backticks traegt.
        hm_soll = _arg(rest, 0, "reproducer")
        text = block_text(hm_soll, aktiv_pfad)
        if text is None and "--alle" in rest:
            text = block_text(hm_soll, archiv_pfad)
        if text is None:
            print(f"FEHLER: {hm_soll} nicht im Beutebuch gefunden.", file=sys.stderr)
            return 1
        pfad = reproducer_pfad(text)
        if not pfad:
            return 1
        print(pfad)
        return 0

    if cmd == "lint":
        # BL-29: Was die Fixphase gleich auswerten wird, wird VOR dem ersten
        # bezahlten Frank-Aufruf geprueft.
        #
        # BL-254: Ohne Fundnummer wird JEDER Block geprueft. Der Grund ist der
        # Fund selbst — ein Anhang, der einen FREMDEN Block zerschneidet,
        # hinterlaesst einen Mangel an einem Fund, an den gerade niemand denkt.
        # Wer eine Nummer nennen muss, prueft den Fund, den er im Sinn hat.
        alle = "--alle" in rest
        rest = [a for a in rest if a != "--alle"]
        if not rest:
            pfade = [aktiv_pfad] + ([archiv_pfad] if alle else [])
            ergebnis = lint_alle(pfade)
            befunde = [(hm, maengel) for hm, maengel in ergebnis if maengel]
            geprueft = len(ergebnis)
            for hm, maengel in befunde:
                for mangel in maengel:
                    print(f"[{hm}] {mangel}", file=sys.stderr)
            for pfad in pfade:
                for block in _blockbereiche(_lies_zeilen(pfad)):
                    for hinweis in hinweise_text("\n".join(block["core"])):
                        print(f"[{block['hm']}] {hinweis}", file=sys.stderr)
            umfang = "Beutebuch und Archiv" if alle else "Beutebuch"
            if not alle:
                print(f"  ({geprueft} Fundbloecke aus dem {umfang} geprueft; "
                      f"--alle bezieht das Archiv mit ein)", file=sys.stderr)
            else:
                print(f"  ({geprueft} Fundbloecke aus {umfang} geprueft)",
                      file=sys.stderr)
            return 3 if befunde else 0
        hm_soll = _arg(rest, 0, "lint")
        maengel = lint(hm_soll, aktiv_pfad)
        # BL-254, Nebenbefund: `lint` kannte als einziges der lesenden Verben
        # kein `--alle` — gemessen an 141 Funden waren damit 126 (89 Prozent
        # des Bestands) unerreichbar, und `archiviere` verschiebt Bloecke
        # WOERTLICH, also auch einen bereits zerschnittenen.
        text = block_text(hm_soll, aktiv_pfad)
        if maengel is None and alle:
            maengel = lint(hm_soll, archiv_pfad)
            text = block_text(hm_soll, archiv_pfad)
        if maengel is None:
            print(f"FEHLER: {hm_soll} nicht im Beutebuch gefunden.", file=sys.stderr)
            return 1
        for mangel in maengel:
            print(f"[{hm_soll}] {mangel}", file=sys.stderr)
        for hinweis in hinweise_text(text or ""):
            print(f"[{hm_soll}] {hinweis}", file=sys.stderr)
        return 3 if maengel else 0

    if cmd == "archiviere":
        dry_run = "--dry-run" in rest
        verschoben = archiviere(aktiv_pfad, archiv_pfad, dry_run=dry_run)
        for hm in verschoben:
            print(hm)
        return 0

    if cmd == "set":
        hm_soll, status_neu = _arg(rest, 0, "set"), status_normal(_arg(rest, 1, "set"))  # BL-484
        for hm, _, zeilennr in parse(aktiv_pfad):
            if hm == hm_soll:
                aktiv_pfad = Path(aktiv_pfad)
                zeilen = aktiv_pfad.read_text(encoding="utf-8").splitlines(keepends=True)
                # Zeilenende bewahren: STATUS_RE endet auf \s*$ und würde sonst
                # das \n mitfressen (HM-Fund beim 1. Feldlauf 2026-07-10).
                alt = zeilen[zeilennr]
                ende = "\n" if alt.endswith("\n") else ""
                zeilen[zeilennr] = STATUS_RE.sub(rf"\g<1>{status_neu}", alt.rstrip("\n")) + ende
                _stand_mitziehen(zeilen, zeilennr, status_neu, ende, halbsatz)
                _schreibe(aktiv_pfad, "".join(zeilen))
                return 0
        print(f"FEHLER: {hm_soll} nicht im Beutebuch gefunden.", file=sys.stderr)
        return 1

    print(f"FEHLER: unbekanntes Kommando '{cmd}'.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
