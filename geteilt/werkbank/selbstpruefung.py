"""Selbstprüfung des Architekten im Loop (K32, BL-37): die Texte der Schnittstelle gegen die Vorlagen, und jede
Vorlage in einer Wegwerf-Kopie gegen den Abnahmetest ihrer Stufe."""
import ast
import difflib
import os
import posixpath
import re
import sys
import textwrap
from html import unescape
from pathlib import Path

import bashteile
import bausteine
import dartteile
import jsteile
import kitpfade
import nachzug
import phpteile
import pwshteile
import teile as pyteile
import wege

SCHNITTSTELLE = "## Schnittstelle"
ZAUN_TEXT = "text"
MIN_BUCHSTABEN = 3
AUSGABE_ZEICHEN = 2000
RAND = " \t'\",;:."
_ZITAT = re.compile("\u201e([^\u201e\u201c]+)\u201c")
# Welle S92 (Kit-BL-647): In der Probe einer App schrieb der Berater jede Beschriftung als „…Hinzufügen…", mit den
# Punkten aus dem Muster „…“ seines Briefings und am Ende mit einem geraden Zeichen; in der nächsten Probe stand jede
# ganz in geraden Zeichen ("Eintragen"). plan sah darin keinen Text und suchte keinen, und das Modell hätte die Punkte
# in die App gebaut.
_OFFEN = re.compile("\u201e([^\u201e\u201c]*)(\u201c?)")
_ANDERS = re.compile('(?<![^\\s(/\u2014\u2013-])"(?=[^\\s"])[^"]*[^\\s"]"(?=[\\s.,;:!?)/]|$)'
                     "|\u201c[^\u201e\u201c\u201d]+\u201d|\u00bb[^\u00ab\u00bb]+\u00ab")
_VERDECKT = re.compile("`[^`]*`|\u201e[^\u201e\u201c]*\u201c")
_CODE_DAVOR = re.compile(r"=\s*$|\w\($")  # titel = "Neu", rufe("Neu")
_MUSTERPUNKTE = re.compile(r"(?:\u2026|\.{3})(?=[^\s.\u2026])(.*?)(?:\u2026|\.{3})?", re.S)
# Welle S72 (Kit-BL-572): ein Platzhalter für einen Wert, <name> wie bisher oder {name} wie in einer f-Zeichenkette;
# in {…} ohne Leerraum und ohne Anführungszeichen, damit ein Text wie {"ok": true} keiner ist. Im Feld (Kaskade 7)
# zitierte der Auftrag „Rang {i}. {name}: {punkte} Punkte“, der Code schrieb f"Rang {i}. {zeile[0]}: {zeile[1]} Punkte",
# und plan hielt zweimal am Wortlaut an.
PLATZHALTER = re.compile(r"<[^<>\n]*>|\{[^{}\s\"'\u201e\u201c]*\}")
_PLATZHALTER = PLATZHALTER
_WERT_PY = re.compile(r"\{[^{}]*\}|%[-+ #0]*\d*(?:\.\d+)?[sdifr]")
_WERT_SH = re.compile(r"\$\{[^}]*\}|\$[A-Za-z_][A-Za-z0-9_]*|\$\d|%[-+ #0]*\d*(?:\.\d+)?[sdif]")
_ZAUN = re.compile(r"(`{3,})[ \t]*([A-Za-z]*)")
# Welle S51 (Kit-BL-515): ein Satz, der sagt, dass ein Text wegfällt. Im Feld (Kaskade 12) sagte die Schnittstelle,
# eine Meldung in Anführungszeichen erscheine nicht mehr; der Wortlaut-Abgleich verlangte sie trotzdem im Code, und
# plan hielt zweimal an. Gesucht wird außerhalb der Zitate, im Satz um das Zitat (_satz).
WEGFALL = re.compile(
    r"\bnicht\s+mehr\b|\bnie(?:mals)?\b|\bkein\w*\b.*?\bmehr\b|\bentf(?:ä|ae)ll(?:t|en)\b"
    r"|\bweg(?:f(?:ä|ae)llt|fallen)\b|\b(?:f(?:ä|ae)llt|fallen)\b.*?\bweg\b|\bverschwinde[tn]\b|\bentfernt\b"
    r"|\bgestrichen\b|\bgel(?:ö|oe)scht\b|\b(?:an)?statt\b|\banstelle\b|\bersetzt\b|\bohne\s+\u201e",
    re.I | re.S)
# Welle S87 (Kit-BL-606): ein Beispiel. Im Feld (Kaskade 2) nannte die Schnittstelle, was eine Funktion ausgibt, mit
# „etwa“ und einem Wert in „…“. Den rechnet der Code erst aus; so steht er in keinem Code, und plan hielt dreimal.
# Gesucht wird direkt vor dem Zitat, außerhalb der Zitate; ein Zitat, das mit und, oder oder Komma an ein Beispiel
# anschließt, ist auch eines. Ob der Code das Beispiel trifft, prüft der Abnahmetest.
# Welle S91 (Kit-BL-643): Auch „123456 wird …“ und „`betrag_text(5)` gibt …“ nennen, was der Code ausrechnet: Davor
# steht der Wert, der hineingeht (eine Zahl, ein Zitat, in Backticks auch eine Liste oder ein Aufruf mit Argument). Der
# Wert selbst steht auch in keinem Code (EINGABE). „Bei 0 wird …“ und „`hilfe()` gibt …“ sind keine Beispiele.
_WIRD = r"(?:wird(?:\s+zu)?|ergibt|→|->|=>)"
_BEDINGUNG = "".join(rf"(?<!\b{wort}\s)" for wort in ("bei", "ab", "am", "um", "bis", "nach", "unter", "über", "mit"))
BEISPIEL = re.compile(r"(?:(?:\betwa|\bz\.\s?B\.|\bzum\s+Beispiel|\bbeispielsweise)"
                      r"(?:\s|[,:]|\bund\b|\boder\b|\u201ex+\u201c)*"
                      r"|`(?:[-+]?\d|[\"'\[{]|[\w.:$>-]+\([^)`\n]+\))[^`\n]*`\s+"
                      rf"(?:{_WIRD}|gibt|liefert)\s+"
                      rf"|{_BEDINGUNG}(?:\u201ex+\u201c|(?<![\w.,])[-+]?\d(?:[\d.,:%]*[\d%])?"
                      rf"(?:\s?(?:€|Cent|Euro))?)\s+{_WIRD}\s+)$", re.IGNORECASE)
EINGABE = re.compile(rf"\s+{_WIRD}\s+(?:\u201e|`|[-+]?\d)")
BEISPIEL_ZEICHEN = 200
# Satzgrenzen: . ; ! ? vor Leerraum oder am Ende, eine neue Zeile mit Aufzählung, Überschrift oder Leerzeile davor
_GRENZE = re.compile(r"[.;!?](?=\s|$)|\n(?=[ \t]*(?:[-*+]\s|\d+[.)]\s|#|\n|$))")


# Welle S121 (Kit-BL-770): Ein Punkt in „z. B.“ endet keinen Satz, einer am Ende eines Zitats schon, wenn es danach groß
# weitergeht: „… der Blindtext „Bald mehr.“ Die alten Abschnitte …“
_KUERZEL = re.compile(r"\b(?:z\.\s?B|d\.\s?h|u\.\s?a|o\.\s?ä|bzw|ca|ggf|evtl|inkl|vgl|Nr|Abs|Art)\.")
_SATZENDE = re.compile(r"[.!?]\u201c(?=\s+[A-ZÄÖÜ])")


def maskieren(text):
    """text mit jedem Zitat in \u201e…\u201c als \u201exxx\u201c, gleich lang (seit Welle S121 eine Funktion)."""
    return _ZITAT.sub(lambda m: "\u201e" + "x" * (len(m.group(0)) - 2) + "\u201c", text)


def _satzgrenzen(text):
    """Welle S121 (Kit-BL-770): die Stellen in text, an denen ein Satz endet, als Paare (Ende davor, Anfang danach); in
    den Zitaten nicht gesucht."""
    maskiert = _KUERZEL.sub(lambda m: m.group(0).replace(".", "x"), maskieren(text))
    return sorted([m.span() for m in _GRENZE.finditer(maskiert)] + [(m.end(), m.end()) for m in _SATZENDE.finditer(text)])


def satz_um(text, anfang, ende):
    """Welle S51 (Kit-BL-515): der Satz um die Stelle anfang bis ende in text, von der letzten Satzgrenze davor bis zur
    ersten danach, seine Zitate maskiert; und wo er beginnt."""
    grenzen = _satzgrenzen(text)
    von = max([danach for davor, danach in grenzen if davor < anfang and danach <= anfang], default=0)
    bis = min([davor for davor, _danach in grenzen if davor >= ende], default=len(text))
    return maskieren(text)[von:bis], von


# Welle S121 (Kit-BL-770): Auch was hier noch nicht oder gar nicht stehen soll, verlangt kein Code. Im Feld (Kaskade 1)
# schrieb der Berater, eine Überschrift stehe auf dieser Stufe noch nicht, und als plan daran anhielt, noch deutlicher,
# es gebe sie auf dieser Seite nicht; der Abgleich verlangte sie beide Male, und das kostete drei Läufe von fünf Minuten.
# Es zählt nur der Teil des Satzes, in dem das Zitat steht: „Ist der Ort noch nicht eingetragen, steht dort „…““ verlangt
# den Text weiter. Ein Komma zwischen zwei Zitaten einer Aufzählung trennt nichts.
_X = "\u201ex+\u201c"
_ARTIKEL = r"(?:(?:der|die|das|den|dem|ein\w*)\s+)?"
_KLAUSEL = re.compile(rf",(?!(?<=\u201c,)\s+(?:(?:und|oder|sowie)\s+)?{_ARTIKEL}(?:[\w-]+\s+){{0,2}}\u201e)"
                      r"|[;:()]|\s[–—]\s|\bsondern\b|\baber\b|\bdoch\b")
_REIHE = re.compile(rf"{_X}\s*(?:,\s*)?(?:(?:und|oder|sowie)\s+)?$")
_DA = (r"(?:steh\w*|gibt|gab|erschein\w*|komm(?:t|en)|zeig\w*|tauch(?:t|en)|enth(?:ä|ae)lt|enthalten|tr(?:ä|ae)g(?:t|en)|"
       r"bekomm(?:t|en)|ha(?:t|ben)|bau(?:t|en)|sieht|nenn(?:t|en)|geh(?:ö|oe)r(?:t|en)|wird|werden|ist|sind|soll\w*|"
       r"d(?:ü|ue)rf\w*|darf)")
_NICHT_DA = re.compile(
    rf"\b{_DA}\b.*\bnicht(?:\s+(?:da|dabei|dran|vor|auf|an|hinein|dazu|gebaut|vorgesehen|enthalten|sichtbar|gezeigt|"
    r"angezeigt|verlangt|gewünscht|gewollt|zu\s+sehen|stehen|erscheinen|vorkommen|geben))?\W*$"
    r"|\b(?:steh(?:t|en)|gibt\s+es|erschein(?:t|en)|komm(?:t|en)|zeig(?:t|en)|tauch(?:t|en)|enth(?:ä|ae)lt|enthalten|"
    r"geh(?:ö|oe)r(?:t|en)|bau(?:t|en))\b(?:\s+\S+){0,5}?\s+noch\s+nicht\b"
    r"|\b(?:komm(?:t|en)|folg(?:t|en))\s+(?:erst\s+)?(?:später|(?:in|mit)\s+(?:der\s+nächsten|einer\s+späteren|einer\s+"
    r"anderen)?\s*Kaskade)\b|\b(?:bleib(?:t|en)|lass(?:t|en|e)|lässt)\b.*\bweg\b|\bweggelassen\b", re.I | re.S)
_KEIN_DAVOR = re.compile(
    r"(?<!\bbei\s)\bkein(?:e|en|er|es|em)?\s+(?:der\s+)?(?:\w+(?:e|en|er|es)\s+)?(?:\w*(?:überschrift|abschnitt|knopf|"
    r"knöpfe|link|text|satz|hinweis|feld|zeile|titel|menü|eintrag|punkt|beschriftung|spalte|seite|bereich|block|button|"
    r"schaltfläche|reiter|kasten|meldung|wort|name)(?:s|e|n|en|er)?\s+)?$"
    rf"|\bnicht\s+{_ARTIKEL}(?:[\w-]+\s+)?$", re.I)
_NICHT_VORWEG = re.compile(rf"^\W*(?:noch\s+)?nicht\b[^\u201e]*$|\b{_DA}\b[^\u201e]*\bnicht\W*$", re.I)


def _fehlt_hier(text, anfang, ende):
    """Welle S121 (Kit-BL-770): ob der Text sagt, dass das Zitat an der Stelle anfang bis ende (noch) nicht da sein soll:
    „… gibt es auf dieser Seite nicht“, „… steht hier noch nicht“, „keine Überschrift „…““, „Noch nicht dabei: „…““."""
    satz, von = satz_um(text, anfang, ende)
    a, e = anfang - von, ende - von
    grenzen = [m.span() for m in _KLAUSEL.finditer(satz)]
    links = max([z for _a, z in grenzen if z <= a], default=0)
    rechts = min([z for z, _e in grenzen if z >= e], default=len(satz))
    klausel, davor = satz[links:rechts], satz[links:a]
    while _REIHE.search(davor):
        davor = davor[:_REIHE.search(davor).start()]
    vorweg = satz[:links].rstrip()
    return bool(_NICHT_DA.search(klausel) or _KEIN_DAVOR.search(davor) and not re.search(r"\bnicht\s+nur\b", davor)
                or vorweg.endswith(":") and _NICHT_VORWEG.search(re.split(r"[,;:]", vorweg[:-1])[-1]))


def _richten(text):
    """Die Zitate in text (ein Punkt der Liste oder ein Absatz) in der Form, die _ZITAT liest: Schließt ein Zitat nicht
    mit \u201c, gilt das erste gerade Zeichen (") oder \u201d danach als sein Ende, außerhalb von Backticks und vor dem
    nächsten \u201e. Ein Text ganz in geraden Zeichen, in \u201c…\u201d oder in »…« zählt genauso (_ANDERS), wenn er
    außerhalb von Backticks steht und kein Stück Code ist (_CODE_DAVOR, dazu alles in {…}). Drei Punkte am Anfang, an
    denen das Wort klebt, fallen weg, dann auch die am Ende; ein Text wie „… und 5 weitere“ oder „Lädt…“ bleibt, wie
    er ist."""
    def zitat(inhalt):
        punkte = _MUSTERPUNKTE.fullmatch(inhalt)
        return "\u201e" + (punkte.group(1) if punkte else inhalt) + "\u201c"

    def eins(m):
        inhalt, rest = m.group(1), ""
        if not m.group(2):
            ende = next((z.start() for z in re.finditer('["\u201d]', inhalt)
                         if inhalt.count("`", 0, z.start()) % 2 == 0), None)
            if ende is None:
                return m.group(0)
            inhalt, rest = inhalt[:ende], inhalt[ende + 1:]
        return zitat(inhalt) + rest

    text = _OFFEN.sub(eins, text)
    maske = _VERDECKT.sub(lambda m: "x" * len(m.group(0)), text)
    teile, vorne = [], 0
    for m in _ANDERS.finditer(maske):
        davor = maske[:m.start()]
        if davor.count("{") <= davor.count("}") and not _CODE_DAVOR.search(davor):
            teile += [text[vorne:m.start()], zitat(text[m.start() + 1:m.end() - 1])]
            vorne = m.end()
    return "".join(teile) + text[vorne:]


_NEUER_PUNKT = re.compile(r"\s*(?:[-*+]|\d+[.)])\s")


def zitate_richten(rumpf):
    """Welle S92 (Kit-BL-647): der Rumpf eines Auftrags, in dessen Schnittstelle (Abschnitt wie bei wortlaut) jeder
    Text in Anführungszeichen so steht, wie er gemeint ist (_richten); Zäune und alles außerhalb bleiben gleich, auch
    die Zahl der Zeilen. Den Auftrag selbst ändert das nicht; der Plan trägt die gerichtete Fassung."""
    zeilen, block, drin, zaun = rumpf.replace("\r\n", "\n").split("\n"), [], False, None

    def abschliessen():
        for i, zeile in zip(block, _richten("\n".join(zeilen[i] for i in block)).split("\n")):
            zeilen[i] = zeile
        block.clear()

    for i, zeile in enumerate(zeilen):
        if zaun is not None:
            if zeile.strip().startswith(zaun) and not zeile.strip().strip("`"):
                zaun = None
        elif not drin:
            drin = zeile.strip() == SCHNITTSTELLE or zeile.startswith(SCHNITTSTELLE + " ")
        elif zeile.startswith("## "):
            break
        elif _ZAUN.match(zeile):
            abschliessen()
            zaun = _ZAUN.match(zeile).group(1)
        else:
            if not zeile.strip() or _NEUER_PUNKT.match(zeile):
                abschliessen()
            block.append(i)
    abschliessen()
    return "\n".join(zeilen)


def _ist_beispiel(stueck, beispiele):
    """Ob ein Zitat an anderer Stelle der Schnittstelle als Beispiel steht, allein oder als Teil davon."""
    return any(re.search(rf"(?<!\w){re.escape(stueck)}(?!\w)", b) for b in beispiele)


def _zitate(zeilen, beispiele=None):
    """Jeder Text in \u201e…\u201c in den Zeilen als (zitat, Text), Leerraum zu einem Leerzeichen, ab drei Zeichen
    ohne Leerraum. Seit Welle S51 (Kit-BL-515) ohne ein Zitat in einem Satz, der sagt, dass ein Text wegfällt
    (WEGFALL, in den Zitaten nicht gesucht): Den verlangt kein Code. Lässt der Satz einen anderen weg, fällt auch der
    Abgleich eines Zitats weg, das bleibt; das prüft dann erst der Abnahmetest. Seit Welle S87 (Kit-BL-606) auch ohne
    ein Beispiel (BEISPIEL direkt davor, etwa „etwa“ oder „z. B.“, seit Welle S91 auch „123456 wird“): ein Wert, den
    der Code erst ausrechnet, und der Wert, aus dem er ihn ausrechnet (EINGABE); beispiele, eine Liste, nimmt sie auf.
    Seit Welle S105 (Kit-BL-716) auch ohne eine Form nur aus Platzhaltern, etwa „{menge} {bezeichnung}“, seit Welle
    S121 (Kit-BL-770) ohne einen Text, der hier (noch) nicht stehen soll (_fehlt_hier)."""
    text = "\n".join(zeilen)
    maskiert = maskieren(text)
    stuecke = []
    for m in _ZITAT.finditer(text):
        t = " ".join(m.group(1).split())
        beispiel = (BEISPIEL.search(maskiert[max(0, m.start() - BEISPIEL_ZEICHEN):m.start()])
                    or EINGABE.match(maskiert, m.end()))
        if beispiel and beispiele is not None:
            beispiele.append(t)
        nur_werte = PLATZHALTER.search(t) and not any(c.isalpha() for c in PLATZHALTER.sub("", t))
        if (len(t.replace(" ", "")) >= 3 and not beispiel and not nur_werte
                and not WEGFALL.search(satz_um(text, m.start(), m.end())[0])
                and not _fehlt_hier(text, m.start(), m.end())):
            stuecke.append(("zitat", t))
    return stuecke


def abschnitt(rumpf):
    """Welle S121 (Kit-BL-771): die Zeilen der Schnittstelle (Abschnitt wie bei wortlaut) ohne die Zäune, gerichtet."""
    zeilen, drin, zaun = [], False, None
    for zeile in zitate_richten(rumpf).split("\n"):
        if zaun is not None:
            if zeile.strip().startswith(zaun) and not zeile.strip().strip("`"):
                zaun = None
        elif not drin:
            drin = zeile.strip() == SCHNITTSTELLE or zeile.startswith(SCHNITTSTELLE + " ")
        elif zeile.startswith("## "):
            break
        elif _ZAUN.match(zeile):
            zaun = _ZAUN.match(zeile).group(1)
            zeilen.append("")
        else:
            zeilen.append(zeile)
    return zeilen


# Welle S128 (Kit-BL-799): „Geänderte Datei: `tests/test_….py` — sie prüft heute …“ sagt, was ein alter Test verlangt,
# nicht das Programm. Im Feld stand dort ein Link, der wegfallen sollte, und der Abgleich verlangte ihn auf der Seite
_ALTER_TEST = re.compile(r"\s*(?:[-*+]\s+)?\**Geänderte\s+Datei\**:\**\s*`?[^\s`]*\btest_[\w-]+\.py")


def wortlaut(rumpf):
    """Die wörtlichen Texte der Schnittstelle (K32, Entscheid des Owners): im Abschnitt unter der Zeile SCHNITTSTELLE (auch
    mit Text dahinter) bis zur nächsten Überschrift mit genau zwei Rauten außerhalb eines Codezauns. Jeder Text in
    \u201e…\u201c außerhalb der Zäune (_zitate, seit Welle S51 ohne die in einem Satz über einen Wegfall, seit Welle
    S87 ohne ein Beispiel) und jede
    Zeile eines Zauns text, zerlegt an den Platzhaltern <…>, jedes Stück ohne die Zeichen aus RAND am Rand und ab
    MIN_BUCHSTABEN Buchstaben, als (zeile, Stück); Zäune anderer Art, etwa beispiel, zählen nicht. Liste in der Folge
    des Auftrags, jedes Paar einmal; ohne den Abschnitt leer. Was ein Punkt über einen alten Test sagt (_ALTER_TEST, bis
    zum nächsten Punkt oder Absatz), zählt nicht. Gelesen wird die gerichtete Fassung (zitate_richten,
    seit Welle S92). Was an einer Stelle ein Beispiel ist, ist es überall (Welle S105, Kit-BL-716): In der Probe stand
    „etwa“ nur beim ersten Mal vor „250 g Mehl, 3 Eier, 1 Prise Salz“."""
    stuecke, prosa, drin, zaun, art, beispiele, alter_test = [], [], False, None, "", [], False
    for zeile in zitate_richten(rumpf).split("\n"):
        if zaun is not None:
            if zeile.strip().startswith(zaun) and not zeile.strip().strip("`"):
                zaun = None
            elif art == ZAUN_TEXT:
                for teil in _PLATZHALTER.split(zeile):
                    teil = teil.strip(RAND)
                    if sum(c.isalpha() for c in teil) >= MIN_BUCHSTABEN:
                        stuecke.append(("zeile", teil))
        elif not drin:
            drin = zeile.strip() == SCHNITTSTELLE or zeile.startswith(SCHNITTSTELLE + " ")
        elif zeile.startswith("## "):
            break
        elif _ZAUN.match(zeile):
            stuecke += _zitate(prosa, beispiele)
            prosa, (zaun, art) = [], _ZAUN.match(zeile).groups()
        else:
            alter_test = bool(_ALTER_TEST.match(zeile)) or (
                alter_test and zeile.strip() != "" and not _NEUER_PUNKT.match(zeile))
            prosa.append("" if alter_test else zeile)
    stuecke += _zitate(prosa, beispiele)
    return [s for s in dict.fromkeys(stuecke) if s[0] != "zitat" or not _ist_beispiel(s[1], beispiele)]


_PUNKT = re.compile(r"[-*+]\s")
_DATEI_IM_PUNKT = re.compile(r"`([^`\s]+\.[A-Za-z0-9]+)`")


def dateien(rumpf):
    """Welle S87 (Kit-BL-607): je Text in \u201e…\u201c aus der Schnittstelle (Abschnitt wie bei wortlaut, Leerraum zu
    einem Leerzeichen) die Menge der Dateien, die sein Punkt der Liste zuerst in Backticks nennt, etwa src/index.php in
    \u201e- `src/index.php`: … \u201eNeuer Eintrag\u201c …\u201c. Ein Punkt beginnt am Zeilenanfang mit -, * oder + und
    Leerraum; die Zeilen danach gehören zu ihm, auch eingerückte Punkte, bis zum nächsten oder bis zu einem Absatz ohne
    Einrückung nach einer Leerzeile. Text außerhalb der Punkte und Zäune zählen nicht. Ein Text ohne Datei in seinem
    Punkt fehlt; nennen ihn zwei Punkte mit verschiedenen Dateien, hat er beide."""
    je, punkt, drin, zaun, leer = {}, None, False, None, False

    def abschliessen():
        text = "\n".join(punkt or [])
        datei = _DATEI_IM_PUNKT.search(text)
        if datei:
            for m in _ZITAT.finditer(text):
                je.setdefault(" ".join(m.group(1).split()), set()).add(datei.group(1))

    for zeile in zitate_richten(rumpf).split("\n"):
        if zaun is not None:
            if zeile.strip().startswith(zaun) and not zeile.strip().strip("`"):
                zaun = None
        elif not drin:
            drin = zeile.strip() == SCHNITTSTELLE or zeile.startswith(SCHNITTSTELLE + " ")
        elif zeile.startswith("## "):
            break
        elif _ZAUN.match(zeile):
            zaun = _ZAUN.match(zeile).group(1)
        elif _PUNKT.match(zeile):
            abschliessen()
            punkt = [zeile]
        elif leer and zeile.strip() and not zeile[0].isspace():
            abschliessen()
            punkt = None
        elif punkt is not None:
            punkt.append(zeile)
        if zaun is None:
            leer = not zeile.strip()
    abschliessen()
    return je


# Welle S87 (Kit-BL-612): ein Name einer Funktion aus der Schnittstelle, in Backticks mit Klammer, etwa eintraege in
# `eintraege(PDO $db): array`. Im Feld (Kaskade 2) verschrieb das lokale Modell einen solchen Namen achtmal in Folge, im
# Schnitt wie im Code, in sechs Formen um ein oder zwei Buchstaben daneben, auch nach zwei Runden mit dem roten Test;
# der Plan hielt nach 32 Minuten an.
_NAME_MIT_KLAMMER = re.compile(r"`([A-Za-z_][A-Za-z0-9_]*)\(")
_AUFRUF = re.compile(r"(?<![\w$>:\\])([A-Za-z_]\w*)\s*\(")


def namen(rumpf):
    """Welle S87 (Kit-BL-612): die Namen der Funktionen, die die Schnittstelle in Backticks mit Klammer nennt (Abschnitt
    wie bei wortlaut, ohne Zäune), als Menge."""
    gefunden, drin, zaun = set(), False, None
    for zeile in rumpf.replace("\r\n", "\n").split("\n"):
        if zaun is not None:
            if zeile.strip().startswith(zaun) and not zeile.strip().strip("`"):
                zaun = None
        elif not drin:
            drin = zeile.strip() == SCHNITTSTELLE or zeile.startswith(SCHNITTSTELLE + " ")
        elif zeile.startswith("## "):
            break
        elif _ZAUN.match(zeile):
            zaun = _ZAUN.match(zeile).group(1)
        else:
            gefunden.update(_NAME_MIT_KLAMMER.findall(zeile))
    return gefunden


def _abstand(a, b, grenze):
    """Wie viele Zeichen man einfügt, löscht oder tauscht, um a in b zu verwandeln (Levenshtein); über grenze nur
    grenze + 1."""
    if abs(len(a) - len(b)) > grenze:
        return grenze + 1
    vorher = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        jetzt = [i]
        for j, y in enumerate(b, 1):
            jetzt.append(min(vorher[j] + 1, jetzt[j - 1] + 1, vorher[j - 1] + (x != y)))
        if min(jetzt) > grenze:
            return grenze + 1
        vorher = jetzt
    return vorher[-1]


def naechster_name(name, namen_):
    """Welle S87 (Kit-BL-612): der Name aus namen_, den name knapp verfehlt (um ein Zeichen bei einem Namen unter acht
    Zeichen, sonst um höchstens zwei), wenn es genau einen gibt; sonst None. Ein Name aus namen_ verfehlt keinen."""
    if name in namen_:
        return None
    nah = [n for n in namen_ if _abstand(name, n, 1 if len(n) < 8 else 2) <= (1 if len(n) < 8 else 2)]
    return nah[0] if len(nah) == 1 else None


_IN_ZEICHEN = re.compile(r"\u201e([^\u201e\u201c\u201d\"\n]+)[\u201c\u201d\"]|\"([^\"\n]+)\"|'([^'\n]+)'|`([^`\n]+)`")


def schreibweise_richten(test, quelle):
    """Welle S93 (Kit-BL-665): der Test mit den Texten, wie die Anfrage quelle sie schreibt. Steht dort ein Text in
    Anführungszeichen, den der Test nur mit anderen Großbuchstaben kennt, war das ein Verschreiber: In der dritten
    Kaskade der Probe-App hieß die Liste „Meine ToDos“, und der Test suchte zehnmal „Meine ToDOS“. Rot war er damit
    immer, und ein neuer Test hätte vier Minuten gekostet. Es zählt nur ein ganzer Text, auch in den Anführungszeichen
    eines JSON. Ganz klein oder ganz groß geschrieben bleibt er, so prüft man Absicht; ebenso, wenn die Anfrage ihn auch
    so kennt. Liefert (Test, {falsch: richtig})."""
    try:
        baum = ast.parse(test)
    except SyntaxError:
        return test, {}
    eigene = "\n".join(k.value for k in ast.walk(baum) if isinstance(k, ast.Constant) and isinstance(k.value, str))
    ziele = {}
    for t in {next(x for x in teile if x) for teile in _IN_ZEICHEN.findall(quelle)}:
        if sum(c.isalpha() for c in t) < 5 or t in eigene:
            continue
        for falsch in set(re.findall(rf"(?:^|(?<=[\"'])){re.escape(t)}(?=[\"']|$)", eigene, re.I | re.M)):
            if falsch not in quelle and falsch not in (t.lower(), t.upper()):
                ziele.setdefault(falsch, set()).add(t)
    tausch = {falsch: min(richtig) for falsch, richtig in ziele.items() if len(richtig) == 1}
    for falsch, richtig in tausch.items():
        test = test.replace(falsch, richtig)
    return test, tausch


_ZAUN_GANZ = re.compile(r"^(`{3,})[^\n]*\n(.*?)^\1[ \t]*$", re.MULTILINE | re.DOTALL)


def namen_richten(text, namen_, bekannt=frozenset(), maske=None, ueberall=False):
    """Welle S87 (Kit-BL-612): text mit jedem Namen einer Funktion im Code, der einen Namen aus namen_ knapp verfehlt
    (naechster_name), durch diesen ersetzt. Gelesen wird der Code in den Zäunen über maske(code), seine Maske (gleich
    lang, Zeichenketten und Kommentare als Leerzeichen): Ein Name zählt vor einer Klammer, ohne $, -> und :: davor; so
    bleibt etwa der Name einer Tabelle im SQL (INSERT INTO eintrag (…)) unberührt. Ersetzt wird im Code an genau
    diesen Stellen, außerhalb der Zäune nur die Form name(. Ohne maske oder ohne Maske eines Codes ändert sich daran
    nichts. Ein Name aus bekannt (etwa aus dem Code des Projekts) bleibt, ebenso einer, dessen richtiger Name im Code
    schon vor einer Klammer steht: Dann sind es zwei Funktionen. Mit ueberall (Dart, Welle S92) geht der Tausch auch an
    Stellen ohne Klammer, denn dort steht eine Funktion oft nur mit ihrem Namen (onPressed: speichern). Liefert (Text,
    {alt: neu})."""
    zaeune = [(m.start(2), m.end(2), m.group(2)) for m in _ZAUN_GANZ.finditer(text)]
    masken = [maske(code) if maske else None for _, _, code in zaeune]
    masken = [m if m is not None and len(m) == len(code) else None for m, (_, _, code) in zip(masken, zaeune)]
    gefunden = {n for m in masken if m for n in _AUFRUF.findall(m)}
    tausch = {}
    for m in sorted(gefunden):
        n = None if m in bekannt else naechster_name(m, namen_)
        if n and n not in gefunden:
            tausch[m] = n
    if not tausch:
        return text, {}
    muster = re.compile(r"(?<![\w$>:\\])(" + "|".join(re.escape(m) for m in tausch) + ")"
                        + (r"(?![\w$])" if ueberall else r"(?=\s*\()"))
    prosa = re.compile(r"(?<![\w$])(" + "|".join(re.escape(m) for m in tausch) + r")(?=\()")
    teile, vorne = [], 0
    for (von, bis, code), maske_ in zip(zaeune, masken):
        teile.append(prosa.sub(lambda x: tausch[x.group(1)], text[vorne:von]))
        if maske_ is None:
            teile.append(code)
        else:
            stuecke, k = [], 0
            for x in muster.finditer(maske_):
                stuecke += [code[k:x.start(1)], tausch[x.group(1)]]
                k = x.end(1)
            teile.append("".join(stuecke) + code[k:])
        vorne = bis
    teile.append(prosa.sub(lambda x: tausch[x.group(1)], text[vorne:]))
    return "".join(teile), tausch


def _zeichenketten(code, sprache="python"):
    """Jede Zeichenkette im Code einer Vorlage, auch die Teile einer f-Zeichenkette und jeder Docstring; ein Code, der
    kein Python ist, hat keine. In Bash (Welle S8b1) die aus bashteile.zeichenketten."""
    if sprache == "bash":
        return bashteile.zeichenketten(code)
    if sprache == "js":  # Welle S75a (Kit-BL-395)
        return jsteile.zeichenketten(code)
    if sprache == "php":  # Welle S84a (Kit-BL-582)
        return phpteile.zeichenketten(code)
    if sprache == "flutter":  # Welle S92 (Kit-BL-396)
        return dartteile.zeichenketten(code)
    if sprache == "pwsh":  # Welle S110 (Kit-BL-387)
        return pwshteile.zeichenketten(code, gezeigt=True)
    try:
        baum = ast.parse(textwrap.dedent(code))
    except SyntaxError:
        return []
    return [k.value for k in ast.walk(baum) if isinstance(k, ast.Constant) and isinstance(k.value, str)]


def _aehnlich(stueck, kette):
    """Der längste gemeinsame Teil von stueck und kette ohne Groß- und Kleinschreibung, im Verhältnis zur Länge von
    stueck: 0 bis 1."""
    a, b = stueck.lower(), kette.lower()
    if not a:
        return 0.0
    return difflib.SequenceMatcher(None, a, b, autojunk=False).find_longest_match(0, len(a), 0, len(b)).size / len(a)


def muster(code, sprache="python"):
    """Jede Zeichenkette des Codes als Muster, Leerraum zu einem Leerzeichen: jeder Wert darin als <> (in Python ein
    Wert einer f-Zeichenkette, {…} und %s; in Bash $name, ${…} und %s). So steht „Rang <i>. <name>: <p> Punkte“
    in f"Rang {i}. {name}: {p} Punkte" (Welle S69, Kit-BL-565; seit Welle S72 hier, vorher planer._muster)."""
    if sprache == "bash":
        return [" ".join(_WERT_SH.sub("<>", k).split()) for k in bashteile.zeichenketten(code)]
    if sprache == "js":  # Welle S75a (Kit-BL-395): ein Wert einer Vorlage als <>
        return jsteile.muster(code)
    if sprache == "php":  # Welle S84a (Kit-BL-582): ein Wert in "… {$x} …" als <>
        return phpteile.muster(code)
    if sprache == "flutter":  # Welle S92 (Kit-BL-396): ein Wert in '… $x …' und '… ${…} …' als <>
        return dartteile.muster(code)
    if sprache == "pwsh":  # Welle S110 (Kit-BL-387): ein Wert in "… $x …", "… $($x.y) …" und {0} als <>
        return pwshteile.muster(code)
    try:
        baum = ast.parse(textwrap.dedent(code))
    except SyntaxError:
        return []
    liste = []
    for k in ast.walk(baum):
        if isinstance(k, ast.JoinedStr):
            liste.append("".join(v.value if isinstance(v, ast.Constant) else "<>" for v in k.values))
        elif isinstance(k, ast.Constant) and isinstance(k.value, str):
            liste.append(_WERT_PY.sub("<>", k.value))
    return [" ".join(m.split()) for m in liste]


def mit_platz(text):
    """Der Text eines Zitats als Muster wie aus muster: jeder Platzhalter (PLATZHALTER) als <>, Leerraum zu einem
    Leerzeichen (Welle S72, Kit-BL-572)."""
    return " ".join(PLATZHALTER.sub("<>", text).split())


# Was in einer Zeile steht und den Text nicht teilt; <br> ist ein Leerzeichen, jede andere Marke trennt
_IN_DER_ZEILE = re.compile(r"</?(?:a|abbr|b|bdi|bdo|cite|code|data|dfn|em|i|kbd|mark|q|s|samp|small|span|strong|sub|sup"
                           r"|time|u|var|wbr)\b[^<>]*>", re.I)
_UMBRUCH, _MARKE = re.compile(r"<br\b[^<>]*>", re.I), re.compile(r"<[a-z!/][^<>]*>", re.I)


def gelesen(ketten):
    """Welle S128 (Kit-BL-799): die ketten, dahinter aus jeder mit HTML, was der Mensch dort liest, je Block ein Text,
    wie lauf.text der Brücke. Im Feld stand eine Anschrift mit <br> in drei Zeilen auf der Seite, und der Auftrag nannte
    sie in einer: Der Abgleich fand sie nicht, und die Runde danach strich die Umbrüche."""
    raus = list(ketten)
    for k in ketten:
        if _MARKE.search(k):
            raus += [t for t in map(unescape, _MARKE.split(_IN_DER_ZEILE.sub("", _UMBRUCH.sub(" ", k)))) if t.strip()]
    return raus


def fehlende(stuecke, codes, sprache="python"):
    """Die Stücke aus wortlaut, die in keiner Vorlage stehen (K32): codes ist je Stufe der Code ihrer Vorlage. Ein
    Stück steht da, wenn es Teil einer Zeichenkette aus _zeichenketten ist; ein zitat vergleicht mit Leerraum zu einem
    Leerzeichen auf beiden Seiten, eine zeile Zeichen für Zeichen. Ein zitat mit Platzhaltern steht seit Welle S72
    (Kit-BL-572) auch da, wenn sein Muster (mit_platz) Teil eines Musters des Codes ist (muster): jeder Platzhalter
    für einen Wert. Aus HTML zählt für ein zitat auch, was der Mensch dort liest (gelesen). Liste (art, stueck, i) in der Folge von stuecke: i ist die Stufe ab 0, deren Zeichenkette dem
    Stück am ähnlichsten ist (_aehnlich), bei Gleichstand die erste."""
    roh = [_zeichenketten(c, sprache) for c in codes]
    platt = [[" ".join(k.split()) for k in gelesen(liste)] for liste in roh]
    werte_muster = None
    fehlt = []
    for art, stueck in stuecke:
        ketten = platt if art == "zitat" else roh
        if any(stueck in k for liste in ketten for k in liste):
            continue
        if art == "zitat" and PLATZHALTER.search(stueck):
            werte_muster = werte_muster if werte_muster is not None else [
                " ".join(m.split()) for m in gelesen([m for c in codes for m in muster(c, sprache)])]
            if any(mit_platz(stueck) in m for m in werte_muster):
                continue
        werte = [max((_aehnlich(stueck, k) for k in liste), default=0.0) for liste in ketten]
        fehlt.append((art, stueck, werte.index(max(werte)) if werte else 0))
    return fehlt


NAECHSTE_ZEICHEN = 200


def naechste(stueck, code, sprache="python"):
    """Die Zeichenkette aus dem Code einer Vorlage, die stueck am nächsten kommt (K34, Entscheid des Owners): unter den
    Zeichenketten aus _zeichenketten (gelesen), Leerraum zu einem Leerzeichen, die mit dem größten Wert nach _aehnlich, bei
    Gleichstand die erste. Ist sie länger als NAECHSTE_ZEICHEN, nur ihr Ausschnitt mit NAECHSTE_ZEICHEN Zeichen um
    den längsten gemeinsamen Teil, ohne Groß- und Kleinschreibung wie bei _aehnlich. None, wenn der Code keine
    Zeichenkette hat, auch wenn er kein Python ist."""
    ketten = [" ".join(k.split()) for k in gelesen(_zeichenketten(code, sprache))]
    if not ketten:
        return None
    werte = [_aehnlich(stueck, k) for k in ketten]
    kette = ketten[werte.index(max(werte))]
    if len(kette) <= NAECHSTE_ZEICHEN:
        return kette
    a, b = stueck.lower(), kette.lower()
    m = difflib.SequenceMatcher(None, a, b, autojunk=False).find_longest_match(0, len(a), 0, len(b))
    anfang = min(max(m.b - (NAECHSTE_ZEICHEN - m.size) // 2, 0), len(kette) - NAECHSTE_ZEICHEN)
    return kette[anfang:anfang + NAECHSTE_ZEICHEN]


class EinsetzenFalsch(Exception):
    """Eine Vorlage lässt sich nicht in ihre Datei setzen; der Text nennt den Grund."""


def _namen(knoten):
    """Die Namen, die ein Knoten oberster Ebene bindet: Funktion, Klasse oder Konstante (auch mit Annotation, bei
    mehreren Zielen nur, wenn jedes ein Name ist); sonst leer."""
    if isinstance(knoten, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return [knoten.name]
    if isinstance(knoten, ast.Assign) and all(isinstance(z, ast.Name) for z in knoten.targets):
        return [z.id for z in knoten.targets]
    if isinstance(knoten, ast.AnnAssign) and isinstance(knoten.target, ast.Name):
        return [knoten.target.id]
    return []


def oberste(knoten, erster=False):
    """Was ein Knoten oberster Ebene für einsetzen ist: import (auch from), doc (ein Docstring des Moduls, nur als
    erster), name (_namen nicht leer) oder None für alles andere."""
    if isinstance(knoten, (ast.Import, ast.ImportFrom)):
        return "import"
    if (erster and isinstance(knoten, ast.Expr) and isinstance(knoten.value, ast.Constant)
            and isinstance(knoten.value.value, str)):
        return "doc"
    return "name" if _namen(knoten) else None


def _spanne(knoten):
    """Erste Zeile ab 0 und die Zeile nach dem Ende eines Knotens, Dekoratoren eingeschlossen."""
    return min([knoten.lineno] + [d.lineno for d in getattr(knoten, "decorator_list", [])]) - 1, knoten.end_lineno


def ist_start(k):
    """Ist der Knoten oberster Ebene der Startblock if __name__ == "__main__": (auch mit den Seiten getauscht)?"""
    return (isinstance(k, ast.If) and isinstance(k.test, ast.Compare) and len(k.test.ops) == 1
            and isinstance(k.test.ops[0], ast.Eq)
            and {ast.unparse(k.test.left), ast.unparse(k.test.comparators[0])} == {"__name__", "'__main__'"})


def _startblock(baum):
    """Die erste Zeile ab 0 des Startblocks einer Datei (K36): der erste Knoten oberster Ebene if __name__ ==
    "__main__": (auch mit den Seiten getauscht); ohne ihn None."""
    for k in baum.body:
        if ist_start(k):
            return k.lineno - 1
    return None


def einsetzen(text, code, neu):
    """Die Datei nach der Vorlage einer Stufe (K32), Zeilenenden LF, der Code ohne gemeinsame Einrückung; bei neu der
    Code allein. Sonst ersetzt jeder Name oberster Ebene des Codes den letzten gleichnamigen der Datei an seiner
    Stelle; zeigt der Code einen Namen mehrmals, gilt der letzte. Bindet ein Knoten des Codes mehrere Namen, steht er
    an der ersten ihrer Stellen in der Datei, und die anderen gleichnamigen Knoten fallen weg. Ein neuer Name kommt
    an die Stelle der Vorlage (K36, Entscheid des Owners): hinter seinen Vorgänger, den nächsten Namen davor im Code, den
    die Datei vor dem Startblock (_startblock) hat; ohne ihn vor seinen Nachfolger, den nächsten Namen danach im
    Code, den die Datei vor dem Startblock hat; ohne beide ans Ende, vor den Startblock. Ein import, den es dort
    nicht gibt, ebenso unter den imports des Codes; ohne import davor und danach, den die Datei vor dem Startblock
    hat, nach den letzten import der Datei vor dem Startblock, ohne import nach ihren Docstring, sonst an den Anfang
    (nach einem neuen Docstring). Neue Knoten an derselben Stelle stehen in der Folge des Codes. Ein Docstring des
    Moduls ersetzt den der Datei. Seit Welle S61 (Kit-BL-546) darf der Code am Ende den Startblock tragen: Er ersetzt
    den der Datei, und ohne den kommt er ans Ende. Im Feld verwarf plan ihn in einer Stufe, die eine Datei ändert, und
    das Modell ließ ihn weg; das Programm tat beim Aufruf nichts. EinsetzenFalsch, wenn Code oder Datei kein Python
    sind oder der Code oberster Ebene etwas anderes trägt (oberste) oder der Startblock nicht am Ende steht."""
    code = textwrap.dedent(code.replace("\r\n", "\n")).strip("\n") + "\n"
    try:
        neuer = ast.parse(code)
    except SyntaxError as e:
        raise EinsetzenFalsch(f"der Code ist kein Python: Zeile {e.lineno}: {e.msg}") from None
    if neu:
        return code
    text = text.replace("\r\n", "\n")
    try:
        alt = ast.parse(text)
    except SyntaxError as e:
        raise EinsetzenFalsch(f"die Datei ist kein Python: Zeile {e.lineno}: {e.msg}") from None
    zeilen, quelle = text.rstrip("\n").split("\n") if text.strip() else [], code.split("\n")
    start = _startblock(alt)
    stellen, doc, hinter, vor_start = {}, None, 0, {}
    for i, k in enumerate(alt.body):
        art, frei = oberste(k, i == 0), start is None or _spanne(k)[0] < start
        if art == "doc":
            doc = _spanne(k)
            hinter = doc[1]
        elif art == "import":
            stellen[ast.unparse(k)] = _spanne(k)
            hinter = k.end_lineno if frei else hinter
        for name in _namen(k):
            stellen[name] = _spanne(k)
            if frei and name not in vor_start:
                vor_start[name] = _spanne(k)
    ersatz, folge, kopf, neuer_start = {}, {"name": [], "import": []}, [], None
    for i, k in enumerate(neuer.body):
        if ist_start(k):  # Welle S61 (Kit-BL-546)
            if i != len(neuer.body) - 1:
                raise EinsetzenFalsch(f"Zeile {k.lineno} des Codes: der Startblock steht am Ende")
            a, b = _spanne(k)
            neuer_start = quelle[a:b]
            continue
        art, (a, b) = oberste(k, i == 0), _spanne(k)
        if art is None:
            raise EinsetzenFalsch(f"Zeile {k.lineno} des Codes: oberster Ebene nur Funktion, Klasse, Konstante, "
                                  "import oder Docstring")
        if art == "doc":
            kopf.append((doc or (0, 0), quelle[a:b]))
            continue
        spans = sorted(set(stellen[n] for n in (_namen(k) if art == "name" else [ast.unparse(k)]) if n in stellen))
        if art == "name" and spans:
            ersatz.update({s: [] for s in spans[1:]})
            ersatz[spans[0]] = quelle[a:b]
        if art == "name":
            pos = next((vor_start[n] for n in _namen(k) if n in vor_start), spans[0] if spans else None)
            folge[art].append((pos, quelle[a:b], i))
        else:
            folge[art].append((spans[0] if spans else None, quelle[a:b], i))
    if folge["name"]:
        letzter_idx = {}
        for j, (s, stueck, idx) in enumerate(folge["name"]):
            if s is None:
                for n in _namen(neuer.body[idx]):
                    letzter_idx[n] = j
        folge["name"] = [e for j, e in enumerate(folge["name"])
                         if e[0] is not None or any(n in letzter_idx and letzter_idx[n] == j
                                                   for n in _namen(neuer.body[e[2]]))]
    schritte = list(ersatz.items())
    rest_samten = {}
    for art, leer in (("name", ["", ""]), ("import", [])):
        anker = [j for j, (s, _, _) in enumerate(folge[art]) if s is not None and (start is None or s[0] < start)]
        davor, hinten, rest = {}, {}, []
        for j, (s, stueck, idx) in enumerate(folge[art]):
            if s is not None:
                continue
            vor, nach = [x for x in anker if x < j], [x for x in anker if x > j]
            if vor:
                hinten.setdefault(folge[art][vor[-1]][0][1], []).extend(leer + stueck)
            elif nach:
                davor.setdefault(folge[art][nach[0]][0][0], []).extend(stueck + leer)
            else:
                rest.append((idx, stueck))
        gemischt = {}
        for z, teil in list(davor.items()) + list(hinten.items()):
            gemischt[z] = gemischt.get(z, []) + teil
        schritte += [((z, z), teil) for z, teil in gemischt.items()]
        if rest:
            if art == "name" and start is not None and vor_start:
                z = max(vor_start.values(), key=lambda s: s[1])[1]
                vorne = True
            else:
                z = hinter if art == "import" else len(zeilen) if start is None else start
                vorne = art == "name" and start is None
            for idx, stueck in rest:
                rest_samten.setdefault(z, []).append((idx, (leer + stueck) if vorne else (stueck + leer)))
    for z, eintraege in sorted(rest_samten.items()):
        eintraege.sort(key=lambda p: p[0])
        schritte.append(((z, z), sum((l for _, l in eintraege), [])))
    if neuer_start is not None:  # Welle S61: der alte Startblock wird ersetzt, ohne ihn kommt der neue ans Ende
        if start is not None:
            ende = next(k.end_lineno for k in alt.body if ist_start(k))
            schritte.append(((start, ende), neuer_start))
        else:
            schritte.append(((len(zeilen), len(zeilen) + 1), ["", ""] + neuer_start))
    for (a, b), stueck in sorted(schritte + kopf, key=lambda s: s[0], reverse=True):
        zeilen[a:b] = stueck
    return "\n".join(zeilen).strip("\n") + "\n"


def _skripte(ort, stufen):
    """Die Skripte in Bash in der Kopie (Welle S11b): jede Datei .sh unter dem Produktivcode und jede Datei .sh einer
    Stufe, in fester Folge."""
    ort = Path(ort)
    pfade = {ort / d for d, _, _ in stufen if d.endswith(".sh")} | set((ort / kitpfade.produktivcode()).rglob("*.sh"))
    return sorted(p for p in pfade if p.is_file())


def _fremd(fremd, texte):
    """Die Ausgabe der Selbstprüfung, wenn der Test Variablen setzt, die kein Skript liest (Welle S11b, BL-404)."""
    gelesen = list(dict.fromkeys(u for t in texte for u, _ in bashteile.quellen(t)))
    was = "diese Umgebungsvariable" if len(fremd) == 1 else "diese Umgebungsvariablen"
    return (f"Der Test setzt {', '.join(fremd)}, aber kein Skript liest {was}. "
            + (f"Die Skripte lesen: {', '.join(gelesen)}. " if gelesen else "")
            + "Ein Test ersetzt eine Quelle nur über die Variable, die das Skript liest; sonst liest er die echte "
              "Maschine.")


def _ganz(text, code, neu):
    """Eine Datei, die eine Stufe als Ganzes schreibt (wege.GANZE): der Code allein, Zeilenenden LF."""
    return code.replace("\r\n", "\n").strip("\n") + "\n"


def ohne_tote_importe(datei, vorher, nachher, lies):
    """Welle S134 (Kit-BL-829): der neue Text einer Datei ohne die import, die nur der alte brauchte, in Python und in
    Dart; in den anderen Sprachen stört so einer niemanden. lies(Pfad): der Text einer Datei des Projekts, sonst None."""
    if datei.endswith(".py"):
        return pyteile.ohne_tote_importe(vorher, nachher)
    if datei.endswith(".dart"):
        return dartteile.ohne_tote_importe(vorher, nachher, lambda uri: lies(
            posixpath.normpath(posixpath.join(posixpath.dirname(datei), uri))))
    return nachher


def leser(ort):
    """lies(Pfad) für ohne_tote_importe: der Text der Datei unter ort, None ohne sie."""
    def lies(pfad):
        try:
            return (Path(ort) / pfad).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return None
    return lies


def _vorlagen_einsetzen(ort, stufen):
    """Setzt die Vorlagen der stufen (je (datei, code, neu)) in die Kopie unter ort; liefert den Grund, wenn eine sich
    nicht einsetzen lässt, sonst None. Was das Kit für eine Stufe in anderen Dateien nachzog (planer.Stufe.mit, Welle
    S92a, Kit-BL-654), steht nach ihr da, bis eine Stufe die Datei selbst ändert."""
    ort_abs = Path(ort).resolve()
    for n, stufe in enumerate(stufen):
        datei, code, neu = stufe
        pfad = (Path(ort) / datei).resolve()
        if not pfad.is_relative_to(ort_abs):
            return f"{datei}: Pfad verlässt die Kopie"
        if code is None:  # Welle S134 (Kit-BL-813): Die Datei fällt weg (wegfall.planen)
            pfad.unlink(missing_ok=True)
            continue
        nachziehen(ort, {datei: nachgezogen(stufen[:n], datei)}, zurueck=True)
        # Welle S8b1: ein Skript in Bash nach seinen Teilen (bashteile), sonst Python; seit Welle S75a (Kit-BL-395)
        # ein Modul in JavaScript nach jsteile, eine Seite oder ihr Stil (wege.GANZE) als Ganzes; seit Welle S84a
        # (Kit-BL-582) eine Datei in PHP nach phpteile (eine Seite in PHP als Ganzes); seit Welle S92 (Kit-BL-396) eine
        # in Dart nach dartteile, seit Welle S110 (Kit-BL-387) eine in PowerShell nach pwshteile (ein Programm als Ganzes)
        setzen = {".sh": bashteile.einsetzen, ".js": jsteile.einsetzen, ".php": phpteile.einsetzen,
                  ".dart": dartteile.einsetzen, ".ps1": pwshteile.einsetzen}.get(pfad.suffix, einsetzen)
        if pfad.suffix in {e for ganze in wege.GANZE.values() for e in ganze}:
            setzen = _ganz
        try:
            alt = "" if neu else pfad.read_text(encoding="utf-8")
            text = ohne_tote_importe(datei, alt, setzen(alt, code, neu), leser(ort))
        except (OSError, UnicodeDecodeError, EinsetzenFalsch, bashteile.TeilFalsch, jsteile.TeilFalsch,
                phpteile.TeilFalsch, dartteile.TeilFalsch, pwshteile.TeilFalsch) as fehler:
            return f"{datei}: Vorlage nicht einsetzbar: {fehler}"
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(text, encoding="utf-8", newline="\n")
        nachziehen(ort, getattr(stufe, "mit", {}))
    return None


def nachgezogen(stufen, datei):
    """Welle S92a (Kit-BL-654): was das Kit nach den stufen in datei nachgezogen hat und keine davon selbst änderte."""
    paare = []
    for stufe in stufen:
        paare = [*([] if stufe[0] == datei else paare), *getattr(stufe, "mit", {}).get(datei, ())]
    return paare


def nachziehen(ort, mit, zurueck=False):
    """Welle S92a (Kit-BL-654): die Zeilen aus nachzug.nachziehen ({Datei: [(alt, neu)]}) in der Kopie unter ort, oder
    mit zurueck wieder die alten."""
    for datei, paare in mit.items():
        if not paare:
            continue
        pfad = Path(ort) / datei
        text = pfad.read_text(encoding="utf-8")
        text = nachzug.zuruecknehmen(text, paare) if zurueck else nachzug.anwenden(text, paare)
        pfad.write_text(text, encoding="utf-8", newline="\n")


def tests_gruen(wurzel, stufen, tests, dateien=None, frist_s=bausteine.FRIST_SMOKE_S, ganz=False):
    """Vorhandene Tests (Pfade relativ zur Wurzel) gegen die Vorlagen der stufen, in einer Wegwerf-Kopie wie gruen,
    ohne die Quellen der Skripte ins Leere zu legen (so fährt bau sie auch); dateien (Pfad: Text) liegen vorher
    darin, etwa die Fassung eines Tests aus dem Plan (Welle S29, Kit-BL-453). Liefert (grün, Ausgabe), die Ausgabe nur
    mit ganz ungekürzt; nichts gesammelt (pytest 5) gilt als grün."""
    with bausteine.kopie(wurzel) as ort:
        fehler = _vorlagen_einsetzen(ort, stufen)
        if fehler:
            return False, fehler
        for pfad, text in (dateien or {}).items():
            ziel = ort / pfad
            ziel.parent.mkdir(parents=True, exist_ok=True)
            ziel.write_text(text, encoding="utf-8", newline="\n")
        code, ausgabe, _ = bausteine.pruefe(ort, [sys.executable, "-m", "pytest", "-q", "--color=no", "--tb=short",
                                                  "-p", "no:cacheprovider", "-o", "addopts=", *tests], frist_s)
    return code in (0, 5), ausgabe if ganz else ausgabe[-AUSGABE_ZEICHEN:]


# Welle S38 (Kit-BL-475): Was ein Lauf der Tests nebenbei anlegt, ohne die Caches von Python und pytest.
OHNE_SPUR = ("__pycache__", ".pytest_cache")
SPUREN_HOECHSTENS = 40  # so viele Testdateien fährt spuren einzeln, um zu finden, wer eine Datei anlegt


def _dateien(ort):
    """Die Dateien unter ort, relativ mit /, ohne OHNE_SPUR."""
    ort = Path(ort)
    return {p.relative_to(ort).as_posix() for p in ort.rglob("*")
            if p.is_file() and not any(teil in OHNE_SPUR for teil in p.relative_to(ort).parts)}


def _lauf_mit_spuren(wurzel, stufen, tests, dateien, frist_s):
    """tests (Pfade) gegen die Vorlagen der stufen in einer Wegwerf-Kopie wie tests_gruen: (grün, die Dateien, die der
    Lauf neu angelegt hat)."""
    with bausteine.kopie(wurzel) as ort:
        if _vorlagen_einsetzen(ort, stufen):
            return False, set()
        for pfad, text in (dateien or {}).items():
            ziel = ort / pfad
            ziel.parent.mkdir(parents=True, exist_ok=True)
            ziel.write_text(text, encoding="utf-8", newline="\n")
        vorher = _dateien(ort)
        code, _, _ = bausteine.pruefe(ort, [sys.executable, "-m", "pytest", "-q", "--color=no", "--tb=no", "-p",
                                            "no:cacheprovider", "-o", "addopts=", *tests], frist_s)
        return code in (0, 5), _dateien(ort) - vorher


def angelegt(wurzel, stufen, tests, dateien=None, frist_s=bausteine.FRIST_SMOKE_S):
    """Welle S41 (Kit-BL-480): (grün, die Dateien, die der Lauf von tests gegen die Vorlagen der stufen neu im
    Projektordner anlegt), in einer Wegwerf-Kopie; dateien (Pfad: Text) liegen vorher darin."""
    return _lauf_mit_spuren(wurzel, stufen, tests, dateien, frist_s)


def allein_gruen(wurzel, stufen, rote, dateien=None, frist_s=bausteine.FRIST_SMOKE_S):
    """Die Testdateien aus rote, die allein gegen die Vorlagen der stufen grün sind (Welle S38, als eigene Funktion seit
    Welle S47 für planer.bestand_vorab): Rot sind sie dann nur im ganzen Lauf, und ein anderer Test stört sie."""
    return [d for d in rote if _lauf_mit_spuren(wurzel, stufen, [d], dateien, frist_s)[0]]


def spuren(wurzel, stufen, tests, rote, dateien=None, frist_s=bausteine.FRIST_SMOKE_S):
    """Welle S38 (Kit-BL-475): warum vorhandene Tests gegen die Vorlagen rot sind, ohne Modell. Je Datei aus rote
    allein: Ist sie so grün, stört sie ein anderer Test. Dann der ganze Lauf von tests: welche Dateien er neu im
    Projektordner hinterlässt, und je Testdatei allein (höchstens SPUREN_HOECHSTENS), welche sie anlegt. Liefert
    (rote Dateien, die allein grün sind; neue Dateien; {neue Datei: [Testdateien, die sie anlegen]}).

    Im Feld (Kaskade 8, 2026-12-15) hielt plan viermal an, weil die Vorlage zwei Tests rot machte; rot waren sie nur im
    ganzen Lauf: Zwei andere Tests legten dort eine Konfigurationsdatei an, sobald die Vorlage das Skript bis zum
    Schreiben kommen ließ, und die zwei lasen sie. Der Berater suchte das anderthalb Stunden."""
    allein = allein_gruen(wurzel, stufen, rote, dateien, frist_s)
    if not allein:
        return [], [], {}
    neu = sorted(_lauf_mit_spuren(wurzel, stufen, tests, dateien, frist_s)[1])
    von = {}
    if neu:
        for test in [t for t in tests if t not in rote][:SPUREN_HOECHSTENS]:
            for datei in sorted(_lauf_mit_spuren(wurzel, stufen, [test], dateien, frist_s)[1] & set(neu)):
                von.setdefault(datei, []).append(test)
    return allein, neu, von


# Welle S93 (Kit-BL-661): der Satz der Brücke, wenn die App abstürzt, während ein Test sie bedient (dort
# flutterbruecke.BEIM_BEDIENEN): Dann liegt es am Code, nie am Test.
BEIM_BEDIENEN = "das geschah beim Bedienen der App und liegt am Code, nicht am Test"
_DARAN = "daran, dass die App beim Bedienen abstürzt: "


def gekuerzt(ausgabe):
    """Die letzten AUSGABE_ZEICHEN einer Ausgabe von pytest. Scheitern Tests daran, dass die App abstürzt, während sie
    sie bedienen, steht dahinter eine Zeile, die sagt, wie viele, mit der ersten Meldung (Welle S93, Kit-BL-661): In
    der Generalprobe war die Ursache abgeschnitten, und plan hielt den Test für falsch."""
    zeilen = [z[1:].strip() for z in ausgabe.split("\n") if z.startswith("E ") and BEIM_BEDIENEN in z]
    schluss = re.findall(r"^.*\b\d+ (?:failed|errors?)\b.* in [\d.]+s\b.*$", ausgabe, re.M)
    rot = sum(int(n) for n in re.findall(r"\b(\d+) (?:failed|errors?)\b", schluss[-1])) if schluss else 0
    ende = ausgabe[-AUSGABE_ZEICHEN:]
    if not zeilen or not rot:
        return ende
    wer = ("Jeder rote Test scheitert" if rot <= len(zeilen) else f"1 von {rot} roten Tests scheitert"
           if len(zeilen) == 1 else f"{len(zeilen)} von {rot} roten Tests scheitern")
    return f"{ende}\n{wer} {_DARAN}{zeilen[0].split(f'; {BEIM_BEDIENEN}')[0]}\n"


def abstuerze(ausgabe):
    """(ob, nur, Meldung) aus dem, was gekuerzt liefert: ob ein Test daran scheitert, dass die App abstürzt, während er
    sie bedient, ob es bei jedem roten Test so ist, und die erste Meldung."""
    m = re.search(rf"^(Jeder|\d+ von \d+) roten? Tests? scheiter[nt]+ {_DARAN}(.*)$", ausgabe, re.M)
    return (True, m.group(1) == "Jeder", m.group(2)) if m else (False, False, "")


WACHE = ".werkbank-wache"  # Welle S102 (BL-412): der Ordner mit den Attrappen der Wache, in der Wegwerf-Kopie


def gruen(wurzel, stufen, test, ziel, frist_s=bausteine.FRIST_SMOKE_S):
    """Der Test einer Stufe gegen die Vorlagen bis zu ihr, in einer Wegwerf-Kopie (K32, bausteine.kopie): stufen ist
    je Stufe (datei, code, neu) in ihrer Folge, jede eingesetzt mit einsetzen; der Test (Text) liegt in der Kopie
    unter ziel. pytest -q ohne Farben und ohne addopts mit dem Interpreter dieses Programms, über bausteine.pruefe
    (Umgebung wie die Abnahme). Liefert (grün, Ausgabe): grün bei Code 0, die Ausgabe höchstens die letzten
    AUSGABE_ZEICHEN Zeichen (gekuerzt); eine Vorlage, die sich nicht einsetzen lässt, ist rot mit dem Grund. In Bash
    (eine Stufe mit .sh; Welle S11b, BL-404) ist ein Test rot, der eine Umgebungsvariable setzt, die kein Skript liest
    (bashteile.fremde_variablen), und vor dem Lauf zeigt in jedem Skript der Kopie die Vorgabe jeder Datei-Quelle ins
    Leere (bashteile.ins_leere): So ist ein Test rot, der eine Quelle nicht ersetzt, statt die echte Maschine zu
    lesen. Seit Welle S102 (BL-412, BL-415) steht dazu eine Wache vorn im PATH (bashteile.wache_stellen): Ruft ein Test
    apt, systemctl oder sudo dieser Maschine, ist er rot, auch wenn er nur den Exit-Code prüft. Das Repo unter wurzel
    bleibt, wie es ist."""
    wache = None
    with bausteine.kopie(wurzel) as ort:
        ort_abs = ort.resolve()
        fehler = _vorlagen_einsetzen(ort, stufen)
        if fehler:
            return False, fehler
        if any(datei.endswith(".sh") for datei, _, _ in stufen):
            skripte = _skripte(ort, stufen)
            texte = [p.read_text(encoding="utf-8") for p in skripte]
            fremd = bashteile.fremde_variablen(test, texte)
            if fremd:
                return False, _fremd(fremd, texte)
            for pfad, text in zip(skripte, texte):
                pfad.write_text(bashteile.ins_leere(text, ort_abs), encoding="utf-8", newline="")
            if os.name != "nt":  # Welle S102 (BL-412): eine Attrappe ohne Endung ruft Windows nicht auf
                wache = bashteile.wache_stellen(ort_abs / WACHE)
        ziel_pfad = (ort / ziel).resolve()
        if not ziel_pfad.is_relative_to(ort_abs):
            return False, f"{ziel}: Pfad verlässt die Kopie"
        ziel_pfad.parent.mkdir(parents=True, exist_ok=True)
        ziel_pfad.write_text(test, encoding="utf-8", newline="\n")
        code, ausgabe, _ = bausteine.pruefe(ort, [sys.executable, "-m", "pytest", "-q", "--color=no", "--tb=short",
                                                  "-p", "no:cacheprovider", "-o", "addopts=", ziel], frist_s,
                                            **({"vorn": wache} if wache else {}))
        echt = bashteile.gerufen(wache) if wache else []
        if echt:
            return False, (f"Der Test ruft {', '.join(echt)} auf dieser Maschine: Er ersetzt es nicht. Ersetze jedes "
                           "Programm, das das Skript ruft, durch eine Attrappe, über seine Variable oder vorn in "
                           "PATH.\n"
                           + gekuerzt(ausgabe))
    return code == 0, gekuerzt(ausgabe)
