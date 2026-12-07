"""Durchsicht (K29, BL-36): sucht in den versionierten Dateien im bereich() alte Namen, Funktionen ohne Aufruf und
Tests mit einer der MARKEN; ob eine Funktion, die nur Tests nennen, toter Code ist, beurteilt das lokale Modell.
umbenennen ersetzt die alten Namen und prüft das Ergebnis. Pläne, CHANGELOG und Ergebnisse bleiben, wie sie sind:
Sie sind Geschichte.

Im Kit (Skizze H, Welle S5d) ist der Bereich der Code des Projekts aus der Konfiguration: Produktivcode, Tests und
weiterer Code (TEAM_PRODUKTIVCODE, TEAM_TEST_ORDNER, TEAM_WEITERER_CODE); in `Feld H` stand er fest als src/,
tests/, messstand/ und pruefstand/. AUSSER bleibt: In `Feld H` liegen dort Ergebnisse und eingefrorene Aufgaben."""
import ast
import os
import re
from datetime import datetime
from pathlib import Path

import bauauftrag
import bausteine
import frank
import kitpfade
import lmsteuerung
import protokoll
import sweep

ALT_NEU = (("MODELL_" + "32K", "MODELL_TURBO"), ("MODELL_" + "64K", "MODELL_GROSS"),
           ("GRENZE_" + "32K_TOKEN", "GRENZE_TURBO_TOKEN"), ("GRENZE_" + "64K_TOKEN", "GRENZE_GROSS_TOKEN"))
AUSSER = ("pruefstand/ergebnisse/", "pruefstand/bau/aufgaben/")
MARKEN = ("alt oder neu", "vorher wie nachher")


class DurchsichtFalsch(Exception):
    """Exit 3: Baum nicht sauber oder ein Fund offen (umbenennen)."""


def bereich():
    """Die Ordner und Dateien der Durchsicht: Produktivcode, Test-Ordner und jeder Eintrag aus TEAM_WEITERER_CODE."""
    return [kitpfade.produktivcode(), kitpfade.testordner(), *kitpfade.weiterer_code()]


def im_bereich(pfad, eintraege):
    """Liegt der versionierte Pfad unter einem Ordner aus eintraege oder ist er eine Datei daraus?"""
    return any(kitpfade.unter(pfad, e) or pfad.casefold() == e.casefold() for e in eintraege)


def ist_test(pfad):
    return kitpfade.unter(pfad, kitpfade.testordner())


def dateien(wurzel):
    """Die versionierten Dateien im bereich() ohne AUSSER als Liste (Pfad, Text), in der Folge von git ls-files; was
    nicht als UTF-8 lesbar ist, fehlt. Die alten Namen stehen in ALT_NEU zusammengesetzt, damit weder die Suche noch
    umbenennen diese Liste trifft."""
    ergebnis, eintraege = [], bereich()
    for pfad in bausteine.git(wurzel, "ls-files", "-z").split("\0"):
        if not pfad or not im_bereich(pfad, eintraege) or pfad.startswith(AUSSER):
            continue
        try:
            ergebnis.append((pfad, (Path(wurzel) / pfad).read_bytes().decode("utf-8")))
        except (OSError, UnicodeDecodeError):
            continue
    return ergebnis


def wort(name):
    """Das Muster für name als ganzes Wort: kein Buchstabe, keine Ziffer und kein Unterstrich davor oder danach."""
    return re.compile(r"(?<!\w)" + re.escape(name) + r"(?!\w)")


def alte_namen(texte):
    """Je Zeile und alter Name aus ALT_NEU, der dort als ganzes Wort steht, (Pfad, Zeile ab 1, alter Name), in der
    Folge von texte (Liste (Pfad, Text) wie aus dateien)."""
    treffer = []
    for pfad, text in texte:
        for nr, zeile in enumerate(text.splitlines(), 1):
            treffer += [(pfad, nr, alt) for alt, _ in ALT_NEU if wort(alt).search(zeile)]
    return treffer


def ohne_aufruf(texte):
    """Die Funktionen oberster Ebene in den .py-Dateien des Produktivcodes, deren Name außer in ihrer def kein Code
    nennt (jede .py-Datei außerhalb des Test-Ordners), ohne Namen mit zwei Unterstrichen vorn: je (Pfad, Name, Liste
    der Testdateien, die den Namen nennen). Eine Datei, die kein Python ist, fehlt."""
    code = [(p, t) for p, t in texte if p.endswith(".py") and not ist_test(p)]
    tests = [(p, t) for p, t in texte if p.endswith(".py") and ist_test(p)]
    ergebnis = []
    for pfad, text in code:
        if not kitpfade.unter(pfad, kitpfade.produktivcode()):
            continue
        try:
            baum = ast.parse(text)
        except SyntaxError:
            continue
        for knoten in baum.body:
            if isinstance(knoten, (ast.FunctionDef, ast.AsyncFunctionDef)) and not knoten.name.startswith("__"):
                muster = wort(knoten.name)
                if sum(len(muster.findall(t)) for _, t in code) <= 1:
                    ergebnis.append((pfad, knoten.name, [p for p, t in tests if muster.search(t)]))
    return ergebnis


def marken(texte):
    """Je Zeile im Test-Ordner, die eine der MARKEN enthält, groß wie klein: (Pfad, Zeile ab 1, Zeile ohne Leerraum
    an den Enden)."""
    return [(pfad, nr, zeile.strip()) for pfad, text in texte if ist_test(pfad)
            for nr, zeile in enumerate(text.splitlines(), 1) if any(m in zeile.lower() for m in MARKEN)]


URTEIL = """Du prüfst eine Funktion eines Python-Projekts. Kein Code des Projekts ruft sie auf, nur Tests nennen sie.
Unten stehen die Funktion und die Zeilen der Tests, die sie nennen. Ist sie toter Code, den nur noch Tests halten, oder
wird sie gebraucht, etwa als Hilfe der Tests selbst oder als Schnittstelle für einen Menschen?
Antworte mit genau einer Zeile: TOT oder GEBRAUCHT, dann ein Satz, warum."""
TESTZEILEN = 20


def urteil_text(pfad, name, quelle, tests):
    """Der Auftrag an das lokale Modell zu einer Funktion: URTEIL, die Funktion name aus quelle (Text der Datei pfad)
    und je Testdatei aus tests (Liste (Pfad, Text)) die Zeilen, die name als Wort nennen, höchstens TESTZEILEN."""
    knoten = next(k for k in ast.parse(quelle).body if getattr(k, "name", None) == name)
    teile = [URTEIL, f"=== FUNKTION {name} IN {pfad} ===\n"
             + bauauftrag.umzaeunen(ast.get_source_segment(quelle, knoten), "python")]
    muster = wort(name)
    for test, text in tests:
        zeilen = [z for z in text.splitlines() if muster.search(z)][:TESTZEILEN]
        teile.append(f"=== {test} ===\n" + bauauftrag.umzaeunen("\n".join(zeilen), "python"))
    return "\n\n".join(teile) + "\n"


def lies_urteil(text):
    """(TOT oder GEBRAUCHT, Satz) aus der ersten Zeile mit Text der Antwort, das Wort groß wie klein, auch in
    Sternchen; sonst (unklar, die Zeile auf 200 Zeichen gekürzt)."""
    zeile = next((z.strip() for z in (text or "").splitlines() if z.strip()), "")
    m = re.match(r"[*]*(TOT|GEBRAUCHT)[*]*[\s:.,-]*(.*)", zeile, re.I)
    if not m:
        return "unklar", zeile[:200]
    return m.group(1).upper(), m.group(2).strip()


def urteile(url, sitzung, kandidaten, texte):
    """Je Funktion aus kandidaten (Liste (Pfad, Name, Tests) wie aus ohne_aufruf) ein Auftrag an das lokale Modell
    über sweep.suche, das Modell nach bauauftrag.modell_fuer, je Versuch eine Zeile im Protokoll (art durchsicht,
    Quelle durchsicht#<Name>): je (Pfad, Name, Tests, Urteil, Satz) aus lies_urteil; ohne brauchbare Antwort unklar
    mit dem Grund, ein zu großer Auftrag unklar ohne Anfrage. texte ist die Liste (Pfad, Text) wie aus dateien."""
    nach_pfad = dict(texte)
    notizen = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen")
    ergebnis = []
    for pfad, name, tests in kandidaten:
        text = urteil_text(pfad, name, nach_pfad[pfad], [(t, nach_pfad[t]) for t in tests])
        modell = bauauftrag.modell_fuer(text)
        if modell is None:
            ergebnis.append((pfad, name, tests, "unklar", "Auftrag zu groß"))
            continue
        laden_s = sitzung.modell(modell)
        runde = sweep.suche(url, modell, text)
        for i, (erg, grund, sekunden) in enumerate(runde, 1):
            zahlen = {} if erg is None else {k: getattr(erg, k) for k in ("einlesen_s", "erzeugen_s", "prompt_token",
                                                                           "ausgabe_token", "denk_token")}
            protokoll.anhaengen(notizen, art="durchsicht", quelle=f"durchsicht#{name}", modell=modell,
                                ergebnis="fehler" if grund else "ok", grund=grund, exit=0, sekunden=sekunden,
                                laden_s=laden_s if i == 1 else None, versuch=i, **zahlen)
        erg, grund, _ = runde[-1]
        urteil, satz = ("unklar", grund) if grund or erg is None else lies_urteil(erg.text)
        ergebnis.append((pfad, name, tests, urteil, satz))
    return ergebnis


def _tabelle(kopf, zeilen):
    """Eine Tabelle in Markdown aus der Kopfzeile kopf und den Zeilen, je mit Zeilenende; ohne Zeilen nur keine."""
    if not zeilen:
        return "keine\n"
    return kopf + "\n" + "|---" * (kopf.count(" | ") + 1) + "|\n" + "".join(z + "\n" for z in zeilen)


def bericht(zeit, namen, funktionen, markiert):
    """Der Bericht in Markdown: Titel mit zeit, dann je Liste ein Abschnitt mit Tabelle (_tabelle). Alte Namen
    (Datei, Zeile, Name, neu) aus alte_namen, Funktionen ohne Aufruf (Datei, Funktion, Tests, Urteil) als (Pfad,
    Name, Tests, Urteil, Satz), Tests mit Marke (Datei, Zeile, Text) aus marken; ein | im Text wird zu /."""
    neu = dict(ALT_NEU)
    namen_ = [f"| {p} | {n} | {a} | {neu[a]} |" for p, n, a in namen]
    funktionen_ = [f"| {p} | {n} | {', '.join(t) or '-'} | {u}: {s.replace('|', '/')} |"
                   for p, n, t, u, s in funktionen]
    markiert_ = [f"| {p} | {n} | {t.replace('|', '/')} |" for p, n, t in markiert]
    return (f"# Durchsicht {zeit}\n\n## Alte Namen\n\n" + _tabelle("| Datei | Zeile | Name | neu |", namen_)
            + "\n## Funktionen ohne Aufruf\n\n" + _tabelle("| Datei | Funktion | Tests | Urteil |", funktionen_)
            + "\n## Tests mit Marke\n\n" + _tabelle("| Datei | Zeile | Text |", markiert_))


def suche(wurzel, url=None):
    """Die Durchsicht (K29, BL-36) über dateien: alte_namen, ohne_aufruf und marken. Eine Funktion, die kein Test
    nennt, ist TOT ohne Frage; jede, die Tests nennen, beurteilt das lokale Modell (urteile, unter einer Sitzung mit
    url, Vorgabe WERKBANK_URL, nur wenn es solche gibt). Schreibt den Bericht unter <Notizordner>/durchsicht/.
    Liefert (0, Meldung) ohne Treffer, sonst (6, Meldung mit den Zahlen); eine Funktion mit dem Urteil GEBRAUCHT ist
    kein Treffer."""
    texte = dateien(Path(wurzel))
    namen, markiert, kandidaten = alte_namen(texte), marken(texte), ohne_aufruf(texte)
    funktionen = [(p, n, t, "TOT", "kein Code und kein Test nennt sie") for p, n, t in kandidaten if not t]
    gefragt = [k for k in kandidaten if k[2]]
    if gefragt:
        url = url or os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL
        with lmsteuerung.Sitzung(url=url) as sitzung:
            funktionen += urteile(url, sitzung, gefragt, texte)
    zeit = datetime.now().astimezone().isoformat(timespec="seconds")
    ordner = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "durchsicht"
    ordner.mkdir(parents=True, exist_ok=True)
    pfad = ordner / f"{datetime.now():%Y%m%d-%H%M%S}.md"
    pfad.write_text(bericht(zeit, namen, funktionen, markiert), encoding="utf-8", newline="\n")
    tot = [x for x in funktionen if x[3] != "GEBRAUCHT"]
    if namen or tot or markiert:
        return 6, (f"Durchsicht: {len(namen)} alte Namen, {len(tot)} Funktionen ohne Aufruf, {len(markiert)} Tests "
                   f"mit Marke: {pfad}")
    return 0, f"Durchsicht: nichts gefunden: {pfad}"


NACHRICHT = ("refactor(bl36): alte Namen nach Zweck — MODELL_TURBO, MODELL_GROSS, GRENZE_TURBO_TOKEN, "
             "GRENZE_GROSS_TOKEN (K29)")


def ersetzt(text):
    """(Text, Zahl der Stellen): jeder alte Name aus ALT_NEU als ganzes Wort durch seinen neuen ersetzt; sonst bleibt
    jedes Zeichen, auch die Zeilenenden."""
    stellen = 0
    for alt, neu in ALT_NEU:
        text, n = wort(alt).subn(neu, text)
        stellen += n
    return text, stellen


def zurueck(wurzel, pfade):
    """Jede Datei aus pfade wieder wie im letzten Commit; ohne pfade nichts."""
    if pfade:
        bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", *pfade)


def umbenennen(wurzel):
    """Ersetzt die alten Namen in dateien (K29, BL-36), prüft, dass jede .py-Datei im Baum kompiliert, und fährt
    danach jede geänderte .py-Datei kompilierend und die volle Suite; nur wenn beides grün ist, ein Commit mit genau
    diesen Dateien (NACHRICHT), sonst ist jede wieder wie im letzten Commit, auch bei Strg+C. Wirft DurchsichtFalsch,
    wenn der Baum nicht sauber ist oder ein Fund an Frank, an Axel oder mit Fix-Plan offen ist: Sein Plan unter
    <Plan-Ordner>/frank/ nennt die alten Namen. Liefert (0, Meldung) oder (6, Meldung mit dem Grund)."""
    wurzel = Path(wurzel)
    if bausteine.unsauber(wurzel):
        raise DurchsichtFalsch("Baum nicht sauber: erst committen oder aufräumen")
    buch = wurzel / frank.BEUTEBUCH
    text = buch.read_text(encoding="utf-8") if buch.is_file() else ""
    offen = frank.offene(text, (frank.OFFEN, frank.AN_AXEL, frank.FIX_PLAN))
    if offen:
        raise DurchsichtFalsch(f"offen: {', '.join(offen)}; erst Frank und Axel")
    geaendert, stellen = [], 0
    try:
        alle = dateien(wurzel)
        for pfad, inhalt in alle:
            if pfad.endswith(".py"):
                try:
                    compile(inhalt, pfad, "exec")
                except SyntaxError as fehler:
                    return 6, f"Umbenennen: {pfad} kompiliert nicht ({fehler}); nichts geändert"
        for pfad, inhalt in alle:
            neu, n = ersetzt(inhalt)
            if n:
                (wurzel / pfad).write_bytes(neu.encode("utf-8"))
                geaendert.append(pfad)
                stellen += n
        if not geaendert:
            return 0, "Umbenennen: nichts zu tun"
        for pfad in geaendert:
            if pfad.endswith(".py"):
                try:
                    compile((wurzel / pfad).read_bytes().decode("utf-8"), pfad, "exec")
                except SyntaxError as fehler:
                    zurueck(wurzel, geaendert)
                    return 6, f"Umbenennen: {pfad} kompiliert nicht ({fehler}); alles zurück"
        code, ausgabe, _ = bausteine.smoke_test(wurzel)
        if code != 0:
            zurueck(wurzel, geaendert)
            return 6, f"Umbenennen: volle Suite rot (Code {code}); alles zurück\n{ausgabe[-1500:]}"
        commit = bausteine.committe(wurzel, geaendert, NACHRICHT)
    except BaseException:
        zurueck(wurzel, geaendert)
        raise
    return 0, f"Umbenennen: {stellen} Stellen in {len(geaendert)} Dateien, Commit {commit[:7]}"
