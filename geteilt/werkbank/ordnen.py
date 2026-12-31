"""Welle S79 (Kit-BL-587): Ordner in src/ nach Aufgabe, für ein Projekt in JavaScript.

DER ANLASS
    Der Owner am 2026-12-23, während Kaskade 5 im ersten Projekt in JavaScript: „… mir ist aufgefallen dass nicht
    organisiert wird im source Ordner: […] Das sollte spätestens beim nächsten Update passieren.“ Bis dahin legte der
    Schnitt jede Datei direkt in src/ (planer.SCHNITT_JS: „ein Modul src/<name>.js“); nach vier Kaskaden lagen dort
    Regeln, Ansicht, Start, Seite und Stil nebeneinander.

DIE ORDNUNG (Stack js)
    src/index.html               die Seite; jede Seite bleibt oben, der kleine Server zeigt sie unter localhost:8000
    src/main.js                  ihr Start; jedes Modul, das eine Seite selbst lädt, bleibt bei ihr
    src/logik/<name>.js          Module ohne DOM: Regeln, Rechnen, Zustand
    src/oberflaeche/<name>.js    Module am DOM (sie bauen das DOM oder verdrahten Ereignisse) und jedes Modul, das
                                 eines von ihnen lädt
    src/stil/<name>.css          der Stil

    Ob ein Modul am DOM ist, liest ordnen wie das Diagramm (aufbau_sprachen._DOM) im Code ohne Kommentare und
    Zeichenketten. Was schon in einem Ordner unter src/ liegt, bleibt, wo es ist, ebenso jede andere Datei (ein Bild,
    .gitkeep).

DER BEFEHL
    werkbank.py ordnen ordnet ein bestehendes Projekt einmal so, zwischen zwei Kaskaden und mit sauberem Arbeitsbaum:
    Es verschiebt die Dateien, passt die Pfade in import und export … from, in den Seiten (src= und href=), im Stil
    (url() und @import) und in den Tests (ein Pfad wie "src/gitter.js" als ganze Zeichenkette) an und fährt die Tests
    zuerst in einer Wegwerf-Kopie. Erst wenn sie dort grün sind, ändert es das Projekt: git mv, die Texte, das
    Diagramm neu, ein eigener Commit. Sind sie rot, ändert es nichts und sagt, woran es lag. werkbank.py ordnen
    --pruefen zeigt nur, was es täte. Die Brücke (tests/jsbruecke.py und .mjs) gehört dem Kit und bleibt, wie sie ist.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

import aufbau_sprachen
import bausteine
import jsguete
import jsteile
import kitpfade
import wege

LOGIK, OBERFLAECHE, STIL = "logik", "oberflaeche", "stil"
ORDNER = (LOGIK, OBERFLAECHE, STIL)
START = "main.js"
MODULE = (".js", ".mjs")
SEITEN = (".html", ".htm")
COMMIT = "refactor: src in Ordner nach Aufgabe (Kit-BL-587)"
EXIT_OK, EXIT_ROT, EXIT_AUFRUF, EXIT_ABGELEHNT = 0, 1, 2, 3
FREMD = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//|/|#|\?|\{|\$)")  # Adresse, absolut, Anker, Vorlage
_ATTRIBUT = re.compile(r"""(?P<vor>\b(?:src|href)\s*=\s*)(?P<q>["'])(?P<wert>[^"']*)(?P=q)""", re.IGNORECASE)
_CSS_URL = re.compile(r"""(?P<vor>\burl\(\s*)(?P<q>["']?)(?P<wert>[^"')\s]+)(?P=q)(?P<nach>\s*\))""", re.IGNORECASE)
_CSS_IMPORT = re.compile(r"""(?P<vor>@import\s+)(?P<q>["'])(?P<wert>[^"']+)(?P=q)""", re.IGNORECASE)


def _rel(wurzel, pfad):
    return Path(pfad).relative_to(wurzel).as_posix()


def _lesen(pfad):
    """Der Text, die Zeilenenden, wie sie sind (CRLF bleibt CRLF)."""
    with open(pfad, encoding="utf-8", errors="replace", newline="") as f:
        return f.read()


def _maske(text):
    """Der Code ohne Kommentare und Zeichenketten (jsteile); lässt er sich nicht lexen, der Text selbst."""
    try:
        return jsteile._lex(text.replace("\r\n", "\n"))[0]
    except jsteile.TeilFalsch:
        return text


def am_dom(text):
    """Ob ein Modul das DOM anfasst (wie das Diagramm es liest): document, window, addEventListener, textContent …"""
    return bool(aufbau_sprachen._DOM.search(_maske(text)))


def importe(text):
    """Die Pfade der imports eines Moduls als (Anfang, Ende, Pfad): import … from, export … from, import "…" und
    import("…"), nicht in Kommentaren oder Zeichenketten."""
    return [(a, e, w) for a, e, w, *_ in _verweise(text.replace("\r\n", "\n"), ".js")]


def _ziel(von, wert, modul=False):
    """Das Ziel eines Pfads ab der Datei von (beide ab der Wurzel, mit /) und der Rest (?… oder #…); (None, "") für
    eine Adresse, einen absoluten Pfad oder, in einem Modul, ein Paket ohne ./ oder ../ davor."""
    if not wert or FREMD.match(wert) or (modul and not wert.startswith(("./", "../"))):
        return None, ""
    kern, rest = re.match(r"([^?#]*)(.*)", wert).groups()
    if not kern:
        return None, ""
    return os.path.normpath(os.path.join(os.path.dirname(von), kern)).replace(os.sep, "/"), rest


def _relativ(von, ziel, wie):
    """Der Pfad von der Datei von zum Ziel (beide ab der Wurzel), in der Art des alten Werts wie: ./ davor, wenn
    der alte es trug oder es ein Modul verlangt."""
    neu = os.path.relpath(ziel, os.path.dirname(von) or ".").replace(os.sep, "/")
    if wie.startswith("./") and not neu.startswith("../"):
        neu = "./" + neu
    return neu


def einstiege(wurzel):
    """Die Module (ab der Wurzel), die eine Seite direkt in src/ mit <script src> lädt."""
    wurzel = Path(wurzel)
    src = wurzel / kitpfade.produktivcode()
    raus = set()
    for seite in sorted(p for p in src.glob("*") if p.suffix.lower() in SEITEN and p.is_file()):
        leser = aufbau_sprachen._SeitenLeser()
        try:
            leser.feed(_lesen(seite))
        except (OSError, AssertionError):
            continue
        for wert in leser.module:
            ziel, _ = _ziel(_rel(wurzel, seite), wert)
            if ziel:
                raus.add(ziel)
    return raus


def zuege(wurzel):
    """Die Züge [(alt, neu)] ab der Wurzel, die src/ ordnen (siehe oben); leer, wenn der Stack nicht js ist oder
    nichts zu tun bleibt. Liegt am Ziel schon eine Datei, bleibt die Datei stehen."""
    wurzel = Path(wurzel)
    if wege.stack_oder_python(wurzel) != "js":
        return []
    prod = kitpfade.produktivcode().strip("/")
    src = wurzel / prod
    if not src.is_dir():
        return []
    oben = einstiege(wurzel)
    module, stile = {}, []
    for p in sorted(src.glob("*")):
        if not p.is_file():
            continue
        rel = _rel(wurzel, p)
        if p.suffix.lower() in MODULE and p.name != START and rel not in oben:
            module[rel] = _lesen(p)
        elif p.suffix.lower() == ".css":
            stile.append(rel)
    oberflaeche = {rel for rel, text in module.items() if am_dom(text)}
    oberflaeche |= {_rel(wurzel, p) for p in (src / OBERFLAECHE).rglob("*") if p.suffix.lower() in MODULE}
    neu_dazu = True
    while neu_dazu:  # wer ein Modul am DOM lädt, gehört zur Oberfläche
        neu_dazu = False
        for rel, text in module.items():
            if rel in oberflaeche:
                continue
            if any(_ziel(rel, wert, modul=True)[0] in oberflaeche for _, _, wert in importe(text)):
                oberflaeche.add(rel)
                neu_dazu = True
    raus = []
    for rel in sorted(module):
        raus.append((rel, f"{prod}/{OBERFLAECHE if rel in oberflaeche else LOGIK}/{Path(rel).name}"))
    raus += [(rel, f"{prod}/{STIL}/{Path(rel).name}") for rel in stile]
    return [(alt, neu) for alt, neu in raus if not (wurzel / neu).exists()]


def _verweise(text, endung):
    """Die Verweise einer Datei als (Anfang, Ende, Wert, Modul, Kontext-Anfang, Kontext-Ende): in einem Modul die
    Pfade der imports (Kontext ab from oder import bis zum schließenden Anführungszeichen), in einer Seite src= und
    href= (das ganze Attribut), in einem Stil url() und @import."""
    if endung in MODULE:
        maske = _maske(text)
        raus = []
        for m in jsguete._IMPORT.finditer(text):
            if m.start() < len(maske) and maske[m.start()] == " ":
                continue
            gruppe = "pfad" if m.group("pfad") is not None else "pfad2"
            kontext = text.rfind("from", m.start(), m.start(gruppe)) if gruppe == "pfad" else m.start()
            raus.append((m.start(gruppe), m.end(gruppe), m.group(gruppe), True, kontext, m.end(gruppe) + 1))
        return raus
    muster = (_ATTRIBUT,) if endung in SEITEN else (_CSS_URL, _CSS_IMPORT)
    return [(m.start("wert"), m.end("wert"), m.group("wert"), False, m.start(), m.end())
            for mu in muster for m in mu.finditer(text)]


def _umschreiben(wurzel, zug):
    """({Pfad nach dem Ordnen: neuer Text} der Module, Seiten und Stile unter src/, deren Verweise sich ändern;
    {alter Schnipsel: neuer} je Verweis mit seinem Kontext, etwa from "./spiel.js" oder href="style.css", nur wo
    derselbe alte Schnipsel überall zum selben neuen wird)."""
    wurzel = Path(wurzel)
    wohin = dict(zug)
    src = wurzel / kitpfade.produktivcode()
    raus, schnipsel = {}, {}
    for p in sorted(q for q in src.rglob("*") if q.is_file()):
        endung = p.suffix.lower()
        if endung not in MODULE + SEITEN + (".css",):
            continue
        alt = _rel(wurzel, p)
        neu_ort = wohin.get(alt, alt)
        roh = _lesen(p)
        text = roh.replace("\r\n", "\n")
        neu_text = text
        for anfang, ende, wert, modul, k_anfang, k_ende in sorted(_verweise(text, endung), reverse=True):
            ziel, rest = _ziel(alt, wert, modul)
            ersatz = wert
            if ziel is not None and (wohin.get(ziel, ziel) != ziel or neu_ort != alt):
                ersatz = _relativ(neu_ort, wohin.get(ziel, ziel), "./" if modul else wert) + rest
            kontext = text[k_anfang:k_ende]
            schnipsel.setdefault(kontext, set()).add(kontext[:anfang - k_anfang] + ersatz + kontext[ende - k_anfang:])
            if ersatz != wert:
                neu_text = neu_text[:anfang] + ersatz + neu_text[ende:]
        if neu_text != text:
            raus[neu_ort] = neu_text.replace("\n", "\r\n") if "\r\n" in roh else neu_text
    eindeutig = {a: next(iter(n)) for a, n in schnipsel.items() if len(n) == 1 and a not in n}
    return raus, eindeutig


def _in_tests(text, zug, schnipsel):
    """Ein Test nach dem Ordnen: jeder alte Pfad als ganze Zeichenkette ("src/gitter.js"), als Pfad in Teilen
    ("src" / "gitter.js" und "src", "gitter.js") und jeder eindeutige Schnipsel (from "./spiel.js", href="style.css",
    auch mit \\" in einer Zeichenkette)."""
    for alt, neu in zug:
        text = re.sub(rf"""(["']){re.escape(alt)}\1""", lambda m, neu=neu: f"{m.group(1)}{neu}{m.group(1)}", text)
        oben, name = alt.rsplit("/", 1)
        ordner = neu.rsplit("/", 2)[1]
        for trenner in ("/", ","):
            muster = (rf"""(?P<q>["']){re.escape(oben)}(?P=q)(?P<t>\s*{re.escape(trenner)}\s*)"""
                      rf"""(?P<q2>["']){re.escape(name)}(?P=q2)""")

            def teile(m, ordner=ordner, oben=oben, name=name):
                q, t, q2 = m.group("q"), m.group("t"), m.group("q2")
                return f"{q}{oben}{q}{t}{q}{ordner}{q}{t}{q2}{name}{q2}"
            text = re.sub(muster, teile, text)
    for alt, neu in sorted(schnipsel.items(), key=lambda e: -len(e[0])):
        text = text.replace(alt, neu)
        if '"' in alt:
            text = text.replace(alt.replace('"', '\\"'), neu.replace('"', '\\"'))
    return text


def offener_auftrag(wurzel):
    """Welle S81 (Kit-BL-589): der Auftrag der höchsten Kaskade, relativ zur Wurzel, wenn ihr Plan noch nicht liegt;
    sonst leer. Er nennt Pfade unter src/, und der Plan liest sie gleich."""
    import stand  # spät: stand zieht viel nach sich
    plan = stand.plan_zum_auftrag(wurzel)
    if not plan or (Path(wurzel) / plan).exists():
        return ""
    auftrag = plan[:-len(".md")] + "/auftrag.md"
    return auftrag if (Path(wurzel) / auftrag).is_file() else ""


def im_auftrag(text, zug):
    """Welle S81 (Kit-BL-589): jeder Pfad eines Zugs im Text eines Auftrags, als ganzer Pfad (src/gitter.js, nicht
    src/gitter.json und nicht ein Pfad, der schon in einem Ordner liegt)."""
    for alt, neu in zug:
        text = re.sub(rf"(?<![\w/.-]){re.escape(alt)}(?![\w.-]*\w)", neu, text)
    return text


def texte(wurzel, zug):
    """Die neuen Texte {Pfad nach dem Ordnen: Text} der Dateien, deren Verweise sich ändern: Module, Seiten und Stile
    unter src/, die Tests (_in_tests) und seit Welle S81 der Auftrag einer Kaskade ohne Plan (im_auftrag); die Brücke
    nicht, sie gehört dem Kit."""
    wurzel = Path(wurzel)
    raus, schnipsel = _umschreiben(wurzel, zug)
    tests = wurzel / kitpfade.testordner()
    for p in sorted(tests.rglob("*.py")) if tests.is_dir() else []:
        if p.name in jsteile.BRUECKE + jsteile.BLICK:
            continue
        text = _lesen(p)
        neu_text = _in_tests(text, zug, schnipsel)
        if neu_text != text:
            raus[_rel(wurzel, p)] = neu_text
    auftrag = offener_auftrag(wurzel)
    if auftrag:
        text = _lesen(wurzel / auftrag)
        neu_text = im_auftrag(text, zug)
        if neu_text != text:
            raus[auftrag] = neu_text
    return raus


def anwenden(ort, zug, neue_texte, mit_git):
    """Setzt die Züge und die Texte unter ort um: mit_git per git mv (im Projekt), sonst als Umbenennung (in der
    Kopie)."""
    ort = Path(ort)
    for alt, neu in zug:
        (ort / neu).parent.mkdir(parents=True, exist_ok=True)
        if mit_git:
            bausteine.git(ort, "mv", alt, neu)
        else:
            (ort / alt).rename(ort / neu)
    for pfad, text in neue_texte.items():
        with open(ort / pfad, "w", encoding="utf-8", newline="") as f:
            f.write(text)


def zwischen(wurzel):
    """"" zwischen zwei Kaskaden, sonst der Grund, warum ordnen jetzt wartet: Die höchste Kaskade ist nicht
    abgeschlossen (ein Auftrag ohne Doc, die Kosten nicht gebucht oder die Handabnahme offen) oder ein Frank-Fix liegt
    an. Ein Plan steht auf den Pfaden, die er beim Planen sah."""
    import frankfix  # spät: zieht fakten und sweep nach sich
    import handabnahme
    import stand
    wurzel = Path(wurzel)
    if (wurzel / frankfix.pfad()).is_file():
        return f"ein Frank-Fix liegt an ({frankfix.pfad()}); erst er, dann ordnen"
    plan = stand.plan_zum_auftrag(wurzel)
    if not plan:
        return ""
    import abschluss
    try:
        n = abschluss.kaskade(plan)
    except abschluss.AbschlussFalsch:
        return ""
    doc = Path(wurzel) / Path(plan).parent / f"kaskade-{n}-abschluss.md"
    if not doc.is_file() and offener_auftrag(wurzel):
        # Welle S81 (Kit-BL-589): Der Auftrag der nächsten Kaskade liegt, ihr Plan noch nicht. Dann zählt die vorige.
        # Im Feld schrieb der Berater den Auftrag gleich nach der Handabnahme, und ordnen wartete bis nach der Kaskade
        if n <= 1:
            return ""
        n -= 1
        doc = Path(wurzel) / Path(plan).parent / f"kaskade-{n}-abschluss.md"
        if not doc.is_file():
            return f"Kaskade {n} hat kein Abschluss-Doc; ordnen kommt nach ihr"
    if not doc.is_file():
        return f"Kaskade {n} läuft noch (ihr Auftrag liegt, das Abschluss-Doc fehlt); ordnen kommt nach ihr"
    if not stand.kosten_gebucht(wurzel, n):
        return f"die Kosten von Kaskade {n} sind nicht gebucht; erst buchen, dann ordnen"
    hand = handabnahme.lage(wurzel, n)
    if hand and hand["noetig"]:
        return f"die Handabnahme nach Kaskade {n} ist offen; erst sie, dann ordnen"
    return ""


def _suite(ort):
    """pytest -q tests in ort, wie die Suite des T.E.A.M.: (Code, Ausgabe)."""
    befehl = [sys.executable, "-m", "pytest", "-q", kitpfade.testordner()]
    code, ausgabe, _ = bausteine.pruefe(ort, befehl, bausteine.FRIST_SMOKE_S, rein=False)
    return code, ausgabe


def _schluss(ausgabe, zeilen=12):
    return "\n".join(ausgabe.rstrip().split("\n")[-zeilen:])


def main(werte=None, wurzel=None):
    """Das Verb werkbank.py ordnen [--pruefen] (siehe oben). Exit 0: geordnet oder nichts zu tun; 1: die Tests wären
    rot, nichts geändert; 2: Aufruf falsch; 3: jetzt nicht (Arbeitsbaum, Kaskade, Frank-Fix)."""
    wurzel = Path(wurzel or Path.cwd())
    werte = list(werte or [])
    pruefen = "--pruefen" in werte
    if [w for w in werte if w != "--pruefen"]:
        print("werkbank: ordnen: Aufruf: werkbank.py ordnen [--pruefen]", file=sys.stderr)
        return EXIT_AUFRUF
    if wege.stack_oder_python(wurzel) != "js":
        print("ordnen: nichts zu tun, die Ordner in src/ gelten für ein Projekt in JavaScript (Kit-BL-587).")
        return EXIT_OK
    zug = zuege(wurzel)
    if not zug:
        print("ordnen: src/ ist geordnet, nichts zu tun (Kit-BL-587).")
        return EXIT_OK
    print("ordnen: so kommt src/ in Ordner nach Aufgabe (Kit-BL-587):")
    for alt, neu in zug:
        print(f"  {alt} -> {neu}")
    neue_texte = texte(wurzel, zug)
    if neue_texte:
        print("  Pfade angepasst in: " + ", ".join(sorted(neue_texte)))
    if pruefen:
        print("ordnen --pruefen: nichts geändert.")
        return EXIT_OK
    grund = zwischen(wurzel)
    if grund:
        print(f"ordnen: jetzt nicht, {grund} (Kit-BL-587).", file=sys.stderr)
        return EXIT_ABGELEHNT
    if bausteine.git(wurzel, "status", "--porcelain"):
        print("ordnen: jetzt nicht, der Arbeitsbaum ist nicht sauber; erst committen, dann ordnen (Kit-BL-587).",
              file=sys.stderr)
        return EXIT_ABGELEHNT
    with bausteine.kopie(wurzel) as ort:
        anwenden(ort, zug, neue_texte, mit_git=False)
        code, ausgabe = _suite(ort)
    if code != 0:
        print(f"ordnen: In einer Kopie geordnet, sind die Tests rot (Exit {code}); im Projekt bleibt alles, wie es "
              f"ist (Kit-BL-587). Das Ende der Ausgabe:\n{_schluss(ausgabe)}", file=sys.stderr)
        return EXIT_ROT
    print(f"ordnen: In einer Kopie geordnet, sind die Tests grün: {_schluss(ausgabe, 1)}")
    anwenden(wurzel, zug, neue_texte, mit_git=True)
    code, ausgabe, _ = bausteine.smoke_test(wurzel, "js")
    if code != 0:  # die Kopie war grün; hier zurück auf den Stand vorher, der Baum war sauber
        subprocess.run(["git", "-C", str(wurzel), "reset", "-q", "--hard", "HEAD"], check=False)
        for _, neu in zug:
            ordner = (wurzel / neu).parent
            if ordner.is_dir() and not any(ordner.iterdir()):
                ordner.rmdir()
        print(f"ordnen: Im Projekt sind die Tests danach rot (Exit {code}); zurück auf den Stand vorher (Kit-BL-587). "
              f"Das Ende der Ausgabe:\n{_schluss(ausgabe)}", file=sys.stderr)
        return EXIT_ROT
    import diagramm  # spät: zieht handabnahme nach sich
    import handabnahme
    pfade = [kitpfade.produktivcode(), kitpfade.testordner()]
    pfade += [p for p in neue_texte if p.split("/")[0] not in pfade]  # Welle S81 (Kit-BL-589): der Auftrag
    try:  # das Diagramm mit den neuen Pfaden, ohne Grün: Die nächste Handabnahme zeigt dann nur, was dazukam
        zu = handabnahme.geschlossene(wurzel)
        diagramm.schreiben(wurzel, max(zu) if zu else None, zusatz="(src/ in Ordnern, Kit-BL-587)", gruen=False)
        if (wurzel / diagramm.pfad()).is_file():
            pfade.append(diagramm.pfad())
    except Exception as fehler:  # noqa: BLE001 — das Diagramm ist Beiwerk, die Ordnung gilt
        print(f"ordnen: das Diagramm ließ sich nicht neu schreiben ({fehler}); die nächste Handabnahme schreibt es.",
              file=sys.stderr)
    bausteine.git(wurzel, "add", "-A", "--", *pfade)
    bausteine.git(wurzel, "commit", "-q", "-m", COMMIT)
    print(f"ordnen: geordnet und committet ({bausteine.git(wurzel, 'log', '-1', '--format=%h %s').strip()}). Neue "
          "Dateien legt der Plan gleich in den passenden Ordner.")
    return EXIT_OK
