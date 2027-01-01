"""Alte Tests, die eine schon geplante Stufe aufhalten (Skizze H, Welle S127).

Im Feld (`Feld Q`, Kaskade 5) änderte Stufe 2 die Farben, zwei alte Tests verlangten die vorigen, und der Plan hatte das
übersehen. Stufe 1 war gebaut, also ließ sich nicht neu planen, und jeder Weg, den das Kit nannte, führte im Kreis: Mit
den alten Tests scheiterte die Stufe, mit angepassten lehnte bau den roten Bestand ab, und Frank stellte sie zurück.

- nachtragen (Kit-BL-793): Nennt der Auftrag einen alten Test als geändert und macht die Vorlage der Stufe ihn rot, passt
  ihn der Testschreiber vor dem Bau an, mit denselben Prüfungen wie in plan. Die Fassung kommt mit der Stufe in einen
  Commit; der Plan bleibt, wie er ist, denn seine Abnahmequellen ändert der Bau nie (programmstufe.quittung_pruefen).
- vorweg (Kit-BL-794): Sind Tests nur rot, weil sie schon verlangen, was die Stufe bringt, baut bau sie.
"""
import re
from pathlib import Path

import bauauftrag
import bausteine
import kitpfade
import openrouter
import selbstpruefung


class NichtAngepasst(Exception):
    """Ein alter Test ließ sich nicht anpassen; der Text nennt welcher und warum."""


def vorlage(wurzel, auftrag):
    """Die Stufe mit ihrer Vorlage als planer.Stufe (Datei, Code, neu); None, wenn der Plan nicht von werkbank.py plan
    ist, zu einem Fund von Frank gehört oder die Stufe nicht genau eine Datei und einen Codezaun hat."""
    import bau  # spät: bau lädt dieses Modul
    import planer
    try:
        plan = (Path(wurzel) / auftrag.plan).read_text(encoding="utf-8", errors="replace")
    except (OSError, AttributeError):  # AttributeError: Attrappen in älteren Tests haben keinen Plan
        return None
    dateien, zaeune = [*auftrag.aendern, *auftrag.neu], planer._CODE.findall(auftrag.aufgabe)
    if (len(dateien) != 1 or len(zaeune) != 1 or bau.VOM_PLANER not in plan
            or kitpfade.unter(str(auftrag.plan), kitpfade.frank_ordner())):
        return None
    stufe = planer.Stufe((dateien[0], zaeune[0][2], bool(auftrag.neu)))
    stufe.mit = {}
    return stufe


def vorweg(wurzel, auftrag):
    """Ob die ganze Suite, die jetzt rot ist, mit der Vorlage der Stufe grün wird."""
    stufe = vorlage(wurzel, auftrag)
    return stufe is not None and selbstpruefung.tests_gruen(wurzel, [stufe], [kitpfade.testordner()])[0]


def genannte(wurzel, auftrag):
    """(Auftrag wie in planer.auftrag_lesen, die vorhandenen Testdateien, die er als geändert nennt und die die Stufe
    noch nicht in neuer Fassung mitbringt)."""
    import planer
    wurzel = Path(wurzel)
    datei = wurzel / auftrag.plan[:-3] / "auftrag.md"
    try:
        text = datei.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    except (OSError, UnicodeDecodeError):
        return {}, []
    a = {"text": text, "rumpf": text.split("\n---\n", 1)[-1].strip(), "plan": auftrag.plan,
         "sprache": planer.sprache_von(wurzel)}
    da = {x.ziel for x in [*auftrag.abnahme, *auftrag.bestand]}
    ordner = re.escape(kitpfade.testordner())
    namen = dict.fromkeys(re.findall(rf"(?<![\w./-])({ordner}/[\w./-]*?test_[\w-]+\.py)", text))
    return a, [d for d in namen if d not in da and (wurzel / d).is_file() and planer.darf_aendern(a, d)]


def nachtragen(wurzel, auftrag, url, notizen, sagen=print):
    """Die neuen Fassungen {Testdatei: Text} der Tests, die der Auftrag als geändert nennt und die Vorlage der Stufe rot
    macht; {} , wenn es keine gibt. NichtAngepasst, wenn eine nicht gelingt."""
    import planer
    wurzel, stufe = Path(wurzel), vorlage(wurzel, auftrag)
    a, namen = genannte(wurzel, auftrag) if stufe is not None else ({}, [])
    if not namen:
        return {}
    angepasst = {b.ziel: (wurzel / b.quelle).read_text(encoding="utf-8") for b in auftrag.bestand}
    gruen, ausgabe = selbstpruefung.tests_gruen(wurzel, [stufe], namen, angepasst)
    rot = {} if gruen else {d: f for d, f in planer._rote_faelle(ausgabe).items() if d in namen and f}
    neu, s = {}, {"nr": auftrag.stufe, "titel": auftrag.titel, "datei": stufe[0], "neu": stufe[2]}
    texte = [""] * (auftrag.stufe - 1) + [auftrag.aufgabe]
    for datei, faelle in rot.items():
        sagen(f"> {datei} verlangt noch, was diese Stufe ändert; der Auftrag nennt ihn, das Modell passt ihn an")
        alt = (wurzel / datei).read_text(encoding="utf-8")
        with openrouter.sitzung(url, wurzel) as sitzung:
            sitzung.modell(planer.MODELL)
            text, fehler = planer.fragen(
                url, planer.anfrage_bestand(a, [], texte, s, datei, alt, faelle, ausgabe),
                lambda t, d=datei, al=alt, f=faelle: planer.bestand_lesen(t, wurzel, [stufe], d, al, f, angepasst),
                notizen, f"{auftrag.plan}#bestand-{auftrag.stufe}")
        if text is None:
            raise NichtAngepasst(f"der alte Test {datei} ließ sich nach {planer.VERSUCHE} Versuchen nicht anpassen "
                                 f"(Kit-BL-793): {'; '.join(fehler)}")
        angepasst[datei] = neu[datei] = text
    return neu


def ablegen(neu, ordner):
    """Legt die Fassungen unter ordner ab, außerhalb von Git; liefert sie als Bestand mit vollem Pfad der Quelle."""
    bestand = []
    for datei, text in neu.items():
        quelle = Path(ordner).resolve() / datei
        quelle.parent.mkdir(parents=True, exist_ok=True)
        quelle.write_text(text, encoding="utf-8", newline="\n")
        bestand.append(bauauftrag.Bestand(datei, str(quelle)))
    return bestand


def moeglich(stack):
    return bausteine.mit_pytest(stack)
