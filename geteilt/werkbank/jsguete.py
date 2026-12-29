"""Die Mindestqualität für JavaScript (Skizze H, Welle S75e, Kit-BL-395): feste Regeln der Werkbank, ohne npm.

Für Bash prüft der Bau mit shellcheck, für Python mit ruff (Welle S9c, guete.py). Für JavaScript liegt ohne npm kein
solches Werkzeug auf der Maschine; die Werkbank prüft darum selbst, mit den Regeln, die die Karten unter wissen/js/
und die Vorgabe des Planers nennen. Gelesen wird die Maske von jsteile: Zeichenketten, Vorlagen, Kommentare und
reguläre Ausdrücke zählen nicht. Aufruf wie ein Werkzeug: python3 jsguete.py <datei.js> …; je Befund eine Zeile
<datei>:<zeile>:<spalte>: <Regel> <Meldung>, Exit 1 mit Befund, sonst 0. Eine Datei, die sich nicht lexen lässt, hat
keinen Befund: Den Syntaxfehler meldet node --check vorher.
"""
import re
import sys
from pathlib import Path

import jsteile
import kitpfade

# (Regel, Muster in der Maske, Meldung); ein Muster mit der Gruppe stelle meldet deren Anfang
REGELN = (
    ("JS01", re.compile(r"(?<![\w$.])var\s+[\w$\[{]"), "var: nimm const oder let"),
    ("JS02", re.compile(r"(?<![=!<>])(?P<stelle>==|!=)(?!=)"), "== und != wandeln um: nimm === und !=="),
    ("JS04", re.compile(r"(?<![\w$])document\s*\.\s*write(?:ln)?\s*\("), "document.write: baue Elemente mit "
                                                                          "createElement"),
    ("JS05", re.compile(r"(?<![\w$.])eval\s*\(|(?<![\w$.])new\s+Function\s*\("), "eval und new Function führen "
                                                                                "Text als Code aus"),
    ("JS06", re.compile(r"(?<![\w$.])catch\s*(?:\([^()]*\))?\s*\{\s*\}"), "leeres catch: der Fehler verschwindet; "
                                                                         "wirf ihn weiter oder zeig ihn"),
    ("JS09", re.compile(r"(?<![\w$.])debugger(?![\w$])"), "debugger bleibt nicht im Code"),
    ("JS10", re.compile(r"(?<![\w$.])require\s*\(|(?<![\w$.])module\s*\.\s*exports(?![\w$])"),
     "CommonJS: nimm import und export"),
)
# Welle S106 (Kit-BL-726): Für die besten fünf Spiele stand im Entwurf catch { return []; } um JSON.parse. Ist der Text
# im Browser nicht lesbar, beginnt das Spiel still mit einer leeren Liste, und der nächste Sieg überschreibt die alte
_STILL = re.compile(r"(?<![\w$.])catch\s*(?:\([^()]*\))?\s*\{(?P<rumpf>(?:[^{}]|\{[^{}]*\})*)\}")
_HTML = re.compile(r"\.\s*(?:inner|outer)HTML\s*(?P<op>\+?=)(?!=)|\.\s*insertAdjacentHTML\s*\(")
_LEER = re.compile(r"\s*(?:\"\"|''|``)\s*(?:;|\)|,|$)", re.M)
_THROW = re.compile(r"(?<![\w$.])throw(?![\w$])")
_IMPORT = re.compile(r"(?<![\w$.])(?:import|export)\b[^;]*?\bfrom\s*(?P<q>[\"'])(?P<pfad>[^\"'\n]*)(?P=q)"
                     r"|(?<![\w$.])import\s*\(?\s*(?P<q2>[\"'])(?P<pfad2>[^\"'\n]*)(?P=q2)")


def _stelle(text, i):
    """(Zeile, Spalte) ab 1 zur Stelle i."""
    zeile = text.count("\n", 0, i) + 1
    return zeile, i - (text.rfind("\n", 0, i) + 1) + 1


def _still_verloren(text, maske):
    """Die Stellen jedes catch, das in einem Teil des Moduls steht, der aus localStorage liest, und weder etwas wirft
    noch etwas ruft oder setzt (Welle S106, Kit-BL-726)."""
    try:
        alle = jsteile.teile(text)
    except jsteile.TeilFalsch:
        return []
    raus, zeile, zeilen = [], 0, [0]
    for z in maske.split("\n"):
        zeilen.append(zeilen[-1] + len(z) + 1)
    for t in alle:
        von, zeile = zeilen[zeile], min(zeile + len(t.zeilen), len(zeilen) - 1)
        stueck = maske[von:zeilen[zeile]]
        if re.search(r"(?<![\w$])localStorage\s*\.\s*getItem\s*\(", stueck):
            raus += [von + m.start() for m in _STILL.finditer(stueck)
                     if m.group("rumpf").strip() and not re.search(r"(?<![\w$.])throw(?![\w$])|\(|(?<![=!<>])=(?!=)",
                                                                   m.group("rumpf"))]
    return raus


def befunde(text):
    """Die Befunde eines Moduls als (Zeile, Spalte, Regel, Meldung), nach Zeile und Spalte; keine, wenn es sich nicht
    lexen lässt."""
    text = text.replace("\r\n", "\n")
    try:
        maske, _ = jsteile._lex(text)
    except jsteile.TeilFalsch:
        return []
    raus = []
    for regel, muster, meldung in REGELN:
        for m in muster.finditer(maske):
            raus.append((*_stelle(text, m.start("stelle") if "stelle" in m.groupdict() else m.start()), regel,
                         meldung))
    for stelle in _still_verloren(text, maske):
        raus.append((*_stelle(text, stelle), "JS11", "catch macht still weiter, und das nächste Speichern überschreibt, "
                                                     "was der Mensch hatte: Heb den Text unter einem zweiten Schlüssel "
                                                     "auf und wirf new Error(…), den die Seite zeigt (Karte speicher)"))
    for m in _HTML.finditer(maske):
        if m.group("op") == "=" and _LEER.match(text, m.end()):
            continue  # innerHTML = "" leert nur
        raus.append((*_stelle(text, m.start() + 1), "JS03", "HTML aus Text: baue Elemente mit createElement und "
                                                            "textContent"))
    for m in _THROW.finditer(maske):
        if re.match(r"\s*[\"'`]", text[m.end():]):
            raus.append((*_stelle(text, m.start()), "JS07", "throw mit Text: wirf new Error(…) oder einen Fehler "
                                                            "wie RangeError"))
    for m in _IMPORT.finditer(text):
        if maske[m.start()] == " ":
            continue  # in einer Zeichenkette oder einem Kommentar
        pfad = m.group("pfad") if m.group("pfad") is not None else m.group("pfad2")
        if pfad.startswith(("./", "../")) and not pfad.endswith((".js", ".mjs")):
            raus.append((*_stelle(text, m.start()), "JS08", f"import ohne .js ({pfad}): Browser und Node finden die "
                                                            "Datei nicht"))
    return sorted(set(raus))


def main(argv=None):
    """Prüft jede Datei aus argv; Exit 1 mit Befund, 0 ohne, 2 ohne Datei."""
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("Aufruf: jsguete.py <datei.js> …", file=sys.stderr)
        return 2
    gefunden = False
    for name in argv:
        try:
            text = Path(name).read_text(encoding="utf-8-sig", errors="replace")
        except OSError as e:
            print(f"jsguete: {name}: {e.strerror}", file=sys.stderr)
            return 2
        for zeile, spalte, regel, meldung in befunde(text):
            print(f"{name}:{zeile}:{spalte}: {regel} {meldung}")
            gefunden = True
    return 1 if gefunden else 0


if __name__ == "__main__":
    kitpfade.ausgabe_utf8()
    sys.exit(main())
