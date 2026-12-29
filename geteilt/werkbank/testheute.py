"""Kit-BL-724 (Skizze H, Welle S105): Der Mensch hat sein Programm mit Absicht geändert, der alte Test passt sich an.

Bis hierhin gab es für einen Test, der ohne Kaskade rot ist, nur den Weg zurück (Rot: <Testdatei>,
frankfix.rot_anlegen): Frank stellte das Programm wieder her. Im Probelauf hatte der Mensch seine Liste von „1. Anna“
auf „1: Anna“ umgestellt und auf die Frage geantwortet, der Doppelpunkt bleibt; das Kit stellte den Punkt wieder her,
und der Berater meldete ihm das Gegenteil. Jetzt gibt es im Frank-Fix die Zeile Test anpassen: <Testdatei>: Das Modell
schreibt die roten Fälle auf das um, was das Programm heute tut. Das Programm tut danach dasselbe wie vorher.

Damit so kein Fehler zur Vorschrift wird, gilt für die neue Fassung, was für jeden angepassten Test gilt
(testanpassung.pruefen): Jeder Fall bleibt mit seinem Namen, keine Prüfung fällt weg, geändert sind nur rote Fälle, und
jeder davon prüft noch etwas. Dazu kommt hier kein pytest.raises (das Programm bricht dort ab, das ist ein Fehler), und
das Modell darf sagen, dass etwas kaputt ist statt geändert.

Sagt ein Docstring oder Kommentar im Programm noch das Alte, geht er mit; mehr ändert sich am Programm nicht
(ohne_kommentare). Im Beweislauf stand „Liefert 1. {person} hat {sache}“ über der geänderten Funktion, und Harry
legte in der nächsten Kaskade genau daraus einen Fund an, den Frank und Axel zwei Minuten lang bearbeiteten.

Das Modell schreibt nur die Stellen (aenderung.lies), nicht die ganze Datei: Beim Abschreiben von 119 Zeilen vertat es
sich in zwei von zwei Läufen an einer, die niemand ändern wollte.
"""
import ast
import os
import re
from pathlib import Path

import aenderung
import bau
import bauauftrag
import bausteine
import frankfix
import kitpfade
import lmrest
import lmsteuerung
import openrouter
import planer
import selbstpruefung
import testanpassung

KAPUTT = re.compile(r"^KAPUTT:\s*(\S.*)$", re.MULTILINE)
CODE_ZEICHEN = 24000  # so viel Code des Programms geht ganz mit, sonst nur die letzte Änderung von Hand
ANFRAGE = """Ein Mensch hat sein Programm mit Absicht geändert. Der Test unten prüft noch, was vorher galt, und ist \
darum rot. Passe ihn an das an, was das Programm heute tut.

Antworte je Stelle mit einem Block, ohne Zaun drumherum:
datei: <Pfad>
<<<<<<< SEARCH
<die Zeilen, wie sie in der Datei stehen>
=======
<dieselben Zeilen, wie sie heißen sollen>
>>>>>>> REPLACE

Regeln:
- Ändere im Test nur die roten Fälle, sie stehen unten. Jeder Fall behält seinen Namen, keiner fällt weg, keiner kommt
  dazu. Sagt ein Kommentar darin noch das Alte, geht er mit.
- Jede Prüfung bleibt so streng wie vorher: kein assert weniger, kein „in“ statt „==“, kein skip, kein xfail, kein try.
- Was heute gilt, steht in der Ausgabe von pytest und im Code. Rate nichts.
- Am Programm änderst du nur Docstrings und Kommentare, die noch das Alte sagen; keinen Code und keinen Text, den es
  ausgibt.
- Steht dieselbe Zeile mehrmals in einer Datei, nimm die Zeile davor mit in den Teil SEARCH: Er muss genau einmal
  vorkommen.
- Ist das Programm an der Stelle kaputt statt geändert (es bricht ab, ein Teil der Ausgabe fehlt, es rechnet falsch),
  dann antworte ohne Block mit einer Zeile: KAPUTT: <in einem Satz, was nicht stimmt>"""
_C = re.compile(r"""('(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|`(?:\\.|[^`\\])*`)|//[^\n]*|/\*.*?\*/""", re.DOTALL)
_KOMMENTAR = {".sh": re.compile(r"""('[^']*'|"(?:\\.|[^"\\])*")|(?<![^\s;(])#[^\n]*"""),
              ".html": re.compile(r"()<!--.*?-->", re.DOTALL)}


class _OhneDoku(ast.NodeTransformer):
    def _ohne(self, knoten):
        self.generic_visit(knoten)
        if ast.get_docstring(knoten, clean=False) is not None:
            knoten.body = knoten.body[1:] or [ast.Pass()]
        return knoten
    visit_Module = visit_FunctionDef = visit_AsyncFunctionDef = visit_ClassDef = _ohne


def ohne_kommentare(pfad, text):
    """Der Code einer Datei ohne Docstrings, Kommentare und Leerraum, zum Vergleichen; Texte in Anführungszeichen
    bleiben. SyntaxError bei Python, das keines ist."""
    if Path(pfad).suffix == ".py":
        return ast.dump(_OhneDoku().visit(ast.parse(text)))
    return " ".join(_KOMMENTAR.get(Path(pfad).suffix, _C).sub(lambda m: m.group(1) or " ", text).split())


def anfrage(wurzel, datei, alt, code, rote, ausgabe):
    """Die Anfrage an das Modell: die Regeln, was rot ist, die letzte Änderung von Hand, der Code und der Test."""
    teile = [ANFRAGE, f"=== ROT SIND ===\n{', '.join(rote)}",
             f"=== DIE AUSGABE VON PYTEST ===\n{bauauftrag.umzaeunen(selbstpruefung.gekuerzt(ausgabe))}"]
    hand = frankfix.von_hand(wurzel, [datei])
    if hand:
        unterschied = bausteine.git(wurzel, "show", "--format=%s", hand[0], "--", kitpfade.produktivcode())
        teile.append("=== DIE LETZTE ÄNDERUNG AM PROGRAMM, VON HAND ===\n"
                     f"{bauauftrag.umzaeunen(unterschied[:CODE_ZEICHEN // 3], 'diff')}")
    texte = {p: (Path(wurzel) / p).read_text(encoding="utf-8", errors="replace") for p in code}
    if sum(map(len, texte.values())) <= CODE_ZEICHEN:
        teile += [f"=== {p} ===\n{bauauftrag.umzaeunen(text)}" for p, text in texte.items()]
    return "\n\n".join([*teile, f"=== DER TEST {datei} ===\n{bauauftrag.umzaeunen(alt, 'python')}"])


def lesen(antwort, wurzel, datei, alt, code, streng=True):
    """{Pfad: Bytes} der geänderten Dateien, der Test zuerst, oder {"kaputt": der Satz}; planer.NichtInForm mit dem
    Grund, wenn die Fassung nicht gilt. Ändert sich am Programm mehr als Docstrings und Kommentare, ist das nur mit
    streng ein Grund; sonst bleibt es, wie es ist."""
    kaputt = KAPUTT.search(antwort)
    if kaputt and aenderung.MARKE_SEARCH not in antwort:
        return {"kaputt": kaputt.group(1).strip()}
    try:
        bloecke = aenderung.lies(antwort)
        with bausteine.kopie(wurzel) as ort:
            aenderung.wende_an(ort, bloecke, [datei, *code], [])
            neu = {p: (ort / p).read_bytes() for p in dict.fromkeys([datei, *(b.pfad for b in bloecke)])}
    except aenderung.Unbrauchbar as e:
        raise planer.NichtInForm(str(e)) from None
    texte = {p: roh.decode("utf-8", "replace").replace("\r\n", "\n") for p, roh in neu.items()}
    if texte[datei] == alt:
        raise planer.NichtInForm(f"kein Block ändert {datei}")
    grund = testanpassung.pruefen(wurzel, datei, alt, texte[datei])
    if not grund and texte[datei].count("raises(") > alt.count("raises("):
        grund = "kein neues pytest.raises: Bricht das Programm dort ab, ist es kaputt (Zeile KAPUTT:)"
    for pfad in [p for p in neu if p != datei]:
        try:
            mehr = ohne_kommentare(pfad, texte[pfad]) != ohne_kommentare(
                pfad, (Path(wurzel) / pfad).read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            mehr = True
        if mehr and streng:
            grund = grund or f"in {pfad} ändert sich mehr als Docstrings und Kommentare"
        elif mehr:
            del neu[pfad], texte[pfad]
    if grund:
        raise planer.NichtInForm(grund)
    gruen, ausgabe = selbstpruefung.tests_gruen(wurzel, [], [datei], texte)
    if not gruen:
        raise planer.NichtInForm(f"noch rot: {bau.rote_tests(ausgabe) or ausgabe[-600:]}")
    return neu


def anpassen(wurzel, eintrag):
    """Eine Zeile Test anpassen: <Testdatei>: (Exit, Meldung). 0: angepasst und committet, oder schon grün; 4: LM Studio
    nicht erreichbar; 6: nicht angepasst, der Baum ist, wie er war. frankfix.FrankfixFalsch, wenn die Zeile nicht
    stimmt."""
    wurzel, datei = Path(wurzel), eintrag["rot"]
    code = frankfix.rot_pruefen(wurzel, eintrag)
    erg = bausteine.abnahme(wurzel, [datei])
    if erg["code"] == 0:
        return frankfix.EXIT_OK, f"{datei} ist grün, nichts anzupassen"
    rote = frankfix.rote_faelle(erg["ausgabe"])
    if erg["code"] != 1 or not rote or erg.get("sammelfehler") or erg.get("fehler"):
        return frankfix.EXIT_NICHT, (
            f"{datei} lässt sich nicht laden oder scheitert vor dem ersten Test; da ist nichts anzupassen. Sag dem "
            f"Menschen, was fehlt: {bau.rote_tests(erg['ausgabe']) or erg['ausgabe'][-600:]}")
    alt = (wurzel / datei).read_text(encoding="utf-8")
    url = os.environ.get("WERKBANK_URL") or lmsteuerung.VORGABE_URL
    versuche = iter(range(planer.VERSUCHE))
    try:
        with openrouter.sitzung(url, wurzel) as sitzung:
            sitzung.modell(planer.MODELL)
            wert, fehler = planer.fragen(
                url, anfrage(wurzel, datei, alt, code, rote, erg["ausgabe"]),
                lambda t: lesen(t, wurzel, datei, alt, code, streng=next(versuche, 1) == 0), frankfix.notizordner(),
                f"{frankfix.pfad()}#{Path(datei).stem}")
    except lmrest.ServerNichtErreichbar as e:
        return frankfix.EXIT_LM, str(e)
    if wert is None:
        return frankfix.EXIT_NICHT, (
            f"{datei} ist nicht angepasst, nach {planer.VERSUCHE} Versuchen: {'; '.join(fehler)[:600]}. Test und "
            "Programm sind, wie sie waren. Frag den Menschen: A (empfohlen) — noch einmal versuchen; B — das Programm "
            f"wieder wie vorher (Zeile {frankfix.ROT} {datei})")
    if "kaputt" in wert:
        return frankfix.EXIT_NICHT, (
            f"{datei} ist nicht angepasst: Das Modell hält das Programm dort für kaputt, nicht für geändert: "
            f"„{wert['kaputt']}“ Sieh im Code nach, ob es stimmt, und frag den Menschen: A (empfohlen) — Frank behebt "
            f"es (Zeile {frankfix.ROT} {datei}); B — es ist so gewollt")
    for pfad, roh in wert.items():
        (wurzel / pfad).write_bytes(roh)
    dazu = [p for p in wert if p != datei]
    doku = f"In {', '.join(dazu)} sagt der Kommentar jetzt dasselbe" if dazu else ""
    bausteine.committe(wurzel, list(wert), (
        f"test: {datei} prüft, was das Programm heute tut\n\nEntscheid des Menschen: So soll es bleiben. Angepasst: "
        f"{', '.join(rote)}.\n" + (f"{doku}.\n" if doku else "")
        + "Das Programm tut dasselbe wie vorher (Kit-BL-724)."))
    zahl = f"{len(rote)} Fälle" if len(rote) != 1 else "ein Fall"
    return frankfix.EXIT_OK, (f"{datei} ist angepasst ({zahl}) und wieder grün. Geändert ist der Test, nicht das, was "
                              "das Programm tut; sag dem Menschen genau das" + (f". {doku}" if doku else ""))
