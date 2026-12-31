"""Spontane Frank-Fixes (Skizze H, Welle S64, Kit-BL-552): einen Fehler beheben, ohne Kaskade.

Der Owner am 2026-12-21: „Info: Das lokale teamkit scheint noch keine spontanen Frankfixes zu kennen, das muss als
nächstes Feature rein, Prio 1.“ Im Kit mit Claude Code ist Frank der Fixer außerhalb des Loops: Ein Fund kommt ins
Beutebuch, frank.sh behebt genau ihn. Im local kit lief Frank nur in der Fix-Phase einer Kaskade, auf den Funden von
Harry und Marv, und der Berater schreibt nicht ins Beutebuch. Am Tag davor hatte der Owner zum Ort der Datenbank
gesagt: „C, dafür musst du aber keine extra Kaskade starten.“ Es wurde trotzdem eine.

Der Weg: Auf A des Menschen schreibt der Berater <Plan-Ordner>/frankfix.md und committet sie. Darin je Fehler:
- aus einer Vermutung von Harry oder Marv eine Zeile Aus: <Notizordner>/<rolle>/<datei>.md (der Fund ist der Block in
  ihrer Antwort);
- aus dem, was der Mensch meldet, eine Zeile Gemeldet: <sein Satz, wörtlich>, darunter der Block wie ihn Harry und
  Marv schreiben (### <Titel>, Schweregrad, Reproschritte, Erwartung, Realität), dazu - **Ort des Fixes**:
  `src/<datei>`.
stand nennt den Frank-Fix als nächsten Lauf, solange keine Kaskade halb gebaut ist, und der Berater fährt ihn auf
Freigabe mit werkbank.py fahren. werkbank.py frankfix trägt je Fehler den Fund ins Beutebuch ein (nächste Nummer,
Angreifer Harry, Marv oder Mensch) und lässt den Reproducer-Test schreiben, der ohne Fix rot sein muss
(frank.auftrag_anlegen, wie bei Harry und Marv); dann behebt ihn Frank lokal (Test, Fix, CHANGELOG, Status), und
scheitert er, ermittelt Axel und Frank versucht es mit seiner Akte noch einmal, wie in der Fix-Phase. Ohne roten Test
kommt kein Fund ins Beutebuch. Ein erledigter Fehler verschwindet aus der Datei, die Datei zum Schluss ganz; eine
Notiz trägt danach die Zeile Frank-Fix: <Ergebnis>. Den Entscheid des Menschen, eine Vermutung nicht weiter zu
verfolgen, trägt werkbank.py frankfix --verwerfen <notiz> ein; stand nennt sie dann nicht mehr.

Welle S65 (Kit-BL-553 bis Kit-BL-555): Nach den Fixes schreibt frankfix das Diagramm des Programms neu, mit jedem
Frank-Fix als Kasten, und committet es. Ein Block gleich unter einer Zeile Aus: gehört zu dieser Vermutung, und
derselbe Fehler zweimal in der Datei (gleiche Zusage, gleicher Ort) läuft nur einmal: Im Feld schrieb der Berater zu
jeder Zeile Aus: ihren Block noch einmal. Der Owner: „Und doppelten Fund kannst du auch gleich fixen“.

Welle S67 (Kit-BL-561): Zeigt eine Vermutung beim Ausprobieren ihren Fehler nicht, trägt der Berater das mit
werkbank.py frankfix --geprueft <notiz> ein, ohne Frage an den Menschen: Es ist ein Befund, kein Entscheid. Im Feld
probierte er eine aus, sagte dem Owner „sie zeigt sich nicht mehr“, und stand nannte sie danach bei jedem Lauf wieder.

Welle S70 (Kit-BL-567): Nennt Axel zu einem Fund einen Test als Ursache, den nur eine Kaskade ändern durfte (einen
Abnahmetest einer Kaskade), endet der Frank-Fix mit „an Mensch eskaliert“. Der Owner am 2026-12-22, nach
Kaskade 5: „Die ganze Kaskade hätte m.M.n. auch in einem Frankfix erledigt werden können“, und auf die Frage, ob
ein Frank-Fix solche Tests anpassen darf, wenn sie nachweislich einen Fehler festschreiben: „A“. Der Berater fragt
den Menschen (freigabe_hinweis nennt Test, Akte und Belege), und auf A schreibt er eine Zeile Fund: HM-<n>,
darunter je Test eine Zeile Geänderte Datei: <Pfad>. freigeben prüft, dass eine Akte zum Fund den Test als Ursache
nennt, trägt die Freigabe in den Fund ein (Zeile Geänderte Datei), gibt ihn an Frank zurück und schreibt Franks
Plan neu, mit den Tests unter aendern; bau prüft je Versuch, was sich am Test ändert (testanpassung).

Welle S88 (Kit-BL-613): Das gilt nicht für einen Test, der wörtlich prüft, was der Auftrag des Menschen verlangt
(zusagen.geschuetzt), solange er nicht nachweislich einen Fehler festschreibt. Nach Kaskade 2 in `Feld N` riet
freigabe_hinweis, so einen Test umzuschreiben, wegen eines Funds, der dem Auftrag widersprach. Jetzt nennt es ihn
nicht mehr, freigabe_pruefen lehnt ihn ab, und zusagen.hinweis sagt dem Berater, was er stattdessen fragt. Auf das A des
Menschen setzt werkbank.py frankfix --verwerfen HM-<n> den Fund auf überholt und nimmt ihn aus dieser Datei.

Welle S76a (Kit-BL-574): Eine Notiz gilt ab der Wurzel, wie stand sie nennt (notizen/marv/<datei>.md), und ab dem
Notizordner, wie fakten sie nennt (marv/<datei>.md). Das Briefing sagt dem Berater, er nehme den Pfad, wie stand oder
fakten ihn nennen. Im ersten Frank-Fix in `Feld M` schrieb er Aus: marv/…, wie fakten es zeigte, und frankfix endete
vor dem Lauf mit Exit 3: „die Notiz marv/… fehlt“; sie lag unter notizen/marv/.

Welle S77b (Kit-BL-578): Nennt Axel den Reproducer-Test des Funds selbst als Ursache, passt ihn kein Frank-Fix an.
Nach Kaskade 2 in `Feld M` schrieb der Berater trotzdem Fund: HM-3 und darunter Geänderte Datei: mit dem Reproducer,
wie das Briefing es für einen anderen Test sagt; frankfix hielt mit Exit 3 („keine vorhandene Testdatei“), und der
Berater suchte den Grund sechs Minuten im Code des Kits. Der Test hatte NaN nicht über die Brücke gebracht (Welle
S77a); den Fehler selbst hatte der Fix zu HM-2 behoben. Jetzt sagt die Startprüfung, dass es der Reproducer ist, und
weg_reproducer den Weg: Ist der Fund bewiesen behoben (doppel.beweis), die Frage nach überholt und werkbank.py doppel
--setzen, das ihn auch aus dieser Datei nimmt; sonst die Reproschritte ausprobieren und dann überholt oder ein
Frank-Fix mit neuem Test. vorpruefung macht dieselbe Prüfung ohne zu schreiben; stand nennt den Lauf erst, wenn sie
besteht.

Welle S89 (Kit-BL-625): Ein Block verspricht eine Meldung nur mit ihrem Text. In der Probe zu `Feld N` stand in der
Erwartung nur „mit 422 und einer Meldung“; dreimal lehnte der Gegenleser den Test ab, weil er verlangte, was der Block
nicht zusagt, oder nicht prüfte, wovon die Meldung handelt. Nach 188 s stand da „kein Fund“, und der Fehler des
Menschen war aus der Datei. Die beiden Fehler mit genauem Text oder Wert behob Frank im ersten Versuch. Jetzt hält
ohne_text den Block vor dem Lauf an, auch über vorpruefung in stand, und kommt trotzdem kein Test zustande, sagt der
Lauf, dass der Fehler nicht widerlegt ist und was der Berater tut.

Welle S105 (Kit-BL-699): Ist ein Test schon vor der Kaskade rot, etwa nach einer Änderung von Hand, halten plan, bau
und jeder andere Frank-Fix an; reparieren musste es der Mensch. Jetzt genügt je Testdatei eine Zeile Rot: <Pfad>,
ohne Block: rot_anlegen macht aus ihren roten Tests einen Fund, dessen Reproducer sie selbst sind, unter eigenem Namen
(tests/test_hm<n>_….py); die grünen bleiben in ihrer Datei. Alle Zeilen Rot: kommen dran, bevor Frank den ersten Fund
behebt: Für ihn muss der Rest der Suite grün sein. Behebt er ihn nicht, liegt der Test bei seinem Auftrag statt in der
Suite, die nächste Kaskade läuft wieder, und rot_hinweis sagt dem Berater, was er fragt.

Welle S123 (Kit-BL-780): Zeigt die Probe des Kits den Fehler schon (werkbank.py absturzprobe: jede Seite, jedes
Formular, seit Welle S122 auch der Blick in den Browser), genügt eine Zeile Probe: <Titel>, wie die Probe sie nennt,
ohne Block: Probe.fund lässt sie noch einmal laufen, legt den Fund mit ihrem Test an, und Frank behebt ihn; kein Modell
schreibt dafür einen Test. In `Feld Q` fehlte am PC das Menü. Hätte der Owner es gemeldet, hätte das Modell einen Test
schreiben müssen, der nicht wissen kann, wie breit ein Fenster ist. Schreibt der Berater trotzdem einen Block, und er
nennt darin wörtlich, was die Probe zeigt, gilt ebenso deren Test (Probe.im_block).
"""
import ast
import contextlib
import os
import re
import sys
from datetime import date
from pathlib import Path

import absturzprobe
import axel
import bau
import bauauftrag
import bausteine
import diagramm
import dienstfelder
import doppel
import fakten
import frank
import handabnahme
import kitpfade
import sweep
import verschreiber
import wege
import zusagen

DATEI = "frankfix.md"
EXIT_OK = 0
EXIT_AUFRUF = 2
EXIT_FALSCH = 3
EXIT_LM = 4
EXIT_HALT = (EXIT_LM, 130)  # LM Studio nicht erreichbar, Strg+C: am Fehler liegt es nicht, er bleibt in der Datei
EXIT_NICHT = 6
MARKE = "Frank-Fix:"
VERWORFEN = "Verworfen:"
GEPRUEFT = "Geprüft:"
FREIGABE = "Geänderte Datei:"  # Welle S70 (Kit-BL-567)
_FUND = re.compile(r"Fund:\s*(HM-\d+)\s*")
_FREIGABE = re.compile(r"(?:-\s*)?Ge(?:ä|ae)nderte Datei:\s*`?([^\s`]+)`?\s*")
ROT = "Rot:"  # Welle S105 (Kit-BL-699): Rot: tests/test_x.py, auch mit ::test_y oder Dateien des Codes dahinter
HEUTE = "Test anpassen:"  # Welle S105 (Kit-BL-724): dieselbe Zeile, wenn gelten soll, was das Programm heute tut
_PROBE = re.compile(rf"(?:-\s*)?{absturzprobe.PROBE}\s*(\S.*?)\s*")  # Welle S123 (Kit-BL-780)
_ROT = re.compile(r"(?:-\s*)?(Rot|Test anpassen):\s*`?([^\s`:,]+\.py)(?:::[^\s`,]+)?`?((?:\s*,\s*`?[^\s`,]+`?)*)\s*")
# Welle S89 (Kit-BL-625): „eine Meldung“, auch mit bis zu drei Wörtern dazwischen, und was als ihr Text gilt
_MELDUNG = re.compile(r"\bein(?:e|en|em|er)?\s+(?:[\w-]+,?\s+){0,3}?"
                      r"(?:\w*meldung|\w*hinweis|\w*warnung|Fehlertext)\b", re.IGNORECASE)
_ZITAT = re.compile(r"„[^“”\"]+[“”\"]|\"[^\"]+\"|»[^«]+«")
_WORTE = re.compile(r"[^\W\d_]{2,} [^\W\d_]{2,}")
OHNE_TEST = ("Es gibt keinen Test, der Fehler ist also weder gezeigt noch widerlegt; sag das dem Menschen. Dann "
             "fasst du Reproschritte und Erwartung genauer, mit dem Text oder Wert, der dastehen soll, schreibst den "
             "Block neu in {pfad} und fährst den Frank-Fix noch einmal. Entsteht wieder kein Test, behebt ihn die "
             "nächste Kaskade (Kit-BL-625).")
AUFRUF = "Aufruf: werkbank.py frankfix [--verwerfen <notiz oder HM-n>] [--geprueft <notiz>]"


class FrankfixFalsch(Exception):
    """Die Datei des Frank-Fixes, eine Notiz oder ein Block ist nicht in Ordnung; der Text sagt, was."""


def pfad():
    """Der Pfad der Datei, relativ zur Wurzel, mit /."""
    return f"{kitpfade.planordner()}/{DATEI}"


def notizordner():
    return Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen")


def notiz_pfad(wurzel, notiz):
    """Wo eine Notiz liegt, die frankfix.md (Aus:) oder der Aufruf nennt (Welle S76a, Kit-BL-574): ab der Wurzel, wie
    stand sie nennt (notizen/marv/x.md), sonst ab dem Notizordner, wie fakten sie nennt (marv/x.md); absolut, wie
    sie ist. None, wenn sie an keiner der Stellen liegt."""
    notiz = Path(notiz)
    if notiz.is_absolute():
        return notiz if notiz.is_file() else None
    ordner = notizordner()
    ordner = ordner if ordner.is_absolute() else Path(wurzel) / ordner
    return next((p for p in (Path(wurzel) / notiz, ordner / notiz) if p.is_file()), None)


def _fehlt(notiz):
    """Der Satz, wenn eine Notiz an keiner Stelle liegt: beide Stellen, an denen sie gesucht wurde."""
    return (f"die Notiz {notiz} fehlt: weder ab der Wurzel noch unter {notizordner().as_posix()}/ (der Pfad, wie "
            "stand oder fakten ihn nennen)")


def zeile(bahn=None):
    """Der Befehl für den Menschen, wie die anderen Zeilen von stand: ohne OPENROUTER_API_KEY, mit der Exit-Zahl."""
    import aushaertung  # spät: die Bahnen der Zeilen
    if aushaertung._bahn(bahn) == "pwsh":
        return f"{aushaertung.OHNE_SCHLUESSEL_PWSH}python team/werkbank/werkbank.py frankfix" + aushaertung.ENDE["pwsh"]
    return "env -u OPENROUTER_API_KEY python3 team/werkbank/werkbank.py frankfix" + aushaertung.ENDE["bash"]


def _gehoert_dazu(eintrag, kopf, davor):
    """Gehört der Block mit dieser Kopfzeile zum Fehler vor ihm? Unter einer Zeile Aus: ja; unter einer Zeile Probe:,
    wenn er direkt darunter steht (davor ist sie) oder denselben Titel trägt. Sonst ist er ein eigener Fehler."""
    if "zeilen" in eintrag or "block" in eintrag:
        return False
    return eintrag["art"] == "notiz" or eintrag["art"] == "probe" and bool(
        _PROBE.fullmatch(davor.strip()) or absturzprobe.aehnlich(kopf[4:], [eintrag["probe"]]) is not None)


def eintraege(inhalt):
    """Die Fehler der Datei in ihrer Folge, je {"art": "notiz" oder "block", "text": die Zeile Aus oder der Block mit
    seiner Zeile Gemeldet davor, "notiz", "gemeldet"}. Ein Block reicht von seiner Zeile ### bis vor die nächste Zeile
    ###, Aus: oder Gemeldet:. Steht ein Block ohne eigene Zeile Gemeldet gleich unter einer Zeile Aus:, gehört er zu
    dieser Vermutung (Welle S65, Kit-BL-555): Im Feld schrieb der Berater zu jeder Zeile Aus: ihren Block noch einmal,
    und jeder Fehler stand doppelt da. Welle S70 (Kit-BL-567): Eine Zeile Fund: HM-<n> ist ein Fehler mit der Art
    "fund" und hm; eine Zeile Geänderte Datei: <Pfad> gehört zum Fehler davor (unter geaendert) und beendet einen
    Block. Welle S76a (Kit-BL-574): Eine Zeile mit ``` beendet einen Block und gehört nicht dazu; der Berater setzt
    den Block in einen Zaun wie im Briefing, und der schließende Zaun landete sonst im Fund im Beutebuch. Welle S105
    (Kit-BL-699): Eine Zeile Rot: <Testdatei> ist ein Fehler mit der Art "rot", der Testdatei unter rot und, was an
    Dateien des Codes dahinter steht, unter code; heute sagt, ob die Zeile Test anpassen: heißt (Kit-BL-724). Welle S123
    (Kit-BL-780): Eine Zeile Probe: <Titel> ist ein Fehler mit der Art "probe" und dem Titel unter probe; ein Block
    direkt darunter oder mit demselben Titel gehört zu ihm (_gehoert_dazu)."""
    ergebnis, block, gemeldet, vorher = [], None, "", ""
    for zeile_ in inhalt.replace("\r\n", "\n").split("\n"):
        aus = re.fullmatch(r"Aus:\s*(\S+\.md)\s*", zeile_)
        meldung = re.fullmatch(r"Gemeldet:\s*(.+?)\s*", zeile_)
        fund_ = _FUND.fullmatch(zeile_.strip())
        frei = _FREIGABE.fullmatch(zeile_.strip())
        rot = _ROT.fullmatch(zeile_.strip())
        probe = _PROBE.fullmatch(zeile_.strip())
        zaun = zeile_.lstrip().startswith("```")
        davor, vorher = vorher, zeile_
        if aus or meldung or fund_ or frei or rot or probe or zaun or zeile_.startswith("### "):
            if block is not None:
                ergebnis.append(block)
                block = None
        if zaun:
            continue
        if aus:
            ergebnis.append({"art": "notiz", "text": zeile_.strip(), "notiz": aus.group(1), "gemeldet": ""})
            gemeldet = ""
        elif fund_:
            ergebnis.append({"art": "fund", "text": f"Fund: {fund_.group(1)}", "notiz": "", "gemeldet": "",
                             "hm": fund_.group(1), "geaendert": []})
            gemeldet = ""
        elif rot:
            ergebnis.append({"art": "rot", "text": zeile_.strip(), "notiz": "", "gemeldet": "", "rot": rot.group(2),
                             "code": re.findall(r"[^\s`,]+", rot.group(3)), "heute": rot.group(1) != ROT[:-1]})
            gemeldet = ""
        elif probe:
            ergebnis.append({"art": "probe", "text": f"Gemeldet: {gemeldet}\n" * bool(gemeldet) + zeile_.strip(),
                             "notiz": "", "gemeldet": gemeldet, "probe": probe.group(1)})
            gemeldet = ""
        elif frei:
            if not ergebnis:
                ergebnis.append({"art": "fund", "text": "", "notiz": "", "gemeldet": "", "hm": "", "geaendert": []})
            eintrag = ergebnis[-1]
            eintrag.setdefault("geaendert", []).append(frei.group(1))
            eintrag["text"] = ((eintrag["text"].rstrip("\n") + "\n") if eintrag["text"] else "") + \
                f"{FREIGABE} {frei.group(1)}"
        elif meldung:
            gemeldet = meldung.group(1)
        elif zeile_.startswith("### ") and not gemeldet and ergebnis and _gehoert_dazu(ergebnis[-1], zeile_, davor):
            block = ergebnis.pop()  # der Block dieser Vermutung oder dieses Funds, so wie der Berater ihn faßte
            block.update(text=block["text"] + "\n" + zeile_, zeilen=[zeile_])
        elif zeile_.startswith("### "):
            kopf = f"Gemeldet: {gemeldet}\n" if gemeldet else ""
            block = {"art": "block", "text": kopf + zeile_, "notiz": "", "gemeldet": gemeldet, "zeilen": [zeile_]}
            gemeldet = ""
        elif block is not None:
            block["zeilen"].append(zeile_)
            block["text"] += "\n" + zeile_
    if block is not None:
        ergebnis.append(block)
    for e in ergebnis:
        if "zeilen" in e:
            e["text"] = e["text"].rstrip("\n")
            e["block"] = "\n".join(e.pop("zeilen")).strip()
    return ergebnis


def lesen(wurzel):
    """Die Fehler aus <Plan-Ordner>/frankfix.md (eintraege); FrankfixFalsch, wenn die Datei fehlt oder keinen nennt."""
    try:
        inhalt = (Path(wurzel) / pfad()).read_text(encoding="utf-8")
    except OSError:
        raise FrankfixFalsch(f"kein Frank-Fix angelegt: {pfad()} fehlt") from None
    liste = eintraege(inhalt)
    if not liste:
        raise FrankfixFalsch(f"{pfad()} nennt keinen Fehler: je Fehler eine Zeile Aus: <notiz>, eine Zeile {ROT} "
                             f"<Testdatei> oder {HEUTE} <Testdatei>, eine Zeile {absturzprobe.PROBE} <Titel>, wie "
                             "werkbank.py absturzprobe sie nennt, oder einen Block ### <Titel> mit einer Zeile "
                             "Gemeldet: darüber")
    return liste


def ohne_text(block):
    """Welle S89 (Kit-BL-625): die Stelle der Erwartung, die eine Meldung verspricht, ohne ihren Text zu nennen (etwa
    „einer Meldung“), sonst "". Als Text gilt, was nach der Zusicherung in Anführungszeichen steht, außerhalb von
    Code, oder nach der Meldung in Backticks mit mehr als einem Wort."""
    m = re.search(r"^- \*\*Erwartung\*\*:(.*?)(?=^- \*\*|\Z)", block, re.MULTILINE | re.DOTALL)
    rest = re.sub(r"^\s*Zusicherung\s+(?:\"[^\"]*\"|„[^“”\"]*[“”\"])\s*:?", "", m.group(1)) if m else ""
    frei = re.sub(r"`[^`]*`", lambda c: "`" * len(c.group(0)), rest)  # Code gleich lang ausblenden
    stelle = _MELDUNG.search(frei)
    if not stelle or _ZITAT.search(frei) or any(
            c.start() > stelle.start() and _WORTE.search(c.group(0)) for c in re.finditer(r"`[^`]*`", rest)):
        return ""
    return " ".join(stelle.group(0).split())


def quelle(wurzel, eintrag):
    """(Block, Rolle) eines Fehlers: aus einer Notiz ihr Block unter ## Antwort und harry oder marv, sonst der Block
    der Datei und mensch. Ein Block des Beraters, der eine Meldung ohne ihren Text verspricht, gilt nicht (S89)."""
    stelle = ohne_text(eintrag.get("block", ""))
    if stelle:
        raise FrankfixFalsch(f"die Erwartung verspricht „{stelle}“, nennt aber ihren Text nicht; so entsteht kein "
                             "Test. Schreib den Text in „…“ dazu, etwa „Der Betrag ist zu groß.“, committe und sag "
                             "ihn dem Menschen (Kit-BL-625)")
    if eintrag["art"] == "block":
        return verschreiber.im_projekt(wurzel, eintrag["block"]), "mensch"  # Welle S93 (Kit-BL-667)
    notiz = Path(eintrag["notiz"])
    ort = notiz_pfad(wurzel, notiz)
    try:
        if ort is None:
            raise OSError
        text = ort.read_text(encoding="utf-8")
    except OSError:
        raise FrankfixFalsch(_fehlt(eintrag["notiz"])) from None
    if not text.startswith("# Vermutung"):
        raise FrankfixFalsch(f"{eintrag['notiz']} ist keine Vermutung (erste Zeile # Vermutung …)")
    teile = text.replace("\r\n", "\n").split("\n## Antwort\n", 1)
    if len(teile) < 2:
        raise FrankfixFalsch(f"{eintrag['notiz']} hat keinen Abschnitt ## Antwort")
    rolle = notiz.parent.name
    return eintrag.get("block") or teile[1].strip(), rolle if rolle in sweep.NAME else "mensch"


def fund_aus(text, wurzel):
    """Der Fund (wie sweep.lies_antwort) und die Dateien des Fixes aus einem Block: der Titel ohne eine Nummer davor
    (### HM-2 — …, wie in einer Notiz), die Dateien aus der Zeile Ort des Fixes, nur unter dem Produktivcode und
    vorhanden; FrankfixFalsch sonst."""
    zeilen = text.replace("\r\n", "\n").strip().split("\n")
    zeilen[0] = re.sub(r"^###\s+HM-\d+\s+—\s+", "### ", zeilen[0])
    try:
        fund = sweep.lies_antwort("\n".join(zeilen))
    except sweep.FormFalsch as e:
        raise FrankfixFalsch(f"der Block ist nicht in Form: {e}") from None
    if fund is None:
        raise FrankfixFalsch("der Block sagt KEIN FUND")
    ort = next((z for z in zeilen if z.startswith("- **Ort des Fixes**:")), "")
    basis = kitpfade.produktivcode().strip("/")
    eigene = [p for p in dict.fromkeys(re.findall(r"`([^`]+)`", ort))
              if p.startswith(f"{basis}/") and (Path(wurzel) / p).is_file()]
    if not eigene:
        raise FrankfixFalsch(f"die Zeile - **Ort des Fixes**: nennt keine vorhandene Datei unter {basis}/ in Backticks")
    return fund, eigene


def anlegen(wurzel, block, rolle, herkunft):
    """Trägt den Fund ins Beutebuch ein und legt Franks Auftrag mit rotem Reproducer an, wie sweep.pruefe_punkt:
    (Exit, Meldung, HM-<n> oder None). Steht derselbe Fund schon offen da (gleiche Zusage, gleicher Ort, Status an
    Frank übergeben oder schon bei Axel), etwa nach einem Abbruch, gilt dieser. Ohne roten Test bleibt das Beutebuch,
    wie es war."""
    wurzel = Path(wurzel)
    fund, eigene = fund_aus(block, wurzel)
    buch = wurzel / frank.BEUTEBUCH
    text = buch.read_text(encoding="utf-8")
    gleich = sweep.doppel(text, fund, eigene)
    if gleich:
        status = frank.fund(text, gleich)["status"]
        if status in (frank.OFFEN, frank.AN_AXEL, frank.FIX_PLAN):  # die letzten zwei seit Welle S98 (Kit-BL-697)
            return EXIT_OK, f"Fund {gleich} steht schon im Beutebuch ({status})", gleich
        return EXIT_NICHT, f"Doppel von {gleich} ({status}): kein neuer Fund", None
    hm = sweep.next_id(wurzel)
    inhalte = {p: (wurzel / p).read_text(encoding="utf-8", errors="replace") for p in eigene}
    angreifer = "Mensch (Frank-Fix)" if rolle == "mensch" else f"{sweep.NAME[rolle]} (lokal, Frank-Fix)"
    neu = sweep.block(hm, rolle, fund, eigene, sweep.ziel(hm, eigene), f"Frank-Fix (werkbank.py frankfix), {herkunft}",
                      sweep.ort_namen(fund, inhalte), angreifer=angreifer)
    buch.write_text(sweep.anhaengen(text, neu), encoding="utf-8", newline="\n")
    try:
        f = frank.fund(buch.read_text(encoding="utf-8"), hm)
        code, meldung = frank.auftrag_anlegen(wurzel, f, *frank.pruefe(f, wurzel))
        if code == 0:
            bausteine.committe(wurzel, [frank.BEUTEBUCH], f"docs(beute): Frank-Fix: {hm} — {fund['titel']}")
            return EXIT_OK, f"Fund {hm}", hm
    except (frank.FrankFalsch, bauauftrag.AuftragFalsch) as e:
        code, meldung = EXIT_FALSCH, str(e)
    except BaseException:
        bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", frank.BEUTEBUCH)
        raise
    bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", frank.BEUTEBUCH)
    if code == 130:
        raise KeyboardInterrupt
    return (EXIT_LM if code == 4 else EXIT_NICHT), meldung, None


def probe_moeglich(wurzel):
    """Welle S123 (Kit-BL-780): Eine Zeile Probe: gilt nur, wo das Kit das Programm selbst bedient; sonst
    FrankfixFalsch."""
    if wege.stack_oder_python(wurzel) not in ("js", "php", "flutter"):
        raise FrankfixFalsch(f"eine Zeile {absturzprobe.PROBE} gibt es nur in JavaScript, PHP und Flutter; schreib den "
                             "Fehler als Block (Kit-BL-780)")


class Probe:
    """Die Probe des Kits in einem Lauf von frankfix (Welle S123, Kit-BL-780): Sie läuft erst, wenn sie jemand braucht,
    und noch einmal, wenn sich ein Fund von vorhin nicht mehr zeigt; dann hat ihn ein Fix davor mit behoben."""

    def __init__(self, wurzel):
        self.wurzel, self.funde, self.gesehen = Path(wurzel), None, []

    def laufen(self):
        """Alles, was sie heute zeigt, auch was schon einmal beim Menschen lag: Jetzt gilt sein neues Wort."""
        probe_moeglich(self.wurzel)
        self.funde, satz = absturzprobe._pruefen(self.wurzel, alle=True)
        if not satz or "nicht gelaufen" in satz:
            self.funde = None
            raise FrankfixFalsch(satz or "die Probe des Kits lief nicht (Kit-BL-780)")
        print(satz, flush=True)
        self.gesehen += [t for t in self.titel() if t not in self.gesehen]

    def titel(self):
        return [absturzprobe.titel_von(a) for a in self.funde or ()]

    def fund(self, titel, gemeldet=""):
        """Der Fund, den eine Zeile Probe: <Titel> meint, mit dem Test, den das Kit dazu hat: (Exit, Meldung, HM-<n>
        oder None). Exit 0 ohne Fund: Er ist mit einem Fix aus diesem Lauf schon behoben. FrankfixFalsch, wenn die Probe
        nicht läuft oder ihn nicht zeigt; dann steht da, was sie zeigt."""
        hm = _steht_schon(self.wurzel, titel)
        if hm:
            return EXIT_OK, f"Fund {hm} steht schon im Beutebuch", hm
        wer = "Mensch (Frank-Fix)" if gemeldet else "Absturzprobe des Kits (lokal, Frank-Fix)"
        stand = "Frank-Fix (werkbank.py frankfix), " + (f"gemeldet vom Menschen: „{gemeldet}“, " * bool(gemeldet)) + \
            "gezeigt von der Probe des Kits"
        for von_vorhin in (self.funde is not None, False):
            if not von_vorhin:
                self.laufen()
            a = absturzprobe.gemeint(self.funde, titel)
            hm, meldung = absturzprobe.anlegen(self.wurzel, a, wer, stand) if a else (None, "")
            if hm or not von_vorhin:
                break
        if a:
            return (EXIT_OK if hm else EXIT_NICHT), meldung, hm
        if absturzprobe.aehnlich(titel, self.gesehen) is not None:
            return EXIT_OK, "mit einem Fix aus diesem Lauf schon behoben, die Probe zeigt es nicht mehr", None
        raise FrankfixFalsch("das zeigt die Probe des Kits nicht" + (
            f"; sie zeigt: {self.zeilen()}. Schreib genau so eine Zeile (Kit-BL-780)" if self.funde else
            " mehr, und auch sonst nichts; nimm die Zeile aus der Datei und sag es dem Menschen (Kit-BL-780)"))

    def zeilen(self):
        return "; ".join(f"„{absturzprobe.PROBE} {t}“" for t in self.titel())

    def im_block(self, block):
        """Der Titel des Funds, den ein Block des Beraters meint, weil er den Titel oder einen Satz der Probe wörtlich
        nennt; sonst "". Nur in JavaScript, dort läuft sie in Sekunden."""
        if self.funde is None:
            if wege.stack_oder_python(self.wurzel) != "js":
                return ""
            try:
                self.laufen()
            except FrankfixFalsch as e:
                print(e, flush=True)
                return ""
        return next((absturzprobe.titel_von(a) for a in self.funde if absturzprobe.genannt(a, block)), "")


def _steht_schon(wurzel, titel):
    """Der offene Fund mit diesem Titel im Beutebuch, etwa nach einem Abbruch, sonst ""."""
    text = (Path(wurzel) / frank.BEUTEBUCH).read_text(encoding="utf-8")
    for block in re.split(r"(?m)^(?=### )", text):
        kopf = re.match(r"### (HM-\d+) — (.+)", block)
        status = re.search(r"(?m)^- \*\*Status\*\*:\s*(.+?)\s*$", block)
        if kopf and status and status.group(1) in (frank.OFFEN, frank.AN_AXEL, frank.FIX_PLAN) \
                and absturzprobe.aehnlich(titel, [kopf.group(2)]) is not None:
            return kopf.group(1)
    return ""


def rot_pruefen(wurzel, eintrag):
    """Welle S105 (Kit-BL-699): die Dateien des Codes, die Frank zu einer Zeile Rot: ändern darf. FrankfixFalsch, wenn
    es die Testdatei nicht gibt, sie nicht im Test-Ordner liegt oder sie nicht sagt, welchen Code sie prüft."""
    wurzel, datei = Path(wurzel), eintrag["rot"]
    zeile_ = f"{HEUTE if eintrag.get('heute') else ROT} {datei}"
    if not kitpfade.unter(datei, kitpfade.testordner()) or not Path(datei).name.startswith("test_"):
        raise FrankfixFalsch(f"{zeile_} ist keine Testdatei unter {kitpfade.testordner()}/ (Kit-BL-699)")
    if not (wurzel / datei).is_file():
        raise FrankfixFalsch(f"{zeile_} gibt es nicht (Kit-BL-699)")
    basis = kitpfade.produktivcode()
    fremd = [p for p in eintrag["code"] if not kitpfade.unter(p, basis) or not (wurzel / p).is_file()]
    if fremd:
        raise FrankfixFalsch(f"{zeile_}: {', '.join(fremd)} liegt nicht unter {basis}/ (Kit-BL-699)")
    return eintrag["code"] or code_zum_test(wurzel, (wurzel / datei).read_text(encoding="utf-8", errors="replace"))


def code_zum_test(wurzel, text):
    """Welle S105 (Kit-BL-699): die Dateien des Produktivcodes, die ein Test text beim Namen nennt oder lädt; gibt es
    nur eine Datei, diese."""
    basis = kitpfade.produktivcode().strip("/")
    alle = [p for p in bausteine.git(wurzel, "ls-files", "--", basis).splitlines()
            if Path(p).suffix in (".py", ".sh", ".js", ".php", ".dart", ".ps1", ".html", ".css")]
    geladen = set()
    for m in re.finditer(r"^\s*(?:from\s+([\w.]+)\s+import\s+([\w, ]+)|import\s+([\w., ]+))", text, re.MULTILINE):
        geladen.update(re.findall(r"\w+", " ".join(t for t in m.groups() if t)))
    da = [p for p in alle if re.search(rf"(?<![\w.-]){re.escape(Path(p).name)}(?![\w-])", text)
          or p.endswith(".py") and Path(p).stem in geladen]
    return da or (alle if len(alle) == 1 else [])


def _ohne_tests(text, weg):
    """Der Text einer Testdatei ohne die Testfunktionen, deren Name in weg steht, samt Dekoratoren und den Kommentaren
    gleich darüber."""
    zeilen, raus = text.replace("\r\n", "\n").split("\n"), set()
    for knoten in ast.parse(text).body:
        if isinstance(knoten, (ast.FunctionDef, ast.AsyncFunctionDef)) and knoten.name in weg:
            von = min([knoten.lineno, *(d.lineno for d in knoten.decorator_list)]) - 1
            while von and zeilen[von - 1].startswith("#"):
                von -= 1
            raus.update(range(von, knoten.end_lineno))
    return re.sub(r"\n{4,}", "\n\n\n", "\n".join(z for i, z in enumerate(zeilen) if i not in raus)).rstrip("\n") + "\n"


def rot_teilen(text, rote):
    """Welle S105 (Kit-BL-699): (die Datei ohne ihre roten Tests, oder None, wenn keiner bliebe; eine Datei nur mit den
    roten). Namen, Fixtures und Importe stehen in beiden. Stehen Tests in Klassen, geht die ganze Datei mit."""
    tests = [k.name for k in ast.parse(text).body if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef))
             and k.name.startswith("test")]
    gruene = [n for n in tests if n not in rote]
    if not gruene or not set(rote) <= set(tests):
        return None, text
    return _ohne_tests(text, set(rote)), _ohne_tests(text, set(gruene))


def rot_offen(text, datei):
    """Die Nummer des offenen Funds, den ein abgebrochener Lauf zu Rot: datei schon anlegte, sonst None."""
    for hm in frank.offene(text, (frank.OFFEN, frank.AN_AXEL, frank.FIX_PLAN)):
        try:
            if f"({ROT} {datei})" in frank.fund(text, hm)["block"]:
                return hm
        except frank.FrankFalsch:
            continue
    return None


def rote_faelle(ausgabe):
    """Die roten Tests aus der Ausgabe von pytest, je Test sein Name ohne die Datei, jeder einmal."""
    return list(dict.fromkeys(m.group(1) for m in re.finditer(r"^FAILED \S+?::(\S+)", ausgabe, re.MULTILINE)))


def rot_anlegen(wurzel, eintrag):
    """Welle S105 (Kit-BL-699): aus den roten Tests einer Datei ein Fund mit ihnen als Reproducer: (Exit, Meldung,
    HM-<n> oder None). Exit 0 ohne Nummer: Die Datei ist grün. Bei jedem Grund bleibt der Baum, wie er war."""
    wurzel, datei = Path(wurzel), eintrag["rot"]
    buch = wurzel / frank.BEUTEBUCH
    alt = buch.read_text(encoding="utf-8")
    schon = rot_offen(alt, datei)
    if schon:
        return EXIT_OK, f"Fund {schon} steht schon im Beutebuch", schon
    eigene = rot_pruefen(wurzel, eintrag)
    erg = bausteine.abnahme(wurzel, [datei])
    if erg["code"] == 0:
        return EXIT_OK, f"{datei} ist grün, nichts zu beheben", None
    text = (wurzel / datei).read_text(encoding="utf-8")
    faelle = rote_faelle(erg["ausgabe"])
    if erg["code"] != 1 or not faelle or erg.get("sammelfehler") or erg.get("fehler"):
        return EXIT_NICHT, (f"{datei} lässt sich nicht laden oder scheitert vor dem ersten Test; das behebt kein "
                            f"Frank-Fix. Sag dem Menschen, was fehlt: {bau.rote_tests(erg['ausgabe']) or 'siehe oben'} "
                            f"(Kit-BL-699)\n{erg['ausgabe'][-1500:]}"), None
    if not eigene:
        return EXIT_NICHT, (f"{datei} sagt nicht, welchen Code sie prüft. Schreib ihn dahinter: {ROT} {datei}, "
                            f"{kitpfade.produktivcode()}/<datei> (Kit-BL-699)"), None
    rest, rote = rot_teilen(text, [re.split(r"[\[:]", f)[0] for f in faelle])
    woran = [" ".join(z[1:].split()) for z in erg["ausgabe"].splitlines() if z.startswith("E ") and z[1:].strip()]
    hm = sweep.next_id(wurzel)
    ziel = f"{kitpfade.testordner().strip('/')}/test_{hm.lower().replace('-', '')}_{Path(datei).stem[5:]}.py"
    # Kit-BL-724: Der Titel wird der Commit; „3 Tests sind rot“ las der Berater als „Frank hat die Tests angepasst“
    fund = {"titel": f"Das Programm tut nicht mehr, was {'ein Test' if len(faelle) == 1 else f'{len(faelle)} Tests'} "
                     f"in {datei} {'verlangt' if len(faelle) == 1 else 'verlangen'}",
            "Schweregrad": "mittel",
            "Reproschritte": [f"1. `{Path(sys.executable).name} -m pytest -q {datei}`"],
            "Erwartung": [f'Zusicherung "{datei} besteht wieder": Diese Tests bestanden bisher und prüfen, was gilt; '
                          "der Code hält es wieder ein."],
            "Realität": [f"rot: {', '.join(faelle[:8])}" + (" …" if len(faelle) > 8 else ""), *woran[:6]]}
    block = sweep.block(hm, "mensch", fund, eigene, ziel, f"Frank-Fix (werkbank.py frankfix), ({ROT} {datei})",
                        angreifer="Mensch (Frank-Fix)")
    try:
        buch.write_text(sweep.anhaengen(alt, block), encoding="utf-8", newline="\n")
        f = frank.fund(buch.read_text(encoding="utf-8"), hm)
        code, meldung = frank.auftrag_anlegen(wurzel, f, *frank.pruefe(f, wurzel), test=rote, schon_rot=True)
        if code == 0:
            if rest is None:
                (wurzel / datei).unlink()
            else:
                (wurzel / datei).write_text(rest, encoding="utf-8", newline="\n")
            bausteine.committe(wurzel, [frank.BEUTEBUCH, datei], f"docs(beute): Frank-Fix: {hm} — {fund['titel']}")
            return EXIT_OK, f"Fund {hm}", hm
    except (frank.FrankFalsch, bauauftrag.AuftragFalsch) as e:
        code, meldung = EXIT_FALSCH, str(e)
    except BaseException:
        bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", frank.BEUTEBUCH, datei)
        raise
    bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", frank.BEUTEBUCH, datei)
    return (EXIT_LM if code == 4 else EXIT_NICHT), meldung, None


def rot_hinweis(wurzel, hm):
    """Welle S105 (Kit-BL-699): was der Berater fragt, wenn Frank einen Fund aus einer Zeile Rot: nicht behob; sonst
    leer. Nennt Axel den Test selbst als Ursache, passt er nicht mehr."""
    try:
        f = frank.fund((Path(wurzel) / frank.BEUTEBUCH).read_text(encoding="utf-8"), hm)
    except (OSError, UnicodeDecodeError, frank.FrankFalsch):
        return ""
    if f"({ROT} " not in f["block"]:
        return ""
    akte = reproducer_akte(wurzel, hm)
    aufgeben = f"werkbank.py frankfix --verwerfen {hm}"
    return ("Der rote Test liegt jetzt bei Franks Auftrag statt in der Suite; die nächste Kaskade läuft also wieder. "
            + (f"Axel nennt den Test selbst als Ursache ({akte}): Er passt nicht mehr zu dem, was gelten soll. Frag "
               f"den Menschen, mit dem Befund in einem Satz: A (empfohlen) — den Test aufgeben ({aufgeben}); B — die "
               "nächste Kaskade behebt es." if akte else
               "Sag dem Menschen in einem Satz, was der Test prüft, und frag ihn: A (empfohlen) — die nächste Kaskade "
               f"behebt es, {hm} kommt in ihren Auftrag; B — den Test aufgeben ({aufgeben}).") + " (Kit-BL-699)")


def nur_rote(wurzel):
    """Welle S105 (Kit-BL-699): ob der angelegte Frank-Fix nur Zeilen Rot: hat. So einer wartet auf keine Kaskade: Mit
    einem roten Test baut sie ohnehin nicht."""
    try:
        return all(e["art"] == "rot" for e in lesen(wurzel))
    except FrankfixFalsch:
        return False


def von_hand(wurzel, dateien):
    """Welle S105 (Kit-BL-724): (Commit, Betreff) der letzten Änderung am Code, den die Testdateien prüfen, wenn sie
    jünger ist als die letzte an den Tests selbst und nicht vom Kit kommt (keine Zeile Werkbank-Plan:, keine Nummer
    Kit-BL-); sonst None."""
    wurzel, code = Path(wurzel), set()
    for datei in dateien:
        with contextlib.suppress(OSError):
            code.update(code_zum_test(wurzel, (wurzel / datei).read_text(encoding="utf-8", errors="replace")))
    code = sorted(code) or [kitpfade.produktivcode()]
    try:
        letzter = bausteine.git(wurzel, "log", "-1", "--format=%h", "--", *code, *dateien).strip()
        am_code = bausteine.git(wurzel, "log", "-1", "--format=%h", "--", *code).strip()
        text = bausteine.git(wurzel, "log", "-1", "--format=%s%n%b", "--", *code)
    except bausteine.BausteinFehler:
        return None
    if not letzter or letzter != am_code or "Werkbank-Plan:" in text or "Kit-BL-" in text:
        return None
    return am_code, text.split("\n", 1)[0].strip()


def rot_frage(wurzel, dateien):
    """Welle S105 (Kit-BL-699, Kit-BL-724): was der Berater tut, wenn Tests ohne eine Kaskade rot sind. Es gibt zwei
    Wege, und welcher gilt, weiß nur der Mensch: Das Programm soll bleiben, wie es heute ist, und der Test passt sich
    an; oder Frank bringt das Programm zurück. Hat zuletzt jemand das Programm von Hand geändert, ist der erste die
    Empfehlung, sonst der zweite."""
    je = "der Zeile" if len(dateien) == 1 else "je einer Zeile"
    heute, zurueck = (", ".join(f"„{wie} {d}“" for d in dateien[:6]) for wie in (HEUTE, ROT))
    hand = von_hand(wurzel, dateien)
    bleibt = f"das Programm bleibt, wie es heute ist, und das Kit passt den Test an ({pfad()} mit {je} {heute})"
    wieder = f"das Programm tut wieder, was der Test verlangt, und Frank ändert es ({pfad()} mit {je} {zurueck})"
    erster, zweiter = (bleibt, wieder) if hand else (wieder, bleibt)
    lage = (f"Das Programm änderte zuletzt jemand von Hand: {hand[0]} „{hand[1]}“. Lies den Test und git show {hand[0]}"
            if hand else "Lies den Test und den Code dazu")
    return (f"{lage}, sag dem Menschen in einem Satz, was der Test verlangt und was das Programm heute tut, und frag "
            f"ihn, was gelten soll; das entscheidet nur er, auch wenn sein A für die Kaskade noch gilt: A (empfohlen) — "
            f"{erster}; B — {zweiter}. In die Datei kommt sonst nichts. Du committest sie und fährst den Frank-Fix, "
            "danach denselben Lauf noch einmal")


def rot_weg(ausgabe, wurzel="."):
    """Welle S105 (Kit-BL-699): der Weg für den Berater (rot_frage), wenn die Ausgabe von pytest rote Tests nennt, die
    keine Kaskade rot machte; leer ohne einen."""
    dateien = list(dict.fromkeys(re.findall(r"^FAILED ([^\s:]+\.py)::", ausgabe, re.MULTILINE)))
    return f"Der Weg (Kit-BL-699): {rot_frage(wurzel, dateien)}." if dateien else ""


def beheben(wurzel, hm):
    """Wie die Fix-Phase für einen Fund: Frank; scheitert er und geht der Fund an Axel, ermittelt Axel, und liegt
    danach ein Fix-Plan vor, versucht es Frank mit der Akte noch einmal. Seit Welle S98 (Kit-BL-697) beginnt Axel,
    wenn ein abgebrochener Lauf den Fund schon an ihn gab, und erreicht er LM Studio nicht, gilt sein Exit.
    (Exit, Meldung, Status am Ende)."""
    code, meldung = (EXIT_NICHT, "") if _status(wurzel, hm) == frank.AN_AXEL else frank.frank(wurzel, hm)
    if code != 0 and _status(wurzel, hm) == frank.AN_AXEL:
        a_code, a_meldung = axel.axel(wurzel, hm)
        meldung = f"{meldung}\n{a_meldung}".strip()
        if a_code in EXIT_HALT:
            return a_code, meldung, _status(wurzel, hm)
        if a_code == 0 and _status(wurzel, hm) == frank.FIX_PLAN:
            code, f_meldung = frank.frank(wurzel, hm)
            meldung += "\n" + f_meldung
    return code, meldung, _status(wurzel, hm)


def _status(wurzel, hm):
    try:
        return frank.fund((Path(wurzel) / frank.BEUTEBUCH).read_text(encoding="utf-8"), hm)["status"]
    except (OSError, frank.FrankFalsch):
        return ""


def notiz_markieren(wurzel, notiz, marke, text):
    """Hängt der Notiz eine Zeile <marke> <Datum> — <text> an; die Notizen liegen außerhalb von git."""
    pfad_ = notiz_pfad(wurzel, notiz) or (Path(notiz) if Path(notiz).is_absolute() else Path(wurzel) / notiz)
    with pfad_.open("a", encoding="utf-8", newline="\n") as datei:
        datei.write(f"\n{marke} {date.today().isoformat()} — {text}\n")


def erledigt(text):
    """Ob eine Notiz schon einen Frank-Fix, den Entscheid, sie nicht weiter zu verfolgen, oder den Befund trägt, dass
    sie sich beim Ausprobieren nicht zeigt (Welle S67, Kit-BL-561)."""
    marken = "|".join(re.escape(m) for m in (MARKE, VERWORFEN, GEPRUEFT))
    return bool(re.search(rf"^(?:{marken}) ", text, re.M))


def offene_vermutungen(wurzel):
    """Die Vermutungen von Harry und Marv, deren Test nie lief (fakten.ungeprueft), ohne Frank-Fix und ohne Entscheid:
    je (Pfad relativ zur Wurzel, Titel, Reproschritte). Doppel eines Funds zählen nicht."""
    ordner = notizordner()
    ordner = ordner if ordner.is_absolute() else Path(wurzel) / ordner
    ergebnis = []
    for rolle in sorted(sweep.NAME):
        for datei in sorted((ordner / rolle).glob("*.md")):
            try:
                text = datei.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if not text.startswith("# Vermutung") or erledigt(text) or "Doppel von HM-" in text.split("\n## Punkt")[0]:
                continue
            if not fakten.ungeprueft(text):
                continue
            titel = next((re.sub(r"^###\s+(?:HM-\d+\s+—\s+)?", "", z) for z in text.split("\n") if z.startswith("### ")),
                         "")
            try:
                name = datei.relative_to(Path(wurzel)).as_posix()
            except ValueError:
                name = str(datei)
            ergebnis.append((name, titel, fakten.reproschritte(text)))
    return ergebnis


def _datei_ohne(wurzel, erste, wie="erledigt"):
    """Schreibt die Datei ohne den ersten Fehler neu (oder löscht sie, wenn keiner bleibt) und committet sie; der
    Commit sagt, wie es um den Fehler steht (wie): erledigt, kein Fund, ein Doppel oder der Status, an dem er hängt.
    Welle S66 (Kit-BL-556): Im Feld stand „HM-6 erledigt“ im Commit, und HM-6 war an den Menschen eskaliert."""
    datei = Path(wurzel) / pfad()
    rest = eintraege(datei.read_text(encoding="utf-8"))[1:]
    if rest:
        datei.write_text("# Frank-Fix\n\n" + "\n\n".join(e["text"] for e in rest) + "\n", encoding="utf-8",
                         newline="\n")
        bausteine.committe(wurzel, [pfad()], f"docs(frank): Frank-Fix: {erste} {wie}, {len(rest)} bleiben")
    else:
        bausteine.git(wurzel, "rm", "-q", "--", pfad())
        bausteine.git(wurzel, "commit", "-q", "-m", f"docs(frank): Frank-Fix: {erste} {wie}, keiner bleibt")


def _vermutung(wurzel, werte):
    """(notiz, None), wenn werte genau eine lesbare Vermutung nennen, sonst (None, Exit-Code) mit der Meldung."""
    if len(werte) != 1:
        print(f"werkbank: frankfix: {AUFRUF}", file=sys.stderr)
        return None, EXIT_AUFRUF
    notiz = werte[0]
    ort = notiz_pfad(wurzel, notiz)
    try:
        if ort is None:
            raise OSError
        text = ort.read_text(encoding="utf-8")
    except OSError:
        print(f"werkbank: frankfix: {_fehlt(notiz)}", file=sys.stderr)
        return None, EXIT_FALSCH
    if not text.startswith("# Vermutung"):
        print(f"werkbank: frankfix: {notiz} ist keine Vermutung", file=sys.stderr)
        return None, EXIT_FALSCH
    return notiz, None


def fund_verwerfen(wurzel, hm):
    """werkbank.py frankfix --verwerfen HM-<n> (Welle S88, Kit-BL-613): Der Mensch verfolgt einen offenen Fund nicht
    weiter. Der Status wird „überholt (vom Menschen nicht weiter verfolgt, AX-<n>)“, der Fund kommt aus dem Frank-Fix,
    wenn er darin steht, und beides ist ein Commit. Exit 3 bei einem unsauberen Baum, ohne den Fund oder wenn er schon
    abgeschlossen ist."""
    wurzel = Path(wurzel)
    try:
        if bausteine.unsauber(wurzel):
            raise FrankfixFalsch("Baum nicht sauber: erst committen oder aufräumen")
        f = frank.fund((wurzel / frank.BEUTEBUCH).read_text(encoding="utf-8"), hm)
        if (f["status"] or "").startswith(axel.ABGESCHLOSSEN):
            raise FrankfixFalsch(f"{hm} ist schon {f['status']}")
        akte = frank.akte(wurzel, hm)
        status = "überholt (vom Menschen nicht weiter verfolgt" + (f", {Path(akte).stem})" if akte else ")")
        pfade = [frank.BEUTEBUCH] + ([pfad()] if (wurzel / pfad()).is_file() else [])
        try:
            frank._status(wurzel, hm, status)
            aus_fix = ohne_fund(wurzel, hm)
            bausteine.committe(wurzel, [frank.BEUTEBUCH] + ([aus_fix] if aus_fix else []),
                               f"docs(beute): {hm} {status}" + (f"\n\n{hm} ist aus {aus_fix} genommen (Kit-BL-613)."
                                                                if aus_fix else ""))
        except BaseException:
            bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", *pfade)
            raise
    except (FrankfixFalsch, frank.FrankFalsch, bausteine.BausteinFehler) as e:
        print(f"werkbank: frankfix: {e}", file=sys.stderr)
        return EXIT_FALSCH
    except (OSError, UnicodeDecodeError):
        print(f"werkbank: frankfix: {frank.BEUTEBUCH} ist nicht lesbar", file=sys.stderr)
        return EXIT_FALSCH
    print(f"{hm}: {status}, committet" + (f"; aus {aus_fix} genommen" if aus_fix else "")
          + ". stand nennt den Fund nicht mehr (Kit-BL-613).")
    return EXIT_OK


def verwerfen(wurzel, werte):
    """werkbank.py frankfix --verwerfen <notiz>: Der Mensch verfolgt die Vermutung nicht weiter; mit HM-<n> einen Fund
    (fund_verwerfen, Welle S88)."""
    if len(werte) == 1 and re.fullmatch(r"HM-\d+", werte[0].strip(), re.IGNORECASE):
        return fund_verwerfen(wurzel, werte[0].strip().upper())
    notiz, code = _vermutung(wurzel, werte)
    if notiz is None:
        return code
    notiz_markieren(wurzel, notiz, VERWORFEN, "Entscheid des Menschen: nicht weiter verfolgen")
    print(f"Vermutung {notiz}: nicht weiter verfolgt, so vermerkt; stand nennt sie nicht mehr (Kit-BL-552).")
    return EXIT_OK


def geprueft(wurzel, werte):
    """werkbank.py frankfix --geprueft <notiz>: Die Reproschritte der Vermutung zeigen das erwartete Verhalten, ihr
    Fehler zeigt sich nicht (Welle S67, Kit-BL-561)."""
    notiz, code = _vermutung(wurzel, werte)
    if notiz is None:
        return code
    notiz_markieren(wurzel, notiz, GEPRUEFT, "zeigt sich nicht: die Reproschritte zeigen das erwartete Verhalten")
    print(f"Vermutung {notiz}: ausprobiert, der Fehler zeigt sich nicht, so vermerkt; stand nennt sie nicht mehr "
          "(Kit-BL-561).")
    return EXIT_OK


def akten_tests(wurzel, hm):
    """Welle S70 (Kit-BL-567): die Tests, die Axel in einer Akte zum Fund hm als Ursache nennt (Zeile Ursache: Test
    (<Pfad>)), je Pfad die erste Akte, die ihn nennt (<Akten-Ordner>/AX-<n>.md), in der Folge der Nummern."""
    ordner = Path(wurzel) / frank.AKTEN
    akten = sorted((int(m.group(1)), p) for p in (ordner.glob("AX-*.md") if ordner.is_dir() else [])
                   if (m := re.fullmatch(r"AX-(\d+)\.md", p.name)))
    ergebnis = {}
    for _, datei in akten:
        try:
            text = datei.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
        except OSError:
            continue
        if not text.split("\n", 1)[0].rstrip().endswith(f"(Bezug: {hm})"):
            continue
        m = re.search(r"^Ursache: Test \(([^)\s]+)\)", text, re.M)
        if m and m.group(1) not in ergebnis:
            ergebnis[m.group(1)] = f"{frank.AKTEN}/{datei.name}"
    return ergebnis


def _sperre(wurzel, f, datei):
    """Warum der Frank-Fix zum Fund f den Test datei nicht anpassen darf, oder leer (Kit-BL-567): Er ist keine
    vorhandene Testdatei, der Reproducer des Funds selbst oder der eines abgeschlossenen Funds (K33), oder er prüft
    wörtlich, was der Auftrag verlangt (zusagen.geschuetzt; Welle S88, Kit-BL-613)."""
    if datei == f["reproducer"]:  # Welle S77b (Kit-BL-578): zuerst, er liegt meist nur in Franks Plan-Ordner
        return f"{datei} ist der Reproducer-Test von {f['hm']} selbst; ihn passt kein Fix an"
    if not frank._TESTDATEI.fullmatch(datei) or not (Path(wurzel) / datei).is_file():
        return f"{datei} ist keine vorhandene Testdatei {kitpfade.testordner()}/test_*.py"
    zu = axel.abgeschlossener_fund(wurzel, datei, f["hm"])
    if zu:
        return f"{datei} ist der Reproducer-Test des abgeschlossenen Funds {zu}; den ändert nur der Architekt (K33)"
    texte = zusagen.geschuetzt(wurzel, f["hm"], datei)
    if texte:
        return (f"{datei} prüft wörtlich, was der Auftrag verlangt ({zusagen.in_anfuehrung(texte)}); ihn ändert nur ein "
                "neuer Auftrag (Kit-BL-613)")
    return ""


def feld_setzen(text, hm, dateien):
    """Das Beutebuch mit der Zeile Geänderte Datei im Block von hm, mit den Pfaden, die dort schon stehen, und
    dateien; neu vor der Zeile Reproducer-Test, ohne sie am Ende des Blocks (Kit-BL-567)."""
    zeilen = text.replace("\r\n", "\n").split("\n")
    start = next(i for i, z in enumerate(zeilen) if (m := frank._KOPF.match(z)) and m.group(1) == hm)
    ende = next((j for j in range(start + 1, len(zeilen)) if zeilen[j].startswith(("### ", "## "))), len(zeilen))
    alt = next((j for j in range(start + 1, ende) if frank._FREIGABE.match(zeilen[j])), None)
    vorher = re.findall(r"`([^`]+)`", frank._FREIGABE.match(zeilen[alt]).group(1)) if alt is not None else []
    zeile = (f"- **{frank.FREIGABE_FELD}**: " + ", ".join(f"`{d}`" for d in dict.fromkeys(vorher + list(dateien)))
             + " (freigegeben vom Menschen für den Frank-Fix, Kit-BL-567)")
    if alt is not None:
        zeilen[alt] = zeile
    else:
        ziel = next((j for j in range(start + 1, ende) if frank._REPRODUCER.match(zeilen[j])), None)
        if ziel is None:
            ziel = ende
            while ziel > start + 1 and not zeilen[ziel - 1].strip():
                ziel -= 1
        zeilen.insert(ziel, zeile)
    return "\n".join(zeilen)


def freigabe_pruefen(wurzel, hm, dateien):
    """Die Prüfungen von freigeben, ohne zu schreiben (Welle S77b): liefert den Fund; sonst FrankfixFalsch mit dem
    Grund, beim Reproducer des Funds selbst mit dem Weg (weg_reproducer)."""
    wurzel = Path(wurzel)
    if not hm:
        raise FrankfixFalsch(f"{FREIGABE} {', '.join(dateien)} steht unter keinem Fund: Darüber gehört die Zeile "
                             "Fund: HM-<n> des Funds, zu dem Axel den Test als Ursache nennt (Kit-BL-567)")
    try:
        f = frank.fund((wurzel / frank.BEUTEBUCH).read_text(encoding="utf-8"), hm)
    except (OSError, UnicodeDecodeError):
        raise FrankfixFalsch(f"{frank.BEUTEBUCH} ist nicht lesbar") from None
    except frank.FrankFalsch as e:
        raise FrankfixFalsch(str(e)) from None
    status = f["status"] or ""
    if status.startswith(axel.ABGESCHLOSSEN):
        raise FrankfixFalsch(f"{hm} ist {status}: nimm die Zeilen zu {hm} aus {pfad()}")
    if not dateien:
        raise FrankfixFalsch(f"Fund: {hm} ohne Zeile {FREIGABE} <Pfad>: Darunter steht je Test, den der Mensch für "
                             "den Frank-Fix freigibt, eine Zeile (Kit-BL-567)")
    genannt = akten_tests(wurzel, hm)
    for datei in dateien:
        grund = _sperre(wurzel, f, datei)
        if grund:
            weg = weg_reproducer(wurzel, hm) if datei == f["reproducer"] else zusagen.hinweis(wurzel, hm)
            raise FrankfixFalsch(f"{FREIGABE} {grund}" + (f". {weg}" if weg else ""))
        if datei not in genannt:
            raise FrankfixFalsch(f"{FREIGABE} {datei}: Keine Akte zu {hm} nennt ihn als Ursache (Ursache: Test "
                                 f"({datei})). Ein Frank-Fix passt nur einen Test an, den Axel als Ursache nennt "
                                 "(Kit-BL-567)")
    return f


def reproducer_akte(wurzel, hm):
    """Welle S77b (Kit-BL-578): die Akte, die den Reproducer-Test des Funds hm selbst als Ursache nennt
    (<Akten-Ordner>/AX-<n>.md), oder leer."""
    try:
        f = frank.fund((Path(wurzel) / frank.BEUTEBUCH).read_text(encoding="utf-8"), hm)
    except (OSError, UnicodeDecodeError, frank.FrankFalsch):
        return ""
    return akten_tests(wurzel, hm).get(f["reproducer"], "") if f["reproducer"] else ""


def weg_reproducer(wurzel, hm):
    """Welle S77b (Kit-BL-578): was der Berater tut, wenn Axel den Reproducer-Test des Funds hm selbst als Ursache
    nennt; ihn passt kein Frank-Fix an. Ist der Fund bewiesen behoben (doppel.beweis), die Frage nach überholt; sonst
    erst die Reproschritte ausprobieren."""
    b = doppel.beweis(wurzel, hm)
    if b:
        return (f"{hm} ist aber schon behoben ({doppel.beschreibung(b)}). {doppel.frage(hm, b)} werkbank.py doppel "
                f"--setzen nimmt {hm} auch aus {pfad()} (Kit-BL-578).")
    akte = reproducer_akte(wurzel, hm) or "die Akte"
    status = f"überholt (zeigt sich nicht, {Path(akte).stem})"
    return (f"Axel nennt den Reproducer-Test von {hm} selbst als Ursache ({akte}): Er zeigt den Fehler nicht, wie er "
            "dasteht, und kein Fix passt ihn an (Kit-BL-578). Probier die Reproschritte des Funds aus, wenn das "
            "nichts im Projekt ändert, und sag dem Menschen in einem Satz, was du siehst. Zeigt sich der Fehler nicht, "
            f"frag ihn: A (empfohlen) — {hm} auf „{status}“ setzen; auf sein A fährst du {kitpfade.PYTHON} "
            f"team/tools/beutebuch.py set {hm} \"{status}\", nimmst die Zeilen zu {hm} aus {pfad()} und committest "
            f"beides; B — so lassen. Zeigt er sich: A (empfohlen) — ein Frank-Fix mit neuem Test: In {pfad()} steht "
            f"statt der Zeilen zu {hm} eine Zeile Gemeldet: <dein Satz> und der Block des Funds mit Ort des Fixes, und "
            f"{hm} kommt auf „überholt (neu als Frank-Fix, {Path(akte).stem})“; B — die nächste Kaskade."
            + handabnahme.probieren(wurzel))


def _name(eintrag):
    """Wie der Lauf einen Fehler der Datei nennt."""
    return (eintrag.get("hm") or eintrag["notiz"] or eintrag.get("rot") or eintrag.get("probe")
            or eintrag.get("block", "").split("\n", 1)[0][4:].strip() or FREIGABE)


def vorpruefung(wurzel):
    """Welle S77b (Kit-BL-578): Hielte werkbank.py frankfix an der Startprüfung an (Exit 2 oder 3)? Der Grund mit
    dem Fehler, an dem es hielte, wie frankfix ihn druckte; leer, wenn nicht. Ohne zu schreiben und ohne Modell; stand
    nennt den Lauf erst, wenn sie besteht."""
    try:
        liste = lesen(wurzel)
    except FrankfixFalsch as e:
        return str(e)
    for i, eintrag in enumerate(liste, 1):
        name = _name(eintrag)
        try:
            if eintrag["art"] == "fund":
                freigabe_pruefen(wurzel, eintrag["hm"], eintrag.get("geaendert", []))
            elif eintrag.get("geaendert"):
                raise FrankfixFalsch(f"{FREIGABE} gilt nur unter einer Zeile Fund: HM-<n>, für einen Fund, zu dem "
                                     "Axel den Test als Ursache nennt, nach einem ersten Frank-Fix (Kit-BL-567)")
            elif eintrag["art"] == "rot":  # Welle S105 (Kit-BL-699)
                if eintrag.get("heute") or not rot_offen(
                        (Path(wurzel) / frank.BEUTEBUCH).read_text(encoding="utf-8"), eintrag["rot"]):
                    rot_pruefen(wurzel, eintrag)
            elif eintrag["art"] == "probe":  # Welle S123 (Kit-BL-780)
                probe_moeglich(wurzel)
            else:
                quelle(wurzel, eintrag)
        except (FrankfixFalsch, OSError) as e:
            return f"Fehler {i} ({name}): {e}"
    return ""


def ohne_fund(wurzel, hm):
    """Welle S77b (Kit-BL-578): schreibt die Datei ohne die Einträge Fund: hm neu, oder löscht sie, wenn keiner
    bleibt; ohne Commit. Liefert den Pfad, wenn sich etwas änderte, sonst None."""
    datei = Path(wurzel) / pfad()
    try:
        alle = eintraege(datei.read_text(encoding="utf-8"))
    except OSError:
        return None
    rest = [e for e in alle if not (e["art"] == "fund" and e.get("hm") == hm)]
    if len(rest) == len(alle):
        return None
    if rest:
        datei.write_text("# Frank-Fix\n\n" + "\n\n".join(e["text"] for e in rest) + "\n", encoding="utf-8",
                         newline="\n")
    else:
        datei.unlink()
    return pfad()


def freigeben(wurzel, hm, dateien):
    """Welle S70 (Kit-BL-567): Der Mensch gibt frei, dass der Frank-Fix zum Fund hm die Tests dateien anpasst. Der Fund
    steht im Beutebuch und ist nicht abgeschlossen; jeder Test ist eine vorhandene Testdatei, eine Akte zum Fund nennt
    ihn als Ursache, und er ist kein Reproducer (_sperre). Dann die Zeile Geänderte Datei im Fund, Status an Frank,
    Franks Plan neu (mit den Tests unter aendern und der Akte unter lesen) und ein Commit; liefert hm. FrankfixFalsch,
    wenn etwas nicht passt; dann bleibt alles, wie es war."""
    wurzel = Path(wurzel)
    f = freigabe_pruefen(wurzel, hm, dateien)
    buch = wurzel / frank.BEUTEBUCH
    status = f["status"] or ""
    plan = frank.plan_pfad(hm)
    pfade = [frank.BEUTEBUCH] + ([plan] if (wurzel / plan).is_file() else [])
    try:
        buch.write_text(feld_setzen(buch.read_text(encoding="utf-8"), hm, dateien), encoding="utf-8", newline="\n")
        if status != frank.OFFEN:
            frank._status(wurzel, hm, frank.OFFEN)
        neu = frank.fund(buch.read_text(encoding="utf-8"), hm)
        if plan in pfade:
            (wurzel / plan).write_text(frank.plan_text(neu, *frank.pruefe(neu, wurzel), wurzel), encoding="utf-8",
                                       newline="\n")
        bausteine.committe(wurzel, pfade, f"docs(beute): {hm} — der Mensch gibt frei: Der Frank-Fix passt "
                                          f"{', '.join(dateien)} an (Kit-BL-567)")
    except frank.FrankFalsch as e:
        bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", *pfade)
        raise FrankfixFalsch(str(e)) from None
    except BaseException:
        bausteine.git(wurzel, "checkout", "-q", "HEAD", "--", *pfade)
        raise
    return hm


def freigabe_hinweis(wurzel, hm):
    """Welle S70 (Kit-BL-567): der Satz für den Berater, wenn Axel zum Fund hm, der nicht abgeschlossen ist, einen Test
    als Ursache nennt, den ein Frank-Fix anpassen darf (_sperre) und den der Mensch noch nicht freigab; mit den
    Feldern seiner Attrappe, die die echte Antwort nicht hat. Sonst leer."""
    wurzel = Path(wurzel)
    try:
        f = frank.fund((wurzel / frank.BEUTEBUCH).read_text(encoding="utf-8"), hm)
    except (OSError, UnicodeDecodeError, frank.FrankFalsch):
        return ""
    if (f["status"] or "").startswith(axel.ABGESCHLOSSEN):
        return ""
    genannt = akten_tests(wurzel, hm)
    neu = [d for d in genannt if d not in f["freigegeben"] and not _sperre(wurzel, f, d)]
    if not neu:
        return ""
    belege = []
    for datei in neu:
        try:
            falsch = dienstfelder.erfundene_felder((wurzel / datei).read_text(encoding="utf-8"), wurzel)
        except (OSError, UnicodeDecodeError):
            falsch = []
        if falsch:
            belege.append(f"Die Attrappe in {datei} antwortet mit Feldern, die die echte Antwort im Auftrag nicht "
                          f"hat: {', '.join(falsch)}.")
    einer = len(neu) == 1
    akten = ", ".join(dict.fromkeys(genannt[d] for d in neu))
    zeilen = " ".join(f"„{FREIGABE} {d}“" for d in neu)
    return (f"Axel nennt {', '.join(neu)} als Ursache ({akten}). " + "".join(f"{b} " for b in belege)
            + f"Ein Frank-Fix darf {'diesen Test' if einer else 'diese Tests'} mit dem Fix anpassen, wenn der Mensch "
            "zustimmt (Kit-BL-567). Frag ihn, mit dem Befund in einem Satz: A (empfohlen) — der Frank-Fix passt "
            f"{'ihn' if einer else 'sie'} an; B — eine Kaskade behebt es. Auf A schreibst du {pfad()} mit der Zeile "
            f"„Fund: {hm}“ und darunter {zeilen}, committest sie (git add {pfad()}, dann git commit -m "
            '"docs(plan): Frank-Fix angelegt") und fährst den Frank-Fix.')


def main(werte=None, wurzel=None):
    """Das Verb werkbank.py frankfix: je Fehler aus <Plan-Ordner>/frankfix.md der Fund und sein Fix (siehe oben).
    Exit 0: alle behoben. 2: falsch aufgerufen oder keine Datei. 3: Datei, Notiz oder Block nicht in Ordnung, oder
    der Baum nicht sauber (die Datei bleibt). 4: LM Studio nicht erreichbar (die übrigen Fehler bleiben in der Datei).
    6: mindestens einer ohne roten Test oder nicht behoben (der Grund steht je Fehler da)."""
    wurzel = Path(wurzel or Path.cwd())
    werte = list(werte or [])
    if werte[:1] == ["--verwerfen"]:
        return verwerfen(wurzel, werte[1:])
    if werte[:1] == ["--geprueft"]:
        return geprueft(wurzel, werte[1:])
    if werte:
        print(f"werkbank: frankfix: {AUFRUF}", file=sys.stderr)
        return EXIT_AUFRUF
    try:
        liste = lesen(wurzel)
    except FrankfixFalsch as e:
        print(f"werkbank: frankfix: {e}", file=sys.stderr)
        return EXIT_AUFRUF
    if bausteine.unsauber(wurzel):
        print(f"werkbank: frankfix: Baum nicht sauber: erst committen, auch {pfad()}", file=sys.stderr)
        return EXIT_FALSCH
    ergebnis, behoben, gesehen, rote, probe = EXIT_OK, [], [], {}, Probe(wurzel)
    for i, eintrag in enumerate(liste, 1):  # Welle S105 (Kit-BL-699): Für Franks ersten Fix ist der Rest dann grün
        if eintrag["art"] == "rot":
            try:
                if eintrag.get("heute"):  # Kit-BL-724
                    import testheute  # spät: braucht planer, und planer lädt frankfix
                    rote[i] = *testheute.anpassen(wurzel, eintrag), None
                else:
                    rote[i] = rot_anlegen(wurzel, eintrag)
            except FrankfixFalsch as e:
                print(f"werkbank: frankfix: Fehler {i} ({_name(eintrag)}): {e}", file=sys.stderr)
                return EXIT_FALSCH
    for i, eintrag in enumerate(liste, 1):
        name = _name(eintrag)
        schluessel = None
        try:
            if i in rote:
                code, meldung, hm = rote[i]
                if eintrag.get("heute") and code != EXIT_LM:  # Welle S105 (Kit-BL-724)
                    print(f"Fehler {i} ({name}): {meldung} (Kit-BL-724).")
                    _datei_ohne(wurzel, name, "ist wieder grün" if code == EXIT_OK else "ist nicht angepasst")
                    ergebnis = ergebnis if code == EXIT_OK else EXIT_NICHT
                    continue
                if code == EXIT_OK and hm is None:
                    print(f"Fehler {i} ({name}): {meldung} (Kit-BL-699).")
                    _datei_ohne(wurzel, name, "ist schon grün")
                    continue
            elif eintrag["art"] == "fund":  # Welle S70 (Kit-BL-567): ein Fund, für den der Mensch Tests freigibt
                hm = freigeben(wurzel, eintrag["hm"], eintrag.get("geaendert", []))
                print(f"Fehler {i} ({name}): Der Mensch gibt frei, Frank passt {', '.join(eintrag['geaendert'])} mit "
                      "dem Fix an (Kit-BL-567).")
                code, meldung = EXIT_OK, ""
            elif eintrag["art"] == "probe":  # Welle S123 (Kit-BL-780)
                code, meldung, hm = probe.fund(eintrag["probe"], eintrag["gemeldet"])
                if code == EXIT_OK and hm is None:
                    print(f"Fehler {i} ({name}): {meldung} (Kit-BL-780).")
                    _datei_ohne(wurzel, name, "ist schon behoben")
                    continue
            else:
                if eintrag.get("geaendert"):
                    raise FrankfixFalsch(f"{FREIGABE} gilt nur unter einer Zeile Fund: HM-<n>, für einen Fund, zu dem "
                                         "Axel den Test als Ursache nennt, nach einem ersten Frank-Fix (Kit-BL-567)")
                block, rolle = quelle(wurzel, eintrag)
                fund, eigene = fund_aus(block, wurzel)
                schluessel = (sweep.zusage(" ".join(fund["Erwartung"])), frozenset(eigene))
                frueher = next((g for g in gesehen if schluessel[0] and g[0] == schluessel), None)
                if frueher:  # Welle S65 (Kit-BL-555): derselbe Fehler zweimal in der Datei, ohne neuen Lauf
                    satz = (f"Doppel von Fehler {frueher[1]} ({frueher[2] or 'kein Fund'}), in diesem Lauf schon "
                            "behandelt")
                    print(f"Fehler {i} ({name}): {satz}; übersprungen (Kit-BL-555).")
                    if eintrag["notiz"]:
                        notiz_markieren(wurzel, eintrag["notiz"], MARKE, satz)
                    _datei_ohne(wurzel, name, f"— Doppel von Fehler {frueher[1]}")
                    continue
                herkunft = (f"aus {eintrag['notiz']}" if eintrag["notiz"] else
                            f"gemeldet vom Menschen: „{eintrag['gemeldet']}“" if eintrag["gemeldet"] else
                            "gemeldet vom Menschen")
                titel = probe.im_block(block) if rolle == "mensch" and not eintrag["notiz"] else ""
                if titel:  # Welle S123 (Kit-BL-780)
                    print(f"Fehler {i} ({name}): Das zeigt die Probe des Kits, und ihr Test gilt: {titel} "
                          "(Kit-BL-780).")
                    code, meldung, hm = probe.fund(titel, eintrag["gemeldet"])
                else:
                    code, meldung, hm = anlegen(wurzel, block, rolle, herkunft)
        except FrankfixFalsch as e:
            print(f"werkbank: frankfix: Fehler {i} ({name}): {e}", file=sys.stderr)
            return EXIT_FALSCH
        gesehen.append((schluessel, i, hm))
        if code == EXIT_LM:
            print(f"werkbank: frankfix: LM Studio: {meldung}", file=sys.stderr)
            return EXIT_LM
        wie = "— kein Fund"
        if hm is None:
            ergebnis = EXIT_NICHT
            satz = f"kein Fund: {meldung.strip().splitlines()[0][:300] if meldung.strip() else 'kein roter Test'}"
            ohne = "kein Test geschrieben" in meldung and fakten.ungeprueft(meldung) and not eintrag["notiz"]
            print(f"Fehler {i} ({name}): {satz}. " + ("" if i in rote else
                OHNE_TEST.format(pfad=pfad()) if ohne else  # Welle S89 (Kit-BL-625)
                "Ohne roten Test kommt nichts ins Beutebuch; sag dem Menschen, was der Test zeigte (Kit-BL-552).")
                  + (f" Die Probe des Kits zeigt: {probe.zeilen()}. Meint der Mensch eins davon, schreibst du statt "
                     "des Blocks genau diese Zeile (Kit-BL-780)." if probe.funde and eintrag["art"] == "block" else ""))
            print(meldung[-1500:], file=sys.stderr)
        else:
            code, f_meldung, status = beheben(wurzel, hm)
            satz = f"{hm}, {status or 'Status unbekannt'}"
            if code in EXIT_HALT:  # Welle S98 (Kit-BL-697): vorher galt jeder weitere Fehler ungefragt als behandelt
                print(f"Fehler {i} ({name}): {satz}; er und die übrigen bleiben in {pfad()}")
                print(f"werkbank: frankfix: {f_meldung}", file=sys.stderr)
                if behoben:
                    diagramm_neu(wurzel, behoben)
                return code
            if code != 0:
                ergebnis = EXIT_NICHT
            if status.startswith("erledigt"):
                behoben.append(hm)
            wie = "erledigt" if status.startswith("erledigt") else (status or "Status unbekannt")
            print(f"Fehler {i} ({name}): {satz}")
            print(f_meldung, file=sys.stdout if code == 0 else sys.stderr)
            if i in rote and status.startswith("erledigt"):  # Welle S105 (Kit-BL-724)
                print(f"Fehler {i} ({name}): Geändert hat Frank das Programm, nicht den Test: Es tut wieder, was der "
                      "Test verlangt. Sag dem Menschen genau das.")
            hinweis = ((rot_hinweis(wurzel, hm) or zusagen.hinweis(wurzel, hm) or freigabe_hinweis(wurzel, hm)
                        or zusagen.gemeldet(wurzel, hm))  # Welle S116 (Kit-BL-743)
                       if status.startswith(frank.AN_MENSCH) else "")
            if hinweis:  # Welle S70 (Kit-BL-567)
                print(f"Fehler {i} ({name}): {hinweis}")
        if eintrag["notiz"]:
            notiz_markieren(wurzel, eintrag["notiz"], MARKE, satz)
        _datei_ohne(wurzel, hm or name, wie)
    if behoben:
        # Welle S90 (Kit-BL-627): Ein Fix nur für das gemeldete Beispiel genügt nicht; was noch abstürzt, gleich mit
        dazu, alles = absturzprobe.nach_fix(wurzel, beheben)
        behoben += dazu
        ergebnis = ergebnis if alles else EXIT_NICHT
        diagramm_neu(wurzel, behoben)
    return ergebnis


def diagramm_neu(wurzel, behoben):
    """Welle S65 (Kit-BL-553): Das Diagramm des Programms nach den Frank-Fixes neu schreiben und committen; die Fixe
    stehen darin als Kästen mit runden Ecken, grün, was neu ist."""
    zu = handabnahme.geschlossene(wurzel)
    n = max(zu) if zu else None
    zusatz = (f"und dem Frank-Fix {behoben[0]}" if len(behoben) == 1 else
              f"und den Frank-Fixes {', '.join(behoben)}")
    erg = diagramm.schreiben(wurzel, n, zusatz)
    if bausteine.git(wurzel, "status", "--short", "--", diagramm.pfad()).strip():
        bausteine.committe(wurzel, [diagramm.pfad()], f"docs(plan): Diagramm nach dem Frank-Fix {', '.join(behoben)}")
    print(diagramm.zusammenfassung(erg))
    print(f"Anzeigen: {kitpfade.editor()} {diagramm.pfad()}, dann Strg+K V; zeig es dem Menschen.")
