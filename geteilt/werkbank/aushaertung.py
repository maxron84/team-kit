"""Stufe 1 — Plan lesen: Kopf und Stufen."""

import ast
import os
import re
import subprocess
import sys
from pathlib import Path

import abnahmetest
import abschluss
import bashteile
import bau
import bauauftrag
import bausteine
import dartteile
import jsteile
import kitpfade
import phpteile
import pwshteile
import textmass
import wege
from modellwahl import MODELL_GROSS


class AushaertungFalsch(Exception):
    """Falsche Eingabe (später Exit 3)."""


EXIT_OFFEN = 7


KOPF = ("Plan", "Typ", "Stufen", "Auftrag", "Vorbild", "RALPH_CAP", "BUDGET_EMPFEHLUNG_USD")

DATEIEN_JE_STUFE = 2
VORLAGEN_JE_STUFE = 1

# Rücklage für die Rot-Ausgabe, die `bau` anhängt (höchstens bau.AUSGABE_ENDE_ZEICHEN Zeichen,
# zwei Byte je Zeichen als vorsichtige Schätzung; HM-77).
ROT_RUECKLAGE = "ä" * (bau.AUSGABE_ENDE_ZEICHEN + 1)

HOCHKOMMA = ("'", "\u2018", "\u2019", "\u201a", "\u201b")


def stufen(text):
    """Nummern (Gruppe 2 als Zahl) der Zeilen, auf die bauauftrag._STUFE passt und
    die außerhalb jedes Codezauns stehen, in der Reihenfolge des Textes."""
    text = text.replace("\r\n", "\n")
    zeilen = text.split("\n")
    ergebnis = []
    for zeile, zustand, oeffnet in bauauftrag._zeilen_mit_zaun(zeilen):
        if zustand is None:
            m = bauauftrag._STUFE.search(zeile)
            if m:
                ergebnis.append(int(m.group(2)))
    return ergebnis


def fokus(wurzel, plan, lokal_bis=None):
    text = (wurzel / plan).read_text(encoding="utf-8")
    zeilen = text.replace("\r\n", "\n").split("\n")

    oeffnet_count = sum(1 for _, state, oeffnet in bauauftrag._zeilen_mit_zaun(zeilen)
                        if oeffnet and state == "fokus")
    if oeffnet_count != 1:
        raise AushaertungFalsch(f"genau ein fokus-Zaun erwartet, gefunden {oeffnet_count}")

    fokus_zeilen = [z for z, state, _ in bauauftrag._zeilen_mit_zaun(zeilen) if state == "fokus"]
    inhalt = fokus_zeilen[1:-1]

    naht = []
    bewusst = []
    marv = []
    for zeile in inhalt:
        if zeile.strip() == "":
            continue
        if zeile.startswith("naht:"):
            naht.append(zeile[len("naht:"):].strip())
        elif zeile.startswith("bewusst:"):
            bewusst.append(zeile[len("bewusst:"):].strip())
        elif zeile.startswith("marv:"):
            marv.append(zeile[len("marv:"):].strip())
        else:
            raise AushaertungFalsch(f"fokus: unbekannte Zeile: {zeile}")

    if not naht:
        raise AushaertungFalsch("fokus: keine naht")

    N = abschluss.kaskade(plan)
    kopf = abschluss.kopf(text)
    thema = kopf["Plan"].removeprefix(f"Kaskade {N} — ")
    stufen_nummern = stufen(text)
    k = len(stufen_nummern)
    cap = max(stufen_nummern, default=0)
    bis = cap if lokal_bis is None else lokal_bis
    titel = []
    for n in stufen_nummern:
        m = bauauftrag._STUFE.match(bauauftrag._block(zeilen, n, plan)[0][0])
        titel.append(re.sub(r"^[\s—\-:]+", "", m.group(3)).strip() or f"Stufe {n}")

    if bis == cap:
        anfang = f"Kaskade {N} ({thema}): {k} lokale Stufen, je ein lokaler Commit feat(stufeN): "
    elif bis == 0:
        anfang = f"Kaskade {N} ({thema}): {k} Stufen in der Cloud (Ralph), je ein Commit feat(stufeN): "
    else:
        anfang = (f"Kaskade {N} ({thema}): {k} Stufen, 1 bis {bis} lokal, "
                  f"{bis + 1} bis {cap} in der Cloud (Ralph), je ein Commit feat(stufeN): ")

    ergebnis = (anfang
                + "; ".join(f"({i}) {t}" for i, t in enumerate(titel, 1))
                + "."
                + " Prüfe die Nähte zu bestehenden Verträgen: "
                + " ".join(f"({i}) {n}" for i, n in enumerate(naht, 1)))

    if bewusst:
        ergebnis += " Bewusst so und kein Fund: " + "; ".join(bewusst) + "."
    if marv:
        ergebnis += " Marv zusätzlich: " + " ".join(marv)

    return ergebnis


def fokusfehler(text):
    fehler = []
    for c in HOCHKOMMA:
        if c in text:
            fehler.append(f"Hochkomma: U+{ord(c):04X}")
    if "\n" in text or "\r" in text:
        fehler.append("Zeilenende")
    return fehler


def naht_fehler(naehte, staemme):
    """Je Naht (Zeile ohne Kennwort) die Form <modul>.<funktion>: <text> prüfen: text, modul und funktion
    nicht leer, genau ein Punkt dazwischen, modul in staemme; liefert die Liste der Fehler, leer heißt
    in Ordnung."""
    fehler = []
    for naht in naehte:
        m = re.match(r"^([\w-]+)\.([\w:-]+): (.+)$", naht)  # Welle S8b1: auch Skripte wie haus-assistent
        if not m:
            fehler.append(f"fokus: naht {naht} nicht in der Form modul.funktion: text")
            continue
        if m.group(1) not in staemme:
            fehler.append(f"fokus: naht {naht} nennt keine Datei aus aendern oder neu einer Stufe")
    return fehler


# Welle S8b2: die Endungen der Sprachen des Produkts aus der Tabelle (wege.SPRACHEN) — Python und Bash.
ENDUNGEN = tuple(s.endung for s in wege.SPRACHEN.values())


def naht_pruefen(wurzel, plan):
    """Den fokus-Zaun des Plans lesen, die Stämme aller .py- und .sh-Dateien (ENDUNGEN) aus aendern und neu aller
    Stufen mit Zaun bauauftrag sammeln und naht_fehler liefern; ohne einen Stamm eine leere Liste."""
    text = (wurzel / plan).read_text(encoding="utf-8")
    zeilen = text.replace("\r\n", "\n").split("\n")
    fokus_zeilen = [z for z, state, _ in bauauftrag._zeilen_mit_zaun(zeilen) if state == "fokus"]
    naehte = []
    for zeile in fokus_zeilen[1:-1]:
        if zeile.startswith("naht:"):
            naehte.append(zeile[len("naht:"):].strip())
    staemme = set()
    for n in sorted(set(stufen(text))):
        try:
            auftrag = bauauftrag.lies(wurzel, plan, n)
        except bauauftrag.AuftragFalsch:
            continue
        for pfad in auftrag.aendern + auftrag.neu:
            if pfad.endswith(ENDUNGEN):
                staemme.add(Path(pfad).stem)
    if not staemme:
        return []
    return naht_fehler(naehte, staemme)


def fehler_plan(wurzel, plan, lokal_bis=None):
    """Liste der Fehler für den Plan unter wurzel/plan; leer heißt in Ordnung."""
    text = (wurzel / plan).read_text(encoding="utf-8")
    kopf = abschluss.kopf(text)
    fehler = []

    for feld in KOPF:
        wert = kopf.get(feld)
        if wert is None or wert == "":
            fehler.append(f"Plankopf: es fehlt {feld}")

    nummern = stufen(text)
    if not nummern:
        fehler.append("Keine Stufen")
    else:
        if nummern != list(range(1, len(nummern) + 1)):
            fehler.append("Stufen nicht lückenlos: " + ", ".join(str(n) for n in nummern))

        ralph_cap = kopf.get("RALPH_CAP")
        if ralph_cap is not None and ralph_cap != "":
            cap = int(ralph_cap)
            letzte = max(nummern)
            if cap != letzte:
                fehler.append(f"RALPH_CAP={ralph_cap}, letzte Stufe {letzte}")

        zeilen = text.replace("\r\n", "\n").split("\n")
        for n in sorted(set(nummern)):
            if lokal_bis is None or n <= lokal_bis:
                try:
                    bauauftrag.lies(wurzel, plan, n)
                except bauauftrag.AuftragFalsch as e:
                    fehler.append(f"Stufe {n}: {e}")
            else:
                try:
                    eintraege = bauauftrag._block(zeilen, n, plan)
                except bauauftrag.AuftragFalsch as e:
                    fehler.append(f"Stufe {n}: {e}")
                else:
                    if any(oeffnet and zaun == "bauauftrag" for _, zaun, oeffnet in eintraege):
                        fehler.append(f"Stufe {n}: Cloud-Stufe (LOKAL_BIS={lokal_bis}) mit bauauftrag-Zaun")

    return fehler


def fehler_schnitt(wurzel, plan):
    """Liste der Fehler für den Stufenschnitt; leer heißt in Ordnung."""
    text = (wurzel / plan).read_text(encoding="utf-8")
    fehler = []
    for n in sorted(set(stufen(text))):
        try:
            auftrag = bauauftrag.lies(wurzel, plan, n)
        except bauauftrag.AuftragFalsch:
            continue

        k = len(auftrag.aendern) + len(auftrag.neu)
        if k > DATEIEN_JE_STUFE:
            fehler.append(f"Stufe {n}: {k} Dateien zu ändern, höchstens {DATEIEN_JE_STUFE}")

        zeilen = auftrag.aufgabe.replace("\r\n", "\n").split("\n")
        vorlagen = sum(1 for _, _, oeffnet in bauauftrag._zeilen_mit_zaun(zeilen) if oeffnet)
        if vorlagen > VORLAGEN_JE_STUFE:
            fehler.append(f"Stufe {n}: {vorlagen} wörtliche Vorlagen, höchstens {VORLAGEN_JE_STUFE}")

        inhalte = {}
        for pfad in auftrag.lesen:
            p = wurzel / pfad
            inhalte[pfad] = p.read_bytes() if p.exists() else b""
        for pfad in auftrag.aendern:
            p = wurzel / pfad
            inhalte[pfad] = p.read_bytes() if p.exists() else b""
        for a in auftrag.abnahme:
            q = wurzel / a.quelle
            inhalte[a.ziel] = q.read_bytes() if q.exists() else b""

        g = bauauftrag.GRENZE[MODELL_GROSS]
        t = bauauftrag.schaetze(bauauftrag.baue(auftrag, inhalte, ROT_RUECKLAGE))
        if t > g:
            fehler.append(f"Stufe {n}: Auftrag zu groß ({t} Token geschätzt, höchstens {g})")

    return fehler


def php_seite(pfad):
    """Ob pfad eine Seite in PHP ist (eine Datei .php direkt im Produktivcode, Welle S84a, Kit-BL-582), wie
    planer.php_seite; eine Seite schreibt die Stufe als Ganzes, ohne Zeile funktion."""
    prod = kitpfade.produktivcode()
    rest = pfad[len(prod) + 1:] if pfad.startswith(prod + "/") else ""
    return bool(rest) and "/" not in rest and rest.endswith(".php")


def pwsh_programm(pfad):
    """Ob pfad ein Programm in PowerShell ist (eine Datei .ps1 direkt im Produktivcode, Welle S110, Kit-BL-387); auch das
    schreibt die Stufe als Ganzes, ohne Zeile funktion."""
    prod = kitpfade.produktivcode()
    rest = pfad[len(prod) + 1:] if pfad.startswith(prod + "/") else ""
    return bool(rest) and "/" not in rest and rest.endswith(".ps1")


def _js_start(pfad):
    """Ob das Modul in JavaScript beim Laden selbst etwas tut (jsteile.startet) oder erst in diesem Plan entsteht."""
    try:
        return jsteile.startet(pfad.read_text(encoding="utf-8", errors="replace"))
    except OSError:
        return pfad.name == "main.js"


def funktion_pruefen(wurzel, plan):
    """Die Zeilen funktion je Stufe (K26): (fehler, hinweise). Ein Fehler ist ein Name, der weder oberster Ebene in
    einer .py-Datei aus aendern steht noch in einer Python-Vorlage des Plans eine Zeile mit def, class oder name =
    beginnt; bau lehnte sonst jeden Versuch ab. Ein Hinweis ist eine Stufe, die eine .py-Datei ändert und keine Zeile
    funktion hat: bau zäunt sie nicht ein und teilt sie nicht. In Bash (Welle S8b2) gelten die Teile eines Skripts aus
    aendern und die Teile der Vorlagen im Zaun bash (bashteile), und eine .sh ohne Zeile funktion ist ein Hinweis."""
    text = (wurzel / plan).read_text(encoding="utf-8").replace("\r\n", "\n")
    muster = re.compile(r"(?:async def|def|class) (\w+)|(\w+) *=(?!=)")
    vorlagen = set()
    for zeile, zaun, oeffnet in bauauftrag._zeilen_mit_zaun(text.split("\n")):
        m = muster.match(zeile) if zaun == "python" and not oeffnet else None
        if m:
            vorlagen.add(m.group(1) or m.group(2))
    for _, code in re.findall(r"^(`{3,})[ \t]*bash[^\n]*\n(.*?)^\1[ \t]*$", text, re.M | re.S):
        vorlagen.update(bashteile.code_namen(code))
    # Welle S75c (Kit-BL-395): die Teile der Vorlagen im Zaun javascript (oder js)
    for _, code in re.findall(r"^(`{3,})[ \t]*(?:javascript|js)[ \t]*\n(.*?)^\1[ \t]*$", text, re.M | re.S):
        vorlagen.update(jsteile.code_namen(code))
    # Welle S84a (Kit-BL-582): die Teile der Vorlagen im Zaun php (eine Seite hat keine)
    for _, code in re.findall(r"^(`{3,})[ \t]*php[ \t]*\n(.*?)^\1[ \t]*$", text, re.MULTILINE | re.DOTALL):
        vorlagen.update([] if phpteile.ist_seite(code) else phpteile.code_namen(code))
    # Welle S92 (Kit-BL-396): die Teile der Vorlagen im Zaun dart
    for _, code in re.findall(r"^(`{3,})[ \t]*dart[ \t]*\n(.*?)^\1[ \t]*$", text, re.MULTILINE | re.DOTALL):
        vorlagen.update(dartteile.code_namen(code))
    # Welle S110 (Kit-BL-387): die Teile der Vorlagen im Zaun powershell (ein Programm hat keine); ihre Namen
    # unterscheiden groß und klein nicht
    vorlagen_ps = set()
    for _, code in re.findall(r"^(`{3,})[ \t]*(?:powershell|pwsh|ps1)[ \t]*\n(.*?)^\1[ \t]*$", text, re.M | re.S):
        vorlagen_ps.update([] if pwshteile.ist_programm(code) else map(str.lower, pwshteile.code_namen(code)))
    fehler, hinweise = [], []
    for n in sorted(set(stufen(text))):
        try:
            auftrag = bauauftrag.lies(wurzel, plan, n)
        except bauauftrag.AuftragFalsch:
            continue
        py = [p for p in auftrag.aendern if p.endswith(".py")]
        sh = [p for p in auftrag.aendern if p.endswith(".sh")]
        js = [p for p in auftrag.aendern if p.endswith(".js")]  # Welle S75c
        if not auftrag.funktionen:  # Welle S106 (Kit-BL-725): den Start der Seite schreibt eine Stufe ganz
            js = [p for p in js if not _js_start(wurzel / p)]
        php = [p for p in auftrag.aendern if p.endswith(".php") and not php_seite(p)]  # Welle S84a
        dart = [p for p in auftrag.aendern if p.endswith(".dart")]  # Welle S92
        ps = [p for p in auftrag.aendern if p.endswith(".ps1") and not pwsh_programm(p)]  # Welle S110
        if (py or sh or js or php or dart or ps) and not auftrag.funktionen:
            hinweise.append(f"Stufe {n}: ändert {', '.join(py + sh + js + php + dart + ps)} ohne Zeile funktion (kein "
                            "Zaun, keine Teile)")
        oben, oben_ps = set(), set(vorlagen_ps)
        for p in ps:
            try:
                oben_ps.update(map(str.lower, pwshteile.namen((wurzel / p).read_text(encoding="utf-8-sig"))))
            except (OSError, ValueError, pwshteile.TeilFalsch):
                continue
        for p in dart:
            try:
                oben.update(dartteile.namen((wurzel / p).read_text(encoding="utf-8-sig")))
            except (OSError, ValueError, dartteile.TeilFalsch):
                continue
        for p in php:
            try:
                oben.update(phpteile.namen((wurzel / p).read_text(encoding="utf-8-sig")))
            except (OSError, ValueError, phpteile.TeilFalsch):
                continue
        for p in js:
            try:
                oben.update(jsteile.namen((wurzel / p).read_text(encoding="utf-8-sig")))
            except (OSError, ValueError, jsteile.TeilFalsch):
                continue
        for p in sh:
            try:
                oben.update(bashteile.namen((wurzel / p).read_text(encoding="utf-8-sig")))
            except (OSError, ValueError, bashteile.TeilFalsch):
                continue
        for p in py:
            try:
                baum = ast.parse((wurzel / p).read_text(encoding="utf-8-sig"))
            except (OSError, SyntaxError, ValueError):
                continue
            for knoten in baum.body:
                if getattr(knoten, "name", None):
                    oben.add(knoten.name)
                oben.update(z.id for z in getattr(knoten, "targets", []) if isinstance(z, ast.Name))
                ziel = getattr(knoten, "target", None)
                if isinstance(ziel, ast.Name):
                    oben.add(ziel.id)
        for name in auftrag.funktionen:
            if name not in oben and name not in vorlagen and name.lower() not in oben_ps:
                fehler.append(f"Stufe {n}: funktion {name} steht in keiner Datei aus aendern und in keiner Vorlage")
    return fehler, hinweise


# Die Sequenz des Kits (Welle S5c; Entscheid des Owners, woertlich „Die Sequenz des Kits (Recommended)“): Zeiger
# umlegen, Konsistenz-Check, Start, dann der Abschluss des Architekten — die Scharfschalt-Sequenz aus der Vorlage
# (Regel 4). Die Bau-Kette aus `Feld H` (werkbank.py bau … && echo N > .ralph-state) faellt weg: Den Bau faehrt
# seit Welle S1 der Loop des Kits, und die Pruefrollen startet die Vollautomatik. Zum Schluss entlaedt die
# Werkbank ihre Modelle (K26, BL-33).
SCHLUSS = "# Zum Schluss: Modelle der Werkbank entladen; ein Modell, das weichen musste, kommt zurück.\n"
WERKBANK = "team/werkbank/werkbank.py"
# Welle S48 (Kit-BL-502): Die volle Suite der Vollautomatik läuft wie plan und bau in einer Wegwerf-Kopie mit dem,
# was git kennt (werkbank.py suite). Im Feld legte die Handabnahme eine Datei an, die git ignoriert; zwei alte Tests
# lasen sie mit, und bau hielt vor der ersten Stufe an, wo plan den Bestand grün fand. Nur für Stacks mit pytest.
SUITE = ("# Die volle Suite wie plan und bau: in einer Kopie mit dem, was git kennt (Kit-BL-502)\n"
         f"export TEAM_SMOKE_TEST='python3 {WERKBANK} suite'\n")
# Welle S114 (Kit-BL-387): dasselbe in pwsh. Die Variable gälte danach in der Shell weiter; darum nimmt sie das Skript in
# finally wieder weg.
SUITE_PWSH = SUITE.replace("export TEAM_SMOKE_TEST='python3", "$env:TEAM_SMOKE_TEST = 'python")


def _mit_suite(wurzel):
    """Ob die Sequenz die volle Suite mit werkbank.py suite fährt: bei jedem Stack mit pytest (Kit-BL-502); eine
    werkbank.toml, die sich nicht lesen lässt, zählt wie keine."""
    try:
        return bausteine.mit_pytest(wege.stack(wurzel))
    except wege.WegFalsch:
        return True


def _bahn(bahn):
    """Entscheidet die Bahn aus bahn: None folgt dem System, bash und pwsh bleiben, sonst ValueError."""
    if bahn is None:
        return "pwsh" if os.name == "nt" else "bash"
    if bahn in ("bash", "pwsh"):
        return bahn
    raise ValueError(f"bahn: {bahn}: erlaubt sind bash, pwsh")


# Welle S33 (Kit-BL-460): Die Sequenz als ein Befehl. In `Feld K` kopierte der Mensch den Block aus sequenz.md ins
# Terminal: einmal kam er gekürzt an, einmal riss ein mitkopierter Zaun aus Backticks die Shell auf, und den Exit der
# Kette sah niemand, weil zuletzt entladen lief. Das Skript neben sequenz.md fährt dieselben Schritte; sein Exit ist
# der der Kette.
SKRIPT = {"bash": "sequenz.sh", "pwsh": "sequenz.ps1"}
OHNE_SCHLUESSEL_PWSH = "Remove-Item Env:OPENROUTER_API_KEY -ErrorAction SilentlyContinue; "


def skriptname(bahn=None):
    """Der Name des Skripts der Sequenz in der Bahn bash oder pwsh; None folgt dem System (Kit-BL-460)."""
    return SKRIPT[_bahn(bahn)]


def befehl(plan, bahn=None):
    """Der eine Befehl, mit dem der Mensch die Sequenz von plan im Projektordner fährt: ohne OPENROUTER_API_KEY, mit
    der Exit-Zahl am Ende (Kit-BL-460)."""
    bahn = _bahn(bahn)
    pfad = f"{plan[:-3]}/{SKRIPT[bahn]}"
    if bahn == "pwsh":
        return f'{OHNE_SCHLUESSEL_PWSH}pwsh -NoProfile -File {pfad}; "Exit $LASTEXITCODE"'
    return f'env -u OPENROUTER_API_KEY bash {pfad}; echo "Exit $?"'


def befehl_startpruefung(bahn=None):
    """Was die Sequenz vor dem Start prüft, allein: Es startet nichts (Welle S136, Kit-BL-839)."""
    if _bahn(bahn) == "pwsh":
        return OHNE_SCHLUESSEL_PWSH + ".\\vollautomatik.cmd --pruefen"
    return "env -u OPENROUTER_API_KEY ./vollautomatik.sh --pruefen"


def befehl_plan(plan, bahn=None):
    """Plan und Aushärtung von plan in einer Zeile für den Menschen (Kit-BL-461): architekt plan mit dem Auftrag
    <planstamm>/auftrag.md, bei Exit 0 gleich architekt aushaertung; ohne OPENROUTER_API_KEY, mit der Exit-Zahl am
    Ende. Endet plan anders, läuft die Aushärtung nicht."""
    bahn = _bahn(bahn)
    auftrag = f"{plan[:-3]}/auftrag.md"
    if bahn == "pwsh":
        return (f"{OHNE_SCHLUESSEL_PWSH}.\\architekt.cmd plan {auftrag} && .\\architekt.cmd aushaertung {plan}; "
                '"Exit $LASTEXITCODE"')
    return (f"env -u OPENROUTER_API_KEY ./architekt.sh plan {auftrag} && "
            f'env -u OPENROUTER_API_KEY ./architekt.sh aushaertung {plan}; echo "Exit $?"')


def befehl_aushaertung(plan, bahn=None):
    """Die Aushärtung von plan allein, in einer Zeile für den Menschen (Welle S98, Kit-BL-691): Der Plan liegt, seine
    Sequenz fehlt, etwa weil die Zeile aus befehl_plan nach dem Plan anhielt; ohne OPENROUTER_API_KEY, mit der
    Exit-Zahl. Im Feld fehlte sie: Der Berater fuhr trotz Freigabe nicht weiter, 26 Minuten für einen Schritt von
    0,2 s."""
    bahn = _bahn(bahn)
    if bahn == "pwsh":
        return f"{OHNE_SCHLUESSEL_PWSH}.\\architekt.cmd aushaertung {plan}" + ENDE[bahn]
    return f"env -u OPENROUTER_API_KEY ./architekt.sh aushaertung {plan}" + ENDE[bahn]


# Welle S37 (Kit-BL-463): Auch der Closeout hat eine Zeile, damit der Berater die Kaskade auf Freigabe bis zum Ende
# fahren kann (werkbank.py fahren); ohne sie hielt er vor dem Abschluss an.
ENDE = {"bash": '; echo "Exit $?"', "pwsh": '; "Exit $LASTEXITCODE"'}


def befehl_abschluss(plan, bahn=None):
    """Der Abschluss des Architekten für plan in einer Zeile für den Menschen (Kit-BL-463): der erste Lauf legt die
    Fragen an, derselbe Befehl schreibt nach den Antworten das Doc; ohne OPENROUTER_API_KEY, mit der Exit-Zahl."""
    bahn = _bahn(bahn)
    if bahn == "pwsh":
        return f"{OHNE_SCHLUESSEL_PWSH}.\\architekt.cmd abschluss {plan}" + ENDE[bahn]
    return f"env -u OPENROUTER_API_KEY ./architekt.sh abschluss {plan}" + ENDE[bahn]


def befehl_buchen(n, domaene, bahn=None):
    """Die Buchung der Kosten von Kaskade n mit team-status und der Commit von .budget-ledger in einer Zeile
    (Kit-BL-463, wie Kit-BL-459 verlangt); ohne bekannte Domäne (etwa <domaene>) leer."""
    if not re.fullmatch(r"[A-Za-z0-9_-]+", str(domaene or "")):
        return ""
    bahn = _bahn(bahn)
    nachricht = f"chore(budget): Kosten Kaskade {n} gebucht"
    if bahn == "pwsh":
        return (f".\\team-status.cmd --rollen-abschluss {n} {domaene}; if ($LASTEXITCODE -eq 0) {{ git add "
                f'.budget-ledger; git commit -m "{nachricht}" }}' + ENDE[bahn])
    return (f"./team-status.sh --rollen-abschluss {n} {domaene} && git add .budget-ledger && "
            f'git commit -m "{nachricht}"' + ENDE[bahn])


def ohne_ende(zeile):
    """Die Zeile ohne die Exit-Zahl am Ende (Kit-BL-463): Das Kit fährt nur den Befehl und nennt den Exit selbst."""
    for ende in ENDE.values():
        if zeile.endswith(ende):
            return zeile[:-len(ende)]
    return zeile


def skript(plan, fokus_text, bahn=None, suite=True):
    """Die Sequenz von plan als Skript in der Bahn bash oder pwsh (Kit-BL-460). Es wechselt in die Wurzel des Repos
    und setzt Zeiger und Stufe nur, wenn .ralph-plan noch nicht plan nennt: Nach einem Halt fährt derselbe Befehl ab
    der Stufe des Loops weiter. Dann die Kette aus Konsistenz-Check, Start und Abschluss des Architekten; ihr Exit ist
    der des Skripts. entladen läuft danach immer, auch nach Strg+C. Mit suite fährt die Vollautomatik ihre volle Suite
    mit werkbank.py suite (Welle S48, Kit-BL-502; in pwsh seit Welle S114)."""
    bahn = _bahn(bahn)
    nr = abschluss.kaskade(plan)
    kopf = (f"# Sequenz der Kaskade {nr}, geschrieben von werkbank.py aushaertung aus {plan} (Kit-BL-460).\n"
            f"# Fahren im Projektordner: {befehl(plan, bahn)}\n"
            "# Der Exit ist der der Kette (Konsistenz-Check, Start, Abschluss); entladen läuft danach immer.\n")
    eins = "# 1. Zeiger und Stufe, nur für eine neue Kaskade: Nach einem Halt fährt der Loop ab seiner Stufe weiter\n"
    zwei = "# 2. Fokus, Konsistenz-Check, Start, dann der Abschluss des Architekten\n"
    if bahn == "pwsh":
        return (kopf
                + "Set-Location (git rev-parse --show-toplevel)\n"
                + "if ($LASTEXITCODE -ne 0) { exit 2 }\n"
                + eins
                + '$zeiger = "$(Get-Content -Path .ralph-plan -TotalCount 1 -ErrorAction SilentlyContinue)".Trim()\n'
                + f"if ($zeiger -ne '{plan}') {{\n"
                + f"    Set-Content -Path .ralph-plan -Value '{plan}'\n"
                + "    Set-Content -Path .ralph-state -Value '1'\n"
                + "}\n"
                + f'"Kaskade {nr} ab Stufe $(Get-Content -Path .ralph-state -TotalCount 1)"\n'
                + zwei
                + (SUITE_PWSH if suite else "")
                + f"$env:TEAM_REDTEAM_FOCUS = '{fokus_text}'\n"
                + "$code = 1\n"
                + "try {\n"
                + "    .\\vollautomatik.cmd --pruefen && .\\vollautomatik.cmd && .\\architekt.cmd abschluss\n"
                + "    $code = $LASTEXITCODE\n"
                + "} finally {\n"
                + f"    Remove-Item {'Env:TEAM_SMOKE_TEST, ' if suite else ''}Env:TEAM_REDTEAM_FOCUS "
                  "-ErrorAction SilentlyContinue\n"
                + "    " + SCHLUSS
                + f"    python {WERKBANK} entladen\n"
                + "}\n"
                + "exit $code\n")
    return ("#!/usr/bin/env bash\n" + kopf
            + 'cd "$(git rev-parse --show-toplevel)" || exit 2\n'
            + eins
            + f"if [ \"$(head -n 1 .ralph-plan 2>/dev/null)\" != '{plan}' ]; then\n"
            + f"    echo '{plan}' > .ralph-plan\n"
            + "    echo 1 > .ralph-state\n"
            + "fi\n"
            + f'echo "Kaskade {nr} ab Stufe $(cat .ralph-state 2>/dev/null)"\n'
            + zwei
            + (SUITE if suite else "")
            + "# Strg+C beendet die Kette, nicht das Skript: entladen läuft danach noch\n"
            + "trap : INT\n"
            + "# shellcheck disable=SC2016 # Der Fokus ist Text: ein $ darin bleibt stehen\n"
            + f"(export TEAM_REDTEAM_FOCUS='{fokus_text}'; ./vollautomatik.sh --pruefen && ./vollautomatik.sh) && "
            + "./architekt.sh abschluss\n"
            + "code=$?\n"
            + "trap - INT\n"
            + SCHLUSS
            + f"python3 {WERKBANK} entladen\n"
            + 'exit "$code"\n')


def skript_schreiben(wurzel, plan, fokus_text, bahn=None):
    """Schreibt das Skript der Sequenz (skript) nach <planstamm>/<skriptname>, mit LF; in der Bahn pwsh mit BOM wie
    die Skripte des Kits (Kit-BL-460). Liefert den Pfad."""
    bahn = _bahn(bahn)
    pfad = Path(wurzel) / plan[:-3] / SKRIPT[bahn]
    pfad.parent.mkdir(parents=True, exist_ok=True)
    with open(pfad, "w", encoding="utf-8-sig" if bahn == "pwsh" else "utf-8", newline="\n") as f:
        f.write(skript(plan, fokus_text, bahn, suite=_mit_suite(wurzel)))
    return pfad


def sequenz(plan, fokus_text, bahn=None, suite=True):
    """Die Scharfschalt-Sequenz des Kits für plan, kopierfertig in der Bahn bash oder pwsh: Zeiger und Stufe,
    dann Fokus, Konsistenz-Check, Start und Abschluss in einer Zeile, zum Schluss entladen. Seit Welle S33 nennt
    sie vorn den einen Befehl, der dasselbe als Skript fährt (Kit-BL-460); mit suite davor die Zeile, mit der die
    Vollautomatik ihre volle Suite in der Kopie fährt (Welle S48, Kit-BL-502; in pwsh seit Welle S114)."""
    bahn = _bahn(bahn)
    nr = abschluss.kaskade(plan)
    vorher = (f"Erzeugt von `werkbank.py aushaertung` aus `{plan}`. Vorher mit Exit 0: `architekt plan` und "
              f"`architekt aushaertung {plan}`. Den Plan committen und die Planungssitzung buchen, dann als ein "
              f"Befehl im Projektordner (Kit-BL-460):\n\n`{befehl(plan, bahn)}`\n\n"
              f"Das Skript `{plan[:-3]}/{SKRIPT[bahn]}` fährt die Schritte unten. Zeiger und Stufe setzt es nur für "
              "eine neue Kaskade; nach einem Halt fährt derselbe Befehl ab der Stufe des Loops weiter. Sein Exit ist "
              "der der Kette, entladen läuft danach immer. Die Schritte:\n")
    if bahn == "pwsh":
        return (f"# Scharfschalt-Sequenz (pwsh, im Projektordner)\n\n{vorher}\n```powershell\n"
                f"# 1. Zeiger und Stufe (Kaskade {nr})\n"
                f"Set-Content -Path .ralph-plan -Value '{plan}'\n"
                f"Set-Content -Path .ralph-state -Value '1'\n"
                f"# 2. Fokus, Konsistenz-Check, Start, dann der Abschluss des Architekten\n"
                + (SUITE_PWSH if suite else "") +
                f"$env:TEAM_REDTEAM_FOCUS = '{fokus_text}'; .\\vollautomatik.cmd --pruefen && "
                f".\\vollautomatik.cmd && .\\architekt.cmd abschluss; "
                f"Remove-Item {'Env:TEAM_SMOKE_TEST, ' if suite else ''}Env:TEAM_REDTEAM_FOCUS\n"
                + SCHLUSS + f"python {WERKBANK} entladen\n```\n")
    return (f"# Scharfschalt-Sequenz (bash, im Projektordner)\n\n{vorher}\n```bash\n"
            f"# 1. Zeiger und Stufe (Kaskade {nr})\n"
            f"echo {plan} > .ralph-plan\n"
            f"echo 1 > .ralph-state\n"
            f"# 2. Fokus, Konsistenz-Check, Start, dann der Abschluss des Architekten\n"
            + (SUITE if suite else "") +
            f"(export TEAM_REDTEAM_FOCUS='{fokus_text}'; ./vollautomatik.sh --pruefen && ./vollautomatik.sh) && "
            f"./architekt.sh abschluss\n"
            + SCHLUSS + f"python3 {WERKBANK} entladen\n```\n")


def verb(plan, lokal=None):
    def _stderr(msg):
        print(f"werkbank: aushaertung: {msg}", file=sys.stderr)

    try:
        # 1. Wurzel
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise AushaertungFalsch("Wurzel nicht gefunden")
        wurzel = Path(r.stdout.strip())

        # Planname validieren
        try:
            abschluss.kaskade(plan)
        except abschluss.AbschlussFalsch:
            raise AushaertungFalsch(f"Planname passt nicht: {plan}")

        # Plan vorhanden?
        plan_pfad = wurzel / plan
        if not plan_pfad.exists():
            raise AushaertungFalsch(f"Plan fehlt: {plan}")
        if lokal:  # Welle S134 (Kit-BL-817): Sonst baut die Sequenz bis zu der Stufe, an der schon der Plan scheiterte
            import stand  # spät: stand lädt planer, und der dieses Modul
            rot = stand.roter_plan(wurzel, plan)
            if rot and not abschluss.gebaute_stufen(wurzel, plan):
                raise AushaertungFalsch(f"{plan} stammt aus einem Lauf, der nicht grün endete (Entwurf {rot}), auch wenn er "
                                        f"committet ist. Verwirf ihn: werkbank.py verwerfen {plan}; was fehlte, steht im "
                                        "Entwurf, und der Auftrag bleibt (Kit-BL-817)")

        # Im Kit (Welle S5c): werkbank.toml traegt keinen Weg mehr. Ohne Schalter gilt entfernt, wie in `Feld H`
        # und wie TEAM_WEG_ARCHITEKT im Kit: Die fehlenden Abnahmetests schreibt der Architekt in der Sitzung.
        # Mit --lokal schreibt sie das Modell (mit dem Schalter WERKBANK_OPENROUTER ueber OpenRouter) — so ruft
        # das Kit die Werkbank (TEAM_PROGRAMM_AUSHAERTUNG). Den Weg des Baus kennt das Kit (TEAM_WEG_RALPH).
        lokal = False if lokal is None else lokal
        text_plan = plan_pfad.read_text(encoding="utf-8")
        cap = max(stufen(text_plan), default=0)
        bis = cap

        # 2. fehler_plan
        fp = fehler_plan(wurzel, plan, bis)
        if fp:
            for f in fp:
                _stderr(f)
            return 3

        # 3. Fehlende Abnahmequellen
        token = textmass.mass(text_plan)["token"]
        # Welle S92: Einen Plan, den das Modell schrieb (planer.py, unter Annahmen), kürzt niemand von Hand.
        if token > textmass.GRENZE_DATEI and "\n- Geschrieben von werkbank.py plan " not in text_plan:
            print(f"Hinweis: Plan {plan}: {token} Token, höchstens {textmass.GRENZE_DATEI} (kürzen, nie still)")
        nummern = [n for n in stufen(text_plan) if n <= bis]
        if lokal:
            for n in sorted(set(nummern)):
                auftrag = bauauftrag.lies(wurzel, plan, n)
                if not any(not (wurzel / a.quelle).exists() for a in auftrag.abnahme):
                    continue
                erg = abnahmetest.abnahme_lokal(wurzel, plan, n)
                if erg["code"] == 0:
                    for quelle in erg["geschrieben"]:
                        print(f"Abnahmetest geschrieben: {quelle}")
                    for quelle in erg.get("uebersprungen", []):
                        print(f"Abnahmetest übersprungen, schon vorhanden: {quelle}")
                elif erg["code"] == 6:
                    _stderr(f"Abnahmetest nach 3 Versuchen nicht in Form: {'; '.join(erg['fehler'])}")
                    return 6
                elif erg["code"] == 4:
                    _stderr(f"LM Studio: {'; '.join(erg['fehler'])}")
                    return 4
                elif erg["code"] == 130:
                    _stderr("abgebrochen (Strg+C)")
                    return 130
        else:
            fehlend = []
            for n in sorted(set(nummern)):
                auftrag = bauauftrag.lies(wurzel, plan, n)
                for a in auftrag.abnahme:
                    if not (wurzel / a.quelle).exists():
                        fehlend.append(a.quelle)
            if fehlend:
                print(f"Abnahmetests fehlen: {', '.join(fehlend)}")
                return EXIT_OFFEN

        # 4. Abnahmetest-Form
        form_fehler = []
        for n in sorted(set(nummern)):
            auftrag = bauauftrag.lies(wurzel, plan, n)
            for a in auftrag.abnahme:
                inhalt = (wurzel / a.quelle).read_text(encoding="utf-8")
                fehler = abnahmetest.testfehler(inhalt)
                if fehler:
                    form_fehler.append(
                        f"Abnahmetest nicht in Form: {a.quelle}: {'; '.join(fehler)}")
        if form_fehler:
            for f in form_fehler:
                _stderr(f)
            return 3

        # 5. fehler_schnitt
        fs = fehler_schnitt(wurzel, plan)
        if fs:
            for f in fs:
                _stderr(f)
            return 3

        # 5b. Zeilen funktion (K26): ein unbekannter Name ist ein Fehler, fehlende Zeilen sind ein Hinweis
        fz_fehler, fz_hinweise = funktion_pruefen(wurzel, plan)
        for h in fz_hinweise:
            _stderr(f"Hinweis: {h}")
        if fz_fehler:
            for f in fz_fehler:
                _stderr(f)
            return 3

        # 6. Fokus
        text = fokus(wurzel, plan, bis)
        ff = fokusfehler(text)
        if ff:
            _stderr(f"Fokus: {'; '.join(ff)}")
            return 3

        # 6b. Naht-Check
        nf = naht_pruefen(wurzel, plan)
        if nf:
            for f in nf:
                _stderr(f)
            return 3

        # 7. (In `Feld H`: der Plan-Ordner in TEAM_PLAN_ORDNER_BESTAND.) Im Kit faellt die Pruefung (Entscheid
        # des Owners vor S4, mit S5): Die Abnahmequellen schuetzt das Kit selbst (*/stufe-*/*).

        # 8. Sequenz schreiben, daneben ihr Skript für den einen Befehl (Welle S33, Kit-BL-460)
        plan_ohne_md = plan[:-3]
        sequenz_pfad = wurzel / plan_ohne_md / "sequenz.md"
        sequenz_pfad.parent.mkdir(parents=True, exist_ok=True)
        with open(sequenz_pfad, "w", encoding="utf-8", newline="\n") as f:
            f.write(sequenz(plan, text, suite=_mit_suite(wurzel)))
        skript_schreiben(wurzel, plan, text)

        print(f"Plan bereit: {plan}")
        print(f"Sequenz: {plan_ohne_md}/sequenz.md")
        return 0

    except AushaertungFalsch as e:
        _stderr(str(e))
        return 3
    except bauauftrag.AuftragFalsch as e:
        _stderr(str(e))
        return 3
    except ValueError as e:
        _stderr(f"Eingabe nicht lesbar: {e}")
        return 3
    except bausteine.BausteinFehler as e:
        _stderr(str(e))
        return 1
    except OSError as e:
        _stderr(str(e))
        return 1
    except KeyboardInterrupt:
        _stderr("abgebrochen (Strg+C)")
        return 130
