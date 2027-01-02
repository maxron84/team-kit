"""Bauauftrag: eine Stufe aus einem Plan lesen und den Auftrag an das Modell bauen."""

import math
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from lmsteuerung import FENSTER
from modellwahl import MODELL_TURBO, MODELL_GROSS
import bashteile
import kitpfade
import wege

BYTE_JE_TOKEN_CODE = 3.0
AUSGABE_TOKEN = 16384


class _Grenzen(dict):
    """Die größte Anfrage je Modell: sein Fenster weniger AUSGABE_TOKEN. Meldet LM Studio beim Laden ein größeres
    Fenster als verlangt (Welle S96, Kit-BL-696), wächst die Grenze mit."""

    def __init__(self, werte):
        super().__init__()
        self.fenster = {}
        for modell, wert in werte.items():
            self[modell] = wert

    def __setitem__(self, modell, wert):
        super().__setitem__(modell, wert)
        self.fenster[modell] = FENSTER.get(modell, 0)

    def __getitem__(self, modell):
        return super().__getitem__(modell) + max(0, FENSTER.get(modell, 0) - self.fenster[modell])


GRENZE = _Grenzen({m: FENSTER[m] - AUSGABE_TOKEN for m in (MODELL_TURBO, MODELL_GROSS)})

SCHLUESSEL = ("aendern", "neu", "lesen", "abnahme", "bestand", "weg")
VERBOTEN_OBEN = {".git", "team"}
TESTKONFIGURATION = {"conftest.py", "pytest.ini", "pyproject.toml", "setup.cfg", "tox.ini"}

AUFTRAG = """Du setzt einen Bauschritt in einem Python-Projekt um. Unten stehen die Aufgabe, die betroffenen Dateien und die Ausgabe der Abnahmetests, die im Moment fehlschlagen. Ändere den Code so, dass die Abnahmetests bestehen und alle anderen Tests grün bleiben. Die Abnahmetests selbst änderst du nicht.

Antworte nur mit Änderungsblöcken, ein Block je Änderung, in genau diesem Format:

datei: <pfad>
<<<<<<< SEARCH
<bestehende Zeilen, Zeichen für Zeichen wie in der Datei>
=======
<neue Zeilen>
>>>>>>> REPLACE

Regeln:
- Der SEARCH-Teil muss genau einmal in der Datei vorkommen. Nimm so viele Zeilen, dass er eindeutig ist, aber nicht mehr.
- Für eine neue Datei bleibt der SEARCH-Teil leer, und der REPLACE-Teil ist der ganze Inhalt.
- Ändern darfst du nur: {aendern}
- Neu anlegen darfst du nur: {neu}
- Kein Text außerhalb der Blöcke.

=== AUFGABE ===
{aufgabe}

=== DATEIEN ===
{dateien}
=== AUSGABE DER ABNAHMETESTS ===
{ausgabe}
"""

WIEDERHOLUNG = """
=== DEIN VORIGER VERSUCH ===
{antwort}

=== WAS DARAUS WURDE ===
{ergebnis}

Gib die Änderungsblöcke noch einmal vollständig an. Sie gelten für die Dateien, wie sie oben stehen; dein voriger Versuch ist verworfen.
"""

REGEL_ENDE = "- Kein Text außerhalb der Blöcke.\n"
# Welle S18 (Kit-BL-429): die Regel für ein Skript in Bash, im Bauauftrag nach REGEL_ENDE
REGEL_BASH = (f"- In einem Skript in Bash steht der Startblock ({bashteile.WAECHTER} … fi) am Ende: eine neue "
              "Funktion kommt davor, nicht dahinter.\n")
# Welle S75a (Kit-BL-395): die Tests rufen eine Funktion über die Brücke zu Node, und die findet nur, was exportiert ist
REGEL_JS = ("- In einem Modul in JavaScript ist jede Funktion, die ein Test über rufe(...) oder im_dom(...) aufruft, "
            "exportiert (export function); ein Modul lädt andere mit import und dem Pfad samt .js.\n")
# Welle S84a (Kit-BL-582): PHP; eine Seite ändert der Bau wie jede Datei mit SEARCH/REPLACE
REGEL_PHP = ("- In PHP beginnt jede Datei mit <?php und declare(strict_types=1);, lädt andere mit require_once __DIR__ . "
             "'/…' und vergleicht mit === und !==; SQL nur mit ?-Platzhaltern (prepare, execute); jeder Wert im "
             "HTML mit htmlspecialchars.\n")
# Welle S92 (Kit-BL-396): Flutter; was das Modell aus älteren Fassungen kennt und hier nicht gilt, steht zuerst
REGEL_FLUTTER = ("- In Flutter lädt eine Datei andere über ihren relativen Pfad (import '../logik/liste.dart';), "
                 "Material nur aus 'package:material_ui/material_ui.dart', nie aus package:flutter/material.dart; "
                 "Namen ohne Umlaute; nach einem await in einer Oberfläche erst if (!mounted) return;; kein leerer "
                 "catch-Block. pubspec.yaml bleibt, wie sie ist: keine neuen Pakete.\n")

# Welle S110 (Kit-BL-387): PowerShell; was andere Sprachen anders machen und in der Probe schiefging
REGEL_PWSH = ("- In PowerShell beginnt jede Datei mit Set-StrictMode -Version Latest und $ErrorActionPreference = 'Stop' "
              "und lädt andere mit . \"$PSScriptRoot/…\"; $null steht links ($null -eq $x); eine Liste, die leer oder kurz "
              "sein kann, steht in @(…); was eine Methode zurückgibt und niemand braucht, fängt $null = … ab; die "
              "Zeichen „ “ in einem Text brauchen ein ` davor; Write-Host und Read-Host gibt es nur unter "
              "src/oberflaeche/ und im Programm.\n")

FRUEHERE = "\n=== FRÜHERE VERSUCHE ===\nAuch diese Versuche sind gescheitert. Wiederhole ihre Fehler nicht.\n\n{liste}\n"

ROLLE = {"lesen": "nur lesen", "abnahme": "Abnahmetest, nicht ändern", "aendern": "ändern"}
SPRACHE = {".py": "python", ".md": "markdown", ".json": "json", ".toml": "toml", ".dart": "dart", ".mjs": "javascript",
           **{s.endung: s.zaun for s in wege.SPRACHEN.values()},  # Welle S8a: .sh als bash
           **{e: z for ganze in wege.GANZE.values() for e, z in ganze.items()}}  # Welle S75a: .html, .css

_STUFE = re.compile(r"^(#{2,4})[ \t]*Stufe[ \t]+(\d+)(?![0-9])(.*)$")
_UEBERSCHRIFT = re.compile(r"^(#{1,6})(?:[ \t]|$)")
_ZAUN_AUF = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


class AuftragFalsch(Exception):
    """Exit 2: Aufruf oder Plan falsch; der Text nennt den Grund."""


@dataclass
class Abnahme:
    ziel: str
    quelle: str


@dataclass
class Bestand:
    """Ein vorhandener Test, den die Stufe in der Fassung des Plans mitbringt (Welle S29, Kit-BL-453): ziel liegt im
    Repo, quelle unter <planstamm>/stufe-<n>/<ziel>; bau legt die Quelle vor dem Modell über das Ziel."""
    ziel: str
    quelle: str


@dataclass
class Bauauftrag:
    plan: str
    stufe: int
    titel: str
    aufgabe: str
    aendern: list = field(default_factory=list)
    neu: list = field(default_factory=list)
    lesen: list = field(default_factory=list)
    abnahme: list = field(default_factory=list)
    funktionen: list = field(default_factory=list)
    bestand: list = field(default_factory=list)
    weg: list = field(default_factory=list)  # Welle S134 (Kit-BL-813): was die Stufe löscht, ohne das Modell


# --- Plan lesen ------------------------------------------------------------------------------

def _zeilen_mit_zaun(zeilen):
    """Je Zeile: (Zeile, Zaunzustand). Der Zustand ist None außerhalb eines Zauns, sonst die
    Info-Zeile des Zauns; die Öffnungs- und Schlusszeile selbst tragen ihn auch."""
    zustand, zeichen, laenge = None, None, 0
    for zeile in zeilen:
        if zustand is None:
            m = _ZAUN_AUF.match(zeile)
            if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
                zeichen, laenge = m.group(1)[0], len(m.group(1))
                zustand = m.group(2).strip()
            yield zeile, zustand, m is not None and zustand is not None
        else:
            schluss = zeile.strip()
            ende = (schluss and set(schluss) == {zeichen} and len(schluss) >= laenge
                    and not zeile.startswith("    "))
            yield zeile, zustand, False
            if ende:
                zustand = None


def _pfad_text(pfad, was):
    if not pfad:
        raise AuftragFalsch(f"{was}: leerer Pfad")
    if "\\" in pfad or "\x00" in pfad:
        raise AuftragFalsch(f"{was}: Pfad nicht erlaubt (Backslash): {pfad}")
    if pfad.startswith("/") or re.match(r"^[A-Za-z]:", pfad):
        raise AuftragFalsch(f"{was}: Pfad muss relativ zur Wurzel sein: {pfad}")
    if ":" in pfad:
        raise AuftragFalsch(f"{was}: Pfad nicht erlaubt (Doppelpunkt): {pfad}")
    if any(teil in ("", ".", "..") for teil in pfad.split("/")):
        raise AuftragFalsch(f"{was}: Pfad nicht erlaubt (leer, . oder ..): {pfad}")


def _aufgeloest(wurzel, pfad, was):
    wurzel_aufgeloest = Path(wurzel).resolve()
    ziel = (wurzel_aufgeloest / pfad).resolve()
    try:
        rel = ziel.relative_to(wurzel_aufgeloest)
    except ValueError:
        raise AuftragFalsch(f"{was}: Pfad zeigt aus der Wurzel hinaus: {pfad}") from None
    return ziel, rel


def _gesperrte_ordner(wurzel):
    raw = os.environ.get("WERKBANK_RAW") or "raw"
    notizen = os.environ.get("WERKBANK_NOTIZEN") or "notizen"
    return {"Eingang": (Path(wurzel) / raw).resolve(),
            "Notizordner": (Path(wurzel) / notizen).resolve()}


def _schluessel_pfad(wurzel, pfad, schluessel):
    """Prüft einen Pfad aus dem Zaun; liefert den aufgelösten Pfad."""
    was = f"{schluessel}: {pfad}" if pfad else schluessel
    _pfad_text(pfad, was)
    ziel, rel = _aufgeloest(wurzel, pfad, was)
    for teil in {pfad.split("/")[0], rel.parts[0] if rel.parts else ""}:
        if teil.casefold() in VERBOTEN_OBEN:
            raise AuftragFalsch(f"{was}: Pfad nicht erlaubt (unter {teil.casefold()}/)")
    if ".git" in {teil.casefold() for teil in rel.parts}:
        raise AuftragFalsch(f"{was}: Pfad nicht erlaubt (unter .git/)")
    if schluessel in ("aendern", "neu", "weg"):
        plaene = kitpfade.planordner()
        if kitpfade.unter(rel.as_posix(), plaene) or kitpfade.unter(pfad, plaene):
            raise AuftragFalsch(f"{was}: Pfad nicht erlaubt (Pläne und Abnahmequellen unter {plaene}/)")
        if rel.name.casefold() in TESTKONFIGURATION or pfad.split("/")[-1].casefold() in TESTKONFIGURATION:
            raise AuftragFalsch(f"{was}: Pfad nicht erlaubt (Testkonfiguration {rel.name})")
    gefaltet = [teil.casefold() for teil in ziel.parts]  # wie auf Windows: RAW/ ist raw/, auch auf Linux
    for name, ordner in _gesperrte_ordner(wurzel).items():
        teile = [teil.casefold() for teil in ordner.parts]
        if gefaltet[:len(teile)] == teile:
            raise AuftragFalsch(f"{was}: Pfad nicht erlaubt ({name} ist nur lesbar)")
    return ziel


def _block(zeilen, stufe, plan):
    markiert = list(_zeilen_mit_zaun(zeilen))
    anfaenge = []
    for i, (zeile, zaun, _) in enumerate(markiert):
        m = _STUFE.match(zeile)
        if m and zaun is None and int(m.group(2)) == stufe:
            anfaenge.append(i)
    if not anfaenge:
        raise AuftragFalsch(f"Stufe {stufe} steht nicht im Plan {plan}")
    if len(anfaenge) > 1:
        raise AuftragFalsch(f"Stufe {stufe} steht mehrfach im Plan {plan}")
    anfang = anfaenge[0]
    ebene = len(_STUFE.match(markiert[anfang][0]).group(1))
    ende = len(markiert)
    for i in range(anfang + 1, len(markiert)):
        zeile, zaun, _ = markiert[i]
        m = _UEBERSCHRIFT.match(zeile)
        if zaun is None and m and len(m.group(1)) <= ebene:
            ende = i
            break
    return markiert[anfang:ende]


def _zaun_ende(block, anfang):
    """Index der Schlusszeile des Zauns, der in `anfang` öffnet."""
    for i in range(anfang + 1, len(block)):
        if block[i][1] is None:
            return i - 1
    raise AuftragFalsch("bauauftrag-Zaun ohne Ende")


def lies(wurzel, plan, stufe, stack="python", *, text=None):
    """Liest die Stufe `stufe` aus `plan` (relativ zur Wurzel) als Bauauftrag; mit text aus ihm statt aus der Datei
    (Welle S96: plan fragt nach den Tests, bevor er den Plan schreibt)."""
    wurzel = Path(wurzel)
    plan = Path(str(plan).replace("\\", "/")).as_posix()  # plans\p.md wie auf Windows, auch auf Linux
    _pfad_text(plan, f"Plan {plan}")
    plan_pfad, _ = _aufgeloest(wurzel, plan, f"Plan {plan}")
    if text is None:
        if not plan_pfad.is_file():
            raise AuftragFalsch(f"Plan fehlt: {plan}")
        try:
            text = plan_pfad.read_bytes().decode("utf-8-sig")
        except UnicodeDecodeError:
            raise AuftragFalsch(f"Plan nicht als UTF-8 lesbar: {plan}") from None
    zeilen = text.replace("\r\n", "\n").split("\n")

    block = _block(zeilen, stufe, plan)
    ueberschrift = _STUFE.match(block[0][0])
    titel = re.sub(r"^[\s—\-:]+", "", ueberschrift.group(3)).strip() or f"Stufe {stufe}"

    anfaenge = [i for i, (_, zaun, oeffnet) in enumerate(block)
                if oeffnet and zaun == "bauauftrag"]
    if len(anfaenge) != 1:
        raise AuftragFalsch(
            f"Stufe {stufe} in {plan}: genau ein bauauftrag-Zaun erwartet, gefunden {len(anfaenge)}")
    von = anfaenge[0]
    bis = _zaun_ende(block, von)
    inhalt = [z for z, _, _ in block[von + 1:bis]]

    eintraege = {k: [] for k in SCHLUESSEL}
    funktionen = []
    for zeile in inhalt:
        if not zeile.strip():
            continue
        schluessel, doppelpunkt, pfad = zeile.partition(":")
        schluessel, pfad = schluessel.strip(), pfad.strip()
        if not doppelpunkt:
            raise AuftragFalsch(f"bauauftrag: Zeile ohne Doppelpunkt: {zeile.strip()}")
        if schluessel == "funktion":
            # Welle S75a (Kit-BL-395): ein Name in JavaScript darf $ tragen
            # Welle S98 (Kit-BL-698): auch ein Name mit Strich wie status-lesen; Bash erlaubt ihn, der Schnitt auch
            if not (pfad.isidentifier() or re.fullmatch(r"[A-Za-z_$][\w$:.-]*", pfad)) or pfad in funktionen:
                raise AuftragFalsch(f"funktion: kein Name oder doppelt: {pfad}")
            funktionen.append(pfad)
            continue
        if schluessel not in SCHLUESSEL:
            raise AuftragFalsch(f"bauauftrag: unbekannter Schlüssel: {schluessel}")
        eintraege[schluessel].append(pfad)

    if eintraege["weg"] and (eintraege["aendern"] or eintraege["neu"]):  # Welle S134 (Kit-BL-813)
        raise AuftragFalsch("bauauftrag: weg steht allein, ohne aendern und neu")
    if not eintraege["aendern"] and not eintraege["neu"] and not eintraege["weg"]:
        raise AuftragFalsch("bauauftrag: mindestens ein aendern oder neu nötig")
    if not eintraege["abnahme"]:
        raise AuftragFalsch("bauauftrag: mindestens ein abnahme nötig")

    gesehen = {}
    aufgeloest = {}
    for schluessel in SCHLUESSEL:
        for pfad in eintraege[schluessel]:
            ziel = _schluessel_pfad(wurzel, pfad, schluessel)
            if schluessel in ("abnahme", "bestand"):
                ordner = "test" if stack == "dart" else kitpfade.testordner()
                if not kitpfade.unter(pfad, ordner):
                    raise AuftragFalsch(f"{schluessel}: Ziel muss unter {ordner}/ liegen: {pfad}")
            if schluessel == "weg" and not kitpfade.unter(pfad, kitpfade.produktivcode()) and not (
                    kitpfade.unter(pfad, kitpfade.testordner()) and re.fullmatch(r"test_\w+\.py", ziel.name)):
                raise AuftragFalsch(f"weg: nur Code unter {kitpfade.produktivcode()}/ und Tests: {pfad}")
            schluessel_norm = os.path.normcase(str(ziel))
            if schluessel_norm in gesehen:
                raise AuftragFalsch(f"bauauftrag: Pfad doppelt: {pfad}")
            gesehen[schluessel_norm] = schluessel
            aufgeloest[(schluessel, pfad)] = ziel

    stamm = plan[:-3] if plan.lower().endswith(".md") else plan
    abnahmen = []
    for ziel in eintraege["abnahme"]:
        quelle = f"{stamm}/stufe-{stufe}/{ziel}"
        quelle_pfad, _ = _aufgeloest(wurzel, quelle, f"abnahme: Quelle {quelle}")
        abnahmen.append((Abnahme(ziel, quelle), quelle_pfad))
    bestaende = []
    for ziel in eintraege["bestand"]:
        quelle = f"{stamm}/stufe-{stufe}/{ziel}"
        quelle_pfad, _ = _aufgeloest(wurzel, quelle, f"bestand: Quelle {quelle}")
        bestaende.append((Bestand(ziel, quelle), quelle_pfad))

    gesperrt = {os.path.normcase(str(plan_pfad)): "der Plan selbst"}
    for a, quelle_pfad in abnahmen + bestaende:
        gesperrt[os.path.normcase(str(quelle_pfad))] = f"Abnahmequelle {a.quelle}"
    for schluessel in ("aendern", "neu"):
        for pfad in eintraege[schluessel]:
            norm = os.path.normcase(str(aufgeloest[(schluessel, pfad)]))
            if norm in gesperrt:
                raise AuftragFalsch(f"{schluessel}: {pfad} ist {gesperrt[norm]}")

    rest = [z for z, _, _ in block[:von]] + [z for z, _, _ in block[bis + 1:]]
    while rest and not rest[0].strip():
        rest.pop(0)
    while rest and not rest[-1].strip():
        rest.pop()
    return Bauauftrag(plan=plan, stufe=stufe, titel=titel, aufgabe="\n".join(rest),
                      aendern=eintraege["aendern"], neu=eintraege["neu"],
                      lesen=eintraege["lesen"], abnahme=[a for a, _ in abnahmen], funktionen=funktionen,
                      bestand=[b for b, _ in bestaende], weg=eintraege["weg"])


# --- Auftrag bauen ---------------------------------------------------------------------------

def _zaun(inhalt):
    laengste = max([len(m.group(0)) for m in re.finditer(r"^`+", inhalt, flags=re.M)] or [0])
    return "`" * max(3, laengste + 1)


def umzaeunen(inhalt, sprache=""):
    """Der Inhalt in einem Codezaun nach der Regel des Auftrags; endet mit einem Zeilenende."""
    zaun = _zaun(inhalt)
    return f"{zaun}{sprache}\n{inhalt}{'' if inhalt.endswith(chr(10)) else chr(10)}{zaun}\n"


def baue(auftrag, inhalte, ausgabe, stack="python"):
    """Der Auftragstext. `inhalte` bildet jeden Pfad (lesen, Abnahmeziel, aendern) auf seinen
    Inhalt ab, als Text oder als UTF-8-Bytes."""
    teile = []
    folge = ([("lesen", p) for p in auftrag.lesen]
             + [("abnahme", a.ziel) for a in auftrag.abnahme]
             + [("aendern", p) for p in auftrag.aendern])
    for rolle, pfad in folge:
        inhalt = inhalte[pfad]
        if isinstance(inhalt, bytes):
            inhalt = inhalt.decode("utf-8")
        inhalt = inhalt.replace("\r\n", "\n")
        sprache = SPRACHE.get(Path(pfad).suffix.lower(), "")
        teile.append(f"--- {pfad} ({ROLLE[rolle]}) ---\n{umzaeunen(inhalt, sprache)}")
    text = AUFTRAG.format(aendern=", ".join(auftrag.aendern) or "keine",
                          neu=", ".join(auftrag.neu) or "keine",
                          aufgabe=auftrag.aufgabe, dateien="\n".join(teile) + "\n",
                          ausgabe=ausgabe)
    if stack == "dart":
        text = text.replace("Python-Projekt", "Dart-Projekt")
    elif wege.sprache(stack):  # Welle S8a: in einem Bash-Projekt
        text = text.replace("Python-Projekt", f"{wege.sprache(stack).projekt}-Projekt")
        if stack == "bash":
            # Welle S18 (Kit-BL-429): Im Feld hängte das Modell neue Funktionen hinter den Startblock, und eine
            # spätere Stufe konnte ihn nicht mehr verdrahten; bau lehnt das jetzt ab (hinter_dem_startblock)
            text = text.replace(REGEL_ENDE, REGEL_ENDE + REGEL_BASH, 1)
        elif stack == "js":
            text = text.replace(REGEL_ENDE, REGEL_ENDE + REGEL_JS, 1)
        elif stack == "php":  # Welle S84a (Kit-BL-582)
            text = text.replace(REGEL_ENDE, REGEL_ENDE + REGEL_PHP, 1)
        elif stack == "flutter":  # Welle S92 (Kit-BL-396)
            text = text.replace(REGEL_ENDE, REGEL_ENDE + REGEL_FLUTTER, 1)
        elif stack == "pwsh":  # Welle S110 (Kit-BL-387)
            text = text.replace(REGEL_ENDE, REGEL_ENDE + REGEL_PWSH, 1)
    return text


def fehlerkern(grund):
    zeilen = grund.replace("\r\n", "\n").split("\n")
    erste = re.sub(r"^Versuch \d+: ", "", zeilen[0].strip())
    kern = [erste]
    for zeile in zeilen[1:]:
        g = zeile.strip()
        if g.startswith("E "):
            kern.append(g)
    return re.sub(r"0x[0-9a-fA-F]+", "0x", "\n".join(kern))


def neuer_fehler(gruende):
    if len(gruende) <= 1:
        return True
    letzter = fehlerkern(gruende[-1])
    return not any(letzter == fehlerkern(g) for g in gruende[:-1])


def wiederholung(grundtext, antwort, ergebnis, fruehere=()):
    """Hängt den Wiederholungsteil an den Auftrag."""
    if fruehere:
        liste = "\n\n".join(f"Versuch {i}: {fehlerkern(grund)}" for i, grund in enumerate(fruehere, 1))
        return grundtext + FRUEHERE.format(liste=liste) + WIEDERHOLUNG.format(
            antwort=antwort or "(keine Antwort)", ergebnis=ergebnis)
    return grundtext + WIEDERHOLUNG.format(antwort=antwort or "(keine Antwort)",
                                           ergebnis=ergebnis)


def schaetze(text):
    """Geschätzte Token: UTF-8-Bytes des ganzen Textes durch BYTE_JE_TOKEN_CODE, aufgerundet."""
    return math.ceil(len(text.encode("utf-8")) / BYTE_JE_TOKEN_CODE)


def modell_fuer_token(token):
    """Das erste Modell aus MODELL_TURBO, MODELL_GROSS, dessen Grenze token nicht übersteigt; sonst None."""
    for modell in (MODELL_TURBO, MODELL_GROSS):
        if token <= GRENZE[modell]:
            return modell
    return None


def modell_fuer(text):
    return modell_fuer_token(schaetze(text))


def max_tokens(text, modell=MODELL_TURBO):
    """Antwortlänge für diese Anfrage (K25, BL-34): der ganze Rest des Fensters. GRENZE lässt jeder Anfrage
    mindestens AUSGABE_TOKEN; weil die Schätzung über der gemessenen Zahl liegt, erreichen Prompt und Antwort das
    Fenster nie."""
    return FENSTER[modell] - schaetze(text)


def passt(text, modell=MODELL_TURBO):
    return schaetze(text) <= GRENZE[modell]


def wiederholung_menschen(auftrag, text, fehler, modell=None):
    """Wiederholungs-Auftrag nach Formfehlern. Mit modell wird der Vortext so weit gekürzt
    (vom Ende her), dass die Wiederholung in dessen Fenster passt (HM-63). Im Kit hier statt in
    abschluss.py: abnahmetest braucht sie, abschluss zieht erst mit S5c ins Kit."""
    def bau(vortext):
        return (
            auftrag
            + "\n=== DEIN VORIGER TEXT ===\n" + vortext
            + "\n\n=== FEHLER ===\n" + "; ".join(fehler)
            + "\nSchreib den Text neu, ohne diese Fehler.\n"
        )

    ergebnis = bau(text)
    if modell is None or passt(ergebnis, modell):
        return ergebnis
    lo, hi = 0, len(text)  # größte passende Länge des Vortexts
    while lo < hi:
        mitte = (lo + hi + 1) // 2
        if passt(bau(text[:mitte]), modell):
            lo = mitte
        else:
            hi = mitte - 1
    return bau(text[:lo])
