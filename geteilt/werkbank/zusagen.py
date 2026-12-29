"""Welle S88 (Kit-BL-613, Kit-BL-614): Was ein Abnahmetest wörtlich aus dem Auftrag des Menschen prüft, geht vor einem
Fund.

DER ANLASS (2026-12-26, Kaskade 2 in `Feld N`)
    Marv verlangte von einer Funktion, eine Eingabe abzulehnen; laut Auftrag lehnt sie eine andere ab, mit einer
    Meldung, die dort wörtlich steht. Franks Fix dafür machte zwei Abnahmetests rot, und das Kit nahm ihn zurück: so
    weit richtig. Axel sah aber weder diese Tests noch den Auftrag und nannte einen von ihnen als Ursache, und stand
    riet dem Berater darauf den Weg aus Welle S70: „A (empfohlen) — der Frank-Fix passt ihn an“. Der Berater trug das
    vor, dazu das Verhalten des zurückgenommenen Fixes, als zeigte es das Programm heute. Der Mensch wählte A; gefahren
    wurde es nicht. Der Fix hätte einen richtigen Test umgeschrieben, damit das Programm dem Auftrag widerspricht.

WAS DAS MODUL BEANTWORTET, ohne Modell
    gebrochen: Welche Abnahmetests machte Franks letzter Fix zu einem Fund rot, die wörtlich etwas aus dem Auftrag
        prüfen? Gelesen werden Franks Meldung (<Notizordner>/axel/<hm>.md), der Fall im Test und die Texte in „…“ aus
        der Schnittstelle des Auftrags (selbstpruefung.wortlaut).
    geschuetzt: Darf ein Fix den Test anpassen? Nicht, wenn er so einen Text prüft; doch, wenn er nachweislich einen
        Fehler festschreibt (dienstfelder.erfundene_felder, die Entscheidung des Owners zu Welle S70).
    widerspricht: Widerspricht der Fund dem Auftrag, oder war nur der Fix schlecht?
    hinweis: der Satz für den Berater, mit der Frage an den Menschen und dem einen Befehl dazu.
    abschnitt: was Axel davon sieht.

WAS DER MENSCH SELBST MELDET (Welle S116, Kit-BL-743)
    Der Mensch meldete ein falsches Datum in einer Zeile, die der Auftrag so nennt: „… wird {alter} am {TT.MM.JJJJ}.“
    Der Abnahmetest schrieb das falsche fest. Axel nannte ihn richtig als Ursache; das Kit ließ es nicht gelten, weil
    der Test die Zeile aus dem Auftrag prüft, und der Berater empfahl, das falsche Datum so zu lassen. Welches Datum
    dort steht, sagt der Platzhalter aber nicht. Darum gilt ein Text nicht als Schutz, wenn der Mensch den Fund selbst
    meldete und denselben Text mit einem anderen Wert erwartet (offen).
"""
import ast
import os
import re
from pathlib import Path

import bauauftrag
import dienstfelder
import frank
import kitpfade
import selbstpruefung

_ROT = re.compile(r"^(?:FAILED|ERROR) ([^\s:]+\.py)(?:::([\w-]+))?", re.MULTILINE)
_KASKADE = re.compile(r"(?:team|ralph)-kaskade-(\d+)-")
ZURUECKGENOMMEN = "volle Suite nach dem Fix rot"
ZEICHEN_JE_PUNKT = 1500  # je Punkt der Schnittstelle in Axels Anfrage


def rote(ausgabe):
    """Die roten Fälle einer Ausgabe von pytest (Zeilen FAILED und ERROR) als (Datei, Fall oder None), jeder einmal, in
    ihrer Folge."""
    return list(dict.fromkeys((m.group(1), m.group(2)) for m in _ROT.finditer(ausgabe)))


def auftraege(wurzel, datei):
    """Die Aufträge, aus denen ein Text im Test datei stammen kann: der seiner Kaskade (axel.kaskaden_abnahme) und die
    der späteren, denn plan passt einen vorhandenen Test an; der neueste zuerst, relativ zur Wurzel. Leer, wenn datei
    kein Abnahmetest einer Kaskade ist."""
    import axel  # spät: axel nutzt dieses Modul
    vorlage = axel.kaskaden_abnahme(wurzel, datei)
    m = _KASKADE.search(vorlage or "")
    if not m:
        return []
    ab, ordner, treffer = int(m.group(1)), Path(wurzel) / kitpfade.planordner(), []
    for pfad in ordner.glob("*-kaskade-*/auftrag.md"):
        k = _KASKADE.match(pfad.parent.name)
        if k and int(k.group(1)) >= ab:
            treffer.append((int(k.group(1)), pfad.relative_to(wurzel).as_posix()))
    return [p for _, p in sorted(treffer, reverse=True)]


def _muster(text):
    """Ein Text in „…“ aus dem Auftrag als Muster: Leerraum beliebig, jeder Platzhalter ({name}, <name>) ein Wert, an
    den Rändern keine angeschnittenen Wörter. None, wenn ohne Platzhalter keine drei Buchstaben oder Ziffern bleiben."""
    teile = selbstpruefung.PLATZHALTER.split(text)
    if sum(c.isalnum() for t in teile for c in t) < 3:
        return None
    kern = ".+?".join(r"\s+".join(re.escape(w) for w in re.split(r"\s+", t)) for t in teile)
    vorn = r"(?<!\w)" if text[:1].isalnum() else ""
    hinten = r"(?!\w)" if text[-1:].isalnum() else ""
    return re.compile(vorn + kern + hinten, re.DOTALL)


def _fall(baum, name):
    return next((k for k in ast.walk(baum) if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef))
                 and k.name == name), None)


def _gepruefte_texte(baum, fall):
    """Die Texte, die der Fall prüft: Zeichenketten in assert und in match= (pytest.raises), auch über einen Namen, der
    in der Datei oder im Fall ein Text ist. Was der Fall nur eingibt, zählt nicht."""
    namen = {}
    for k in ast.walk(baum):
        if isinstance(k, ast.Assign) and isinstance(k.value, ast.Constant) and isinstance(k.value.value, str):
            namen.update({z.id: k.value.value for z in k.targets if isinstance(z, ast.Name)})
    stellen = [k for k in ast.walk(fall) if isinstance(k, ast.Assert)]
    stellen += [k.value for k in ast.walk(fall) if isinstance(k, ast.keyword) and k.arg == "match"]
    texte = []
    for stelle in stellen:
        for k in ast.walk(stelle):
            if isinstance(k, ast.Constant) and isinstance(k.value, str):
                texte.append(k.value)
            elif isinstance(k, ast.Name) and k.id in namen:
                texte.append(namen[k.id])
    # match= ist ein regulärer Ausdruck: dort steht „2 kg \(brutto\)“ für „2 kg (brutto)“
    return texte + [re.sub(r"\\(.)", r"\1", t) for t in texte if "\\" in t]


def zitate(wurzel, datei, faelle=None, inhalt=None):
    """Was der Test datei wörtlich aus dem Auftrag prüft: Liste (Fall, Text, Auftrag), je Fall und Text einmal, der
    neueste Auftrag gilt. faelle beschränkt auf diese Fälle, ohne gelten alle test_-Funktionen; inhalt ist eine andere
    Fassung der Datei. Leer, wenn die Datei kein Abnahmetest einer Kaskade, nicht lesbar oder kein Python ist."""
    wurzel = Path(wurzel)
    quellen = auftraege(wurzel, datei)
    if not quellen:
        return []
    try:
        baum = ast.parse((wurzel / datei).read_text(encoding="utf-8") if inhalt is None else inhalt)
    except (OSError, UnicodeDecodeError, SyntaxError):
        return []
    stuecke = []
    for auftrag in quellen:
        text = (wurzel / auftrag).read_text(encoding="utf-8", errors="replace")
        for _, stueck in selbstpruefung.wortlaut(text):
            muster = _muster(stueck)
            if muster and stueck not in [s for s, _, _ in stuecke]:
                stuecke.append((stueck, muster, auftrag))
    if faelle is None:
        faelle = [k.name for k in ast.walk(baum) if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef))
                  and k.name.startswith("test_")]
    treffer = []
    for name in faelle:
        fall = _fall(baum, name)
        texte = _gepruefte_texte(baum, fall) if fall else []
        treffer += [(name, stueck, auftrag) for stueck, muster, auftrag in stuecke
                    if any(muster.search(t) for t in texte)]
    return treffer


def verloren(wurzel, datei, alt, neu):
    """Die Texte aus dem Auftrag, die der Test datei in der Fassung alt prüft und in der Fassung neu in demselben Fall
    nicht mehr, jeder einmal (Welle S116, Kit-BL-743). Ein anderer Wert am Platzhalter ist kein Verlust."""
    noch = {(fall, text) for fall, text, _ in zitate(wurzel, datei, None, neu)}
    return list(dict.fromkeys(text for fall, text, _ in zitate(wurzel, datei, None, alt) if (fall, text) not in noch))


def _fund(wurzel, hm):
    """Der Fund hm im Beutebuch (frank.fund), oder None."""
    try:
        return frank.fund((Path(wurzel) / frank.BEUTEBUCH).read_text(encoding="utf-8"), hm)
    except (OSError, UnicodeDecodeError, frank.FrankFalsch):
        return None


def vom_menschen(f):
    """Hat der Mensch den Fund f selbst gemeldet (Zeile Angreifer: Mensch)? Einen Fund aus einer Zeile Rot: machte das
    Kit aus einem roten Test, er zählt nicht."""
    import frankfix  # spät: frankfix nutzt dieses Modul
    return bool(f and re.search(r"^-\s+\*\*Angreifer\*\*:\s*Mensch\b", f["block"], re.MULTILINE)
                and f"({frankfix.ROT} " not in f["block"])


def offen(f, text):
    """Lässt der Auftrag mit diesem Text offen, was der Mensch mit dem Fund f meldet? Ja, wenn er ihn selbst meldete und
    seine Erwartung denselben Text zeigt, mit seinem Wert an der Stelle eines Platzhalters: Den Wert legt der Auftrag
    dort nicht fest, also widerspricht ihm der Fund nicht (Welle S116, Kit-BL-743)."""
    if not selbstpruefung.PLATZHALTER.search(text) or not vom_menschen(f):
        return False
    erwartung = re.search(r"^-\s+\*\*Erwartung\*\*:(.*(?:\n[ \t]+.*)*)", f["block"], re.MULTILINE)
    muster = _muster(text)
    return bool(erwartung and muster and muster.search(erwartung.group(1)))


def _offene_faelle(f, treffer):
    """Die Fälle aus zitate, die an einem offenen Text hängen (offen): Um sie geht es dem Menschen."""
    return {fall for fall, text, _ in treffer if offen(f, text)}


def meldung(wurzel, hm):
    """Franks letzte Meldung zum Fund hm (<Notizordner>/axel/<hm>.md, frank.behebe), wenn sie sagt, dass die volle Suite
    nach seinem Fix rot war und er zurückgenommen ist; sonst leer. Ein relativer Notizordner gilt ab der Wurzel."""
    pfad = Path(wurzel) / (os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "axel" / f"{hm.lower()}.md"
    try:
        text = pfad.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    return text if ZURUECKGENOMMEN in text else ""


def _erfunden(wurzel, datei):
    """Antwortet die Attrappe im Test mit Feldern, die der Dienst nie schickt? Dann schreibt er nachweislich einen Fehler
    fest (Welle S70, Kit-BL-567)."""
    try:
        return bool(dienstfelder.erfundene_felder((Path(wurzel) / datei).read_text(encoding="utf-8"), wurzel))
    except (OSError, UnicodeDecodeError):
        return False


def gebrochen(wurzel, hm):
    """Die Abnahmetests, die Franks letzter, zurückgenommener Fix zum Fund hm rot machte und die wörtlich etwas aus dem
    Auftrag prüfen: Liste (Datei, Fall, Text, Auftrag). Ohne Meldung, oder wenn der Test nachweislich einen Fehler
    festschreibt, leer; ohne die Fälle, in denen der Auftrag offen lässt, was der Mensch meldet (offen)."""
    treffer, f = [], _fund(wurzel, hm)
    for datei, fall in rote(meldung(wurzel, hm)):
        if fall and not _erfunden(wurzel, datei):
            zitiert = zitate(wurzel, datei, [fall])
            if not _offene_faelle(f, zitiert):
                treffer += [(datei, name, text, auftrag) for name, text, auftrag in zitiert]
    return treffer


def _rot_geworden(wurzel, hm):
    """Die Fälle, die Franks Fix zum Fund hm rot machte: aus seiner Meldung, wenn die volle Suite rot war, sonst aus dem
    letzten Bericht von bau. Dort scheitert ein Versuch schon an den Tests der geänderten Dateien (Welle S116,
    Kit-BL-743)."""
    import axel  # spät: axel nutzt dieses Modul
    text = meldung(wurzel, hm)
    if not text:
        pfad = axel.bericht(hm, wurzel)
        text = pfad.read_text(encoding="utf-8", errors="replace") if pfad else ""
    return rote(text)


def geschuetzt(wurzel, hm, datei):
    """Die Texte aus dem Auftrag, wegen derer kein Fix zum Fund hm den Test datei anpasst, jeder einmal; leer, wenn er es
    darf. Gelesen werden die Fälle, die Franks Fix rot machte (_rot_geworden); weiß das niemand, alle Fälle der Datei.
    Ein Fall, in dem der Auftrag offen lässt, was der Mensch meldet, schützt nicht (offen); was der Test sonst aus dem
    Auftrag prüft, bleibt trotzdem darin (testanpassung.pruefen, verloren)."""
    if _erfunden(wurzel, datei):
        return []
    faelle = [fall for d, fall in _rot_geworden(wurzel, hm) if d == datei and fall]
    treffer = zitate(wurzel, datei, faelle or None)
    frei = _offene_faelle(_fund(wurzel, hm), treffer)
    if frei and not faelle:
        return []
    return list(dict.fromkeys(text for fall, text, _ in treffer if fall not in frei))


def in_anfuehrung(texte, hoechstens=3):
    texte = list(dict.fromkeys(texte))
    return ", ".join(f"\u201e{t}\u201c" for t in texte[:hoechstens]) + (" …" if len(texte) > hoechstens else "")


def urteil(wurzel, hm):
    """Axels Urteil in der neuesten Akte zum Fund hm als (Ursache, Testdatei oder leer), etwa ("Fund", ""); ohne Akte
    ("", "")."""
    pfad = frank.akte(wurzel, hm)
    try:
        text = (Path(wurzel) / pfad).read_text(encoding="utf-8", errors="replace") if pfad else ""
    except OSError:
        text = ""
    m = re.search(r"^Ursache: (Code|Test|Fund|Doppel)(?: \(([^)\s]+)\))?", text, re.MULTILINE)
    return (m.group(1), m.group(2) or "") if m else ("", "")


def widerspricht(wurzel, hm):
    """Widerspricht der Fund hm dem Auftrag? Ja, wenn Franks Fix brach, was der Auftrag wörtlich verlangt (gebrochen),
    und Axel den Fund selbst oder einen so geschützten Test als Ursache nennt. Nennt er den Code, war vielleicht nur
    der Fix schlecht: In Kaskade 2 brach der erste Fix zu einem anderen Fund denselben Test, der zweite kam ohne aus."""
    if not gebrochen(wurzel, hm):
        return False
    ursache, datei = urteil(wurzel, hm)
    return ursache == "Fund" or (ursache == "Test" and bool(geschuetzt(wurzel, hm, datei)))


def verwerfen_befehl(hm):
    return f"{kitpfade.PYTHON} team/werkbank/werkbank.py frankfix --verwerfen {hm}"


def hinweis(wurzel, hm):
    """Der Satz für den Berater zu einem Fund hm, der an den Menschen eskaliert ist und dessen letzter Fix etwas brach,
    das der Auftrag wörtlich verlangt: was er dem Menschen sagt, die Frage und der eine Befehl. Widerspricht der Fund
    dem Auftrag (widerspricht), ist nicht weiter verfolgen empfohlen; sonst klärt es die nächste Kaskade. Hat der Mensch
    ihn selbst gemeldet, gilt sein neues Wort: ein neuer Auftrag (Welle S116, Kit-BL-743). Leer in jedem anderen
    Fall."""
    f = _fund(wurzel, hm)
    stellen = gebrochen(wurzel, hm) if f and (f["status"] or "").startswith(frank.AN_MENSCH) else []
    if not stellen:
        return ""
    tests = ", ".join(dict.fromkeys(f"{d}::{n}" for d, n, _, _ in stellen))
    quellen = ", ".join(dict.fromkeys(a for _, _, _, a in stellen))
    satz = (f"Franks Fix für {hm} machte {tests} rot; das Kit hat ihn zurückgenommen, und heute sind sie grün. Sie "
            f"prüfen, was der Auftrag ({quellen}) wörtlich verlangt: {in_anfuehrung(t for _, _, t, _ in stellen)}. ")
    if widerspricht(wurzel, hm) and vom_menschen(f):
        return (f"{satz}Das Programm tut heute also, was der Auftrag sagt, und der Mensch meldet, dass er es anders "
                f"braucht (Kit-BL-743). Kein Frank-Fix passt diese Tests an, und einen zu {hm} fährst du nicht. Sag ihm "
                "in einem Satz, dass es so in seinem Auftrag steht, und frag ihn: A (empfohlen) — das Programm macht es "
                "künftig so, wie er es meldet: ein neuer Auftrag, die nächste Kaskade; B — es bleibt, wie es im Auftrag "
                f"steht. Auf B fährst du selbst: {verwerfen_befehl(hm)}")
    if widerspricht(wurzel, hm):
        return (f"{satz}Das Programm tut heute also, was der Auftrag sagt, und der Fund verlangt etwas anderes "
                f"(Kit-BL-613). Kein Frank-Fix passt diese Tests an, und einen zu {hm} fährst du nicht. Sag dem "
                "Menschen in einem Satz, was das Programm heute tut und dass es so im Auftrag steht, nicht, was es mit "
                f"Franks Fix tat, und frag ihn: A (empfohlen) — {hm} nicht weiter verfolgen; B — das Programm soll es "
                "künftig anders machen, als der Auftrag sagt: ein neuer Auftrag, die nächste Kaskade. Auf A fährst du "
                f"selbst: {verwerfen_befehl(hm)}")
    return (f"{satz}Ob der Fund oder nur der Fix falsch ist, sagt das nicht (Kit-BL-613). Kein Frank-Fix passt diese "
            "Tests an. Sieh nach, was der Mensch heute am Programm davon merkt, am Code oder ausprobiert, wenn das "
            "nichts im Projekt ändert, und sag es ihm in einem Satz. Zeigt es ihm etwas Falsches oder stürzt es ab, "
            f"frag ihn: A (empfohlen) — die nächste Kaskade behebt {hm}, und ihr Auftrag nennt die Texte oben, die "
            "bleiben; B — nicht weiter verfolgen. Merkt er nichts, weil eine andere Stelle den Fall abfängt, ist B "
            f"empfohlen. Auf B fährst du selbst: {verwerfen_befehl(hm)}")


def gemeldet(wurzel, hm):
    """Welle S116 (Kit-BL-743): der Satz für den Berater zu einem Fund hm, den der Mensch selbst meldete und der an ihn
    eskaliert ist; sonst leer. Im Feld empfahl er, den gemeldeten Fehler auf überholt zu setzen, weil Axel „Fund“ sagte:
    Er widerspreche dem Code. Der Mensch hatte ihn am Programm gesehen."""
    f = _fund(wurzel, hm)
    if not f or not (f["status"] or "").startswith(frank.AN_MENSCH) or not vom_menschen(f):
        return ""
    akte = frank.akte(wurzel, hm)
    return (f"{hm} hat der Mensch selbst gemeldet; ein Fehlalarm ist es nicht, was auch in der Akte steht (Kit-BL-743). "
            "Schlag ihm nicht vor, ihn auf überholt zu setzen. Sag ihm in einem Satz, woran der Fix scheiterte"
            + (f" ({akte})" if akte else "") + ", und frag ihn: A (empfohlen) — die nächste Kaskade behebt es, samt den "
            "Tests, die heute etwas anderes verlangen; B — es bleibt, wie es heute ist. Auf B fährst du selbst: "
            f"{verwerfen_befehl(hm)}")


# Welle S92 (Kit-BL-650): Eine Überschrift gilt für alles darunter, ebenso eine Zeile, die eine Datei nennt und mit
# einem Doppelpunkt endet: „### Eingabe (src/oberflaeche/eingabe.dart)“ oder „**Logik** (`src/logik/posten.dart`):“.
_KOPF = re.compile(r"#{3,}\s|(?![-*+]\s|\s|\d+[.)]\s).*[\w-]+/[\w./-]*\.[A-Za-z0-9]+\b.*:\**\s*$")


def _abschnitte(text):
    """Die Schnittstelle im Auftrag als Liste (Kopf, Punkte): je Kopf (_KOPF, nach einer Leerzeile) die Punkte darunter,
    jeder mit den Zeilen, die ihm folgen, auch einem Zaun; vor dem ersten Kopf unter dem Kopf leer."""
    m = re.search(rf"^{re.escape(selbstpruefung.SCHNITTSTELLE)}[^\n]*\n(.*?)(?=^## |\Z)", text,
                  re.MULTILINE | re.DOTALL)
    raus, leer, zaun = [("", [])], True, None
    for zeile in (m.group(1) if m else "").split("\n"):
        punkte, anfang = raus[-1][1], re.match(r"\s*(`{3,})", zeile)
        if zaun is None and leer and _KOPF.match(zeile):
            raus.append((zeile.strip(), []))
        elif punkte and (zaun is not None or not re.match(r"[-*+]\s", zeile)):
            punkte[-1] += "\n" + zeile
        elif zeile.strip():
            punkte.append(zeile)
        zaun = None if zaun and zeile.strip() == zaun else zaun or (anfang.group(1) if anfang else None)
        leer = not zeile.strip()
    return [(kopf, [p.strip() for p in punkte]) for kopf, punkte in raus]


def _punkte(wurzel, auftrag, texte, dateien):
    """Die Punkte der Schnittstelle im Auftrag, die einen der Texte oder eine der Dateien nennen, wörtlich, je bis
    ZEICHEN_JE_PUNKT Zeichen. Nennt eine Überschrift die Datei, gehört alles darunter zu ihr und steht in einem Stück
    da; ein Punkt unter einer anderen trägt sie als ersten Satz (Welle S92, Kit-BL-650)."""
    def nennt(p):
        return (any(" ".join(t.split()) in " ".join(p.split()) for t in texte) or any(f"`{d}`" in p for d in dateien))

    raus = []
    for kopf, punkte in _abschnitte((Path(wurzel) / auftrag).read_text(encoding="utf-8", errors="replace")):
        if any(re.search(rf"(?<![\w./-]){re.escape(d)}(?![\w/-])", kopf) for d in dateien):  # auch ohne Backticks
            raus.append("\n".join([kopf, *(p[:ZEICHEN_JE_PUNKT] for p in punkte)])[:2 * ZEICHEN_JE_PUNKT])
        else:
            raus += [(f"{kopf}\n" if kopf else "") + p[:ZEICHEN_JE_PUNKT] for p in punkte if nennt(p)]
    return raus


def ohne_datei(wurzel, auftrag, zeichen):
    """Die Punkte der Schnittstelle, die keine Datei des Produkts nennen, auch nicht in ihrer Überschrift, wörtlich und
    ganz, zusammen höchstens zeichen lang: Sie gelten für jede. Im Feld stand dort je Menüpunkt, was er tut, „bei „ja“
    löscht es, sonst bleibt der Eintrag“. Die Gegenprobe sah nur die Punkte mit einem Dateinamen und verwarf zweimal
    einen echten Fund: Der Auftrag lege das nicht fest (Welle S115, Kit-BL-741)."""
    src = re.escape(kitpfade.produktivcode().rstrip("/") or ".")
    datei = re.compile(rf"(?<![\w./-]){src}/[\w./-]*\.[A-Za-z0-9]+")
    raus, frei = [], zeichen
    for kopf, punkte in _abschnitte((Path(wurzel) / auftrag).read_text(encoding="utf-8", errors="replace")):
        for p in punkte if not datei.search(kopf) else ():
            # Eine fette Zeile zwischen zwei Listen und den Strich am Ende hängt _abschnitte an den Punkt davor.
            p = re.sub(r"(?:\n+(?:\*\*[^\n]+\*\*:?|-{3,}))+\s*\Z", "", p)
            if re.match(r"[-*+]\s", p) and not datei.search(p) and len(p) <= frei:
                raus.append(p)
                frei -= len(p) + 1
    return raus


def im_ganzen(wurzel, auftrag):
    """Der Satz aus der Zeile Auftrag im Kopf des Auftrags oder Plans, was der Mensch bekommt; leer ohne sie."""
    text = (Path(wurzel) / auftrag).read_text(encoding="utf-8", errors="replace")
    m = re.search(r"^(?:\*\*)?Auftrag:(?:\*\*)?[ \t]*([^\s*].*)$", re.split(r"^## ", text, flags=re.MULTILINE)[0],
                  re.MULTILINE)
    return m.group(1).strip() if m else ""


REGEL = ("Diese Tests schrieb der Architekt aus dem Auftrag des Menschen, und sie gelten: Mit Franks Fix waren sie rot, "
         "darum ist er zurückgenommen; ohne ihn sind sie grün. Nenne keinen von ihnen als Ursache Test. Frag zuerst, "
         "was jemand am Programm merkt, so wie es jetzt ist:\n"
         "- Zeigt es etwas Falsches, stürzt es ab oder verliert es Daten, ist die Ursache Code, und der Fix-Plan nennt "
         "einen Weg, bei dem diese Tests grün bleiben.\n"
         "- Merkt er nichts, weil eine andere Stelle den Fall so behandelt, wie es im Auftrag steht, ist sie Fund, auch "
         "wenn sich der Fund und diese Tests mit einem Umbau zugleich erfüllen ließen. Ebenso, wenn der Fund einem "
         "dieser Tests oder dem Auftrag widerspricht.")


def abschnitt(wurzel, text, dateien=(), f=None):
    """Was Axel zu den Abnahmetests sieht, die Franks Fix rot machte (text ist Franks Meldung): die Regel, je Fall sein
    Code und die Texte aus dem Auftrag, die er wörtlich prüft, dann die Punkte der Schnittstelle dazu und zu dateien.
    Leer, wenn der Fix keinen Abnahmetest einer Kaskade rot machte. Ein Fall, in dem der Auftrag offen lässt, was der
    Mensch mit dem Fund f meldet, fehlt: Für ihn gilt die Regel nicht (offen; Welle S116, Kit-BL-743)."""
    wurzel = Path(wurzel)
    if ZURUECKGENOMMEN not in text:
        return ""
    teile, texte, quellen = [], [], []
    for datei, fall in rote(text):
        eigene = auftraege(wurzel, datei) if fall else []
        if not eigene or _erfunden(wurzel, datei):
            continue
        try:
            quelle = (wurzel / datei).read_text(encoding="utf-8")
            knoten = _fall(ast.parse(quelle), fall)
        except (OSError, UnicodeDecodeError, SyntaxError):
            continue
        if knoten is None:
            continue
        geprueft = zitate(wurzel, datei, [fall])
        if _offene_faelle(f, geprueft):
            continue
        texte += [t for _, t, _ in geprueft]
        quellen += [a for _, _, a in geprueft] or eigene[-1:]
        teile.append(f"--- {datei} ---\n{bauauftrag.umzaeunen(ast.get_source_segment(quelle, knoten), 'python')}"
                     + (f"Wörtlich aus dem Auftrag: {in_anfuehrung(t for _, t, _ in geprueft)}\n" if geprueft else ""))
    if not teile:
        return ""
    punkte = [p for a in dict.fromkeys(quellen) for p in _punkte(wurzel, a, texte, dateien)]
    return (f"\n=== ABNAHMETESTS, DIE FRANKS FIX ROT MACHTE ===\n{REGEL}\n\n" + "\n".join(teile)
            + ("\n=== WAS DER AUFTRAG DAZU SAGT ===\n" + "\n".join(dict.fromkeys(punkte)) + "\n" if punkte else ""))


def nicht_erlaubt(datei, texte):
    """Der Grund, aus dem eine Akte datei nicht als Ursache nennen darf, für eine zweite Anfrage an Axel."""
    return (f"\n=== DEINE LETZTE ANTWORT GILT NICHT ===\nSie nennt {datei} als Ursache. Der Test prüft wörtlich, was der "
            f"Mensch im Auftrag verlangt: {in_anfuehrung(texte)}. Entscheide neu, Code oder Fund, in derselben Form.\n")


def akte_fund(datei, texte):
    """Die Akte, die das Kit ablegt, wenn Axel auch in der zweiten Antwort einen geschützten Test nennt: Ursache Fund, in
    der Form, die axel.lies_akte liest."""
    return ("### Ursache\n"
            f"Fund. Er verlangt etwas, das dem Auftrag widerspricht: {datei} prüft wörtlich {in_anfuehrung(texte)}, und "
            "Franks Fix machte ihn rot. Axel nannte zweimal diesen Test als Ursache; das Kit lässt das nicht gelten "
            "(Kit-BL-613).\n### Warum Franks Versuche scheiterten\nDer Fix erfüllte den Fund und brach damit eine Zusage "
            "des Auftrags.\n### Fix-Plan\n1. Nichts am Code und an den Tests ändern; der Mensch entscheidet, ob der "
            "Auftrag gilt.")
