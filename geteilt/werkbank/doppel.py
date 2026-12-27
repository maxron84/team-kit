"""Der Beweis eines Doppels und die Prüfung eines Auftrags (Skizze H, Welle S24, BL-442): ohne Modell.

DER BEWEIS
    Liegt der Reproducer eines Funds nicht unter dem Testordner, hält Franks Auftrag seine Fassung
    (frank.quelle_pfad, K29), und Frank legt einen Auftrag nur mit rotem Test an. beweis lässt die Fassung am Stand des
    Auftrags laufen (sie muss rot sein), dann an jedem Commit unter dem Produktivcode seither und zuletzt an HEAD, je in
    einer Kopie des Stands aus git archive; das Projekt bleibt unberührt. Der erste grüne Commit ist der Fix; aus seinem
    Trailer Werkbank-Plan (…/hm-<n>.md) oder dem Betreff „(HM-<n>)“ kommt der Fund, zu dem er gehört.

DIE PRÜFUNG EINES AUFTRAGS
    auftrag_funde nennt je Fund, den ein Auftrag mit HM-<n> nennt, seinen Zustand: erledigt (erledigt oder überholt laut
    Beutebuch), behoben (beweis), offen oder fehlt (nicht im Beutebuch). Gilt ein Auftrag einem Fund, der behoben ist,
    ohne dass das Beutebuch es sagt, und keinem offenen, trägt er nichts, was noch zu bauen wäre (auftrag_meldung): plan
    hält dann vor dem Modell an, und stand nennt es dem Berater. Nennt ein Auftrag nur Funde, deren Status schon
    endgültig ist, nennt er sie als Lage, und er geht durch.

WAS IM FELD PASSIERT IST (2026-12-12 und 2026-12-13)
    Harry fand einen Fehler, Marv zweimal denselben mit anderen Eingaben; Franks Fix zum ersten behob alle drei. Die
    beiden anderen gingen an den Menschen. Im Abschluss empfahl der Berater neue Tests, und der Mensch schrieb mit ihm
    den Auftrag einer Kaskade für zwei behobene Fehler. Der Owner: „Wie soll ich denn jemals auf solche Aufträge kommen
    von selbst? Wir müssen über eine "proper guidance" sprechen, damit der consultant solche Fehler selbst erkennt und
    garnicht erst aufkommen lässt.“ und „Du als Frontier LLM kannst das leicht sehen, ich als Mensch nicht.“ Was das
    Kit beweisen kann, beweist es jetzt selbst: Axel (K29), stand, plan und der Befehl doppel. Der neu geschnittene
    Auftrag im Feld nennt die beiden Funde danach als überholt in seiner Lage; ein erster Entwurf hielt jeden Auftrag
    ohne offenen Fund an und hätte auch ihn gestoppt. Darum zählt erst ein behobener Fund, dessen Status noch offen ist.

DER REGRESSIONSTEST (Welle S42, Kit-BL-486)
    Mit --setzen kommt Franks Fassung als Regressionstest unter den Testordner, im selben Commit wie das Beutebuch,
    wenn der ganze Testlauf mit ihr in einer Wegwerf-Kopie grün ist und sie nichts im Projektordner anlegt. Im Feld
    (Kaskade 7) verlangte der Auftrag einen Test des Ablaufs; die Werkbank schrieb nur Tests der Funktionen, weil die
    Stufe den Startblock nicht änderte (Welle S12a), und der Abschluss legte die Lücke dem Menschen als Frage vor.
    Franks Fassung prüfte genau diesen Ablauf, lag aber nur im Plan-Ordner.

DIE BRÜCKE VON HEUTE (Welle S77b, Kit-BL-578)
    In einem Projekt in JavaScript ruft der Test den Code über die Brücke zu Node (tests/jsbruecke.py und .mjs); sie
    gehört dem Kit, nicht dem Code, und jedes Update legt sie neu ab. beweis nimmt sie darum an jedem Stand aus dem
    Arbeitsbaum. Nach Kaskade 2 in `Feld M` war HM-3 an den Menschen eskaliert: Franks Test übergab NaN, das die alte
    Brücke nicht trug (Welle S77a), und war an jedem Stand rot, auch nach dem Fix zu HM-2, der den Fehler behob. Mit
    der Brücke von heute ist er beim Auftrag rot und seit dem Fix zu HM-2 grün. --setzen nimmt den Fund auch aus dem
    Frank-Fix (<Plan-Ordner>/frankfix.md), im selben Commit.

Aufruf: python3 team/werkbank/werkbank.py doppel HM-<n> [--setzen]
    Druckt den Beweis; mit --setzen setzt es den Status auf „überholt (Doppel von HM-<m>, Fix <commit>)“, nimmt
    Franks Fassung als Regressionstest dazu (oben) und committet. Exit 0 bewiesen, 1 kein Beweis oder Setzen
    gescheitert, 2 Aufruf falsch.
"""
import io
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

import bausteine
import frank
import jsteile
import kitpfade
import phpteile
import dartteile
import selbstpruefung

ENDGUELTIG = ("erledigt", "überholt", "ueberholt")  # ueberholt: ohne Umlaut geschrieben (Kit-BL-484)
HOECHSTENS = 12  # Commits unter dem Produktivcode seit dem Auftrag, an denen beweis die Fassung laufen lässt
# Kit-BL-486: so lange darf der ganze Testlauf mit Franks Fassung dauern; den Befehl ruft der Berater, und Cline
# 4.1.28 lässt einen Befehl 30 s laufen
FRIST_REGRESSION_S = 15
_PLAN = re.compile(r"^Werkbank-Plan: \S*?hm-(\d+)\.md\b", re.M)
_BETREFF = re.compile(r"\((HM-\d+)\)")
_GEMERKT = {}


class DoppelFalsch(Exception):
    """Der Status ließ sich nicht setzen (Werkzeug des Beutebuchs oder Commit gescheitert)."""


def _git(wurzel, *args):
    return subprocess.run(["git", "-C", str(wurzel), *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


def bruecke_heute(wurzel):
    """Welle S77b (Kit-BL-578): die Brücke zu Node, wie sie im Arbeitsbaum unter dem Testordner liegt, je
    {Pfad: Bytes}; ohne Brücke leer."""
    ordner = kitpfade.testordner()
    return {f"{ordner}/{name}": (Path(wurzel) / ordner / name).read_bytes()
            # Welle S84a (Kit-BL-582): auch die Brücke zu PHP; Welle S92 (Kit-BL-396): auch die zu Flutter
            for name in (*jsteile.BRUECKE, *phpteile.BRUECKE, *dartteile.BRUECKE)
            if (Path(wurzel) / ordner / name).is_file()}


def _gruen(wurzel, commit, test, ziel):
    """Läuft test (Bytes) als ziel am Stand commit grün? In einer Kopie aus git archive, mit der Brücke von heute
    (bruecke_heute, Welle S77b); None, wenn der Stand sich nicht holen lässt."""
    archiv = subprocess.run(["git", "-C", str(wurzel), "archive", "--format=tar", commit], capture_output=True)
    if archiv.returncode != 0:
        return None
    ort = Path(tempfile.mkdtemp(prefix="werkbank-doppel-"))
    try:
        with tarfile.open(fileobj=io.BytesIO(archiv.stdout)) as tar:
            if hasattr(tarfile, "data_filter"):
                tar.extractall(ort, filter="data")
            else:  # Python ohne Filter (vor 3.11.4): das Archiv kommt aus dem eigenen Repo
                tar.extractall(ort)
        for name, inhalt in bruecke_heute(wurzel).items():
            (ort / name).parent.mkdir(parents=True, exist_ok=True)
            (ort / name).write_bytes(inhalt)
        pfad = ort / ziel
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_bytes(test)
        return bausteine.abnahme(ort, [ziel])["code"] == 0
    finally:
        shutil.rmtree(ort, ignore_errors=True)


def _kurz(wurzel, commit):
    return _git(wurzel, "rev-parse", "--short", commit).stdout.strip()


def fund_des_commits(wurzel, commit):
    """Der Fund, zu dem ein Fix gehört: aus dem Trailer Werkbank-Plan (…/hm-<n>.md), sonst aus „(HM-<n>)“ im Betreff;
    sonst None."""
    text = _git(wurzel, "show", "-s", "--format=%B", commit).stdout
    m = _PLAN.search(text)
    if m:
        return f"HM-{m.group(1)}"
    m = _BETREFF.search(text.split("\n", 1)[0])
    return m.group(1).upper() if m else None


def beweis(wurzel, hm):
    """Der Beweis, dass der Fehler des Funds hm behoben ist (siehe oben): dict mit auftrag, fix, betreff und von (der
    Fund des Fixes, HM-<m>, oder None). Sonst None: ohne Franks Fassung, mit einem Reproducer unter dem Testordner,
    ohne Auftrag in Git, wenn die Fassung beim Auftrag nicht rot ist, kein Commit seither sie grün macht oder sie an
    HEAD wieder rot ist. Je Stand von HEAD einmal gerechnet."""
    wurzel = Path(wurzel)
    kopf = _git(wurzel, "rev-parse", "HEAD").stdout.strip()
    schluessel = (str(wurzel.resolve()), hm, kopf)
    if schluessel not in _GEMERKT:
        _GEMERKT[schluessel] = _beweis(wurzel, hm)
    return _GEMERKT[schluessel]


def _beweis(wurzel, hm):
    try:
        f = frank.fund((wurzel / frank.BEUTEBUCH).read_text(encoding="utf-8"), hm)
    except (OSError, UnicodeDecodeError, frank.FrankFalsch):
        return None
    reproducer = f["reproducer"]
    if not reproducer or (wurzel / reproducer).exists():
        return None
    quelle = frank.quelle_pfad(hm, reproducer)
    if not (wurzel / quelle).is_file():
        return None
    test = (wurzel / quelle).read_bytes()
    auftrag = _git(wurzel, "log", "-1", "--format=%H", "--diff-filter=A", "--", quelle).stdout.strip()
    if not auftrag:
        return None
    kandidaten = _git(wurzel, "log", "--reverse", "--format=%H", f"{auftrag}..HEAD", "--",
                      kitpfade.produktivcode()).stdout.split()[:HOECHSTENS]
    if not kandidaten or _gruen(wurzel, auftrag, test, reproducer) is not False:
        return None
    for commit in kandidaten:
        if _gruen(wurzel, commit, test, reproducer):
            if not _gruen(wurzel, "HEAD", test, reproducer):
                return None
            von = fund_des_commits(wurzel, commit)
            return {"auftrag": _kurz(wurzel, auftrag), "fix": _kurz(wurzel, commit), "von": von if von != hm else None,
                    "betreff": _git(wurzel, "show", "-s", "--format=%s", commit).stdout.strip()}
    return None


def beschreibung(b):
    """Der Beweis in einem Halbsatz."""
    return (f"behoben: Franks Test ist rot beim Auftrag ({b['auftrag']}) und grün seit {b['fix']}"
            + (f", dem Fix zu {b['von']}" if b["von"] else f" ({b['betreff'][:70]})"))


def status_text(b):
    """Der Status, den --setzen schreibt."""
    return (f"überholt (Doppel von {b['von']}, Fix {b['fix']})" if b["von"]
            else f"überholt (behoben durch {b['fix']})")


def frage(hm, b):
    """Kit-BL-483 und BL-485 (Welle S42): was der Berater mit einem bewiesen behobenen Fund tut, in zwei Sätzen. Im
    Feld (Kaskade 7) behob eine Kaskade einen eskalierten Fund; der Berater las ihn gegen die Entscheide, schrieb ins
    Doc, er widerspreche dem Entscheid, der ihn beheben ließ, und gab dem Menschen den Befehl zum Abtippen."""
    return (f"Frag den Menschen, als A empfohlen: {hm} auf „{status_text(b)}“ setzen; auf sein Ja fährst du "
            f"werkbank.py doppel {hm} --setzen selbst, er tippt nichts. Der Fund ist behoben: Gegen die Entscheide "
            "liest du ihn nicht (Kit-BL-483).")


def akte_text(b):
    """Die Akte, die Axel ohne Modell ablegt, wenn beweis den Fund eines Fixes nennt (K29, BL-442); in der Form, die
    axel.lies_akte liest."""
    return (f"### Ursache\nDoppel {b['von']}: Franks Test ist rot beim Auftrag ({b['auftrag']}) und grün seit "
            f"{b['fix']}, ohne Änderung; der Fix zu {b['von']} hat den Fehler behoben. Bewiesen vom Kit, ohne Modell "
            f"(Kit-BL-442).\n### Warum Franks Versuche scheiterten\nDer Test war ohne Änderung grün, weil der Fix zu "
            f"{b['von']} den Fehler schon behoben hatte.\n### Fix-Plan\n1. Nichts zu ändern: Der Fix zu {b['von']} "
            f"({b['fix']}) hält die Erwartung.\n")


def regressionstest(wurzel, hm):
    """Franks Fassung des Reproducers zu hm als Regressionstest (oben, Kit-BL-486): (Pfad unter dem Testordner, Text),
    wenn der ganze Testlauf mit ihr in einer Wegwerf-Kopie grün ist und sie nichts im Projektordner anlegt; sonst
    (None, Grund)."""
    wurzel = Path(wurzel)
    try:
        f = frank.fund((wurzel / frank.BEUTEBUCH).read_text(encoding="utf-8"), hm)
        reproducer = f["reproducer"]
        text = (wurzel / frank.quelle_pfad(hm, reproducer)).read_text(encoding="utf-8") if reproducer else ""
    except (OSError, UnicodeDecodeError, frank.FrankFalsch):
        return None, "Franks Fassung lässt sich nicht lesen"
    if not text or (wurzel / reproducer).exists():
        return None, "es gibt keine Fassung, oder ein Test liegt schon an seiner Stelle unter dem Testordner"
    gruen, neu = selbstpruefung.angelegt(wurzel, [], [kitpfade.testordner()], {reproducer: text},
                                         frist_s=FRIST_REGRESSION_S)
    if neu:
        return None, f"er legt im Projektordner an: {', '.join(sorted(neu)[:3])}"
    if not gruen:
        return None, f"der ganze Testlauf ist mit ihm nicht grün oder dauert länger als {FRIST_REGRESSION_S} s"
    return reproducer, text


def setzen(wurzel, hm, b):
    """Setzt den Status des Funds hm auf status_text(b) und committet; liefert den Status (wie vor Welle S42)."""
    return setzen_mit_test(wurzel, hm, b)[0]


def setzen_mit_test(wurzel, hm, b):
    """Setzt den Status des Funds hm auf status_text(b) (Werkzeug des Beutebuchs), nimmt Franks Fassung als
    Regressionstest dazu, wenn regressionstest sie gibt (Kit-BL-486), nimmt den Fund aus dem Frank-Fix (Welle S77b)
    und committet alles. Liefert (Status, Pfad des Regressionstests oder None, Grund, aus dem keiner dazukam, oder
    leer). Wirft DoppelFalsch."""
    import frankfix  # spät: frankfix nutzt dieses Modul
    wurzel, status = Path(wurzel), status_text(b)
    pfad, text = regressionstest(wurzel, hm)
    r = subprocess.run([sys.executable, str(frank.WERKZEUG), "--pfad", str(wurzel / frank.BEUTEBUCH), "set", hm,
                        status, "--stand", "Doppel, bewiesen vom Kit (werkbank.py doppel, Kit-BL-442)"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise DoppelFalsch(f"{hm}: Status nicht gesetzt: {(r.stderr or r.stdout).strip()[-300:]}")
    if pfad:
        ziel = wurzel / pfad
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(text, encoding="utf-8", newline="\n")
    fix_datei = frankfix.pfad()
    fix_vorher = (wurzel / fix_datei).read_bytes() if (wurzel / fix_datei).is_file() else None
    # Welle S77b (Kit-BL-578): nur eine committete Datei; eine neue gehört noch dem Berater
    aus_fix = (frankfix.ohne_fund(wurzel, hm) if fix_vorher is not None
               and bausteine.git(wurzel, "ls-files", "--", fix_datei).strip() else None)
    try:
        bausteine.committe(wurzel, [frank.BEUTEBUCH] + ([pfad] if pfad else []) + ([aus_fix] if aus_fix else []),
                           f"docs(beute): {hm} überholt, {status[10:-1]}"
                           + (f"\n\nFranks Test {pfad} ist jetzt Regressionstest (Kit-BL-486)." if pfad else "")
                           + (f"\n\n{hm} ist aus {aus_fix} genommen (Kit-BL-578)." if aus_fix else ""))
    except bausteine.BausteinFehler as e:
        if pfad:  # der Baum bleibt, wie er war: nur das Beutebuch trägt den neuen Status
            (wurzel / pfad).unlink(missing_ok=True)
        if aus_fix and fix_vorher is not None:
            (wurzel / fix_datei).write_bytes(fix_vorher)
        raise DoppelFalsch(f"{hm}: Status gesetzt, Commit gescheitert: {str(e)[-300:]}") from None
    return status, pfad, ("" if pfad else text)


def auftrag_funde(wurzel, auftrag):
    """Je Fund, den der Auftrag nennt (HM-<n>, in der Folge des Texts): (HM-<n>, zustand, text); zustand erledigt,
    behoben, offen oder fehlt (siehe oben). Ohne Auftrag oder Beutebuch leer."""
    wurzel = Path(wurzel)
    try:
        text = (wurzel / auftrag).read_text(encoding="utf-8", errors="replace")
        buch = (wurzel / frank.BEUTEBUCH).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    ergebnis = []
    for hm in dict.fromkeys(m.upper() for m in re.findall(r"\bHM-\d+\b", text, re.I)):
        try:
            status = (frank.fund(buch, hm)["status"] or "").strip()
        except frank.FrankFalsch:
            ergebnis.append((hm, "fehlt", "nicht im Beutebuch"))
            continue
        if status.startswith(ENDGUELTIG):
            ergebnis.append((hm, "erledigt", status))
            continue
        b = beweis(wurzel, hm)
        ergebnis.append((hm, "behoben", beschreibung(b)) if b else (hm, "offen", status))
    return ergebnis


def auftrag_meldung(wurzel, auftrag):
    """Ein Satz, wenn der Auftrag einem Fund gilt, der behoben ist, ohne dass das Beutebuch es sagt, und keinem
    offenen; sonst leer. Funde mit endgültigem Status allein nennt ein Auftrag als Lage (siehe oben)."""
    funde = auftrag_funde(wurzel, auftrag)
    zustaende = {zustand for _, zustand, _ in funde}
    if "behoben" not in zustaende or zustaende & {"offen", "fehlt"}:
        return ""
    return ("Der Auftrag gilt Funden, die schon behoben sind, und keinem offenen: "
            + "; ".join(f"{hm} {text}" for hm, _, text in funde)
            + ". Er trägt nichts, was noch zu bauen wäre: Setze jeden behobenen Fund mit werkbank.py doppel HM-<n> "
              "--setzen auf überholt und schneide den Auftrag neu, auf das, was noch fehlt (Kit-BL-442).")
