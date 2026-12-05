"""BL-122: Auf der pwsh-Bahn ist ein Exit-Code != 0 ein WERT, keine Ausnahme.

WARUM DIESER TEST EXISTIERT
    Auf einer echten Windows-Maschine brach `kit-einrichten.ps1` in der
    Uebergabe an `install.ps1` ab. Die Meldung nannte `python3.exe` und sah
    aus wie ein fehlendes Python. Es war keines: Der Interpreter lag als
    python.exe da, und der Code sucht python3, python UND py der Reihe nach.

    Was wirklich passierte: Unter Windows liegen in
    %LOCALAPPDATA%\\Microsoft\\WindowsApps App-Execution-Aliase namens
    python.exe und python3.exe. Get-Command gibt sie klaglos zurueck; gestartet
    starten sie keinen Interpreter, sondern oeffnen den Microsoft Store und
    enden mit Exit-Code 9009. Genau dafuer war die Kandidatenschleife gebaut —
    sie prueft die Antwort, nicht den Namen. Nur kam sie nicht dazu.

    Seit PowerShell 7.4 ist $PSNativeCommandUseErrorActionPreference
    standardmaessig $true. Ein NATIVER Befehl mit Exit-Code != 0 loest damit
    einen Fehler nach $ErrorActionPreference aus — und `install.ps1` steht auf
    'Stop'. Der Platzhalter warf also einen TERMINIERENDEN Fehler, bevor die
    naechste Zeile lief. `2>$null` half nicht: Die Meldung kommt von
    PowerShell, nicht vom Programm.

WAS DARAN DIE EIGENTLICHE LEHRE IST
    Die ganze pwsh-Bahn ist fuer den klassischen Vertrag geschrieben:
    aufrufen, $LASTEXITCODE lesen, entscheiden. Unter 7.4 war jede dieser
    Entscheidungen unerreichbar, sobald der Aufrufer auf 'Stop' stand:

      * Team-ClaudeSchreiben liest den Exit-Code der Agenten-CLI. Daran haengen
        die 429-Mechanik, der Abo-nach-Key-Fallback und die Ergebnispruefung.
        JEDER normale CLI-Fehler haette den Lauf gerissen statt ihn zu
        behandeln — die teuerste Stelle im ganzen Kit.
      * `git rev-parse` in install.ps1 traegt die freundliche Meldung
        "ist kein Git-Repository" samt Exit 2. Sie war tot.
      * Die Selbstverifikation (py_compile, pytest) meldet Befunde ueber
        $LASTEXITCODE. Ein roter Testlauf haette den Installer abgebrochen,
        statt ihn rot abschliessen zu lassen.

    Und das war unter Linux nicht messbar — nicht weil die Plattform anders
    ist (die Praeferenz gilt ueberall), sondern weil dort jeder dieser Aufrufe
    GELINGT. Geprueft worden ist immer nur der glueckliche Pfad. Unter Windows
    macht der Store-Platzhalter aus dem gluecklichen Pfad einen Fehlerpfad —
    und legt damit frei, was die ganze Zeit unerreichbar war.

    Dieselbe Familie wie BL-113: eine Zusicherung, die unter pwsh 7 auf Linux
    vollstaendig gruen war und auf dem Ziel an der ersten Datei scheiterte.

WAS DER TEST PRUEFT
    Dass jede ausfuehrbare Datei der pwsh-Bahn die Praeferenz ausdruecklich
    festnagelt. Nicht, dass sie irgendwo steht: dass sie in JEDER Datei steht,
    die einen nativen Befehl aufrufen kann. Eine neue Rolle, die den Pin
    vergisst, faellt hier auf — nicht erst auf einer Windows-Maschine.

DIE ZWEITE HAELFTE DES VERTRAGS (Windows-Nachweis zu BL-361, 2026-12-04)
    "Aufrufen, $LASTEXITCODE lesen" traegt nur, wenn der Aufruf zu Ende
    laufen durfte. Die Kandidatenschleife von `pruefe-windows.ps1` las die
    Version mit `& $k --version 2>&1 | Select-Object -First 1`: Das beendet
    die Pipeline vorzeitig, und unter pwsh 7.7.0 blieb $LASTEXITCODE danach
    leer. git und Python galten als "nicht lauffaehig (Exit )", obwohl beide
    liefen — die Probe meldete zwei Fehler, und die Messung aus BL-361
    dahinter lief nie. Dieselbe Datei kannte die Falle schon beim
    claude-Aufruf und war dort umgangen; an der Schleife stand sie weiter.
    Auf der Bau-Maschine liegt kein pwsh, gefunden hat es erst Windows.
    Deshalb zwei Faelle: ein Waechter am Text, der ueberall laeuft, und die
    Probe selbst an einer Interpreter-Attrappe, wo pwsh da ist.

DIE SCHREIBWEISE (Windows-Nachweis 2026-12-05, Stand 217e518)
    `kit-test.ps1` hielt in Schritt 3/9 an: "Ungefuellte Platzhalter" in
    auswerteregel.py, changelog.py und gegenprobe.py. Dort stehen woertliche
    Klammern in f-Strings (`^{{commit}}` fuer git, `{{datei}}`), keine
    Platzhalter. Die Suche `\\{\\{[A-Z_]+\\}\\}` meint Grossbuchstaben, aber
    PowerShells -match ignoriert die Schreibweise; `grep -E` in kit-test.sh
    nicht, dort blieb es gruen. Eine Klasse aus Grossbuchstaben verlangt in
    pwsh -cmatch — der Waechter dazu laeuft am Text, ueberall.
"""
import os
import re
import subprocess
from pathlib import Path

import pytest

from conftest import (IST_WINDOWS, pfad_voran, ueberspringe_ohne_bahn,
                      ueberspringe_ohne_beide_bahnen, verlange_pwsh)

WURZEL = Path(__file__).resolve().parents[2]
PIN = "$PSNativeCommandUseErrorActionPreference = $false"

# Beide Ablagen: die installierte (Wurzel, team/) und die des Kits (pwsh/).
# Ein nicht passendes Muster liefert einfach nichts.
MUSTER = ("*.ps1", "team/*.ps1", "team/*.psm1", "scripts/*.ps1", "entry/*.ps1",
          "pwsh/*.ps1", "pwsh/*.psm1", "pwsh/entry/*.ps1", "pwsh/scripts/*.ps1")

# team.config.ps1 ist reine Wertzuweisung und ruft nichts auf. Sie steht hier
# namentlich, damit die Ausnahme eine Begruendung hat statt eines Musters.
OHNE_PIN_ERLAUBT = {"team.config.ps1"}


def _dateien():
    treffer = []
    for m in MUSTER:
        treffer.extend(sorted(p for p in WURZEL.glob(m) if p.is_file()))
    return treffer


def test_jede_pwsh_datei_nagelt_die_exitcode_semantik_fest():
    ueberspringe_ohne_beide_bahnen()
    dateien = [p for p in _dateien() if p.name not in OHNE_PIN_ERLAUBT]
    assert dateien, "keine PowerShell-Dateien gefunden — Muster stimmt nicht mehr"
    ohne = [p.relative_to(WURZEL).as_posix()
            for p in dateien if PIN not in p.read_text(encoding="utf-8-sig")]
    assert not ohne, (
        "Ohne '" + PIN + "' macht PowerShell 7.4 aus jedem Exit-Code != 0 "
        "eines nativen Befehls einen Fehler nach $ErrorActionPreference. "
        "Jede Zeile, die danach $LASTEXITCODE liest, ist dann unerreichbar — "
        "einschliesslich der 429-Mechanik: " + ", ".join(ohne))


def test_die_python_suche_fragt_plattformgerecht():
    """Unter Windows zuerst python, sonst zuerst python3.

    python.org und `winget install Python.Python.3.x` legen python.exe und den
    py-Launcher an, KEIN python3.exe — was dort als python3 gefunden wird, ist
    meist der Store-Platzhalter. Unter Linux ist es umgekehrt: python fehlt
    oder zeigt auf Python 2. Eine feste Reihenfolge kann nur eine der beiden
    Plattformen richtig bedienen.
    """
    ueberspringe_ohne_beide_bahnen()
    treffer = [p for p in _dateien()
               if "python3" in p.read_text(encoding="utf-8-sig")
               and "Get-Command" in p.read_text(encoding="utf-8-sig")]
    assert treffer, "keine Datei mit Python-Suche gefunden — Muster stimmt nicht mehr"
    fehlend = []
    for p in treffer:
        text = p.read_text(encoding="utf-8-sig")
        if "'python3', 'python', 'py'" in text or '"python3", "python", "py"' in text:
            if "$IsWindows" not in text:
                fehlend.append(p.relative_to(WURZEL).as_posix())
    assert not fehlend, (
        "Feste Kandidatenreihenfolge ohne Plattformfall — unter Windows wird "
        "damit zuerst der Store-Platzhalter python3.exe befragt: "
        + ", ".join(fehlend))


# --- Der Exit-Code eines Aufrufs, der zu Ende laufen durfte -------------------

# Ein Aufruf mit dem Call-Operator, dessen Ausgabe in `Select-Object -First`
# laeuft. `2>&1` und `&&` sind keine Aufrufe: Vor dem `&` steht dort `>` bzw.
# ein zweites `&`.
FRUEHES_ENDE = re.compile(
    r"(?<![>&\w])&(?!&)\s*[$\w'\"(.].*?\|\s*Select-Object\s+-First\b")
# So weit reicht der Blick nach unten. Am Fundort lagen sieben Zeilen
# zwischen Aufruf und Abfrage, sechs davon Kommentar.
FENSTER = 15

# Der Fundort, wie er bis zum Windows-Nachweis stand, und die Form danach —
# die Gegenprobe, dass der Waechter das eine meldet und das andere nicht.
ALTE_FORM = (
    "        try { $version = (& $k $Versionsschalter 2>&1 | "
    "Select-Object -First 1) } catch { }\n"
    "        # BL-122: Gefunden ist nicht lauffaehig.\n"
    "        if ($LASTEXITCODE -ne 0 -or -not $version) {\n")
NEUE_FORM = (
    "        try { $ausgabe = @(& $k $Versionsschalter 2>&1) } catch { }\n"
    "        $rc = $LASTEXITCODE\n")


def _ohne_blockkommentare(text):
    """`<# … #>` durch Leerzeilen ersetzen — die Zeilennummern bleiben."""
    return re.sub(r"<#.*?#>", lambda m: "\n" * m.group(0).count("\n"), text,
                  flags=re.S)


def _frueh_beendet_und_gelesen(text):
    """Zeilennummern der Aufrufe, deren Pipeline `Select-Object -First`
    vorzeitig beendet und nach denen $LASTEXITCODE gelesen wird."""
    zeilen = _ohne_blockkommentare(text).splitlines()
    funde = []
    for i, zeile in enumerate(zeilen):
        if zeile.lstrip().startswith("#"):
            continue
        treffer = FRUEHES_ENDE.search(zeile)
        if not treffer:
            continue
        danach = [zeile[treffer.end():]] + [
            z for z in zeilen[i + 1:i + 1 + FENSTER]
            if not z.lstrip().startswith("#")]
        if any("$LASTEXITCODE" in z for z in danach):
            funde.append(i + 1)
    return funde


def test_kein_exitcode_nach_einer_vorzeitig_beendeten_pipeline():
    """Erst vollstaendig einsammeln, DANN $LASTEXITCODE lesen. Ein Aufruf,
    dessen Ausgabe `Select-Object -First` vorzeitig beendet, hinterlaesst
    keinen Exit-Code; wer ihn danach liest, entscheidet ueber $null. Vorher:
    `pruefe-windows.ps1` hielt deshalb git und Python fuer nicht lauffaehig.
    """
    ueberspringe_ohne_beide_bahnen()
    assert _frueh_beendet_und_gelesen(ALTE_FORM) == [1], (
        "Der Waechter erkennt den Fundort aus dem Windows-Nachweis nicht mehr.")
    assert not _frueh_beendet_und_gelesen(NEUE_FORM), (
        "Der Waechter meldet die richtige Form.")
    funde = [f"{p.relative_to(WURZEL).as_posix()}:{nr}"
             for p in _dateien()
             for nr in _frueh_beendet_und_gelesen(
                 p.read_text(encoding="utf-8-sig"))]
    assert not funde, (
        "$LASTEXITCODE nach einem Aufruf, dessen Pipeline Select-Object "
        "-First vorzeitig beendet — der Wert bleibt leer, und die "
        "Entscheidung faellt ueber $null. Erst einsammeln: "
        "$a = @(& cmd 2>&1); $rc = $LASTEXITCODE. Fundstellen: "
        + ", ".join(funde))


# --- Die Schreibweise: -match unterscheidet sie nicht -------------------------

# -match, -imatch, -notmatch, -inotmatch — der Operator in jeder Schreibweise,
# das Muster in einfachen oder doppelten Anfuehrungszeichen. -cmatch und
# -cnotmatch treffen hier nicht: Nach dem Strich steht dort ein c.
OHNE_SCHREIBWEISE = re.compile(
    r"-i?(?:not)?match\s+(?:'((?:[^']|'')*)'|\"((?:[^\"`]|`.)*)\")",
    re.IGNORECASE)
KLASSE = re.compile(r"(?<!\\)\[([^\]]*)\]")

# Der Fundort, wie er bis zum Windows-Nachweis stand, die Form danach und ein
# Muster, das beide Schreibweisen ausdruecklich nennt (lib.psm1).
ALTE_PLATZHALTERSUCHE = (
    r"           Where-Object { (Get-Content -Raw $_.FullName) "
    r"-match '\{\{[A-Z_]+\}\}' }).Count) 0")
NEUE_PLATZHALTERSUCHE = ALTE_PLATZHALTERSUCHE.replace("-match", "-cmatch")
BEIDE_SCHREIBWEISEN = r"    if ($wurzel -match '^([A-Za-z]):/(.*)$') {"


def _grossbuchstaben_ohne_schreibweise(text):
    """Zeilennummern, in denen -match ein Muster vergleicht, dessen Klasse
    Grossbuchstaben nennt und Kleinbuchstaben nicht."""
    funde = []
    for nr, zeile in enumerate(_ohne_blockkommentare(text).splitlines(), 1):
        if zeile.lstrip().startswith("#"):
            continue
        for treffer in OHNE_SCHREIBWEISE.finditer(zeile):
            muster = treffer.group(1) if treffer.group(1) is not None \
                else treffer.group(2)
            if any("A-Z" in k and "a-z" not in k
                   for k in KLASSE.findall(muster)):
                funde.append(nr)
                break
    return funde


def test_grossbuchstaben_vergleicht_pwsh_mit_cmatch():
    """PowerShells -match ignoriert die Schreibweise; `[A-Z]` trifft dort
    auch a-z, und die pwsh-Bahn meldet mehr als ihr bash-Zwilling mit
    `grep -E`. Vorher: kit-test.ps1 hielt in Schritt 3/9 an woertlichen
    Klammern in f-Strings an, die kit-test.sh nie meldet."""
    ueberspringe_ohne_bahn("pwsh")
    assert _grossbuchstaben_ohne_schreibweise(ALTE_PLATZHALTERSUCHE) == [1], (
        "Der Waechter erkennt den Fundort aus dem Windows-Nachweis nicht mehr.")
    assert not _grossbuchstaben_ohne_schreibweise(NEUE_PLATZHALTERSUCHE), (
        "Der Waechter meldet die richtige Form.")
    assert not _grossbuchstaben_ohne_schreibweise(BEIDE_SCHREIBWEISEN), (
        "Der Waechter meldet ein Muster, das beide Schreibweisen nennt.")
    funde = [f"{p.relative_to(WURZEL).as_posix()}:{nr}"
             for p in _dateien()
             for nr in _grossbuchstaben_ohne_schreibweise(
                 p.read_text(encoding="utf-8-sig"))]
    assert not funde, (
        "-match vergleicht ohne Ruecksicht auf die Schreibweise: Eine Klasse "
        "aus Grossbuchstaben trifft dort auch Kleinbuchstaben. -cmatch "
        "schreiben. Fundstellen: " + ", ".join(funde))


PROBE = WURZEL / "pwsh" / "pruefe-windows.ps1"


def _interpreter_attrappe(ordner, exitcode, zeile):
    """Ein Interpreter, der `--version` mit `zeile` und `exitcode`
    beantwortet und `-c pass` sofort beendet. Er heisst wie der ERSTE
    Kandidat der Probe: unter Windows `python`, sonst `python3`."""
    ordner.mkdir()
    if IST_WINDOWS:
        (ordner / "python.cmd").write_text(
            "@echo off\r\n"
            f'if "%1"=="--version" (echo {zeile}& exit /b {exitcode})\r\n'
            "exit /b 0\r\n", encoding="ascii")
        return "python"
    datei = ordner / "python3"
    datei.write_text("#!/bin/sh\n"
                     f'if [ "$1" = "--version" ]; then echo "{zeile}"; '
                     f"exit {exitcode}; fi\n"
                     "exit 0\n", encoding="ascii", newline="\n")
    datei.chmod(0o755)
    return "python3"


@pytest.mark.parametrize("fall", ["lauffaehig", "platzhalter"])
def test_die_probe_liest_den_exitcode_nach_der_ganzen_ausgabe(tmp_path, fall):
    """Ein Interpreter, der laeuft, ist gruen — und git daneben auch. Einer,
    der wie der Store-Platzhalter mit einem Code != 0 endet, wird mit genau
    diesem Code gemeldet. Vorher stand bei beiden "(Exit )"."""
    if not PROBE.is_file():
        pytest.skip("pruefe-windows.ps1 liegt nur im Kit, nicht in einer "
                    "Installation (Kit-BL-122)")
    verlange_pwsh()
    if fall == "lauffaehig":
        code, zeile = 0, "Python 3.99.0"
    else:
        code, zeile = (9009 if IST_WINDOWS else 127), "Python was not found"
    name = _interpreter_attrappe(tmp_path / "bin", code, zeile)
    umgebung = dict(os.environ)
    umgebung["PATH"] = pfad_voran(tmp_path / "bin", umgebung)
    umgebung.pop("ANTHROPIC_API_KEY", None)
    r = subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-File",
                        str(PROBE)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=umgebung,
                       stdin=subprocess.DEVNULL, timeout=300)
    ausgabe = r.stdout + r.stderr
    if fall == "lauffaehig":
        assert f"Python — {name} Python 3.99.0" in ausgabe, (
            f"Ein Interpreter, der laeuft, gilt als nicht lauffaehig.\n"
            f"{ausgabe}")
        assert re.search(r"\[ok\]\s+git — git ", ausgabe), (
            f"git laeuft und gilt als nicht lauffaehig.\n{ausgabe}")
        assert "nicht lauffaehig" not in ausgabe, ausgabe
    else:
        assert (f"'{name}' gefunden, aber nicht lauffaehig (Exit {code})"
                in ausgabe), (
            f"Der Code des Platzhalters fehlt in der Warnung.\n{ausgabe}")
