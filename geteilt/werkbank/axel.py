"""Axel lokal (BL-25, K24): ermittelt, warum Frank lokal an einem Fund scheiterte. Die Akte AX-<n> nennt Ursache
und Fix-Plan; liegt die Ursache in einem Test, schreibt Axel ihn neu, und das Programm prüft ihn an Franks
Versuchen."""
import ast
import builtins
import os
import re
import subprocess
from pathlib import Path

import abnahmetest
import aenderung
import bauauftrag
import bausteine
import doppel
import frank
import jsteile
import kitpfade
import lmsteuerung
import openrouter
import phpteile
import pwshteile
import dartteile
import protokoll
import sweep
import teile
import wege
import zusagen

ABSCHNITTE = ("Ursache", "Warum Franks Versuche scheiterten", "Fix-Plan")
AUSGABE_ENDE = 1500


class AxelFalsch(Exception):
    """Fund, Status, Baum oder Werkzeug passen nicht (Exit 3)."""


class FormFalsch(Exception):
    """Die Antwort ist keine Akte in Form."""


def nummer(wurzel):
    """Die nächste freie Nummer AX-<n> unter plans/ermittlungsakten/ (K24)."""
    vorhanden = [int(m.group(1)) for p in (Path(wurzel) / frank.AKTEN).glob("AX-*.md")
                 if (m := re.fullmatch(r"AX-(\d+)\.md", p.name))]
    return f"AX-{max(vorhanden, default=0) + 1}"


def bericht(hm, wurzel="."):
    """Der neueste Bericht von bau zu Franks Plan des Funds unter <Notizordner>/bau/, oder None (K24). Ein relativer
    Notizordner gilt ab der Wurzel."""
    ordner = Path(wurzel) / (os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "bau"
    berichte = list(ordner.glob(f"{hm.lower()}-stufe-1-*.md"))
    return max(berichte, key=lambda p: p.stat().st_mtime_ns) if berichte else None


def versuche(text):
    """Franks Versuche aus dem Bericht von bau bis zum Abschnitt Der erste Auftrag (K24): je Versuch (Nummer,
    Antwort des Modells, Ende der Testausgabe); ein Versuch ohne Antwort fällt weg."""
    zeilen = text.replace("\r\n", "\n").split("\n")
    gesehen, teile, marke, i = [], None, None, 0
    while i < len(zeilen) and not zeilen[i].startswith("## Der erste Auftrag"):
        zaun = re.fullmatch(r"(`{3,})\w*", zeilen[i])
        kopf = re.fullmatch(r"## Versuch (\d+)", zeilen[i])
        if zaun:
            ende = next((k for k in range(i + 1, len(zeilen)) if zeilen[k] == zaun.group(1)), len(zeilen))
            if teile is not None and marke:
                teile[marke] = "\n".join(zeilen[i + 1:ende])
            i = ende
        elif kopf:
            teile = {}
            gesehen.append((int(kopf.group(1)), teile))
        elif zeilen[i].strip():
            marke = zeilen[i].strip()
        i += 1
    return [(n, t["Antwort des Modells:"], t.get("Testausgabe:", "")[-AUSGABE_ENDE:]) for n, t in gesehen
            if t.get("Antwort des Modells:", "").strip() not in ("", "(keine Antwort)")]


AXEL = """Du bist Axel, der Forensiker eines Python-Projekts. Frank hat einen Fund nicht behoben. Unten stehen der Fund, Franks Meldung, sein Abnahmetest, jeder seiner Versuche mit Antwort und Ende der Testausgabe und die Dateien, wie sie jetzt sind. Finde heraus, warum kein Versuch grün wurde: Liegt es am Code, an einem Test oder am Fund?"""

REGELN = """Regeln:
- Code heißt: Die Tests prüfen das Richtige, Franks Versuche trafen den Fehler nicht.
- Test heißt: Ein Test verlangt etwas, das die Erwartung des Funds nicht zusagt, oder prüft eine Zusage am falschen Ort. Nenne die Datei unter tests/, die das Falsche verlangt.
- Fund heißt: Die Erwartung widerspricht dem Code mit Absicht oder einer anderen Zusage; dann entscheidet der Mensch.
- Antworte nur mit diesen drei Abschnitten, ohne Text davor oder danach und ohne weitere Überschriften:
### Ursache
Code, Test tests/<datei>.py oder Fund, dann ein bis drei Sätze, warum
### Warum Franks Versuche scheiterten
<je Versuch höchstens ein Satz>
### Fix-Plan
1. <Schritt, so genau, dass Frank ihn umsetzen kann>"""

BESTANDSTEST = """Du schreibst einen bestehenden Test eines Python-Projekts neu. Ein Fall darin verlangt etwas, das der Erwartung eines Funds widerspricht; die Akte unten nennt ihn. Unten stehen die Aufgabe mit dem Fund, die Dateien, die Akte, der alte Test und der Name der Testdatei. Der neue Test ist jetzt grün und bleibt grün, sobald der Fund behoben ist.

Regeln:
- Antworte nur mit dem Inhalt der Testdatei, ohne Text davor oder danach.
- Ändere nur den Fall, der der Erwartung widerspricht; jede Testfunktion bleibt mit ihrem Namen.
- Der neue Fall verlangt das neue Verhalten noch nicht, er prüft nur, was vor und nach dem Fix gilt. Beispiel: Der alte Fall prüft `assert lies(x) == "alt"`, der Fund verlangt künftig "neu". Falsch ist `assert lies(x) == "neu"` (heute rot); richtig ist `assert lies(x) in ("alt", "neu")`, oder der Fall entfällt.
- Kein skip, kein xfail. Nie das echte LM Studio: lmsteuerung.Sitzung und lmrest.auftrag bleiben Attrappen."""


# Welle S8c2: Ein Test, der ein Skript als Prozess ruft (in Bash immer), nennt Namen von subprocess und os; sie stehen
# nie im Code des Projekts und fehlen dort nicht.
PROZESS_NAMEN = (frozenset(dir(subprocess)) | frozenset(dir(subprocess.CompletedProcess)) | frozenset(dir(os))
                 | frozenset(dir(os.path)) | frozenset(("args", "returncode", "stdout", "stderr", "stdin", "input",
                                                          "capture_output", "text", "check", "timeout", "env", "cwd",
                                                          "encoding", "errors", "shell")))

PYTEST_NAMEN = frozenset(("raises", "mark", "parametrize", "fixture", "setattr", "setitem", "delattr", "delitem",
                          "setenv", "delenv", "chdir", "syspath_prepend", "match", "value", "approx", "readouterr",
                          "out", "err", "raising", "tmp_path", "monkeypatch", "capsys"))


def fehlende_namen(wurzel, test):
    """Namen aus dem Test, die im Code unter src/ fehlen (K25, HM-82): Attribute, die dort als Wort nirgends stehen,
    und Schlüssel (Schlüsselwort-Argument, Index oder get mit Text), die dort kein Parameter, kein Schlüsselwort und
    kein Text sind; ohne die Namen, die der Test selbst festlegt, ohne Python und pytest. Nicht lesbar: leer."""
    try:
        baum = ast.parse(test)
    except SyntaxError:
        return []
    worte, schluessel_im_code = set(), set()
    for pfad in sorted((Path(wurzel) / kitpfade.produktivcode()).glob("*.sh")):  # Welle S8c2
        worte.update(re.findall(r"\w+", pfad.read_text(encoding="utf-8", errors="replace")))
    # Welle S75c (Kit-BL-395): In JavaScript ist jedes Wort des Codes auch ein möglicher Schlüssel (die Brücke bringt
    # Objekte als dict zurück), und die Namen der Brücke (Lauf.wert, JsFehler.nachricht, element(klasse=…)) legt
    # tests/jsbruecke.py fest, nicht der Code
    module = sorted((Path(wurzel) / kitpfade.produktivcode()).rglob("*.js"))  # Welle S79: auch in Ordnern
    # Welle S84a (Kit-BL-582): ebenso in PHP; ein Array kommt als dict, die Spalten einer Tabelle als Schlüssel
    php = sorted((Path(wurzel) / kitpfade.produktivcode()).rglob("*.php"))
    dart = sorted((Path(wurzel) / kitpfade.produktivcode()).rglob("*.dart"))  # Welle S92 (Kit-BL-396): ebenso
    ps = sorted((Path(wurzel) / kitpfade.produktivcode()).rglob("*.ps1"))  # Welle S110 (Kit-BL-387): ebenso
    for pfad in module + php + dart + ps:
        woerter = re.findall(r"[\w$]+", pfad.read_text(encoding="utf-8", errors="replace"))
        worte.update(woerter)
        schluessel_im_code.update(woerter)
    bruecke = Path(wurzel) / "tests" / (dartteile.BRUECKE[0] if dart else pwshteile.BRUECKE[0] if ps else
                                        phpteile.BRUECKE[0] if php and not module else jsteile.BRUECKE[0])
    python = sorted((Path(wurzel) / kitpfade.produktivcode()).glob("*.py"))
    for pfad in python + ([bruecke] if (module or php or dart or ps) and bruecke.is_file() else []):
        text = pfad.read_text(encoding="utf-8", errors="replace")
        worte.update(re.findall(r"\w+", text))
        try:
            knoten = list(ast.walk(ast.parse(text)))
        except SyntaxError:
            continue
        schluessel_im_code.update(k.arg for k in knoten if isinstance(k, (ast.arg, ast.keyword)) and k.arg)
        schluessel_im_code.update(k.value for k in knoten if isinstance(k, ast.Constant) and isinstance(k.value, str))
    eigene, attribute, schluessel = set(), [], []
    for k in ast.walk(baum):
        if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            eigene.add(k.name)
        elif isinstance(k, ast.arg):
            eigene.add(k.arg)
        elif isinstance(k, ast.Name) and isinstance(k.ctx, ast.Store):
            eigene.add(k.id)
        elif isinstance(k, ast.Dict):
            eigene.update(s.value for s in k.keys if isinstance(s, ast.Constant) and isinstance(s.value, str))
        elif isinstance(k, ast.Attribute):
            attribute.append(k.attr)
        elif isinstance(k, ast.keyword) and k.arg:
            schluessel.append(k.arg)
        elif isinstance(k, ast.Subscript) and isinstance(k.slice, ast.Constant) and isinstance(k.slice.value, str):
            schluessel.append(k.slice.value)
        elif (isinstance(k, ast.Call) and isinstance(k.func, ast.Attribute) and k.func.attr == "get" and k.args
              and isinstance(k.args[0], ast.Constant) and isinstance(k.args[0].value, str)):
            schluessel.append(k.args[0].value)
    vertraut = (set(dir(builtins)) | set(dir(str)) | set(dir(dict)) | set(dir(list)) | set(dir(Path)) | PYTEST_NAMEN
                | PROZESS_NAMEN)
    fehlend = [n for n in attribute if n not in worte] + [n for n in schluessel if n not in schluessel_im_code]
    return sorted({n for n in fehlend if n not in eigene and n not in vertraut})


# Welle S116 (Kit-BL-743): Der Mensch meldete ein falsches Datum, ein alter Test verlangte es so, und Axel schrieb
# „Fund. Die Erwartung widerspricht dem Code, der mit Absicht …“
GEMELDET = ("Diesen Fund hat der Mensch gemeldet, der das Programm benutzt und den Auftrag gab. Was er erwartet, gilt, "
            "auch gegen den Code und gegen einen Test. Verlangt ein Test etwas anderes, ist die Ursache Test. Fund ist "
            "sie nur, wenn unten steht, dass der Auftrag wörtlich etwas anderes verlangt.")


def fund_text(f):
    """Der Abschnitt FUND in Axels Anfrage; hat der Mensch ihn selbst gemeldet, steht das darunter (GEMELDET)."""
    return "=== FUND ===\n" + f["block"] + (f"\n\n{GEMELDET}" if zusagen.vom_menschen(f) else "")


def anfrage(f, meldung, ziel, test, liste, inhalte, fehlend=()):
    """Der Auftrag an Axel (K24): Rolle, Regeln, Fund, Franks Meldung, Abnahmetest, Versuche, Dateien; K25: nach dem
    Abnahmetest die Namen aus dem Test, die im Code fehlen."""
    sprache = wege.sprache_aus_dateien(list(inhalte))  # Welle S8c2: „eines Bash-Projekts“, .sh im Zaun bash
    vorlage = AXEL.replace("eines Python-Projekts", f"eines {sprache.projekt}-Projekts")
    teile = [vorlage, REGELN, fund_text(f), "=== FRANKS MELDUNG ===\n" + (meldung.strip() or "-"),
             f"=== ABNAHMETEST {ziel} ===\n" + (bauauftrag.umzaeunen(test, "python") if test else "keiner")]
    if fehlend:
        teile.append("=== NAMEN AUS DEM TEST, DIE IM CODE FEHLEN ===\n" + "\n".join(f"- {n}" for n in fehlend))
    for nr, antwort, ausgabe in liste:
        teile.append(f"=== VERSUCH {nr} ===\n{bauauftrag.umzaeunen(antwort)}Ende der Testausgabe:\n"
                     + bauauftrag.umzaeunen(ausgabe or "(keine)"))
    teile.append("=== DATEIEN ===\n" + "".join(
        f"--- {pfad} ---\n{bauauftrag.umzaeunen(inhalt, wege.zaun(pfad))}\n"
        for pfad, inhalt in inhalte.items()))
    return "\n\n".join(teile) + "\n"


def lies_akte(text):
    """Die Akte aus der Antwort (K24): ursache (Code, Test, Fund oder Doppel), test (Pfad unter tests/ bei Test),
    grund, warum, plan; bei Doppel dazu doppel (HM-<n>, K29). Jede andere Antwort ist FormFalsch, auch eine weitere
    Überschrift oder ein Zaun bauauftrag."""
    zeilen = [z.rstrip() for z in text.replace("\r\n", "\n").strip().split("\n")]
    if len(zeilen) >= 2 and zeilen[0].startswith("```") and zeilen[-1].strip() == "```":
        zeilen = [z.rstrip() for z in "\n".join(zeilen[1:-1]).strip().split("\n")]
    akte, abschnitt, zaun = {}, None, None
    for zeile in zeilen:
        m = re.match(r"\s*(`{3,})(\w*)\s*$", zeile)
        if zaun is None and zeile.startswith("#"):
            name = zeile[4:].strip() if zeile.startswith("### ") else ""
            if name not in ABSCHNITTE or name in akte:
                raise FormFalsch(f"Überschrift nicht erwartet: {zeile}")
            abschnitt, akte[name] = name, []
            continue
        if m and zaun is None:
            if m.group(2) in ("bauauftrag", "fokus"):
                raise FormFalsch(f"Zaun {m.group(2)} in der Akte")
            zaun = m.group(1)
        elif m and m.group(1) == zaun and not m.group(2):
            zaun = None
        if abschnitt is None:
            if zeile.strip():
                raise FormFalsch("Text vor ### Ursache")
            continue
        akte[abschnitt].append(zeile)
    texte = {n: "\n".join(akte.get(n, [])).strip() for n in ABSCHNITTE}
    if list(akte) != list(ABSCHNITTE) or not all(texte.values()):
        raise FormFalsch("die drei Abschnitte fehlen, einer ist leer, oder die Folge stimmt nicht")
    m = re.match(r"\**(?:Ursache:?\s*)?\**(Code|Fund|Doppel[\s:(]+(?:von\s+)?(HM-\d+)\)?"
                 r"|Test\s+(\S*?tests/[\w./-]+\.py))\**[\s:.,-]*", texte["Ursache"], re.I)
    grund = texte["Ursache"][m.end():].strip() if m else ""
    if not grund:
        raise FormFalsch("Ursache beginnt nicht mit Code, Test tests/<datei>.py, Fund oder Doppel HM-<n> und einem "
                         "Grund")
    test = m.group(3)[m.group(3).rfind("tests/"):] if m.group(3) else None
    akte = {"ursache": "Test" if test else "Doppel" if m.group(2) else m.group(1).capitalize(), "test": test,
            "grund": grund, "warum": texte[ABSCHNITTE[1]], "plan": texte[ABSCHNITTE[2]]}
    if m.group(2):
        akte["doppel"] = m.group(2).upper()
    return akte


TEIL = ("\n=== TEIL {k} VON {n} ===\nDie Antwort war zweimal leer oder abgeschnitten; dieser Teil zeigt nur Franks "
        "Versuch {nummern}.\n")


def teiltexte(f, meldung, ziel, test, liste, inhalte, fehlend=()):
    """Die Aufträge der Teile (K25, BL-34): je Gruppe von Franks Versuchen einer, höchstens teile.TEILE, mit TEIL am
    Ende; unter zwei Versuchen keiner."""
    gruppen = teile.gruppen(liste)
    if len(gruppen) < 2:
        return []
    return [anfrage(f, meldung, ziel, test, gruppe, inhalte, fehlend)
            + TEIL.format(k=k, n=len(gruppen), nummern=", ".join(str(nr) for nr, _, _ in gruppe))
            for k, gruppe in enumerate(gruppen, 1)]


def _zahlen(erg):
    """Die gemessenen Zahlen eines Ergebnisses für das Protokoll, leer ohne Ergebnis."""
    return {} if erg is None else {k: getattr(erg, k, None) for k in ("einlesen_s", "erzeugen_s", "prompt_token",
                                                                      "ausgabe_token", "denk_token")}


def _akte(text, kandidaten):
    """Die Akte aus einer Antwort; FormFalsch auch, wenn ein Doppel keiner der doppel_kandidaten ist (K29)."""
    akte = lies_akte(text)
    if akte.get("doppel") and akte["doppel"] not in [k["hm"] for k in kandidaten]:
        raise FormFalsch(f"Doppel {akte['doppel']} ist keiner der erledigten Funde an denselben Dateien")
    return akte


def _noch_einmal(url, modell, text, erg, grund, kandidaten, notizen, plan):
    """Welle S98 (Kit-BL-697): Ist die Akte nicht in Form, fragt Axel einmal nach, mit seiner Antwort und dem Grund
    (Quelle <plan>#akte-form). Liefert (Ergebnis, Akte oder None, Grund)."""
    meldung = bauauftrag.wiederholung_menschen(text, erg.text, [grund], modell)
    for i, (neu, g, sekunden) in enumerate(sweep.suche(url, modell, meldung), 1):
        protokoll.anhaengen(notizen, art="axel", quelle=f"{plan}#akte-form", modell=modell,
                            ergebnis="fehler" if g else "ok", grund=g, exit=0, sekunden=sekunden, versuch=i,
                            **_zahlen(neu))
    if g or neu is None:
        return erg, None, grund
    try:
        return neu, _akte(neu.text, kandidaten), ""
    except FormFalsch as e:
        return neu, None, f"Antwort nicht in Form, auch nach dem Hinweis: {e}"


def _teile(url, modell, texte, notizen, plan, grund):
    """Axel in Teilen (K25, BL-34): je Text ein Auftrag über sweep.suche, je Versuch eine Zeile im Protokoll (Quelle
    <plan>#akte-teil-<k>). Das erste Ergebnis, das eine Akte in Form ist, sonst das erste brauchbare, mit leerem
    Grund; ohne Teile oder ohne brauchbare Antwort (None, Grund)."""
    erste_antwort = None
    for k, text in enumerate(texte, 1):
        runde = sweep.suche(url, modell, text)
        for i, (erg, g, sekunden) in enumerate(runde, 1):
            protokoll.anhaengen(notizen, art="axel", quelle=f"{plan}#akte-teil-{k}", modell=modell,
                                ergebnis="fehler" if g else "ok", grund=g, exit=0, sekunden=sekunden, versuch=i,
                                **_zahlen(erg))
        erg, g, _ = runde[-1]
        if g:
            grund = f"auch in Teilen ohne Antwort (Teil {k} von {len(texte)}): {g}"
            continue
        try:
            lies_akte(erg.text)
            return erg, ""
        except FormFalsch:
            if erste_antwort is None:
                erste_antwort = erg
    if erste_antwort is not None:
        return erste_antwort, ""
    return None, grund if texte else f"{grund}; nicht in Teile zerlegbar"


def akte_text(nr, f, akte, bericht_name, zeile):
    """Die Akte AX-<n> in der Form des Kits (axel.sh): Kopf mit Bezug, Root-Cause, Warum, Fix-Plan, dazu der neue
    Test (K24)."""
    bezug = akte["test"] or akte.get("doppel")
    ort = f" ({bezug})" if bezug else ""
    return (f"# {nr} — {f['titel']} (Bezug: {f['hm']})\n\n"
            f"Geschrieben von werkbank.py axel (lokal) aus {frank.BEUTEBUCH} und {bericht_name}.\n\n"
            f"## Root-Cause\n\nUrsache: {akte['ursache']}{ort}. {akte['grund']}\n\n"
            f"## Warum Franks Versuche scheiterten\n\n{akte['warum']}\n\n"
            f"## Schrittweiser Fix-Plan\n\n{akte['plan']}\n\n"
            f"## Neuer Test\n\n{zeile}\n")


def gleiche_tests(alt, neu):
    """True, wenn neu jede Testfunktion von alt behält (K24); nicht lesbares Python zählt als nein."""
    def namen(text):
        try:
            return {k.name for k in ast.walk(ast.parse(text))
                    if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef)) and k.name.startswith("test_")}
        except SyntaxError:
            return None
    a, n = namen(alt), namen(neu)
    return a is not None and n is not None and a <= n


def pruefer(wurzel, ziel, bestand, liste, aendern, neu, gruen=False, block="", alt=""):
    """Prüfung für Axels neuen Test (K24) und ein dict, das unter versuch Franks Versuch nennt, mit dem er grün ist.
    Ein Abnahmetest (bestand None) scheitert ohne Fix an einer Prüfung; ein Bestandstest (bestand: sein alter Text)
    ist ohne Fix grün und behält jede Testfunktion. Beide sind grün mit einem von Franks Versuchen; mit gruen (Franks
    Test war ohne Änderung grün, K29) entfällt dieser Teil, und das dict bleibt leer. Ersetzt ein Abnahmetest eine
    Funktion aus dem Fund block (frank.attrappen, K30), ist das der Grund, ohne Lauf.
    alt ist der Abnahmetest, den der neue ablöst (Welle S93, Kit-BL-669): Ein Versuch, mit dem schon er grün war, zählt
    nicht. In der Probe legte Axel denselben Test noch einmal hin; grün war er nur mit einem Versuch, der vier andere
    Tests brach."""
    wurzel = Path(wurzel)
    treffer, wie_vorher = {}, []

    def laufen(test):
        if bestand is None:
            return frank._laufen(wurzel, test.encode("utf-8"), ziel)
        pfad = wurzel / ziel
        alt = pfad.read_bytes()
        pfad.write_bytes(test.encode("utf-8"))
        try:
            return bausteine.abnahme(wurzel, [ziel])
        finally:
            pfad.write_bytes(alt)

    def pruefen(test):
        if bestand is not None and not gleiche_tests(bestand, test):
            return ["Eine Testfunktion des alten Tests fehlt: Ändere nur den Fall, der der Erwartung widerspricht."]
        falsch = frank.attrappen(test, block) if bestand is None else []
        if falsch:
            return [f"{frank.ATTRAPPE}: {', '.join(falsch)}"]
        erg = laufen(test)
        if bestand is None:
            grund = frank.nicht_rot(wurzel, test, erg, block)
        else:
            grund = None if erg["code"] == 0 else (f"Der Test ist ohne Fix rot (Code {erg['code']}), er muss grün "
                                                   "sein: Er darf das neue Verhalten noch nicht verlangen.")
        if grund:
            return [f"{grund}\n{erg['ausgabe'][-AUSGABE_ENDE:]}"]
        if gruen:
            return []
        for nr, antwort, _ in liste:
            try:
                stand = aenderung.wende_an(wurzel, aenderung.lies(antwort), aendern, neu)
            except aenderung.Unbrauchbar:
                continue
            try:
                ist_gruen = laufen(test)["code"] == 0
                if ist_gruen and alt and bestand is None and laufen(alt)["code"] == 0:
                    wie_vorher.append(nr)
                    continue
            finally:
                aenderung.zuruecksetzen(wurzel, stand)
            if ist_gruen:
                treffer["versuch"] = nr
                return []
        if wie_vorher:
            return [f"Der Test ist nur mit Franks Versuch {wie_vorher[-1]} grün, und mit dem war es schon der alte "
                    "Test. Er nimmt also nichts an, was der alte ablehnte: Ändere das, was laut Akte am alten Test "
                    "falsch ist."]
        return ["Der Test ist mit keinem von Franks Versuchen grün: Er soll den Fix abnehmen, den der Fund verlangt."]
    return pruefen, treffer


def kaskaden_abnahme(wurzel, ziel):
    """Ist ziel (ein Test unter dem Test-Ordner) der Abnahmetest einer Kaskade (K30)? Die Vorlage
    <Plan-Ordner>/team-kaskade-*/stufe-*/<ziel> — im Kit auch ralph-kaskade-* —, die als Datei besteht, die erste
    nach dem Namen; sonst None."""
    wurzel = Path(wurzel)
    plaene = kitpfade.planordner()
    treffer = sorted(p for muster in (f"{plaene}/team-kaskade-*/stufe-*/{ziel}",
                                      f"{plaene}/ralph-kaskade-*/stufe-*/{ziel}")
                     for p in wurzel.glob(muster) if p.is_file())
    return treffer[0].relative_to(wurzel).as_posix() if treffer else None


ABGESCHLOSSEN = ("erledigt", "überholt", "ueberholt")  # ueberholt: ohne Umlaut geschrieben (Kit-BL-484)


def abgeschlossener_fund(wurzel, ziel, ohne=None):
    """Ist ziel (ein Test unter tests/) der Reproducer eines abgeschlossenen Funds (K33, Entscheid des Owners)? Die Nummer
    HM-<n> des ersten Funds in frank.BEUTEBUCH, dann in sweep.ARCHIV, dessen Status mit einem Wort aus ABGESCHLOSSEN
    beginnt und dessen Zeile Reproducer-Test genau ziel nennt (frank.fund), außer dem Fund ohne; sonst None. Eine
    Datei, die fehlt oder nicht lesbar ist, und ein Fund, den frank.fund nicht liest, zählen nicht."""
    for datei in (frank.BEUTEBUCH, sweep.ARCHIV):
        try:
            text = (Path(wurzel) / datei).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for zeile in text.replace("\r\n", "\n").split("\n"):
            m = frank._KOPF.match(zeile)
            if not m or m.group(1) == ohne:
                continue
            try:
                f = frank.fund(text, m.group(1))
            except frank.FrankFalsch:
                continue
            if f["reproducer"] == ziel and (f["status"] or "").startswith(ABGESCHLOSSEN):
                return m.group(1)
    return None


TEST_RUNDEN = 2


def neuer_test(wurzel, url, sitzung, f, auftrag, akte, alt, liste, gruen=False):
    """Axels neuer Test (K24), wenn die Akte einen Test als Ursache nennt: der Abnahmetest aus Franks Plan oder ein
    Bestandstest unter tests/. Franks Testschreiber schreibt ihn, pruefer prüft ihn an Franks Versuchen; mit gruen
    (Franks Test war ohne Änderung grün, K29) auch ohne Versuche, dann nur rot ohne Fix oder grün ohne Fix. Gelingt
    in einer Runde kein Test, fragt die nächste mit den Gründen der vorigen, bis zu TEST_RUNDEN Runden (K32); je
    Runde eine Zeile im Protokoll. Einen Abnahmetest einer Kaskade (kaskaden_abnahme) schreibt Axel nie neu (K30),
    ebenso den Reproducer eines erledigten oder überholten Funds (abgeschlossener_fund, K33). (Ziel oder None, Text
    oder None, Zeile für die Akte)."""
    wurzel = Path(wurzel)
    if akte["ursache"] != "Test" or auftrag is None or not (liste or gruen):
        return None, None, "kein neuer Test: die Ursache liegt nicht im Test, oder Franks Versuche fehlen"
    ziel, bestand = akte["test"], None
    vorlage = kaskaden_abnahme(wurzel, ziel)
    if vorlage:
        return None, None, (f"kein neuer Test: {ziel} ist ein Abnahmetest einer Kaskade ({vorlage}); "
                            "den ändert nur der Architekt")
    abgeschlossen = abgeschlossener_fund(wurzel, ziel, f["hm"])
    if abgeschlossen:
        return None, None, (f"kein neuer Test: {ziel} ist der Reproducer eines abgeschlossenen Funds "
                            f"({abgeschlossen}); den ändert nur der Architekt")
    if ziel != auftrag.abnahme[0].ziel:
        if not (wurzel / ziel).is_file():
            return None, None, f"kein neuer Test: {ziel} gibt es nicht"
        bestand = (wurzel / ziel).read_text(encoding="utf-8")
    pruefen, treffer = pruefer(wurzel, ziel, bestand, liste, auftrag.aendern, auftrag.neu, gruen, f["block"], alt)
    zusatz = (frank.app_texte(wurzel, auftrag.aendern + auftrag.lesen)  # Welle S92 (Kit-BL-396)
              + f"=== AKTE ===\nUrsache: Test ({ziel}). {akte['grund']}\n\nFix-Plan:\n{akte['plan']}\n\n"
              f"=== ALTER TEST ===\n{bauauftrag.umzaeunen(alt if bestand is None else bestand, 'python')}\n")
    vorlage = frank.testschreiber(auftrag.aendern) if bestand is None else BESTANDSTEST
    sprache = wege.sprache_aus_dateien(auftrag.aendern)
    if bestand is not None and sprache.name != "python":  # Welle S8c2: Bash; Welle S75c: JavaScript
        vorlage = BESTANDSTEST.replace("eines Python-Projekts", f"eines {sprache.projekt}-Projekts")
    erg, geladen, gruende = None, None, ""
    for runde in range(1, TEST_RUNDEN + 1):
        text = abnahmetest.anfrage_test(wurzel, auftrag, ziel, vorlage, zusatz + gruende)
        modell = bauauftrag.modell_fuer(text)
        if modell is None:
            if erg is None:
                return None, None, f"kein neuer Test: Auftrag zu groß ({bauauftrag.schaetze(text)} Token geschätzt)"
            protokoll.anhaengen(Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen"), art="axel",
                                quelle=f"{auftrag.plan}#test", modell=None, ergebnis="fehler",
                                grund="Auftrag zu groß", exit=0, versuch=erg["versuche"],
                                **{k: erg[k] for k in ("prompt_token", "ausgabe_token", "denk_token", "einlesen_s",
                                                       "erzeugen_s")})
            break
        if modell != geladen:
            sitzung.modell(modell)
            geladen = modell
        erg = abnahmetest.test_schreiben(url, modell, text, aufgabe=auftrag.aufgabe if bestand is None else None,
                                         wurzel=wurzel, neu=auftrag.neu, gegenleser=frank.GEGENLESER, pruefen=pruefen)
        protokoll.anhaengen(Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen"), art="axel",
                            quelle=f"{auftrag.plan}#test", modell=modell, ergebnis="ok" if erg["text"] else "fehler",
                            grund="; ".join(erg["fehler"])[:300], exit=0, versuch=erg["versuche"],
                            **{k: erg[k] for k in ("prompt_token", "ausgabe_token", "denk_token", "einlesen_s",
                                                   "erzeugen_s")})
        if erg["text"]:
            break
        gruende = f"=== GRÜNDE DER RUNDE {runde} ===\n{'; '.join(erg['fehler'])[:600]}\n\n"
    if not erg["text"]:
        return None, None, f"kein neuer Test: {'; '.join(erg['fehler'])[:300]}"
    art = "rot ohne Fix" if bestand is None else "grün ohne Fix"
    mit = "Franks Test war ohne Änderung grün" if gruen else f"grün mit Franks Versuch {treffer['versuch']}"
    return ziel, erg["text"], f"{ziel}: {art}, {mit}"


def ablegen(wurzel, f, akte, bericht_name, zeile, ort=None, test=None):
    """Akte, neuer Test, Status und Franks Plan in einem Commit (K24): Status Fix-Plan liegt vor, bei Ursache Fund
    an Mensch eskaliert, bei Ursache Doppel überholt (Doppel von HM-<n>, AX-<n>) (K29); bei Ursache Test ohne neuen
    Test an Mensch eskaliert, auch nach allen Runden von neuer_test (K32, vorher nur bei einem Abnahmetest einer
    Kaskade, K30), denn Frank lokal ändert nur src/; nur bei Fix-Plan liegt vor schreibt Frank einen vorhandenen Plan
    neu, mit der Akte unter lesen. Scheitert etwas, bleibt der Baum, wie er war. (Nummer der Akte, Status)."""
    wurzel, hm = Path(wurzel), f["hm"]
    nr = nummer(wurzel)
    pfad, plan = f"{frank.AKTEN}/{nr}.md", frank.plan_pfad(hm)
    ohne_test = akte["ursache"] == "Test" and not test
    status = (frank.AN_MENSCH if akte["ursache"] == "Fund" or ohne_test
              else f"überholt (Doppel von {akte['doppel']}, {nr})" if akte["ursache"] == "Doppel" else frank.FIX_PLAN)
    dateien = [frank.BEUTEBUCH] + ([ort] if test else [])
    try:
        (wurzel / pfad).parent.mkdir(parents=True, exist_ok=True)
        (wurzel / pfad).write_text(akte_text(nr, f, akte, bericht_name, zeile), encoding="utf-8", newline="\n")
        if test:
            (wurzel / ort).write_text(test, encoding="utf-8", newline="\n")
        frank._status(wurzel, hm, status)
        if status == frank.FIX_PLAN and (wurzel / plan).is_file():
            dateien.append(plan)
            neu = frank.fund((wurzel / frank.BEUTEBUCH).read_text(encoding="utf-8"), hm)
            (wurzel / plan).write_text(frank.plan_text(neu, *frank.pruefe(neu, wurzel), wurzel), encoding="utf-8",
                                       newline="\n")
        bausteine.committe(wurzel, [pfad] + dateien,
                           f"docs(akte): {nr} zu {hm} — Ursache {akte['ursache']}, {status}")
    except BaseException:
        for p in dateien:
            bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", p)
        (wurzel / pfad).unlink(missing_ok=True)
        raise
    return nr, status


DOPPEL_HOECHSTENS = 5

AXEL_GRUEN = """Du bist Axel, der Forensiker eines Python-Projekts. Franks Reproducer-Test zu einem Fund ist schon
ohne Änderung grün. Unten stehen der Fund, Franks Meldung, der Test, erledigte Funde an denselben Dateien und die
Dateien, wie sie jetzt sind. Finde heraus, warum der Test grün ist: Hat ein anderer Fund den Fehler schon behoben,
prüft der Test die Erwartung nicht, oder widerspricht die Erwartung dem Code mit Absicht?"""

REGELN_GRUEN = """Regeln:
- Doppel heißt: Einer der erledigten Funde unten hat denselben Fehler behoben, der Code hält die Erwartung heute.
  Nenne ihn als HM-<n>.
- Test heißt: Der Test prüft die Erwartung nicht oder am falschen Ort, der Fehler steckt noch im Code. Nenne die
  Datei unter tests/.
- Fund heißt: Die Erwartung widerspricht dem Code mit Absicht oder einer anderen Zusage; dann entscheidet der Mensch.
- Antworte nur mit diesen drei Abschnitten, ohne Text davor oder danach und ohne weitere Überschriften:
### Ursache
Doppel HM-<n>, Test tests/<datei>.py oder Fund, dann ein bis drei Sätze, warum
### Warum Franks Versuche scheiterten
Der Test war ohne Änderung grün, dann ein Satz, warum
### Fix-Plan
1. <Schritt, so genau, dass Frank ihn umsetzen kann; bei Doppel: nichts zu ändern>"""


def _code_endungen(stack="python"):
    """Die Endungen der Dateien unter src/, die Axel liest: eine je Sprache aus wege.SPRACHEN, wie in frank.pruefe
    seit Welle S8c2 (Welle S20, BL-436: bis dahin nahm Axel auf dem Weg K29 nur .py); seit Welle S75c dazu Seite und
    Stil eines Projekts in JavaScript (wege.endungen)."""
    return wege.endungen(stack)


def doppel_kandidaten(text, f, hoechstens=DOPPEL_HOECHSTENS, stack="python"):
    """Die Funde aus dem Beutebuch text, von denen f ein Doppel sein kann (K29, Lücke aus K28): Status beginnt mit
    erledigt, mindestens eine Datei unter src/ mit einer Endung aus _code_endungen in Backticks gemeinsam mit f, ohne
    f selbst; die mit der höchsten Nummer zuerst, höchstens hoechstens. Liste von frank.fund; ein Fund, den frank.fund
    nicht liest, fehlt. Bis Welle S20 nur src/….py: In einem Projekt in Bash gab es nie einen Kandidaten, und jedes
    Doppel ging an den Menschen (BL-436)."""
    eigene = {p for p in f["dateien"] if p.startswith("src/") and p.endswith(_code_endungen(stack))}
    nummern = []
    for zeile in text.replace("\r\n", "\n").split("\n"):
        m = frank._KOPF.match(zeile)
        if m and m.group(1) != f["hm"] and m.group(1) not in nummern:
            nummern.append(m.group(1))
    kandidaten = []
    for hm in sorted(nummern, key=lambda n: int(n[3:]), reverse=True):
        try:
            g = frank.fund(text, hm)
        except frank.FrankFalsch:
            continue
        if (g["status"] or "").startswith("erledigt") and eigene & set(g["dateien"]):
            kandidaten.append(g)
            if len(kandidaten) >= hoechstens:
                break
    return kandidaten


def anfrage_gruen(f, meldung, ziel, test, kandidaten, inhalte):
    """Der Auftrag an Axel, wenn Franks Test ohne Änderung grün ist (K29): Rolle, Regeln, Fund, Franks Meldung, der
    Test, je Fund aus kandidaten Kopf und Block (sonst keine), die Dateien. Seit Welle S20 (BL-436) wie anfrage: der
    erste Satz nennt die Sprache der Dateien, jede Datei steht im Zaun ihrer Sprache; der Test bleibt Python."""
    sprache = wege.sprache_aus_dateien(list(inhalte))
    erledigt = "\n\n".join(f"### {k['hm']} — {k['titel']}\n{k['block']}" for k in kandidaten) or "keine"
    teile = [AXEL_GRUEN.replace("eines Python-Projekts", f"eines {sprache.projekt}-Projekts"), REGELN_GRUEN,
             fund_text(f), "=== FRANKS MELDUNG ===\n" + (meldung.strip() or "-"),
             f"=== TEST {ziel} ===\n" + (bauauftrag.umzaeunen(test, "python") if test else "keiner"),
             "=== ERLEDIGTE FUNDE AN DENSELBEN DATEIEN ===\n" + erledigt,
             "=== DATEIEN ===\n" + "".join(
                 f"--- {pfad} ---\n{bauauftrag.umzaeunen(inhalt, wege.zaun(pfad))}\n"
                 for pfad, inhalt in inhalte.items())]
    return "\n\n".join(teile) + "\n"


def _ohne_geschuetzten_test(wurzel, url, modell, text, notizen, plan, hm, akte):
    """Welle S88 (Kit-BL-614): die Akte, wenn sie keinen Abnahmetest als Ursache nennt, der wörtlich prüft, was der
    Auftrag des Menschen verlangt (zusagen.geschuetzt). Sonst fragt Axel noch einmal, mit dem Grund (Quelle
    <plan>#akte-2); bleibt er dabei, oder ist die Antwort nicht in Form, gilt zusagen.akte_fund: Ursache Fund. Im Feld
    (Kaskade 2) nannte er so einen Test, und das Kit schlug vor, ihn umzuschreiben."""
    texte = zusagen.geschuetzt(wurzel, hm, akte["test"]) if akte["test"] else []
    if not texte:
        return akte
    noch_einmal, neu = text + zusagen.nicht_erlaubt(akte["test"], texte), None
    if bauauftrag.modell_fuer(noch_einmal) == modell:
        runde = sweep.suche(url, modell, noch_einmal)
        for i, (erg, grund, sekunden) in enumerate(runde, 1):
            protokoll.anhaengen(notizen, art="axel", quelle=f"{plan}#akte-2", modell=modell,
                                ergebnis="fehler" if grund else "ok", grund=grund, exit=0, sekunden=sekunden,
                                versuch=i, **_zahlen(erg))
        erg, grund, _ = runde[-1]
        try:
            neu = None if grund else lies_akte(erg.text)
        except FormFalsch:
            neu = None
    if neu and neu["ursache"] != "Doppel" and not (neu["test"] and zusagen.geschuetzt(wurzel, hm, neu["test"])):
        return neu
    return lies_akte(zusagen.akte_fund(akte["test"], texte))


def ermittle(wurzel, hm):
    """Ein Fall (K24): Fund, Franks Plan, Meldung und Versuche lesen, Axel fragen, neuer Test, ablegen.
    (Exit-Code, Meldung); Exit 7 (K25): keine Akte, an den Menschen: auch in Teilen ohne Antwort oder zu groß, oder
    nach einer zweiten Frage (_noch_einmal) nicht in Form; die Antwort steht unter <Notizordner>/axel/. Bis Welle S98
    (Kit-BL-697) hielten ein zu großer Fall (Exit 3) und eine Antwort nicht in Form (Exit 6) den ganzen Lauf an.
    Ist Franks Test ohne Änderung grün (frank.ohne_fix_gruen), fragt Axel mit anfrage_gruen nach Doppel, Test oder
    Fund, ohne Teile; ein Doppel muss einer der doppel_kandidaten sein, sonst ist die Akte nicht in Form (K29, Lücke
    aus K28). Machte Franks Fix Abnahmetests rot, sieht Axel sie und den Auftrag dazu (zusagen.abschnitt), und keiner
    davon gilt als Ursache, der wörtlich den Auftrag prüft (_ohne_geschuetzten_test; Welle S88, Kit-BL-614)."""
    wurzel = Path(wurzel)
    if bausteine.unsauber(wurzel):
        raise AxelFalsch("Baum nicht sauber: erst committen oder aufräumen")
    if not frank.WERKZEUG.is_file():
        raise AxelFalsch(f"Werkzeug fehlt: {frank.WERKZEUG}")
    try:
        f = frank.fund((wurzel / frank.BEUTEBUCH).read_text(encoding="utf-8"), hm)
        plan = frank.plan_pfad(hm)
        auftrag = bauauftrag.lies(wurzel, plan, 1) if (wurzel / plan).is_file() else None
    except (OSError, UnicodeDecodeError, frank.FrankFalsch, bauauftrag.AuftragFalsch) as e:
        raise AxelFalsch(f"{hm}: {e}") from None
    if f["status"] != frank.AN_AXEL:
        raise AxelFalsch(f"{hm}: Status ist {f['status']}, nicht {frank.AN_AXEL}")
    notizen = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen")
    stack = wege.stack_oder_python(wurzel)  # Welle S75c: in JavaScript auch Seite und Stil
    aendern = auftrag.aendern if auftrag else [p for p in f["dateien"] if p.startswith("src/")
                                              and p.endswith(_code_endungen(stack)) and (wurzel / p).is_file()]
    ziel = auftrag.abnahme[0].ziel if auftrag else (f["reproducer"] or "-")
    quelle = wurzel / auftrag.abnahme[0].quelle if auftrag else None
    alt = quelle.read_text(encoding="utf-8") if quelle and quelle.is_file() else ""
    pfad, notiz = bericht(hm), notizen / "axel" / f"{hm.lower()}.md"
    liste = versuche(pfad.read_text(encoding="utf-8")) if pfad else []
    meldung = notiz.read_text(encoding="utf-8") if notiz.is_file() else ""
    inhalte = {p: (wurzel / p).read_text(encoding="utf-8") for p in aendern}
    fehlend = fehlende_namen(wurzel, alt)
    gruen = auftrag is not None and frank.ohne_fix_gruen(wurzel, hm, f["reproducer"]) is not None
    buch = (wurzel / frank.BEUTEBUCH).read_text(encoding="utf-8") if gruen else ""
    # Welle S75c: den Stack nur, wo er die Endungen ändert (wege.GANZE); Feldtests ersetzen doppel_kandidaten mit zwei
    # Argumenten
    kandidaten = ([] if not gruen else doppel_kandidaten(buch, f, stack=stack) if stack in wege.GANZE
                  else doppel_kandidaten(buch, f))
    if gruen:  # Welle S24 (BL-442): Ein Doppel, das sich beweisen lässt, braucht kein Modell und keinen Menschen
        b = doppel.beweis(wurzel, hm)
        if b and b["von"]:
            akte = lies_akte(doppel.akte_text(b))
            protokoll.anhaengen(notizen, art="axel", quelle=f"{plan}#akte", modell=None, ergebnis="ok",
                                grund=f"Doppel von {b['von']} bewiesen, Fix {b['fix']}, ohne Modell", exit=0,
                                versuch=0)
            nr, status = ablegen(wurzel, f, akte, pfad.name if pfad else "ohne Bericht",
                                 "kein neuer Test: ein Doppel, bewiesen vom Kit (Kit-BL-442)")
            return 0, (f"{hm}: Akte {nr}, Ursache Doppel ({b['von']}), bewiesen ohne Modell: Franks Test rot beim "
                       f"Auftrag {b['auftrag']}, grün seit {b['fix']}; Status {status}")
    zusatz = "" if gruen else zusagen.abschnitt(wurzel, meldung, aendern, f)  # Welle S88 (Kit-BL-614)
    if zusatz:  # ob jemand am Programm etwas merkt, zeigt erst, wer die Dateien benutzt
        zusatz += sweep.rufer(wurzel, inhalte)
    text = (anfrage_gruen(f, meldung, ziel, alt, kandidaten, inhalte) if gruen
            else anfrage(f, meldung, ziel, alt, liste, inhalte, fehlend) + zusatz)
    modell, texte = bauauftrag.modell_fuer(text), []
    zu_gross = modell is None
    if zu_gross:  # Welle S98 (Kit-BL-697): in Teilen; passt auch einer davon nicht, entscheidet der Mensch
        grund = f"Auftrag zu groß, {bauauftrag.schaetze(text)} Token geschätzt"
        texte = [] if gruen else [t + zusatz for t in teiltexte(f, meldung, ziel, alt, liste, inhalte, fehlend)]
        modell = bauauftrag.modell_fuer(max(texte, key=bauauftrag.schaetze)) if texte else None
        if modell is None:
            return 7, f"{hm}: keine Akte ({grund}, auch in Teilen), an den Menschen, der Status bleibt {frank.AN_AXEL}"
        text = texte[0]
    url = os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL
    with openrouter.sitzung(url) as sitzung:
        laden_s = sitzung.modell(modell)
        runde = [] if zu_gross else sweep.suche(url, modell, text)
        for i, (erg, grund, sekunden) in enumerate(runde, 1):
            protokoll.anhaengen(notizen, art="axel", quelle=f"{plan}#akte", modell=modell,
                                ergebnis="fehler" if grund else "ok", grund=grund, exit=0, sekunden=sekunden,
                                laden_s=laden_s if i == 1 else None, versuch=i, **_zahlen(erg))
        erg = runde[-1][0] if runde else None
        if grund and (erg is not None or zu_gross) and not gruen:
            rohtext = erg.text if erg is not None else ""
            texte = texte or [t + zusatz for t in teiltexte(f, meldung, ziel, alt, liste, inhalte, fehlend)]
            erg, grund = _teile(url, modell, texte, notizen, plan, grund)
            if erg is None:
                ablage = notizen / "axel" / f"{hm.lower()}-antwort.md"
                ablage.parent.mkdir(parents=True, exist_ok=True)
                ablage.write_text(rohtext, encoding="utf-8", newline="\n")
                return 7, f"{hm}: keine Akte ({grund}); Antwort unter {ablage}, an den Menschen, der Status bleibt {frank.AN_AXEL}"
        try:
            akte = None if grund else _akte(erg.text, kandidaten)
        except FormFalsch as e:
            erg, akte, grund = _noch_einmal(url, modell, text, erg, f"Antwort nicht in Form: {e}", kandidaten, notizen,
                                            plan)
        if akte is None:
            ablage = notizen / "axel" / f"{hm.lower()}-antwort.md"
            ablage.parent.mkdir(parents=True, exist_ok=True)
            ablage.write_text(erg.text if erg is not None else "", encoding="utf-8", newline="\n")
            return 7, (f"{hm}: keine Akte ({grund}); Antwort unter {ablage}, an den Menschen, der Status bleibt "
                       f"{frank.AN_AXEL}")
        if not gruen:
            akte = _ohne_geschuetzten_test(wurzel, url, modell, text, notizen, plan, hm, akte)
        neu_ziel, test, zeile = neuer_test(wurzel, url, sitzung, f, auftrag, akte, alt, liste, gruen)
    ort = None
    if test:
        ort = auftrag.abnahme[0].quelle if neu_ziel == auftrag.abnahme[0].ziel else neu_ziel
    nr, status = ablegen(wurzel, f, akte, pfad.name if pfad else "ohne Bericht", zeile, ort, test)
    return 0, f"{hm}: Akte {nr}, Ursache {akte['ursache']}; {zeile}; Status {status}"


def axel(wurzel, hm=None):
    """Ein Fall oder alle mit Status an Axel übergeben nacheinander (K24); am Ende nennt die Zeile offen: jeden Fall
    ohne Akte. Fehler von LM Studio und Strg+C halten an. (Exit-Code, Meldung)."""
    wurzel = Path(wurzel)
    if hm is not None:
        return ermittle(wurzel, hm.strip().upper())
    try:
        liste = frank.offene((wurzel / frank.BEUTEBUCH).read_text(encoding="utf-8"), (frank.AN_AXEL,))
    except (OSError, UnicodeDecodeError) as e:
        raise AxelFalsch(f"{frank.BEUTEBUCH} nicht lesbar: {e}") from None
    if not liste:
        return 0, f"nichts zu tun: kein Fund mit Status {frank.AN_AXEL}"
    meldungen, offen, ergebnis = [], [], 0
    for fall in liste:
        try:
            code, meldung = ermittle(wurzel, fall)
        except AxelFalsch as e:
            code, meldung = 3, str(e)
        meldungen.append(meldung)
        if code != 0:
            offen.append(fall)
            ergebnis = ergebnis or code
    if offen:
        meldungen.append(f"offen: {', '.join(offen)}")
    return ergebnis, "\n".join(meldungen)
