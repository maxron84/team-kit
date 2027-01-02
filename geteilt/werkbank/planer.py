"""Architekt im Loop (K31, BL-37): Das 72K schreibt aus einem Auftrag den Plan einer Kaskade Schritt für Schritt,
erst den Schnitt der Stufen, dann je Stufe die Vorlage, dann den Fokus. Das Programm legt die Stücke hin, prüft jede
Antwort, setzt den Plan zusammen und lässt danach je Stufe den Abnahmetest schreiben, mit demselben Modell."""
import ast
import contextlib
import dataclasses
import difflib
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import textwrap
import threading
import time
import urllib.parse
from pathlib import Path

import abnahmetest
import abschluss
import altbestand
import absturzprobe
import appprobe
import aufrufe
import bau
import bausteine
import bashteile
import blickprobe
import dartguete
import dartteile
import jsteile
import phpteile
import kitpfade
import aushaertung
import bauauftrag
import guete
import lmrest
import lmsteuerung
import nachzug
import openrouter
import projektregeln
import protokoll
import pwshteile
import seitenprobe
import selbstpruefung
import spezialist
import testanpassung
import testdatenbank
import verschreiber
import wegfall
import wege
import wissen
import zugleich
from modellwahl import MODELL_GROSS

MODELL = MODELL_GROSS
VERSUCHE = 3
DENKSTUFE_KNAPP = "low"  # nach einer unbrauchbaren Antwort (fragen, Welle S93, Kit-BL-663)
STUFEN_HOECHSTENS = 12
ZAUN = "`" * 3
KOPF = ("Plan", "Typ", "Auftrag", "Vorbild")
STRICH = "\u2014"
# Welle S78b (Kit-BL-584): So schreibt das Modell „keine Funktion“. Im Feld schrieb es in Kaskade 4 für den Start,
# die Seite und den Stil „funktion: –“, und der Schnitt hielt mit „funktion – ist kein Name“; erst der zweite
# Versuch, 76 s später, ging durch.
KEINE_FUNKTION = ("-", "\u2013", "\u2014", "keine", "keiner", "none", "(keine)", "entfällt", "n/a")
GRENZE_UEBERSICHT_TOKEN = 10000


def _auftrag_muster():
    """<Plan-Ordner>/team-kaskade-<N>-<name>/auftrag.md — der Plan-Ordner aus TEAM_PLAN_ORDNER (Welle S5c)."""
    return re.compile(rf"({re.escape(kitpfade.planordner())}/team-kaskade-\d+-[A-Za-z0-9-]+)/auftrag\.md")


def _mit_ordnern(text):
    """Die Auftraege an das Modell nennen src/ und tests/ — im Kit die Ordner aus der Konfiguration (Welle S5c).
    Mit der Vorgabe bleibt der Text, wie er ist."""
    prod, tests = kitpfade.produktivcode(), kitpfade.testordner()
    if prod != "src":
        text = re.sub(r"(?<![\w/.])src/", prod + "/", text)
    if tests != "tests":
        text = re.sub(r"(?<![\w/.])tests/", tests + "/", text)
    return text
# Welle S90 (Kit-BL-631): mit php; bis dahin sah der Architekt in einem Projekt in PHP keine Datei, die der Auftrag nennt
_DATEI = re.compile(r"`([A-Za-z0-9_./-]+\.(?:py|sh|js|php|dart|ps1|html|css|md|toml|yaml|txt|json))`")
PY = wege.SPRACHEN["python"]


def _endungen(sprache):
    """Die Endungen der Dateien, die eine Stufe in der Sprache schreibt (Welle S75b, Kit-BL-395): die der Sprache, in
    JavaScript dazu Seite und Stil (wege.GANZE)."""
    return (sprache.endung, *wege.GANZE.get(sprache.name, {}))


def _fuer(sprache, s):
    """Die Sprache einer Stufe (Welle S75b): in einem Projekt in JavaScript für eine Seite oder einen Stil
    (wege.GANZE) die Sprache mit deren Zaun und Endung, ohne Syntaxprüfung; in Flutter mit ihrer Datei (Welle S92:
    vorlage_lesen prüft, was in ihren Ordner gehört); sonst die des Projekts."""
    ganze = wege.GANZE.get(sprache.name, {})
    endung = Path(str(s.get("datei") or "")).suffix
    if endung in ganze:
        return dataclasses.replace(sprache, endung=endung, zaun=ganze[endung], syntax=())
    if sprache.name == "php" and php_seite(str(s.get("datei") or "")):  # Welle S84a (Kit-BL-582)
        return dataclasses.replace(sprache, seite=True)
    if sprache.name == "js" and s.get("start"):  # Welle S106 (Kit-BL-725)
        return dataclasses.replace(sprache, seite=True)
    if sprache.name == "flutter":  # Welle S92 (Kit-BL-396)
        return dataclasses.replace(sprache, datei=str(s.get("datei") or ""))
    if sprache.name == "pwsh":  # Welle S111 (Kit-BL-387): das Programm schreibt die Stufe als Ganzes
        datei = str(s.get("datei") or "")
        return dataclasses.replace(sprache, seite=pwsh_programm(datei), datei=datei)
    return sprache


def _startet(wurzel, datei, angelegt):
    """Welle S106 (Kit-BL-725): Ob datei ein Modul in JavaScript ist, das beim Laden selbst etwas tut (jsteile.startet).
    Eine Stufe, die es ändert, schreibt es ganz, ohne Zeile funktion. Legt es erst eine frühere Stufe an, ist es
    main.js."""
    if not datei.endswith(".js"):
        return False
    if datei in angelegt:
        return Path(datei).name == "main.js"
    try:
        return jsteile.startet((Path(wurzel) / datei).read_text(encoding="utf-8", errors="replace"))
    except OSError:
        return False


def _code_der_vorlage(text):
    """Der Code im ersten Codezaun eines Stufentexts; eine Seite oder ein Stil (Zaun html oder css, Welle S75b) als
    eine Zeichenkette in JavaScript, damit der Wortlaut-Abgleich ihren ganzen Text als eine Zeichenkette sieht."""
    zaun = _CODE.findall(text)[0]
    if zaun[1] in ("html", "css"):
        return json.dumps(zaun[2], ensure_ascii=False) + ";\n"
    return zaun[2]


def _stamm(sprache):
    """Die Zeichen eines Dateinamens ohne Endung im Schnitt: in Python und Flutter ein Name, in Bash auch mit - (Welle
    S8b1)."""
    return "[A-Za-z0-9_]" if sprache.name in ("python", "flutter") else "[A-Za-z0-9_-]"


def _s(sprache):
    """Die Sprache als weiteres Argument, nur wenn sie nicht Python ist (Welle S8b1): Die Tests aus K37 und K38
    ersetzen Funktionen des Planers durch welche mit der alten Zahl der Argumente; der Weg in Python bleibt so, wie er
    war."""
    return () if sprache.name == "python" else (sprache,)


def sprache_von(wurzel):
    """Die Sprache des Produkts aus werkbank.toml (wege.stack); python bei python und dart. PlanFalsch, wenn
    die Datei nicht passt (Welle S8b1)."""
    try:
        return wege.sprache(wege.stack(wurzel)) or PY
    except wege.WegFalsch as e:
        raise PlanFalsch(str(e)) from None


def _genannte_ordner(text, sprache=PY):
    """Die Menge der Ordner (als Pfad ohne schließenden Schrägstrich, z. B. "src" oder "src/ordner"), die der
    Auftragstext in Backticks über mindestens eine Datei src/.../name.py (in Bash .sh) direkt in dem Ordner nennt;
    eine Datei src/name.py nennt src/."""
    ordner = set()
    prod, st = re.escape(kitpfade.produktivcode()), _stamm(sprache)
    for pfad in re.findall(rf"`({prod}/{st}+(?:/{st}+)*{re.escape(sprache.endung)})`", text):
        ordner.add(pfad.rsplit("/", 1)[0])
    return ordner


class PlanFalsch(Exception):
    """Auftrag oder Anfrage passen nicht (Exit 3); der Text nennt den Grund."""


class NichtInForm(Exception):
    """Eine Antwort des Modells ist nicht in Form; der Text nennt alle Fehler."""


OHNE_UMLAUTE = "Umlaute fehlen:"  # Welle S105 (Kit-BL-714): stand nennt dazu einen anderen Schritt als zum Kopf
VERGEBEN = "Nummer vergeben:"  # Welle S135 (Kit-BL-836): ebenso


def auftrag_lesen(wurzel, pfad):
    """Der Auftrag plans/team-kaskade-<N>-<name>/auftrag.md unter wurzel als dict: pfad, plan (der Plan daneben,
    plans/team-kaskade-<N>-<name>.md), n, text (ganz, Zeilenenden LF), kopf (abschluss.kopf), rumpf (der Text nach
    der ersten Zeile ---) und dateien (jede Datei in Backticks im Rumpf, die es unter wurzel gibt, jede einmal, in
    ihrer Folge). PlanFalsch, wenn der Ort nicht passt, der Plan schon da ist, die Datei nicht lesbar ist, ein Feld
    aus KOPF fehlt, Plan nicht mit Kaskade <N> und Gedankenstrich beginnt, der Rumpf leer ist oder eine Überschrift
    Stufe oder einen Zaun bauauftrag oder fokus trägt, oder der Auftrag ae, oe und ue statt der Umlaute schreibt
    (Welle S105, Kit-BL-714). Nennt er einen Entwurf nur, steht dessen Aussehen am Ende von text und rumpf, und entwurf
    ist die Datei (aussehen_holen, Welle S134, Kit-BL-816). Hat der Mensch in AGENTS.md etwas für das ganze Projekt
    festgelegt, steht es dahinter (projektregeln, Welle S98, Kit-BL-689)."""
    p = Path(pfad).as_posix()
    m = _auftrag_muster().fullmatch(p)
    if not m:
        raise PlanFalsch(f"{pfad}: der Auftrag liegt unter {kitpfade.planordner()}/team-kaskade-<N>-<name>/auftrag.md")
    plan, wurzel = m.group(1) + ".md", Path(wurzel)
    n = abschluss.kaskade(plan)
    if (wurzel / plan).exists():
        raise PlanFalsch(f"{plan}: den Plan gibt es schon; solange keine seiner Stufen gebaut ist, räumt ihn "
                         f"werkbank.py verwerfen {plan} weg, auch committet (Kit-BL-445, Kit-BL-452)")
    fremd = sorted(t.name for t in (wurzel / kitpfade.testordner()).glob(f"test_k{n}_stufe*.py"))
    if fremd:  # Welle S135 (Kit-BL-836)
        frei, alt = freie_nummer(wurzel), m.group(1)
        raise PlanFalsch(f"{p}: {VERGEBEN} Unter {kitpfade.testordner()}/ liegen schon Tests einer Kaskade {n} "
                         f"({', '.join(fremd[:3])}{' …' if len(fremd) > 3 else ''}), ihr Plan aber nicht, und der Bau legt "
                         f"keine zweiten unter denselben Namen ab. Der Auftrag bekommt die nächste freie, {frei}: git mv "
                         f"{alt} {alt.replace(f'team-kaskade-{n}-', f'team-kaskade-{frei}-')}, oben darin **Plan:** Kaskade "
                         f"{frei} {STRICH} <Titel>, committen (Kit-BL-836)")
    try:
        text = (wurzel / p).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    except (OSError, UnicodeDecodeError) as fehler:
        raise PlanFalsch(f"{p} nicht lesbar: {fehler}") from None
    text = verschreiber.im_projekt(wurzel, text)  # Welle S93 (Kit-BL-667)
    ohne = verschreiber.ohne_umlaute(text)
    if ohne:
        raise PlanFalsch(f"{p}: {OHNE_UMLAUTE} " + ", ".join(f"{a} → {b}" for a, b in ohne[:12])
                         + (" …" if len(ohne) > 12 else "") + ". So stünden die Texte auch im Programm. Schreib jedes "
                         "Wort richtig; nur Namen aus dem Code, in Backticks, bleiben ohne Umlaute (Kit-BL-714)")
    teile = text.split("\n---\n", 1)
    kopf = {}
    for zeile in teile[0].split("\n"):
        m = re.fullmatch(r"\**([A-Za-zÄÖÜäöü]+)\**:?\s*\**\s+(.+)", zeile.strip())
        if m:
            kopf[m.group(1)] = m.group(2)
    fehlt = [feld for feld in KOPF if not kopf.get(feld)]
    if fehlt:
        raise PlanFalsch(f"{p}: im Kopf fehlt {', '.join(fehlt)}")
    if not kopf["Plan"].startswith(f"Kaskade {n} {STRICH} "):
        raise PlanFalsch(f"{p}: Plan beginnt nicht mit Kaskade {n} und Gedankenstrich")
    if len(teile) == 2:  # Kit-BL-647; seit Welle S98 (Kit-BL-698) liest auch das Modell die gerichteten Zitate
        teile[1] = selbstpruefung.zitate_richten(teile[1])
        text = "\n---\n".join(teile)
    rumpf = teile[1].strip() if len(teile) == 2 else ""
    if not rumpf:
        raise PlanFalsch(f"{p}: nach der Zeile --- fehlt der Auftrag")
    worte, entwurf_ = aussehen_holen(wurzel, p, text, rumpf)
    if worte:
        text, rumpf = f"{text.rstrip()}\n\n{worte}\n", f"{rumpf}\n\n{worte}"
    zaeune = [zaun for _, zaun, oeffnet in bauauftrag._zeilen_mit_zaun(rumpf.split("\n")) if oeffnet]
    if aushaertung.stufen(rumpf) or {"bauauftrag", "fokus"} & set(zaeune):
        raise PlanFalsch(f"{p}: der Auftrag trägt keine Überschrift Stufe und keinen Zaun bauauftrag oder fokus")
    wurzel_res = Path(wurzel).resolve()
    dateien = []
    for d in dict.fromkeys(_DATEI.findall(rumpf)):
        pfad = (wurzel / d).resolve()
        if pfad.is_file() and pfad.is_relative_to(wurzel_res):
            dateien.append(d)
    dazu = projektregeln.fuer_den_plan(wurzel)  # Welle S98 (Kit-BL-689): was der Mensch für alles festgelegt hat
    if dazu:
        text, rumpf = f"{text.rstrip()}\n\n{dazu}\n", f"{rumpf}\n\n{dazu}"
    return {"pfad": p, "plan": plan, "n": n, "text": text, "kopf": kopf, "rumpf": rumpf, "dateien": dateien,
            "entwurf": entwurf_}


# „Entwurf 2“, „Entwurf 3/2“ oder „Entwurf 2 aus Runde 3“; „wie Entwurf 2, nur dunkel“ nennt nur die Vorlage (S135)
_ENTWURF_NR = re.compile(r"(?<!wie )\bEntwurf\w*\s+(?:(\d+)/)?(\d+)\b(?:\s+(?:aus|in|von)\s+Runde\s+(\d+)\b)?")


def aussehen_holen(wurzel, auftrag, text, rumpf):
    """Welle S134 (Kit-BL-816): (der Abschnitt Aussehen, seine Datei) für einen Auftrag, der den gewählten Entwurf nur
    nennt; sonst zwei leere Texte. In `Feld Q` stand die Datei mit dem Entwurf in Worten (spezialist.lies) unter Vorbild,
    und der Plan kannte keine Farbe daraus: Plan und Bau lesen den Auftrag, nicht den Notizordner. Es gilt die Datei, die
    er nennt, sonst „Entwurf 2“ aus der Runde, die er nennt, oder aus der jüngsten, in der dieser Entwurf in Worten steht
    (Welle S135, Kit-BL-823). PlanFalsch, wenn er mehrere nennt: Raten soll das Kit nicht."""
    if _AUSSEHEN.search(rumpf):
        return "", ""
    wurzel = Path(wurzel)
    da = {(wurzel / pfad).resolve() for pfad in re.findall(r"[\w./~-]*\bworte-\d+\.md\b", text) if (wurzel / pfad).is_file()}
    runden = [] if da else [ordner for ordner, _ in reversed(spezialist.mit_entwuerfen(wurzel))]
    for vorn, nr, hinten in set(_ENTWURF_NR.findall(text)) if runden else ():
        da |= set([(r / f"worte-{nr}.md").resolve() for r in runden if (vorn or hinten) in ("", r.name)
                   and (r / f"worte-{nr}.md").is_file()][:1])
    namen = sorted(spezialist.im_projekt(wurzel, pfad) for pfad in da)
    if len(namen) > 1:
        raise PlanFalsch(f"{auftrag}: Er nennt mehrere Entwürfe ({', '.join(namen)}), und der Abschnitt ## Aussehen fehlt. "
                         f"Häng den an, den der Mensch gewählt hat: cat <Datei> >> {auftrag} (Kit-BL-816)")
    worte = da.pop().read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n").strip() if da else ""
    if not worte:
        return "", ""
    kopf = "" if worte.startswith("## Aussehen") else "## Aussehen\n\n"
    return f"{kopf}{worte}\n\nWas der Auftrag weiter oben anders sagt, geht vor.", namen[0]


# Welle S25 (Kit-BL-444): Ein Auftrag, der eine neue Testdatei verlangt, führt den Planer zu einer Stufe, die eine
# zweite Datei anlegt, und das kann keine Stufe. Im Feld legte das Modell die Testdatei darum aus dem Startblock des
# Skripts an, und die Selbstprüfung blieb nach 25 Minuten rot.
_ABNAHMETEST = re.compile(r"(?:^|/)test_k\d+_stufe\d+\.py$")


def neue_testdateien(wurzel, text):
    """Die Pfade unter dem Testordner (kitpfade.testordner), die text nennt und die es unter wurzel nicht gibt, jeder
    einmal, in ihrer Folge; ohne die Abnahmetests der Werkbank (test_k<N>_stufe<M>.py). Ein Pfad beginnt mit einem
    Wort: plans/frank/hm-3/stufe-1/tests/… zählt nicht (Welle S25, Kit-BL-444)."""
    ordner = re.escape(kitpfade.testordner())
    muster = re.compile(rf"(?<![\w./-]){ordner}/(?:[\w-]+/)*[\w.-]*[\w-]\.[A-Za-z0-9]+\b")
    return [d for d in dict.fromkeys(muster.findall(text))
            if not _ABNAHMETEST.search(d) and not (Path(wurzel) / d).exists()]


def testdatei_meldung(wurzel, auftrag):
    """Ein Satz, wenn der Auftrag eine neue Testdatei verlangt (neue_testdateien), sonst leer; ohne lesbaren Auftrag
    leer, den Fehler meldet dann auftrag_lesen (Welle S25, Kit-BL-444)."""
    try:
        text = (Path(wurzel) / auftrag).read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""
    neu = neue_testdateien(wurzel, text)
    if not neu:
        return ""
    return (f"Der Auftrag verlangt eine neue Testdatei: {', '.join(neu)}. Die Tests schreibt die Werkbank selbst, je "
            f"Stufe einen Abnahmetest unter {kitpfade.testordner()}/, und eine Stufe ändert nur Code. Nimm die Datei "
            "aus dem Auftrag; das Verhalten, das sie prüfen sollte, bleibt stehen (Kit-BL-444).")


# Welle S67 (Kit-BL-560): Im Feld fragte Kaskade 4 einen Dienst im Netz ab, und der Auftrag beschrieb seine Antworten
# aus dem Gedächtnis, falsch. Plan, Code und Abnahmetests folgten ihm, die Attrappen antworteten, wie der Code es
# erwartete, alles war grün; erst die Handabnahme mit dem echten Schlüssel zeigte den Fehler, an drei Stellen.
ANTWORT_ZAEUNE = ("json", "xml", "html", "csv", "yaml")
_ADRESSE = re.compile(r"\bhttps?://[^\s`'\"<>()\[\]{}„“”»«]+")
_LOKAL = {"localhost", "127.0.0.1", "::1", "0.0.0.0"}
_ZAUN_ANFANG = re.compile(r"^\s*(`{3,}|~{3,})\s*([^\s`]*)")


# Welle S121 (Kit-BL-769): Ein Link ist kein Abruf. Im Feld (Kaskade 1, eine Website) hielt plan bei „den Link „…“ mit
# der Adresse `https://…`“ an, dann bei „sind nur Linkziele, die der Mensch im Browser anklickt“ und zuletzt bei einer
# Adresse mitten in einem Text der Seite: zehn Schritte und vier Commits des Beraters, und am Ende fehlte der Link auf
# der Seite. Gesucht wird im Satz um die Adresse, ohne die Zitate; sagt er nichts, in dem, was die Liste darüber
# einleitet. Ein Wort für einen Abruf geht immer vor.
_ABRUF = re.compile(
    r"\b(?:\w*abruf\w*|\w*abgerufen\w*|abzurufen|ruft\b.*?\b(?:ab|auf)|rufe?n?\b.*?\bab|(?:er|ge|be)?fragt|"
    r"(?:ab|an)frage\w*|abgefragt\w*|abzufragen|api|rest|dienst(?:es|e)?|endpunkt\w*|holt|hole|holen|geholt\w*|"
    r"bezieht|beziehe|bezogen|"
    r"l(?:ä|ae)dt|lade|laden|geladen\w*|herunter\w*|download\w*|fetch|curl|get|post|put|sendet|senden|schickt|schicken|"
    r"antwort\w*|liefert|liefern|liest|lesen|kommt|kommen|stammt|stammen|daten)\b", re.I | re.S)
_LINK = re.compile(r"\b(?:\w*links?|\w*link(?:ziel|text|adresse)\w*|verlink\w*|\w*anker\w*|href|anklick\w*|angeklickt\w*|"
                   r"klick\w*|f(?:ü|ue)hrt|verweis\w*|zeigt\s+auf|(?:ö|oe)ffnet|(?:im|in\s+den)\s+browser)\b", re.I)
# Was der Auftrag ganz ausschließt: „Das Programm fragt keinen Dienst im Netz ab“, „es gibt keine Netz-Anfragen“
_OHNE_NETZ = re.compile(
    r"\bfragt\s+(?:\w+\s+){0,4}?kein\w*\s+Dienst\w*(?:\s+im\s+Netz)?\s+ab\b"
    r"|\bkein\w*\s+(?:Netz-?\s?(?:Anfrage|Abruf|Zugriff)\w*|"
    r"(?:Anfrage|Abruf|Zugriff)\w*\s+(?:im|ins|ans|aus\s+dem)\s+Netz)\b"
    r"|\b(?:l(?:ä|ae)dt|holt|bezieht|ruft)\s+(?:\w+\s+){0,4}?(?:nichts|kein\w*\s+(?:Inhalte?|Daten))\s+(?:davon\s+)?"
    r"(?:(?:von\s+dort|vom\s+Netz|aus\s+dem\s+Netz|im\s+Netz)\b)?(?:\s+ab\b)?", re.I)
_NUR_DANN = re.compile(r"\b(?:wenn|solange|dann|bis|sonst|offline|ohne\s+(?:Netz|Verbindung|Internet))\b", re.I)


def _einleitungen(text, stelle):
    """Welle S121 (Kit-BL-769): was über der Zeile an der Stelle steht und sie einleitet, vom Nächsten nach oben: die
    Punkte, unter denen sie eingerückt ist, der Absatz vor der Liste, wenn er mit : endet, und die Überschrift."""
    zeilen = text[:stelle].split("\n")
    weit = len(zeilen[-1]) - len(zeilen[-1].lstrip())
    liste, gefunden = bool(re.match(r"\s*(?:[-*+]|\d+[.)])\s", zeilen[-1])), []
    for zeile in reversed(zeilen[:-1]):
        breite = len(zeile) - len(zeile.lstrip())
        punkt = bool(re.match(r"\s*(?:[-*+]|\d+[.)])\s", zeile))
        if not zeile.strip():
            continue
        if zeile.startswith("#"):
            gefunden.append(zeile)
            break
        if breite < weit or (liste and not punkt and breite <= weit and zeile.rstrip().endswith(":")):
            gefunden.append(zeile)
            weit, liste = breite, punkt
    return gefunden


def dienst_adressen(rumpf):
    """Die Adressen im Netz (http:// oder https://, ohne localhost, 127.0.0.1 und ::1), die rumpf außerhalb der
    Codezäune nennt, jede einmal, in ihrer Folge, ohne Satzzeichen am Ende; und ob rumpf einen Zaun mit einer Antwort
    trägt, einen der Art aus ANTWORT_ZAEUNE (Welle S67, Kit-BL-560). Adressen in einem Zaun zählen nicht: Eine echte
    Antwort nennt oft selbst welche. Seit Welle S121 (Kit-BL-769) auch keine, die nur ein Link ist (_LINK), in einem
    längeren Text in „…“ steht oder in einem Auftrag, der jeden Abruf ausschließt (_OHNE_NETZ), solange ihr Satz von
    keinem Abruf spricht (_ABRUF)."""
    antwort, zaun, frei = False, None, []
    for zeile in rumpf.replace("\r\n", "\n").split("\n"):
        m = _ZAUN_ANFANG.match(zeile)
        if zaun is not None:
            if m and m.group(1)[0] == zaun[0] and len(m.group(1)) >= len(zaun) and not m.group(2):
                zaun = None
            frei.append("")
        elif m:
            zaun = m.group(1)
            antwort = antwort or m.group(2).lower() in ANTWORT_ZAEUNE
            frei.append("")
        else:
            frei.append(zeile)
    text, adressen = "\n".join(frei), []
    ohne_netz = any(not _NUR_DANN.search(selbstpruefung.satz_um(text, *m.span())[0])
                    for m in _OHNE_NETZ.finditer(selbstpruefung.maskieren(text)))
    zitate = [m.span(1) for m in re.finditer("\u201e([^\u201e\u201c]+)[\u201c\"]", text)]

    def nur_link(m, adresse):
        satz, von = selbstpruefung.satz_um(text, m.start(), m.start() + len(adresse))
        satz = satz[:m.start() - von] + " " + satz[m.start() - von + len(adresse):]
        satz = _OHNE_NETZ.sub(" ", " ".join(_ADRESSE.sub(" ", satz).split()))
        if _ABRUF.search(satz):
            return False
        if any(a <= m.start() and m.start() + len(adresse) <= e and e - a > len(adresse) + 2 for a, e in zitate):
            return True
        if _LINK.search(satz) or ohne_netz:
            return True
        for zeile in _einleitungen(text, m.start()):
            if _ABRUF.search(zeile) or _LINK.search(zeile):
                return not _ABRUF.search(zeile)
        return False

    for m in _ADRESSE.finditer(text):
        adresse = m.group(0).rstrip(".,;:!?")
        try:
            host = urllib.parse.urlsplit(adresse).hostname or ""
        except ValueError:
            host = ""
        if host and host not in _LOKAL and adresse not in adressen and not nur_link(m, adresse):
            adressen.append(adresse)
    return adressen, antwort


def dienst_meldung(wurzel, auftrag):
    """Ein Satz, wenn der Auftrag nach der Zeile --- einen Dienst im Netz nennt (dienst_adressen), aber keine echte
    Antwort von ihm in einem Zaun der Art aus ANTWORT_ZAEUNE, sonst leer; ohne lesbaren Auftrag leer, den Fehler meldet
    dann auftrag_lesen (Welle S67, Kit-BL-560)."""
    try:
        text = (Path(wurzel) / auftrag).read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n")
    except OSError:
        return ""
    teile = text.split("\n---\n", 1)
    adressen, antwort = dienst_adressen(teile[1] if len(teile) == 2 else "")
    if not adressen or antwort:
        return ""
    return (f"Der Auftrag nennt einen Dienst im Netz ({', '.join(adressen)}), aber keine echte Antwort von ihm. Unter "
            f"Lage gehört je Abruf die Antwort des Dienstes in einen Block {ZAUN}json (antwortet er anders: "
            f"{', '.join(ZAUN + z for z in ANTWORT_ZAEUNE[1:])}), gekürzt auf die Felder, die das Programm liest, "
            "jeder Name genau, wie der Dienst ihn schreibt: aus der Doku des Dienstes, sonst ruft der Mensch sie "
            "einmal ab. Klickt der Mensch die Adresse nur an, nenn sie im selben Satz einen Link; sie bleibt im "
            "Auftrag (Kit-BL-769). Aus dem Gedächtnis geschrieben, prüfen die Tests nur die eigene Annahme, und erst "
            "der echte Abruf zeigt den Fehler (Kit-BL-560).")


# Welle S121 (Kit-BL-771): Der Planer sieht den Auftrag und den Code, nie legacy/. Im Feld (Kaskade 1) standen in der
# Schnittstelle vier Zeilen „wörtlich aus dem alten Projekt“ und „mit dem Text … aus dem alten Projekt“; das Modell
# erfand sie, samt einer falschen Anschrift, und erst der Berater sah es im fertigen Plan. Ein Lauf von fünf Minuten war
# weg.
_AUS_DEM_ALTEN = re.compile(
    r"\b(?:aus|in|im|von|vom|wie|auf|nach|siehe)\s+(?:(?:dem|der|den|im|in|auf|aus)\s+)*(?:(?:alten|bisherigen|"
    r"früheren|vorigen)\s+(?:\w*Projekt\w*|\w*Seiten?|Website|Webseite|App|\w*Programms?|Stand|Auftritt\w*)\b|"
    rf"`?{kitpfade.LEGACY}/[^\s`]*`?)", re.I)
_TEXT_DAVOR = re.compile(
    r"\b(?:w(?:ö|oe)rtlich\w*|wortgleich\w*|Wortlaut|\w*Text(?:e|en|s)?|\w*Inhalt(?:e|en|s)?|S(?:atz|ätze|ätzen)|Zeilen?|"
    r"Abs(?:atz|ätze|ätzen)|Beschreibung\w*|unverändert\w*|(?:ü|ue)bern(?:immt|ehmen|ommen))\b", re.I)
_DANACH_UEBERNOMMEN = re.compile(r"\W{0,3}(?:\w+\s+)?(?:(?:ü|ue)bern(?:ehmen|ommen|immt)|unverändert)\b", re.I)
_NICHT_DAVON = re.compile(r"\b(?:kein\w*|nichts?|ohne|statt|anstelle|anders|weder|nur\s+für)\b", re.I)


def legacy_verweise(rumpf):
    """Welle S121 (Kit-BL-771): die Stellen der Schnittstelle, die einen Text des alten Projekts verlangen, ohne ihn zu
    nennen, je als kurzes Stück des Satzes. Steht direkt davor oder danach ein Text ab fünf Wörtern in „…“, ist er
    genannt."""
    text = "\n".join(selbstpruefung.abschnitt(rumpf))
    maskiert, stellen = selbstpruefung.maskieren(text), []
    for m in _AUS_DEM_ALTEN.finditer(maskiert):
        satz, von = selbstpruefung.satz_um(text, m.start(), m.end())
        davor, danach = satz[:m.start() - von], satz[m.end() - von:]
        nah = davor[max(0, len(davor) - 90):]
        wort = list(_TEXT_DAVOR.finditer(nah))
        if not wort and not _DANACH_UEBERNOMMEN.match(danach):
            continue
        ab = wort[-1].start() - 12 if wort else len(nah) - 25  # „kein Text aus dem alten Projekt“
        if _NICHT_DAVON.search(nah[max(0, ab):]) or re.match(r"\W{0,3}(?:\w+\s+){0,2}\u201e", danach):
            continue
        letztes = list(re.finditer("\u201ex+\u201c", davor))
        if letztes:
            a, e = (von + x for x in letztes[-1].span())
            if len(text[a:e].split()) >= 5 and len(davor) - letztes[-1].end() < 40:
                continue
        anfang = max(0, m.start() - 45)
        stellen.append(" ".join(("…" + text[anfang:m.end()].split(" ", 1)[-1] if anfang > von else
                                 text[von:m.end()]).split()))
    return stellen


def legacy_meldung(wurzel, auftrag):
    """Ein Satz, wenn der Auftrag einen Text aus dem alten Projekt verlangt, ohne ihn zu nennen (legacy_verweise), sonst
    leer; auch ohne legacy/ und ohne lesbaren Auftrag (Welle S121, Kit-BL-771)."""
    if not (Path(wurzel) / kitpfade.LEGACY).is_dir():
        return ""
    try:
        text = (Path(wurzel) / auftrag).read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n")
    except OSError:
        return ""
    stellen = legacy_verweise(text.split("\n---\n", 1)[-1])
    if not stellen:
        return ""
    datei = next((d for d in re.findall(rf"\b{kitpfade.LEGACY}/[\w./-]*\w", text)
                  if (Path(wurzel) / d).is_file()), "<Datei>")
    return (f"Der Auftrag verweist auf Text im alten Projekt, statt ihn zu nennen: {'; '.join(stellen[:4])}. Das Modell "
            f"sieht {kitpfade.LEGACY}/ nie und erfände ihn. Du liest ihn mit werkbank.py {kitpfade.LEGACY} {datei} und "
            "schreibst ihn wörtlich in „…“ an diese Stelle; steht er schon im Auftrag, streichst du nur den Verweis "
            "(Kit-BL-771).")


def _js_datei_fehler(d, neu, wo, wurzel, angelegt, pr, st, en, endungen):
    """Welle S79 (Kit-BL-587): Was am Pfad einer Stufe in JavaScript nicht passt, als Liste der Sätze. Eine neue Datei
    liegt in ihrem Ordner: ein Modul in src/logik/, src/daten/ (seit Welle S106, Kit-BL-726: der Berater nannte ihn in
    zwei Aufträgen von zwei, wie in PHP und Flutter) oder src/oberflaeche/, der Start src/main.js, eine Seite direkt in
    src/, ein Stil in src/stil/. Eine Datei, die es gibt (oder die eine frühere Stufe anlegt), ändert die Stufe, wo
    sie liegt; liegt sie woanders, nennt der Satz den Ort."""
    prod = kitpfade.produktivcode()
    if not re.fullmatch(rf"{pr}/(?:[A-Za-z0-9_]+/)*{st}+{en}", d):
        return [_test_oder(d, f"{wo}: {d} ist keine Datei {prod}/[<ordner>/]<name>{' oder '.join(endungen)}")]
    da = d in angelegt or (Path(wurzel) / d).exists()
    if not neu:
        if da:
            return []
        name = d.rsplit("/", 1)[-1]
        orte = sorted(p.relative_to(wurzel).as_posix() for p in (Path(wurzel) / prod).rglob(name) if p.is_file())
        return [f"{wo}: aendern: {d}, die Datei gibt es nicht" + (f"; sie liegt unter {', '.join(orte)}"
                                                                   if orte else "")]
    rest = d[len(prod) + 1:]
    teile = rest.split("/")
    endung = "." + rest.rsplit(".", 1)[-1].lower()
    if endung in (".js", ".mjs"):
        richtig = rest == "main.js" or (len(teile) == 2 and teile[0] in ("logik", "daten", "oberflaeche"))
        wohin = (f"ein Modul ohne DOM gehört nach {prod}/logik/, was speichert oder lädt, nach {prod}/daten/, eines am "
                 f"DOM nach {prod}/oberflaeche/, der Start ist {prod}/main.js")
    elif endung == ".css":
        richtig, wohin = len(teile) == 2 and teile[0] == "stil", f"ein Stil gehört nach {prod}/stil/"
    else:
        richtig, wohin = len(teile) == 1, f"eine Seite liegt direkt in {prod}/"
    if not richtig:
        return [f"{wo}: neu: {d}, {wohin} (Kit-BL-587)"]
    if da:
        return [f"{wo}: neu: {d}, die Datei gibt es schon"]
    return []


def _php_datei_fehler(d, neu, wo, wurzel, angelegt, pr, st, en, endungen):
    """Welle S84a (Kit-BL-582): Was am Pfad einer Stufe in PHP nicht passt, wie _js_datei_fehler. Eine neue Datei liegt
    in ihrem Ordner: Funktionen ohne Ausgabe und ohne Datenbank in src/logik/, der Zugriff auf die Datenbank in
    src/daten/, eine Seite direkt in src/ (die Wurzel des Servers), ein Stil in src/stil/."""
    prod = kitpfade.produktivcode()
    if not re.fullmatch(rf"{pr}/(?:[A-Za-z0-9_]+/)*{st}+{en}", d):
        return [_test_oder(d, f"{wo}: {d} ist keine Datei {prod}/[<ordner>/]<name>{' oder '.join(endungen)}")]
    da = d in angelegt or (Path(wurzel) / d).exists()
    if not neu:
        if da:
            return []
        name = d.rsplit("/", 1)[-1]
        orte = sorted(p.relative_to(wurzel).as_posix() for p in (Path(wurzel) / prod).rglob(name) if p.is_file())
        return [f"{wo}: aendern: {d}, die Datei gibt es nicht" + (f"; sie liegt unter {', '.join(orte)}"
                                                                   if orte else "")]
    rest = d[len(prod) + 1:]
    teile = rest.split("/")
    if rest.lower().endswith(".css"):
        richtig, wohin = len(teile) == 2 and teile[0] == "stil", f"ein Stil gehört nach {prod}/stil/"
    else:
        richtig = len(teile) == 1 or (len(teile) == 2 and teile[0] in ("logik", "daten"))
        wohin = (f"eine Seite liegt direkt in {prod}/, Funktionen ohne Ausgabe und ohne Datenbank in {prod}/logik/, "
                 f"der Zugriff auf die Datenbank in {prod}/daten/")
    if not richtig:
        return [f"{wo}: neu: {d}, {wohin} (Kit-BL-582)"]
    if da:
        return [f"{wo}: neu: {d}, die Datei gibt es schon"]
    return []


def _flutter_datei_fehler(d, neu, wo, wurzel, angelegt, pr, st, en, endungen):
    """Welle S92 (Kit-BL-396): Was am Pfad einer Stufe in Flutter nicht passt, wie _php_datei_fehler. Eine neue Datei
    liegt in ihrem Ordner: Daten und Regeln ohne Flutter in src/logik/, Laden und Speichern in src/daten/, Widgets und
    Seiten in src/oberflaeche/, der Start src/main.dart. Ihr Name ist klein geschrieben, wie Dart es verlangt."""
    prod = kitpfade.produktivcode()
    if not re.fullmatch(rf"{pr}/(?:[A-Za-z0-9_]+/)*{st}+{en}", d):
        zusatz = ("; pubspec.yaml, android/ und web/ sind nie eine Stufe" if d.startswith(("android/", "web/", "ios/"))
                  or Path(d).suffix in (".yaml", ".yml", ".xml", ".gradle", ".kts") else "")
        return [_test_oder(d, f"{wo}: {d} ist keine Datei {prod}/[<ordner>/]<name>{' oder '.join(endungen)}{zusatz}")]
    da = d in angelegt or (Path(wurzel) / d).exists()
    if not neu:
        if da:
            return []
        name = d.rsplit("/", 1)[-1]
        orte = sorted(p.relative_to(wurzel).as_posix() for p in (Path(wurzel) / prod).rglob(name) if p.is_file())
        return [f"{wo}: aendern: {d}, die Datei gibt es nicht" + (f"; sie liegt unter {', '.join(orte)}"
                                                                   if orte else "")]
    teile = d[len(prod) + 1:].split("/")
    if not (teile == ["main.dart"] or (len(teile) == 2 and teile[0] in ("logik", "daten", "oberflaeche"))):
        return [f"{wo}: neu: {d}, Daten und Regeln ohne Flutter gehören nach {prod}/logik/, Laden und Speichern nach "
                f"{prod}/daten/, Widgets und Seiten nach {prod}/oberflaeche/, der Start ist {prod}/main.dart "
                "(Kit-BL-396)"]
    if d != d.lower():
        return [f"{wo}: neu: {d}, ein Dateiname in Dart ist klein geschrieben, mit _ zwischen den Wörtern (Kit-BL-396)"]
    if da:
        return [f"{wo}: neu: {d}, die Datei gibt es schon"]
    return []


def _pwsh_datei_fehler(d, neu, wo, wurzel, angelegt, pr, st, en, endungen):
    """Welle S111 (Kit-BL-387): Was am Pfad einer Stufe in PowerShell nicht passt, wie _php_datei_fehler. Eine neue Datei
    liegt in ihrem Ordner: Funktionen ohne Bildschirm und ohne Dateien in src/logik/, Lesen und Speichern in src/daten/,
    was mit dem Menschen redet in src/oberflaeche/, das Programm, das der Mensch startet, direkt in src/."""
    prod = kitpfade.produktivcode()
    if not re.fullmatch(rf"{pr}/(?:[A-Za-z0-9_]+/)*{st}+{en}", d):
        zusatz = "; ein Modul (.psm1, .psd1) braucht das Projekt nicht" if d.endswith((".psm1", ".psd1")) else ""
        return [_test_oder(d, f"{wo}: {d} ist keine Datei {prod}/[<ordner>/]<name>{' oder '.join(endungen)}{zusatz}")]
    da = d in angelegt or (Path(wurzel) / d).exists()
    if not neu:
        if da:
            return []
        name = d.rsplit("/", 1)[-1]
        orte = sorted(p.relative_to(wurzel).as_posix() for p in (Path(wurzel) / prod).rglob(name) if p.is_file())
        return [f"{wo}: aendern: {d}, die Datei gibt es nicht" + (f"; sie liegt unter {', '.join(orte)}"
                                                                   if orte else "")]
    teile = d[len(prod) + 1:].split("/")
    if not (len(teile) == 1 or (len(teile) == 2 and teile[0] in ("logik", "daten", "oberflaeche"))):
        return [f"{wo}: neu: {d}, Funktionen ohne Bildschirm und ohne Dateien gehören nach {prod}/logik/, Lesen und "
                f"Speichern nach {prod}/daten/, was mit dem Menschen redet, nach {prod}/oberflaeche/, das Programm, das "
                f"er startet, direkt nach {prod}/ (Kit-BL-387)"]
    if da:
        return [f"{wo}: neu: {d}, die Datei gibt es schon"]
    return []


php_seite = aushaertung.php_seite  # Welle S84a (Kit-BL-582): eine Seite in PHP schreibt die Stufe als Ganzes
pwsh_programm = aushaertung.pwsh_programm  # Welle S110 (Kit-BL-387): ebenso das Programm in PowerShell


def _test_oder(datei, satz):
    """satz, und liegt datei unter dem Testordner, der Grund dazu (Welle S25, Kit-BL-444): Im Feld folgte auf „keine
    Datei src/<name>.sh“ eine Stufe, die die Testdatei aus dem Code anlegte."""
    if kitpfade.unter(os.path.normpath(datei).replace(os.sep, "/"), kitpfade.testordner()):
        return (f"{satz}; sie ist eine Testdatei, und die Tests schreibt die Werkbank selbst, je Stufe den "
                "Abnahmetest: Diese Stufe entfällt, und keine andere legt die Datei an. Das Verhalten prüft der "
                "Abnahmetest der Stufe, die es baut")
    return satz


def verwerfen(wurzel, plan):
    """Verwirft einen Plan: die Datei des Plans, jede Datei unter <planstamm>/stufe-<n>/ und die Sequenz samt Skript
    (Welle S33, Kit-BL-460); der Auftrag
    und der Entwurf im Notizordner bleiben (Welle S25, Kit-BL-445). Seit Welle S29 (Kit-BL-452) auch einen, den Git
    kennt, solange keine seiner Stufen gebaut ist (abschluss.gebaute_stufen): Was Git kennt, fällt in einem Commit
    nur dieser Pfade weg. In `Feld K` hielt ein committeter Plan, dem ein vorhandener Test fehlte, die Kaskade an:
    plan schrieb ihn nicht neu, verwerfen räumte ihn nicht weg. Liefert (die verworfenen Pfade, Commit oder None).
    PlanFalsch, wenn plan kein Plan ist, es nichts zu verwerfen gibt oder eine Stufe schon gebaut ist."""
    p, wurzel = Path(plan).as_posix(), Path(wurzel)
    if re.fullmatch(rf"{re.escape(kitpfade.planordner())}/team-kaskade-\d+-[A-Za-z0-9-]+/auftrag\.md", p):
        return zuruecknehmen(wurzel, p)
    if not re.fullmatch(rf"{re.escape(kitpfade.planordner())}/team-kaskade-\d+-[A-Za-z0-9-]+\.md", p):
        raise PlanFalsch(f"{plan} ist kein Plan ({kitpfade.planordner()}/team-kaskade-<N>-<name>.md)")
    stamm = wurzel / p[:-3]
    dateien = ([wurzel / p] if (wurzel / p).is_file() else []) + sorted(
        f for f in stamm.glob("stufe-*/**/*") if f.is_file()) + [
        stamm / name for name in ("sequenz.md", *aushaertung.SKRIPT.values()) if (stamm / name).is_file()]
    if not dateien:
        raise PlanFalsch(f"{p}: nichts zu verwerfen")
    rel = [f.relative_to(wurzel).as_posix() for f in dateien]
    r = subprocess.run(["git", "-C", str(wurzel), "ls-files", "-z", "--", *rel], capture_output=True)
    if r.returncode != 0:
        raise PlanFalsch(f"{p}: git ls-files scheiterte: {r.stderr.decode('utf-8', 'replace').strip()[-200:]}")
    erfasst = [d for d in r.stdout.decode("utf-8", "replace").split("\0") if d]
    if erfasst:
        gebaut = abschluss.gebaute_stufen(wurzel, p)
        if gebaut:
            raise PlanFalsch(f"{p}: {gebaut} Stufe(n) schon gebaut; einen Plan, nach dem gebaut wurde, verwirft "
                             "verwerfen nicht. Was noch fehlt, bekommt einen neuen Auftrag in der nächsten Kaskade "
                             "(Kit-BL-452)")
    for f in dateien:
        f.unlink()
    for d in sorted((d for d in stamm.glob("stufe-*/**") if d.is_dir()), key=lambda d: len(d.parts), reverse=True):
        with contextlib.suppress(OSError):
            d.rmdir()
    if not erfasst:
        return rel, None
    try:
        commit = bausteine.committe(wurzel, erfasst, f"docs(plan): Kaskade {abschluss.kaskade(p)} - Plan verworfen, "
                                                     "keine Stufe gebaut (Kit-BL-452)")
    except bausteine.BausteinFehler as fehler:
        raise PlanFalsch(f"{p}: verworfen, aber nicht committet: {fehler}") from None
    return rel, commit


ZURUECK = "zurueckgenommen.md"


def zurueck_text(n, datum):
    """Welle S45 (Kit-BL-492): der Inhalt von <planstamm>/zurueckgenommen.md, der die Nummer n hält."""
    return (f"# Kaskade {n} — zurückgenommen\n\nDer Auftrag war hinfällig und wurde am {datum} zurückgenommen, keine "
            f"Stufe gebaut (Kit-BL-490). Die Nummer {n} bleibt vergeben: Ihre Zeilen in .budget-ledger gehören zu ihr, "
            f"und die nächste Kaskade trägt die {n + 1}; umbenannt wird keine (Kit-BL-492).\n")


def zuruecknehmen(wurzel, auftrag):
    """Welle S44 (Kit-BL-490): Nimmt einen Auftrag zurück, der hinfällig ist (das Verhalten steht schon, oder er
    beruhte auf einer falschen Vermutung): den Ordner <planstamm>/ mit Auftrag, Abnahmetests und Sequenz und den Plan
    daneben, solange keine Stufe gebaut und die Kaskade nicht abgeschlossen ist; was Git kennt, fällt in einem Commit
    nur dieser Pfade weg. Der Entwurf im Notizordner und die Zeilen in .budget-ledger bleiben. Im Feld war Kaskade 8
    so hinfällig, und der Berater wollte den Auftrag von Hand löschen. Seit Welle S45 (Kit-BL-492) bleibt im Ordner
    <planstamm>/zurueckgenommen.md (ZURUECK) und hält die Nummer: Ihre Zeilen im Ledger gehören zu ihr, und die
    nächste Kaskade trägt die nächste Nummer; im selben Commit. Liefert (die Pfade, Commit)."""
    wurzel, p = Path(wurzel), Path(auftrag).as_posix()
    stamm = p[: -len("/auftrag.md")]
    plan = stamm + ".md"
    n = abschluss.kaskade(plan)
    if not (wurzel / p).is_file():
        raise PlanFalsch(f"{p}: kein Auftrag, nichts zurückzunehmen")
    if (wurzel / Path(plan).parent / f"kaskade-{n}-abschluss.md").exists():
        raise PlanFalsch(f"{p}: Kaskade {n} ist abgeschlossen (Doc liegt); einen abgeschlossenen Auftrag nimmt "
                         "verwerfen nicht zurück")
    gebaut = abschluss.gebaute_stufen(wurzel, plan) if (wurzel / plan).is_file() else 0
    if gebaut:
        raise PlanFalsch(f"{p}: {gebaut} Stufe(n) schon gebaut; was noch fehlt, bekommt einen neuen Auftrag in der "
                         "nächsten Kaskade (Kit-BL-452)")
    dateien = ([wurzel / plan] if (wurzel / plan).is_file() else []) + sorted(
        f for f in (wurzel / stamm).rglob("*") if f.is_file())
    rel = [f.relative_to(wurzel).as_posix() for f in dateien]
    r = subprocess.run(["git", "-C", str(wurzel), "ls-files", "-z", "--", *rel], capture_output=True)
    if r.returncode != 0:
        raise PlanFalsch(f"{p}: git ls-files scheiterte: {r.stderr.decode('utf-8', 'replace').strip()[-200:]}")
    erfasst = [d for d in r.stdout.decode("utf-8", "replace").split("\0") if d]
    for f in dateien:
        f.unlink()
    for d in sorted((d for d in (wurzel / stamm).rglob("*") if d.is_dir()), key=lambda d: len(d.parts),
                    reverse=True):
        with contextlib.suppress(OSError):
            d.rmdir()
    stein = wurzel / stamm / ZURUECK  # Welle S45 (Kit-BL-492): hält die Nummer
    stein.parent.mkdir(parents=True, exist_ok=True)
    stein.write_text(zurueck_text(n, time.strftime("%Y-%m-%d")), encoding="utf-8", newline="\n")
    try:
        commit = bausteine.committe(wurzel, erfasst + [stein.relative_to(wurzel).as_posix()],
                                    f"docs(plan): Kaskade {n} - Auftrag zurückgenommen, keine Stufe gebaut "
                                    "(Kit-BL-490)")
    except bausteine.BausteinFehler as fehler:
        raise PlanFalsch(f"{p}: zurückgenommen, aber nicht committet: {fehler}") from None
    return rel, commit


def stufe_ueberfluessig(wurzel, plan, schnitt, texte, nr):
    """Sind alle Abnahmetests der Stufe nr schon gegen die Vorlagen der Stufen davor grün (Welle S27, Kit-BL-448)?
    Dann bringt die Stufe nichts Neues, und bau lehnte sie ab: „Abnahmetests ohne Änderung grün“. Je Test in einer
    Wegwerf-Kopie (selbstpruefung.gruen), für Stufe 1 gegen den Stand im Repo. Ohne lesbaren Bauauftrag nein."""
    try:
        abnahmen = bauauftrag.lies(Path(wurzel), plan, nr).abnahme
    except bauauftrag.AuftragFalsch:
        return False
    stufen = _stufen(schnitt[:nr - 1], texte)
    # Welle S98 (Kit-BL-690): dieselbe Frage stellt der Lauf jetzt gleich nach der Selbstprüfung und am Ende noch einmal
    gemerkt = schnitt[nr - 1].setdefault("ohne", {})
    davor = tuple(texte[:nr - 1]), repr([s.get("mit") for s in schnitt[:nr - 1]])
    for ab in abnahmen:
        quelle = Path(wurzel) / ab.quelle
        if not quelle.is_file():
            return False
        test = quelle.read_text(encoding="utf-8")
        if (ab.ziel, test, davor) not in gemerkt:
            gemerkt[ab.ziel, test, davor] = selbstpruefung.gruen(wurzel, stufen, test, ab.ziel)[0]
        if not gemerkt[ab.ziel, test, davor]:
            return False
    return bool(abnahmen)


# Womit eine Zeile Kommentar beginnt, je Endung; in CSS ist # der Anfang einer Regel
_KOMMENTAR = {".sh": ("#",), ".ps1": ("#", "<#"), ".php": ("#", "//", "/*", "*"), ".js": ("//", "/*", "*"), ".dart": ("//", "/*", "*"),
              ".css": ("/*",), ".html": ("<!--",)}


def _kern(text, datei):
    """Der Code in Zeilen, ohne Kommentare, Docstrings und Einrückung: Was sich daran ändert, ändert das Programm."""
    if datei.endswith(".py"):
        with contextlib.suppress(SyntaxError):
            baum = ast.parse(text)
            for k in ast.walk(baum):
                if (isinstance(k, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
                        and ast.get_docstring(k) is not None):
                    k.body = k.body[1:] or [ast.Pass()]
            return ast.unparse(baum).splitlines()
    weg = _KOMMENTAR.get(Path(datei).suffix, ())
    zeilen = (" ".join(z.split()) for z in text.splitlines())
    return [z for z in zeilen if z and not z.startswith(weg)]


def aenderung(wurzel, schnitt, texte, nr):
    """Was die Vorlage der Stufe nr an ihrer Datei ändert, als Unterschied zum Stand davor (Welle S98, Kit-BL-690);
    leer, wenn höchstens Kommentare und Leerraum anders sind."""
    datei = schnitt[nr - 1]["datei"]
    vorher = stand_vor(wurzel, schnitt, texte, nr).get(datei)
    nachher = stand_vor(wurzel, schnitt, texte, nr + 1).get(datei)
    if vorher is None:
        pfad = Path(wurzel) / datei
        vorher = pfad.read_text(encoding="utf-8", errors="replace") if pfad.is_file() else ""
    if nachher is None or _kern(vorher, datei) == _kern(nachher, datei):
        return ""
    return "\n".join(difflib.unified_diff(vorher.splitlines(), nachher.splitlines(), f"vorher/{datei}",
                                          f"nachher/{datei}", lineterm="", n=2))


def _umfang(diff):
    """Ein Unterschied aus aenderung in Kürze: die Datei und wie viele Zeilen neu und weg sind."""
    kopf, zeilen = diff.split("\n")[1], diff.split("\n")[2:]
    neu, weg = (sum(z.startswith(art) for z in zeilen) for art in "+-")
    return f"{kopf.split('/', 1)[1]}, {neu} Zeilen neu, {weg} weg"


# Welle S98 (Kit-BL-690): Im Feld sollte ein Knopf unter das Feld und ein Haken nach links. Die Tests prüften nur Texte
# und Abläufe, waren also schon gegen den alten Code grün, plan hielt, und der Berater nannte den Umbau erfüllt.
SIEHT_NICHT = ("=== DEIN TEST SIEHT DIE ÄNDERUNG NICHT ===\nDieser Test ist schon grün, bevor die Stufe etwas ändert: "
               "Er prüft nur, was es schon gibt.\n\n{test}\nDas ändert die Stufe:\n\n{diff}\nSchreib ihn neu. "
               "Mindestens ein Fall ist vor der Änderung rot und danach grün: Such im Unterschied, was ein Mensch danach anders "
               "sieht oder erlebt, oder was eine Funktion anders liefert, und prüf genau das. {wie}Was weiter gilt, "
               "darf er dazu prüfen.\n\n")
SICHTBAR = {"flutter": "Steht etwas woanders oder ist es größer, prüft er das mit a.lage(…), nie im Quelltext. ",
            "js": "Ändert sich nur der Stil, liest er dessen Datei als Text und prüft die Regel, die anders wird. ",
            "php": "Ändert sich nur der Stil, liest er dessen Datei als Text und prüft die Regel, die anders wird. "}
OHNE_GRUEN = ("schon ohne die Änderung der Stufe grün: Er prüft nur, was es schon gibt. Mindestens ein Fall muss "
              "prüfen, was der Unterschied zeigt")


def _diff_kurz(diff, zeichen=7000):
    """Der Unterschied für die Anfrage, ab zeichen Zeichen an einem Zeilenende gekürzt."""
    if len(diff) <= zeichen:
        return diff
    return diff[:zeichen].rsplit("\n", 1)[0] + "\n… (gekürzt)"


def test_zur_aenderung(wurzel, a, schnitt, texte, s):
    """Welle S98 (Kit-BL-690): Ist der Test der Stufe s schon ohne sie grün, obwohl ihre Vorlage den Code ändert, fragt
    plan den Testschreiber einmal neu und zeigt ihm den Unterschied. Der neue Test gilt, wenn er davor rot und danach
    grün ist; findet er keinen, bleibt der alte, und das Ende von plan sagt, was kein Test sieht. Liefert (Code, Satz):
    Code nur, wenn das Modell nicht erreichbar war oder ein Mensch abbrach, sonst 0."""
    wurzel, nr, plan = Path(wurzel), s["nr"], a["plan"]
    diff = aenderung(wurzel, schnitt, texte, nr)
    if not diff or not stufe_ueberfluessig(wurzel, plan, schnitt, texte, nr):
        return 0, ""
    ab = bauauftrag.lies(wurzel, plan, nr).abnahme[0]
    quelle = wurzel / ab.quelle
    test = quelle.read_text(encoding="utf-8")
    hinweis = ablauf_hinweis(schnitt, texte, nr)
    zusatz = (f"=== DER STARTBLOCK ===\n{hinweis}\n\n" if hinweis else "") + SIEHT_NICHT.format(
        test=bauauftrag.umzaeunen(test, "python"), diff=bauauftrag.umzaeunen(_diff_kurz(diff), "diff"),
        wie=SICHTBAR.get(a.get("sprache", PY).name, ""))

    def pruefen(t):
        if selbstpruefung.gruen(wurzel, _stufen(schnitt[:nr - 1], texte), t, ab.ziel)[0]:
            return [OHNE_GRUEN]
        gruen, rot, _ = pruefe_stufe(wurzel, plan, schnitt, texte, nr, t)
        return [] if gruen else [f"gegen die Vorlagen rot: {_rot_kern(rot)}"]
    quelle.unlink()
    try:
        erg = abnahmetest.abnahme_lokal(wurzel, plan, nr, zusatz=zusatz, modell=MODELL, pruefen=pruefen,
                                        stand=stand_vor(wurzel, schnitt, texte, nr))
    except BaseException:
        quelle.write_text(test, encoding="utf-8", newline="\n")
        raise
    if erg["code"] == 0:
        return 0, f"Der Test der Stufe {nr} sah ihre Änderung erst nicht und ist neu geschrieben (Kit-BL-690)"
    quelle.write_text(test, encoding="utf-8", newline="\n")
    if erg["code"] in (6, 7):
        return 0, ""
    return erg["code"], f"Testschreiber Code {erg['code']}: {'; '.join(erg['fehler'])}"


def ueberfluessige_zusammenlegen(wurzel, a, schnitt, texte, fokus):
    """Welle S27 (Kit-BL-448): Solange die letzte Stufe nichts Neues bringt (stufe_ueberfluessig) und es eine davor
    gibt, entfällt sie. Ihre Abnahmetests wandern zur Stufe davor (abnahme_dazu, die Quelle nach
    <planstamm>/stufe-<nr-1>/): Gegen deren Vorlagen sind sie grün, kein Test geht verloren. Danach steht der Plan neu
    da. Im Feld (Kaskade 2) war Stufe 2 nach Stufe 1 schon grün, bau lehnte sie zweimal ab, und der Mensch musste
    entscheiden. schnitt und texte ändern sich an Ort und Stelle; liefert die Nummern der Stufen, die entfielen."""
    wurzel, entfallen = Path(wurzel), []
    stamm = wurzel / a["plan"][:-3]
    while len(schnitt) > 1 and stufe_ueberfluessig(wurzel, a["plan"], schnitt, texte, len(schnitt)):
        nr, davor = len(schnitt), schnitt[-2]
        diff = aenderung(wurzel, schnitt, texte, nr)
        if diff:  # Welle S98 (Kit-BL-690): Die Vorlage geht verloren, und niemand merkte es
            a.setdefault("ungesehen", {})[nr] = _umfang(diff)
        for ab in bauauftrag.lies(wurzel, a["plan"], nr).abnahme:
            neu = stamm / f"stufe-{nr - 1}" / ab.ziel
            neu.parent.mkdir(parents=True, exist_ok=True)
            os.replace(wurzel / ab.quelle, neu)
            davor["abnahme_dazu"] = [*davor.get("abnahme_dazu", []), ab.ziel]
        shutil.rmtree(stamm / f"stufe-{nr}", ignore_errors=True)
        del schnitt[-1], texte[-1]
        entfallen.append(nr)
        a["entfallen"] = sorted({*a.get("entfallen", ()), nr})  # Welle S38 (Kit-BL-474): plan_text nennt sie
        with open(wurzel / a["plan"], "w", encoding="utf-8", newline="\n") as f:
            f.write(plan_text(a, schnitt, texte, fokus))
    return entfallen


# stand liest daraus die Stufe und was sie ändert (stand.nichts_neues)
UNGESEHEN = ("Stufe {nr}: Kein Test sieht, was ihre Vorlage ändert ({was}). Ihre Abnahmetests sind schon ohne die "
             "Änderung grün, auch nach einer zweiten Fassung; erfüllt ist der Auftrag damit nicht (Kit-BL-690).")


def ueberfluessig_halt(wurzel, a, schnitt, texte):
    """(Exit-Code, Meldung) für eine Stufe, die nach dem Zusammenlegen noch nichts Neues bringt (Welle S27, BL-448),
    sonst None: Stufe 1 heißt Exit 7, offen für den Menschen (steht der Auftrag schon, oder prüfen die Tests nichts?);
    eine Stufe mitten im Plan Exit 6, der Plan ist rot. Ändert ihre Vorlage den Code, steht das Verhalten nicht schon
    da, es sieht nur kein Test (UNGESEHEN; Welle S98, Kit-BL-690)."""
    for s in schnitt:
        if not stufe_ueberfluessig(wurzel, a["plan"], schnitt, texte, s["nr"]):
            continue
        diff = aenderung(wurzel, schnitt, texte, s["nr"])
        if diff:
            return 7 if s["nr"] == 1 else 6, (f"Plan geschrieben: {a['plan']}; "
                                              + UNGESEHEN.format(nr=s["nr"], was=_umfang(diff)))
        if s["nr"] == 1:
            return 7, (f"Plan geschrieben: {a['plan']}; Stufe 1 bringt nichts Neues: Ihre Abnahmetests sind schon ohne "
                       "Änderung grün. Steht das Verhalten schon, braucht es keinen Bau; sonst prüfen die Tests nichts "
                       "(Kit-BL-448).")
        return 6, (f"Plan geschrieben: {a['plan']}; Stufe {s['nr']} bringt nichts Neues: Ihre Abnahmetests sind schon "
                   f"nach Stufe {s['nr'] - 1} grün, und danach folgen noch Stufen (Kit-BL-448).")
    return None


def _datei_zeilen(p, rel, sprache=PY):
    """Die Zeilen einer Datei in der Übersicht: der Pfad und die erste Zeile des Docstrings, darunter je Name oberster
    Ebene eine eingerückte Zeile; in Bash (Welle S8b1) die erste Kommentarzeile nach dem Shebang und je Teil eine
    Zeile (name(), NAME= oder start). Eine Datei, die sich nicht lesen lässt, steht mit (nicht lesbar) da, eine ohne
    Inhalt mit (leer): Sonst erfand der Schnitt, was in einer __init__.py steht, und ließ es entfernen (Kit-BL-831)."""
    text = p.read_text(encoding="utf-8", errors="replace").lstrip(chr(0xFEFF))
    if not text.strip():
        return [f"{rel} (leer)"]
    if sprache.name == "js":  # Welle S75b (Kit-BL-395)
        return _js_zeilen(p, rel, text)
    if sprache.name == "php":  # Welle S84a (Kit-BL-582)
        return _php_zeilen(p, rel, text)
    if sprache.name == "flutter":  # Welle S92 (Kit-BL-396)
        return _flutter_zeilen(rel, text)
    if sprache.name == "pwsh":  # Welle S111 (Kit-BL-387)
        return _pwsh_zeilen(rel, text)
    if sprache.name != "python":
        try:
            teile = bashteile.teile(text)
        except bashteile.TeilFalsch:
            return [f"{rel} (nicht lesbar)"]
        kommentar = next((z.lstrip("#").strip() for z in text.split("\n")[:12]
                          if z.startswith("#") and not z.startswith("#!") and z.lstrip("#").strip()), "")
        zeilen = [f"{rel}: {kommentar}"]
        for t in teile:
            if t.art == "funktion":
                zeilen.append(f"  {t.name}()")
            elif t.art == "zuweisung":
                zeilen.append(f"  {t.name}=")
            elif t.art == "start":
                zeilen.append(f"  {bashteile.START} (Startblock)")
        return zeilen
    try:
        baum = ast.parse(text)
    except SyntaxError:
        return [f"{rel} (nicht lesbar)"]
    zeilen = [f"{rel}: {(ast.get_docstring(baum) or '').split(chr(10))[0]}"]
    for k in baum.body:
        if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef)):
            zeilen.append(f"  def {k.name}({ast.unparse(k.args)})")
        elif isinstance(k, ast.ClassDef):
            zeilen.append(f"  class {k.name}")
        else:
            zeilen += [f"  {z.id}" for z in getattr(k, "targets", []) if isinstance(z, ast.Name)]
    return zeilen


def _js_zeilen(p, rel, text):
    """Die Zeilen einer Datei in JavaScript in der Übersicht (Welle S75b): der Pfad und die erste Zeile des Kommentars
    oben, darunter je Teil eine Zeile (die Zeile der Deklaration ohne Rumpf, class Name oder Name =); eine Seite oder
    ein Stil als eine Zeile."""
    if p.suffix != ".js":
        return [f"{rel}: {'die Seite' if p.suffix == '.html' else 'der Stil'} ({p.suffix[1:].upper()}, als Ganzes)"]
    try:
        alle = jsteile.teile(text)
    except jsteile.TeilFalsch:
        return [f"{rel} (nicht lesbar)"]
    kommentar = next((z.strip().lstrip("/*").strip(" */") for z in text.split("\n")[:12]
                      if z.strip().startswith(("//", "/*", "*")) and z.strip().lstrip("/*").strip(" */")), "")
    zeilen = [f"{rel}: {kommentar}"]
    for t in alle:
        kopf = next((z.strip() for z in t.zeilen if z.strip() and not z.strip().startswith(("//", "/*", "*"))), "")
        if t.art == "funktion":
            zeilen.append("  " + kopf.split("{")[0].strip())
        elif t.art == "klasse":
            zeilen.append(f"  class {t.name}")
        elif t.art == "zuweisung":
            zeilen.append(f"  {t.name} =")
    return zeilen


def _php_zeilen(p, rel, text):
    """Die Zeilen einer Datei in PHP in der Übersicht (Welle S84a, Kit-BL-582): der Pfad und die erste Zeile des
    Kommentars oben, darunter je Teil eine Zeile (der Kopf der function ohne Rumpf, class Name oder const NAME); eine
    Seite in PHP oder ein Stil als eine Zeile."""
    if p.suffix != ".php":
        return [f"{rel}: der Stil (CSS, als Ganzes)"]
    if phpteile.ist_seite(text):
        return [f"{rel}: eine Seite (PHP mit HTML, als Ganzes)"]
    try:
        alle = phpteile.teile(text)
    except phpteile.TeilFalsch:
        return [f"{rel} (nicht lesbar)"]
    kommentar = next((z.strip().lstrip("/*#").strip(" */") for z in text.split("\n")[:12]
                      if z.strip().startswith(("//", "/*", "*", "#")) and not z.strip().startswith("#[")
                      and z.strip().lstrip("/*#").strip(" */")), "")
    zeilen = [f"{rel}: {kommentar}"]
    for teil in alle:
        kopf = next((z.strip() for z in teil.zeilen if z.strip() and not z.strip().startswith(("//", "/*", "*", "#"))),
                    "")
        if teil.art == "funktion":
            zeilen.append("  " + kopf.split("{")[0].strip())
        elif teil.art == "klasse":
            zeilen.append(f"  class {teil.name}")
        elif teil.art == "konstante":
            zeilen.append(f"  const {teil.name}")
    return zeilen


KOPF_ZEICHEN = 320  # eine Klasse mit Konstruktor und Methoden steht in einer Zeile


def _pwsh_zeilen(rel, text):
    """Die Zeilen einer Datei in PowerShell in der Übersicht (Welle S111, Kit-BL-387): der Pfad und die erste Zeile ihres
    ersten Kommentars, darunter je Funktion ihr Name mit den Parametern (so ruft man sie) und je Konstante ihr Name; das
    Programm als eine Zeile mit seinen Parametern."""
    try:
        alle = pwshteile.teile(text)
    except pwshteile.TeilFalsch:
        return [f"{rel} (nicht lesbar)"]
    kommentar = next((z.strip().lstrip("<#").strip(" #>") for z in text.split("\n")[:12]
                      if z.strip().startswith(("#", "<#")) and not z.startswith("#!") and z.strip(" <#>")), "")
    koepfe = {n.lower(): p for n, p in aufrufe.koepfe(wege.SPRACHEN["pwsh"], text).items()}
    if pwshteile.ist_programm(text):
        kopf = aufrufe.koepfe(wege.SPRACHEN["pwsh"], "function Programm {\n" + "\n".join(
            z for t in alle if t.art == "kopf" for z in t.zeilen) + "\n}\n").get("Programm", [])
        zeilen = [f"{rel}: das Programm, als Ganzes" + (f" ({kommentar})" if kommentar else "")
                  + (f", param({', '.join(kopf)})" if kopf else "")]
    else:
        zeilen = [f"{rel}: {kommentar}"]
    for t in alle:
        if t.art == "funktion":
            zeilen.append(f"  {t.name}({', '.join(koepfe.get(t.name.lower(), []))})"[:KOPF_ZEICHEN])
        elif t.art == "klasse":
            zeilen.append(f"  class {t.name}")
        elif t.art == "konstante":
            zeilen.append(f"  ${t.name}")
    return zeilen


def _dart_klasse(name, ganz):
    """Eine Klasse in Dart in einer Zeile (Welle S92): ihr Kopf, ihr Konstruktor, in dem statt this.<feld> der Typ des
    Feldes steht, und, wenn sie kein Widget und kein State ist, ihre benannten Konstruktoren (<Name>.fromJson) und
    öffentlichen Methoden. ganz ist ihr Code ohne Kommentare in einer Zeile."""
    kopf = ganz.split("{")[0].strip()
    maske = dartteile.maske(ganz)
    rumpf = maske.find("{") + 1
    glieder, tiefe, anfang = [], 0, rumpf  # die Glieder der Klasse: je Feld, Konstruktor oder Methode ein Bereich
    for i in range(rumpf, len(maske)):
        tiefe += {"{": 1, "(": 1, "[": 1, "}": -1, ")": -1, "]": -1}.get(maske[i], 0)
        if tiefe < 0:
            break
        if not tiefe and maske[i] in ";}" and not maske[i + 1:].lstrip().startswith((";", ",", ")")):
            glieder.append((anfang, i + 1))
            anfang = i + 1
    typen, methoden, bau = {}, [], ""
    for a, b in glieder:
        glied = ganz[a:b].strip()
        feld = re.match(r"(?:late\s+)?(?:final\s+)?([^=;:]+?)\s+(\w+)\s*(?:=[^=>].*)?;$", glied)
        if feld and not glied.startswith(("static ", "const ")) and "=>" not in glied.split("=", 1)[0]:
            typen[feld.group(2)] = feld.group(1)
            continue
        benannt = re.match(rf"(?:(?:const|factory)\s+)*({re.escape(name)}\.(?!_)\w+)\(", glied)
        if benannt:
            methoden.append(glied[benannt.start(1):dartteile._zu(dartteile.maske(glied), benannt.end() - 1) + 1])
            continue
        auf = re.match(r"(?:const\s+)?([\w<>?, ]*?)\b(\w+)\(", glied)
        if not auf:
            continue
        zu = dartteile._zu(dartteile.maske(glied), auf.end() - 1)
        if auf.group(2) == name and not auf.group(1).strip():
            bau = bau or glied[auf.start(2):zu + 1]
        elif auf.group(1).strip() and not auf.group(2).startswith("_"):
            methoden.append(glied[:zu + 1].removeprefix("@override ").strip())
    if bau:
        bau = re.sub(r"\bthis\.(\w+)", lambda m: f"{typen[m.group(1)]} {m.group(1)}" if m.group(1) in typen
                     else m.group(0), bau)
        kopf += f" \u2014 {bau}"
    if methoden and not re.search(r"\bextends\s+(?:\w*Widget\b|State<)", kopf):
        kopf += "; " + "; ".join(methoden)
    return kopf


def _flutter_zeilen(rel, text):
    """Die Zeilen einer Datei in Dart in der Übersicht (Welle S92, Kit-BL-396): der Pfad und die erste Zeile ihres
    ersten Kommentars, darunter je Teil eine Zeile: der Kopf der Funktion, bei einer Klasse ihr Kopf und ihr
    Konstruktor mit den Typen seiner Felder (so ruft man ein Widget) und, wenn sie kein Widget ist, ihre Methoden; bei
    einem Wert sein Name."""
    try:
        alle = dartteile.teile(text)
    except dartteile.TeilFalsch:
        return [f"{rel} (nicht lesbar)"]
    kommentar = next((z.strip().lstrip("/*").strip(" */") for z in text.split("\n")[:20]
                      if z.strip().startswith(("//", "/*", "*")) and z.strip().lstrip("/*").strip(" */")), "")
    zeilen = [f"{rel}: {kommentar}"]
    for t in alle:
        if not t.name:
            continue
        code = [z for z in dartteile._lex("\n".join(t.zeilen))[2].split("\n") if not z.strip().startswith("@")]
        ganz = " ".join(" ".join(code).split())
        if t.art == "konstante":
            zeilen.append(f"  {ganz.split('=')[0].strip().rstrip(';')}")
            continue
        kopf = re.split(r"\s*(?:\{(?!\s*(?:super|this|required)\b)|=>)", ganz, maxsplit=1)[0]
        if t.art == "klasse":
            kopf = ganz.split(";")[0] if ganz.startswith("enum") else _dart_klasse(t.name, ganz)
        else:  # eine Funktion mit benannten Parametern: die Klammer { gehört zu ihnen
            m = re.search(rf"\b{re.escape(t.name.rstrip('='))}\s*(?:<[^(]*>)?\s*\(", ganz)
            if m:
                kopf = ganz[:dartteile._zu(dartteile.maske(ganz), m.end() - 1) + 1]
        zeilen.append(f"  {kopf[:KOPF_ZEICHEN]}")
    return zeilen


def _dateien_der_sprache(src, wurzel, sprache):
    """Die Dateien unter src mit einer Endung aus _endungen, sortiert nach dem Pfad relativ zur Wurzel."""
    return sorted((p for e in _endungen(sprache) for p in src.rglob(f"*{e}")),
                  key=lambda q: q.relative_to(wurzel).as_posix())


def uebersicht(wurzel, text="", sprache=PY):
    """Die Übersicht über src/: ist die Token-Zahl der flachen Übersicht nicht mehr als GRENZE_UEBERSICHT_TOKEN,
    die flache Übersicht; sonst gestaffelt \u2014 je Ordner mit .py-Dateien (in Bash .sh) direkt in ihm eine Zeile
    (Pfad mit Schrägstrich, Leerzeichen, in Klammern die Zahl, Leerzeichen, Module), danach je genanntem Ordner
    (sortiert) die Detailzeilen der Dateien direkt in ihm im Format der flachen Übersicht."""
    if not _uebersicht_grenze(wurzel, *_s(sprache)):
        return _uebersicht_flach(wurzel, *_s(sprache))
    wurzel = Path(wurzel)
    src = wurzel / kitpfade.produktivcode()
    ordner_dateien = {}
    for p in _dateien_der_sprache(src, wurzel, sprache):  # Welle S75b: in JavaScript auch .html und .css
        ordner = p.parent.relative_to(wurzel).as_posix()
        ordner_dateien.setdefault(ordner, []).append(p)
    zeilen = [f"{o}/ ({len(d)} Module)" for o, d in sorted(ordner_dateien.items())]
    for ordner in sorted(_genannte_ordner(text, *_s(sprache))):
        if ordner not in ordner_dateien:
            continue
        for p in ordner_dateien[ordner]:
            zeilen += _datei_zeilen(p, p.relative_to(wurzel).as_posix(), sprache)
    return "\n".join(zeilen) + "\n"


def _uebersicht_flach(wurzel, sprache=PY):
    """Die flache Übersicht über alle .py-Dateien (in Bash .sh) unter src/ (rglob, sortiert nach dem Pfad relativ
    zur Wurzel): je Datei die Zeilen aus _datei_zeilen."""
    wurzel = Path(wurzel)
    zeilen = []
    for p in _dateien_der_sprache(wurzel / kitpfade.produktivcode(), wurzel, sprache):
        zeilen += _datei_zeilen(p, p.relative_to(wurzel).as_posix(), sprache)
    return "\n".join(zeilen) + "\n"


def _uebersicht_grenze(wurzel, sprache=PY):
    """True, wenn die Token-Zahl der flachen Übersicht (bauauftrag.schaetze über _uebersicht_flach) mehr als
    GRENZE_UEBERSICHT_TOKEN ist; uebersicht und schnitt_lesen nutzen diese Funktion gemeinsam."""
    return bauauftrag.schaetze(_uebersicht_flach(wurzel, *_s(sprache))) > GRENZE_UEBERSICHT_TOKEN


def stuecke(wurzel, dateien, stand=None):
    """Die Dateien ganz, je nach einer Zeile --- <Pfad> --- im Codezaun (bauauftrag.umzaeunen); leer ohne Datei. Trägt
    stand eine davon (stand_vor), gilt sein Text, und die Zeile sagt es (Welle S98, Kit-BL-698): Ändern zwei Stufen
    dieselbe Datei, sah die zweite sie sonst, wie sie vor der Kaskade war."""
    teile = []
    for d in dateien:
        inhalt = (stand or {}).get(d)
        nach = " (mit den Änderungen der früheren Stufen)" if inhalt is not None else ""
        if inhalt is None:
            inhalt = (Path(wurzel) / d).read_text(encoding="utf-8", errors="replace")
        teile.append(f"--- {d}{nach} ---\n" + bauauftrag.umzaeunen(inhalt,
                                                                   bauauftrag.SPRACHE.get(Path(d).suffix, "")))
    return "\n".join(teile)


_FELD = re.compile(r"(?:[-*+]\s+)?(?:\*\*(neu|aendern|ändern|funktion(?:en)?|inhalt|weg)(?::\*\*|\*\*:)|"
                   r"(neu|aendern|ändern|funktion(?:en)?|inhalt|weg):)\s*(.*)")


def _neu_oder_aendern(s, da, wurzel, angelegt, ganz, flach):
    """Welle S98 (Kit-BL-698): aendern für eine Datei, die es noch nicht gibt, heißt neu, wenn keine ähnlich heißt
    (sonst ist es ein Verschreiber) und sie dort liegen darf (flach: ohne Unterordner); neu für eine, die es gibt, heißt
    aendern, wenn die Stufe Funktionen nennt oder die Datei als Ganzes schreibt. Im Feld kostete so eine Zeile einen
    ganzen Versuch, 92 s. Liegt eine Datei dieses Namens in einem anderen Ordner, ist sie gemeint, und das Modell
    bekommt den Weg gesagt."""
    datei, prod = s["datei"], kitpfade.produktivcode()
    if s["neu"]:
        return not (da and (s["funktionen"] or ganz))
    endung = Path(datei).suffix
    if da or not endung or not kitpfade.unter(datei, prod) or flach and "/" in datei[len(prod) + 1:]:
        return False
    alle = [p.relative_to(wurzel).as_posix() for p in (Path(wurzel) / prod).rglob(f"*{endung}")]
    alle += [a for a in angelegt if a.endswith(endung)]
    return (Path(datei).name not in [Path(a).name for a in alle]
            and not difflib.get_close_matches(datei, alle, 1, 0.85))


def schnitt_lesen(text, wurzel, sprache=PY, weg=()):
    """Der Schnitt aus der Antwort: je Stufe ein dict mit nr, titel, datei, neu (True bei neu:), funktionen (Liste)
    und inhalt. Eine Stufe beginnt mit einer Überschrift Stufe <n>; darunter zählen nur die Zeilen neu:, aendern:,
    funktion: (Namen durch Komma getrennt, Backticks fallen weg) und inhalt:. NichtInForm mit allen Fehlern: keine
    Stufe, mehr als STUFEN_HOECHSTENS, Nummern nicht 1 bis n, nicht genau eine Zeile neu: oder aendern:, eine Datei
    nicht als src/<name>.py, neu und die Datei gibt es schon, aendern und die Datei gibt es weder unter wurzel noch
    aus einer früheren Stufe, aendern ohne funktion, ein Name, der keiner ist, Titel oder inhalt leer. In Bash (Welle
    S8b1) ist die Datei src/<name>.sh, der Name darf - tragen, und funktion nennt Funktionen, Zuweisungen oder
    bashteile.START. Ein Wert aus KEINE_FUNKTION (ein Strich, „keine“) heißt: keine Funktion (Welle S78b,
    Kit-BL-584). Seit Welle S98 (Kit-BL-698) gilt eine Zeile auch als Punkt einer Liste oder fett, inhalt geht bis zur
    nächsten leeren Zeile, addiere(a, b) heißt addiere, Rechner.addiere heißt Rechner, und was neu ist, sagt die Datei
    (_neu_oder_aendern). Seit Welle S134 (Kit-BL-813) nennt weg: eine Datei, die wegfällt; sie steht danach in schnitt.weg,
    mit denen aus weg, die der Auftrag selbst nennt, und keine Stufe ändert sie mehr (wegfall.trennen)."""
    stufen, fehler, angelegt, im_inhalt = [], [], set(), False
    gestaffelt = _uebersicht_grenze(wurzel, *_s(sprache))
    prod = kitpfade.produktivcode()  # Welle S5c: im Kit aus TEAM_PRODUKTIVCODE (Vorgabe src)
    pr, st = re.escape(prod), _stamm(sprache)
    en = "(?:" + "|".join(re.escape(e) for e in _endungen(sprache)) + ")"  # Welle S75b: .js, .html, .css
    ganze = tuple(wege.GANZE.get(sprache.name, {}))
    for zeile in text.replace("\r\n", "\n").split("\n"):
        m = re.fullmatch(r"#{2,4} *Stufe +(\d+)[ :\u2013\u2014-]*(.*?) *", zeile.strip())
        if m:
            stufen.append({"nr": int(m.group(1)), "titel": m.group(2), "datei": [], "neu": False, "funktionen": [],
                           "inhalt": ""})
            im_inhalt = False
            continue
        m = _FELD.fullmatch(zeile.strip())
        if stufen and m:
            s, schluessel, wert = stufen[-1], m.group(1) or m.group(2), m.group(3).strip().strip("`").strip()
            im_inhalt = schluessel == "inhalt"
            if schluessel.startswith("funktion"):  # Welle S78b (Kit-BL-584): ein Strich oder „keine“ ist keine
                namen = (w.strip().strip("`").strip() for w in re.sub(r"\([^()]*\)", "", wert).split(","))
                s["funktionen"] += [w for w in namen if w and w.lower() not in KEINE_FUNKTION]
            elif im_inhalt:
                s["inhalt"] = wert
            elif schluessel == "weg":  # Welle S134 (Kit-BL-813)
                s.setdefault("weg", []).extend(re.findall(r"[\w.-]+(?:/[\w.-]+)+", wert))
            else:
                s["datei"].append(wert)
                s["neu"] = schluessel == "neu"
        elif im_inhalt:
            im_inhalt = bool(zeile.strip()) and not zeile.strip().startswith(("```", "---", "#"))
            if im_inhalt:
                stufen[-1]["inhalt"] = f"{stufen[-1]['inhalt']} {zeile.strip()}".strip()
        elif stufen and (m := re.fullmatch(r"(?:[-*+]\s+)?`?([\w.-]+(?:/[\w.-]+)+)`?", zeile.strip())):
            # Welle S134 (Kit-BL-813): ein Pfad ohne neu:, aendern: oder weg: davor. Lässt der Auftrag die Datei
            # wegfallen, ist das gemeint; sonst nennt die Meldung ihn
            if m.group(1) in weg:
                stufen[-1].setdefault("weg", []).append(m.group(1))
            else:
                stufen[-1]["ohne"] = m.group(1)
    if not stufen:
        raise NichtInForm(f"keine Stufe: je Stufe eine Zeile ## Stufe <n> {STRICH} <Titel>")
    nummern = [s["nr"] for s in stufen]
    if nummern != list(range(1, len(nummern) + 1)):
        fehler.append("Stufen nicht 1 bis n: " + ", ".join(map(str, nummern)))
    stufen, weg, falsch = wegfall.trennen(stufen, wurzel, weg)
    fehler += falsch
    if len(stufen) > STUFEN_HOECHSTENS:
        fehler.append(f"{len(stufen)} Stufen, höchstens {STUFEN_HOECHSTENS}")
    for s in stufen:
        wo, ohne = f"Stufe {s['nr']}", s.pop("ohne", None)
        if len(s["datei"]) != 1:
            fehler.append(f"{wo}: genau eine Zeile neu: oder aendern:, gefunden {len(s['datei'])}"
                          + (f"; vor {ohne} fehlt neu:, aendern: oder weg:" if ohne and not s["datei"] else ""))
        else:
            d = s["datei"] = s["datei"][0]
            start = sprache.name == "js" and _startet(wurzel, d, angelegt)  # Welle S106 (Kit-BL-725)
            s["neu"] = _neu_oder_aendern(s, d in angelegt or (Path(wurzel) / d).is_file(), wurzel, angelegt,
                                         start or bool(ganze) and d.endswith(ganze)
                                         or sprache.name == "php" and php_seite(d)
                                         or sprache.name == "pwsh" and pwsh_programm(d),
                                         sprache.name in ("python", "bash") and not gestaffelt)
            if sprache.name == "js":  # Welle S79 (Kit-BL-587): die Ordner nach Aufgabe, auch in der flachen Übersicht
                fehler += _js_datei_fehler(d, s["neu"], wo, wurzel, angelegt, pr, st, en, _endungen(sprache))
            elif sprache.name == "php":  # Welle S84a (Kit-BL-582): die Ordner von Anfang an
                fehler += _php_datei_fehler(d, s["neu"], wo, wurzel, angelegt, pr, st, en, _endungen(sprache))
            elif sprache.name == "flutter":  # Welle S92 (Kit-BL-396): ebenso
                fehler += _flutter_datei_fehler(d, s["neu"], wo, wurzel, angelegt, pr, st, en, _endungen(sprache))
            elif sprache.name == "pwsh":  # Welle S111 (Kit-BL-387): ebenso
                fehler += _pwsh_datei_fehler(d, s["neu"], wo, wurzel, angelegt, pr, st, en, _endungen(sprache))
            elif gestaffelt:
                if not re.fullmatch(rf"{pr}/(?:[A-Za-z0-9_]+/)*{st}+{en}", d):
                    fehler.append(_test_oder(d, f"{wo}: {d} ist keine Datei in {prod}/"))
                elif s["neu"] and (d in angelegt or (Path(wurzel) / d).exists()):
                    fehler.append(f"{wo}: neu: {d}, die Datei gibt es schon")
                elif not s["neu"] and d not in angelegt and not (Path(wurzel) / d).is_file():
                    fehler.append(f"{wo}: aendern: {d}, die Datei gibt es nicht")
            else:
                if re.fullmatch(rf"{pr}/{st}+{en}", d):
                    if s["neu"] and (d in angelegt or (Path(wurzel) / d).exists()):
                        fehler.append(f"{wo}: neu: {d}, die Datei gibt es schon")
                    elif not s["neu"] and d not in angelegt and not (Path(wurzel) / d).is_file():
                        fehler.append(f"{wo}: aendern: {d}, die Datei gibt es nicht")
                elif re.fullmatch(rf"{pr}/(?:[A-Za-z0-9_]+/)+{st}+{en}", d):
                    if s["neu"] or not (Path(wurzel) / d).is_file():
                        fehler.append(
                            f"{wo}: {d} ist eine Datei in einem Unterordner von {prod}/, Unterordner erst "
                            f"ab der gestaffelten Übersicht")
                else:
                    fehler.append(_test_oder(d, f"{wo}: {d} ist keine Datei {prod}/<name>"
                                                f"{' oder '.join(_endungen(sprache))}"))
            if s["neu"]:
                angelegt.add(d)
            elif start:  # nennt der Schnitt trotzdem Namen, fallen sie weg: Ein Zaun hielte den Bau auf
                s["start"], s["funktionen"] = True, []
            elif sprache.name == "pwsh" and pwsh_programm(d):  # Welle S111 (Kit-BL-387): ebenso
                s["funktionen"] = []
            elif (ganze and d.endswith(ganze)) or (sprache.name == "php" and php_seite(d)):
                if s["funktionen"]:  # Welle S75b: eine Seite oder ein Stil hat keine Teile (S84a: auch in PHP)
                    fehler.append(f"{wo}: {d} schreibt die Stufe als Ganzes, ohne Zeile funktion")
            elif not s["funktionen"]:
                fehler.append(f"{wo}: aendern ohne Zeile funktion")
        if sprache.name == "python":  # Welle S61 (Kit-BL-546): der Startblock gehört zu main
            s["funktionen"] = list(dict.fromkeys("main" if re.search(r"__main__|__name__", w) else w
                                                 for w in s["funktionen"]))
        if sprache.name == "pwsh":  # Welle S111 (Kit-BL-387): $script:WAEHRUNG ist die Konstante WAEHRUNG
            s["funktionen"] = [re.sub(r"^\$(?:script:)?", "", w) for w in s["funktionen"]]
        if sprache.name == "bash":  # Welle S134 (Kit-BL-825): Die Übersicht nennt eine Zuweisung ort=
            s["funktionen"] = list(dict.fromkeys(w.removesuffix("=") for w in s["funktionen"]))
        if sprache.name != "bash":  # Welle S92 (Kit-BL-396): Posten.fromJson gehört zur Klasse Posten; seit S98 überall
            s["funktionen"] = list(dict.fromkeys(re.split(r"\.|::", w)[0] for w in s["funktionen"]))
        falsch = [w for w in s["funktionen"] if not (w.isidentifier() if sprache.name in ("python", "php") else
                                                         re.fullmatch(r"[A-Za-z_$][\w$]*", w)
                                                         if sprache.name in ("js", "flutter") else
                                                         re.fullmatch(r"[A-Za-z_][\w:.-]*", w))]
        if falsch:
            fehler.append(f"{wo}: funktion {', '.join(falsch)} ist kein Name")
        if not s["titel"] or not s["inhalt"]:
            fehler.append(f"{wo}: Titel oder inhalt fehlt")
    if fehler:
        raise NichtInForm("; ".join(fehler))
    if weg:
        stufen = _neu_nummerieren(stufen)
    if sprache.name == "js":
        stufen = _seite_zuerst(stufen)
    elif sprache.name == "php":  # ein Kopf, den andere Seiten laden, bleibt, wo er ist: Die neue Seite braucht ihn
        seiten = absturzprobe.seiten(wurzel)
        stufen = _geaenderte_seite_danach(stufen, lambda datei: php_seite(datei) and (
            f"/{Path(datei).name}" in seiten or not (Path(wurzel) / datei).is_file()))
    schnitt = wegfall.Schnitt(stufen)
    schnitt.weg = weg
    return schnitt


def _seite_zuerst(stufen):
    """Welle S105 (Kit-BL-722): Eine neue Seite steht vor dem ersten Modul am DOM und vor src/main.js. Ihre ids sind, was
    der Code sucht, und die Tests der Module laden sie. Vorher kam sie zuletzt: Der Testschreiber baute ihre Elemente
    nach, 20 000 bis 36 000 Token lang, und keiner merkte, dass Seite und Code nicht zusammenpassten. Danach
    _geaenderte_seite_danach."""
    folge = list(stufen)
    for seite in [s for s in stufen if s["neu"] and s["datei"].endswith(".html")]:
        i = folge.index(seite)
        am_dom = [k for k, s in enumerate(folge[:i]) if s["datei"].endswith(".js")
                  and not any(o in s["datei"] for o in ("/logik/", "/daten/"))]
        if am_dom:
            folge.insert(am_dom[0], folge.pop(i))
    return _geaenderte_seite_danach(folge, lambda datei: datei.endswith(".html"))


def _geaenderte_seite_danach(stufen, ist_seite):
    """Welle S128 (Kit-BL-798): Eine Seite, die es schon gibt, ändert der Plan erst, wenn seine neuen Seiten stehen. Im
    Feld zogen zwei Abschnitte auf eigene Seiten um, und der Schnitt nahm sie zuerst von der alten: Nach dieser Stufe
    standen ihre Texte nirgends, die Links führten ins Leere, und den alten Test, der die Texte verlangt, konnte niemand
    passend umschreiben. Der Plan hielt nach zehn Minuten an. Eine neue Seite braucht von der alten nichts; was sie an
    Code lädt, steht weiter vor ihr. Nummeriert die Stufen neu, auch wo ein Text sie nennt."""
    letzte = max((i for i, s in enumerate(stufen) if s["neu"] and ist_seite(s["datei"])), default=-1)
    danach = [s for s in stufen[:max(letzte, 0)] if not s["neu"] and ist_seite(s["datei"])]
    return _neu_nummerieren([s for s in stufen[:letzte + 1] if s not in danach] + danach + stufen[letzte + 1:])


def _neu_nummerieren(folge):
    """Die Stufen in dieser Folge mit neuen Nummern, auch wo ein Text sie nennt."""
    neu = {str(s["nr"]): str(n) for n, s in enumerate(folge, 1)}
    for s in folge:
        s["nr"] = int(neu[str(s["nr"])])
        for feld in ("titel", "inhalt"):
            s[feld] = re.sub(r"\b(Stufe )(\d+)\b", lambda m: m.group(1) + neu.get(m.group(2), m.group(2)),
                             s.get(feld) or "")
    return folge


def schnitt_text(schnitt):
    """Der Schnitt als Text für die nächsten Anfragen: je Stufe die Überschrift, neu: oder aendern:, funktion: (wenn
    da) und inhalt:."""
    zeilen = []
    for s in schnitt:
        zeilen += [f"## Stufe {s['nr']} {STRICH} {s['titel']}", f"{'neu' if s['neu'] else 'aendern'}: {s['datei']}"]
        if s["funktionen"]:
            zeilen.append("funktion: " + ", ".join(s["funktionen"]))
        zeilen.append(f"inhalt: {s['inhalt']}")
    return "\n".join(zeilen) + "\n" + wegfall.schnitt_satz(getattr(schnitt, "weg", ()))


_CODE = re.compile(r"^(`{3,})[ \t]*([A-Za-z]*)[^\n]*\n(.*?)^\1[ \t]*$", re.M | re.S)


class Stufe(tuple):
    """(Datei, Code, neu) einer Stufe, so wie die Selbstprüfung sie einsetzt; mit: was das Kit für sie in anderen
    Dateien nachzog, {Datei: [(alte Zeilen, neue Zeilen)]} (nachzug, Welle S92a, Kit-BL-654)."""
    mit = {}


def _stufen(schnitt, texte):
    """Die Stufen des Schnitts mit dem Code ihrer Vorlagen als Liste aus Stufe."""
    stufen = []
    for s, text in zip(schnitt, texte):
        stufen.append(Stufe((s["datei"], _CODE.findall(text)[0][2], s["neu"])))
        stufen[-1].mit = s.get("mit", {})
    return stufen


def vorlage_lesen(text, neu=True, sprache=PY):
    """Der Text einer Stufe aus der Antwort, ohne Leerraum am Rand. NichtInForm mit allen Fehlern: nicht genau ein
    Codezaun, der Zaun nicht python, sein Inhalt kein Python (eingerückter Code zählt ohne seine Einrückung), eine
    Überschrift oder eine Zeile **Verifikation außerhalb des Zauns (beides schreibt das Programm); ohne neu (eine
    Stufe aendern, K32) auch jede Zeile oberster Ebene, die nach selbstpruefung.oberste nichts ist, also keine
    Funktion, Klasse, Konstante, kein import und kein Docstring des Moduls. In Bash (Welle S8b1) ist der Zaun bash,
    der Code besteht bash -n (bashteile.syntaxfehler), und ohne neu trägt er nur Teile (bashteile): vor der letzten
    Funktion nur Funktionen und Zuweisungen, danach den Startblock. Seit Welle S10a (BL-401) steht darin keine
    Variable ungequotet als Befehl (bashteile.befehle_in_variablen), seit Welle S13b (BL-411) läuft keine
    Zeichenkette über eval oder bash -c als Befehl (bashteile.befehle_aus_ketten), seit Welle S102 heißt keine Funktion
    start, gehört keine Zuweisung der Shell und bleibt kein set +e stehen (bashteile.verboten). In Flutter (Welle S92,
    Kit-BL-396) richtet es vorher den import von Material (dartteile.importe_richten), in PowerShell (Welle S111,
    Kit-BL-387) den Zaun pwsh oder ps1 zu powershell."""
    text = text.replace("\r\n", "\n").strip()
    if sprache.name == "pwsh":
        text = re.sub(r"(?mi)^(`{3,})[ \t]*(?:powershell|pwsh|ps1)\b", rf"\1{sprache.zaun}", text)
    if sprache.name == "flutter":
        text = _CODE.sub(lambda m: m.group(0).replace(m.group(3), dartteile.importe_richten(m.group(3)))
                         if m.group(2).lower() == "dart" and m.group(3).strip() else m.group(0), text)
    fehler, zaeune = [], _CODE.findall(text)
    if len(zaeune) != 1:
        fehler.append(f"genau ein Codeblock, gefunden {len(zaeune)}")
    elif sprache.name == "js":  # Welle S75b (Kit-BL-395)
        fehler += _js_vorlage_fehler(zaeune[0], neu, sprache)
    elif sprache.name == "php":  # Welle S84a (Kit-BL-582)
        fehler += _php_vorlage_fehler(zaeune[0], neu, sprache)
    elif sprache.name == "flutter":  # Welle S92 (Kit-BL-396)
        fehler += _flutter_vorlage_fehler(zaeune[0], neu, sprache)
    elif sprache.name == "pwsh":  # Welle S111 (Kit-BL-387)
        fehler += _pwsh_vorlage_fehler(zaeune[0], neu, sprache)
    elif sprache.name != "python":
        if zaeune[0][1] != sprache.zaun:
            fehler.append(f"der Codeblock ist {zaeune[0][1] or 'ohne Sprache'}, nicht {sprache.zaun}")
        elif not zaeune[0][2].strip():
            fehler.append("der Codeblock ist leer")
        else:
            syntax = bashteile.syntaxfehler(zaeune[0][2])
            if syntax:
                fehler.append(f"der Code besteht bash -n nicht: {syntax}")
            else:
                # Welle S10a (BL-401): eine ungequotete Variable als Befehl trägt Argumente oder Umleitungen in sich
                fehler += [f"{stelle.replace(': ', ' des Codes: ', 1)} steht ungequotet als Befehl; in der Variable "
                           "steht nur das Programm, wie in den Regeln oben, und der Aufruf trägt Argumente "
                           "und Umleitungen: \"$APT\" list --upgradable 2>/dev/null"
                           for stelle in bashteile.befehle_in_variablen(zaeune[0][2])]
                # Welle S13b (BL-411): dasselbe gequotet, über eval oder bash -c
                fehler += [f"{stelle.replace(': ', ' des Codes: ', 1)} führt eine Zeichenkette als Befehl aus; in der "
                           "Variable steht nur das Programm, wie in den Regeln oben, und der Aufruf trägt Argumente "
                           "und Umleitungen: \"$APT\" list --upgradable 2>/dev/null"
                           for stelle in bashteile.befehle_aus_ketten(zaeune[0][2])]
                # Welle S105 (Kit-BL-714): nur der Exit ist gefragt, die Ausgabe landet trotzdem beim Menschen
                fehler += [f"{stelle.replace(': ', ' des Codes: ', 1)} gibt dabei etwas aus, gefragt ist hier nur der "
                           "Exit: Häng >/dev/null an. Soll der Mensch die Ausgabe sehen, hol sie in eine Variable und "
                           "gib sie mit printf aus"
                           for stelle in bashteile.redet_dazwischen(zaeune[0][2])]
                fehler += bashteile.verboten(zaeune[0][2], neu)  # Welle S102 (BL-414, BL-416, BL-417)
                if not neu:
                    try:
                        bashteile.einsetzen("", zaeune[0][2], neu=False)
                    except bashteile.TeilFalsch as e:
                        fehler.append(str(e))
    elif zaeune[0][1] != "python":
        fehler.append(f"der Codeblock ist {zaeune[0][1] or 'ohne Sprache'}, nicht python")
    else:
        try:
            mod = ast.parse(textwrap.dedent(zaeune[0][2]))
        except SyntaxError as e:
            fehler.append(f"der Code ist kein Python: Zeile {e.lineno}: {e.msg}")
        else:
            if not mod.body:
                fehler.append("der Codeblock ist leer")
            elif not neu:
                # Welle S61 (Kit-BL-546): der Startblock am Ende ist erlaubt; selbstpruefung.einsetzen setzt ihn
                fehler += [f"Zeile {k.lineno} des Codes: bei aendern nur ganze Namen oberster Ebene (Funktion, "
                           "Klasse, Konstante, import) und am Ende der Startblock" for i, k in enumerate(mod.body)
                           if selbstpruefung.oberste(k, i == 0) is None
                           and not (selbstpruefung.ist_start(k) and i == len(mod.body) - 1)]
    draussen = _CODE.sub("", text)
    if re.search(r"(?m)^ {0,3}#{1,6}[ \t]", draussen):
        fehler.append("eine Überschrift außerhalb des Codeblocks")
    if re.search(r"(?m)^\*\*Verifikation", draussen):
        fehler.append("die Verifikation schreibt das Programm")
    if fehler:
        raise NichtInForm("; ".join(fehler))
    return text


def _js_vorlage_fehler(zaun, neu, sprache):
    """Die Fehler einer Vorlage in JavaScript (Welle S75b): der Zaun nicht der der Stufe (javascript, bei einer Seite
    html, bei einem Stil css; js gilt wie javascript), leer; ein Modul besteht node --check (jsteile.syntaxfehler),
    und bei aendern trägt es nur ganze Teile und import (jsteile.einsetzen); startet es die Seite, steht es ganz da
    (ganzer_start; Welle S106)."""
    art = "javascript" if zaun[1] == "js" else zaun[1]
    if art != sprache.zaun:
        return [f"der Codeblock ist {zaun[1] or 'ohne Sprache'}, nicht {sprache.zaun}"]
    if not zaun[2].strip():
        return ["der Codeblock ist leer"]
    if art != "javascript":
        return []
    syntax = jsteile.syntaxfehler(zaun[2])
    if syntax:
        return [f"der Code besteht node --check nicht: {syntax}"]
    naht = naht_fehler(zaun[2])  # Welle S82 (Kit-BL-593)
    if naht:
        return [naht]
    if not neu and not sprache.seite:
        try:
            jsteile.einsetzen("", zaun[2], neu=False)
        except jsteile.TeilFalsch as e:
            return [str(e)]
    return []


STILLES_CATCH = ("Zeile {zeile} des Codes: catch ({arten}) macht still weiter; ist die Datenbank nicht erreichbar, "
                 "sähe der Mensch eine leere Seite, als wären seine Daten weg. Sag ihm, was nicht geht, wie die Karte "
                 "fehler: im try nur $db = verbindung();, im catch http_response_code(503); und exit('Die Datenbank "
                 "ist nicht erreichbar.');. Einen anderen Fehler fängt die Seite nicht, er endet mit 500. Ein "
                 "Test, der dafür eine Datenbank braucht, bekommt sie vom Kit (Kit-BL-621)")


def _php_vorlage_fehler(zaun, neu, sprache):
    """Die Fehler einer Vorlage in PHP (Welle S84a, Kit-BL-582): der Zaun nicht der der Stufe (php, bei einem Stil css),
    leer; eine neue Datei oder eine Seite beginnt mit <?php; der Code besteht php -l (phpteile.syntaxfehler); eine
    Datei unter logik/ oder daten/ trägt nur Deklarationen und require_once (eine Seite schreibt die Stufe ganz)."""
    if zaun[1].lower() != sprache.zaun:
        return [f"der Codeblock ist {zaun[1] or 'ohne Sprache'}, nicht {sprache.zaun}"]
    code = zaun[2]
    if not code.strip():
        return ["der Codeblock ist leer"]
    if sprache.zaun != "php":
        return []
    offen = code.lstrip().startswith("<?php")
    if (neu or sprache.seite) and not offen:
        return ["die Datei beginnt mit <?php, in der Zeile darunter declare(strict_types=1);"]
    syntax = phpteile.syntaxfehler(code if offen else "<?php " + code)  # auf derselben Zeile: die Zeilen bleiben
    if syntax:
        return [f"der Code besteht php -l nicht: {syntax}"]
    try:
        still = [STILLES_CATCH.format(zeile=z, arten=" | ".join(arten))  # Welle S89 (Kit-BL-621)
                 for z, arten in phpteile.stille_faenge(code if offen else "<?php " + code)]
        if still or sprache.seite:
            return still
        alle = phpteile.teile(phpteile._mit_kopf(code))
    except phpteile.TeilFalsch as e:
        return [str(e)]
    fremd = [t for t in alle if t.art in ("anweisung", "html")]
    if fremd:
        return [("eine Datei unter logik/ oder daten/ trägt nur Deklarationen (function, class, const) und oben "
                 f"require_once, ohne Ausgabe; hier auch: {fremd[0].zeilen[0].strip()[:80]}")]
    return []


STILLES_CATCH_DART = ("Zeile {zeile} des Codes: {arten} macht still weiter; lassen sich die Daten nicht lesen "
                      "oder speichern, sähe der Mensch eine leere Liste, als wären sie weg, und das nächste Speichern "
                      "überschriebe sie. Fang nur, womit du rechnest (on FormatException, on ArgumentError), und sag "
                      "es dem Menschen auf der Seite, wie die Karte fehler; jeden anderen Fehler lässt der Code durch "
                      "(Kit-BL-621)")
# Was in einem Ordner nicht geladen wird: logik/ ist reines Dart, so prüft ein Test es ohne App; daten/ kennt die
# Oberfläche nicht
_FREMD_IM_ORDNER = {
    "logik": (re.compile(r"^\s*import\s*['\"](package:(?:flutter|material_ui|cupertino_ui|shared_preferences)\b"
                         r"[^'\"]*|dart:ui\b[^'\"]*|[^'\"]*\b(?:daten|oberflaeche)/[^'\"]*)['\"]", re.M),
              "eine Datei unter logik/ ist reines Dart: Daten und Regeln, ohne Flutter und ohne Speicher"),
    "daten": (re.compile(r"^\s*import\s*['\"](package:(?:material_ui|cupertino_ui|flutter/(?:material|widgets|"
                         r"cupertino))\b[^'\"]*|[^'\"]*\boberflaeche/[^'\"]*)['\"]", re.M),
              "eine Datei unter daten/ lädt und speichert, ohne Oberfläche"),
}


def _flutter_vorlage_fehler(zaun, neu, sprache):
    """Die Fehler einer Vorlage in Flutter (Welle S92, Kit-BL-396): der Zaun nicht dart, leer; der Code besteht den
    Parser von Dart nicht (dartteile.syntaxfehler); ein catch, das einen Fehler verschluckt; bei aendern etwas anderes
    als ganze Teile (dartteile.einsetzen); ein import, der nicht in den Ordner der Datei gehört (_FREMD_IM_ORDNER); ein
    Start ohne main oder ein main anderswo. Was erst mit den anderen Dateien zu sehen ist, prüft mit_analyse."""
    if zaun[1].lower() != "dart":
        return [f"der Codeblock ist {zaun[1] or 'ohne Sprache'}, nicht dart"]
    code = zaun[2]
    if not code.strip():
        return ["der Codeblock ist leer"]
    syntax = dartteile.syntaxfehler(code)
    if syntax:
        return [f"der Code ist kein Dart: {syntax}"]
    try:
        fehler = [STILLES_CATCH_DART.format(zeile=z, arten=", ".join("catch (e)" if a == "Object" else f"on {a}"
                                                                     for a in arten))
                  for z, arten in dartteile.stille_faenge(code)]
        dartteile.einsetzen("", code, neu=False)
    except dartteile.TeilFalsch as e:
        return [str(e)]
    teile = Path(sprache.datei).parts
    fremd, satz = _FREMD_IM_ORDNER.get(teile[-2] if len(teile) > 1 else "", (None, ""))
    if fremd and fremd.search(code):
        fehler.append(f"import '{fremd.search(code).group(1)}': {satz}")
    start = "main" in dartteile.code_namen(code)
    if teile and teile[-1] != "main.dart" and start:
        fehler.append("main steht nur in src/main.dart")
    if teile and teile[-1] == "main.dart" and neu and not start:
        fehler.append("src/main.dart braucht void main() => runApp(…);")
    return fehler


def _pwsh_vorlage_fehler(zaun, neu, sprache):
    """Die Fehler einer Vorlage in PowerShell (Welle S111, Kit-BL-387): der Zaun nicht powershell, leer; der Code besteht
    den Parser von PowerShell nicht (pwshteile.syntaxfehler); eine Datei in einem Ordner tut beim Laden etwas; ein
    Programm mit Funktionen läuft ohne den Wächter schon beim Laden los. Alles andere prüft mit_guete."""
    if zaun[1].lower() != sprache.zaun:
        return [f"der Codeblock ist {zaun[1] or 'ohne Sprache'}, nicht {sprache.zaun}"]
    code = zaun[2]
    if not code.strip():
        return ["der Codeblock ist leer"]
    syntax = pwshteile.syntaxfehler(code)
    if syntax:
        return [f"der Code ist kein PowerShell: {syntax}"]
    try:
        alle = pwshteile.teile(code)
    except pwshteile.TeilFalsch as e:
        return [str(e)]
    tut = [t for t in alle if t.art == "anweisung"]
    if sprache.seite:
        if tut and any(t.art == "funktion" for t in alle):
            return [f"das Programm tut schon beim Laden etwas ({tut[0].zeilen[0].strip()[:80]}): Was nach den Funktionen "
                    f"kommt, steht im Wächter, genau so: {pwshteile.WAECHTER} … }}"]
        return []
    if tut or pwshteile.ist_programm(code):
        stelle = next((t.zeilen[0].strip() for t in tut or alle if t.art in ("anweisung", "start", "kopf")), "")
        return ["eine Datei unter logik/, daten/ oder oberflaeche/ trägt nur function und Konstanten und oben die Zeilen, "
                f"die laden; beim Laden tut sie nichts. Hier steht auch: {stelle[:80]}"]
    return []


# Welle S82 (Kit-BL-593): Im Feld schrieb der Planer starte trotz der Regel in VORLAGE_JS mit drei Argumenten, wie der
# Auftrag sie nannte; der Test für das Passen hätte die Klicks dorthin wieder im Kopf suchen müssen
_STARTE = re.compile(r"(?m)^[ \t]*(?:export[ \t]+)?(?:async[ \t]+)?function[ \t]+starte[ \t]*\(")
NAHT_SATZ = ("starte nimmt den Zustand, mit dem es beginnt, als letztes Argument, mit dem Anfang als Vorgabe, auch wenn "
             "die Schnittstelle es nicht nennt: export function starte(wurzel, anzeige, dok, zustand = <der Anfang>()); "
             "src/main.js ruft es ohne. So beginnt ein Test mitten im Ablauf (Kit-BL-593)")


# Welle S106 (Kit-BL-730): Die Einkaufsliste der Probe lud ihren Zustand in starte aus src/daten/. Ein Test beginnt dort
# mitten im Ablauf, indem er den Speicher mitgibt; das Kit wies den Entwurf ab und kostete anderthalb Minuten
_AUS_DEM_SPEICHER = re.compile(r"(?m)^[ \t]*import\b[^;]*?\bfrom[ \t]*[\"'][^\"'\n]*\bdaten/|\blocalStorage\b")


def naht_fehler(code):
    """Welle S82 (Kit-BL-593): NAHT_SATZ, wenn der Code function starte(…) deklariert und das letzte Argument keine
    Vorgabe trägt (kein = auf oberster Ebene); sonst leer, auch ohne starte und wenn das Modul mit dem beginnt, was der
    Browser gespeichert hat (Welle S106)."""
    m = _STARTE.search(code)
    if not m or _AUS_DEM_SPEICHER.search(code):
        return ""
    tiefe, i, argumente, stueck = 1, m.end(), [], ""
    while i < len(code) and tiefe:
        c = code[i]
        tiefe += c in "([{"
        tiefe -= c in ")]}"
        if tiefe == 1 and c == ",":
            argumente.append(stueck)
            stueck = ""
        elif tiefe:
            stueck += c
        i += 1
    argumente.append(stueck)
    letztes = next((a for a in reversed(argumente) if a.strip()), "")
    tiefe, oben = 0, ""
    for c in letztes:
        tiefe += c in "([{"
        tiefe -= c in ")]}"
        oben += c if tiefe == 0 else ""
    return "" if "=" in oben.replace("=>", "") else NAHT_SATZ


def zaun_namen(text, sprache=PY):
    """Die Namen für den Zaun bauauftrag einer Stufe aendern aus ihrem Text (K33, Entscheid des Owners): je Knoten oberster
    Ebene im ersten Codezaun python die Namen, die er bindet (selbstpruefung._namen), in ihrer Folge, jeder einmal;
    import und Docstring bringen keinen. Ohne Codezaun python oder mit Code, der kein Python ist, leer. In Bash (Welle
    S8b1) die Teile aus dem ersten Codezaun bash (bashteile): Funktionen, Zuweisungen und START."""
    zaeune = [z for z in _CODE.findall(text.replace("\r\n", "\n"))
              if z[1] == sprache.zaun or (sprache.name == "js" and z[1] == "js")]
    if not zaeune:
        return []
    if sprache.name == "js":  # Welle S75b: die Teile eines Moduls; Seite und Stil haben keine
        return jsteile.code_namen(zaeune[0][2])
    if sprache.name == "php":  # Welle S84a (Kit-BL-582): eine Seite hat keine
        return [] if phpteile.ist_seite(zaeune[0][2]) else phpteile.code_namen(zaeune[0][2])
    if sprache.name == "flutter":  # Welle S92 (Kit-BL-396)
        return dartteile.code_namen(zaeune[0][2])
    if sprache.name == "pwsh":  # Welle S111 (Kit-BL-387): ein Programm hat keine
        return [] if pwshteile.ist_programm(zaeune[0][2]) else pwshteile.code_namen(zaeune[0][2])
    if sprache.name != "python":
        return bashteile.code_namen(zaeune[0][2])
    try:
        mod = ast.parse(textwrap.dedent(zaeune[0][2]))
    except SyntaxError:
        return []
    return list(dict.fromkeys(n for k in mod.body for n in selbstpruefung._namen(k)))


_NAHT_MIT_ENDUNG = re.compile(r"naht:\s*([\w-]+\.\w+)\.")


def _mit_enden(ordner):
    """Jeder Ordner und jedes Ende davon (Welle S87, Kit-BL-610): zu src/logik auch logik. Im Plan der Kaskade 2 im
    ersten Projekt in PHP schrieb das Modell jede Naht mit dem Ordner unter src davor (naht: logik/datum.heute: …)."""
    enden = set()
    for o in ordner:
        teile = [t for t in o.split("/") if t not in ("", ".")]
        enden.update("/".join(teile[k:]) for k in range(len(teile)))
    return enden


def _ohne_ordner(zeile, ordner):
    """Die Zeile naht: <ordner>/<rest> als naht: <rest>, wenn <ordner> der Ordner einer Datei aus dem Schnitt ist
    (Welle S31, Kit-BL-456): Im Plan der Kaskade 3 in `Feld K` schrieb das Modell die Naht dreimal mit dem Ordner
    davor (naht: src/<datei>.sh.<funktion>: …), und plan endete mit Exit 6. Seit Welle S87 auch ein Ende des Ordners
    (_mit_enden, Kit-BL-610). Jede andere Zeile, wie sie ist."""
    if not zeile.startswith("naht:"):
        return zeile
    rest = zeile[len("naht:"):].lstrip()
    for o in sorted(_mit_enden(ordner), key=len, reverse=True):
        if rest.startswith(o + "/"):
            return f"naht: {rest[len(o) + 1:]}"
    return zeile


def _ohne_paket(zeile, ordner, staemme):
    """Die Zeile naht: <ordner mit Punkten>.<stamm>.<funktion>: … als naht: <stamm>.<funktion>: …, wenn <ordner> der
    Ordner einer Datei aus dem Schnitt ist und <stamm> der Stamm einer (Welle S60, Kit-BL-542): Im Plan der Kaskade 2
    im nächsten Feld schrieb das Modell die Naht sechsmal als Pfad eines Pakets (naht: src.liga.main: …), und plan
    endete zweimal mit Exit 6. Steht vorn schon ein Stamm, bleibt die Zeile, wie sie ist. Seit Welle S87 auch ein Ende
    des Ordners (_mit_enden, Kit-BL-610): naht: logik.datum.heute: … zu src/logik."""
    if not zeile.startswith("naht:"):
        return zeile
    rest = zeile[len("naht:"):].lstrip()
    if rest.split(".", 1)[0] in staemme:
        return zeile
    for o in sorted(_mit_enden(ordner), key=len, reverse=True):
        vorne = o.replace("/", ".") + "."
        if rest.startswith(vorne) and rest[len(vorne):].split(".", 1)[0] in staemme:
            return f"naht: {rest[len(vorne):]}"
    return zeile


_NAHT = re.compile(r"^naht:\s*([\w-]+)\.([\w:-]+): ")


def _mit_stamm(zeile, schnitt):
    """Die Zeile naht: <modul>.<funktion>: … als naht: <stamm>.<funktion>: …, wenn <modul> kein Stamm einer Datei aus
    dem Schnitt ist und genau eine Stufe <funktion> unter funktion: nennt; <stamm> ist der ihrer Datei (Welle S87,
    Kit-BL-610). In der Probe der Kaskade 2 im ersten Projekt in PHP schrieb das Modell den Ordner statt der Datei
    (naht: daten.schema_anlegen: … für src/daten/schema.php). Jede andere Zeile, wie sie ist."""
    m = _NAHT.match(zeile)
    if m is None:
        return zeile
    staemme = {Path(_datei_liste(s)[0]).stem for s in schnitt if _datei_liste(s)}
    if m.group(1) in staemme:
        return zeile
    wer = [s for s in schnitt if m.group(2) in (s.get("funktionen") or []) and _datei_liste(s)]
    if len(wer) != 1:
        return zeile
    return f"naht: {Path(_datei_liste(wer[0])[0]).stem}.{zeile[m.end(1) + 1:]}"


_NAHT_SEITE = re.compile(r"^naht:\s*([\w-]+):\s+(?=\S)")
# Wie der Fokus eine Datei nennt, die als Ganzes dasteht
_GANZ_HEISST = {".php": "seite", ".ps1": "programm"}


def _mit_seite(zeile, schnitt):
    """Die Zeile naht: <stamm>: … als naht: <stamm>.seite: …, wenn <stamm> eine Stufe in PHP ohne Funktion ist: eine
    Seite (Welle S90, Kit-BL-633). In der Probe zu S90 schrieb das Modell so die Nähte von zwei Seiten, plan lehnte
    sie ab, weil eine Funktion fehlte, und im zweiten Versuch waren sie weg: Harry und Marv sähen sie nie an. In
    PowerShell (Welle S111, Kit-BL-387) ebenso das Programm, als <stamm>.programm."""
    m = _NAHT_SEITE.match(zeile)
    art = next((Path(d).suffix for s in schnitt for d in _datei_liste(s) if m and Path(d).stem == m.group(1)
                and Path(d).suffix in _GANZ_HEISST and not s.get("funktionen")), None)
    return f"naht: {m.group(1)}.{_GANZ_HEISST[art]}: {zeile[m.end():]}" if art else zeile


def _ohne_endung(zeile, dateien):
    """Die Zeile naht: <datei>.<funktion>: … als naht: <stamm>.<funktion>: …, wenn <datei> der Name einer Datei aus
    dateien ist (Welle S14a, BL-413); jede andere Zeile, wie sie ist."""
    m = _NAHT_MIT_ENDUNG.match(zeile)
    if m is None or m.group(1) not in dateien:
        return zeile
    return f"naht: {Path(m.group(1)).stem}.{zeile[m.end():]}"


def fokus_lesen(text, schnitt=None):
    """Die Zeilen des Fokus aus der Antwort: aus dem ersten Codezaun fokus, ohne ihn aus der ganzen Antwort; jede
    ohne Leerraum am Rand, leere fallen weg. NichtInForm mit allen Fehlern: eine Zeile beginnt nicht mit naht:,
    bewusst: oder marv:, keine naht:, ein Hochkomma (aushaertung.HOCHKOMMA) in einer Zeile; mit schnitt zusätzlich
    aushaertung.naht_fehler für die naht-Zeilen gegen die Stämme der .py-Dateien aus schnitt. Seit Welle S14a
    (BL-413) steht mit schnitt eine Naht, die eine Datei aus schnitt mit ihrer Endung nennt (naht: status.sh.f: …),
    ohne Endung da (naht: status.f: …): Im fünften Plan in Bash schrieb das Modell jede Naht so, und kein Versuch
    kam in Form. Seit Welle S31 (Kit-BL-456) fällt davor der Ordner einer Datei aus schnitt weg (_ohne_ordner),
    seit Welle S60 (Kit-BL-542) auch, wenn er mit Punkten wie ein Paket davorsteht (_ohne_paket)."""
    text = text.replace("\r\n", "\n")
    zaun = next((z for z in _CODE.findall(text) if z[1] == "fokus"), None)
    zeilen = [z.strip() for z in (zaun[2] if zaun else text).split("\n") if z.strip()]
    if schnitt is not None:
        endungen = tuple(s.endung for s in wege.SPRACHEN.values())
        dateien = {Path(s["datei"]).name for s in schnitt if s["datei"].endswith(endungen)}
        ordner = {Path(s["datei"]).parent.as_posix() for s in schnitt}
        staemme_vorn = {Path(s["datei"]).stem for s in schnitt if s["datei"].endswith(endungen)}
        zeilen = [_ohne_paket(_ohne_endung(_ohne_ordner(z, ordner), dateien), ordner, staemme_vorn) for z in zeilen]
        zeilen = [_mit_stamm(z, schnitt) for z in zeilen]  # Welle S87 (Kit-BL-610)
        zeilen = [_mit_seite(z, schnitt) for z in zeilen]  # Welle S90 (Kit-BL-633)
        zeilen = [_eine_zeile(z) if any(c in z for c in aushaertung.HOCHKOMMA) else z for z in zeilen]  # S98
    fehler = [f"Zeile ohne naht:, bewusst: oder marv: {z[:60]}" for z in zeilen
              if not z.startswith(("naht:", "bewusst:", "marv:"))]
    if not any(z.startswith("naht:") for z in zeilen):
        fehler.append("keine Zeile naht:")
    fehler += [f"Hochkomma in {z[:60]}" for z in zeilen if any(c in z for c in aushaertung.HOCHKOMMA)]
    if schnitt is not None:
        naehte = [z[len("naht:"):].strip() for z in zeilen if z.startswith("naht:")]
        endungen = tuple(s.endung for s in wege.SPRACHEN.values())  # Welle S8b1: .py und .sh
        staemme = {Path(s["datei"]).stem for s in schnitt if s["datei"].endswith(endungen)}
        if staemme:
            naht = aushaertung.naht_fehler(naehte, staemme)
            gut = [n for n in naehte if not aushaertung.naht_fehler([n], staemme)] if naht else []
            if gut:  # Welle S98 (Kit-BL-698): Eine gute Naht genügt, die anderen fallen weg
                zeilen, naht = [z for z in zeilen if not z.startswith("naht:") or z[len("naht:"):].strip() in gut], []
            fehler += naht
            if naht:  # Welle S87 (Kit-BL-610): welche Module es gibt
                fehler.append(MODULE + ", ".join(sorted(staemme)))
    if fehler:
        raise NichtInForm("; ".join(fehler))
    return zeilen


NAHT_ZEICHEN = 900  # so viel Text der Umsetzung trägt eine Naht aus dem Schnitt höchstens
ENTSCHEIDE = "## Entscheide"


def _eine_zeile(text, hoechstens=NAHT_ZEICHEN):
    """Der Text in einer Zeile, ohne Hochkomma (aushaertung.HOCHKOMMA) und höchstens so lang, am Ende eines Satzes
    gekürzt, wenn es geht."""
    text = " ".join(text.split())
    zeichen = "".join(aushaertung.HOCHKOMMA)
    text = re.sub(rf"(?<=\w)[{zeichen}](?=\w)", "", text)
    text = re.sub(rf"[{zeichen}]", '"', text)
    if len(text) > hoechstens:
        kurz = text[:hoechstens]
        text = kurz[:kurz.rindex(". ") + 1] if ". " in kurz else kurz.rstrip() + " …"
    return text


def fokus_aus_dem_schnitt(a, schnitt, texte):
    """Der Fokus ohne das Modell (Welle S93, Kit-BL-663): je Stufe eine Zeile naht: mit ihrer Datei, ihrem ersten Namen
    und dem Text ihrer Umsetzung, dazu unter bewusst: die Entscheide des Auftrags. _lauf nimmt ihn, wenn keine der
    VERSUCHE Antworten in Form war. Vorher endete plan dort mit Exit 6, und fertige Stufen, an denen das Modell eine
    Viertelstunde und länger geschrieben hatte, waren verloren."""
    endungen = tuple(s.endung for s in wege.SPRACHEN.values())
    paare = list(zip(schnitt, texte))
    zeilen = []
    for s, text in [p for p in paare if p[0]["datei"].endswith(endungen)] or paare:
        namen = s.get("funktionen") or zaun_namen(text, *_s(_fuer(a.get("sprache", PY), s)))
        name = next((n for n in namen if re.fullmatch(r"[\w:-]+", n)),
                    _GANZ_HEISST.get(Path(s["datei"]).suffix, "seite"))
        umsetzung = _eine_zeile(text.split(ZAUN, 1)[0].replace("**Umsetzung:**", " "))
        zeilen.append(f"naht: {Path(s['datei']).stem}.{name}: {umsetzung or _eine_zeile(s['titel'])}")
    m = re.search(rf"^{ENTSCHEIDE}[^\n]*\n(.*?)(?=^## |\Z)", a.get("rumpf", ""), re.MULTILINE | re.DOTALL)
    entscheide = _eine_zeile(re.sub(r"^\s*[-*+]\s+", "", m.group(1), flags=re.MULTILINE), 2 * NAHT_ZEICHEN) if m else ""
    return zeilen + ([f"bewusst: {entscheide}"] if entscheide else [])


def fokus_annahme(gruende):
    """Die Annahme im Plan, wenn der Fokus aus dem Schnitt kommt (fokus_aus_dem_schnitt)."""
    return (f"- Der Fokus kommt aus dem Schnitt und den Texten der Stufen: In {VERSUCHE} Versuchen schrieb das Modell "
            f"keinen in Form, zuletzt: {_eine_zeile('; '.join(gruende), 300)} (Kit-BL-663).\n")


# Welle S91 (Kit-BL-638): eine Adresse des Programms im Auftrag, etwa `/bearbeiten.php?id={id}`, und der Punkt der
# Schnittstelle zu einer Datei
_ADRESSE_SEITE = re.compile(r"`(/[^`\s]+)`")
_PUNKT_DATEI = re.compile(r"[-*+]\s+`([^`\s]+\.\w+)`")


def mit_adressen(zeilen, auftrag):
    """Die Zeilen des Fokus; die erste Naht je Datei nennt am Ende die Adressen, die der Auftrag in der Schnittstelle zu
    dieser Datei nennt und die in keiner ihrer Nähte stehen. In Kaskade 4 des Projekts in PHP schrieb das Modell statt
    der Adresse zweier Links „jeweils gefolgt von der Nummer“; Harry und seine Gegenprobe lasen das als Text auf der
    Seite, und Frank baute ihn ein. Den Auftrag sehen sie nicht. Das Modell darum zu bitten half auch, kostete aber je
    Plan rund 50 s Denken."""
    m = re.search(rf"^{re.escape(selbstpruefung.SCHNITTSTELLE)}[^\n]*\n(.*?)(?=^## |\Z)", auftrag,
                  re.MULTILINE | re.DOTALL)
    ergebnis = list(zeilen)
    for punkt in re.split(r"\n(?=[-*+]\s)", "\n" + (m.group(1) if m else "")):
        datei = _PUNKT_DATEI.match(punkt.strip())
        naehte = [i for i, z in enumerate(ergebnis) if datei and z.startswith(f"naht: {Path(datei.group(1)).stem}.")]
        fehlt = [x for x in dict.fromkeys(_ADRESSE_SEITE.findall(punkt)) if not any(x in ergebnis[i] for i in naehte)]
        if naehte and fehlt:
            ergebnis[naehte[0]] += f" (Adressen laut Auftrag: {', '.join(fehlt)})"
    return ergebnis


SCHNITT = ("Du bist der Architekt eines Python-Projekts. Schneide den Auftrag unten in Stufen. Jede Stufe setzt "
           "später ein kleines lokales Modell in einem Schritt um: Es bekommt den Text der Stufe, die Datei und einen "
           "Abnahmetest und antwortet mit Blöcken SEARCH/REPLACE.\n\n"
           "Regeln:\n"
           "- Jede Stufe ändert genau eine Datei src/<name>.py oder legt sie neu an.\n"
           "- Eine Stufe bringt eine Funktion oder wenige, die zusammengehören, zusammen höchstens rund 80 Zeilen.\n"
           "- Erst die Bausteine, dann ihre Verdrahtung; jede Verdrahtung in einer bestehenden Datei (Aufruf, Verb, "
           "Hilfe) ist eine eigene Stufe.\n"
           "- Schneide so fein, wie der Auftrag es hergibt: meist 3 bis 5 Stufen; eine einzige Stufe nur, wenn er nur "
           "eine kleine Änderung verlangt (Kit-BL-457).\n"
           "- Eine Testdatei ist nie eine Stufe: Die Tests schreibt die Werkbank je Stufe selbst.\n"
           "- Der Startblock if __name__ == \"__main__\": gehört zu main; eine Stufe, die ihn anlegt, nennt "
           "funktion: main.\n"
           "- Halte die Schnittstelle aus dem Auftrag ein: Dateien, Namen und Aufrufe.\n"
           f"- Höchstens {STUFEN_HOECHSTENS} Stufen.\n\n"
           "Antworte nur mit den Stufen, je genau so:\n"
           f"## Stufe <n> {STRICH} <Titel>\n"
           "neu: src/<name>.py   (oder aendern: src/<name>.py)\n"
           "funktion: <Name>, <Name>   (bei aendern Pflicht: jede Funktion, Klasse oder Konstante oberster Ebene, die "
           "die Stufe ändert oder anlegt)\n"
           "inhalt: <ein bis drei Sätze: was die Stufe baut, mit den Namen aus der Schnittstelle>\n")
VORLAGE = ("Du bist der Architekt eines Python-Projekts und schreibst den Text einer Stufe aus dem Schnitt unten. Ein "
           "kleines lokales Modell setzt ihn um: Es bekommt deinen Text, die Datei und einen Abnahmetest und übernimmt "
           "deinen Code wörtlich.\n\n"
           "Antworte genau so, ohne Überschrift:\n"
           "**Umsetzung:** <was die Stufe baut; bei neu die neue Datei mit genau diesem Inhalt. Nenne jede Funktion "
           "aus einer anderen Datei, die der Code aufruft, mit Aufruf und Rückgabe. Schließe mit: Alles andere "
           "bleibt, wie es ist.>\n\n"
           f"{ZAUN}python\n<der ganze Code der Stufe: vollständige Funktionen mit Docstring, ohne Auslassung>\n"
           f"{ZAUN}\n\n"
           "Regeln:\n"
           "- Genau ein Codeblock, kein Test.\n"
           "- Bei aendern nur ganze Namen oberster Ebene: Funktion, Klasse, Konstante oder import. Jeder ersetzt den "
           "gleichnamigen der Datei an seiner Stelle; ein neuer kommt hinter den Namen, der in deinem Code davor "
           "steht, sonst vor den danach, sonst ans Ende vor if __name__; ein neuer import ebenso unter den imports; "
           "eine geänderte Funktion steht ganz da.\n"
           "- Braucht die Stufe den Startblock if __name__ == \"__main__\": mit sys.exit(main()), steht er ganz am "
           "Ende deines Codes; er ersetzt den der Datei, und fehlt er dort, kommt er ans Ende.\n"
           "- Namen, Aufrufe, Rückgaben, Texte und Meldungen aus der Schnittstelle Zeichen für Zeichen.\n"
           "- Ein Docstring sagt, was der Code tut, nicht mehr; Fehler laut als Ausnahme, nie still.\n"
           "- Typografische Anführungszeichen und Gedankenstriche in Zeichenketten nur als Escape, etwa \\u201e.\n"
           "- Zeilen höchstens 120 Zeichen.\n")
FOKUS = ("Du bist der Architekt eines Python-Projekts. Nach dem Bau lesen zwei lokale Prüfer den neuen Code: Harry "
         "sucht Lücken der Sicherheit, Marv bringt ihn mit kaputten Eingaben zu Fall. Schreib ihren Fokus: Welche "
         "bestehenden Verträge berührt das Neue?\n\n"
         "Antworte nur mit genau einem Block:\n"
         f"{ZAUN}fokus\n"
         "naht: <modul>.<funktion>: <was sie zusichert, in ganzen Sätzen, mit jeder Bedingung>\n"
         "bewusst: <was so gewollt ist und kein Fund>\n"
         "marv: <Eingaben und Fälle für Marv, durch Kommas getrennt; zu einem Datum auch der 31.02.>\n"
         f"{ZAUN}\n\n"
         "Regeln: je Funktion aus dem Schnitt höchstens eine Zeile naht:, mindestens eine, und der Dateiname "
         "<modul>.py steht in aendern oder neu einer Stufe; kein Apostroph und kein einfaches Anführungszeichen; "
         "jede Angabe in einer Zeile. Unter bewusst: steht nur, was der Auftrag ausdrücklich so will. Scheint dir eine "
         "Vorgabe im echten Ablauf falsch (ein Zustand, den das Programm nie erzeugt, ein Text, der nicht zu dem passt, "
         "was dort geschieht), gehört sie nicht unter bewusst, sondern als Fall am echten Ablauf unter marv: erst die "
         "Funktion, die den Zustand erzeugt, dann die neue (Kit-BL-588).\n")


RUNDEN = 2
RUNDE = ("Du bist der Architekt eines Python-Projekts. Das Programm hat die Vorlagen bis zu der Stufe unten in eine "
         "Wegwerf-Kopie gesetzt und ihren Abnahmetest dort gefahren: Er ist rot. Entscheide am Auftrag, was ihm "
         "widerspricht: die Vorlage dieser Stufe oder ihr Test.\n\n"
         "Antworte genau so, im Urteil Vorlage oder Test:\n"
         "Urteil: Vorlage\n"
         "Grund: <ein Satz mit der Stelle im Auftrag>\n"
         "Bei Urteil: Vorlage danach der ganze neue Text der Stufe, wie zuvor mit **Umsetzung:** und genau einem "
         "Codeblock python; bei Urteil: Test nichts weiter, den Test schreibt danach der Testschreiber neu.\n")


# Welle S8b1 (BL-385): dieselben Vorgaben für ein Projekt in Bash. Die Tests bleiben pytest und rufen die Skripte als
# Prozess auf; die Teile eines Skripts nennt bashteile.
SCHNITT_BASH = ("Du bist der Architekt eines Bash-Projekts. Schneide den Auftrag unten in Stufen. Jede Stufe setzt "
                "später ein kleines lokales Modell in einem Schritt um: Es bekommt den Text der Stufe, das Skript und "
                "einen Abnahmetest und antwortet mit Blöcken SEARCH/REPLACE.\n\n"
                "Regeln:\n"
                "- Jede Stufe ändert genau ein Skript src/<name>.sh oder legt es neu an.\n"
                "- Eine Stufe bringt eine Funktion oder wenige, die zusammengehören, zusammen höchstens rund 80 "
                "Zeilen.\n"
                "- Erst die Bausteine, dann ihre Verdrahtung; jede Verdrahtung in einem bestehenden Skript (Aufruf, "
                "Befehl, Hilfe) ist eine eigene Stufe.\n"
                "- Schneide so fein, wie der Auftrag es hergibt: meist 3 bis 5 Stufen; eine einzige Stufe nur, wenn er "
                "nur eine kleine Änderung verlangt (Kit-BL-457).\n"
                "- Eine Testdatei ist nie eine Stufe: Die Tests schreibt die Werkbank je Stufe selbst.\n"
                "- Halte die Schnittstelle aus dem Auftrag ein: Skripte, Befehle, Ausgaben und Exit-Codes.\n"
                f"- Höchstens {STUFEN_HOECHSTENS} Stufen.\n\n"
                "Antworte nur mit den Stufen, je genau so:\n"
                f"## Stufe <n> {STRICH} <Titel>\n"
                "neu: src/<name>.sh   (oder aendern: src/<name>.sh)\n"
                "funktion: <Name>, <Name>   (bei aendern Pflicht: jede Funktion und jede Zuweisung oberster Ebene, die "
                "die Stufe ändert oder anlegt; den Code nach der letzten Funktion, etwa das case des Einstiegs, "
                f"nennt {bashteile.START})\n"
                "inhalt: <ein bis drei Sätze: was die Stufe baut, mit den Namen aus der Schnittstelle>\n")
VORLAGE_BASH = ("Du bist der Architekt eines Bash-Projekts und schreibst den Text einer Stufe aus dem Schnitt unten. "
                "Ein kleines lokales Modell setzt ihn um: Es bekommt deinen Text, das Skript und einen Abnahmetest und "
                "übernimmt deinen Code wörtlich.\n\n"
                "Antworte genau so, ohne Überschrift:\n"
                "**Umsetzung:** <was die Stufe baut; bei neu das neue Skript mit genau diesem Inhalt. Nenne jedes "
                "Skript und jede Funktion aus einem anderen Skript, die der Code aufruft, mit Aufruf und Ausgabe. "
                "Schließe mit: Alles andere bleibt, wie es ist.>\n\n"
                f"{ZAUN}bash\n<der ganze Code der Stufe: vollständige Funktionen, ohne Auslassung>\n{ZAUN}\n\n"
                "Regeln:\n"
                "- Genau ein Codeblock, kein Test.\n"
                "- Bei neu das ganze Skript: #!/usr/bin/env bash, set -euo pipefail, die Funktionen, am Ende der Code, "
                f"der sie aufruft, im Wächter {bashteile.WAECHTER} … fi. So lädt ein Test das Skript mit source und "
                "ruft eine Funktion, ohne dass der Rest läuft.\n"
                "- Ein Programm, das ein Test ersetzen muss, steht in einer Variable, und darin nur das Programm: "
                "APT=\"${WERKZEUG_APT:-apt}\". Der Aufruf quotet sie und trägt Argumente und Umleitungen: "
                "\"$APT\" list --upgradable 2>/dev/null. Nie eine ungequotete Variable als Befehl.\n"
                # Welle S11c (BL-405): vorgaben mit wurzel setzt das Präfix des Projekts ein
                "- Jede Umgebungsvariable, über die ein Test eine Quelle ersetzt, beginnt mit WERKZEUG_, dem Präfix "
                "dieses Projekts; nennt der Auftrag eine, heißt sie genau so.\n"
                "- Eine Funktion beginnt in Spalte 0 mit name() { und endet mit } allein in Spalte 0; ihr Rumpf ist "
                "eingerückt.\n"
                "- Bei aendern nur ganze Teile: Funktion, Zuweisung oberster Ebene (NAME=...) und, nach der letzten "
                "Funktion, der Code oberster Ebene. Jede Funktion und Zuweisung ersetzt die gleichnamige des Skripts; "
                "eine neue Funktion kommt hinter die letzte, eine neue Zuweisung vor die erste Funktion; der Code nach "
                "der letzten Funktion ersetzt den des Skripts. Was du änderst, steht ganz da.\n"
                "- Namen, Befehle, Ausgaben, Texte und Meldungen aus der Schnittstelle Zeichen für Zeichen.\n"
                "- Ein Kommentar über einer Funktion sagt, was sie tut, nicht mehr; Fehler laut auf stderr mit einem "
                "Exit-Code ungleich 0, nie still.\n"
                "- Darf ein Befehl scheitern: if ! befehl; then … fi, nie set +e. Keine Funktion heißt start, und "
                "keine eigene Variable heißt wie eine der Shell (BASH_VERSION, HOSTNAME, USER).\n"
                "- Zeilen höchstens 120 Zeichen.\n")
FOKUS_BASH = FOKUS.replace("eines Python-Projekts", "eines Bash-Projekts").replace(
    "naht: <modul>.<funktion>:", "naht: <skript>.<funktion>:").replace(
    "der Dateiname <modul>.py steht", "das Skript <skript>.sh steht")
RUNDE_BASH = RUNDE.replace("eines Python-Projekts", "eines Bash-Projekts").replace(
    "Codeblock python;", "Codeblock bash;") + (
    # Welle S11b (BL-404): die Quellen, die ein Test ersetzen muss
    "\nIn der Wegwerf-Kopie zeigt die Vorgabe jeder Datei, die ein Skript liest, ins Leere "
    f"(.../{bashteile.LEERE}/...). Nennt die Ausgabe so einen Pfad oder eine Umgebungsvariable, die kein Skript liest, "
    "hat der Test eine Quelle nicht über ihre Variable ersetzt: Urteil Test.\n"
    # Welle S12a (BL-408): den Ablauf prüft nur der Test der Stufe, die den Startblock anlegt oder ändert
    "Nennt die Ausgabe, dass der Test ein Skript als Prozess startet, obwohl seine Stufe keinen Startblock anlegt oder "
    "ändert: Urteil Test.\n")
# Welle S10b (BL-399): Der eigene Test einer Stufe ist grün, der einer früheren Stufe gegen ihre Vorlagen rot.
RUNDE_FRUEHER = ("Du bist der Architekt eines Python-Projekts. Das Programm hat die Vorlagen bis zu der Stufe unten in "
                 "eine Wegwerf-Kopie gesetzt. Ihr eigener Abnahmetest ist grün, aber der Abnahmetest einer früheren "
                 "Stufe ist jetzt rot. Entscheide am Auftrag, was ihm widerspricht: die Vorlage dieser Stufe, die "
                 "bricht, was die frühere Stufe zusagt, oder der frühere Test, der an etwas hängt, das diese Stufe "
                 "nach dem Auftrag ändern darf.\n\n"
                 "Antworte genau so, im Urteil Vorlage oder Test:\n"
                 "Urteil: Vorlage\n"
                 "Grund: <ein Satz mit der Stelle im Auftrag>\n"
                 "Bei Urteil: Vorlage danach der ganze neue Text dieser Stufe, wie zuvor mit **Umsetzung:** und genau "
                 "einem Codeblock python; bei Urteil: Test nichts weiter, den früheren Test schreibt danach der "
                 "Testschreiber neu.\n")
RUNDE_FRUEHER_BASH = RUNDE_FRUEHER.replace("eines Python-Projekts", "eines Bash-Projekts").replace(
    "Codeblock python;", "Codeblock bash;") + (
    "\nIn der Wegwerf-Kopie zeigt die Vorgabe jeder Datei, die ein Skript liest, ins Leere "
    f"(.../{bashteile.LEERE}/...). Nennt die Ausgabe so einen Pfad oder eine Umgebungsvariable, die kein Skript liest, "
    "hat der frühere Test eine Quelle nicht über ihre Variable ersetzt, etwa eine, die diese Stufe neu liest: Urteil "
    "Test.\n"
    "Wenn der frühere Test ein Skript als Prozess startet, obwohl seine Stufe keinen Startblock anlegt oder ändert, "
    "ist das Urteil Test: Er prüft dann nur die Funktionen seiner Stufe.\n"
    # Welle S13a (BL-410): im vierten Plan urteilten zwei Runden hier Vorlage
    "Verlangt der frühere Test die ganze Ausgabe des Ablaufs, und ändert diese Stufe den Startblock, wie der Auftrag "
    "es will, ist das Urteil Test.\n")


# Welle S75b (Kit-BL-395): dieselben Vorgaben für ein Projekt in JavaScript: ES-Module unter src/, dazu die Seite und
# ihr Stil als ganze Dateien. Die Tests bleiben pytest und rufen den Code über die Brücke zu Node (jsbruecke).
SCHNITT_JS = ("Du bist der Architekt eines JavaScript-Projekts: eine Seite im Browser mit HTML, CSS und JavaScript als "
              "ES-Module, ohne Pakete. Schneide den Auftrag unten in Stufen. Jede Stufe setzt später ein kleines "
              "lokales Modell in einem Schritt um: Es bekommt den Text der Stufe, die Datei und einen Abnahmetest und "
              "antwortet mit Blöcken SEARCH/REPLACE.\n\n"
              "Regeln:\n"
              "- Jede Stufe ändert genau eine Datei unter src/ oder legt sie neu an, in ihrem Ordner: ein Modul ohne "
              "DOM (Regeln, Rechnen, Zustand) src/logik/<name>.js, was im Browser speichert oder etwas abruft "
              "(localStorage, fetch) src/daten/<name>.js, ein Modul am DOM (baut das DOM, verdrahtet Ereignisse oder "
              "lädt ein solches Modul) src/oberflaeche/<name>.js, der Start src/main.js, die Seite "
              "src/<name>.html, ihr Stil src/stil/<name>.css. Eine Datei, die es gibt, ändert die Stufe dort, wo sie "
              "liegt (Kit-BL-587).\n"
              "- Die Logik (Regeln, Rechnen, Zustand) steht in Funktionen ohne DOM; was das DOM baut oder Ereignisse "
              "verdrahtet, steht in eigenen Funktionen, die document und das Element als Argument bekommen. Ein Modul "
              "src/main.js verdrahtet beim Laden der Seite.\n"
              "- Eine Stufe bringt eine Funktion oder wenige, die zusammengehören, zusammen höchstens rund 80 Zeilen; "
              "die Seite und ihr Stil sind je eine Stufe.\n"
              "- Erst Logik und Daten, dann die Seite, dann die Module am DOM, danach src/main.js und der Stil: Die Seite "
              "legt die ids fest, die der Code sucht, und die Tests laden sie (Kit-BL-722). Jede Verdrahtung in einer "
              "bestehenden Datei ist eine eigene Stufe.\n"
              "- Schneide so fein, wie der Auftrag es hergibt: meist 3 bis 5 Stufen; eine einzige Stufe nur, wenn er "
              "nur eine kleine Änderung verlangt (Kit-BL-457).\n"
              "- Eine Testdatei ist nie eine Stufe: Die Tests schreibt die Werkbank je Stufe selbst.\n"
              "- Halte die Schnittstelle aus dem Auftrag ein: Dateien, Namen, Aufrufe und Texte.\n"
              f"- Höchstens {STUFEN_HOECHSTENS} Stufen.\n\n"
              "Antworte nur mit den Stufen, je genau so:\n"
              f"## Stufe <n> {STRICH} <Titel>\n"
              "neu: src/logik/<name>.js   (oder src/daten/<name>.js, src/oberflaeche/<name>.js, src/main.js, "
              "src/<name>.html, src/stil/<name>.css; aendern: <der Pfad, unter dem die Datei liegt>)\n"
              "funktion: <Name>, <Name>   (bei aendern eines Moduls Pflicht: jede Funktion, Klasse oder Konstante "
              "oberster Ebene, die die Stufe ändert oder anlegt; bei .html und .css keine Zeile funktion, die Stufe "
              "schreibt die ganze Datei)\n"
              "inhalt: <ein bis drei Sätze: was die Stufe baut, mit den Namen aus der Schnittstelle>\n")
VORLAGE_JS = ("Du bist der Architekt eines JavaScript-Projekts und schreibst den Text einer Stufe aus dem Schnitt "
              "unten. Ein kleines lokales Modell setzt ihn um: Es bekommt deinen Text, die Datei und einen "
              "Abnahmetest und übernimmt deinen Code wörtlich.\n\n"
              "Antworte genau so, ohne Überschrift:\n"
              "**Umsetzung:** <was die Stufe baut; bei neu die neue Datei mit genau diesem Inhalt. Nenne jede Funktion "
              "aus einem anderen Modul, die der Code aufruft, mit Aufruf und Rückgabe. Schließe mit: Alles andere "
              "bleibt, wie es ist.>\n\n"
              f"{ZAUN}javascript\n<der ganze Code der Stufe: vollständige Funktionen, ohne Auslassung; bei einer "
              f"Seite der Zaun html, bei einem Stil css>\n{ZAUN}\n\n"
              "Regeln:\n"
              "- Genau ein Codeblock, kein Test.\n"
              "- Ein Modul ist ein ES-Modul ohne Pakete: import mit dem Pfad ab dieser Datei samt .js, im selben Ordner "
              "etwa import { regeln } from \"./regeln.js\", aus src/oberflaeche/ in die Logik import { regeln } from "
              "\"../logik/regeln.js\", aus src/main.js \"./oberflaeche/spiel.js\" (Kit-BL-587); jede Funktion, die "
              "ein Test oder ein anderes Modul ruft, mit export.\n"
              "- Bei aendern eines Moduls nur ganze Teile: Funktion, Klasse, const oder let mit einem Namen, import. "
              "Jeder ersetzt den gleichnamigen der Datei an seiner Stelle; ein neuer kommt dazu, eine Konstante vor "
              "die erste Funktion, eine Funktion hinter die letzte, ein import hinter den letzten; ein import aus "
              "einem Modul, aus dem die Datei schon lädt, ersetzt den alten, mit den Namen beider (Kit-BL-597). Was "
              "du änderst, steht ganz da.\n"
              "- Jede Deklaration steht allein in ihren Zeilen und endet mit ; oder mit der Klammer, die ihren Rumpf "
              "schließt.\n"
              "- Eine Seite (.html) und ein Stil (.css) stehen immer ganz da, auch bei aendern. Die Seite lädt ihr "
              "Skript mit <script type=\"module\" src=\"main.js\"></script> und ihren Stil mit <link "
              "rel=\"stylesheet\" href=\"stil/<name>.css\">.\n"
              "- Die Logik ohne DOM; was ein Test festlegen muss (Zufall, Uhr), kommt als Argument.\n"
              # Welle S82 (Kit-BL-593): Im Feld begann starte immer beim Anfang; der Test für das Passen per Klick
              # suchte die Klicks bis zum Passen im Kopf, 12 000 bis 25 000 Token lang, und der Lauf kam nicht durch
              "- Die Funktion, die den Ablauf am DOM startet (etwa starte), nimmt den Zustand, mit dem sie beginnt, "
              "als letztes Argument, mit dem Anfang als Vorgabe: export function starte(wurzel, anzeige, dok, "
              "zustand = anfang()); src/main.js ruft sie ohne. So beginnt ein Test mitten im Ablauf, etwa dort, wo "
              "ein Spieler passt (Kit-BL-593). Beginnt sie mit dem, was src/daten/ im Browser gespeichert hat, lädt sie "
              "es selbst, ohne dieses Argument; der Test gibt dann den Speicher mit. "
              "Braucht sie mehr von der Seite (ein Formular, Felder, Knöpfe), holt sie "
              "es selbst mit dok.getElementById; nennt die Schnittstelle ihre Argumente nicht, heißt sie dann starte(dok, "
              "zustand = anfang()), und src/main.js ruft starte(document).\n"
              # Welle S105 (Kit-BL-722): Der Start übergab document.body, und das Zeichnen leerte die ganze Seite
              "- Geleert und neu gezeichnet (replaceChildren) wird nur ein eigenes, leeres Element der Seite, das neben "
              "Überschrift, Formular und Knöpfen steht: nie document.body und nie eins, in dem schon etwas steht. Was "
              "der Code dort baut, steht nicht noch einmal in der Seite (Kit-BL-722).\n"
              "- Das DOM nur über document.createElement, textContent, className, classList, dataset, setAttribute, "
              "append, appendChild, replaceChildren und addEventListener; kein innerHTML (außer = \"\" zum Leeren) "
              "und kein document.write.\n"
              # Welle S105 (Kit-BL-715): Felder kannte die Brücke nicht, und die Regeln schwiegen dazu
              "- Felder über value, checked, disabled und focus(). Ein Feld mit seinem Knopf steht in einem form, sonst "
              "tut die Eingabetaste nichts; der Code hört auf submit, nicht auf den Klick, und ruft zuerst "
              "ereignis.preventDefault(), sonst lädt der Browser die Seite neu. Steht min, max oder required in der "
              "Seite, hält der Browser ein falsches Feld selbst auf, und submit kommt nie: Will der Auftrag eine eigene "
              "Meldung, trägt das Formular novalidate.\n"
              # Welle S124 (Kit-BL-786): Die Brücke rollt die Seite, aber wo ein Element liegt, weiß sie nicht
              "- Was davon abhängt, wie weit die Seite gerollt ist (ein Knopf „Nach oben“, eine Leiste, die sich "
              "ändert), hört am window auf scroll und liest window.scrollY; das stellt ein Test nach. Wo ein Element "
              "liegt, kennt kein Test, und ein IntersectionObserver meldet dort jedes einmal als sichtbar. Nach oben "
              "führt window.scrollTo({ top: 0, behavior: \"smooth\" }) (Kit-BL-786).\n"
              "- Namen, Aufrufe, Rückgaben, Texte und Meldungen aus der Schnittstelle Zeichen für Zeichen.\n"
              "- Ein Kommentar über einer Funktion sagt, was sie tut, nicht mehr; Fehler laut mit throw new Error "
              "(oder RangeError, TypeError), nie still.\n"
              "- Zeilen höchstens 120 Zeichen.\n")
FOKUS_JS = FOKUS.replace("eines Python-Projekts", "eines JavaScript-Projekts").replace(
    "der Dateiname <modul>.py steht", "das Modul <modul>.js steht")
# Welle S105 (Kit-BL-714): Wer über einen roten Test urteilt, muss wissen, was die Brücke kann. In der Probe hieß es,
# der Test erwarte, „dass die Brücke eine Python-Liste als PHP-Array übergibt“; genau das tut sie.
# Welle S124 (Kit-BL-787): Hier stand nur im_dom, und dreimal in einer Kaskade hieß es, im_seite lade keine Module.
BRUECKE_JS = ("\nDer Test ruft den Code über eine Brücke: rufe(…) oder im_dom(\"<datei>\", \"<funktion>\", <argumente>, "
              "ereignisse=[…]). im_seite(\"<datei>\", ereignisse=[…]) lädt die ganze Seite wie der Browser, mit ihren "
              "Modulen, auch src/main.js; was der Code dort beim Laden tut, ist geschehen, bevor die Ereignisse kommen. "
              "Zahlen, Texte, None, Listen und dicts gehen als Werte von JavaScript hin und her; "
              "ereignisse=, uhr=, speicher=, antworten=, seite= und module= gehören der Brücke. Ein Ereignis tut, was "
              "der Mensch im Browser tut, und was der Browser aufhält, hält auch sie auf; rolle(400) rollt die Seite, und "
              "lauf.gerollt ist, wo sie am Ende steht. Nur im_dom mit seite=\"<datei>\" stellt die Seite des Projekts "
              "ohne ihre Module hin, und selektor(\"#x\") ist ein Element daraus. lauf.text(…) ist, "
              "was der Mensch dort liest, lauf.sichtbar(…), ob er es sieht; ein Attribut ohne Wert wie hidden steht mit "
              "leerem Text unter attribute.\n")
RUNDE_JS = RUNDE.replace("eines Python-Projekts", "eines JavaScript-Projekts").replace(
    "Codeblock python;", "Codeblock javascript (bei einer Seite html, bei einem Stil css);") + BRUECKE_JS
RUNDE_FRUEHER_JS = RUNDE_FRUEHER.replace("eines Python-Projekts", "eines JavaScript-Projekts").replace(
    "Codeblock python;", "Codeblock javascript (bei einer Seite html, bei einem Stil css);") + BRUECKE_JS


# Welle S84a (Kit-BL-582): PHP 8.4 ohne Composer, Seiten auf dem Server, die Datenbank MariaDB über PDO. Die Ordner
# stehen von Anfang an fest (wie in JavaScript seit Welle S79): Seiten direkt in src/, Funktionen ohne Ausgabe und
# ohne Datenbank in src/logik/, der Zugriff auf die Datenbank in src/daten/, der Stil in src/stil/.
SCHNITT_PHP = ("Du bist der Architekt eines PHP-Projekts: Seiten, die PHP 8.4 auf dem Server baut, ohne Composer und "
               "ohne Pakete, die Daten in MariaDB über PDO. Schneide den Auftrag unten in Stufen. Jede Stufe setzt "
               "später ein kleines lokales Modell in einem Schritt um: Es bekommt den Text der Stufe, die Datei und "
               "einen Abnahmetest und antwortet mit Blöcken SEARCH/REPLACE.\n\n"
               "Regeln:\n"
               "- Jede Stufe ändert genau eine Datei unter src/ oder legt sie neu an, in ihrem Ordner: Funktionen ohne "
               "Ausgabe und ohne Datenbank (Rechnen, Prüfen, Text) src/logik/<name>.php, der Zugriff auf die "
               "Datenbank (Tabellen, Lesen, Schreiben) src/daten/<name>.php, eine Seite direkt src/<name>.php, der "
               "Stil src/stil/style.css. Eine Datei, die es gibt, ändert die Stufe dort, wo sie liegt (Kit-BL-582).\n"
               "- Eine Seite liest Eingaben, ruft Funktionen aus logik/ und daten/ und zeigt HTML; die Regeln und das "
               "SQL stehen nicht in der Seite.\n"
               "- Eine Stufe bringt eine Funktion oder wenige, die zusammengehören, zusammen höchstens rund 80 Zeilen; "
               "jede Seite ist eine Stufe.\n"
               # Welle S105 (Kit-BL-717): In der Probe bekam jede der vier Seiten ihren eigenen Stil und eine Stufe dafür
               "- Alle Seiten teilen sich einen Stil, src/stil/style.css, und er ist eine einzige Stufe, die letzte; "
               "gibt es ihn schon, ändert ihn eine Stufe nur, wenn etwas Neues ihn braucht.\n"
               "- Erst die Bausteine (logik/, daten/), dann die Seite, die sie nutzt; eine Stufe lädt nur Dateien, die "
               "es schon gibt oder die eine frühere Stufe anlegt.\n"
               # Welle S105 (Kit-BL-714): Der Schnitt erfand datenbank() und tabellen_erstellen(), in falscher Folge
               "- Hat das Projekt noch keine Datenbank und braucht der Auftrag eine, sind die ersten zwei Stufen: "
               "src/daten/schema.php mit schema_anlegen(PDO $db): void, die alle Tabellen anlegt, dann "
               "src/daten/verbindung.php mit verbindung(): PDO, die sie ruft. Eine neue Tabelle später ändert "
               "schema.php.\n"
               "- Schneide so fein, wie der Auftrag es hergibt: meist 3 bis 5 Stufen; eine einzige Stufe nur, wenn er "
               "nur eine kleine Änderung verlangt (Kit-BL-457).\n"
               "- Eine Testdatei ist nie eine Stufe: Die Tests schreibt die Werkbank je Stufe selbst.\n"
               "- Halte die Schnittstelle aus dem Auftrag ein: Dateien, Namen, Aufrufe und Texte.\n"
               f"- Höchstens {STUFEN_HOECHSTENS} Stufen.\n\n"
               "Antworte nur mit den Stufen, je genau so:\n"
               f"## Stufe <n> {STRICH} <Titel>\n"
               "neu: src/logik/<name>.php   (oder src/daten/<name>.php, src/<name>.php für eine Seite, "
               "src/stil/style.css; aendern: <der Pfad, unter dem die Datei liegt>)\n"
               "funktion: <Name>, <Name>   (bei aendern einer Datei unter logik/ oder daten/ Pflicht: jede Funktion, "
               "Klasse oder Konstante oberster Ebene, die die Stufe ändert oder anlegt; bei einer Seite und bei .css "
               "keine Zeile funktion, die Stufe schreibt die ganze Datei)\n"
               "inhalt: <ein bis drei Sätze: was die Stufe baut, mit den Namen aus der Schnittstelle>\n")
VORLAGE_PHP = ("Du bist der Architekt eines PHP-Projekts und schreibst den Text einer Stufe aus dem Schnitt unten. Ein "
               "kleines lokales Modell setzt ihn um: Es bekommt deinen Text, die Datei und einen Abnahmetest und "
               "übernimmt deinen Code wörtlich.\n\n"
               "Antworte genau so, ohne Überschrift:\n"
               "**Umsetzung:** <was die Stufe baut; bei neu die neue Datei mit genau diesem Inhalt. Nenne jede Funktion "
               "aus einer anderen Datei, die der Code aufruft, mit Aufruf und Rückgabe. Schließe mit: Alles andere "
               "bleibt, wie es ist.>\n\n"
               f"{ZAUN}php\n<der ganze Code der Stufe: vollständige Funktionen, ohne Auslassung; bei einem Stil der "
               f"Zaun css>\n{ZAUN}\n\n"
               "Regeln:\n"
               "- Genau ein Codeblock, kein Test.\n"
               "- PHP 8.4 ohne Composer und ohne Pakete. Eine neue Datei und jede Seite beginnen mit <?php und in der "
               "Zeile darunter declare(strict_types=1);. Typen an jedem Parameter und jeder Rückgabe.\n"
               "- Laden mit require_once __DIR__ . '/<datei>.php'; aus einer Seite in die Logik require_once __DIR__ . "
               "'/logik/<datei>.php', aus src/daten/ in die Logik require_once __DIR__ . '/../logik/<datei>.php'.\n"
               "- Bei aendern einer Datei unter logik/ oder daten/ nur ganze Teile: function, class, const, "
               "require_once. Jeder ersetzt den gleichnamigen der Datei an seiner Stelle; ein neuer kommt dazu, eine "
               "Konstante vor die erste Funktion, eine Funktion hinter die letzte, ein require_once hinter das "
               "letzte. Was du änderst, steht ganz da; ohne <?php oben. Eine Datei unter logik/ oder daten/ gibt "
               "nichts aus.\n"
               "- Eine Seite (src/<name>.php) und ein Stil (.css) stehen immer ganz da, auch bei aendern: oben PHP "
               "(Eingaben lesen, Funktionen rufen), darunter HTML; jeder Wert im HTML mit <?= htmlspecialchars($wert) "
               "?>, eine Liste mit foreach (…): ?> … <?php endforeach; ?>. Ein Formular schickt POST; die Seite prüft "
               "die Eingaben, speichert und leitet weiter: header('Location: /index.php', true, 303); exit;. Den Stil "
               "lädt jede Seite mit <link rel=\"stylesheet\" href=\"/stil/style.css\">, auch wenn er erst in einer "
               "späteren Stufe entsteht.\n"
               "- Die Datenbank ist MariaDB über PDO: die Verbindung aus verbindung(): PDO in src/daten/verbindung.php "
               "(liest DB_DSN, DB_BENUTZER und DB_PASSWORT aus der Umgebung, sonst einstellungen.ini im Ordner des "
               "Projekts; ERRMODE_EXCEPTION, FETCH_ASSOC; ruft schema_anlegen). Jede Funktion unter daten/ nimmt PDO "
               "$db als erstes Argument. Werte nur über ?-Platzhalter mit prepare und execute, nie in den SQL-Text "
               "gesetzt; Tabellen mit CREATE TABLE IF NOT EXISTS, DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci; "
               "Geld als INT in Cent, ein Datum als DATE ('YYYY-MM-DD'); was zusammengehört, in einer Transaktion.\n"
               "- Ändert die Stufe eine Tabelle, die es schon gibt, steht das Neue im CREATE TABLE und gleich danach noch "
               "einmal als eigenes $db->exec(\"…\"); denn CREATE TABLE IF NOT EXISTS ändert keine Tabelle, die der "
               "Mensch schon hat: eine neue Spalte mit ALTER TABLE <tabelle> ADD COLUMN IF NOT EXISTS <spalte> <typ> "
               "NOT NULL DEFAULT <wert> (ein Datum mit NULL statt NOT NULL), ein anderer Typ mit MODIFY COLUMN, ein "
               "anderer Name mit CHANGE COLUMN IF EXISTS <alt> <neu> <typ>. Es läuft bei jedem Aufruf einer Seite und "
               "nimmt nie Daten weg (Kit-BL-626).\n"
               "- Eine Seite holt die Verbindung so: try { $db = verbindung(); } catch (PDOException) { "
               "http_response_code(503); exit('Die Datenbank ist nicht erreichbar.'); } — nur diese eine Zeile im try; "
               "einen anderen Fehler der Datenbank fängt sie nicht (Kit-BL-627).\n"
               "- Was ein Test festlegen muss (das heutige Datum, Zufall), kommt als Argument.\n"
               "- Namen, Aufrufe, Rückgaben, Texte und Meldungen aus der Schnittstelle Zeichen für Zeichen.\n"
               "- Ein Kommentar über einer Funktion sagt, was sie tut, nicht mehr; Fehler laut mit throw new "
               "InvalidArgumentException (falsche Eingabe) oder DomainException (verletzte Regel), mit einer Meldung, "
               "die den falschen Wert nennt; nie still, nie var_dump oder echo zur Fehlersuche.\n"
               "- Vergleiche mit === und !==; kein eval, kein extract, kein mysqli.\n"
               "- Zeilen höchstens 120 Zeichen.\n")
FOKUS_PHP = FOKUS.replace("eines Python-Projekts", "eines PHP-Projekts").replace(
    "der Dateiname <modul>.py steht", "die Datei <name>.php steht")
BRUECKE_PHP = ("\nDer Test ruft den Code über eine Brücke: rufe(\"<datei>\", \"<funktion>\", <argumente>, db=db). Zahlen, "
               "Texte, None, Listen und dicts gehen als Werte von PHP hin und her (Arrays), DB als Argument ist die "
               "Verbindung. Die Datenbank des Tests gibt es nur im Block with datenbank() as db; fragt der Test sie "
               "danach noch, ist das Urteil Test.\n")
RUNDE_PHP = RUNDE.replace("eines Python-Projekts", "eines PHP-Projekts").replace(
    "Codeblock python;", "Codeblock php (bei einem Stil css);") + BRUECKE_PHP
RUNDE_FRUEHER_PHP = RUNDE_FRUEHER.replace("eines Python-Projekts", "eines PHP-Projekts").replace(
    "Codeblock python;", "Codeblock php (bei einem Stil css);") + BRUECKE_PHP


# Welle S92 (Kit-BL-396): Flutter 3.50 mit Dart; die Tests bleiben pytest und bedienen die App über die Brücke
# (flutterbruecke). Die Ordner stehen von Anfang an fest: Daten und Regeln ohne Flutter in src/logik/, Laden und
# Speichern in src/daten/, Widgets und Seiten in src/oberflaeche/, der Start in src/main.dart. Was das Modell in der
# Probe falsch machte, steht als Regel darin: der alte import von Material, const vor einem Widget mit einem Rückruf,
# labelText ohne InputDecoration, Umlaute in Namen, ein vergessenes mounted.
SCHNITT_FLUTTER = ("Du bist der Architekt eines Flutter-Projekts: eine App in Dart mit Flutter für das Handy, ohne "
                   "andere Pakete als die in pubspec.yaml. Schneide den Auftrag unten in Stufen. Jede Stufe setzt "
                   "später ein kleines lokales Modell in einem Schritt um: Es bekommt den Text der Stufe, die Datei "
                   "und einen Abnahmetest und antwortet mit Blöcken SEARCH/REPLACE.\n\n"
                   "Regeln:\n"
                   "- Jede Stufe ändert genau eine Datei unter src/ oder legt sie neu an, in ihrem Ordner: Daten und "
                   "Regeln (Klassen, Rechnen, Prüfen) in reinem Dart ohne Flutter src/logik/<name>.dart, Laden und "
                   "Speichern src/daten/<name>.dart, ein Widget oder eine Seite src/oberflaeche/<name>.dart, der "
                   "Start src/main.dart. Dateinamen klein, mit _ zwischen den Wörtern. Eine Datei, die es gibt, ändert "
                   "die Stufe dort, wo sie liegt (Kit-BL-396).\n"
                   "- Eine Seite zeigt und ruft; die Regeln und das Speichern stehen nicht in ihr. Eine Liste, ein "
                   "Formular oder ein Dialog ist ein eigenes Widget in seiner eigenen Datei und bekommt seine Daten "
                   "und Rückrufe über den Konstruktor: So prüft ein Test es allein.\n"
                   "- Eine Stufe bringt eine Klasse oder wenige Funktionen, die zusammengehören, zusammen höchstens "
                   "rund 80 Zeilen, eine Seite rund 120. Ein StatefulWidget und sein State sind eine Stufe.\n"
                   "- Erst die Bausteine (logik/, daten/), dann die Widgets, dann die Seite, zuletzt src/main.dart, "
                   "das sie startet.\n"
                   "- Nach jeder Stufe läuft die App noch: Bekommt ein Widget, eine Klasse oder eine Funktion, die es "
                   "schon gibt, einen neuen Parameter, hat er eine Vorgabe oder darf null sein; eine spätere Stufe "
                   "gibt ihn mit. Nimmt oder liefert eine Funktion, die schon jemand ruft, etwas anderes, bleibt sie, "
                   "und die neue bekommt einen eigenen Namen, neben lade etwa ladeListen (Kit-BL-662). Gibt ein Widget "
                   "über einen Rückruf mehr mit als bisher, hat jede Datei, die ihn übergibt, danach ihre eigene Stufe "
                   "(Kit-BL-654).\n"
                   "- Schneide so fein, wie der Auftrag es hergibt: meist 3 bis 6 Stufen; eine einzige Stufe nur, wenn "
                   "er nur eine kleine Änderung verlangt (Kit-BL-457).\n"
                   "- Eine Testdatei ist nie eine Stufe: Die Tests schreibt die Werkbank je Stufe selbst. "
                   "pubspec.yaml, android/ und web/ sind auch nie eine.\n"
                   "- Halte die Schnittstelle aus dem Auftrag ein: Dateien, Namen, Aufrufe und Texte.\n"
                   f"- Höchstens {STUFEN_HOECHSTENS} Stufen.\n\n"
                   "Antworte nur mit den Stufen, je genau so:\n"
                   f"## Stufe <n> {STRICH} <Titel>\n"
                   "neu: src/logik/<name>.dart   (oder src/daten/<name>.dart, src/oberflaeche/<name>.dart, "
                   "src/main.dart; aendern: <der Pfad, unter dem die Datei liegt>)\n"
                   "funktion: <Name>, <Name>   (bei aendern Pflicht: jede Klasse, jedes enum, jede Funktion oder "
                   "Konstante oberster Ebene, die die Stufe ändert oder anlegt; ändert sich eine Methode, die Klasse, "
                   "bei einer Seite auch die Klasse ihres State)\n"
                   "inhalt: <ein bis drei Sätze: was die Stufe baut, mit den Namen aus der Schnittstelle>\n")
VORLAGE_FLUTTER = ("Du bist der Architekt eines Flutter-Projekts und schreibst den Text einer Stufe aus dem Schnitt "
                   "unten. Ein kleines lokales Modell setzt ihn um: Es bekommt deinen Text, die Datei und einen "
                   "Abnahmetest und übernimmt deinen Code wörtlich.\n\n"
                   "Antworte genau so, ohne Überschrift:\n"
                   "**Umsetzung:** <was die Stufe baut; bei neu die neue Datei mit genau diesem Inhalt. Nenne jede "
                   "Funktion und jedes Widget aus einer anderen Datei, die der Code nutzt, mit Aufruf und Rückgabe. "
                   "Schließe mit: Alles andere bleibt, wie es ist.>\n\n"
                   f"{ZAUN}dart\n<der ganze Code der Stufe: vollständige Klassen und Funktionen, ohne Auslassung>\n"
                   f"{ZAUN}\n\n"
                   "Regeln:\n"
                   "- Genau ein Codeblock, kein Test.\n"
                   "- Material kommt nur aus import 'package:material_ui/material_ui.dart';, nie aus "
                   "package:flutter/material.dart und nie aus beiden. Eigene Dateien mit dem Pfad ab dieser Datei: aus "
                   "src/oberflaeche/ in die Logik import '../logik/<name>.dart';, im selben Ordner import "
                   "'<name>.dart';, aus src/main.dart import 'oberflaeche/<name>.dart';. Andere Pakete als die in "
                   "pubspec.yaml gibt es nicht.\n"
                   "- Bei aendern nur ganze Teile oberster Ebene: Klasse, enum, Funktion, const oder final, import. "
                   "Jeder ersetzt den gleichnamigen der Datei an seiner Stelle; ein neuer kommt dazu, ein import zu "
                   "den anderen. Eine Klasse steht immer ganz da, auch wenn sich nur eine Methode ändert, und zu einem "
                   "StatefulWidget gehört sein State.\n"
                   "- src/logik/ ist reines Dart. Eine Klasse für Daten hat final Felder, einen const Konstruktor mit "
                   "benannten Parametern und, was gebraucht wird, copyWith, toJson() und factory "
                   "<Name>.fromJson(Map<String, dynamic> json); fehlt in altem JSON ein Feld, gilt eine Vorgabe "
                   "(json['notiz'] as String? ?? ''), damit die Daten des Menschen nach jedem Update lesbar bleiben "
                   "(Kit-BL-642). Eine Funktion ändert die Liste, die sie bekommt, nie: Sie gibt eine neue zurück, "
                   "[...liste, neu].\n"
                   "- src/daten/ speichert mit SharedPreferencesAsync aus "
                   "'package:shared_preferences/shared_preferences.dart' einen Text je Schlüssel: jsonEncode([for "
                   "(final e in liste) e.toJson()]) beim Speichern, jsonDecode beim Laden, und null heißt: noch nichts "
                   "gespeichert. Sind die Daten nicht "
                   "lesbar, hebt Laden den Text unter einem zweiten Schlüssel auf ('<schluessel>.defekt') und wirft "
                   "dann FormatException mit einem Satz für den Menschen, statt eine leere Liste zu liefern; die Seite "
                   "zeigt den Satz und beginnt leer.\n"
                   "- Ein Widget bekommt Daten und Rückrufe als benannte Parameter: const <Name>({super.key, required "
                   "this.<daten>, required this.bei<Tun>});. Ohne eigenen Zustand ist es ein StatelessWidget. Zustand "
                   "ändert sich nur in setState; ein TextEditingController ist ein final Feld des State und endet in "
                   "dispose(); nach jedem await im State steht zuerst if (!mounted) return;.\n"
                   "- Jeder IconButton hat einen tooltip, jedes TextField eine Beschriftung: decoration: "
                   "InputDecoration(labelText: '<Text>'). Daran finden Mensch und Test sie. Hat eine ListTile einen "
                   "Haken, tut ihr onTap dasselbe wie er: Ein Mensch tippt auf den Text, nicht auf das Kästchen.\n"
                   "- const steht nur vor einem Widget, dessen Argumente alle fest sind: nie vor AppBar, Scaffold, "
                   "einem Knopf mit onPressed oder einem Widget mit einer Variablen.\n"
                   "- Auf den Bildschirm passt es auch mit viel Text: ein ListView in einer Column steht in Expanded, "
                   "ein langer Text in einer Row in Expanded, ein Formular in SingleChildScrollView, denn die Tastatur "
                   "nimmt ihm die halbe Höhe.\n"
                   "- Was ein Test festlegen muss (das heutige Datum, Zufall), kommt als Parameter, der null sein "
                   "darf: DateTime? heute. Ein Tag ohne Uhrzeit ist DateTime.utc(jahr, monat, tag), so stimmen "
                   "Abstände auch über die Zeitumstellung.\n"
                   "- Namen, Aufrufe, Rückgaben, Texte und Meldungen aus der Schnittstelle Zeichen für Zeichen. Namen "
                   "im Code ohne Umlaute und ß (loeschen, groesse), Texte für den Menschen mit ihnen (Löschen).\n"
                   "- Ein Kommentar /// über einer Klasse oder Funktion sagt, was sie tut, nicht mehr. Fehler laut mit "
                   "throw ArgumentError('<Meldung>') in logik/; die Seite fängt sie mit on ArgumentError catch (e) und "
                   "zeigt '${e.message}' am Feld (errorText) oder in einer SnackBar. Nie ein leerer catch-Block, nie "
                   "print.\n"
                   "- Zeilen höchstens 120 Zeichen.\n")
FOKUS_FLUTTER = FOKUS.replace("eines Python-Projekts", "eines Flutter-Projekts").replace(
    "der Dateiname <modul>.py steht", "die Datei <modul>.dart steht")
RUNDE_FLUTTER = RUNDE.replace("eines Python-Projekts", "eines Flutter-Projekts").replace(
    "Codeblock python;", "Codeblock dart;") + (
    "\nSteht in der Ausgabe „… ist nicht zu sehen; zu sehen: …“, folgt darauf alles, was die App an dieser Stelle "
    "zeigte: Vergleich es mit dem Auftrag. Hinter einem offenen Dialog und unter der Tastatur ist nichts zu sehen; "
    "verlangt der Test es trotzdem, ist das Urteil Test.\n")
RUNDE_FRUEHER_FLUTTER = RUNDE_FRUEHER.replace("eines Python-Projekts", "eines Flutter-Projekts").replace(
    "Codeblock python;", "Codeblock dart;")


# Welle S111 (Kit-BL-387): PowerShell 7 ohne Module aus dem Netz, ein Programm für das Terminal. Die Ordner stehen von
# Anfang an fest: Funktionen ohne Bildschirm und ohne Dateien in src/logik/, Lesen und Speichern in src/daten/, was mit
# dem Menschen redet in src/oberflaeche/, das Programm direkt in src/. Die Regeln nennen, was das Modell in der Probe
# (Welle S109) falsch machte und was in PowerShell anders ist als in jeder anderen Sprache des Kits.
SCHNITT_PWSH = ("Du bist der Architekt eines PowerShell-Projekts: ein Programm in PowerShell 7, das der Mensch in seinem "
                "Terminal startet, ohne Module aus dem Netz. Schneide den Auftrag unten in Stufen. Jede Stufe setzt "
                "später ein kleines lokales Modell in einem Schritt um: Es bekommt den Text der Stufe, die Datei und "
                "einen Abnahmetest und antwortet mit Blöcken SEARCH/REPLACE.\n\n"
                "Regeln:\n"
                "- Jede Stufe ändert genau eine Datei unter src/ oder legt sie neu an, in ihrem Ordner: Funktionen ohne "
                "Bildschirm und ohne Dateien (Rechnen, Prüfen, Text) src/logik/<name>.ps1, Lesen und Speichern "
                "src/daten/<name>.ps1, was mit dem Menschen redet (Menü, Fragen, Anzeigen) src/oberflaeche/<name>.ps1, "
                "das Programm, das er startet, direkt src/<name>.ps1. Dateinamen klein und ohne Umlaute. Eine Datei, "
                "die es gibt, ändert die Stufe dort, wo sie liegt (Kit-BL-387).\n"
                "- Das Programm nimmt die Argumente, lädt die Dateien aus den Ordnern und ruft eine Funktion aus "
                "src/oberflaeche/; Regeln, Speichern und Menü stehen nicht in ihm.\n"
                "- Eine Funktion heißt wie ein Befehl von PowerShell: ein englisches Verb, ein Strich, ein Hauptwort "
                "(Get-Summe, Add-Eintrag, Save-Liste), so wie der Auftrag sie nennt.\n"
                "- Eine Stufe bringt eine Funktion oder wenige, die zusammengehören, zusammen höchstens rund 80 Zeilen; "
                "das Programm ist eine eigene Stufe.\n"
                "- Erst logik/ und daten/, dann oberflaeche/, zuletzt das Programm; eine Stufe lädt nur Dateien, die es "
                "schon gibt oder die eine frühere Stufe anlegt.\n"
                "- Schneide so fein, wie der Auftrag es hergibt: meist 3 bis 5 Stufen; eine einzige Stufe nur, wenn er "
                "nur eine kleine Änderung verlangt (Kit-BL-457).\n"
                "- Eine Testdatei ist nie eine Stufe: Die Tests schreibt die Werkbank je Stufe selbst.\n"
                "- Halte die Schnittstelle aus dem Auftrag ein: Dateien, Namen, Parameter und Texte.\n"
                f"- Höchstens {STUFEN_HOECHSTENS} Stufen.\n\n"
                "Antworte nur mit den Stufen, je genau so:\n"
                f"## Stufe <n> {STRICH} <Titel>\n"
                "neu: src/logik/<name>.ps1   (oder src/daten/<name>.ps1, src/oberflaeche/<name>.ps1, src/<name>.ps1 "
                "für das Programm; aendern: <der Pfad, unter dem die Datei liegt>)\n"
                "funktion: <Name>, <Name>   (bei aendern einer Datei in logik/, daten/ oder oberflaeche/ Pflicht: jede "
                "Funktion und jede Konstante oberster Ebene, die die Stufe ändert oder anlegt; beim Programm keine "
                "Zeile funktion, die Stufe schreibt die ganze Datei)\n"
                "inhalt: <ein bis drei Sätze: was die Stufe baut, mit den Namen aus der Schnittstelle>\n")
VORLAGE_PWSH = ("Du bist der Architekt eines PowerShell-Projekts und schreibst den Text einer Stufe aus dem Schnitt "
                "unten. Ein kleines lokales Modell setzt ihn um: Es bekommt deinen Text, die Datei und einen "
                "Abnahmetest und übernimmt deinen Code wörtlich.\n\n"
                "Antworte genau so, ohne Überschrift:\n"
                "**Umsetzung:** <was die Stufe baut; bei neu die neue Datei mit genau diesem Inhalt. Nenne jede "
                "Funktion aus einer anderen Datei, die der Code aufruft, mit ihren Parametern und dem, was sie liefert. "
                "Schließe mit: Alles andere bleibt, wie es ist.>\n\n"
                f"{ZAUN}powershell\n<der ganze Code der Stufe: vollständige Funktionen, ohne Auslassung>\n{ZAUN}\n\n"
                "Regeln:\n"
                "- Genau ein Codeblock, kein Test. PowerShell 7 ohne Module aus dem Netz.\n"
                "- Jede neue Datei beginnt mit Set-StrictMode -Version Latest und in der Zeile darunter "
                "$ErrorActionPreference = 'Stop', das Programm ebenso, gleich nach param(…).\n"
                "- Laden mit . \"$PSScriptRoot/<datei>.ps1\"; aus src/oberflaeche/ in die Logik "
                ". \"$PSScriptRoot/../logik/<datei>.ps1\", aus dem Programm . \"$PSScriptRoot/logik/<datei>.ps1\".\n"
                "- Eine Datei in logik/, daten/ oder oberflaeche/ trägt nur function und Konstanten ($NAME = …); beim "
                "Laden tut sie nichts. Keine class und kein enum: Ein Eintrag ist [pscustomobject]@{ Name = $Name; "
                "Menge = $Menge }, erlaubte Werte nennt [ValidateSet('a', 'b')].\n"
                "- Das Programm src/<name>.ps1 steht immer ganz da, auch bei aendern: param(…) mit seinen Argumenten, "
                "die zwei Zeilen von oben, die Zeilen, die laden, und was es tut im Wächter, genau so: "
                f"{pwshteile.WAECHTER} … }}. Wo die Daten liegen, ist ein Parameter mit einer Vorgabe: So übt kein Test "
                "an den Daten des Menschen.\n"
                "- Bei aendern einer Datei in einem Ordner nur ganze Teile: function, $NAME = … oder eine Zeile, die "
                "lädt. Jeder ersetzt den gleichnamigen der Datei an seiner Stelle; ein neuer kommt dazu, eine "
                "Konstante vor die erste Funktion, eine Funktion hinter die letzte. Was du änderst, steht ganz da.\n"
                "- Eine Funktion heißt Verb-Nomen wie in der Schnittstelle und nimmt param(…) mit einem Typ vor jedem "
                "Namen; was sie braucht, ist [Parameter(Mandatory)], eine Liste, die leer sein darf, "
                "[AllowEmptyCollection()][object[]]$Liste. Ein Aufruf nennt die Parameter und trägt weder Klammern noch "
                "Kommas: Add-Eintrag -Liste $liste -Name 'Milch'; mitten in einem Ausdruck steht er in Klammern: "
                "(Get-Summe -Liste $liste) + 1.\n"
                "- Alles, was eine Zeile liefert und niemand auffängt, landet in der Rückgabe: $null = $liste.Add($x). "
                "Eine Liste mit einem Eintrag kommt als einzelner Wert zurück, eine leere als nichts; darum steht beim "
                "Aufruf @(…): $liste = @(Read-Liste -Pfad $Pfad). Eine Funktion ändert die Liste, die sie bekommt, nie: "
                "Sie liefert eine neue, @($Liste) + $eintrag.\n"
                "- Write-Host und Read-Host stehen nur in src/oberflaeche/ und im Programm; logik/ und daten/ liefern "
                "Werte.\n"
                "- Was der Mensch eintippt, ist Text. Prüf ihn, bevor du rechnest: $zahl = 0; if (-not "
                "[int]::TryParse($text, [ref]$zahl)) { … }; ein Betrag mit Komma mit [decimal]::TryParse($text, "
                "[System.Globalization.NumberStyles]::AllowDecimalPoint, [cultureinfo]::GetCultureInfo('de-DE'), "
                "[ref]$betrag); ein Datum mit [datetime]::TryParseExact($text, 'dd.MM.yyyy', "
                "[cultureinfo]::InvariantCulture, 'None', [ref]$datum). Ein Parameter [int] macht aus \"2,5\" ohne "
                "Fehler 25 und aus \"\" 0.\n"
                "- Dateien sind JSON in UTF-8: ConvertTo-Json -InputObject @($Liste) -Depth 10 | Set-Content "
                "-LiteralPath $Pfad -Encoding utf8NoBOM; beim Lesen zuerst if (-not (Test-Path -LiteralPath $Pfad)) { "
                "return @() }, dann Get-Content -LiteralPath $Pfad -Raw | ConvertFrom-Json. Ist die Datei nicht lesbar, "
                "wirft das Lesen einen Fehler, der sie nennt; es liefert nie eine leere Liste dafür, sonst überschriebe "
                "das nächste Speichern die Daten.\n"
                "- Fehler laut: throw [System.ArgumentException]::new(\"keine Menge: $text\") bei einer falschen Eingabe, "
                "[System.InvalidOperationException] bei einer verletzten Regel, mit dem falschen Wert darin. "
                "src/oberflaeche/ fängt genau diese Art, zeigt $_.Exception.Message und fragt noch einmal: catch "
                "[System.ArgumentException] { Write-Host $_.Exception.Message -ForegroundColor Red } um die eine Frage; und "
                "in der Schleife des Menüs steht um das ganze switch noch ein try mit catch [System.ArgumentException], "
                "[System.InvalidOperationException], denn auch was die Logik erst danach ablehnt, beendet das Programm nie. "
                "Nie ein leeres catch, nie SilentlyContinue; exit steht nur im Programm.\n"
                "- In \"…\" steht ein Wert als $name oder $($eintrag.Name). PowerShell nimmt „ und “ als Ende des Texts: "
                "Davor steht ein `, \"`„$name`“ ist gelöscht\"; in '…' brauchen sie das nicht.\n"
                "- $null steht links ($null -eq $wert). Verglichen wird mit -eq, -gt und -lt, groß und klein sind dabei "
                "gleich; unterscheiden tut -ceq. Ein Wort in einem Text findet $text.Contains($wort), nicht -match.\n"
                "- Was ein Test festlegen muss (das heutige Datum, Zufall), ist ein Parameter mit einer Vorgabe: "
                "[datetime]$Heute = (Get-Date).Date. Ohne .Date trägt heute die Uhrzeit, und ein Tag von heute liegt "
                "schon zurück.\n"
                "- Read-Host 'Name' zeigt „Name:“: Den Doppelpunkt setzt PowerShell. Verlangt der Auftrag die Frage "
                "„Name:“, steht sie im Code ohne ihn.\n"
                "- Namen, Parameter, Rückgaben, Texte und Meldungen aus der Schnittstelle Zeichen für Zeichen. Namen im "
                "Code ohne Umlaute und ß, Texte für den Menschen mit ihnen.\n"
                "- Jeder Befehl steht mit seinem ganzen Namen da (Where-Object, nicht ?), nie Invoke-Expression. Ein "
                "Kommentar # über einer Funktion sagt, was sie tut, nicht mehr.\n"
                "- Zeilen höchstens 120 Zeichen.\n")
FOKUS_PWSH = FOKUS.replace("eines Python-Projekts", "eines PowerShell-Projekts").replace(
    "der Dateiname <modul>.py steht", "die Datei <modul>.ps1 steht").replace(
    "kein Apostroph", "das Programm heißt darin <modul>.programm; kein Apostroph")
BRUECKE_PWSH = ("\nDer Test ruft den Code über eine Brücke: rufe(\"<datei>\", \"<funktion>\", <argumente>) liefert, was die "
                "Funktion liefert (ein Objekt als dict), liste(…) dasselbe immer als Liste, bediene(…, eingabe=[…]) dazu "
                "alles, was im Fenster stünde, starte(\"src/<programm>.ps1\", …) startet das Programm; die Fragen von "
                "Read-Host stehen nur bei bediene in der Ausgabe. Ein Fehler des Codes heißt PwshFehler: <Art>: "
                "<Meldung>. Steht in der Ausgabe „Der Code fragt noch einmal“, hat das Menü mehr gefragt, als der Test "
                "Antworten hat: Vergleich die Folge der Fragen mit dem Auftrag. Steht dort „FunktionFehlt“, nennt der "
                "Test eine Funktion oder Datei anders als die Vorlage; richtig ist der Name aus der Schnittstelle.\n")
RUNDE_PWSH = RUNDE.replace("eines Python-Projekts", "eines PowerShell-Projekts").replace(
    "Codeblock python;", "Codeblock powershell;") + BRUECKE_PWSH
RUNDE_FRUEHER_PWSH = RUNDE_FRUEHER.replace("eines Python-Projekts", "eines PowerShell-Projekts").replace(
    "Codeblock python;", "Codeblock powershell;") + BRUECKE_PWSH


def vorgaben(sprache=PY, wurzel=None):
    """Die Vorgaben an das Modell für die Sprache: schnitt, vorlage, fokus und runde (Welle S8b1), dazu
    runde_frueher (Welle S10b). Mit wurzel steht in jeder das Präfix des Projekts statt wissen.BEISPIEL_PRAEFIX
    (Welle S11c, BL-405)."""
    if sprache.name == "python":
        werte = {"schnitt": SCHNITT, "vorlage": VORLAGE, "fokus": FOKUS, "runde": RUNDE,
                 "runde_frueher": RUNDE_FRUEHER}
    elif sprache.name == "js":  # Welle S75b (Kit-BL-395)
        werte = {"schnitt": SCHNITT_JS, "vorlage": VORLAGE_JS, "fokus": FOKUS_JS, "runde": RUNDE_JS,
                 "runde_frueher": RUNDE_FRUEHER_JS}
    elif sprache.name == "php":  # Welle S84a (Kit-BL-582)
        werte = {"schnitt": SCHNITT_PHP, "vorlage": VORLAGE_PHP, "fokus": FOKUS_PHP, "runde": RUNDE_PHP,
                 "runde_frueher": RUNDE_FRUEHER_PHP}
    elif sprache.name == "flutter":  # Welle S92 (Kit-BL-396)
        werte = {"schnitt": SCHNITT_FLUTTER, "vorlage": VORLAGE_FLUTTER, "fokus": FOKUS_FLUTTER,
                 "runde": RUNDE_FLUTTER, "runde_frueher": RUNDE_FRUEHER_FLUTTER}
    elif sprache.name == "pwsh":  # Welle S111 (Kit-BL-387)
        werte = {"schnitt": SCHNITT_PWSH, "vorlage": VORLAGE_PWSH, "fokus": FOKUS_PWSH, "runde": RUNDE_PWSH,
                 "runde_frueher": RUNDE_FRUEHER_PWSH}
    else:
        werte = {"schnitt": SCHNITT_BASH, "vorlage": VORLAGE_BASH, "fokus": FOKUS_BASH, "runde": RUNDE_BASH,
                 "runde_frueher": RUNDE_FRUEHER_BASH}
    if wurzel is None:
        return werte
    praefix = wissen.praefix(wurzel)
    return {was: wissen.mit_praefix(text, praefix) for was, text in werte.items()}


# Welle S93 (Kit-BL-661): In der Generalprobe stürzte die App beim Anlegen der zweiten Liste ab. Das Urteil hieß Test,
# und in zwei Runden, zusammen 22 Minuten, fand der Testschreiber keinen, der daran vorbeikommt; dann hielt plan an.
NIE_DER_TEST = ("Die App stürzt ab, während der Test sie bedient. Kein Handgriff eines Menschen darf das: Der Fehler "
                "steht im Code, und der Test bleibt, wie er ist. Das Urteil ist Vorlage, mit dem ganzen neuen Text der "
                "Stufe.")

SCHON_VERSUCHT = ("\n=== SCHON VERSUCHT ===\nIn der Runde davor hieß das Urteil Test: {grund}\nDer Testschreiber fand "
                  "danach keinen Test, der gegen die Vorlage grün ist, zuletzt: {rot}\nPrüf darum, ob an dieser Stelle "
                  "die Vorlage dem Auftrag widerspricht.\n")


def runde_lesen(text, neu=True, sprache=PY):
    """Die Antwort einer Runde der Selbstprüfung (K32): (urteil, grund, vorlage). Die erste Zeile mit Inhalt ist
    Urteil: Vorlage oder Urteil: Test (auch fett), die nächste Grund: mit Text; bei Vorlage ist vorlage der Rest
    danach nach vorlage_lesen(rest, neu), bei Test None. NichtInForm mit allen Fehlern."""
    zeilen = text.replace("\r\n", "\n").strip().split("\n")
    voll = [k for k, z in enumerate(zeilen) if z.strip()] + [len(zeilen), len(zeilen)]
    kopf = re.fullmatch(r"\**Urteil\**:?\**\s*\**(Vorlage|Test)\**\.?", "".join(zeilen[voll[0]:voll[0] + 1]).strip())
    grund = re.fullmatch(r"\**Grund\**:?\**\s*(\S.*)", "".join(zeilen[voll[1]:voll[1] + 1]).strip())
    fehler, vorlage = [], None
    if not kopf:
        fehler.append("die erste Zeile ist nicht Urteil: Vorlage oder Urteil: Test")
    if not grund:
        fehler.append("die zweite Zeile ist nicht Grund: mit einem Satz")
    if kopf and kopf.group(1) == "Vorlage":
        try:
            vorlage = vorlage_lesen("\n".join(zeilen[voll[1] + 1:]), neu, *_s(sprache))
        except NichtInForm as e:
            fehler.append(str(e))
    if fehler:
        raise NichtInForm("; ".join(fehler))
    return kopf.group(1), grund.group(1).strip(), vorlage


def _passt(text, was):
    """text, wenn er ins Fenster von MODELL passt; sonst PlanFalsch mit der geschätzten und der erlaubten Zahl."""
    if not bauauftrag.passt(text, MODELL):
        raise PlanFalsch(f"Anfrage {was} zu groß: {bauauftrag.schaetze(text)} Token geschätzt, höchstens "
                         f"{bauauftrag.GRENZE[MODELL]}")
    return text


def _stufen_text(schnitt, texte):
    """Die geschriebenen Stufen, je Überschrift und Text; keine heißt keine."""
    return "".join(f"## Stufe {s['nr']} {STRICH} {s['titel']}\n\n{t}\n\n" for s, t in zip(schnitt, texte)) or "keine\n"


# Welle S121 (Kit-BL-776): Im Feld nannte der Auftrag eine neue Datei direkt in src/, die Vorgabe verlangt ihren Ordner.
# Das Modell folgte dem Auftrag, die Prüfung wies es ab, und der zweite Versuch kostete 69 Sekunden.
IN_IHREN_ORDNER = ("=== ORDNER ===\nDer Auftrag nennt {dateien}. Das gibt es noch nicht, und die Ordner gehen vor: "
                   "{wohin}. Tut eine Datei mehreres davon, teil sie auf.\n")


def _in_ihren_ordner(text, wurzel, sprache):
    """IN_IHREN_ORDNER mit den neuen Dateien, die der Auftrag außerhalb ihres Ordners nennt, nach derselben Regel, nach
    der schnitt_lesen sie sonst abwiese; leer ohne solche und in einer Sprache ohne feste Ordner."""
    regel = {"js": _js_datei_fehler, "php": _php_datei_fehler, "flutter": _flutter_datei_fehler,
             "pwsh": _pwsh_datei_fehler}.get(sprache.name)
    if regel is None:
        return ""
    pr, st = re.escape(kitpfade.produktivcode()), _stamm(sprache)
    en = "(?:" + "|".join(re.escape(e) for e in _endungen(sprache)) + ")"
    dateien, wohin = [], []
    for d in dict.fromkeys(re.findall(rf"(?<![\w./-]){pr}/[\w./-]*\w{en}(?!\w)", text)):
        if (Path(wurzel) / d).exists():
            continue
        for satz in regel(d, True, "", wurzel, set(), pr, st, en, _endungen(sprache)):
            m = re.fullmatch(r": neu: \S+, (.+?gehör.+|.+? liegt direkt .+) \(Kit-BL-\d+\)", satz)
            if m:
                dateien.append(d)
                wohin += [] if m.group(1) in wohin else [m.group(1)]
    return IN_IHREN_ORDNER.format(dateien=", ".join(dateien), wohin="; ".join(wohin)) if dateien else ""


def anfrage_schnitt(a, wurzel):
    """Die Anfrage nach dem Schnitt: SCHNITT, der Auftrag, wohin seine neuen Dateien gehören (_in_ihren_ordner), die
    Übersicht über src/ (mit dem Auftragstext für die gestaffelte Ansicht) und die Dateien aus dem Auftrag ganz.
    Lässt der Auftrag etwas wegfallen, sagt die Vorgabe auch, wie (wegfall.REGEL; Welle S134, Kit-BL-813). PlanFalsch,
    wenn sie nicht ins Fenster von MODELL passt."""
    sprache = a.get("sprache", PY)
    vorgabe = _mit_ordnern(vorgaben(sprache)["schnitt"])
    if wegfall.gefragt(a["text"]):
        vorgabe = vorgabe.replace("- Höchstens ", f"{wegfall.REGEL}- Höchstens ", 1)
    return _passt(f"{vorgabe}\n=== AUFTRAG ===\n{a['text']}\n"
                  f"{_in_ihren_ordner(a['text'], wurzel, sprache)}"
                  f"=== ÜBERSICHT ÜBER {kitpfade.produktivcode()}/ ===\n"
                  f"{uebersicht(wurzel, a['text'], *_s(sprache))}\n=== DATEIEN ===\n"
                  f"{stuecke(wurzel, a['dateien'])}", "Schnitt")


def _wissen(a, s):
    """Die Karten zur Stufe s (Welle S9a, Kit-BL-397): wissen.auswahl über den Auftrag und den Schnitt dieser Stufe, je
    (Karte, Text); ohne Karten der Sprache keine. Bekommt die Stufe eine aus dem Browser (_browser; Welle S131), nimmt die
    den letzten Platz. Fehlen der Stufe Titel, funktionen oder inhalt (so rufen ältere Tests plan_text), gelten sie als
    leer. PlanFalsch, wenn ein Index nicht passt."""
    s = {"titel": "", "funktionen": [], "inhalt": "", **s}
    try:
        karten = wissen.auswahl(a.get("sprache", PY).name, a.get("text", ""), schnitt_text([s]), titel=s["titel"],
                                datei=s["datei"])
    except wissen.WissenFalsch as e:
        raise PlanFalsch(f"wissen: {e}") from None
    return karten[:wissen.HOECHSTENS - len(_browser(a, s))]


def _deutsch(a, s):
    """Die Karte für die deutschen Texte der Stufe s, höchstens eine, als [(Karte, Text)] (Welle S130, Kit-BL-468):
    wissen.fuer_texte über den Auftrag und den Schnitt dieser Stufe; keine für einen Stil, denn darin liest niemand
    etwas. PlanFalsch, wenn der Index nicht passt."""
    s = {"titel": "", "funktionen": [], "inhalt": "", **s}
    if all(d.endswith(".css") for d in _datei_liste(s)):
        return []
    try:
        return wissen.fuer_texte(a.get("text", ""), schnitt_text([s]), s["titel"])
    except wissen.WissenFalsch as e:
        raise PlanFalsch(f"wissen: {e}") from None


def _browser(a, s):
    """Was der Browser für die Stufe s schon mitbringt, höchstens eine Karte, als [(Karte, Text)] (Welle S131,
    Kit-BL-802): wissen.fuer_browser über den Auftrag und den Schnitt dieser Stufe. PlanFalsch, wenn der Index nicht
    passt."""
    s = {"titel": "", "funktionen": [], "inhalt": "", **s}
    try:
        return wissen.fuer_browser(a.get("sprache", PY).name, a.get("text", ""), schnitt_text([s]), s["titel"], s["datei"])
    except wissen.WissenFalsch as e:
        raise PlanFalsch(f"wissen: {e}") from None


# Welle S93 (Kit-BL-662): In beiden Proben der dritten Kaskade in Flutter fiel die Stufe, die lade und speichere auf
# mehrere Listen umstellt, im ersten Versuch durch: Die Seite ruft beide, ihre Stufe kommt erst zwei später, und in der
# Anfrage stand davon nichts. Der zweite Versuch dachte dann über drei Minuten nach.
NUTZER = ("\n=== WER DAS SCHON NUTZT ===\nDiese Zeilen ändert erst eine spätere Stufe oder keine. Nach dieser Stufe "
          "laufen sie so weiter, wie sie sind:\n{stellen}\nEin neuer Parameter {parameter}. Nimmt oder liefert eine "
          "Funktion jetzt etwas anderes, bleibt die alte unverändert stehen, und die neue kommt unter einem eigenen "
          "Namen dazu, neben lade etwa ladeListen; die spätere Stufe nimmt dann die neue.\n")
NUTZER_ZEILEN = 12


def _nutzer(wurzel, schnitt, texte, s):
    """NUTZER mit den Zeilen anderer Dateien der App in Flutter, die etwas nutzen, was die Stufe s ändert, auf dem Stand
    nach den Stufen davor (stand_vor), höchstens NUTZER_ZEILEN; leer bei einer neuen Datei und ohne solche Zeilen. Ein
    Name nur als Typ zählt nicht (TodoListe? _liste): Er übersteht die Änderung."""
    if s["neu"]:
        return ""
    stand = {p.relative_to(wurzel).as_posix(): p.read_text(encoding="utf-8", errors="replace")
             for p in sorted((Path(wurzel) / kitpfade.produktivcode()).rglob("*.dart"))}
    stand.update(stand_vor(wurzel, schnitt, texte, s["nr"]))
    namen = [n for n in dartteile.code_namen(stand.get(s["datei"], "")) if n in s["funktionen"]]
    if not namen:
        return ""
    nutzt = re.compile(rf"\b(?:{'|'.join(map(re.escape, namen))})\b(?!\s*[?>]|\s+\w)")
    stellen = []
    for datei, text in stand.items():
        if datei != s["datei"]:
            zeilen = text.split("\n")
            stellen += [(datei, nr, zeilen[nr - 1].strip())
                        for nr, z in enumerate(dartteile.maske(text).split("\n"), 1) if nutzt.search(z)]
    return _nutzer_satz(schnitt, s, stellen, "hat darum eine Vorgabe oder darf null sein")


def _nutzer_satz(schnitt, s, stellen, parameter):
    """NUTZER mit den stellen (Datei, Zeile, Text), je mit der Stufe, die sie später ändert; leer ohne stellen."""
    spaeter = {t["datei"]: f"Stufe {t['nr']}" for t in reversed(schnitt[s["nr"]:]) if not t["neu"]}
    zeilen = [f"{d} ({spaeter.get(d, 'keine Stufe danach')}), Zeile {nr}: {z}" for d, nr, z in stellen[:NUTZER_ZEILEN]]
    return NUTZER.format(stellen="\n".join(zeilen), parameter=parameter) if zeilen else ""


def _nutzer_im_code(wurzel, a, schnitt, texte, s):
    """Dasselbe in Python, JavaScript und PHP (Welle S106, Kit-BL-732): die Zeilen anderer Dateien, die eine Funktion
    aus der Zeile funktion der Stufe s schon rufen (aufrufe.stellen)."""
    sprache = a.get("sprache", PY)
    if s["neu"] or s.get("start") or sprache.name not in aufrufe.SPRACHEN or not s["datei"].endswith(sprache.endung):
        return ""
    stellen = aufrufe.stellen(wurzel, sprache, s["datei"], s["funktionen"], stand_vor(wurzel, schnitt, texte, s["nr"]))
    return _nutzer_satz(schnitt, s, stellen, "steht darum hinter den alten und hat eine Vorgabe (Kit-BL-732)")


# Welle S106 (Kit-BL-725): Die Vorgabe sagt „nur ganze Teile“; für den Start der Seite gilt das nicht
START_SATZ = ("{datei} startet die Seite: Es trägt Anweisungen oberster Ebene, etwa knopf.addEventListener(…). Eine "
              "Anweisung hat keinen Namen, den dein Code ersetzen könnte, darum gilt „nur ganze Teile“ hier nicht. "
              "Dein Code ist die ganze neue Datei, mit jedem import, jeder Deklaration und jeder Anweisung, auch "
              "denen, die bleiben, wie sie sind (Kit-BL-725).\n")


def _diese_stufe(s):
    """Die Stufe als Text ihrer Anfrage: schnitt_text, bei einem Modul, das die Seite startet, mit START_SATZ."""
    return schnitt_text([s]) + (START_SATZ.format(datei=s["datei"]) if s.get("start") else "")


def anfrage_vorlage(a, wurzel, schnitt, texte, s):
    """Die Anfrage nach dem Text der Stufe s: VORLAGE, die Karten zur Stufe (_wissen, wissen.abschnitt; Welle S9a), was der
    Browser dafür mitbringt (_browser; Welle S131), die Karte für ihre deutschen Texte (_deutsch; Welle S130), der
    Auftrag, der Schnitt, diese Stufe, in Flutter wer das schon nutzt (_nutzer; Welle S93), die Texte der früheren
    Stufen und die Dateien aus dem Auftrag ganz, dazu die Datei der Stufe, wenn es sie unter wurzel gibt. Vorgabe und
    Karten nennen die Ordner des Projekts (_mit_ordnern). Passt sie mit den Karten nicht ins Fenster von MODELL, fällt
    erst die deutsche weg, dann die aus dem Browser, dann die letzte, dann die nächste, und stderr nennt es. PlanFalsch,
    wenn sie auch ohne Karten nicht passt. Was
    die Beispiele der Karten einbinden und weder das Projekt noch eine Stufe bis s hat, nennt ein Satz (wissen.fremde;
    Welle S92a, Kit-BL-652)."""
    dateien = list(a["dateien"])
    if not s["neu"] and s["datei"] not in dateien and (Path(wurzel) / s["datei"]).is_file():
        dateien.append(s["datei"])
    sprache = a.get("sprache", PY)
    vorgabe, praefix = _mit_ordnern(vorgaben(sprache, wurzel)["vorlage"]), wissen.praefix(wurzel)
    nutzer = (_nutzer(wurzel, schnitt, texte, s) if sprache.name == "flutter"
              else _nutzer_im_code(wurzel, a, schnitt, texte, s))
    rest = (f"\n=== AUFTRAG ===\n{a['text']}\n=== SCHNITT ===\n{schnitt_text(schnitt)}"
            f"\n=== DIESE STUFE ===\n{_diese_stufe(s)}{nutzer}"
            f"\n=== FRÜHERE STUFEN ===\n{_stufen_text(schnitt, texte)}"
            f"\n=== DATEIEN ===\n{stuecke(wurzel, dateien, stand_vor(wurzel, schnitt, texte, s['nr']))}")
    gruppen = [_wissen(a, s), _browser(a, s), _deutsch(a, s)]
    gewaehlt = sum(map(len, gruppen))
    produkt = Path(wurzel) / kitpfade.produktivcode()
    da = [d for t in schnitt if t["nr"] <= s["nr"] for d in _datei_liste(t)]
    da += [p.name for p in produkt.rglob("*") if p.is_file()]

    def text():
        karten, browser, deutsch = gruppen
        return (vorgabe + _mit_ordnern(wissen.abschnitt(karten, sprache.name, praefix, wissen.fremde(karten, da))
                                       + wissen.abschnitt_browser(browser, wissen.fremde(browser, da)))
                + wissen.abschnitt_texte(deutsch) + rest)
    while any(gruppen) and not bauauftrag.passt(text(), MODELL):
        letzte = max(i for i, g in enumerate(gruppen) if g)
        gruppen[letzte] = gruppen[letzte][:-1]
    traegt = sum(map(len, gruppen))
    if traegt < gewaehlt:
        print(f"werkbank: plan: Stufe {s['nr']}: das Fenster trägt {traegt} von {gewaehlt} Karten des Wissens",
              file=sys.stderr)
    return _passt(text(), f"Stufe {s['nr']}")


# Welle S87 (Kit-BL-610): In der Probe der Kaskade 2 im ersten Projekt in PHP schrieb das Modell als Modul einer Naht
# den Ordner, den Ordner mit der Datei und den Namen einer Funktion; der Fokus kam erst im zweiten oder gar nicht in
# Form, und jeder Versuch dachte 10000 Token und länger.
MODULE = "<modul> in naht: ist der Name einer Datei aus dem Schnitt, ohne Ordner und ohne Endung: "


def anfrage_fokus(a, schnitt, texte):
    """Die Anfrage nach dem Fokus: FOKUS, der Auftrag, der Schnitt, seit Welle S87 die Module (MODULE: die Namen der
    Dateien des Schnitts ohne Ordner und Endung, Kit-BL-610) und die Texte aller Stufen. PlanFalsch, wenn sie nicht ins
    Fenster von MODELL passt."""
    alle, endungen = [d for s in schnitt for d in _datei_liste(s)], tuple(s.endung for s in wege.SPRACHEN.values())
    # Welle S98 (Kit-BL-698): eine Seite in HTML und ein Stil haben keine Funktion, die eine Naht nennen könnte
    module = ", ".join(dict.fromkeys(Path(d).stem for d in [d for d in alle if d.endswith(endungen)] or alle))
    return _passt(f"{_mit_ordnern(vorgaben(a.get('sprache', PY))['fokus'])}\n=== AUFTRAG ===\n{a['text']}\n"
                  f"=== SCHNITT ===\n{schnitt_text(schnitt)}"
                  f"\n=== MODULE ===\n{MODULE}{module}\n"
                  f"\n=== STUFEN ===\n{_stufen_text(schnitt, texte)}", "Fokus")


def _zum_absturz(a, wurzel, ausgabe):
    """Was eine Runde zu einem Absturz der App wissen muss (Welle S93, Kit-BL-661): NIE_DER_TEST und die erste Karte,
    die seine Meldung zitiert (wissen.zum_fehler); ohne Absturz leer."""
    absturz, _, meldung = selbstpruefung.abstuerze(ausgabe)
    if not absturz:
        return ""
    sprache = a.get("sprache", PY).name
    try:
        karten = wissen.zum_fehler(sprache, meldung)[:1]
    except wissen.WissenFalsch:
        karten = []
    return f"\n=== DAS URTEIL ===\n{NIE_DER_TEST}\n{wissen.abschnitt(karten, sprache, wissen.praefix(wurzel))}\n"


def anfrage_runde(a, wurzel, schnitt, texte, s, test, ausgabe):
    """Die Anfrage einer Runde der Selbstprüfung für die Stufe s (K32): RUNDE, der Auftrag, der Schnitt, diese Stufe,
    die Texte der früheren Stufen, ihr Text, ihr Test, die rote Ausgabe und die Dateien wie bei anfrage_vorlage.
    PlanFalsch, wenn sie nicht ins Fenster von MODELL passt."""
    i, dateien = s["nr"] - 1, list(a["dateien"])
    if not s["neu"] and s["datei"] not in dateien and (Path(wurzel) / s["datei"]).is_file():
        dateien.append(s["datei"])
    return _passt(f"{_mit_ordnern(vorgaben(a.get('sprache', PY))['runde'])}\n=== AUFTRAG ===\n{a['text']}\n"
                  f"=== SCHNITT ===\n{schnitt_text(schnitt)}"
                  f"\n=== DIESE STUFE ===\n{_diese_stufe(s)}\n=== FRÜHERE STUFEN ===\n"
                  f"{_stufen_text(schnitt[:i], texte[:i])}\n=== TEXT DIESER STUFE ===\n{texte[i]}\n"
                  f"\n=== TEST ===\n{bauauftrag.umzaeunen(test, 'python')}\n=== ROT ===\n"
                  f"{bauauftrag.umzaeunen(ausgabe, 'text')}\n{_zum_absturz(a, wurzel, ausgabe)}=== DATEIEN ===\n"
                  f"{stuecke(wurzel, dateien, stand_vor(wurzel, schnitt, texte, s['nr']))}", f"Runde Stufe {s['nr']}")


def anfrage_runde_frueher(a, wurzel, schnitt, texte, s, k, test, ausgabe):
    """Die Anfrage einer Runde, wenn der Test der früheren Stufe k gegen die Vorlagen bis zur Stufe s rot ist (Welle
    S10b, BL-399): RUNDE_FRUEHER, der Auftrag, der Schnitt, diese Stufe, die Texte der früheren Stufen, ihr Text, der
    frühere Test, die rote Ausgabe und die Dateien wie bei anfrage_runde. PlanFalsch, wenn sie nicht ins Fenster von
    MODELL passt."""
    i, dateien = s["nr"] - 1, list(a["dateien"])
    if not s["neu"] and s["datei"] not in dateien and (Path(wurzel) / s["datei"]).is_file():
        dateien.append(s["datei"])
    return _passt(f"{_mit_ordnern(vorgaben(a.get('sprache', PY))['runde_frueher'])}\n=== AUFTRAG ===\n{a['text']}\n"
                  f"=== SCHNITT ===\n{schnitt_text(schnitt)}"
                  f"\n=== DIESE STUFE ===\n{_diese_stufe(s)}\n=== FRÜHERE STUFEN ===\n"
                  f"{_stufen_text(schnitt[:i], texte[:i])}\n=== TEXT DIESER STUFE ===\n{texte[i]}\n"
                  f"\n=== DER TEST VON STUFE {k} ===\n{bauauftrag.umzaeunen(test, 'python')}\n=== ROT ===\n"
                  f"{bauauftrag.umzaeunen(ausgabe, 'text')}\n{_zum_absturz(a, wurzel, ausgabe)}=== DATEIEN ===\n"
                  f"{stuecke(wurzel, dateien, stand_vor(wurzel, schnitt, texte, s['nr']))}", f"Runde Stufe {s['nr']}")


def abnahme_pfad(n, nr):
    """Der Abnahmetest der Stufe nr in Kaskade n: <Test-Ordner>/test_k<n>_stufe<nr>.py (TEAM_TEST_ORDNER)."""
    return f"{kitpfade.testordner()}/test_k{n}_stufe{nr}.py"


def freie_nummer(wurzel):
    """Die Nummer der nächsten Kaskade: eins mehr als die höchste im Plan-Ordner und unter den Abnahmetests (Welle S135,
    Kit-BL-836). Kommt ein Projekt ohne seine alten Pläne, sind ihre Tests trotzdem da: In der Probe plante das Kit neun
    Minuten lang eine Kaskade 1, und der Bau lehnte ab, denn test_k1_stufe1.py gab es schon."""
    nummern = [0]
    for ordner, muster in ((kitpfade.planordner(), r"team-kaskade-(\d+)-"),
                           (kitpfade.testordner(), r"test_k(\d+)_stufe\d+\.py$")):
        nummern += [int(m.group(1)) for p in (Path(wurzel) / ordner).glob("*") if (m := re.match(muster, p.name))]
    return max(nummern) + 1


# Welle S29 (Kit-BL-453): In `Feld K` scheiterte der Bau einer Stufe dreimal an einem Test aus Kaskade 1, der den
# alten Wortlaut prüfte; die Selbstprüfung von plan fuhr nur die Abnahmetests, bau dazu die Tests der geänderten
# Dateien. Jetzt fährt plan sie auch. Nennt der Auftrag die Testdatei, passt der Testschreiber ihre roten Fälle an,
# nach der Regel, mit der Axel einen Bestandstest neu schreibt (axel.BESTANDSTEST): Der Fall gilt vor und nach. Seit
# Welle S128 (Kit-BL-796) sagt er nur, was danach gilt: bau legt ihn mit der Stufe hin und committet beide zusammen. Im
# Feld fiel ein Link ganz weg, und kein Fall gilt mit ihm und ohne ihn; das Modell dachte je Versuch bis zu zwei Minuten
BESTAND = ("Du passt einen bestehenden Test eines Projekts an eine Stufe an, die ein Verhalten mit Absicht ändert; "
           "der Auftrag unten sagt es. Unten stehen der Auftrag, die Stufe mit ihrer Vorlage (dem neuen Code), der "
           "alte Test, die Namen der Fälle, die gegen die Vorlage rot sind, und die rote Ausgabe.\n\nRegeln:\n"
           "- Antworte nur mit dem ganzen Inhalt der Testdatei in einem Zaun ```python, ohne Text davor oder danach.\n"
           "- Ändere nur die roten Fälle; jede andere Funktion und jede andere Zeile bleibt, wie sie ist, jeder Fall "
           "behält seinen Namen. Neue import-Zeilen und neue Hilfsfunktionen sind erlaubt; ein import, den danach niemand "
           "mehr braucht, geht weg.\n"
           "- Ein geänderter Fall prüft, was nach der Stufe gilt; der alte Code muss ihn nicht mehr bestehen. Beispiel: "
           "Der alte Fall prüft `assert text == \"alt\"`, die Stufe macht daraus \"neu\"; richtig ist "
           "`assert text == \"neu\"`. Steht etwas nach dem Auftrag jetzt an einem anderen Ort, prüft der Fall es "
           "dort; fällt es ganz weg, prüft er, dass es nicht mehr da ist.\n"
           "- Jede Prüfung im Fall, die auch danach gilt, bleibt Zeichen für Zeichen.\n"
           "- Jeder Fall merkt weiter, wenn etwas kaputt ist: kein try mit except, das einen Fehler schluckt, keine "
           "Prüfung nur unter einer Bedingung (Kit-BL-655).\n"
           "- Kein skip, kein xfail.")
# Welle S128 (Kit-BL-796): Die Brücke wirft, wo das Modell None erwartete; der erste Versuch war darum rot
BESTAND_JS = ("\n- Dass ein Element nicht mehr auf der Seite steht, prüft er so: assert lauf.alle(\"#weg\") == []. "
              "lauf.finde und lauf.text machen den Test dann rot. Einen Text, der in der Datei umbrochen ist, liest er mit "
              "lauf.text(\"#abschnitt\"), wie der Mensch: jeder Umbruch ist dort ein Leerzeichen.")
# Welle S134 (Kit-BL-820): In `Feld Q` fiel ein Knopf weg, und über ein Dutzend alter Fälle handelten nur von ihm. Jeder
# hätte danach geprüft, dass er fehlt
BESTAND_FORT = ("\n- Nur so ein Fall darf entfallen: ein roter, der bloß von etwas handelt, das es nach dem ganzen Plan "
                "nirgends mehr gibt ({namen}). Lass ihn ganz weg, statt zu prüfen, dass es fehlt. Prüft er auch etwas, "
                "das bleibt, passt du ihn an. Mindestens ein Fall bleibt in der Datei; handeln alle davon, tritt an ihre "
                "Stelle genau ein neuer, der prüft, dass es nicht mehr da ist, und so heißt (Kit-BL-820).")
NUR_DER_SATZ = ("An der Prüfung ändert sich nur, was dieser Satz verlangt. Jede andere Prüfung im selben Fall bleibt "
                "Zeichen für Zeichen; ist eine davon rot, hat die Vorlage einen Fehler, und den versteckst du nicht.")


# Welle S41 (Kit-BL-480): Ein grüner Test, der eine Datei im Projektordner anlegt, die andere Tests rot macht. In
# `Feld K` hielt plan daran in Kaskade 7 sechsmal an; die Diagnose (Kit-BL-475) nannte die Täter, aber nur rote Tests
# ließen sich anpassen.
SPUR = ("Du passt einen bestehenden Test eines Projekts an, der beim Lauf eine Datei im Projektordner anlegt statt in "
        "seinem eigenen Ordner; andere Tests lesen sie danach und werden rot. Unten stehen der Auftrag, die Stufe mit "
        "ihrer Vorlage, die Zeilen des Produkts, die den Pfad der Datei nennen, der alte Test und die Dateien, die er "
        "anlegt.\n\nRegeln:\n"
        "- Antworte nur mit dem ganzen Inhalt der Testdatei in einem Zaun ```python, ohne Text davor oder danach.\n"
        "- Der Test legt jede Datei unter tmp_path an (pytest): Er gibt dem Programm den Pfad über die "
        "Umgebungsvariable oder das Argument, das die Zeilen des Produkts zeigen, mit einem Pfad unter tmp_path. Im "
        "Projektordner legt er nichts mehr an.\n"
        "- Was der Test prüft, bleibt: Jeder Fall behält seinen Namen und jede Prüfung (assert). Ein Fall darf den "
        "Parameter tmp_path oder monkeypatch dazubekommen, eine Hilfsfunktion einen Parameter für den Pfad. Neue "
        "import-Zeilen sind erlaubt.\n"
        "- Kein skip, kein xfail.")


def _rote_faelle(ausgabe):
    """Aus der Ausgabe von pytest die roten Fälle je Testdatei (Zeilen FAILED und ERROR), in ihrer Folge."""
    rot = {}
    for m in re.finditer(r"^(?:FAILED|ERROR) ([^\s:]+\.py)(?:::([\w-]+))?", ausgabe, re.M):
        faelle = rot.setdefault(m.group(1), [])
        if m.group(2) and m.group(2) not in faelle:
            faelle.append(m.group(2))
    return rot


def rote_oder_alle(faelle, alt):
    """Die roten Fälle einer Testdatei mit dem Text alt. Nennt pytest keinen, lässt sie sich gar nicht laden, etwa weil
    sie eine Funktion importiert, die es nicht mehr gibt: Dann ist jeder rot, und der Testschreiber darf jeden ändern.
    Bis Welle S134 durfte er keinen (Kit-BL-813)."""
    return faelle or list(testanpassung.faelle(ast.parse(alt)))


def bestand_tests(wurzel, a, schnitt, nr):
    """Die vorhandenen Tests der Datei, die Stufe nr ändert oder anlegt, so wie bau sie danach fährt
    (bau._tests_der_aenderung; Welle S29), dazu seit Welle S106 die Tests der Dateien, die sie über andere laden
    (aufrufe.erreicht, Kit-BL-732): bau fährt danach die ganze Suite, und dort hielt der Bau sonst an. Für Flutter kennt
    bau diese Tests selbst. Seit Welle S127 (Kit-BL-792) auch die Tests, die einen Stil oder eine Seite beim Namen
    nennen: Im Feld lasen zwei nur den Stil, der Plan sah sie nicht, und die Stufe mit den neuen Farben hielt an."""
    datei, sprache = schnitt[nr - 1]["datei"], a.get("sprache", PY)
    dazu = [] if sprache.name == "flutter" else aufrufe.erreicht(wurzel, sprache, datei)
    tests = bau._tests_der_aenderung(Path(wurzel), [datei, *dazu], sprache.name)
    # die Tests einer Seite und eines Stils nennen sie beim Namen
    seiten = [Path(d).name for d in (datei, *dazu) if d.endswith((".html", ".css"))]
    ordner = kitpfade.testordner()
    return tests + [z for p in sorted((Path(wurzel) / ordner).glob("test_*.py")) if seiten and bau._nennt(p, seiten)
                    for z in [f"{ordner}/{p.name}"] if z not in tests]


# Welle S106 (Kit-BL-732): Kein Aufruf passte zu beiden Fassungen, und der Fall sollte damals vor und nach der Stufe
# gelten. Das Modell dachte sechs Minuten nach und gab auf
NEUER_AUFRUF = ("\n\n=== DER AUFRUF ÄNDERT SICH ===\n{zeilen}Ruf sie so auf, wie es danach heißt, ohne try und ohne "
                "Weiche, und prüf dasselbe wie bisher, mit den Werten, die danach gelten (Kit-BL-732).")


def _ist_seite(datei):
    return datei.endswith(".html") or php_seite(datei)


def _neue_seiten(schnitt, texte, s):
    """Welle S128 (Kit-BL-798): die Seiten, die frühere Stufen anlegen, im Wortlaut, wenn die Stufe s eine Seite ändert:
    Was ihr fehlt, steht oft dort. In einer Probe suchte das Modell dreimal einen Satz in einer Zeile, den die neue Seite
    über drei umbrach; gezeigt hatte ihm das Kit sie nicht."""
    seiten = [(t["datei"], _CODE.findall(text)[0][2]) for t, text in zip(schnitt, texte[:s["nr"] - 1])
              if t["neu"] and _ist_seite(t["datei"])] if _ist_seite(s["datei"]) else []
    return "".join(f"=== NEU AUS EINER FRÜHEREN STUFE: {datei} ===\n{bauauftrag.umzaeunen(code, Path(datei).suffix[1:])}\n"
                   for datei, code in seiten)


def was_fort_ist(wurzel, a, schnitt, texte):
    """Welle S134 (Kit-BL-820): was heute im Code einen Namen hat und nach dem ganzen Plan nirgends mehr vorkommt
    (wegfall.verschwunden), ohne die Dateien, die danach wegfallen; je Stand der Vorlagen einmal gesucht."""
    stufen = _stufen(schnitt, texte)
    stand = repr([*stufen, *(s.mit for s in stufen)])
    if a.get("_fort", ("",))[0] != stand:
        weg = getattr(schnitt, "weg", ())
        danach = {d: t for d, t in wegfall.nach(wurzel, stufen).items() if d not in weg}
        a["_fort"] = (stand, wegfall.verschwunden(wegfall.produkt(wurzel), danach))
    return a["_fort"][1]


def ausgelassen(a, datei, alt, neu):
    """Merkt sich die Fälle, die der Testschreiber wegließ, für die Annahmen im Plan (wegfall.annahmen)."""
    fort = [f for f in testanpassung.faelle(ast.parse(alt)) if f not in testanpassung.faelle(ast.parse(neu))]
    if fort:
        a.setdefault("ausgelassen", {}).setdefault(datei, []).extend(fort)


def anfrage_bestand(a, schnitt, texte, s, datei, alt, faelle, ausgabe, neue=(), fort=()):
    """Die Anfrage an den Testschreiber für einen vorhandenen Test, den die Vorlage der Stufe s rot macht (BESTAND),
    mit dem Satz je Fall aus a["gewollt"]: Eine andere Prüfung desselben Falls bleibt (Welle S90, Kit-BL-634). neue: was
    neue_aufrufe fand; ruft der Test eine davon, sagt NEUER_AUFRUF, wie sie danach heißt (Welle S106, Kit-BL-732). Ändert
    die Stufe eine Seite, stehen die neuen Seiten früherer Stufen dabei (_neue_seiten), wenn sie in die Anfrage passen.
    fort: was_fort_ist; nennt ein roter Fall etwas davon, darf er entfallen (BESTAND_FORT; Welle S134, Kit-BL-820)."""
    saetze = "".join(f"- {f}: {a['gewollt'][_fall(datei, f)]}\n" for f in faelle
                     if _fall(datei, f) in a.get("gewollt", {}))
    warum = f"\n\n=== WARUM SICH DER FALL ÄNDERT ===\n{saetze}{NUR_DER_SATZ}" if saetze else ""
    zeilen = "".join(f"vorher: {n}({', '.join(neue[n][0])})\ndanach: {n}({', '.join(neue[n][1])})\n" for n in neue
                     if re.search(rf"\b{re.escape(n)}\b", alt))
    warum += NEUER_AUFRUF.format(zeilen=zeilen) if zeilen else ""
    regeln = BESTAND + BESTAND_JS * (a.get("sprache", PY).name == "js")
    namen = list(dict.fromkeys(n for f in faelle for n in wegfall.handelt_davon(alt, f, fort))) if fort else []
    regeln += BESTAND_FORT.format(namen=", ".join(namen[:12])) if namen else ""
    vorn = (f"{regeln}{warum}\n\n=== DER AUFTRAG ===\n{a['rumpf']}\n\n=== DIE STUFE {s['nr']} {STRICH} {s['titel']} "
            f"({s['datei']}) ===\n{texte[s['nr'] - 1]}\n\n")
    hinten = (f"=== DER ALTE TEST {datei} ===\n{bauauftrag.umzaeunen(alt, 'python')}\n=== ROTE FÄLLE ===\n"
              f"{', '.join(faelle) or '?'}\n\n=== ROT GEGEN DIE VORLAGE ===\n{bauauftrag.umzaeunen(ausgabe, 'text')}\n")
    mit_seiten = vorn + _neue_seiten(schnitt, texte, s) + hinten
    return mit_seiten if bauauftrag.passt(mit_seiten, MODELL) else vorn + hinten


def _pfad_zeilen(wurzel, datei, namen, hoechstens=6):
    """Die Zeilen der Datei des Produkts, die einen der Namen nennen (der Name ohne Ordner), höchstens hoechstens."""
    try:
        text = (Path(wurzel) / datei).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    stuecke = {Path(n).name for n in namen}
    return [z.strip() for z in text.splitlines() if any(s in z for s in stuecke)][:hoechstens]


def anfrage_spur(a, schnitt, texte, s, datei, alt, dateien, wurzel):
    """Die Anfrage an den Testschreiber für einen grünen Test, der dateien im Projektordner anlegt (SPUR; Welle S41)."""
    zeilen = "\n".join(_pfad_zeilen(wurzel, s["datei"], dateien)) or "(keine)"
    return (f"{SPUR}\n\n=== DER AUFTRAG ===\n{a['rumpf']}\n\n=== DIE STUFE {s['nr']} {STRICH} {s['titel']} "
            f"({s['datei']}) ===\n{texte[s['nr'] - 1]}\n\n=== ZEILEN DES PRODUKTS MIT DEM PFAD ({s['datei']}) ===\n"
            f"{zeilen}\n\n=== DER ALTE TEST {datei} ===\n{bauauftrag.umzaeunen(alt, 'python')}\n"
            f"=== ER LEGT IM PROJEKTORDNER AN ===\n{', '.join(dateien)}\n")


def _test_namen(baum):
    return {k.name for k in baum.body if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef))
            and k.name.startswith("test")} | {k.name for k in baum.body if isinstance(k, ast.ClassDef)}


def spur_lesen(text, wurzel, stufen, datei, alt, angepasst, dateien):
    """Die neue Fassung eines grünen Tests, der dateien im Projektordner anlegte (Welle S41, Kit-BL-480): genau ein Zaun
    python mit der ganzen Datei. NichtInForm, wenn er fehlt oder kein Python ist, ein Fall umbenannt, entfernt oder
    dazugekommen ist, weniger Prüfungen (assert) bleiben, skip oder xfail dazukommt, die Fassung vor oder nach der
    Stufe rot ist oder sie eine der Dateien noch anlegt."""
    zaeune = [code for _, sprache, code in _CODE.findall(text) if sprache.lower() in ("python", "py", "")]
    if len(zaeune) != 1:
        raise NichtInForm("genau ein Zaun ```python mit dem ganzen Inhalt der Testdatei")
    neu = zaeune[0]
    try:
        alt_baum, neu_baum = ast.parse(alt), ast.parse(neu)
    except SyntaxError as fehler:
        raise NichtInForm(f"kein gültiges Python: {fehler}") from None
    if _test_namen(alt_baum) != _test_namen(neu_baum):
        weg = sorted(_test_namen(alt_baum) - _test_namen(neu_baum))
        dazu = sorted(_test_namen(neu_baum) - _test_namen(alt_baum))
        raise NichtInForm(f"jeder Fall bleibt mit seinem Namen (weg: {', '.join(weg) or 'nichts'}; neu: "
                          f"{', '.join(dazu) or 'nichts'})")
    zaehlen = lambda baum: sum(isinstance(k, ast.Assert) for k in ast.walk(baum))  # noqa: E731
    if zaehlen(neu_baum) < zaehlen(alt_baum):
        raise NichtInForm("jede Prüfung bleibt: weniger assert als vorher")
    if len(re.findall(r"\b(?:skip|xfail)\b", neu)) > len(re.findall(r"\b(?:skip|xfail)\b", alt)):
        raise NichtInForm("kein skip, kein xfail")
    for bis, wann in ((stufen[:-1], "vor der Stufe"), (stufen, "gegen die Vorlage der Stufe")):
        gruen, ausgabe = selbstpruefung.tests_gruen(wurzel, bis, [datei], {**angepasst, datei: neu})
        if not gruen:
            raise NichtInForm(f"{wann} rot: {_rot_kern(ausgabe)}")
    noch = sorted(selbstpruefung.angelegt(wurzel, stufen, [datei], {**angepasst, datei: neu})[1] & set(dateien))
    if noch:
        raise NichtInForm(f"der Test legt im Projektordner noch an: {', '.join(noch)}; der Pfad gehört unter tmp_path")
    return neu


def _teile_des_tests(baum):
    """Die Funktionen und Klassen eines Tests nach Namen (ihr Baum als Text) und die übrigen Anweisungen."""
    benannt = {k.name: ast.dump(k) for k in baum.body
               if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    sonst = [k for k in baum.body if not isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
    return benannt, sonst


def _hilfsfunktionen(baum, alt):
    """Die neuen Funktionen eines Tests, die an seinen anderen Fällen nichts ändern: kein Fall, keine Fixture, kein
    setup, und der alte Test (alt) kennt den Namen nicht, auch nicht aus einem import."""
    return {k.name for k in baum.body if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef)) and not k.decorator_list
            and not k.name.startswith(("test", "setup", "teardown", "pytest_"))
            and not re.search(rf"\b{re.escape(k.name)}\b", alt)}


def bestand_lesen(text, wurzel, stufen, datei, alt, faelle, angepasst, fort=()):
    """Die neue Fassung eines vorhandenen Tests aus der Antwort (Welle S29): genau ein Zaun python mit der ganzen
    Datei. NichtInForm, wenn er fehlt oder kein Python ist, ein Fall umbenannt, entfernt oder dazugekommen ist, eine
    Funktion außerhalb der roten Fälle oder eine andere Anweisung als ein import anders ist, skip oder xfail
    dazukommt, oder die Fassung nach der Stufe (mit den Vorlagen bis zu ihr) rot ist. Vor ihr darf ein geänderter Fall
    seit Welle S128 rot sein, und neue Hilfsfunktionen sind erlaubt (Kit-BL-796). Seit Welle S134 darf ein roter Fall
    entfallen, der etwas aus fort nennt (was_fort_ist), mit den Helfern, die nur er rief (Kit-BL-820). Einer bleibt, oder
    an die Stelle aller tritt ein neuer, der mit dem Code von heute rot ist: In drei von drei Proben gab das Modell ihm
    einen Namen, der passt, und der Plan wies ihn ab."""
    zaeune = [code for _, sprache, code in _CODE.findall(text) if sprache.lower() in ("python", "py", "")]
    if len(zaeune) != 1:
        raise NichtInForm("genau ein Zaun ```python mit dem ganzen Inhalt der Testdatei")
    neu = zaeune[0]
    try:
        alt_baum, neu_baum = ast.parse(alt), ast.parse(neu)
    except SyntaxError as fehler:
        raise NichtInForm(f"kein gültiges Python: {fehler}") from None
    (alt_b, alt_s), (neu_b, neu_s) = _teile_des_tests(alt_baum), _teile_des_tests(neu_baum)
    weg, dazu = sorted(set(alt_b) - set(neu_b)), sorted(set(neu_b) - set(alt_b) - _hilfsfunktionen(neu_baum, alt))
    neuer = None
    entfaellt = {n for n in weg if n in faelle and wegfall.handelt_davon(alt, n, fort)} if fort else set()
    if entfaellt:
        entfaellt |= {n for n in weg if n not in _test_namen(alt_baum) and not re.search(rf"\b{re.escape(n)}\b", neu)}
        if not wegfall.hat_faelle(neu):
            raise NichtInForm("mindestens ein Fall bleibt in der Datei; handeln alle davon, prüft ein neuer, dass es "
                              "nicht mehr da ist")
        weg = [n for n in weg if n not in entfaellt]
        if len(dazu) == 1 and set(testanpassung.faelle(neu_baum)) == set(dazu):
            neuer, dazu = dazu[0], []
    if weg or dazu:
        raise NichtInForm(f"jeder Fall bleibt mit seinem Namen (weg: {', '.join(weg) or 'nichts'}; neu: "
                          f"{', '.join(dazu) or 'nichts'})")
    anders = [name for name in neu_b if name not in faelle and name in alt_b and alt_b[name] != neu_b[name]]
    if anders:
        raise NichtInForm(f"nur die roten Fälle ändern ({', '.join(faelle)}); geändert sind auch {', '.join(anders)}")
    # Ein import darf dazukommen und seit Welle S134 auch wegfallen (Kit-BL-813): Braucht ihn noch jemand, ist es gleich rot
    importe = (ast.Import, ast.ImportFrom)
    alt_d, neu_d = ([ast.dump(k) for k in teil if not isinstance(k, importe)] for teil in (alt_s, neu_s))
    if set(alt_d) != set(neu_d):
        raise NichtInForm("außer den roten Fällen bleibt jede Zeile, nur ein import darf neu sein oder wegfallen")
    if len(re.findall(r"\b(?:skip|xfail)\b", neu)) > len(re.findall(r"\b(?:skip|xfail)\b", alt)):
        raise NichtInForm("kein skip, kein xfail")
    gruen, ausgabe = selbstpruefung.tests_gruen(wurzel, stufen, [datei], {**angepasst, datei: neu}, ganz=True)
    if not gruen:
        raise NichtInForm(f"gegen die Vorlage der Stufe weiter rot: {_rot_kern(ausgabe)}")
    if neuer and selbstpruefung.tests_gruen(wurzel, [], [_fall(datei, neuer)], {**angepasst, datei: neu})[0]:
        raise NichtInForm(f"{neuer} ist schon mit dem Code von heute grün; er prüft, dass es nicht mehr da ist")
    anders = [f for f in faelle if f and f not in entfaellt and alt_b.get(f) != neu_b.get(f)]
    for bis, wann in ((stufen, "nach der Stufe"), (stufen[:-1], "vor der Stufe")):
        stumm = _stumm(wurzel, bis, datei, alt, neu, anders, angepasst)
        if stumm:
            raise NichtInForm(f"{', '.join(stumm)}: {wann} {testanpassung.STUMM}. Prüfe, was nach der Stufe gilt")
    return neu


def _stumm(wurzel, stufen, datei, alt, neu, faelle, angepasst):
    """Welle S92a (Kit-BL-655): die angepassten Fälle, die gegen die stufen nichts mehr prüfen
    (testanpassung.jede_pruefung_falsch). Ein Fall, der schon im alten Test nur lief und nichts prüfte
    (testanpassung.pruefende), zählt nicht."""
    faelle = [f for f in faelle if f in testanpassung.pruefende(alt)]
    if not faelle:
        return []
    fassung = {**angepasst, datei: testanpassung.jede_pruefung_falsch(neu)}

    def lauf(namen):
        return selbstpruefung.tests_gruen(wurzel, stufen, [_fall(datei, f) for f in namen], fassung)
    gruen, ausgabe = lauf(faelle)
    if gruen or not re.search(r"\b[1-9]\d* passed\b", ausgabe):  # die letzte Zeile steht immer da
        return faelle if gruen else []
    rot = _rote_faelle(ausgabe).get(datei, [])  # die Ausgabe ist gekürzt: was darin fehlt, zeigt erst sein eigener Lauf
    return [f for f in faelle if f not in rot and lauf([f])[0]]


def spuren_anpassen(wurzel, a, url, notizen, schnitt, texte, s, angepasst, stufen, tests, taeter, neu):
    """Welle S41 (Kit-BL-480): Der Auftrag nennt die Tests, die Dateien im Projektordner anlegen; der Testschreiber
    passt jeden an (anfrage_spur, spur_lesen, MODELL), die Fassung liegt wie ein angepasster roter Test unter
    <planstamm>/stufe-<n>/<Pfad>, s["bestand"] nennt sie, angepasst trägt sie. Danach der ganze Lauf noch einmal: grün
    (0, Satz), sonst (7, Satz); gelingt eine Fassung nicht (6, Satz)."""
    wurzel = Path(wurzel)
    for datei in taeter:
        alt = angepasst.get(datei) or (wurzel / datei).read_text(encoding="utf-8")
        with openrouter.sitzung(url, wurzel) as sitzung:
            sitzung.modell(MODELL)
            text, fehler = fragen(url, anfrage_spur(a, schnitt, texte, s, datei, alt, neu, wurzel),
                                  lambda t, d=datei, al=alt: spur_lesen(t, wurzel, stufen, d, al, angepasst, neu),
                                  notizen, f"{a['plan']}#spur-{s['nr']}")
        if text is None:
            return 6, (f"der Test {datei}, der im Projektordner {', '.join(neu)} anlegt, nach {VERSUCHE} Versuchen "
                       f"nicht angepasst: {'; '.join(fehler)} (Kit-BL-480)")
        angepasst[datei] = text
        quelle = wurzel / a["plan"][:-3] / f"stufe-{s['nr']}" / datei
        quelle.parent.mkdir(parents=True, exist_ok=True)
        quelle.write_text(text, encoding="utf-8", newline="\n")
        if datei not in s.setdefault("bestand", []):
            s["bestand"].append(datei)
    gruen, ausgabe = selbstpruefung.tests_gruen(wurzel, stufen, tests, angepasst)
    if not gruen:
        return 7, (f"Auch nach der Anpassung von {', '.join(taeter)} bleiben Tests gegen die Vorlage rot: "
                   f"{_rot_kern(ausgabe)}. Der Plan ist nicht committet: erst werkbank.py verwerfen {a['plan']} "
                   "(Kit-BL-480)")
    return 0, (f"Stufe {s['nr']} bringt angepasste Tests mit, die nicht mehr ins Projekt schreiben: "
               f"{', '.join(taeter)} (der Auftrag nennt sie; Kit-BL-480)")


def spuren_satz(allein, neu, von):
    """Welle S38 (Kit-BL-475): was selbstpruefung.spuren fand, in Sätzen für den Halt von plan."""
    satz = (f"Allein laufen {', '.join(allein)} grün: Rot werden sie erst nach anderen Tests, es liegt nicht an "
            "ihrem Verhalten.")
    if not neu:
        return satz + " Eine Datei hinterließ der Lauf nicht; die Reihenfolge der Tests macht den Unterschied."
    wer = "; ".join(f"{datei} von {', '.join(von[datei])}" if von.get(datei) else datei for datei in neu[:5])
    taeter = sorted({t for liste in von.values() for t in liste})
    zeilen = " ".join(f"Geänderte Datei: {t}" for t in taeter) or "Geänderte Datei: <Pfad>"
    return (satz + f" Der Lauf legt im Projektordner an: {wer}. Diese Tests schreiben ins Projekt statt in einen "
            "eigenen Ordner, und die Vorlage macht das sichtbar. Nennt der Auftrag die Tests, die anlegen, je in einer "
            f"Zeile ({zeilen}), passt plan sie an, damit sie unter tmp_path schreiben (Kit-BL-480); die roten Tests "
            "bleiben, wie sie sind.")


def _ohne_datenbank(wurzel, stufen, datei, faelle, ausgabe, angepasst):
    """Welche der roten Fälle der Datei scheitern, weil sie kein db= mitgeben (testdatenbank.fehlt)."""
    ohne = []
    for f in faelle:
        fehlt = testdatenbank.fehlt(ausgabe, f)
        if fehlt is None:  # sein Abschnitt steht nicht mehr in der gekürzten Ausgabe: den Fall allein fahren
            fehlt = testdatenbank.fehlt(selbstpruefung.tests_gruen(wurzel, stufen, [_fall(datei, f)], angepasst)[1], f)
        ohne += [f] if fehlt else []
    return ohne


def datenbank_mitgeben(wurzel, a, s, stufen, rot, ausgabe, angepasst):
    """Welle S89 (Kit-BL-620): die roten Fälle, die scheitern, weil sie kein db= mitgeben (_ohne_datenbank), bekommen
    eine leere Datenbank (testdatenbank.mitgeben), wenn sie damit vor der Stufe grün sind und es ihnen nach ihr nicht
    mehr an der Datenbank fehlt. Bleibt einer rot, dann aus dem wahren Grund, und den sieht danach das Modell. Die
    Fassung liegt wie ein angepasster roter Test unter <planstamm>/stufe-<n>/<Pfad>, s["bestand"] nennt sie, angepasst
    trägt sie. Liefert die Dateien, die es so angepasst hat; das Modell fragt niemand, und der Auftrag muss sie nicht
    nennen: Was der Test prüft, bleibt Zeichen für Zeichen."""
    getan = []
    for datei, faelle in rot.items():
        alt, wahl = angepasst.get(datei) or (Path(wurzel) / datei).read_text(encoding="utf-8"), None
        geht = [f for f in faelle if f and testdatenbank.mitgeben(alt, [f]) is not None]
        ohne = _ohne_datenbank(wurzel, stufen, datei, geht, ausgabe, angepasst)
        for schema in (False, True) if ohne else ():
            neu = testdatenbank.mitgeben(alt, ohne, schema)
            mit, ziele = {**angepasst, datei: neu}, [_fall(datei, f) for f in ohne]
            if not selbstpruefung.tests_gruen(wurzel, stufen[:-1], ziele, mit)[0]:
                continue
            gruen, danach = selbstpruefung.tests_gruen(wurzel, stufen, ziele, mit)
            if gruen:
                wahl = neu
                break
            if wahl is None and not _ohne_datenbank(wurzel, stufen, datei, _rote_faelle(danach).get(datei, []), danach,
                                                    mit):
                wahl = neu
        if wahl is None:
            continue
        _fassung_ablegen(wurzel, a, s, datei, wahl, angepasst)
        getan.append(datei)
    return getan


def _fassung_ablegen(wurzel, a, s, datei, text, angepasst):
    """Die Fassung text des alten Tests datei, die mit der Stufe s kommt: unter <planstamm>/stufe-<n>/<Pfad>, in
    s["bestand"] für die Zeile bestand: und in angepasst für die Läufe danach."""
    angepasst[datei] = text
    quelle = Path(wurzel) / a["plan"][:-3] / f"stufe-{s['nr']}" / datei
    quelle.parent.mkdir(parents=True, exist_ok=True)
    quelle.write_text(text, encoding="utf-8", newline="\n")
    if datei not in s.setdefault("bestand", []):
        s["bestand"].append(datei)


_AUSSEHEN = re.compile(r"(?ms)^##[ \t]+Aussehen\b[^\n]*\n(.*?)(?=^##[ \t]|\Z)")


def altes_aussehen(wurzel, a, s, stufen, tests, rot, angepasst):
    """Welle S132 (Kit-BL-809): Beschreibt der Auftrag das Aussehen neu (## Aussehen, meist vom Entwurf, den der Mensch
    gewählt hat), entfallen die roten Fälle, die nur im Text des Stils nachsehen (testanpassung.nur_stil). Was sie
    verlangen, etwa --blau: #33608c, hat der Mensch gerade abgewählt, und was jetzt gilt, prüft die Stufe mit dem Stil.
    In der Probe suchte das Modell zweimal drei Minuten lang einen Stil, der beides ist, und antwortete leer. Es
    bleiben jeder Fall, der die Seite bedient oder ansieht, und die Tests zu behobenen Fehlern (test_hm…), außer sie
    verlangen wörtlich einen Farbwert: In einem Feld hatte Frank dort zwei alte Tests abgeschrieben. Die Fassung liegt
    wie bei datenbank_mitgeben, a["abgeloest"] zählt die Fälle je Datei. Liefert, ob etwas entfiel."""
    def stil(datei):
        return testanpassung.nur_stil(angepasst.get(datei) or (Path(wurzel) / datei).read_text(encoding="utf-8"),
                                      farbwert=Path(datei).name.startswith("test_hm"))

    if not _AUSSEHEN.search(a.get("rumpf", "")) or not any(f in stil(d) for d in rot for f in rot[d]):
        return False
    ziele = [_fall(d, f) for d in tests for f in sorted(stil(d))]  # auf einmal: rot nennt nur die letzten roten Fälle
    rot = _rote_faelle(selbstpruefung.tests_gruen(wurzel, stufen, ziele, angepasst, ganz=True)[1])
    for datei, faelle in rot.items():
        alt = angepasst.get(datei) or (Path(wurzel) / datei).read_text(encoding="utf-8")
        _fassung_ablegen(wurzel, a, s, datei, testanpassung.ohne_faelle(alt, faelle), angepasst)
        zahl = a.setdefault("abgeloest", {})
        zahl[datei] = zahl.get(datei, 0) + len(faelle)
    return bool(rot)


def abgeloest_satz(abgeloest):
    """Was altes_aussehen wegließ, für Ausgabe, Plan und Fokus."""
    teile = ", ".join(f"{datei} ({zahl})" for datei, zahl in abgeloest.items())
    return ("Das Aussehen ist neu; alte Testfälle, die nur im Text des bisherigen Stils nachsahen, entfallen, und was "
            f"jetzt gilt, prüft die Stufe mit dem Stil: {teile}")


def datenbank_satz(s, dateien):
    return (f"Stufe {s['nr']} braucht jetzt die Datenbank: Das Kit gibt sie {', '.join(dateien)} mit (with datenbank() "
            "as db:, db=db); was der Test prüft, bleibt (Kit-BL-620)")


def nur_was_da_ist(wurzel, schnitt, s, text):
    """Welle S105 (Kit-BL-714): NichtInForm, wenn der Code der Stufe s in PHP, JavaScript oder PowerShell eine Datei lädt,
    die es in ihr noch nicht gibt: weder im Projekt noch aus einer Stufe davor. In der Probe rief datenbank.php aus Stufe 1 eine
    Funktion aus Stufe 2; das fiel erst nach drei Tests und zwei Urteilen auf, sechs Minuten später. Dart prüft das
    schon (mit_analyse). Höchstens zweimal je Stufe, dann gilt der Text: Verlangt der Schnitt es so, hilft kein Nein.
    Ebenso, wenn er eine Datei lädt, die nach dem Plan wegfällt, in jeder Sprache (Welle S134, Kit-BL-813)."""
    code = "\n".join(z[2] for z in _CODE.findall(text))
    fort = [d for d in getattr(schnitt, "weg", ()) if wegfall.nennt(s["datei"], code, d)]
    if fort and s.get("laedt_wegfall", 0) < 2:
        s["laedt_wegfall"] = s.get("laedt_wegfall", 0) + 1
        raise NichtInForm(f"dein Code nennt {', '.join(fort)}; das löscht das Kit am Ende dieses Plans. Bau die Stufe "
                          "ohne das, auch ohne den Befehl, der es lädt")
    muster = {".php": abnahmetest._REQUIRE_PHP, ".js": abnahmetest._IMPORT_JS}.get(Path(s["datei"]).suffix)
    laedt = pwshteile.geladen if s["datei"].endswith(".ps1") else (  # Welle S111 (Kit-BL-387)
        None if muster is None else lambda code: [m.group(2).lstrip("/") for m in muster.finditer(code)])
    if laedt is None or s.get("laedt_spaeteres", 0) >= 2:
        return
    spaeter = {t["datei"]: t["nr"] for t in schnitt[s["nr"]:]}
    da, ordner = {t["datei"] for t in schnitt[:s["nr"]]}, posixpath.dirname(s["datei"])
    ziele = [posixpath.normpath(posixpath.join(ordner, z)) for z in laedt(code)]
    fehlt = [z for z in dict.fromkeys(ziele) if z not in da and not (Path(wurzel) / z).is_file()]
    if fehlt:
        s["laedt_spaeteres"] = s.get("laedt_spaeteres", 0) + 1
        wann = ", ".join(f"{z} ({f'Stufe {spaeter[z]} legt es erst danach an' if z in spaeter else 'keine Stufe legt es an'})"
                         for z in fehlt)
        raise NichtInForm(f"dein Code lädt, was es in dieser Stufe noch nicht gibt: {wann}. Bau die Stufe ohne das: Sie "
                          "lädt nur Dateien des Projekts und früherer Stufen")


def ganzer_start(wurzel, schnitt, texte, s, text):
    """Welle S106 (Kit-BL-725): NichtInForm, wenn die Stufe s ein Modul umbaut, das die Seite startet, und ihr Code
    nicht die ganze Datei ist (jsteile.unvollstaendig gegen den Stand vor ihr). Höchstens zweimal je Stufe."""
    if not s.get("start") or s.get("start_nein", 0) >= 2:
        return
    vorher = stand_vor(wurzel, schnitt, texte, s["nr"]).get(s["datei"])
    pfad = Path(wurzel) / s["datei"]
    if vorher is None:
        vorher = pfad.read_text(encoding="utf-8", errors="replace") if pfad.is_file() else ""
    fehlt = jsteile.unvollstaendig(vorher, _CODE.findall(text)[0][2])
    if fehlt:
        s["start_nein"] = s.get("start_nein", 0) + 1
        raise NichtInForm(f"dein Code ist nicht die ganze neue Datei {s['datei']}: {fehlt}. Schreib sie von der "
                          "ersten bis zur letzten Zeile, auch was bleibt, wie es ist")


def mit_alten_aufrufen(wurzel, a, schnitt, texte, s, text):
    """Welle S106 (Kit-BL-732): NichtInForm, wenn der Code der Stufe s den Kopf einer Funktion so ändert, dass andere
    Dateien, die sie noch wie bisher rufen, nicht mehr laufen (aufrufe.unvertraeglich). Eine Stufe ändert eine Datei,
    und bau fährt nach jeder die ganze Suite. Höchstens zweimal je Stufe."""
    sprache = a.get("sprache", PY)
    if s["neu"] or sprache.name not in aufrufe.SPRACHEN or not s["datei"].endswith(sprache.endung) or s.get(
            "aufruf_nein", 0) >= 2:
        return
    for name, (alt, neu) in neue_aufrufe(wurzel, a, schnitt, [*texte[:s["nr"] - 1], text], s).items():
        wer = aufrufe.nutzer(wurzel, sprache, s["datei"], name, stand_vor(wurzel, schnitt, texte, s["nr"]))
        if wer:
            s["aufruf_nein"] = s.get("aufruf_nein", 0) + 1
            soll = aufrufe.umgestellt(sprache, alt, neu)
            raise NichtInForm(f"{name}({', '.join(neu)}): {', '.join(wer)} ruft sie nach dieser Stufe noch wie bisher, als "
                              f"{name}({', '.join(alt)}), und nach jeder Stufe läuft alles. Ein neuer Wert steht hinter den "
                              "alten und hat eine Vorgabe, mit der sie tut, was sie bisher tat"
                              + (f": {name}({', '.join(soll)})" if soll else ""))


def neue_aufrufe(wurzel, a, schnitt, texte, s):
    """Die Funktionen in der Datei der Stufe s, die nach ihr kein alter Aufruf mehr trifft, je Name die Parameter vorher
    und danach (aufrufe.unvertraeglich; Welle S106, Kit-BL-732)."""
    sprache, datei = a.get("sprache", PY), s["datei"]
    if s["neu"] or sprache.name not in aufrufe.SPRACHEN or not datei.endswith(sprache.endung):
        return {}
    vorher = stand_vor(wurzel, schnitt, texte, s["nr"]).get(datei)
    if vorher is None:
        pfad = Path(wurzel) / datei
        vorher = pfad.read_text(encoding="utf-8", errors="replace") if pfad.is_file() else ""
    alt = aufrufe.koepfe(sprache, vorher)
    neu = aufrufe.koepfe(sprache, stand_vor(wurzel, schnitt, texte, s["nr"] + 1).get(datei, ""))
    return {n: (alt[n], neu[n]) for n in alt if n in neu and aufrufe.unvertraeglich(sprache, alt[n], neu[n])}


def mit_guete(wurzel, a, schnitt, texte, s, text):
    """Welle S105 (Kit-BL-714): NichtInForm, wenn der Code der Stufe s die Mindestqualität bricht, an der ihn bau danach
    misst (guete.neue), eingesetzt in eine Kopie mit den Vorlagen der Stufen davor. bau übernimmt den Code des Plans
    wörtlich und wies ihn dann selbst ab, in PHP an zwei von neun Stufen. Für Dart tut es mit_analyse. Höchstens zweimal
    je Stufe; danach gilt der Text, und bau hat seine eigenen Versuche."""
    sprache, i = a.get("sprache", PY), s["nr"] - 1
    if not sprache.guete or Path(s["datei"]).suffix != sprache.endung or s.get("guete_nein", 0) >= 2:
        return
    stufen = _stufen(schnitt[:i + 1], [*texte[:i], text])
    with bausteine.kopie(wurzel) as ort:
        if selbstpruefung._vorlagen_einsetzen(ort, stufen[:-1]):
            return  # das meldet die Selbstprüfung
        ziel = Path(ort) / s["datei"]
        vorher = ziel.read_bytes() if ziel.is_file() and not s["neu"] else None
        if selbstpruefung._vorlagen_einsetzen(ort, stufen[-1:]):
            return
        neu, _ = guete.neue(sprache, ort, s["datei"], vorher)
    if neu:
        s["guete_nein"] = s.get("guete_nein", 0) + 1
        raise NichtInForm(guete.meldung(sprache.guete[0], s["datei"], neu) + ". So nimmt der Bau den Code nicht an; die "
                          "Zeilen zählen in der ganzen Datei mit deinem Code")


def mit_tabellen(wurzel, a, schnitt, texte, s, text):
    """Welle S90 (Kit-BL-626): der Text der Stufe s, wenn ihre Tabellen auch in einer Datenbank ankommen, die es schon
    gibt (altbestand.pruefe, mit den Vorlagen der Stufen davor); sonst NichtInForm mit dem SQL, das fehlt. In Flutter
    dasselbe für den ganzen Code (mit_analyse, Welle S92)."""
    if text is not None:
        ganzer_start(wurzel, schnitt, texte, s, text)
        nur_was_da_ist(wurzel, schnitt, s, text)
        mit_alten_aufrufen(wurzel, a, schnitt, texte, s, text)
        if a.get("sprache", PY).name != "flutter":
            mit_guete(wurzel, a, schnitt, texte, s, text)
    if text is not None and a.get("sprache", PY).name == "flutter":
        return mit_analyse(wurzel, a, schnitt, texte, s, text)
    if text is None or a.get("sprache", PY).name != "php" or not s["datei"].endswith(".php"):
        return text
    i = s["nr"] - 1
    fehler = altbestand.pruefe(wurzel, [s["datei"]], _stufen(schnitt[:i + 1], [*texte[:i], text]))
    if fehler:
        raise NichtInForm(fehler)
    return text


def mit_analyse(wurzel, a, schnitt, texte, s, text):
    """Welle S92 (Kit-BL-396): der Text der Stufe s, wenn ihr Code in Dart sich mit den Dateien des Projekts und den
    Vorlagen der Stufen davor übersetzen lässt und die Mindestqualität hält (guete.neue mit dartguete, wie bau danach);
    sonst NichtInForm mit den Befunden. Ein falscher Parameter eines Widgets oder ein Typ, der nicht passt, fällt so in
    Sekunden auf, nicht erst am roten Abnahmetest. Seit Welle S92a (Kit-BL-654) auch, was der Code an den anderen
    Dateien der App bricht (_nachzug). Fehlt das Werkzeug, sagt es stderr, und der Text gilt."""
    i, sprache = s["nr"] - 1, a.get("sprache", PY)
    stufen = _stufen(schnitt[:i + 1], [*texte[:i], text])
    stufen[-1].mit = {}  # was eine frühere Fassung dieser Stufe brauchte, zählt nicht mehr
    mit, ohne_stufe = {}, []
    with bausteine.kopie(wurzel) as ort:
        fehler = selbstpruefung._vorlagen_einsetzen(ort, stufen[:-1])
        ziel = Path(ort) / s["datei"]
        vorher = ziel.read_bytes() if ziel.is_file() and not s["neu"] else None
        if not fehler:
            selbstpruefung.nachziehen(ort, {s["datei"]: selbstpruefung.nachgezogen(stufen[:-1], s["datei"])}, True)
            fehler = selbstpruefung._vorlagen_einsetzen(ort, stufen[-1:])
        if fehler:
            raise NichtInForm(fehler)
        neu, hinweis = guete.neue(sprache, ort, s["datei"], vorher)
        if not neu and not hinweis and vorher is not None:
            mit, ohne_stufe = _nachzug(ort, schnitt, s, vorher, len(texte) <= i)
    if hinweis:
        print(f"werkbank: plan: Stufe {s['nr']}: nicht geprüft: {hinweis}", file=sys.stderr)
    if neu:
        raise NichtInForm(guete.meldung("dart analyze", s["datei"], neu) + ". Die Zeilen zählen in der ganzen Datei "
                          "mit deinem Code")
    s["mit"], s["ohne_stufe"] = mit, ohne_stufe
    return text


def _nachzug(ort, schnitt, s, vorher, offen):
    """Welle S92a (Kit-BL-654): Was der Code der Stufe s an den anderen Dateien der App bricht; ort ist die Kopie mit
    ihm, vorher der Inhalt ihrer Datei davor. Einen Rückruf, der mehr mitgibt als bisher, zieht das Kit nach, bis die
    Stufe der Datei kommt, die ihn übergibt (nachzug.nachziehen). Kommt keine, ginge der neue Wert still verloren:
    Solange der Schnitt noch wächst (offen), bekommt sie eine (_stufe_dazu). Liefert (was es nachzog, die Dateien ohne
    Stufe). Alles andere, was sich danach nicht mehr übersetzen lässt, ist NichtInForm mit der Stelle; was schon vorher
    so war, zählt nicht."""
    spaeter = {t["datei"]: t["nr"] for t in reversed(schnitt[s["nr"]:]) if not t["neu"]}
    try:
        mit, rest = nachzug.nachziehen(ort, s["datei"], None if offen else spaeter)
        if rest:
            ziel = Path(ort) / s["datei"]
            jetzt = ziel.read_bytes()
            ziel.write_bytes(vorher)
            war = {f[:3] for f in dartguete.fehler(ort)}
            ziel.write_bytes(jetzt)
            rest = [f for f in rest if f[:3] not in war]
    except dartguete.OhneDart as fehler:
        print(f"werkbank: plan: Stufe {s['nr']}: die anderen Dateien nicht geprüft: {fehler}", file=sys.stderr)
        return {}, []
    if rest:
        wo = "; ".join(f"{d} (Zeile {von[0]}, " + (f"ihre Stufe {spaeter[d]} kommt erst danach" if d in spaeter
                                                   else "keine Stufe danach ändert sie") + f"): {meldung}"
                       for d, _, meldung, von, _ in rest[:3])
        raise NichtInForm(f"dein Code bricht andere Dateien der App: {wo} Nach jeder Stufe läuft die App: Was sie von "
                          f"{s['datei']} nutzen, bleibt, und ein neuer Parameter hat eine Vorgabe oder darf null sein")
    return mit, [d for d in mit if d not in spaeter]


def _stufe_dazu(wurzel, schnitt, texte, s, datei):
    """Welle S92a (Kit-BL-654): Der Schnitt vergaß die Datei, die der Stufe s den Rückruf übergibt, der jetzt mehr
    mitgibt. Gleich hinter s bekommt sie ihre Stufe."""
    text = stand_vor(wurzel, schnitt, texte, s["nr"] + 1).get(datei)
    text = text if text is not None else (Path(wurzel) / datei).read_text(encoding="utf-8")
    zeilen = [alt for alt, _ in s["mit"][datei]]
    namen = [t.name for t in dartteile.teile(text) if t.name and any(z in "\n".join(t.zeilen) for z in zeilen)]
    schnitt.insert(s["nr"], {
        "nr": 0, "titel": f"{Path(datei).name} nimmt den neuen Wert an", "datei": datei, "neu": False,
        "funktionen": namen, "inhalt": f"{s['datei']} gibt über einen Rückruf jetzt mehr mit als bisher. Die Funktion, "
        f"die {datei} dort übergibt, nimmt den neuen Wert an und gibt ihn weiter, wie der Auftrag es verlangt."})
    for nr, stufe in enumerate(schnitt, 1):
        stufe["nr"] = nr
    print(f"werkbank: plan: Stufe {s['nr'] + 1} kam dazu: {datei} nimmt an, was {s['datei']} jetzt mitgibt "
          "(Kit-BL-654)", file=sys.stderr)


def nachzug_annahme(schnitt):
    """Der Satz unter Annahmen, was das Kit beim Bau nachzieht (Welle S92a, Kit-BL-654)."""
    zeilen = [f"Stufe {s['nr']} ({s['datei']}): {', '.join(s['mit'])}" for s in schnitt if s.get("mit")]
    return (f"- Nach jeder Stufe lässt sich die App übersetzen: Ein Rückruf gibt mehr mit als bisher, und bis zu ihrer "
            f"eigenen Stufe nimmt die Datei, die ihn übergibt, den neuen Wert nur entgegen. Die Zeile dafür schreibt "
            f"die Werkbank beim Bau selbst, mit dem Kommentar {nachzug.MARKE}, und nach der letzten Stufe steht er "
            f"nirgends mehr. {'; '.join(zeilen)} (Kit-BL-654).\n")


_BLEIBT = re.compile(r"\bbleib(?:t|en)\b|\bunveränder|\bunberühr|\bgrün\b|\bnichts? (?:zu )?(?:ge)?änder", re.I)
_AENDERT = re.compile(r"(?<!nicht )(?<!nichts )(?<!nicht zu )\b(?:ge)?änder|\b(?:ange|an|anzu)pass", re.I)


def darf_aendern(a, datei):
    """Ob der Auftrag die vorhandene Testdatei als geändert nennt. Welle S98 (Kit-BL-698): Ein Satz, der nur sagt, dass
    sie bleibt, wie sie ist, oder grün bleibt, erlaubt es nicht; bis dahin ließ plan das Modell genau diesen Test
    umschreiben, statt die Vorlage zu richten."""
    for satz in re.split(r"(?<=[.;!?])\s+|\n(?=\s*(?:[-*#]|\d+\.\s|\n|$))", a["text"]):
        rest = satz.replace(datei, "")
        if datei in satz and (not _BLEIBT.search(rest) or _AENDERT.search(rest)):
            return True
    return False


def _bestand_voraus(url, s, anfragen):
    """Welle S128 (Kit-BL-796): Macht eine Stufe mehrere alte Tests rot, schreibt das Modell ihre Fassungen zugleich
    (zugleich.Betrieb), vor den Abnahmetests späterer Stufen; nacheinander waren es im Feld vier Dateien in zwei
    Minuten. Auch die erste, sonst nähme ihr eine andere den Platz. Ohne Betrieb nichts."""
    betrieb = zugleich.laeuft() if len(anfragen) > 1 else None
    for i, (datei, anfrage) in enumerate(anfragen.items() if betrieb is not None else ()):
        betrieb.voraus(f"alter Test {Path(datei).name}", anfrage, lambda anfrage=anfrage: openrouter.auftrag(
            url, MODELL, anfrage, max_tokens=bauauftrag.max_tokens(anfrage, MODELL), denkstufe="medium"),
            s["nr"] - 1 + i / 100)


def bestand_pruefen(wurzel, a, url, notizen, schnitt, texte, s, angepasst):
    """Welle S29 (Kit-BL-453): die vorhandenen Tests der Datei der Stufe s (bestand_tests) gegen die Vorlagen bis zu
    ihr, mit den Fassungen aus angepasst (Pfad: Text) aus früheren Stufen. Grün: (0, ""). Rot, und der Auftrag nennt
    jede rote Testdatei: Der Testschreiber passt ihre roten Fälle an (anfrage_bestand, bestand_lesen, MODELL), die
    Fassung liegt unter <planstamm>/stufe-<n>/<Pfad>, s["bestand"] nennt sie, angepasst trägt sie; (0, Satz). Nennt
    er eine nicht: (7, Satz) mit dem Weg, außer ihre roten Fälle stehen in a["gewollt"] (bestand_vorab, Welle S90,
    Kit-BL-634). Gelingt eine Fassung nicht: (6, Satz). Fälle, denen nur die Datenbank fehlt, bekommen sie vorher vom
    Kit (datenbank_mitgeben, Welle S89)."""
    wurzel = Path(wurzel)
    tests = bestand_tests(wurzel, a, schnitt, s["nr"])
    if not tests:
        return 0, ""
    stufen = _stufen(schnitt[:s["nr"]], texte)
    gruen, ausgabe = selbstpruefung.tests_gruen(wurzel, stufen, tests, angepasst, ganz=True)
    if gruen:
        return 0, ""
    rot = _rote_faelle(ausgabe)
    if not rot:
        return 6, f"vorhandene Tests der Datei rot gegen die Vorlage: {_rot_kern(ausgabe)}"
    if altes_aussehen(wurzel, a, s, stufen, tests, rot, angepasst):  # Welle S132 (Kit-BL-809)
        code, satz = bestand_pruefen(wurzel, a, url, notizen, schnitt, texte, s, angepasst)
        return code, "; ".join(x for x in (abgeloest_satz(a["abgeloest"]), satz) if x)
    mit_db = datenbank_mitgeben(wurzel, a, s, stufen, rot, ausgabe, angepasst)  # Welle S89 (Kit-BL-620)
    if mit_db:
        code, satz = bestand_pruefen(wurzel, a, url, notizen, schnitt, texte, s, angepasst)
        return code, "; ".join(x for x in (datenbank_satz(s, mit_db), satz) if x)
    gewollt = a.get("gewollt", {})  # Welle S90 (Kit-BL-634): Fälle, deren Änderung ein Satz der Schnittstelle verlangt
    offen = {d: [f for f in (rot[d] or [""]) if _fall(d, f) not in gewollt] for d in rot if not darf_aendern(a, d)}
    fremd = [d for d in offen if offen[d]]
    if fremd:
        faelle = ", ".join(_fall(d, f) for d in fremd for f in offen[d])
        try:  # Welle S38 (Kit-BL-475): rot nur im ganzen Lauf? Dann stört sie ein anderer Test
            allein, neu, von = selbstpruefung.spuren(wurzel, stufen, tests, fremd, angepasst)
        except OSError:
            allein, neu, von = [], [], {}
        taeter = sorted({t for liste in von.values() for t in liste})
        if allein and taeter and all(darf_aendern(a, t) for t in taeter):  # Welle S41 (Kit-BL-480)
            return spuren_anpassen(wurzel, a, url, notizen, schnitt, texte, s, angepasst, stufen, tests, taeter, neu)
        if allein:
            return 7, (f"Die Vorlage macht vorhandene Tests rot: {faelle}. {spuren_satz(allein, neu, von)} Der Plan "
                       f"ist nicht committet: erst werkbank.py verwerfen {a['plan']} (Kit-BL-475)")
        return 7, (f"Die Vorlage macht vorhandene Tests rot: {faelle}.{_woran_satz(ausgabe)} Ändert die Stufe dieses "
                   f"Verhalten mit Absicht, nennt der Auftrag die Testdatei (etwa: Geänderte Datei: {fremd[0]}), und "
                   f"plan passt sie an; sonst ist die Vorlage falsch. {GEAENDERT} Der Plan ist nicht committet: erst "
                   f"werkbank.py verwerfen {a['plan']} (Kit-BL-453)")
    neue = neue_aufrufe(wurzel, a, schnitt, texte, s)  # Welle S106 (Kit-BL-732)
    neue = {"neue": neue} if neue else {}
    fort = was_fort_ist(wurzel, a, schnitt, texte)  # Welle S134 (Kit-BL-820)
    fort = {"fort": fort} if fort else {}
    alte = {datei: angepasst.get(datei) or (wurzel / datei).read_text(encoding="utf-8") for datei in rot}
    rot = {datei: rote_oder_alle(faelle, alte[datei]) for datei, faelle in rot.items()}
    anfragen = {datei: anfrage_bestand(a, schnitt, texte, s, datei, alte[datei], faelle,
                                       _zur_datei(ausgabe, datei, faelle), **neue, **fort)
                for datei, faelle in rot.items()}
    _bestand_voraus(url, s, anfragen)
    for datei, faelle in rot.items():
        with openrouter.sitzung(url, wurzel) as sitzung:
            sitzung.modell(MODELL)
            neu, fehler = fragen(url, anfragen[datei],
                                 lambda t, d=datei, f=faelle: bestand_lesen(t, wurzel, stufen, d, alte[d], f, angepasst,
                                                                            **fort),
                                 notizen, f"{a['plan']}#bestand-{s['nr']}")
        if neu is None:
            return 6, f"der vorhandene Test {datei} nach {VERSUCHE} Versuchen nicht angepasst: {'; '.join(fehler)}"
        ausgelassen(a, datei, alte[datei], neu)
        _fassung_ablegen(wurzel, a, s, datei, neu, angepasst)
    warum = ("die Schnittstelle verlangt es, siehe Annahmen im Plan; Kit-BL-634"
             if any(not darf_aendern(a, d) for d in rot) else "der Auftrag nennt sie; Kit-BL-453")
    return 0, f"Stufe {s['nr']} bringt angepasste vorhandene Tests mit: {', '.join(rot)} ({warum})"


# Welle S47 (Kit-BL-496, Kit-BL-500); seit Welle S90 eine zweite, wenn die erste etwas anderes rot ließ (Kit-BL-634)
VORAB_RUNDEN = 2
# Was in derselben Meldung je Lauf anders ist. Unter Windows stehen Adressen in Großbuchstaben, und Temp liegt im
# Profil des Menschen (Kit-BL-736): Ohne das hielt der Plan denselben Fehler für einen neuen und fragte noch einmal.
_FLUECHTIG = re.compile(r"0x[0-9a-fA-F]+|(?<=127\.0\.0\.1:)\d+|/tmp/\S+"
                        r"|[A-Za-z]:[\\/]+(?:[^\\/|'\"\n]+[\\/]+)*?(?:[Tt]emp|TEMP|tmp)[\\/]+\S+")
VORAB_KERN = 500
GEAENDERT = ("Mit Absicht heißt: Die Schnittstelle des Auftrags verlangt genau die Änderung, die der rote Fall prüft. "
             "Sonst gilt, was er prüft, weiter: Dann nennt die Schnittstelle in einem Satz, was bleibt, und die "
             "Testdatei steht nicht im Auftrag (Kit-BL-500).")
VORAB = ("Deine Vorlage macht vorhandene Tests des Projekts rot, und der Auftrag nennt ihre Dateien nicht als "
         "geändert: {faelle}. Was sie prüfen, gilt weiter. Schreib den Text der Stufe neu, so dass diese Tests grün "
         "bleiben und die Stufe baut, was der Auftrag verlangt. {gewollt}So sind sie rot gegen deine Vorlage: {kern}"
         "{quelle}")
# Welle S90 (Kit-BL-634): Ein alter Test prüft, dass eine Tabelle genau vier Spalten hat, und der Auftrag verlangt eine
# fünfte. In der Probe schrieb das Modell dafür fünf Vorlagen um (330 s), und plan hielt nach 14 Minuten an, damit der
# Berater die Testdateien nennt und alles von vorn beginnt. Jetzt nennt das Modell in derselben Runde den Satz der
# Schnittstelle, der die Änderung verlangt; das Kit sucht ihn wörtlich, und bestand_pruefen passt den Fall an.
GEWOLLT = ("Nur wenn beides zusammen nicht geht, weil ein Satz unter Schnittstelle genau das verlangt, was ein Fall "
           "ausschließt (etwa: Der Fall prüft, dass eine Tabelle genau vier Spalten hat, und die Schnittstelle verlangt "
           "eine fünfte), schreibst du für diesen Fall als Erstes eine Zeile in dieser Form, mit dem Satz aus der "
           "Schnittstelle Zeichen für Zeichen:\ngewollt: <Datei>::<Fall>: <der Satz>\nDas gilt auch, wenn der Auftrag "
           "sagt, die alten Tests bleiben grün; das Kit passt den Fall dann an. Ist jeder Fall gewollt, endet deine "
           "Antwort nach diesen Zeilen, und deine Vorlage bleibt, wie sie ist. Es zählt die Prüfung, an der der Fall rot "
           "ist, nicht eine andere im selben Fall. Eine Meldung, eine Reihenfolge oder ein Text, den kein Satz "
           "verlangt, ist nie gewollt.\n")
# Welle S134 (Kit-BL-814): Keine Reihenfolge hilft; die Stufe muss mit dem Code auskommen, den es bis dahin gibt
BIS_DAHIN = ("\n\n=== NUR BIS DAHIN ROT ===\n{faelle}: Am Ende des Plans sind diese Fälle von selbst grün, aber nach jeder "
             "Stufe läuft alles, und der Code, den erst eine spätere Stufe ändert, ist dann noch der alte. Schreib deine "
             "Stufe so, dass sie auch mit ihm läuft und trotzdem baut, was der Auftrag verlangt (Kit-BL-814).")
FALL_ZEICHEN = 3000
_GEWOLLT = re.compile(r"[\s>*-]*`?gewollt`?\**\s*:\**\s*`?([^\s:`]+\.py)::([\w-]+)`?\s*:\s*(\S.*)", re.IGNORECASE)


def _fall(datei, name):
    return f"{datei}::{name}" if name else datei


def _nur_faelle(ausgabe, faelle):
    """Aus einer Ausgabe von pytest (--tb=short) nur die Abschnitte und Zeilen FAILED oder ERROR der Fälle (Datei::Name;
    Welle S47): So sieht die Runde einer Stufe nicht die Fälle, die schon eine frühere Stufe rot macht. Findet es
    keinen Abschnitt, die ganze Ausgabe."""
    namen = [f.split("::", 1)[1] for f in faelle if "::" in f]
    teile, drin = [], False
    for zeile in ausgabe.split("\n"):
        kopf = re.fullmatch(r"_{3,} (\S+) _{3,}", zeile.strip())
        if kopf:
            drin = any(re.search(rf"(?<![\w]){re.escape(n)}(?![\w])", kopf.group(1)) for n in namen)
        elif zeile.startswith("="):
            drin = False
        if drin or (zeile.startswith(("FAILED", "ERROR")) and any(f in zeile for f in faelle)):
            teile.append(zeile)
    return "\n".join(teile) if any(z.strip().startswith("E ") for z in teile) else ausgabe


def _zur_datei(ausgabe, datei, faelle):
    """Was eine lange Ausgabe von pytest über die roten Fälle einer Testdatei sagt, rund AUSGABE_ZEICHEN Zeichen; eine
    kurze bleibt ganz. Welle S134 (Kit-BL-815): Bis dahin sah plan nur ihr Ende. Waren viele Fälle rot, kannte es die
    ersten nicht, und der Testschreiber durfte sie nicht ändern."""
    grenze = selbstpruefung.AUSGABE_ZEICHEN
    if len(ausgabe) <= grenze:
        return ausgabe
    teil = _nur_faelle(ausgabe, [_fall(datei, f) for f in faelle])
    return teil if len(teil) <= grenze else f"{_woran(teil, VORAB_KERN)}\n…\n{teil[-grenze:]}"


def _quelltext(wurzel, faelle, angepasst):
    """Der Quelltext der Fälle (Datei::Name) unter === DIE FÄLLE ===, ganze Fälle bis FALL_ZEICHEN Zeichen, sonst leer:
    Die Ausgabe von pytest sagt oft nur „assert False“ (Welle S90, Kit-BL-634)."""
    teile, rest = [], FALL_ZEICHEN
    for datei in dict.fromkeys(f.split("::")[0] for f in faelle):
        try:
            text = angepasst.get(datei) or (Path(wurzel) / datei).read_text(encoding="utf-8")
            baum = ast.parse(text)
        except (OSError, UnicodeDecodeError, SyntaxError):
            continue
        for k in baum.body:
            if _fall(datei, getattr(k, "name", "")) in faelle:
                stueck = f"# {datei}\n{ast.get_source_segment(text, k)}\n"
                if len(stueck) <= rest:
                    teile.append(stueck)
                    rest -= len(stueck)
    return f"\n\n=== DIE FÄLLE ===\n{bauauftrag.umzaeunen(chr(10).join(teile), 'python')}" if teile else ""


def _blank(text):
    """Text ohne Anführungszeichen, Backticks, Sternchen und doppelten Leerraum, klein: So vergleicht das Kit einen
    abgeschriebenen Satz mit dem Auftrag."""
    return " ".join(re.sub(r"[`*„“”\"'‚‘’»«]", "", text).split()).lower()


def _wo(rumpf):
    """Wo der Satz steht, den eine Zeile gewollt: abschreibt, so weit wie _schnittstelle liest (Kit-BL-809, Kit-BL-830)."""
    if not re.search(r"(?m)^##[ \t]+Schnittstelle", rumpf):
        return "im Auftrag"
    return "unter Schnittstelle" + " oder Aussehen" * bool(_AUSSEHEN.search(rumpf))


def _gewollt_vorgabe(rumpf):
    """GEWOLLT mit dem Ort, an dem der Satz steht. Der Schnitt steht in derselben Anfrage und klingt ähnlich, und das Modell
    schrieb von dort ab (Kit-BL-830)."""
    wo = _wo(rumpf)
    text = GEWOLLT if wo != "im Auftrag" else GEWOLLT.replace("aus der Schnittstelle", "aus dem Auftrag")
    return (text.replace("unter Schnittstelle", wo)
            + f"Der Satz steht unter === AUFTRAG ==={'' if wo == 'im Auftrag' else ', dort ' + wo}, nie unter "
              "=== SCHNITT === oder === DIESE STUFE ===.\n")


def _schnittstelle(rumpf):
    """Der Abschnitt Schnittstelle des Auftrags, seit Welle S132 mit dem Abschnitt Aussehen (Kit-BL-809), ohne ihn der
    ganze Rumpf; ohne die Zeilen, die nur sagen, welche Tests grün bleiben oder welche Datei sich ändert: Sie verlangen
    kein Verhalten."""
    m = re.search(r"(?ms)^##[ \t]+Schnittstelle[^\n]*\n(.*?)(?=^##[ \t]|\Z)", rumpf)
    return "\n".join(z for z in ("\n".join([m.group(1), *_AUSSEHEN.findall(rumpf)]) if m else rumpf).split("\n")
                     if "Geänderte Datei:" not in z and not re.search(r"\bTests?\b.*\bgrün\b", z))


_ALLTAG = frozenset("aber alle alles als andere auch auf aus bei beim bleiben bleibt das dass dem den der des die "
                    "dies diese durch ein eine einem einen einer eines fuer für hat ihr ihre ist jede jeder kein "
                    "keine keiner mehr mit nach nicht noch nur oder sein sie sind sonst test tests über und vom von "
                    "vor was weg wenn werden wie wird zum zur".split())


def _naechster_satz(satz, fall, text):
    """Welle S134 (Kit-BL-830): der Satz aus text, der die meisten Wörter mit satz und dem Namen des Falls teilt, bei
    Gleichstand der kürzere; leer, wenn keiner eines teilt. In der Probe schrieb das Modell ab, was in seiner Stufe stand
    statt im Auftrag, nach der Meldung dasselbe noch zweimal, und der Plan blieb offen."""
    def worte(t):  # die ersten sechs Zeichen: Protokoll und Protokolldatei sind dasselbe
        return {w[:6] for w in re.findall(r"[^\W\d_]{3,}", _blank(t)) if w not in _ALLTAG}
    hier = worte(f"{satz} {fall.split('::')[-1]}")
    saetze = [x.strip(" \t*>-") for z in text.split("\n") for x in re.split(r"(?<=[.!?])\s+", z)]
    saetze = [s for s in saetze if len(s.split()) >= 4 and worte(s) & hier and not s.startswith("#")]
    return max(saetze, key=lambda s: (len(worte(s) & hier), -len(s)), default="")


def gewollt_lesen(text, rumpf, faelle):
    """Welle S90 (Kit-BL-634): (der Text ohne die Zeilen gewollt:, {Fall: Satz}) aus der Antwort einer Runde. Jeder Fall
    ist einer aus faelle, und sein Satz steht mit mindestens vier Wörtern Zeichen für Zeichen unter Schnittstelle, auch
    gekürzt mit …; sonst NichtInForm."""
    rest, gewollt, fehler, schnittstelle = [], {}, [], _blank(_schnittstelle(rumpf))
    for zeile in text.replace("\r\n", "\n").split("\n"):
        m = _GEWOLLT.fullmatch(zeile)
        if not m:
            rest.append(zeile)
            continue
        fall, satz = f"{m.group(1)}::{m.group(2)}", " ".join(m.group(3).split())
        teile = [x for x in (_blank(x).strip(" .;:,") for x in re.split(r"…|\.\.\.", satz)) if x]
        if fall not in faelle:
            fehler.append(f"gewollt: {fall} ist kein roter Fall; rot sind {', '.join(faelle)}")
        elif max((len(x.split()) for x in teile), default=0) < 4 or any(x not in schnittstelle for x in teile):
            nah, wo = _naechster_satz(satz, fall, _schnittstelle(rumpf)), _wo(rumpf)
            fehler.append(f"gewollt: {fall}: {wo[0].upper()}{wo[1:]} steht dieser Satz nicht: {satz} {STRICH} schreib ihn "
                          "Zeichen für Zeichen ab, mit mindestens vier Wörtern. "
                          + (f"Am nächsten kommt dort: „{nah}“. " if nah else "")
                          + "Gibt es keinen, der die Änderung verlangt, richtest du die Vorlage")
        else:
            gewollt[fall] = satz
    if fehler:
        raise NichtInForm("; ".join(fehler))
    return "\n".join(rest), gewollt


def gewollt_annahme(gewollt):
    """Die Annahme im Plan zu den Fällen, die sich mit Absicht ändern, je mit dem Satz des Auftrags (Kit-BL-634): So
    prüft der Berater beim Lesen, ob der Satz das verlangt."""
    return "".join(f"- Mit Absicht anders {STRICH} {fall}: Die Schnittstelle verlangt es („{satz}“), und `plan` passt "
                   "den Fall an (Kit-BL-634).\n" for fall, satz in gewollt.items())


def _leser(wurzel, a, schnitt, texte):
    """lesen(Antwort, i, s): der neue Text der Stufe s, die in texte an der Stelle i steht. NichtInForm, wenn er nicht
    in Form ist oder mit ihm ein Stück aus der Schnittstelle in keiner Vorlage mehr steht (Kit-BL-565)."""
    sprache = a.get("sprache", PY)
    stuecke = offene_stuecke(selbstpruefung.wortlaut(a["rumpf"]), wurzel, schnitt, sprache)

    def fehlen(liste):
        codes = [_code_der_vorlage(x) for x in liste]  # Welle S75b: Seite und Stil als eine Zeichenkette
        return {x for _, x, _ in selbstpruefung.fehlende(stuecke, codes, *(k.name for k in _s(sprache)))}

    def lesen(text, i, s):
        neu = vorlage_lesen(text, s["neu"], *_s(_fuer(sprache, s)))
        weg = sorted(fehlen(texte[:i] + [neu] + texte[i + 1:]) - fehlen(texte))
        if weg:
            raise NichtInForm(" ".join(wortlaut_fehler(x, _code_der_vorlage(neu), *_s(sprache)) for x in weg))
        return mit_tabellen(wurzel, a, schnitt, texte, s, neu)
    return lesen


# Welle S93 (Kit-BL-675): Auch im Plan zum Projekt des Owners stand das Eingabefeld schon da, bevor die Liste geladen
# war. Wer etwas eintrug, ließ die App abstürzen; die Karte zustand sagt es anders. Die App-Probe fand es erst nach dem
# Bau, und Frank behob es. An den Vorlagen sieht sie es schon, in 23 s und ohne Modell.
APP_RUNDEN = 2
APP_VORAB = ("Das Kit hat die App aus den Vorlagen aller Stufen zusammengesetzt und bedient wie ein Mensch, bevor etwas "
             "gebaut wird. Dabei ging etwas schief, und richten lässt es sich in deiner Datei:\n{funde}\nSchreib den "
             "Text der Stufe neu, so dass das nicht mehr geschieht. Namen, Parameter und Rückgaben bleiben, denn die "
             "anderen Stufen rufen sie so; auch sonst bleibt alles, wie es ist.")


# Welle S105 (Kit-BL-718): Dasselbe für die Seiten in PHP. In einem Projekt fand die Absturzprobe erst nach dem Bau zehn
# Ursachen auf drei Seiten: eine Liste statt eines Werts (name[]=x) und 300 Zeichen für eine Spalte mit 200. Die Karten
# sagen beides, das Modell überging es, und Frank bekam je Ursache einen Auftrag. An den Vorlagen findet die Probe
# dieselben in vier Sekunden, und jede Seite bekommt ihre auf einmal.
SEITEN_VORAB = ("Das Kit hat die Seiten aus den Vorlagen aller Stufen zusammengesetzt, jede geöffnet und jedes Formular "
                "ausgefüllt, auch mit fehlenden, zu langen und unsinnigen Angaben, bevor etwas gebaut wird. Dabei ging "
                "etwas schief, und richten lässt es sich in deiner Datei:\n{funde}\n" + "So liest eine Seite ein Feld, "
                "das fehlen oder eine Liste sein kann: $name = is_string($_POST['name'] ?? null) ? trim($_POST['name']) "
                ": ''; eine Angabe in der Adresse ebenso aus $_GET. So prüft sie die Länge, bevor sie speichert: "
                "if (mb_strlen($name) > 200) und dann eine Meldung wie bei jeder anderen falschen Eingabe.\nSchreib den "
                "Text der Stufe neu, so dass das nicht mehr geschieht. Namen, Parameter und Rückgaben bleiben, denn die "
                "anderen Stufen rufen sie so; auch sonst bleibt alles, wie es ist.")


# Welle S105 (Kit-BL-722): Und für die Seite im Browser. Ein fertiges Ratespiel zeigte nur „Versuche: 0“, und jeder Test war
# grün: Der Start gab der Funktion, die zeichnet, den ganzen body, und sie leerte ihn.
BROWSER_VORAB = ("Das Kit hat die Seite aus den Vorlagen aller Stufen zusammengesetzt und bedient wie ein Mensch: geladen, "
                 "jeden Knopf gedrückt, jedes Formular ausgefüllt und sie in der Breite von Handy, Tablet und PC angesehen, "
                 "bevor etwas gebaut wird. Dabei ging etwas schief, und "
                 "richten lässt es sich in deiner Datei:\n{funde}\nSchreib den Text der Stufe neu, so dass das nicht mehr "
                 "geschieht. Namen, Parameter und Rückgaben bleiben, denn die anderen Stufen rufen sie so; auch sonst "
                 "bleibt alles, wie es ist.")


def _app_fund(panne):
    f = (appprobe if isinstance(panne, appprobe.Panne) else seitenprobe).fund(panne)
    return (f"- {f['titel']}\n  So geschieht es: {' '.join(f['Reproschritte'])}\n  Dann: {' '.join(f['Realität'])}\n"
            f"  Gelten muss: {' '.join(f['Erwartung'])}")


def _seiten_fund(absturz):
    """Wie _app_fund, aus der Absturzprobe; ohne den Satz, wo eine Prüfung hingehört: Eine Stufe schreibt nur ihre
    Datei."""
    f = absturzprobe.fund(absturz)
    return (f"- {f['titel']}\n  So geschieht es: {' '.join(f['Reproschritte'])}\n  Dann: {' '.join(f['Realität'])}\n"
            f"  Gelten muss: {f['Erwartung'][0]}")


# Sprache: (Modul mit probe und titel, seine Kennung im Terminal, der Satz davor, der Auftrag, der Fund darin)
PROBEN_VORAB = {
    "flutter": (appprobe, "App-Probe", "Kit-BL-675", "Das Kit bedient die App aus den Vorlagen, rund eine halbe Minute",
                APP_VORAB, _app_fund),
    "php": (absturzprobe, "Absturzprobe", "Kit-BL-718", "Das Kit ruft die Seiten aus den Vorlagen auf und füllt ihre "
            "Formulare aus, einige Sekunden", SEITEN_VORAB, _seiten_fund),
    "js": (seitenprobe, "Seitenprobe", "Kit-BL-722", "Das Kit bedient die Seite aus den Vorlagen, einige Sekunden",
           BROWSER_VORAB, _app_fund)}


_PRUEFT = re.compile(r"function\s+\w*(?:fehler|pruef)\w*\s*\(", re.IGNORECASE)


def _stellen(p, wo, texte):
    """Die Stellen der Stufen, die eine Panne richten: die erste ihrer Dateien, die eine Stufe hat; ein Absturz durch
    eine Eingabe oder ohne Datenbank liegt in PHP an jeder Seite, auf der er geschieht. Lehnt erst die Datenbank eine
    Eingabe ab, fehlt sie in der gemeinsamen Prüfung unter logik/, wenn der Plan eine hat. Ohne eine Stufe [None].
    Verschwindet eine Seite im Browser beim Laden, richten es die Seite und der Start zusammen (Kit-BL-722).
    Welle S123 (Kit-BL-781): Am Aussehen richtet nur eine Stufe mit dem Stil etwas. Ohne sie bekam es die Stufe der
    Seite, das Modell schrieb sie zweimal umsonst neu, und nach dem Bau behebt es Frank ohnehin."""
    da = [d for d in p.dateien if d in wo]
    if p.art in blickprobe.ARTEN and p.dateien[0].endswith(".css"):
        da = [d for d in da if d.endswith(".css")]
    if isinstance(p, absturzprobe.Absturz) and p.art in ("eingabe", "schreibweise", "ohne-db"):
        logik = [d for d in da if "/logik/" in d]
        gemeinsam = [d for d in logik if _PRUEFT.search(texte[wo[d]])]
        if p.art == "eingabe" and p.grund[0] == "PDOException" and gemeinsam:
            return [wo[gemeinsam[0]]]
        return [wo[d] for d in da if d not in logik] or [wo[d] for d in da[:1]] or [None]
    if p.art == "adresse":  # der Knopf und die Seite, die löscht; steht keine im Plan, bleibt es dabei
        return [wo[d] for d in da]
    if p.art == "weg":
        return [wo[d] for d in da] or [None]
    return [wo[d] for d in da[:1]] or [None]


def _app_proben(wurzel, schnitt, texte, sprache="flutter"):
    """[(Stelle der Stufe im Schnitt, die es richten kann, oder None; Panne)] aus der Probe der Sprache über die
    Vorlagen; None, wenn sie nicht lief: Sie hält nie einen Plan auf (wie absturzprobe._pruefen). Was im Beutebuch schon
    offen, beim Menschen oder überholt ist, zählt hier nicht (Kit-BL-718)."""
    modul, name, bl = PROBEN_VORAB[sprache][:3]
    try:
        pannen, satz = modul.probe(wurzel, stufen=_stufen(schnitt, texte))
    except Exception as e:
        pannen, satz = [], f"{name}: {appprobe.NICHT}, {type(e).__name__}: {' '.join(str(e).split())[:200]}"
    if satz:
        print(f"werkbank: plan: {satz} ({bl})", file=sys.stderr, flush=True)
    if not satz or appprobe.NICHT in satz:
        return None
    wo = {s["datei"]: i for i, s in enumerate(schnitt)}
    # Welle S107 (Kit-BL-733): Hält ein alter Test an einer Adresse fest, die löscht, stellt der Plan sie nicht um
    return [(i, p) for p in absturzprobe.neue(wurzel, pannen)
            for i in ([None] if absturzprobe.gehalten(wurzel, p) else _stellen(p, wo, texte))]


def app_vorab(wurzel, a, url, notizen, schnitt, texte):
    """Welle S93 (Kit-BL-675): In Flutter bedient die App-Probe die App schon aus den Vorlagen aller Stufen, bevor ein
    Abnahmetest geschrieben und etwas gebaut ist. Was sie findet, geht an die Stufe der Datei, in der es sich richten
    lässt: Das Modell schreibt ihren Text neu (APP_VORAB, Quelle #app-<n>), und die Probe läuft noch einmal, höchstens
    APP_RUNDEN mal. Es gelten die Texte, mit denen sie am wenigsten fand, im Zweifel die alten; texte ändert sich an
    Ort und Stelle, a["app_vorab"] hält für die Annahmen, was behoben und was offen ist. plan hält hier nie an: Was
    bleibt, findet die Probe nach dem Bau wieder, und Frank behebt es. Seit Welle S105 (Kit-BL-718) in PHP ebenso, mit
    der Absturzprobe über die Seiten, und in JavaScript mit der Seitenprobe (Kit-BL-722)."""
    sprache = a.get("sprache", PY).name
    if sprache not in PROBEN_VORAB:
        return
    modul, _, _, satz, auftrag, als_text = PROBEN_VORAB[sprache]
    if modul is seitenprobe and not (seitenprobe._seiten(wurzel) or any(s["datei"].endswith(".html") for s in schnitt)):
        return  # ein Projekt ganz ohne Seite
    print(f"werkbank: plan: {satz}", file=sys.stderr, flush=True)
    erst = offen = _app_proben(wurzel, schnitt, texte, sprache)
    if not offen:
        return
    davor = list(texte)
    beste, lesen = (offen, [(t, s.get("mit", {})) for t, s in zip(texte, schnitt)]), _leser(wurzel, a, schnitt, texte)
    for _ in range(APP_RUNDEN):
        for i in sorted({i for i, _ in offen if i is not None}):
            s, funde = schnitt[i], "\n".join(als_text(p) for j, p in offen if j == i)
            fehler = [auftrag.replace("{funde}", funde)]
            try:
                anfrage = anfrage_vorlage(a, wurzel, schnitt, texte[:i], s)
            except PlanFalsch:  # passt nicht ins Fenster
                continue
            text, _ = fragen(url, abschluss.wiederholung_menschen(anfrage, texte[i], fehler, MODELL),
                             lambda t, i=i, s=s: lesen(t, i, s), notizen, f"{a['plan']}#app-{s['nr']}")
            if text is not None:
                texte[i] = _richten(a, wurzel, notizen, text, f"app-{s['nr']}", texte[:i] + texte[i + 1:])
        if texte == [t for t, _ in beste[1]]:  # nichts zu richten oder keine Antwort in Form
            break
        offen = _app_proben(wurzel, schnitt, texte, sprache)
        if offen is None:  # sie startet nicht mehr
            break
        if len(offen) < len(beste[0]):
            beste = offen, [(t, s.get("mit", {})) for t, s in zip(texte, schnitt)]
    for i, (text, mit) in enumerate(beste[1]):
        texte[i], schnitt[i]["mit"] = text, mit
    rest = {modul.titel(p) for _, p in beste[0]}
    a["app_vorab"] = [t for t in dict.fromkeys(modul.titel(p) for _, p in erst) if t not in rest], sorted(rest)
    a["app_texte"] = {i: t for i, (t, alt) in enumerate(zip(texte, davor)) if t != alt}  # siehe app_nachsehen


def app_nachsehen(wurzel, a, schnitt, texte, fokus):
    """Welle S107 (Kit-BL-733): Hat der Plan eine Vorlage, die app_vorab richten ließ, danach noch einmal geändert, gilt
    nicht mehr sicher, dass es behoben ist: In der Sprachrunde nahm ein alter Test die Reparatur zurück, und im Plan
    stand weiter „Behoben ist“. Die Probe läuft darum noch einmal, und die Annahme nennt, was jetzt stimmt; läuft sie
    nicht, steht dort nichts."""
    if all(texte[i] == text for i, text in a.get("app_texte", {}).items()):
        return
    modul, alle = PROBEN_VORAB[a["sprache"].name][0], [t for teil in a["app_vorab"] for t in teil]
    offen = _app_proben(wurzel, schnitt, texte, a["sprache"].name)
    if offen is None:
        a.pop("app_vorab")
    else:
        rest = {modul.titel(p) for _, p in offen}
        a["app_vorab"] = [t for t in alle if t not in rest], sorted(rest)
    (Path(wurzel) / a["plan"]).write_text(plan_text(a, schnitt, texte, fokus), encoding="utf-8", newline="\n")


def app_annahme(behoben, offen, sprache="flutter"):
    """Der Satz unter Annahmen, was die Probe an den Vorlagen fand (Welle S93, Kit-BL-675; Seiten in PHP Kit-BL-718)."""
    satz = ("- Bevor etwas gebaut war, hat das Kit " + {
        "php": "die Seiten aus diesem Plan schon aufgerufen und ihre Formulare ausgefüllt.",
        "js": "die Seite aus diesem Plan schon geladen und bedient."}.get(
        sprache, "die App aus diesem Plan schon bedient."))
    if behoben:
        satz += f" Behoben ist: {'; '.join(behoben)}."
    if offen:
        satz += f" Offen ist: {'; '.join(offen)}. " + (
            "Dass eine Adresse löscht, meldet es später nicht noch einmal, denn Tests halten daran fest; soll es "
            "erst ein Klick auf den Knopf tun, gehört das in einen Auftrag. Alles andere findet es nach dem Bau "
            "wieder, und Frank behebt es." if any(absturzprobe.LOESCHT in t for t in offen) else
            "Das findet es nach dem Bau wieder, und Frank behebt es.")
    return f"{satz} ({PROBEN_VORAB[sprache][2]})\n"


def bestand_vorab(wurzel, a, url, notizen, schnitt, texte, fokus):
    """Welle S47 (Kit-BL-496): gleich nach dem Plan, vor dem ersten Abnahmetest, je Stufe die vorhandenen Tests ihrer
    Datei (bestand_tests) gegen die Vorlagen bis zu ihr. Neu rot ist ein Fall, den keine frühere Stufe schon rot
    machte, dessen Datei der Auftrag nicht nennt und die auch allein rot ist (selbstpruefung.allein_gruen; rot nur im
    ganzen Lauf prüft bestand_pruefen danach, Welle S38). Dann bekommt die Vorlage der Stufe eine Runde, und eine
    zweite, wenn die Fälle danach an etwas anderem rot sind (höchstens VORAB_RUNDEN, Welle S90; Kit-BL-634;
    VORAB mit den Fällen und dem Kern der Ausgabe, wiederholung_menschen über anfrage_vorlage, vorlage_lesen, fragen;
    Quelle #vorab-<n>), texte ändert sich an Ort und Stelle, und der Plan wird neu geschrieben; ein neuer Text, mit dem
    ein Stück aus der Schnittstelle in keiner Vorlage mehr steht, ist nicht in Form (wortlaut_fehler, der nächste
    Versuch nennt es). Bleibt es rot, merkt es sich die Fälle mit dem Kern (_woran) und prüft die nächste Stufe.
    Liefert (0, "") oder (7, Satz) mit allen Stufen auf einmal. Einen Fall, dem nur die Datenbank fehlt, legt es dem
    Modell nicht vor: Er bekommt sie vom Kit (datenbank_mitgeben, Welle S89, Kit-BL-620). Verlangt ein Satz der
    Schnittstelle genau das, was ein Fall ausschließt, nennt das Modell ihn statt einer neuen Vorlage (GEWOLLT,
    gewollt_lesen); der Fall steht dann in a["gewollt"], und bestand_pruefen passt ihn an (Welle S90, Kit-BL-634).

    Im Feld (Kaskade 10, 2026-12-16/17) hielt plan je Lauf an einer Stufe, erst nach 18 bis 37 Minuten, wenn ihr
    Abnahmetest schon geschrieben war; jeder neue Lauf schnitt anders. Eine der Vorlagen ließ eine zweite Meldung
    auf stderr durch, die ein alter Test zu Recht nicht zuließ."""
    wurzel = Path(wurzel)
    gesehen, offen, angepasst, meiste = set(), [], {}, 1
    lesen, folgen = _leser(wurzel, a, schnitt, texte), {tuple(s["datei"] for s in schnitt)}

    def antwort(text, i, s, faelle):
        rest, gewollt = gewollt_lesen(text, a["rumpf"], faelle)
        offen_ = [f for f in faelle if f not in gewollt]
        if gewollt and not _CODE.search(rest):
            if offen_:
                raise NichtInForm(f"für {', '.join(offen_)} fehlt der neue Text der Stufe")
            return None, gewollt  # die Vorlage bleibt
        return lesen(rest, i, s), gewollt

    i = 0
    while i < len(schnitt):
        s, umgestellt, nur_jetzt = schnitt[i], False, None
        tests = bestand_tests(wurzel, a, schnitt, s["nr"])
        runden = []  # woran die Fälle vor jeder Runde rot waren
        while tests:
            stufen = _stufen(schnitt[:i + 1], texte)
            gruen, ausgabe = selbstpruefung.tests_gruen(wurzel, stufen, tests, angepasst, ganz=True)
            rot = {} if gruen else _rote_faelle(ausgabe)
            if nur_jetzt is None:  # Welle S134 (Kit-BL-814): rot nur, weil eine spätere Stufe davor gehört
                nur_jetzt = nur_bis_spaeter(wurzel, schnitt, texte, i, rot, angepasst) - gesehen
                if nur_jetzt and not runden and vorziehen(wurzel, a, schnitt, texte, i, nur_jetzt, angepasst, folgen):
                    umgestellt = True
                    (wurzel / a["plan"]).write_text(plan_text(a, schnitt, texte, fokus), encoding="utf-8", newline="\n")
                    _voraus(zugleich.laeuft(), url, wurzel, a, schnitt, texte)
                    break
            if (altes_aussehen(wurzel, a, s, stufen, tests, rot, angepasst)  # Welle S132 (Kit-BL-809), S89 (Kit-BL-620)
                    or datenbank_mitgeben(wurzel, a, s, stufen, rot, ausgabe, angepasst)):
                (wurzel / a["plan"]).write_text(plan_text(a, schnitt, texte, fokus), encoding="utf-8", newline="\n")
                continue
            neu = {d: [f for f in (rot[d] or [""]) if _fall(d, f) not in gesehen
                       and (_fall(d, f) in nur_jetzt or not darf_aendern(a, d))] for d in rot}
            neu = {d: faelle for d, faelle in neu.items() if faelle}
            allein = selbstpruefung.allein_gruen(wurzel, stufen, sorted(neu), angepasst) if neu else []
            faelle = [_fall(d, f) for d in sorted(neu) if d not in allein for f in neu[d]]
            if not faelle:
                break
            teil = _nur_faelle(ausgabe, faelle)
            woran = _FLUECHTIG.sub("", _woran(teil))
            if len(runden) >= VORAB_RUNDEN or woran in runden:
                gesehen.update(faelle)
                # Nennt der Auftrag die Datei, hält es hier nicht an: Dann passt bestand_pruefen den Fall an (Welle S134)
                faelle = [f for f in faelle if not darf_aendern(a, f.split("::")[0])]
                if faelle:
                    offen.append((s, faelle, _woran(teil, VORAB_KERN)))
                meiste = max(meiste, len(runden))
                break
            runden.append(woran)
            fehler = [VORAB.format(faelle=", ".join(faelle), kern=_rot_kern(teil),
                                   gewollt=_gewollt_vorgabe(a["rumpf"]),
                                   quelle=_quelltext(wurzel, faelle, angepasst))
                      + (BIS_DAHIN.format(faelle=", ".join(f for f in faelle if f in nur_jetzt))
                         if nur_jetzt & set(faelle) else "")]
            meldung = abschluss.wiederholung_menschen(anfrage_vorlage(a, wurzel, schnitt, texte[:i], s), texte[i],
                                                     fehler, MODELL)
            with openrouter.sitzung(url, wurzel) as sitzung:
                sitzung.modell(MODELL)
                wert, _ = fragen(url, meldung, lambda t, i=i, s=s, f=faelle: antwort(t, i, s, f), notizen,
                                 f"{a['plan']}#vorab-{s['nr']}")
            text, gewollt = wert or (None, {})
            if gewollt:
                a.setdefault("gewollt", {}).update(gewollt)
                gesehen.update(gewollt)
            if text is not None:
                texte[i] = _richten(a, wurzel, notizen, text, f"vorab-{s['nr']}", texte[:i] + texte[i + 1:])
                nur_jetzt = None
            if wert:
                (wurzel / a["plan"]).write_text(plan_text(a, schnitt, texte, fokus), encoding="utf-8", newline="\n")
        i += not umgestellt
    if not offen:
        return 0, ""
    teile = "; ".join(f"Stufe {s['nr']} ({s['titel']}): {_faelle_mit_grund(faelle, w)}" for s, faelle, w in offen)
    beispiel = offen[0][1][0].split("::")[0]
    nach = "einer Runde" if meiste == 1 else f"bis zu {meiste} Runden"
    return 7, (f"Die Vorlagen machen vorhandene Tests rot, die der Auftrag nicht nennt, auch nach {nach} je Stufe: "
               f"{teile}. Ändert eine Stufe dieses Verhalten mit Absicht, nennt der Auftrag die Testdatei (etwa: "
               f"Geänderte Datei: {beispiel}), und plan passt sie an. {GEAENDERT} Der Plan ist nicht committet: erst "
               f"werkbank.py verwerfen {a['plan']} (Kit-BL-496)")


def _faelle_mit_grund(faelle, woran, hoechstens=6):
    """Die roten Fälle mit ihrem Grund für einen Halt. Sind es viele, steht der Grund vorn: Im Feld nannte die Meldung
    vierundzwanzig Namen, und woran es lag, sah niemand (Welle S134, Kit-BL-815)."""
    grund = f"woran: {woran}" if woran else ""
    if len(faelle) <= hoechstens:
        return ", ".join(faelle) + (f" {STRICH} {grund}" if grund else "")
    dateien = list(dict.fromkeys(f.split("::")[0] for f in faelle))
    return (f"{len(faelle)} Fälle in {len(dateien)} Datei{'en' * (len(dateien) > 1)}" + (f", {grund}" if grund else "")
            + f" {STRICH} {', '.join(faelle[:hoechstens])} und {len(faelle) - hoechstens} weitere")


def _rot_bis(wurzel, stufen, tests, angepasst):
    """Die roten Fälle (Datei::Name) der tests gegen die Vorlagen der stufen."""
    gruen, ausgabe = selbstpruefung.tests_gruen(wurzel, stufen, sorted(tests), angepasst, ganz=True)
    return set() if gruen else {_fall(d, f) for d, faelle in _rote_faelle(ausgabe).items() for f in faelle or [""]}


def nur_bis_spaeter(wurzel, schnitt, texte, i, rot, angepasst):
    """Welle S134 (Kit-BL-814): die Fälle aus rot (je Datei), die am Ende des Plans ohne jede Anpassung grün sind. Rot
    macht sie dann nur, dass eine spätere Stufe noch fehlt. Nach der letzten Stufe gibt es keine."""
    if not rot or i + 1 >= len(schnitt):
        return set()
    return ({_fall(d, f) for d in rot for f in rot[d] or [""]}
            - _rot_bis(wurzel, _stufen(schnitt, texte), set(rot), angepasst))


def _braucht(schnitt, texte, k, m):
    """Ob die Stufe an der Stelle k erst nach der an der Stelle m stehen darf: Beide ändern dieselbe Datei (auch über
    nachzug), oder der Code von k lädt eine, die m anlegt oder ändert. Ein Link auf eine Seite, die es schon gibt, zählt
    nicht, ebenso wenig das Skript in einer Seite: Ob beide zusammenpassen, zeigen die Tests."""
    vorne, hinten = schnitt[m], schnitt[k]
    if {vorne["datei"], *vorne.get("mit", {})} & {hinten["datei"], *hinten.get("mit", {})}:
        return True
    code, name = _CODE.findall(texte[k])[0][2], re.escape(Path(vorne["datei"]).name)
    if vorne["neu"] or not hinten["datei"].endswith((".html", ".css", ".php")):
        return bool(re.search(rf"(?<![\w-]){name}\b", code) or vorne["datei"].endswith(".py") and re.search(
            rf"(?m)^\s*(?:from|import)\s[^\n#]*\b{re.escape(Path(vorne['datei']).stem)}\b", code))
    return hinten["datei"].endswith(".php") and bool(re.search(rf"\b(?:require|include)[^;\n]*(?<![\w-]){name}\b", code))


def _mit_noetigen(schnitt, texte, i, j):
    """Die Stellen, die zusammen vor i rücken, wenn j es tut: j und was es dazwischen braucht (_braucht), in ihrer
    Folge; None, wenn es i selbst braucht."""
    dabei = {j}
    for k in range(j - 1, i - 1, -1):
        if any(_braucht(schnitt, texte, m, k) for m in dabei):
            dabei.add(k)
    return None if i in dabei else sorted(dabei)


def vorziehen(wurzel, a, schnitt, texte, i, nur_jetzt, angepasst, folgen):
    """Welle S134 (Kit-BL-814): Eine Stufe macht alte Fälle rot (nur_jetzt), die am Ende des Plans von selbst grün sind:
    Eine spätere gehört davor. Im Feld nahm Stufe 3 einen Knopf von der Seite, und erst Stufe 6 hörte auf, ihn zu suchen;
    dazwischen startete die Seite nicht. Der Plan hielt zweimal an, und niemand sah, dass nur die Reihenfolge nicht
    stimmte. Hier rückt die spätere Stufe vor, mit der die wenigsten Fälle vorläufig rot sind, samt den Stufen, die sie
    braucht (_mit_noetigen); folgen trägt, was schon versucht ist, damit es endet. Ändert schnitt und texte an Ort und
    Stelle; liefert, ob sie umgestellt sind."""
    am_ende, wahl, grenze = _stufen(schnitt, texte), None, len(nur_jetzt)
    dateien = {f.split("::")[0] for f in nur_jetzt}
    for j in range(i + 1, len(schnitt)):
        vorne = _mit_noetigen(schnitt, texte, i, j)
        folge = [*range(i), *(vorne or ()), *(k for k in range(i, len(schnitt)) if k not in (vorne or ()))]
        neu, neue_texte = [schnitt[k] for k in folge], [texte[k] for k in folge]
        if vorne is None or tuple(s["datei"] for s in neu) in folgen:
            continue
        bis = i + len(vorne)
        rot = nur_jetzt & _rot_bis(wurzel, _stufen(neu[:bis + 1], neue_texte), dateien, angepasst)
        if len(rot) >= grenze:
            continue
        # Was vorgerückt ist, steht jetzt ohne die Stufen dazwischen da: Was ist dort vorläufig rot?
        allein = _rot_bis(wurzel, _stufen(neu[:bis], neue_texte),
                          dateien.union(*(bestand_tests(wurzel, a, schnitt, schnitt[k]["nr"]) for k in vorne)), angepasst)
        if allein:
            allein -= _rot_bis(wurzel, am_ende, {f.split("::")[0] for f in allein}, angepasst)
        if len(rot | allein) < grenze:
            wahl, grenze = folge, len(rot | allein)
            if not grenze:
                break
    if wahl is None:
        return False
    vorne, davor = [schnitt[k]["datei"] for k in wahl[i:wahl.index(i)]], schnitt[i]["datei"]
    print(f"werkbank: plan: {' und '.join(vorne)} vor {davor}: Sonst wären dazwischen alte Tests rot, die am Ende grün "
          "sind (Kit-BL-814)", file=sys.stderr, flush=True)
    a.setdefault("umgestellt", []).append((" und ".join(vorne), davor))
    if "app_texte" in a:  # siehe app_nachsehen: je Stelle der Text
        a["app_texte"] = {wahl.index(k): text for k, text in a["app_texte"].items()}
    texte[:] = [texte[k] for k in wahl]
    schnitt[:] = _neu_nummerieren([schnitt[k] for k in wahl])
    folgen.add(tuple(s["datei"] for s in schnitt))
    return True


def umgestellt_annahme(paare):
    """Die Annahme im Plan, wenn vorziehen Stufen umstellte."""
    was = "; ".join(f"{vorne} vor {davor}" for vorne, davor in dict.fromkeys(paare))
    return (f"- Die Stufen stehen in einer anderen Reihenfolge als im ersten Entwurf: {was}. Sonst wäre das Programm "
            "dazwischen kaputt gewesen (Kit-BL-814).\n")


def plan_text(a, schnitt, texte, fokus):
    """Der Plan: Kopf aus dem Auftrag (Plan, Typ, Auftrag, Vorbild) mit Stufen 1 bis n, RALPH_CAP=n und
    BUDGET_EMPFEHLUNG_USD=0, dann der Rumpf des Auftrags; je Stufe die Überschrift, ihr Text, die Verifikation und
    der Zaun bauauftrag (neu oder aendern, bei aendern je Name aus dem Text der Stufe nach zaun_namen eine Zeile
    funktion (K33), abnahme nach abnahme_pfad, dazu je Ziel in abnahme_dazu der Stufe eine Zeile abnahme, Welle S27);
    dann die Zeilen des Fokus im Zaun fokus und die Annahme, wer den Plan schrieb, mit Karten des Wissens auch die,
    welche je Stufe (Welle S9a). Entfiel eine Stufe (a["entfallen"], ueberfluessige_zusammenlegen), sagt das eine
    Annahme (Welle S38, Kit-BL-474), ebenso je Fall eines alten Tests, den die Schnittstelle ändert (a["gewollt"],
    Welle S90, Kit-BL-634), und wie viele zum alten Aussehen entfielen (a["abgeloest"], auch unter bewusst: im Fokus;
    Welle S132, Kit-BL-809). Fällt etwas weg, steht die Stufe, die es löscht, am Ende (a["weg"], wegfall.planen; Welle
    S134, Kit-BL-813)."""
    fort = a["weg"] if (a.get("weg") or {}).get("weg") else None
    k, n = a["kopf"], len(schnitt) + bool(fort)
    _m = re.search(r"Kaskade (\d+)", k["Plan"])
    kaskade = int(_m.group(1)) if _m else n
    teile = [f"# {k['Plan']}\n\n**Plan:** {k['Plan']}\n**Typ:** {k['Typ']}\n**Stufen:** 1\u2013{n}\n"
             f"**Auftrag:** {k['Auftrag']}\n**Vorbild:** {k['Vorbild']}\nRALPH_CAP={n}\nBUDGET_EMPFEHLUNG_USD=0\n\n"
             f"---\n\n{a['rumpf']}\n\n---\n\n"]
    for s, text in zip(schnitt, texte):
        zaun = f"{'neu' if s['neu'] else 'aendern'}: {s['datei']}\n"
        if not s["neu"] and not s.get("start"):  # Welle S106 (Kit-BL-725): eine Anweisung steht hinter keinem Namen
            zaun += "".join(f"funktion: {name}\n" for name in zaun_namen(text, *_s(a.get("sprache", PY))))
        dazu = "".join(f"abnahme: {ziel}\n" for ziel in s.get("abnahme_dazu", ()))
        dazu += "".join(f"bestand: {ziel}\n" for ziel in s.get("bestand", ()))  # Welle S29 (Kit-BL-453)
        teile.append(f"## Stufe {s['nr']} {STRICH} {s['titel']}\n\n{text}\n\n**Verifikation:** die Abnahmetests.\n\n"
                     f"{ZAUN}bauauftrag\n{zaun}abnahme: {abnahme_pfad(kaskade, s['nr'])}\n{dazu}{ZAUN}\n\n")
    if fort:
        teile.append(wegfall.im_plan(fort, abnahme_pfad(kaskade, fort["nr"])))
    abgeloest = [f"bewusst: {abgeloest_satz(a['abgeloest'])}"] if a.get("abgeloest") else []  # Welle S132 (Kit-BL-809)
    abgeloest += wegfall.bewusst(a)
    teile.append(f"---\n\n## Red-Team-Fokus {STRICH} welche bestehenden Verträge berührt das Neue?\n\n{ZAUN}fokus\n"
                 + "\n".join([*fokus, *abgeloest]) + f"\n{ZAUN}\n\n## Annahmen\n\n- Geschrieben von werkbank.py plan mit "
                 f"{_GESCHRIEBEN_VON.get('modell') or MODELL} aus "
                 f"{a['pfad']}; die Abnahmetests schreibt danach der Testschreiber mit demselben Modell.\n")
    teile.append(_wissen_annahme(a, schnitt))
    if a.get("entwurf"):
        teile.append(f"- Das Aussehen stand nicht im Auftrag, er nannte nur den Entwurf: Es kommt aus {a['entwurf']} "
                     "(Kit-BL-816).\n")
    if a.get("wortlaut"):
        teile.append(wortlaut_annahme(a["wortlaut"]))
    if a.get("fokus_grund"):
        teile.append(fokus_annahme(a["fokus_grund"]))
    if any(s.get("mit") for s in schnitt):
        teile.append(nachzug_annahme(schnitt))
    if a.get("umgestellt"):
        teile.append(umgestellt_annahme(a["umgestellt"]))
    if a.get("entfallen"):
        teile.append(entfallen_annahme(a["entfallen"], a.get("ungesehen")))
    if a.get("gewollt"):
        teile.append(gewollt_annahme(a["gewollt"]))
    if a.get("abgeloest"):
        teile.append(f"- {abgeloest_satz(a['abgeloest'])} (Kit-BL-809).\n")
    teile.append(wegfall.annahmen(a))
    if a.get("angeglichen"):
        teile.append(aufrufe.annahme(a["angeglichen"]))
    if a.get("app_vorab"):
        teile.append(app_annahme(*a["app_vorab"], a.get("sprache", PY).name))
    return "".join(teile)


def ungesehen_satz(ungesehen):
    """Welle S98 (Kit-BL-690): was entfallene Stufen am Code noch geändert hätten (Nummer zu Umfang) und kein Test
    sieht; leer ohne eine solche."""
    if not ungesehen:
        return ""
    was = "; ".join(f"Stufe {nr} ({umfang})" for nr, umfang in sorted(ungesehen.items()))
    return (f"Ihre Vorlage änderte am Code noch etwas, das kein Test sieht und das darum nicht gebaut wird: {was}. "
            "Fehlt es danach, gehört es mit einem Satz, den man messen kann, in den nächsten Auftrag (Kit-BL-690).")


def entfallen_annahme(entfallen, ungesehen=None):
    """Welle S38 (Kit-BL-474): die Annahme im Plan, wenn Stufen entfielen. Im Feld (Kaskade 8) legte plan Stufe 2
    zusammen; nur der Bildschirm sagte es, der Plan nannte eine Stufe, wo der Auftrag zwei entschied. Der Berater hielt
    das für einen Fehler des Modells, verwarf den grünen Plan, und zwei weitere Läufe folgten."""
    weg = ", ".join(map(str, sorted(entfallen)))
    stufe = "Stufe" if len(entfallen) == 1 else "Stufen"
    return (f"- {stufe} {weg} entfiel beim Planen: Ihre Abnahmetests waren nach der Stufe davor schon grün und "
            "prüfen jetzt sie (Kit-BL-448). Darum hat der Plan weniger Stufen als der Auftrag; das ist kein Fehler des "
            "Modells (Kit-BL-474)." + (" " + ungesehen_satz(ungesehen) if ungesehen else "") + "\n")


def _wissen_annahme(a, schnitt):
    """Die Zeile der Annahmen mit den Karten des Wissens je Stufe (Welle S9a), wie _wissen sie wählt; leer, wenn die
    Sprache keine Karten hat. Dazu je eine Zeile mit denen aus dem Browser (_browser; Welle S131) und mit denen für die
    deutschen Texte (_deutsch; Welle S130), wenn eine Stufe eine bekommt."""
    sprache = a.get("sprache", PY).name
    dazu = ""
    for wofuer, ordner, waehle in (("aus dem, was der Browser schon mitbringt", wissen.WEB, _browser),
                                   ("für die Texte darin", wissen.DEUTSCH, _deutsch)):
        je = [f"Stufe {s['nr']}: {Path(k.datei).stem}" for s in schnitt for k, _ in waehle(a, s)]
        dazu += f"- Dazu {wofuer} (werkbank.py wissen {ordner} <thema>): {'; '.join(je)}.\n" if je else ""
    if sprache not in wissen.sprachen():
        return dazu
    je = [f"Stufe {s['nr']}: " + (", ".join(Path(k.datei).stem for k, _ in _wissen(a, s)) or "keine") for s in schnitt]
    return f"- Wissen in der Anfrage nach der Vorlage (werkbank.py wissen {sprache} <thema>): {'; '.join(je)}.\n{dazu}"


_GESCHRIEBEN_VON = {}  # Welle S105 (Kit-BL-714): das Modell der letzten guten Antwort; LM Studio kann ein anderes geladen haben


def _zeile(notizen, quelle, versuch, erg, sekunden, fehler, hinweis=""):
    """Eine Zeile im Protokoll unter notizen (art plan): ok ohne Fehler, sonst fehler mit den Fehlern als Grund und
    Exit 6; Token und Zeiten aus erg, ohne erg None. hinweis steht bei ok als Grund da (Welle S102, Kit-BL-586)."""
    if not fehler and getattr(erg, "modell", ""):
        _GESCHRIEBEN_VON["modell"] = erg.modell
    protokoll.anhaengen(notizen, art="plan", quelle=quelle, modell=getattr(erg, "modell", "") or MODELL,
                        ergebnis="fehler" if fehler else "ok", grund="; ".join(fehler) or hinweis,
                        exit=6 if fehler else 0, sekunden=round(sekunden, 2), versuch=versuch,
                        prompt_token=getattr(erg, "prompt_token", None),
                        ausgabe_token=getattr(erg, "ausgabe_token", None),
                        denk_token=getattr(erg, "denk_token", None), einlesen_s=getattr(erg, "einlesen_s", None),
                        erzeugen_s=getattr(erg, "erzeugen_s", None))


def fragen(url, anfrage, lesen, notizen, quelle, denkstufe="medium", sagen=None):
    """Bis zu VERSUCHE Anfragen an MODELL (Denkstufe medium), bis lesen(Antwort) ohne NichtInForm durchgeht; jede
    weitere mit dem vorigen Text und den Fehlern (abschluss.wiederholung_menschen). Eine unbrauchbare Antwort
    (lmrest.AntwortUnbrauchbar) zählt als Versuch; danach gilt DENKSTUFE_KNAPP, wie beim Testschreiber und beim Bau
    (Welle S93, Kit-BL-663). Je Anfrage eine Zeile im Protokoll (_zeile), mit sagen(Wert) als Text, etwa dem Urteil
    einer Runde (Welle S102, Kit-BL-586). Liefert (Wert, Fehler); Wert None, wenn keine Antwort in Form war.
    lmrest.ServerNichtErreichbar wird an den Aufrufer weitergereicht."""
    meldung, fehler = anfrage, []
    for versuch in range(1, VERSUCHE + 1):
        t0, erg, antwort = time.monotonic(), None, ""
        try:
            erg = openrouter.auftrag(url, MODELL, meldung, max_tokens=bauauftrag.max_tokens(meldung, MODELL),
                                 denkstufe=denkstufe)
            antwort = erg.text
            wert = lesen(antwort)
        except lmrest.ServerNichtErreichbar:
            raise
        except lmrest.AntwortUnbrauchbar as e:
            erg, fehler, denkstufe = getattr(e, "ergebnis", None), [f"Antwort unbrauchbar: {e}"], DENKSTUFE_KNAPP
        except NichtInForm as e:
            fehler = [str(e)]
        else:
            _zeile(notizen, quelle, versuch, erg, time.monotonic() - t0, [], sagen(wert) if sagen else "")
            return wert, []
        _zeile(notizen, quelle, versuch, erg, time.monotonic() - t0, fehler)
        meldung = abschluss.wiederholung_menschen(anfrage, antwort, fehler, MODELL)
    return None, fehler


def _ohne_start(schnitt, texte, nr):
    """True, wenn die Stufe nr ein Skript in Bash anlegt oder ändert, ohne einen Startblock anzulegen oder zu ändern
    (Welle S12a): Ihr Code hat keinen Teil START (bashteile.code_namen)."""
    if not schnitt[nr - 1]["datei"].endswith(".sh"):
        return False
    zaeune = _CODE.findall(texte[nr - 1])
    return bool(zaeune) and bashteile.START not in bashteile.code_namen(zaeune[0][2])


def _platzhalter(schnitt, texte, nr):
    """Die Nummer der ersten späteren Stufe, deren Code den Startblock des Skripts ändert, das die Stufe nr in Bash neu
    anlegt (Welle S13a, BL-410): Bis dahin ist der Startblock der Stufe nr ein Platzhalter, den ein neues Skript nach
    den Regeln mitbringt. None, wenn die Stufe kein Skript neu anlegt oder keine spätere seinen Startblock ändert."""
    s = schnitt[nr - 1]
    if not (s["neu"] and s["datei"].endswith(".sh")):
        return None
    for spaeter, text in zip(schnitt[nr:], texte[nr:]):
        zaeune = _CODE.findall(text)
        if spaeter["datei"] == s["datei"] and zaeune and bashteile.START in bashteile.code_namen(zaeune[0][2]):
            return spaeter["nr"]
    return None


def _platzhalter_satz(schnitt, nr, m):
    return (f"Stufe {nr} legt {schnitt[nr - 1]['datei']} neu an, und Stufe {m} ändert danach seinen Startblock; bis "
            "dahin ist er ein Platzhalter.")


def ablauf_hinweis(schnitt, texte, nr):
    """Was der Testschreiber vorab über den Ablauf der Stufe nr wissen muss (Welle S13a, BL-410), ein Satz oder leer:
    Legt sie keinen Startblock an und ändert keinen (_ohne_start, Welle S12a) oder ist ihr Startblock ein Platzhalter
    (_platzhalter), prüft ihr Test nur ihre Funktionen über source."""
    if _ohne_start(schnitt, texte, nr):
        return (f"Stufe {nr} legt keinen Startblock an und ändert keinen: Prüfe nur ihre Funktionen über source, "
                "starte kein Skript als Prozess.")
    m = _platzhalter(schnitt, texte, nr)
    if m is None:
        return ""
    return (f"{_platzhalter_satz(schnitt, nr, m)} Prüfe nur die Funktionen von Stufe {nr} über source, starte kein "
            f"Skript als Prozess; den Ablauf prüft der Test von Stufe {m}.")


def ablauf_fehler(schnitt, texte, nr, test):
    """Der Grund, aus dem der Test der Stufe nr rot ist, ohne dass er läuft (Welle S12a, BL-408): Legt die Stufe in Bash
    keinen Startblock an und ändert keinen (_ohne_start), startet ihr Test kein Skript als Prozess
    (bashteile.prozesse). Den Ablauf prüft der Test der Stufe, die den Startblock anlegt oder ändert; eine spätere
    Stufe, die ihn verdrahtet, bräche sonst diesen Test, wie im dritten Plan in Bash in `Feld J`. Seit Welle S13a
    (BL-410) ebenso, wenn die Stufe das Skript neu anlegt und eine spätere seinen Startblock ändert (_platzhalter):
    Im vierten Plan prüfte der Test von Stufe 1 so einen Platzhalter, und Stufe 4 brach ihn. Leer, wenn es passt."""
    if _ohne_start(schnitt, texte, nr):
        stellen = bashteile.prozesse(test)
        if not stellen:
            return ""
        return (f"Stufe {nr} legt keinen Startblock an und ändert keinen, aber ihr Test startet ein Skript als "
                f"Prozess ({', '.join(stellen)}). Prüfe nur die Funktionen dieser Stufe: das Skript mit source laden "
                "und die Funktion rufen. Den Ablauf prüft der Test der Stufe, die den Startblock anlegt oder ändert; "
                "eine spätere Stufe, die ihn verdrahtet, bräche diesen Test.")
    m = _platzhalter(schnitt, texte, nr)
    stellen = bashteile.prozesse(test) if m is not None else []
    if not stellen:
        return ""
    return (f"{_platzhalter_satz(schnitt, nr, m)} Ihr Test startet aber ein Skript als Prozess "
            f"({', '.join(stellen)}). Prüfe nur die Funktionen dieser Stufe: das Skript mit source laden und die "
            f"Funktion rufen. Den Ablauf prüft der Test von Stufe {m}.")


ROT_ZEICHEN = 800


def _rot_kern(ausgabe):
    """Was der Testschreiber aus einer roten Ausgabe braucht (Welle S12a): die Zeilen mit FAILED, ERROR oder E am
    Anfang, ohne sie die letzten acht Zeilen; mit „ | “ verbunden, höchstens die letzten ROT_ZEICHEN Zeichen."""
    zeilen = [z.strip() for z in ausgabe.strip().split("\n") if z.strip()]
    kern = [z for z in zeilen if z.startswith(("FAILED", "ERROR", "E "))] or zeilen[-8:]
    kurz, gruende = " | ".join(kern)[-ROT_ZEICHEN:], _woran(ausgabe, VORAB_KERN)
    if not gruende or " | E " in f" | {kurz}":
        return kurz
    # Welle S134 (Kit-BL-815): Bei vielen roten Fällen stehen am Ende nur ihre Namen; der Grund geht vor
    return " | ".join([gruende, *(z for z in kern if not z.startswith("E "))])[:ROT_ZEICHEN]


def _woran(ausgabe, zeichen=ROT_ZEICHEN):
    """Woran Tests rot sind (Welle S47, Kit-BL-497): die Zeilen mit E am Anfang aus einer Ausgabe von pytest
    (--tb=short), je ohne doppelte Leerzeichen, mit „ | “ verbunden, höchstens die letzten zeichen Zeichen; ohne
    solche Zeilen leer. Die Zeile FAILED kürzt pytest auf die Breite des Terminals („ - ...“): Im Feld stand im Halt
    nur der Name des Tests, und der Berater baute den Fall zehn Minuten lang von Hand nach. Jeder Grund steht einmal da,
    auch wenn dreißig Fälle ihn teilen (Welle S134, Kit-BL-815)."""
    kern = dict.fromkeys(" ".join(z.split()) for z in ausgabe.split("\n") if z.strip().startswith("E "))
    return " | ".join(z for z in kern if z != "E")[-zeichen:]


def _woran_satz(ausgabe):
    """Der Satz Woran: … für einen Halt (Welle S47, Kit-BL-497); ohne Zeilen mit E leer."""
    woran = _woran(ausgabe, VORAB_KERN)
    return f" Woran: {woran}." if woran else ""


def pruefe_stufe(wurzel, plan, schnitt, texte, nr, test=None):
    """Die Selbstprüfung der Stufe nr (K32): ihr Abnahmetest aus dem Plan (bauauftrag.lies), mit test dieser Text statt
    der Datei, gegen die Vorlagen der Stufen 1 bis nr in einer Wegwerf-Kopie (selbstpruefung.gruen). Liefert (grün,
    Ausgabe, Test). PlanFalsch, wenn bauauftrag.lies die Stufe ablehnt oder der Test fehlt."""
    try:
        abnahme = bauauftrag.lies(Path(wurzel), plan, nr).abnahme[0]
    except bauauftrag.AuftragFalsch as e:
        raise PlanFalsch(f"Stufe {nr}: {e}") from None
    quelle = Path(wurzel) / abnahme.quelle
    if test is None:
        if not quelle.is_file():
            raise PlanFalsch(f"Abnahmetest Stufe {nr} fehlt: {abnahme.quelle}")
        test = quelle.read_text(encoding="utf-8")
    fehler = ablauf_fehler(schnitt, texte, nr, test)
    if fehler:
        return False, fehler, test
    stufen = _stufen(schnitt[:nr], texte)
    gruen, ausgabe = selbstpruefung.gruen(wurzel, stufen, test, abnahme.ziel)
    return gruen, ausgabe, test


def stand_vor(wurzel, schnitt, texte, nr):
    """Die Dateien, wie die Vorlagen der Stufen 1 bis nr-1 sie hinterlassen (Welle S11b, BL-404), je Pfad der Text:
    jede Datei einer früheren Stufe, eingesetzt wie in der Selbstprüfung (bashteile.einsetzen für .sh, sonst
    selbstpruefung.einsetzen) auf den Stand im Repo. So sieht der Testschreiber einer Stufe die Datei, die sie
    ändert, samt den Namen ihrer Quellen; im plan ist noch nichts gebaut. Eine Vorlage, die sich nicht einsetzen
    lässt, fällt weg; das zeigt die Selbstprüfung."""
    stand = {}
    for s, t in zip(schnitt[:nr - 1], texte[:nr - 1]):
        zaeune, datei = _CODE.findall(t), s["datei"]
        if not zaeune:
            continue
        alt = stand.get(datei)
        if alt is None and not s["neu"]:
            pfad = Path(wurzel) / datei
            alt = pfad.read_text(encoding="utf-8") if pfad.is_file() else ""
        setzen = {".sh": bashteile.einsetzen, ".js": jsteile.einsetzen, ".php": phpteile.einsetzen,
                  ".dart": dartteile.einsetzen, ".ps1": pwshteile.einsetzen}.get(Path(datei).suffix,
                                                                                 selbstpruefung.einsetzen)
        if Path(datei).suffix in {e for ganze in wege.GANZE.values() for e in ganze}:  # Welle S75b: als Ganzes
            setzen = selbstpruefung._ganz
        try:
            stand[datei] = selbstpruefung.ohne_tote_importe(
                datei, alt or "", setzen(alt or "", zaeune[0][2], s["neu"]),
                lambda pfad: stand[pfad] if pfad in stand else selbstpruefung.leser(wurzel)(pfad))
        except (selbstpruefung.EinsetzenFalsch, bashteile.TeilFalsch, jsteile.TeilFalsch, phpteile.TeilFalsch,
                dartteile.TeilFalsch, pwshteile.TeilFalsch):
            continue
    return stand


def _gruen_bis(wurzel, plan, schnitt, texte, k, bis, test):
    """(grün, Ausgabe) des Tests der Stufe k (Text test) gegen die Vorlagen der Stufen 1 bis bis, in einer
    Wegwerf-Kopie (selbstpruefung.gruen; Welle S10b)."""
    abnahme = bauauftrag.lies(Path(wurzel), plan, k).abnahme[0]
    stufen = _stufen(schnitt[:bis], texte)
    return selbstpruefung.gruen(wurzel, stufen, test, abnahme.ziel)


def pruefe_frueher(wurzel, plan, schnitt, texte, nr):
    """Die Abnahmetests der Stufen 1 bis nr-1 gegen die Vorlagen bis nr (Welle S10b, BL-399): (k, Ausgabe, Test) des
    ersten, der rot ist; None, wenn alle grün sind. Eine Stufe ohne Abnahmetest oder ohne seine Datei zählt nicht.
    So zeigt sich vor dem Bau, wenn eine spätere Stufe den Vertrag einer früheren bricht — im ersten Plan in Bash in
    `Feld J` liefen die Tests der Stufen 1 bis 3 erst gegen Stufe 4 rot."""
    for k in range(1, nr):
        try:
            abnahme = bauauftrag.lies(Path(wurzel), plan, k).abnahme
        except bauauftrag.AuftragFalsch:
            continue
        quelle = Path(wurzel) / abnahme[0].quelle if abnahme else None
        if quelle is None or not quelle.is_file():
            continue
        test = quelle.read_text(encoding="utf-8")
        gruen, ausgabe = _gruen_bis(wurzel, plan, schnitt, texte, k, nr, test)
        if not gruen:
            return k, ausgabe, test
    return None


def selbst(wurzel, a, url, notizen, schnitt, texte, fokus, s, rest):
    """Die Selbstprüfung der Stufe s mit den Runden, die sie noch hat (rest, je Nummer; K32): Ist ihr Test gegen die
    Vorlagen rot (pruefe_stufe), fragt eine Runde unter einer Sitzung mit MODELL nach dem Urteil (anfrage_runde,
    runde_lesen über fragen). Bei Vorlage ersetzt der neue Text den alten, und der Plan wird neu geschrieben
    (plan_text); bei Test schreibt abnahmetest.abnahme_lokal den Test mit MODELL neu, mit Grund, altem Test und roter
    Ausgabe als Zusatz und der Prüfung, dass er gegen die Vorlagen grün ist; gelingt das nicht, steht der alte Test
    wieder da. Jede Runde zählt, auch eine ohne Antwort in Form. Liefert (Code, Grund): 0 grün; 6 rot und keine Runde
    mehr, Grund rot nach den Runden und die letzte Zeile der Ausgabe mit FAILED oder ERROR am Anfang, sonst ihre
    letzte Zeile; sonst der Code des Testschreibers außer 6 und 7. texte ändert sich an Ort und Stelle; PlanFalsch,
    wenn der Testschreiber die Stufe ablehnt. Erklärt ablauf_fehler den roten Test (Welle S13a, BL-410), fragt keine
    Runde: Das Urteil ist Test, der Grund ist dessen Satz, und die Runde zählt. Stürzt die App ab, während der Test sie
    bedient (selbstpruefung.abstuerze; Welle S93, Kit-BL-661), ist das Urteil Vorlage, die erste Runde dafür kommt
    dazu, und ein neuer Test, der nur daran scheitert, gilt. Fand der Testschreiber in einer Runde keinen Test, der
    grün wird, sagt die nächste das (SCHON_VERSUCHT): Dieselbe Frage bekäme sonst dieselbe Antwort. Ist danach der Test
    einer früheren Stufe rot, ist das ein anderer Fehler: Was der eigene Test an Runden verbrauchte, kommt dafür einmal
    zurück (eigene; Welle S106, Kit-BL-727). In der Probe war beides der Fall, und plan warf nach neun Minuten den
    ganzen Entwurf weg."""
    i, wurzel, dazu, versucht, eigene = s["nr"] - 1, Path(wurzel), False, "", 0
    while True:
        gruen, ausgabe, test = pruefe_stufe(wurzel, a["plan"], schnitt, texte, s["nr"])
        frueher = pruefe_frueher(wurzel, a["plan"], schnitt, texte, s["nr"]) if gruen else None
        if gruen and frueher is None:
            return 0, ""
        k = s["nr"] if frueher is None else frueher[0]
        if frueher is not None:
            ausgabe, test = frueher[1], frueher[2]
            rest[s["nr"]], eigene = rest[s["nr"]] + (eigene or 0), None  # None: nur einmal
        absturz = selbstpruefung.abstuerze(ausgabe)[0]
        if rest[s["nr"]] <= 0 and (dazu or not absturz):
            zeilen = [z for z in ausgabe.strip().split("\n") if z.strip()] or ["rot"]
            zeile = next((z for z in reversed(zeilen) if z.startswith(("FAILED", "ERROR"))), zeilen[-1])
            wo = "" if frueher is None else f" (der Test von Stufe {k})"
            # Welle S47 (Kit-BL-497): Kürzt pytest die Zeile („ - ...“), sagt der Kern der Ausgabe, woran
            woran = _woran(ausgabe, VORAB_KERN) if zeile.rstrip().endswith("...") or len(zeile) > 200 else ""
            return 6, f"rot nach den Runden{wo}: {zeile[:200]}" + (f"; woran: {woran}" if woran else "")
        if absturz and not dazu:
            dazu = True
        else:
            rest[s["nr"]] -= 1
            eigene = eigene if eigene is None else eigene + 1
        # Welle S13a (BL-410): einen Grund, den das Programm selbst erkennt, urteilt keine Runde; im vierten Plan in
        # Bash schrieben zwei Runden die falsche Seite neu
        mechanisch = ablauf_fehler(schnitt, texte, k, test)
        if mechanisch:
            antwort = ("Test", mechanisch, None)
        else:
            anfrage = (anfrage_runde(a, wurzel, schnitt, texte, s, test, ausgabe) if frueher is None
                       else anfrage_runde_frueher(a, wurzel, schnitt, texte, s, k, test, ausgabe)) + versucht
            sp = _fuer(a.get("sprache", PY), s)  # Welle S75b: eine Seite oder ein Stil mit ihrem Zaun
            with openrouter.sitzung(url, wurzel) as sitzung:
                sitzung.modell(MODELL)
                def runde(t, sp=sp):
                    gelesen = runde_lesen(t, s["neu"], *_s(sp))
                    if absturz and gelesen[0] == "Test":
                        raise NichtInForm(NIE_DER_TEST)
                    mit_tabellen(wurzel, a, schnitt, texte, s, gelesen[2])  # Welle S90 (Kit-BL-626)
                    return gelesen
                antwort, _ = fragen(url, anfrage, runde, notizen, f"{a['plan']}#runde-{s['nr']}",
                                    sagen=lambda g: f"Urteil {g[0]}: {' '.join(str(g[1]).split())[:200]}")
        if antwort is None:
            continue
        urteil, grund, vorlage = antwort
        if urteil == "Vorlage":
            texte[i] = _richten(a, wurzel, notizen, vorlage, f"runde-{s['nr']}", texte[:i] + texte[i + 1:])
            (wurzel / a["plan"]).write_text(plan_text(a, schnitt, texte, fokus), encoding="utf-8", newline="\n")
            continue
        quelle = wurzel / bauauftrag.lies(wurzel, a["plan"], k).abnahme[0].quelle
        rote = []  # woran der letzte neue Test scheiterte
        if frueher is None:
            zusatz = (f"=== DER ALTE TEST WAR FALSCH ===\nGrund: {grund}\n\n{bauauftrag.umzaeunen(test, 'python')}\n"
                      f"=== ROT GEGEN DIE VORLAGEN ===\n{bauauftrag.umzaeunen(ausgabe, 'text')}\n")

            def pruefen(t):
                # Welle S12a: mit dem Kern der roten Ausgabe, sonst rät der Testschreiber
                gruen, rot, _ = pruefe_stufe(wurzel, a["plan"], schnitt, texte, s["nr"], t)
                gilt = gruen or selbstpruefung.abstuerze(rot)[1]
                rote[:] = [] if gilt else [f"gegen die Vorlagen rot: {_rot_kern(rot)}"]
                return list(rote)
        else:
            hinweis = ablauf_hinweis(schnitt, texte, k)  # Welle S12a, seit S13a auch für einen Platzhalter
            zusatz = (f"=== DER TEST IST GEGEN EINE SPÄTERE STUFE ROT ===\nGrund: {grund}\nStufe {s['nr']} ändert, "
                      f"worauf dieser Test baut. Schreib ihn so, dass er prüft, was Stufe {k} zusagt, und auch gegen "
                      f"die Vorlagen bis Stufe {s['nr']} grün ist."
                      + (f" {hinweis}" if hinweis else "")
                      + f"\n\n{bauauftrag.umzaeunen(test, 'python')}\n"
                      f"=== ROT GEGEN DIE VORLAGEN BIS STUFE {s['nr']} ===\n{bauauftrag.umzaeunen(ausgabe, 'text')}\n")

            def pruefen(t):
                gruen, rot, _ = pruefe_stufe(wurzel, a["plan"], schnitt, texte, k, t)
                if gruen:
                    gruen, rot = _gruen_bis(wurzel, a["plan"], schnitt, texte, k, s["nr"], t)
                gilt = gruen or selbstpruefung.abstuerze(rot)[1]
                rote[:] = [] if gilt else [f"gegen die Vorlagen bis Stufe {s['nr']} rot: {_rot_kern(rot)}"]
                return list(rote)
        quelle.unlink()
        try:
            erg = abnahmetest.abnahme_lokal(wurzel, a["plan"], k, zusatz=zusatz, modell=MODELL, pruefen=pruefen,
                                            stand=stand_vor(wurzel, schnitt, texte, k))
        except bauauftrag.AuftragFalsch as e:
            quelle.write_text(test, encoding="utf-8", newline="\n")
            raise PlanFalsch(f"Abnahmetest Stufe {k}: {e}") from None
        versucht = ""
        if erg["code"] != 0:
            quelle.write_text(test, encoding="utf-8", newline="\n")
            versucht = SCHON_VERSUCHT.format(grund=grund, rot="; ".join(rote or erg["fehler"]))
        if erg["code"] not in (0, 6, 7):
            return erg["code"], f"Testschreiber Code {erg['code']}: {'; '.join(erg['fehler'])}"


_DEFINIERT = re.compile(r"(?:\bfunction|\bdef)\s+&?\s*([A-Za-z_]\w*)\s*\(")


def _bekannte_namen(wurzel, sprache=PY):
    """Welle S87 (Kit-BL-612): die Namen, die _richten nie anfasst: jedes Wort im heutigen Code unter dem
    Produktivordner und die Funktionen, die die Sprache mitbringt (PHP: phpteile.eingebaute, Python: builtins, Flutter:
    dartteile.eingebaute)."""
    import builtins
    namen_ = set(dir(builtins)) if sprache.name == "python" else set()
    if sprache.name == "php":
        namen_ |= phpteile.eingebaute()
    if sprache.name == "flutter":  # Welle S92 (Kit-BL-396)
        namen_ |= dartteile.eingebaute()
    src = Path(wurzel) / kitpfade.produktivcode()
    if src.is_dir():
        for p in src.rglob("*"):
            if p.is_file() and p.suffix in (".py", ".sh", ".js", ".mjs", ".php", ".dart", ".ps1", ".html", ".css"):
                try:
                    namen_.update(re.findall(r"[A-Za-z_]\w*", p.read_text(encoding="utf-8", errors="replace")))
                except OSError:
                    continue
    return frozenset(namen_)


def _anderes_ding(name, namen_):
    """Welle S92 (Kit-BL-396): ob name in Dart etwas anderes ist als der Name der Schnittstelle, dem er nahekommt: Mit _
    vorn gehört er nur seiner Datei, groß geschrieben ist er eine Klasse, klein eine Funktion. _laden neben laden und
    Zettel neben zettel sind keine Schreibfehler."""
    ziel = selbstpruefung.naechster_name(name, namen_)
    return ziel is not None and any(f(name) != f(ziel) for f in (lambda n: n[:1] == "_", lambda n: n[:1].isupper()))


_IM_CODEWORT = re.compile(r"`[^`\n]+`")
_GROSSER_NAME = re.compile(r"(?<![A-Za-z0-9_])[A-Z][A-Z0-9_]{2,}(?![A-Za-z0-9_])")


def _variablen_richten(a, wurzel, text):
    """Welle S116 (Kit-BL-743): (Text, {falsch: richtig}) mit den Umgebungsvariablen, wie der Auftrag sie nennt. Im Feld
    stand dort `NOTIZ_DATEN`, und das Skript las S54_NOTIZ_DATEN: Die Vorgabe verlangt das Präfix des Projekts. Kein
    Test merkte es, denn sie setzten den falschen Namen mit. Gerichtet wird nur ein Name aus Präfix und einem, der im
    Auftrag in Backticks steht."""
    genannt = {n for c in _IM_CODEWORT.findall(a.get("rumpf", "")) for n in _GROSSER_NAME.findall(c)}
    tausch = {}
    for vorn in (wissen.praefix(wurzel), wissen.BEISPIEL_PRAEFIX):
        for n in sorted(genannt):
            if vorn + n not in genannt:
                neu = re.sub(rf"(?<![A-Za-z0-9_]){re.escape(vorn + n)}(?![A-Za-z0-9_])", n, text)
                if neu != text:
                    text, tausch[vorn + n] = neu, n
    return text, tausch


def _richten(a, wurzel, notizen, text, wo, andere=()):
    """Der Text einer Stufe, wie die Schnittstelle ihn verlangt: die Umgebungsvariablen (_variablen_richten, Welle S116),
    dann die Namen der Funktionen (_funktionen_richten, Welle S87). Je Tausch eine Zeile im Protokoll unter wo."""
    if text:
        text, tausch = _variablen_richten(a, wurzel, text)
        if tausch:
            protokoll.anhaengen(notizen, art="plan", quelle=f"{a['plan']}#{wo}", ergebnis="ok", exit=0,
                                grund="Umgebungsvariable wie im Auftrag (Kit-BL-743): "
                                      + ", ".join(f"{m} zu {n}" for m, n in sorted(tausch.items())))
    return _funktionen_richten(a, wurzel, notizen, text, wo, andere)


def _funktionen_richten(a, wurzel, notizen, text, wo, andere=()):
    """Welle S87 (Kit-BL-612): der Text einer Stufe mit den Namen der Funktionen aus der Schnittstelle
    (selbstpruefung.namen_richten), nie mit einem Namen aus _bekannte_namen oder einem, den eine der anderen Stufen
    definiert. Je Tausch eine Zeile im Protokoll unter wo. a hält die Namen der Schnittstelle und die bekannten."""
    if "_namen" not in a:
        a["_namen"] = selbstpruefung.namen(a.get("rumpf", ""))
        a["_bekannt"] = _bekannte_namen(wurzel, a.get("sprache", PY)) if a["_namen"] else frozenset()
    if not a["_namen"] or text is None:
        return text
    name = a.get("sprache", PY).name
    # In Dart steht vor dem Namen einer Funktion ihr Typ, kein Wort wie def: Dort zählt jedes Wort der anderen Stufen
    muster = _DEFINIERT if name != "flutter" else re.compile(r"[A-Za-z_]\w*")
    fremd = {n for x in andere if x for n in muster.findall(x)} - a["_namen"]
    if name == "flutter":
        fremd |= {n for n in set(muster.findall(text)) if _anderes_ding(n, a["_namen"])}
    # Python, JS, Bash: noch nicht
    maske = {"php": phpteile.maske_code, "flutter": dartteile.maske_code}.get(name)
    text, tausch = selbstpruefung.namen_richten(text, a["_namen"], a["_bekannt"] | fremd, maske, name == "flutter")
    if tausch:
        protokoll.anhaengen(notizen, art="plan", quelle=f"{a['plan']}#{wo}", ergebnis="ok", exit=0,
                            grund="Namen wie in der Schnittstelle (Kit-BL-612): "
                                  + ", ".join(f"{m} zu {n}" for m, n in sorted(tausch.items())))
    return text


def _schnitt_richten(a, wurzel, notizen, schnitt):
    """Welle S87 (Kit-BL-612): Im Schnitt jeder Name unter funktion:, der einen Namen der Schnittstelle knapp verfehlt
    (selbstpruefung.naechster_name), und derselbe Name vor einer Klammer in Titel und inhalt, mit dem Namen der
    Schnittstelle; nicht, wenn eine Stufe ihn schon nennt oder er im heutigen Code steht. Ohne Klammer bleibt ein Wort
    stehen: Es kann der Name einer Tabelle sein."""
    _richten(a, wurzel, notizen, "", "schnitt")  # füllt a["_namen"] und a["_bekannt"]
    genannt = {f for s in schnitt for f in s.get("funktionen") or []}
    tausch = {}
    for s in schnitt:
        for f in s.get("funktionen") or []:
            n = None if f in a["_bekannt"] else selbstpruefung.naechster_name(f, a["_namen"])
            if a.get("sprache", PY).name == "flutter" and _anderes_ding(f, a["_namen"]):
                continue
            if n and n not in genannt:
                tausch[f] = n
    if not tausch:
        return
    for s in schnitt:
        s["funktionen"] = [tausch.get(f, f) for f in s.get("funktionen") or []]
        for feld in ("titel", "inhalt"):
            for m, n in tausch.items():
                s[feld] = re.sub(rf"(?<![\w$]){re.escape(m)}(?=\()", n, s.get(feld) or "")
    protokoll.anhaengen(notizen, art="plan", quelle=f"{a['plan']}#schnitt", ergebnis="ok", exit=0,
                        grund="Namen wie in der Schnittstelle (Kit-BL-612): "
                              + ", ".join(f"{m} zu {n}" for m, n in sorted(tausch.items())))


def wortlaut_fehler(stueck, code, sprache=PY):
    """Der Fehler zu einem Stück aus der Schnittstelle, das in keiner Vorlage steht (K34, Entscheid des Owners): das Stück,
    dann die Zeichenkette aus code, die ihm am nächsten kommt (selbstpruefung.naechste), ohne Zeichenkette der Satz,
    dass die Vorlage keine hat, dann die Bitte, das Stück als eine zusammenhängende Zeichenkette zu schreiben."""
    kette = selbstpruefung.naechste(stueck, code, *(s.name for s in _s(sprache)))
    naechste = (f"Am nächsten kommt deine Zeichenkette \u201e{kette}\u201c." if kette is not None
                else "Deine Vorlage hat keine Zeichenkette.")
    platz = (" Jeder Platzhalter darin, {…} oder <…>, steht für einen Wert, etwa in einer f-Zeichenkette; der Text "
             "drumherum steht Zeichen für Zeichen da." if selbstpruefung.PLATZHALTER.search(stueck) else "")
    if sprache.name == "pwsh" and stueck.endswith(":"):
        platz += " Ist es eine Frage von Read-Host, steht sie dort ohne den Doppelpunkt: Den setzt PowerShell."
    return (f"Text aus der Schnittstelle fehlt Zeichen für Zeichen: \u201e{stueck}\u201c. {naechste} Schreib das "
            f"Stück als eine zusammenhängende Zeichenkette, nicht aus Teilen zusammengesetzt.{platz}")  # S72


# Welle S69 (Kit-BL-565): Im Feld hielt plan zweimal an Texten in „…“, die der Auftrag zitierte, weil sie bleiben, wie
# sie sind: Sie stehen in Funktionen, die keine Stufe ändert, und darum in keiner Vorlage. Der Berater nahm die
# Anführungszeichen weg, und der dritte Lauf war grün; zwei Läufe und rund 35 Minuten gingen dafür hin.
def _ohne_namen(text, namen):
    """Python-Text, in dem die Knoten oberster Ebene mit diesen Namen (Funktionen, Klassen, Zuweisungen) leer sind,
    Zeile für Zeile, damit der Rest Python bleibt; None, wenn er kein Python ist."""
    text = text.replace("\r\n", "\n").lstrip(chr(0xFEFF))
    try:
        baum = ast.parse(text)
    except SyntaxError:
        return None
    zeilen = text.split("\n")
    for knoten in baum.body:
        ziele = {z.id for z in getattr(knoten, "targets", []) if isinstance(z, ast.Name)}
        if getattr(knoten, "name", None) in namen or ziele & set(namen):
            anfang = min([knoten.lineno] + [d.lineno for d in getattr(knoten, "decorator_list", [])])
            for i in range(anfang - 1, knoten.end_lineno):
                zeilen[i] = ""
    return "\n".join(zeilen)


def _datei_liste(s):
    """Die Dateien einer Stufe als Liste von Pfaden mit / (Welle S87, Kit-BL-608): Nach schnitt_lesen ist datei ein
    Text, in den Tests von S69 eine Liste. unberuehrter_code las den Text bis dahin Zeichen für Zeichen und nahm so im
    Feld nie eine Datei heraus, die eine Stufe ersetzt."""
    d = s.get("datei") or []
    return [Path(x).as_posix() for x in ([d] if isinstance(d, str) else d)]


def unberuehrter_code(wurzel, schnitt, sprache=PY):
    """Der heutige Produktivcode ohne das, was eine Stufe ersetzt (Welle S69, Kit-BL-565): je Datei unter dem
    Produktivordner ihr Code ohne die Funktionen, die eine Stufe in ihr ändert; eine Datei, die eine Stufe ohne
    funktion: ändert, fällt ganz weg, eine neue gibt es noch nicht. Liste der Texte, leer ohne Produktivordner."""
    wurzel = Path(wurzel)
    ersetzt, ganz = {}, set(getattr(schnitt, "weg", ()))  # was wegfällt, zählt nicht (Welle S134, Kit-BL-813)
    for s in schnitt:
        for d in _datei_liste(s):  # Welle S87 (Kit-BL-608): bis dahin Zeichen für Zeichen
            if s.get("funktionen"):
                ersetzt.setdefault(d, set()).update(s["funktionen"])
            else:
                ganz.add(d)
    src, codes = wurzel / kitpfade.produktivcode(), []
    if not src.is_dir():
        return codes
    for p in sorted(p for e in _endungen(sprache) for p in src.rglob(f"*{e}")):
        rel = p.relative_to(wurzel).as_posix()
        if rel in ganz:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if sprache.name == "python":
            rest = _ohne_namen(text, ersetzt.get(rel, set()))
        elif p.suffix != sprache.endung:  # Welle S75b: eine Seite oder ein Stil als eine Zeichenkette
            rest = json.dumps(text, ensure_ascii=False) + ";\n"
        elif sprache.name == "js":
            zeilen = jsteile._rest(text, ersetzt.get(rel, set()))
            rest = None if zeilen is None else "\n".join(zeilen)
        elif sprache.name in ("php", "flutter", "pwsh"):  # Welle S84a (Kit-BL-582), S92 (Kit-BL-396), S111
            modul = {"php": phpteile, "flutter": dartteile, "pwsh": pwshteile}[sprache.name]
            zeilen = modul._rest(text, ersetzt.get(rel, set()))
            rest = None if zeilen is None else "\n".join(zeilen)
        else:
            zeilen = bashteile._rest(text, ersetzt.get(rel, set()))
            rest = None if zeilen is None else "\n".join(zeilen)
        if rest:
            codes.append(rest)
    return codes


_PLATZ = selbstpruefung.PLATZHALTER  # seit Welle S72 (Kit-BL-572) auch {…}


def _muster(code, sprache=PY):
    """Jede Zeichenkette des Codes als Muster (selbstpruefung.muster, bis Welle S72 hier): jeder Wert darin als <>.
    So steht „Rang <i>. <name>: <p> Punkte“ in f"Rang {i}. {name}: {p} Punkte" (Welle S69, Kit-BL-565)."""
    return selbstpruefung.muster(code, sprache.name)


def offene_stuecke(stuecke, wurzel, schnitt, sprache=PY):
    """Die Stücke aus selbstpruefung.wortlaut, die nicht schon im unberührten Code stehen (unberuehrter_code): Ein Text,
    der bleibt, wie er ist, muss in keiner Vorlage stehen (Welle S69, Kit-BL-565). Verglichen wird mit _muster, jeder
    Platzhalter im Stück als <> (selbstpruefung.mit_platz: <…>, seit Welle S72 auch {…}, Kit-BL-572); ein zitat steht
    auch da, wenn es wörtlich im Muster steht, etwa mit <…> als Text."""
    codes = unberuehrter_code(wurzel, schnitt, sprache) if stuecke else []
    if not codes:
        return stuecke
    muster = [" ".join(m.split()) for m in selbstpruefung.gelesen([m for c in codes for m in _muster(c, sprache)])]
    offen = []
    for st in stuecke:
        art, text = st
        gesucht = {selbstpruefung.mit_platz(text), " ".join(text.split())} if art == "zitat" else {text}
        if not any(g in m for g in gesucht for m in muster):
            offen.append(st)
    return offen


def _stufe_fuer(stueck, i, datei_von, schnitt, texte, sprache=PY):
    """Die Stufe ab 0, die nach einem fehlenden Stück gefragt wird (Welle S87, Kit-BL-607): Nennt sein Punkt der
    Schnittstelle eine Datei (selbstpruefung.dateien), die eine Stufe schreibt, eine dieser Stufen: i, wenn es eine
    ist, sonst die mit der ähnlichsten Zeichenkette wie in selbstpruefung.fehlende, bei Gleichstand die erste. Sonst
    i wie bisher. Im Feld (Kaskade 2) fragte plan die Stufe mit dem Stil nach einem Text der Seite, weil eine Klasse
    dort ihm glich."""
    wer = [k for k, s in enumerate(schnitt) if set(_datei_liste(s)) & (datei_von.get(stueck) or set())]
    if not wer or i in wer:
        return i

    def ketten(text):
        try:
            return selbstpruefung._zeichenketten(_code_der_vorlage(text), sprache.name)
        except IndexError:  # ein Text ohne Zaun
            return []

    werte = [max((selbstpruefung._aehnlich(stueck, " ".join(z.split())) for z in ketten(texte[k])), default=0.0)
             if k < len(texte) else 0.0 for k in wer]
    return wer[werte.index(max(werte))]


NUR_BEISPIEL = ("Ist einer dieser Texte nur ein Beispiel für Daten, die der Mensch eingibt, oder setzt dein Code ihn "
                "schon aus Werten zusammen, lass ihn weg und gib die Vorlage so aus, wie sie war.")


def seite_vor_dem_skript(schnitt, texte, s):
    """Welle S105 (Kit-BL-714): Die Seite kommt vor dem Modul, das sie lädt. Ihr Test rief es trotzdem und las sogar die
    Datei; das Urteil warf ihn eine Runde später weg. Der Abschnitt nennt je Modul der Seite, das erst eine spätere
    Stufe anlegt, diese Stufe. Gibt es die Module schon und ändert eine spätere Stufe den Code, sagt er, dass der Test
    nur prüft, was in der Seite selbst steht (Welle S106, Kit-BL-727): In der zweiten Kaskade verlangte er eine leere
    Liste, und die nächste Stufe schrieb „Noch keine gewonnenen Spiele.“ hinein. Sonst leer."""
    if not s["datei"].endswith(".html"):
        return ""
    spaeter = {x["datei"]: x["nr"] for x in schnitt if x["neu"] and x["nr"] > s["nr"]}
    ordner = posixpath.dirname(s["datei"])
    ziele = [posixpath.normpath(posixpath.join(ordner, m)) for m in abnahmetest.SKRIPT_DER_SEITE.findall(texte[s["nr"] - 1])]
    offen = [f"{z} (Stufe {spaeter[z]})" for z in dict.fromkeys(ziele) if z in spaeter]
    danach = [f"Stufe {x['nr']} ({x['datei']})" for x in schnitt if x["nr"] > s["nr"] and x["datei"].endswith(".js")]
    if not offen and ziele and danach:
        return (f"=== DIE SEITE ===\nWas die geladene Seite zeigt, ändert danach noch: {', '.join(danach)}. Dieser "
                f"Test läuft bis zum Ende mit, also prüft er nur, was in {s['datei']} selbst steht, mit "
                f"im_seite(\"{s['datei']}\", module=False): Überschriften, Felder, Knöpfe und jede Stelle, die der "
                "Code füllt, an ihrer id. Was dort erscheint, und auch, dass dort noch nichts steht, prüft der Test der "
                "späteren Stufe.\n\n")
    if not offen:
        return ""
    return (f"=== DIE SEITE ===\nNoch nicht da, eine spätere Stufe legt es an: {', '.join(offen)}. Der Test liest es nicht "
            f"und schickt keine Ereignisse: im_seite(\"{s['datei']}\", module=False) lädt die Seite ohne ihr Modul, und er "
            "prüft, was in ihr steht. Was nach einem Klick geschieht, prüft der Test der späteren Stufe.\n\n")


def _zusatz(schnitt, texte, s):
    """Was der Testschreiber zu dieser Stufe von Anfang an wissen muss: den Ablauf des Startblocks (Welle S13a) und die
    Texte des Auftrags, die der Abgleich in keiner Vorlage fand (Welle S105, Kit-BL-716). Vorher hielt plan an ihnen an
    und warf den fertigen Plan weg; ein Test sieht, was der Mensch sieht, und weiß, was ein Beispiel ist."""
    hinweis = ablauf_hinweis(schnitt, texte, s["nr"])
    zusatz = f"=== DER STARTBLOCK ===\n{hinweis}\n\n" if hinweis else ""
    zusatz += seite_vor_dem_skript(schnitt, texte, s)
    if s.get("wortlaut"):
        zusatz += ("=== TEXTE AUS DEM AUFTRAG ===\nDiese Texte stehen im Auftrag in Anführungszeichen, aber nicht "
                   f"wörtlich im Code der Vorlage: {', '.join(f'„{x}“' for x in s['wortlaut'])}. Zeigt das Programm so "
                   "einen Text dem Menschen, prüft ein Test, dass er genau so erscheint. Ist er ein Beispiel für Daten "
                   "oder für die Form einer Zeile, nimmt ein Test solche Daten und prüft, was dabei herauskommt.\n\n")
    return zusatz


def wortlaut_annahme(fehlt):
    """Welle S105 (Kit-BL-716): die Annahme im Plan zu den Texten, die der Abgleich in keiner Vorlage fand."""
    return (f"- Diese Texte aus dem Auftrag fand der Abgleich nicht wörtlich im ersten Entwurf: {'; '.join(fehlt)}. Der "
            "Test der Stufe prüft sie so, wie der Mensch sie sieht; ein Beispiel für Daten ist kein Fehler "
            "(Kit-BL-716).\n")


def wortlaut_runden(url, a, wurzel, notizen, schnitt, texte, rest):
    """Der Wortlaut-Abgleich (K32, Entscheid des Owners): Fehlt ein Stück aus selbstpruebung.wortlaut(Rumpf) in jeder Vorlage
    (selbstpruefung.fehlende), fragt die Stufe mit dem ähnlichsten Text eine Runde nach ihrem Text, seit Welle S87 eine
    Stufe der Datei, die sein Punkt der Schnittstelle nennt (_stufe_fuer, Kit-BL-607): die Anfrage der
    Vorlage mit dem alten Text und je Stück dem Fehler aus wortlaut_fehler mit ihrem Code (K34), über fragen; jede zählt
    als Runde der Stufe (rest, je Nummer). Hat eine solche Stufe keine Runde mehr, bleibt das Stück. Liefert die
    Fehler, die danach bleiben, je Stufe Stufe <n>: mit den Stücken in \u201e…\u201c; leer heißt alles da. Die Stufe
    trägt sie dann unter wortlaut, und ihr Test prüft sie (_zusatz, Welle S105, Kit-BL-716). texte
    ändert sich an Ort und Stelle. Ein Stück, das im unberührten Code steht, zählt als da (offene_stuecke, Welle S69,
    Kit-BL-565)."""
    stuecke = offene_stuecke(selbstpruefung.wortlaut(a["rumpf"]), wurzel, schnitt, a.get("sprache", PY))
    datei_von = selbstpruefung.dateien(a["rumpf"])  # Welle S87 (Kit-BL-607)
    while True:
        je = {}
        for _, stueck, i in selbstpruefung.fehlende(stuecke, [_code_der_vorlage(t) for t in texte],
                                                    *(s.name for s in _s(a.get("sprache", PY)))):
            i = _stufe_fuer(stueck, i, datei_von, schnitt, texte, a.get("sprache", PY))
            je.setdefault(i, []).append(stueck)
        offen = [i for i in sorted(je) if rest[schnitt[i]["nr"]] > 0]
        if not offen:
            for i in je:
                schnitt[i]["wortlaut"] = list(je[i])
            return [f"Stufe {schnitt[i]['nr']}: " + ", ".join(f"\u201e{x}\u201c" for x in je[i]) for i in sorted(je)]
        for i in offen:
            s = schnitt[i]
            rest[s["nr"]] -= 1
            fehler = [wortlaut_fehler(x, _code_der_vorlage(texte[i]), *_s(a.get("sprache", PY)))
                      for x in je[i]] + [NUR_BEISPIEL]
            meldung = abschluss.wiederholung_menschen(anfrage_vorlage(a, wurzel, schnitt, texte[:i], s), texte[i],
                                                     fehler, MODELL)
            sp = _fuer(a.get("sprache", PY), s)  # Welle S75b
            text, _ = fragen(url, meldung,
                             lambda t, s=s, sp=sp: mit_tabellen(wurzel, a, schnitt, texte, s,  # Welle S90
                                                                vorlage_lesen(t, s["neu"], *_s(sp))), notizen,
                             f"{a['plan']}#wortlaut-{s['nr']}")
            if text is not None:
                texte[i] = _richten(a, wurzel, notizen, text, f"wortlaut-{s['nr']}", texte[:i] + texte[i + 1:])


def entwurf(notizen, a, schnitt, texte, fehlt, grund):
    """Der Entwurf bei einem Halt nach dem Schnitt (K34, Entscheid des Owners): eine neue Datei unter notizen/plan/, Name
    des Plans und Zeit, <Name>-<JJJJMMTT-HHMMSS>.md, in derselben Sekunde mit -2 bis -99; eine bestehende Datei
    überschreibt entwurf nie. Darin die Zeilen Entwurf von werkbank.py plan: <Plan> und Halt: <Grund>, dann die
    Abschnitte === SCHNITT === (schnitt_text), === STUFEN === (_stufen_text, die Texte der Stufen, die es gibt) und
    === FEHLENDE STÜCKE === (je Stück eine Zeile; leer heißt keine, None heißt nicht geprüft). Meldet auf stderr
    werkbank: plan: Entwurf: <Pfad> und liefert den Pfad; geht das Schreiben nicht, meldet es dort werkbank: plan:
    Entwurf nicht geschrieben: <Fehler> und liefert None."""
    stuecke = "nicht geprüft" if fehlt is None else ("\n".join(fehlt) or "keine")
    grund = grund.replace("\n", " ")
    text = (f"Entwurf von werkbank.py plan: {a['plan']}\nHalt: {grund}\n\n=== SCHNITT ===\n{schnitt_text(schnitt)}"
            f"\n=== STUFEN ===\n{_stufen_text(schnitt, texte)}=== FEHLENDE STÜCKE ===\n{stuecke}\n")
    ordner, name = Path(notizen) / "plan", f"{Path(a['plan']).stem}-{time.strftime('%Y%m%d-%H%M%S')}"
    try:
        ordner.mkdir(parents=True, exist_ok=True)
        for n in range(1, 100):
            pfad = ordner / (f"{name}.md" if n == 1 else f"{name}-{n}.md")
            try:
                with open(pfad, "x", encoding="utf-8", newline="\n") as f:
                    f.write(text)
            except FileExistsError:
                continue
            print(f"werkbank: plan: Entwurf: {pfad}", file=sys.stderr)
            return pfad
        raise OSError("zu viele Entwürfe in derselben Sekunde")
    except OSError as fehler:
        print(f"werkbank: plan: Entwurf nicht geschrieben: {fehler}", file=sys.stderr)
        return None


def _lauf(wurzel, a, url, notizen, stand):
    """Der Ablauf von lauf ohne den Entwurf (K31, K32): Schnitt, Texte der Stufen, Wortlaut, Fokus, Plan,
    Abnahmetests und Selbstprüfung, mit Meldungen und Exit-Codes wie bei lauf. Für den Entwurf (K34) trägt stand
    schnitt, sobald der Schnitt in Form ist, texte (dieselbe Liste, die sich an Ort und Stelle ändert) und fehlt,
    sobald der Wortlaut-Abgleich lief. Den ersten Test einer Stufe schreibt der Testschreiber mit dem Satz aus
    ablauf_hinweis unter === DER STARTBLOCK === (Welle S13a). Liefert (Exit-Code, Meldung). Seit Welle S96 läuft es
    in einem Betrieb mit mehreren Plätzen, wenn die Karte sie hat (_schritte). Lässt der Auftrag nur etwas wegfallen,
    hat der Schnitt keine Stufe für das Modell, und den Plan schreibt das Kit (wegfall.nur; Welle S134, Kit-BL-813)."""
    with zugleich.betrieb(url) as betrieb:
        return (_schritte(wurzel, a, url, notizen, stand, betrieb)
                or wegfall.nur(wurzel, a, url, notizen, stand["schnitt"]))


def _umriss(muster, sprache, stand):
    """Was der Test einer späteren Stufe von den Dateien davor wissen muss: je Datei in Code die Zeilen ihrer Funktionen
    und ihre Zeichenketten (selbstpruefung._zeichenketten), von allem anderen der ganze Text (Welle S106, Kit-BL-727)."""
    raus = {}
    for datei, text in stand.items():
        raus[datei] = text
        if Path(datei).suffix in (".py", ".sh", ".js", ".php", ".dart", ".ps1") and "?>" not in text:
            with contextlib.suppress(Exception):  # was sich nicht lesen lässt, zählt als Ganzes
                koepfe = [text[text.rfind("\n", 0, m.start()) + 1:].split("\n", 1)[0].strip()
                          for m in re.finditer(muster, text, re.MULTILINE)]
                raus[datei] = (koepfe, sorted(set(selbstpruefung._zeichenketten(text, sprache))))
    return raus


def _gleicher_stand(a, wurzel, schnitt, texte, nr):
    """stand_vor für den Test der Stufe nr; schreibt das Modell im Voraus schon daran, derselbe wie da, solange die
    Dateien davor ihren Umriss behalten (_umriss; Welle S106, Kit-BL-727). In der Probe änderte eine Runde in Stufe 4
    ein Wort im Rumpf einer Funktion; der fertige Test von Stufe 5 fiel weg, und das Modell schrieb über zwei Minuten
    an einem neuen. Ob er zum neuen Rumpf passt, sagt ohnehin die Selbstprüfung (selbst)."""
    sprache, stand, betrieb = a.get("sprache", PY), stand_vor(wurzel, schnitt, texte, nr), zugleich.laeuft()
    umriss = _umriss(sprache.funktion, sprache.name, stand)
    alt = a.setdefault("stand_voraus", {}).get(nr)
    if alt is None or alt[0] != umriss or betrieb is None or not betrieb.begonnen(f"Test für Stufe {nr}"):
        alt = a["stand_voraus"][nr] = (umriss, stand)
    return dict(alt[1])


def _voraus(betrieb, url, wurzel, a, schnitt, texte):
    """Welle S96 (Kit-BL-694): fragt je Stufe den Abnahmetest und zuletzt den Fokus im Voraus, aus den Vorlagen, wie sie
    jetzt sind; ohne Betrieb nichts. Nach jeder Änderung an einer Vorlage noch einmal gerufen: Was sich nicht geändert
    hat, läuft weiter, das andere beginnt neu. Im Feld schrieb das Modell in Kaskade 1 zehn Minuten lang einen Test
    nach dem anderen."""
    if betrieb is None:
        return
    text = plan_text(a, schnitt, texte, fokus_aus_dem_schnitt(a, schnitt, texte))
    for s in schnitt:
        if len(texte) < s["nr"]:
            break
        abnahmetest.voraus(betrieb, url, wurzel, a["plan"], s["nr"], text, modell=MODELL,
                           stand=_gleicher_stand(a, wurzel, schnitt, texte, s["nr"]), zusatz=_zusatz(schnitt, texte, s))
    with contextlib.suppress(PlanFalsch):  # zu groß: das meldet die Frage selbst
        anfrage = _gleiche_anfrage_fokus(a, schnitt, texte)
        betrieb.voraus("Fokus", anfrage, lambda: openrouter.auftrag(
            url, MODELL, anfrage, max_tokens=bauauftrag.max_tokens(anfrage, MODELL), denkstufe="medium"),
            len(schnitt) + 1)


def _gleiche_anfrage_fokus(a, schnitt, texte):
    """anfrage_fokus; schreibt das Modell im Voraus schon daran, dieselbe wie da, solange die Stufen ihre Dateien und
    Namen behalten (Welle S105, Kit-BL-714). In der Probe änderte eine Runde zwei Anführungszeichen in einer Vorlage;
    der fertige Fokus fiel weg, und der Plan wartete am Ende anderthalb Minuten auf einen neuen."""
    muster = a.get("sprache", PY).funktion
    abdruck = [(s["datei"], re.findall(muster, text, re.MULTILINE)) for s, text in zip(schnitt, texte)]
    alt, betrieb = a.get("fokus_voraus"), zugleich.laeuft()
    if alt is None or alt[0] != abdruck or betrieb is None or not betrieb.begonnen("Fokus"):
        alt = a["fokus_voraus"] = (abdruck, anfrage_fokus(a, schnitt, texte))
    return alt[1]


def _fokus_fragen(url, a, notizen, schnitt, texte):
    """Der Fokus vom Modell, sonst aus dem Schnitt (Welle S93, Kit-BL-663: Die Stufen sind fertig, daran scheitert der
    Plan nicht mehr), mit den Adressen aus dem Auftrag (Welle S91, Kit-BL-638)."""
    fokus, fehler = fragen(url, _gleiche_anfrage_fokus(a, schnitt, texte), lambda t: fokus_lesen(t, schnitt),
                           notizen, f"{a['plan']}#fokus")
    if fokus is None:
        fokus, a["fokus_grund"] = fokus_aus_dem_schnitt(a, schnitt, texte), fehler
    return mit_adressen(fokus, a["text"])


SCHON_ROT = "Vorhandene Tests sind schon vor dieser Kaskade rot"


def bestand_vorher(wurzel, sprache):
    """Welle S98 (Kit-BL-698): fährt die Suite des Projekts, während das Modell den Schnitt schreibt, und liefert eine
    Funktion, die auf sie wartet und sagt, was schon jetzt rot ist, sonst leer. Der Bau hielte daran vor der ersten
    Stufe an, und bis dahin schob plan es den Vorlagen zu. Ein Test, der nur manchmal rot ist, zählt nicht (ein zweiter
    Lauf). Grün gemerkt (bau.merken), entfällt der Lauf hier und vor der ersten Stufe."""
    ordner = Path(wurzel) / kitpfade.testordner()
    if not bausteine.mit_pytest(sprache.name) or not any(ordner.rglob("test_*.py")) or bau.gemerkt(wurzel):
        return lambda: ""
    ergebnis = []

    def fahren():
        with contextlib.suppress(Exception):  # was hier nicht läuft, meldet der Bau
            for _ in range(2):
                code, aus, _ = bausteine.smoke_test(wurzel, sprache.name)
                if code not in (1, 2):
                    if code == 0:
                        bau.merken(wurzel)
                    return
            import frankfix  # spät: zieht fakten und sweep nach sich
            ergebnis.append((bau.rote_tests(aus) or aus.strip()[-300:], frankfix.rot_weg(aus, wurzel)))
    faden = threading.Thread(target=fahren, daemon=True)
    faden.start()

    def rot():
        faden.join()
        return (f"{SCHON_ROT}: {ergebnis[0][0]}. So hielte der Bau vor der ersten Stufe an. Erst diese Tests grün "
                "bekommen, dann plan noch einmal; geschrieben ist noch nichts "
                f"(Kit-BL-698). {ergebnis[0][1]}".rstrip()) if ergebnis else ""
    return rot


def _schritte(wurzel, a, url, notizen, stand, betrieb):
    """Die Schritte von _lauf. Mit betrieb (Welle S96) schreibt das Modell die Tests aller Stufen im Voraus, während das
    Kit die App bedient und Tests fährt, und nach dem Fokus fragt der Lauf erst, wenn der Plan hält (Kit-BL-693)."""
    sprache = a.get("sprache", PY)
    weg = wegfall.aus_auftrag(a["text"], wurzel)  # Welle S134 (Kit-BL-813)
    weg = {"weg": weg} if weg else {}
    schon_rot = bestand_vorher(wurzel, sprache)  # Welle S98 (Kit-BL-698)
    with openrouter.sitzung(url, wurzel) as sitzung:
        sitzung.modell(MODELL)
        schnitt, fehler = fragen(url, anfrage_schnitt(a, wurzel),
                                 lambda t: schnitt_lesen(t, wurzel, *_s(sprache), **weg), notizen,
                                 f"{a['plan']}#schnitt")
        if schnitt is None:
            return 6, f"Schnitt nach {VERSUCHE} Versuchen nicht in Form: {'; '.join(fehler)}"
        rot = schon_rot()
        if rot:
            return 7, rot
        _schnitt_richten(a, wurzel, notizen, schnitt)  # Welle S87 (Kit-BL-612)
        stand["schnitt"], texte = schnitt, stand["texte"]
        if not schnitt:
            return None  # siehe _lauf
        for s in schnitt:
            sp = _fuer(sprache, s)  # Welle S75b: eine Seite oder ein Stil mit ihrem Zaun
            text, fehler = fragen(url, anfrage_vorlage(a, wurzel, schnitt, texte, s),
                                  lambda t, s=s, sp=sp: mit_tabellen(wurzel, a, schnitt, texte, s,  # Welle S90
                                                                     vorlage_lesen(t, s["neu"], *_s(sp))), notizen,
                                  f"{a['plan']}#stufe-{s['nr']}")
            if text is None:
                return 6, f"Stufe {s['nr']} nach {VERSUCHE} Versuchen nicht in Form: {'; '.join(fehler)}"
            texte.append(_richten(a, wurzel, notizen, text, f"stufe-{s['nr']}", texte))  # Welle S87 (Kit-BL-612)
            for datei in s.pop("ohne_stufe", ()):  # Welle S92a (Kit-BL-654); for läuft über die neue Stufe weiter
                _stufe_dazu(wurzel, schnitt, texte, s, datei)
        rest = {s["nr"]: RUNDEN for s in schnitt}
        # Welle S105 (Kit-BL-716): eine Runde je Stufe, dann prüft ihr Test, was noch fehlt (_zusatz). Hier hielt plan im
        # Feld mindestens achtmal an und warf nach je rund zehn Minuten einen Entwurf weg, der stimmte
        a["wortlaut"] = stand["fehlt"] = wortlaut_runden(url, a, wurzel, notizen, schnitt, texte,
                                                         dict.fromkeys(rest, 1))
        _voraus(betrieb, url, wurzel, a, schnitt, texte)  # Welle S96 (Kit-BL-694)
        app_vorab(wurzel, a, url, notizen, schnitt, texte)  # Welle S93 (Kit-BL-675), S105 (Kit-BL-718)
        _voraus(betrieb, url, wurzel, a, schnitt, texte)
        if betrieb is None:
            fokus = _fokus_fragen(url, a, notizen, schnitt, texte)
        else:  # Kit-BL-693: vorläufig; ein roter Lauf braucht keinen
            fokus = mit_adressen(fokus_aus_dem_schnitt(a, schnitt, texte), a["text"])
    with open(wurzel / a["plan"], "x", encoding="utf-8", newline="\n") as f:
        f.write(plan_text(a, schnitt, texte, fokus))
    # Welle S47 (Kit-BL-496): die vorhandenen Tests aller Stufen vor dem ersten Abnahmetest, mit einer Runde je Stufe
    code, satz = bestand_vorab(wurzel, a, url, notizen, schnitt, texte, fokus)
    if code != 0:
        return code, f"Plan geschrieben: {a['plan']}; {satz}"
    _voraus(betrieb, url, wurzel, a, schnitt, texte)
    # Welle S89 (Kit-BL-620): die Tests, denen bestand_vorab die Datenbank mitgab, gelten so für alle Stufen
    angepasst = {d: (wurzel / a["plan"][:-3] / f"stufe-{s['nr']}" / d).read_text(encoding="utf-8")
                 for s in schnitt for d in s.get("bestand", ())}
    abgeloest = a.get("abgeloest", {})  # Welle S132 (Kit-BL-809)
    saetze = [datenbank_satz(s, dateien) for s in schnitt
              if (dateien := [d for d in s.get("bestand", ()) if d not in abgeloest])]
    saetze += [f"{abgeloest_satz(abgeloest)} (Kit-BL-809)"] if abgeloest else []
    for s in schnitt:
        # Welle S13a (BL-410): was der Testschreiber über den Ablauf der Stufe wissen muss, schon beim ersten Test
        zusatz = _zusatz(schnitt, texte, s)
        weiter = {"zusatz": zusatz} if zusatz else {}
        try:
            erg = abnahmetest.abnahme_lokal(wurzel, a["plan"], s["nr"], modell=MODELL,
                                            stand=_gleicher_stand(a, wurzel, schnitt, texte, s["nr"]), **weiter)
            if erg["code"] == 6:  # Welle S92 (Kit-BL-644): einmal frisch, der Plan selbst ist ja fertig
                weiter["zusatz"] = weiter.get("zusatz", "") + (
                    "=== SCHON VERSUCHT ===\nDrei Fassungen dieses Tests waren unbrauchbar, die letzte darum: "
                    f"{'; '.join(erg['fehler'])}\n\n")
                erg = abnahmetest.abnahme_lokal(wurzel, a["plan"], s["nr"], modell=MODELL,
                                                stand=stand_vor(wurzel, schnitt, texte, s["nr"]), **weiter)
        except bauauftrag.AuftragFalsch as e:
            raise PlanFalsch(f"Plan geschrieben: {a['plan']}; Abnahmetest Stufe {s['nr']}: {e}") from None
        if erg.get("weg"):
            saetze.append(f"Stufe {s['nr']} {abnahmetest.ohne_satz(erg['weg'])}")
        if erg["code"] != 0:
            return erg["code"], (f"Plan geschrieben: {a['plan']}; Abnahmetest Stufe {s['nr']} nicht geschrieben "
                                 f"(Code {erg['code']}): {'; '.join(erg['fehler'])}")
        code, grund = selbst(wurzel, a, url, notizen, schnitt, texte, fokus, s, rest)
        if code != 0:
            return code, f"Plan geschrieben: {a['plan']}; Selbstprüfung Stufe {s['nr']}: {grund}"
        code, satz = test_zur_aenderung(wurzel, a, schnitt, texte, s)  # Welle S98 (Kit-BL-690)
        if code != 0:
            return code, f"Plan geschrieben: {a['plan']}; Stufe {s['nr']}: {satz}"
        if satz:
            saetze.append(satz)
        code, satz = bestand_pruefen(wurzel, a, url, notizen, schnitt, texte, s, angepasst)  # Welle S29
        if code != 0:
            return code, f"Plan geschrieben: {a['plan']}; Stufe {s['nr']}: {satz}"
        if satz:
            saetze.append(satz)
            (wurzel / a["plan"]).write_text(plan_text(a, schnitt, texte, fokus), encoding="utf-8", newline="\n")
        _voraus(betrieb, url, wurzel, a, schnitt, texte)
    if betrieb is not None:
        fokus = _fokus_fragen(url, a, notizen, schnitt, texte)
        (wurzel / a["plan"]).write_text(plan_text(a, schnitt, texte, fokus), encoding="utf-8", newline="\n")
    app_nachsehen(wurzel, a, schnitt, texte, fokus)  # Welle S107 (Kit-BL-733)
    # Welle S27 (Kit-BL-448): eine Stufe, deren Tests schon vor ihr grün sind, lehnte bau ab; das zeigt sich hier
    entfallen = ueberfluessige_zusammenlegen(wurzel, a, schnitt, texte, fokus)
    halt = ueberfluessig_halt(wurzel, a, schnitt, texte)
    if halt:
        return halt
    loescht = [satz] if (satz := wegfall.planen(wurzel, a, url, notizen, schnitt, texte)) else []  # Kit-BL-813
    loescht += [f"{wegfall.ausgelassen_satz(a['ausgelassen'], True)} (Kit-BL-820)"] if a.get("ausgelassen") else []
    if loescht:
        (wurzel / a["plan"]).write_text(plan_text(a, schnitt, texte, fokus), encoding="utf-8", newline="\n")
    zahl = len(schnitt) + bool((a.get("weg") or {}).get("weg"))
    if entfallen:
        entfiel = ", ".join(map(str, sorted(entfallen)))
        return 0, (f"Plan geschrieben: {a['plan']}, {zahl} Stufen, jede Stufe gegen ihre Tests grün; Stufe "
                   f"{entfiel} entfiel, ihre Tests waren nach der Stufe davor schon grün und prüfen jetzt sie "
                   f"(Kit-BL-448).{' ' * bool(a.get('ungesehen'))}{ungesehen_satz(a.get('ungesehen'))}"
                   + "".join(f" {satz}." for satz in loescht)
                   + f"\nNächster Schritt: architekt aushaertung {a['plan']}")
    dazu = "".join(f" {satz}." for satz in [*saetze, *loescht])
    return 0, (f"Plan geschrieben: {a['plan']}, {zahl} Stufen, je ein Abnahmetest, jede Stufe gegen ihren "
               f"Test grün.{dazu}\nNächster Schritt: architekt aushaertung {a['plan']}")


def lauf(wurzel, auftrag):
    """Der Architekt im Loop (K31, K32, K34): liest den Auftrag (auftrag_lesen), lädt unter einer Sitzung MODELL und
    fragt mit fragen nach dem Schnitt, je Stufe nach dem Text (vorlage_lesen, bei aendern nur ganze Namen), dann der
    Wortlaut-Abgleich (wortlaut_runden) und die Frage nach dem Fokus. Ist alles in Form, schreibt er den Plan neben
    den Ordner des Auftrags (exklusiv), danach je Stufe den Abnahmetest mit abnahmetest.abnahme_lokal und MODELL und
    prüft ihn gegen die Vorlagen (selbst); jede Stufe hat RUNDEN Runden für Wortlaut und Selbstprüfung zusammen. Je
    Anfrage eine Zeile im Protokoll unter WERKBANK_NOTIZEN (Vorgabe notizen). Liefert (Exit-Code, Meldung): 0 Plan
    und Tests geschrieben, jede Stufe gegen ihren Test grün; 6 der Schnitt oder eine Stufe nach VERSUCHE Versuchen
    nicht in Form (am Fokus scheitert er seit Welle S93 nicht mehr, fokus_aus_dem_schnitt, Kit-BL-663)
    oder ein Text der Schnittstelle fehlt nach den Runden, dann ist nichts geschrieben, oder eine Stufe ist nach den
    Runden rot, dann steht der Plan; sonst der Code des Testschreibers, der Plan steht dann. Wirft PlanFalsch (auch,
    wenn der Testschreiber die Stufe ablehnt oder ein Abnahmetest fehlt), lmsteuerung.LmStudioFehler,
    lmrest.ServerNichtErreichbar, OSError und KeyboardInterrupt. Bei jedem Halt nach dem Schnitt, einem Exit-Code
    ungleich 0 wie einer Ausnahme, sichert er vorher den Entwurf unter WERKBANK_NOTIZEN (entwurf mit dem Schnitt, den
    Texten der Stufen, die es gibt, den fehlenden Stücken und als Grund der Meldung oder Name und Text der Ausnahme;
    K34). Meldung, Exit-Code und Ausnahme ändert der Entwurf nicht; vor dem Schnitt und bei Exit 0 gibt es keinen.
    Am Ende steht der Lauf als eine Zeile im Protokoll, Quelle der Plan (_ende, Welle S25, Kit-BL-445)."""
    wurzel = Path(wurzel)
    a = auftrag_lesen(wurzel, auftrag)
    if a.get("entwurf"):
        print(f"werkbank: plan: Das Aussehen kommt aus {a['entwurf']}, der Auftrag nennt den Entwurf nur (Kit-BL-816)",
              file=sys.stderr, flush=True)
    a["sprache"] = sprache_von(wurzel)  # Welle S8b1: python oder bash, aus werkbank.toml
    a["rumpf"], a["angeglichen"] = aufrufe.angleichen(wurzel, a["sprache"], a["rumpf"])  # Welle S106 (Kit-BL-732)
    a["text"], _ = aufrufe.angleichen(wurzel, a["sprache"], a["text"])
    url = os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL
    notizen = Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen")
    stand, beginn = {"schnitt": None, "texte": [], "fehlt": None}, time.monotonic()
    try:
        code, meldung = _lauf(wurzel, a, url, notizen, stand)
    except BaseException as e:
        if stand["schnitt"] is not None:
            entwurf(notizen, a, stand["schnitt"], stand["texte"], stand["fehlt"], f"{type(e).__name__}: {e}")
        _ende(notizen, a, None, f"{type(e).__name__}: {e}", beginn)
        raise
    if code != 0 and stand["schnitt"] is not None:
        entwurf(notizen, a, stand["schnitt"], stand["texte"], stand["fehlt"], meldung)
    _ende(notizen, a, code, meldung, beginn)
    return code, meldung


def _ende(notizen, a, code, meldung, beginn):
    """Das Ende eines Laufs als Zeile im Protokoll, Quelle der Plan ohne # (Welle S25, Kit-BL-445): Bis dahin war die
    letzte Zeile die der letzten Anfrage, im Feld ein ok, obwohl der Lauf rot endete. code None heißt Ausnahme."""
    if code == 0:  # Welle S38 (Kit-BL-474): eine Stufe, die entfiel, steht auch im grünen Eintrag
        treffer = re.search(r"Stufe [\d, ]+ entfiel.*?\(Kit-BL-448\)\.", str(meldung))
        grund = treffer.group(0) if treffer else ""
    else:
        grund = str(meldung)[:300]
    with contextlib.suppress(OSError):
        protokoll.anhaengen(notizen, quelle=a["plan"], art="plan", modell=None,
                            ergebnis="ok" if code == 0 else "fehler", grund=grund,
                            exit=code, sekunden=round(time.monotonic() - beginn, 1))
