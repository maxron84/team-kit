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
"""
import os
import re
import sys
from datetime import date
from pathlib import Path

import axel
import bauauftrag
import bausteine
import diagramm
import fakten
import frank
import handabnahme
import kitpfade
import sweep

DATEI = "frankfix.md"
EXIT_OK = 0
EXIT_AUFRUF = 2
EXIT_FALSCH = 3
EXIT_LM = 4
EXIT_NICHT = 6
MARKE = "Frank-Fix:"
VERWORFEN = "Verworfen:"
GEPRUEFT = "Geprüft:"
AUFRUF = "Aufruf: werkbank.py frankfix [--verwerfen <notiz>] [--geprueft <notiz>]"


class FrankfixFalsch(Exception):
    """Die Datei des Frank-Fixes, eine Notiz oder ein Block ist nicht in Ordnung; der Text sagt, was."""


def pfad():
    """Der Pfad der Datei, relativ zur Wurzel, mit /."""
    return f"{kitpfade.planordner()}/{DATEI}"


def notizordner():
    return Path(os.environ.get("WERKBANK_NOTIZEN") or "notizen")


def zeile(bahn=None):
    """Der Befehl für den Menschen, wie die anderen Zeilen von stand: ohne OPENROUTER_API_KEY, mit der Exit-Zahl."""
    import aushaertung  # spät: die Bahnen der Zeilen
    if aushaertung._bahn(bahn) == "pwsh":
        return f"{aushaertung.OHNE_SCHLUESSEL_PWSH}python team/werkbank/werkbank.py frankfix" + aushaertung.ENDE["pwsh"]
    return "env -u OPENROUTER_API_KEY python3 team/werkbank/werkbank.py frankfix" + aushaertung.ENDE["bash"]


def eintraege(inhalt):
    """Die Fehler der Datei in ihrer Folge, je {"art": "notiz" oder "block", "text": die Zeile Aus oder der Block mit
    seiner Zeile Gemeldet davor, "notiz", "gemeldet"}. Ein Block reicht von seiner Zeile ### bis vor die nächste Zeile
    ###, Aus: oder Gemeldet:. Steht ein Block ohne eigene Zeile Gemeldet gleich unter einer Zeile Aus:, gehört er zu
    dieser Vermutung (Welle S65, Kit-BL-555): Im Feld schrieb der Berater zu jeder Zeile Aus: ihren Block noch einmal,
    und jeder Fehler stand doppelt da."""
    ergebnis, block, gemeldet = [], None, ""
    for zeile_ in inhalt.replace("\r\n", "\n").split("\n"):
        aus = re.fullmatch(r"Aus:\s*(\S+\.md)\s*", zeile_)
        meldung = re.fullmatch(r"Gemeldet:\s*(.+?)\s*", zeile_)
        if aus or meldung or zeile_.startswith("### "):
            if block is not None:
                ergebnis.append(block)
                block = None
        if aus:
            ergebnis.append({"art": "notiz", "text": zeile_.strip(), "notiz": aus.group(1), "gemeldet": ""})
            gemeldet = ""
        elif meldung:
            gemeldet = meldung.group(1)
        elif zeile_.startswith("### ") and not gemeldet and ergebnis and ergebnis[-1]["art"] == "notiz" \
                and "zeilen" not in ergebnis[-1] and "block" not in ergebnis[-1]:
            block = ergebnis.pop()  # der Block dieser Vermutung, so wie der Berater ihn faßte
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
        raise FrankfixFalsch(f"{pfad()} nennt keinen Fehler: je Fehler eine Zeile Aus: <notiz> oder einen Block "
                             "### <Titel> mit einer Zeile Gemeldet: darüber")
    return liste


def quelle(wurzel, eintrag):
    """(Block, Rolle) eines Fehlers: aus einer Notiz ihr Block unter ## Antwort und harry oder marv, sonst der Block
    der Datei und mensch."""
    if eintrag["art"] == "block":
        return eintrag["block"], "mensch"
    notiz = Path(eintrag["notiz"])
    try:
        text = (notiz if notiz.is_absolute() else Path(wurzel) / notiz).read_text(encoding="utf-8")
    except OSError:
        raise FrankfixFalsch(f"die Notiz {eintrag['notiz']} fehlt") from None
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
    Frank übergeben), etwa nach einem Abbruch, gilt dieser. Ohne roten Test bleibt das Beutebuch, wie es war."""
    wurzel = Path(wurzel)
    fund, eigene = fund_aus(block, wurzel)
    buch = wurzel / frank.BEUTEBUCH
    text = buch.read_text(encoding="utf-8")
    gleich = sweep.doppel(text, fund, eigene)
    if gleich:
        status = frank.fund(text, gleich)["status"]
        if status == frank.OFFEN:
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


def beheben(wurzel, hm):
    """Wie die Fix-Phase für einen Fund: Frank; scheitert er und geht der Fund an Axel, ermittelt Axel, und liegt
    danach ein Fix-Plan vor, versucht es Frank mit der Akte noch einmal. (Exit, Meldung, Status am Ende)."""
    code, meldung = frank.frank(wurzel, hm)
    if code != 0 and _status(wurzel, hm) == frank.AN_AXEL:
        a_code, a_meldung = axel.axel(wurzel, hm)
        meldung += "\n" + a_meldung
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
    pfad_ = Path(notiz) if Path(notiz).is_absolute() else Path(wurzel) / notiz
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
    try:
        text = (Path(wurzel) / notiz).read_text(encoding="utf-8")
    except OSError:
        print(f"werkbank: frankfix: die Notiz {notiz} fehlt", file=sys.stderr)
        return None, EXIT_FALSCH
    if not text.startswith("# Vermutung"):
        print(f"werkbank: frankfix: {notiz} ist keine Vermutung", file=sys.stderr)
        return None, EXIT_FALSCH
    return notiz, None


def verwerfen(wurzel, werte):
    """werkbank.py frankfix --verwerfen <notiz>: Der Mensch verfolgt die Vermutung nicht weiter."""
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
    ergebnis, behoben, gesehen = EXIT_OK, [], []
    for i, eintrag in enumerate(liste, 1):
        name = eintrag["notiz"] or eintrag["block"].split("\n", 1)[0][4:].strip()
        try:
            block, rolle = quelle(wurzel, eintrag)
            fund, eigene = fund_aus(block, wurzel)
            schluessel = (sweep.zusage(" ".join(fund["Erwartung"])), frozenset(eigene))
            frueher = next((g for g in gesehen if schluessel[0] and g[0] == schluessel), None)
            if frueher:  # Welle S65 (Kit-BL-555): derselbe Fehler zweimal in der Datei, ohne neuen Lauf des Modells
                satz = f"Doppel von Fehler {frueher[1]} ({frueher[2] or 'kein Fund'}), in diesem Lauf schon behandelt"
                print(f"Fehler {i} ({name}): {satz}; übersprungen (Kit-BL-555).")
                if eintrag["notiz"]:
                    notiz_markieren(wurzel, eintrag["notiz"], MARKE, satz)
                _datei_ohne(wurzel, name, f"— Doppel von Fehler {frueher[1]}")
                continue
            herkunft = (f"aus {eintrag['notiz']}" if eintrag["notiz"] else
                        f"gemeldet vom Menschen: „{eintrag['gemeldet']}“" if eintrag["gemeldet"] else
                        "gemeldet vom Menschen")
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
            print(f"Fehler {i} ({name}): {satz}. Ohne roten Test kommt nichts ins Beutebuch; sag dem Menschen, was "
                  "der Test zeigte (Kit-BL-552).")
            print(meldung[-1500:], file=sys.stderr)
        else:
            code, f_meldung, status = beheben(wurzel, hm)
            satz = f"{hm}, {status or 'Status unbekannt'}"
            if code != 0:
                ergebnis = EXIT_NICHT
            if status.startswith("erledigt"):
                behoben.append(hm)
            wie = "erledigt" if status.startswith("erledigt") else (status or "Status unbekannt")
            print(f"Fehler {i} ({name}): {satz}")
            print(f_meldung, file=sys.stdout if code == 0 else sys.stderr)
        if eintrag["notiz"]:
            notiz_markieren(wurzel, eintrag["notiz"], MARKE, satz)
        _datei_ohne(wurzel, hm or name, wie)
    if behoben:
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
    print(f"Anzeigen: codium {diagramm.pfad()}, dann Strg+K V; zeig es dem Menschen.")
