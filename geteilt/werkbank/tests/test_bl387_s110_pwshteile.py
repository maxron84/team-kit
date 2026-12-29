"""Skizze H, Welle S110 (Kit-BL-387): die Teile einer Datei in PowerShell (pwshteile), wie phpteile für PHP.

DER ANLASS
    Der Owner am 2026-12-28 zur Reihenfolge nach der Überarbeitung: PowerShell kommt als Nächstes. In PowerShell baut
    das Kit eine Stufe wie überall: Der Code aus dem Plan ersetzt eine Funktion in ihrer Datei, und was die Stufe nicht
    nennt, bleibt, wie es ist. Dafür muss die Werkbank eine Datei in PowerShell in ihre Teile zerlegen können, auch auf
    einer Maschine ohne pwsh.

WAS HIER GEPRUEFT WIRD
    (1) Die Teile: jede Form einer Deklaration mit ihrem Namen, samt Kommentar darüber; Klammern in Zeichenketten,
        Here-Strings und Kommentaren zählen nicht; beim Zusammensetzen geht nichts verloren.
    (2) Wo eine Anweisung endet: am Zeilenende, außer sie geht sichtbar weiter.
    (3) Das Einsetzen: ersetzen, anhängen, eine Konstante, eine Zeile, die lädt; ein Programm ist ein Ganzes; was
        außerhalb geändert wurde.
    (4) Die Texte im Code, die Maske und die Dateien, die eine Datei lädt.
    (5) Der Syntaxfehler in einem Satz, und was einem Projekt in PowerShell fehlt.
    (6) Mit pwsh: Der Lexer schneidet jede Datei, die PowerShell und das Kit mitbringen, wie PowerShell selbst.
"""
import json
import os
import subprocess
from pathlib import Path

import pytest

import pwshteile

WERKBANK = Path(pwshteile.__file__).resolve().parent
LOESUNGEN = sorted((WERKBANK / "proben" / "pwsh" / "loesungen").glob("*.ps1"))
PWSH = pytest.mark.skipif(pwshteile.shutil.which("pwsh") is None, reason="pwsh fehlt")

DATEI = """# Aufgaben laden und speichern
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

. "$PSScriptRoot/../logik/aufgaben.ps1"

$SCHLUESSEL = 'aufgaben'

# Lädt die Liste.
#
# Leer, wenn noch nichts gespeichert ist.
function Read-Aufgaben {
    param([Parameter(Mandatory)][string]$Pfad)
    if (-not (Test-Path -LiteralPath $Pfad)) { return @() }
    return @(Get-Content -LiteralPath $Pfad -Raw | ConvertFrom-Json)
}

<#
  Speichert die Liste.

  Gibt nichts zurück.
#>
function Save-Aufgaben([string]$Pfad, [object[]]$Aufgaben) {
    ConvertTo-Json -InputObject @($Aufgaben) -Depth 10 | Set-Content -LiteralPath $Pfad -Encoding utf8NoBOM
}

enum Filter { Alle; Offen }
"""

PROGRAMM = """param([string]$Pfad = 'aufgaben.json')
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

. "$PSScriptRoot/logik/aufgaben.ps1"
. "$PSScriptRoot/oberflaeche/menue.ps1"

if ($MyInvocation.InvocationName -ne '.') {
    Start-Menue -Pfad $Pfad
}
"""


def _zusammen(text):
    return "\n".join(z for t in pwshteile.teile(text) for z in t.zeilen)


# --- (1) Die Teile ----------------------------------------------------------------------------------------------------

def test_die_teile_einer_datei():
    alle = pwshteile.teile(DATEI)
    assert [(t.art, t.name) for t in alle if t.art != "leer"] == [
        ("kommentar", None), ("kopf", None), ("kopf", None), ("import", None), ("konstante", "SCHLUESSEL"),
        ("funktion", "Read-Aufgaben"), ("funktion", "Save-Aufgaben"), ("klasse", "Filter")]
    lesen = next(t for t in alle if t.name == "Read-Aufgaben")
    assert lesen.zeilen[0] == "# Lädt die Liste." and lesen.zeilen[-1] == "}", "der Kommentar darüber gehört dazu"
    assert next(t for t in alle if t.name == "Save-Aufgaben").zeilen[:3] == ["<#", "  Speichert die Liste.", ""], \
        "auch einer mit Leerzeile darin"
    assert pwshteile.namen(DATEI) == ["SCHLUESSEL", "Read-Aufgaben", "Save-Aufgaben", "Filter"]
    assert pwshteile.code_namen(DATEI) == pwshteile.namen(DATEI) and pwshteile.code_namen("function F( {") == []
    assert _zusammen(DATEI) + "\n" == DATEI, "nichts geht verloren"
    assert _zusammen(DATEI.replace("\n", "\r\n")) + "\n" == DATEI, "auch mit den Zeilenenden von Windows"


@pytest.mark.parametrize("code, art, name", [
    ("function F { return 1 }", "funktion", "F"), ("FUNCTION f($a) { $a }", "funktion", "f"),
    ("function Get-Summe\n{\n    param([int]$A)\n    return $A\n}", "funktion", "Get-Summe"),
    ("function script:Get-Summe {\n}", "funktion", "Get-Summe"), ("filter Doppelt { $_ * 2 }", "funktion", "Doppelt"),
    ("function Get-Größe { 1 }", "funktion", "Get-Größe"),
    ("class Konto {\n    [int]$Stand\n    [int] Hebe([int]$n) { return $n }\n}", "klasse", "Konto"),
    ("class A : B { }", "klasse", "A"), ("[Flags()]\nenum Rechte { Lesen = 1; Schreiben = 2 }", "klasse", "Rechte"),
    ("[Flags()] enum Rechte { Lesen = 1 }", "klasse", "Rechte"),
    ("$SATZ = 0.19d", "konstante", "SATZ"), ("[decimal]$SATZ = 0.19", "konstante", "SATZ"),
    ("$script:SATZ = 0.19", "konstante", "SATZ"), ("${mit Leerzeichen} = 1", "konstante", "mit Leerzeichen"),
    ("$TABELLE = @{\n    a = 1\n    b = @(1, 2)\n}", "konstante", "TABELLE"),
    ("[ValidateSet('a', 'b')][string]$WAHL = 'a'", "konstante", "WAHL"),
    ("$TEXT = @'\nfunction Nein { }\n'@", "konstante", "TEXT"),
    ("$SUMME = 1 +\n    2", "konstante", "SUMME"), ("$NAMEN = 'a',\n    'b'", "konstante", "NAMEN"),
    ("$ZAHLEN = 1..3 |\n    ForEach-Object { $_ }", "konstante", "ZAHLEN"),
    ("$ZAHLEN = 1..3\n    | ForEach-Object { $_ }", "konstante", "ZAHLEN"),
    ("Set-StrictMode -Version Latest", "kopf", None), ("$ErrorActionPreference = 'Stop'", "kopf", None),
    ("using namespace System.IO", "kopf", None), ("param(\n    [string]$Pfad\n)", "kopf", None),
    ("[CmdletBinding()]\nparam([string]$Pfad)", "kopf", None),
    ("[Console]::OutputEncoding = [System.Text.Encoding]::UTF8", "kopf", None),
    (". \"$PSScriptRoot/x.ps1\"", "import", None), (". (Join-Path $PSScriptRoot 'x.ps1')", "import", None),
    ("Import-Module Pester", "import", None),
    ("if ($MyInvocation.InvocationName -ne '.') {\n    Start-Menue\n}", "start", None),
    ("if ( $MyInvocation.InvocationName -ne '.' )\n{\n    Start-Menue\n}", "start", None),
    ("Write-Host 'x'", "anweisung", None), ("$h.a = 1", "anweisung", None), ("$x += 1", "anweisung", None),
    ("$x -eq 1", "anweisung", None), ("if ($x) {\n    1\n}\nelse {\n    2\n}", "anweisung", None),
    ("try { 1 }\ncatch { 2 }\nfinally { 3 }", "anweisung", None),
    ("do {\n    1\n}\nwhile ($x)", "anweisung", None), ("foreach ($x in 1..3)\n{\n    $x\n}", "anweisung", None),
])
def test_jede_anweisung_mit_ihrer_art_und_ihrem_namen(code, art, name):
    assert [(t.art, t.name) for t in pwshteile.teile(code)] == [(art, name)]
    danach = pwshteile.teile(f"{code}\n\nfunction Danach {{ }}\n")
    assert [(t.art, t.name) for t in danach if t.art != "leer"] == [(art, name), ("funktion", "Danach")]
    if art in pwshteile.DEKLARATION:
        oben = "# Ein Satz mit { darin.\n<# und } einer #>\n"
        teile = pwshteile.teile(f"{oben}{code}\n")
        assert [(t.art, t.name) for t in teile] == [(art, name)]
        assert teile[0].zeilen[:2] == ["# Ein Satz mit { darin.", "<# und } einer #>"]


@pytest.mark.parametrize("inhalt", [
    "'}'", '"}"', "'it''s }'", '"it""s }"', '"`"}"', "'`'", '"$x }"', '"$($m[\'}\']) }"', '"$(if ($a) { "}" }) }"',
    "@'\n}\n'@", '@"\n} "x" }\n"@', '@"\n$(F "}")\n"@', "1 <# } #>", "1 # }", "'a' # }", "${a}b}", "`}",
    "@{ a = '{' }", '"${a}b}"', "'\u201e}\u201c'", "\u2018}\u2019", "\u201c}\u201d", '"🙂 }"', "a#}",
])
def test_eine_klammer_in_einem_text_oder_kommentar_zaehlt_nicht(inhalt):
    if inhalt in ("a#}", "${a}b}"):  # Gegenprobe: a#} ist ein Wort mit einer Klammer, die zählt
        with pytest.raises(pwshteile.TeilFalsch):
            pwshteile.teile(f"function F {{\n    G {inhalt}\n}}\n")
        return
    code = f"function F {{\n    G {inhalt}\n}}\n\nfunction Danach {{ }}\n"
    assert pwshteile.namen(code) == ["F", "Danach"]
    assert [t.zeilen[-1] for t in pwshteile.teile(code) if t.name] == ["}", "function Danach { }"]


def test_ein_kommentar_mit_leerzeile_darunter_gehoert_keinem_teil():
    code = "# Regeln\n\n# zu F\nfunction F { } # Schluss\n\n# am Ende\n"
    assert [(t.art, t.name, t.zeilen) for t in pwshteile.teile(code)] == [
        ("kommentar", None, ["# Regeln"]), ("leer", None, [""]),
        ("funktion", "F", ["# zu F", "function F { } # Schluss"]), ("leer", None, [""]),
        ("kommentar", None, ["# am Ende"])]
    kopf = pwshteile.teile("# Was die Datei tut\nSet-StrictMode -Version Latest\n")
    assert [t.art for t in kopf] == ["kommentar", "kopf"], "was über dem Kopf steht, beschreibt die Datei"


@pytest.mark.parametrize("code, satz", [
    ("function F {\n    G\n", "Zeile 1: { wird nie geschlossen"),
    ("$a = 'x\n", "Zeile 1: eine Zeichenkette mit ' endet nicht"),
    ("$a = 1\n$b = \"x\n", 'Zeile 2: eine Zeichenkette mit " endet nicht'),
    ("$a = @'\nx\n  '@\n", "Zeile 1: ein Here-String @' endet nicht; '@ steht allein in Spalte 0"),
    ("$a = @\"\nx\n", 'Zeile 1: ein Here-String @" endet nicht; "@ steht allein in Spalte 0'),
    ("<# offen\n$a = 1\n", "Zeile 1: ein Kommentar <# endet nicht"),
    ("function F { }\n}\n", "Zeile 2: } passt nicht, es ist keine Klammer offen"),
    ("function F { G(1] }\n", r"Zeile 1: \] passt nicht, \( aus Zeile 1 ist noch offen"),
    ("$a = \"$(G \"\n", "Zeile 1: "), ("$a = 1; $b = 2\n", "Zeile 1: zwei Anweisungen oberster Ebene in einer Zeile"),
    ("function F { } function G { }\n", "Zeile 1: zwei Anweisungen oberster Ebene in einer Zeile"),
])
def test_was_sich_nicht_zerlegen_laesst(code, satz):
    with pytest.raises(pwshteile.TeilFalsch, match=f"^{satz}"):
        pwshteile.teile(code)
    assert pwshteile.code_namen(code) == []


@pytest.mark.parametrize("pfad", LOESUNGEN, ids=lambda p: p.stem)
def test_jede_loesung_der_probe_laesst_sich_zerlegen_und_wieder_einsetzen(pfad):
    text = pfad.read_text(encoding="utf-8")
    assert _zusammen(text).rstrip("\n") == text.rstrip("\n")
    assert pwshteile.einsetzen(text, text, False) == text.rstrip("\n") + "\n"


# --- (2) Wo eine Anweisung endet --------------------------------------------------------------------------------------

@pytest.mark.parametrize("erste, zweite, geht_weiter", [
    ("$A = 1 +", "2", True), ("$A = 1", "+ 2", False), ("$A = F `", "-B 2", True), ("$A = F -B 2", "$C", False),
    ("$A = $x -eq", "3", True), ("$A = F -join", "3", False), ("F *", "$C = 1", False), ("F -and", "$C = 1", False),
    ("$A = 'a' -f", "3", True), ("$A = (1,", "2)", True), ("$A = 'a',", "'b'", True), ("$A = 1 &&", "F", True),
    ("$A =", "3", True), ("F |", "G", True), ("F", "| G", True), ("$A = 1;", "F", False), ("$A = !", "$x", True),
    ("$A = $x -split", "','", True), ("$A = $x -", "1", True),
])
def test_wo_eine_anweisung_endet(erste, zweite, geht_weiter):
    """PowerShell liest die nächste Zeile nur mit, wenn diese sichtbar weitergeht; hinter einem Befehl ist ein * oder
    -and ein Argument."""
    teile = [t for t in pwshteile.teile(f"function Vor {{ }}\n{erste}\n{zweite}\n") if t.name != "Vor"]
    assert (len(teile) == 1 and len(teile[0].zeilen) == 2) is geht_weiter


# --- (3) Einsetzen ----------------------------------------------------------------------------------------------------

def test_ein_teil_ersetzt_den_gleichnamigen_an_seiner_stelle():
    neu = pwshteile.einsetzen(DATEI, "# Neu.\nfunction read-aufgaben([string]$Pfad) { return @() }\n", False)
    assert "# Neu.\nfunction read-aufgaben([string]$Pfad) { return @() }\n\n<#\n  Speichert" in neu, \
        "PowerShell unterscheidet groß und klein nicht"
    assert "Leer, wenn noch nichts" not in neu and "Mandatory" not in neu
    assert pwshteile.einsetzen(DATEI, DATEI, False) == DATEI
    assert pwshteile.einsetzen(DATEI.replace("\n", "\r\n"), DATEI, False) == DATEI


def test_was_neu_ist_kommt_an_seinen_platz():
    code = ("Set-StrictMode -Version Latest\n$ErrorActionPreference = 'Stop'\n. \"$PSScriptRoot/pfade.ps1\"\n\n"
            "$ZWEI = 2\n\nfunction Clear-Aufgaben { }\n")
    neu = pwshteile.einsetzen(DATEI, code, False)
    assert neu.count("Set-StrictMode") == 1 and neu.count("$ErrorActionPreference") == 1, "den Kopf gibt es schon"
    assert '. "$PSScriptRoot/../logik/aufgaben.ps1"\n. "$PSScriptRoot/pfade.ps1"\n' in neu
    assert "$SCHLUESSEL = 'aufgaben'\n\n$ZWEI = 2\n\n# Lädt die Liste." in neu
    assert neu.endswith("enum Filter { Alle; Offen }\n\nfunction Clear-Aufgaben { }\n")
    assert pwshteile.einsetzen("", "function F { }\n", False) == "function F { }\n"
    assert pwshteile.einsetzen("alles alte\n", "\nfunction F { }\r\n\r\n", True) == "function F { }\n", "neu"


@pytest.mark.parametrize("schon_da", [". \"$PSScriptRoot/../logik/aufgaben.ps1\"",
                                      ". '$PSScriptRoot\\..\\logik\\Aufgaben.ps1'"])
def test_eine_datei_wird_nicht_zweimal_geladen(schon_da):
    assert pwshteile.einsetzen(DATEI, f"{schon_da}\n\nfunction F {{ }}\n", False).count("aufgaben.ps1") == 1


def test_wer_noch_nichts_laedt_bekommt_die_zeile_unter_den_kopf():
    text = "Set-StrictMode -Version Latest\n$ErrorActionPreference = 'Stop'\n\nfunction F { }\n"
    neu = pwshteile.einsetzen(text, ". \"$PSScriptRoot/x.ps1\"\n\nfunction F { X }\n", False)
    assert neu == ("Set-StrictMode -Version Latest\n$ErrorActionPreference = 'Stop'\n\n. \"$PSScriptRoot/x.ps1\"\n\n"
                   "function F { X }\n")


def test_ein_programm_ist_ein_ganzes():
    assert pwshteile.ist_programm(PROGRAMM) and pwshteile.ist_programm("Write-Host 'x'\n")
    assert pwshteile.ist_programm("function F {\n"), "was sich nicht zerlegen lässt, ersetzt die Vorlage auch ganz"
    assert not pwshteile.ist_programm(DATEI) and not pwshteile.ist_programm("") and not pwshteile.ist_programm("# x\n")
    anders = PROGRAMM.replace("aufgaben.json", "liste.json")
    assert pwshteile.einsetzen(PROGRAMM, anders, False) == anders
    assert pwshteile.einsetzen(DATEI, PROGRAMM, False) == PROGRAMM
    assert pwshteile.einsetzen("function F {\n", PROGRAMM, False) == PROGRAMM, "die Vorlage schreibt es ganz"
    assert [t.art for t in pwshteile.teile(PROGRAMM) if t.art != "leer"] == ["kopf", "kopf", "kopf", "import", "import",
                                                                            "start"]


@pytest.mark.parametrize("text, code", [(DATEI, "function F {\n"), ("function F {\n", "function G { }\n")])
def test_was_sich_nicht_zerlegen_laesst_ersetzt_keine_datei(text, code):
    """Eine Vorlage mit einem Syntaxfehler löschte sonst alles, was sie nicht nennt."""
    with pytest.raises(pwshteile.TeilFalsch, match="wird nie geschlossen"):
        pwshteile.einsetzen(text, code, False)


def test_was_ausserhalb_der_genannten_teile_geaendert_wurde():
    lesen = DATEI.replace("return @()", "return , @()")
    assert not pwshteile.ausserhalb(DATEI, lesen, ["Read-Aufgaben"])
    assert not pwshteile.ausserhalb(DATEI, lesen, ["read-aufgaben"]), "groß und klein ist dasselbe"
    assert pwshteile.ausserhalb(DATEI, lesen, ["Save-Aufgaben"])
    dazu = pwshteile.einsetzen(DATEI, ". \"$PSScriptRoot/x.ps1\"\n$SCHLUESSEL = 'x'\nfunction F { }\n", False)
    assert not pwshteile.ausserhalb(DATEI, dazu, ["$SCHLUESSEL", "F"]), "Zeilen, die laden, zählen nicht"
    assert pwshteile.ausserhalb(DATEI, dazu, ["F"])
    assert not pwshteile.ausserhalb(PROGRAMM, PROGRAMM + "Write-Host 'x'\n", []), "ein Programm ist ein Ganzes"
    assert not pwshteile.ausserhalb(DATEI, "function F {\n", []), "das zeigen die Tests"


# --- (4) Texte, Maske, geladene Dateien -------------------------------------------------------------------------------

@pytest.mark.parametrize("code, texte, muster", [
    ("Write-Host 'Fertig'", ["Fertig"], ["Fertig"]), ("$t = \"$n Stück, ${m}!\"", [" Stück, ", "!"], ["<> Stück, <>!"]),
    ("$t = \"$($p.Name): $(F 'x')\"", [": ", "x"], ["<>: <>", "x"]),
    ("$t = '{0:N2} EUR' -f $x", ["{0:N2} EUR"], ["<> EUR"]),
    ("$t = \"a`tb`u{20ac}\"", ["a\tb€"], ["a b€"]), ("$t = 'it''s'", ["it's"], ["it's"]),
    ("$t = @'\nerste\nzweite\n'@", ["erste\nzweite"], ["erste zweite"]), ("$t = @\"\n$n da\n\"@", [" da"], ["<> da"]),
    ("# 'kein Text'\n$t = 1", [], []), ("$t = \"$a:$b\"", [":"], ["<>:<>"]),
    ("$t = \"$script:n Tage\"", [" Tage"], ["<> Tage"]),
    # Hinter eine Frage setzt Read-Host selbst einen Doppelpunkt, und so liest ihn der Mensch (die erste Kaskade)
    ("$n = Read-Host 'Name'", ["Name:"], ["Name:"]), ("$n = (Read-Host 'Name:').Trim()", ["Name:"], ["Name:"]),
    ("$n = Read-Host -Prompt \"Menge von $x\"", ["Menge von ", ":"], ["Menge von <>:"]),
    ("$n = read-host -MaskInput \"Wort ($x)\"", ["Wort (", "):"], ["Wort (<>):"]),
    ("$n = Read-Host ('Menge {0}' -f $x)", ["Menge {0}:"], ["Menge <>:"]),
    ("Read-Host; Write-Host 'Name'", ["Name"], ["Name"]), ("Read-Hostx 'Name'", ["Name"], ["Name"]),
])
def test_die_texte_eines_codes(code, texte, muster):
    assert pwshteile.zeichenketten(code, gezeigt=True) == texte
    assert pwshteile.muster(code) == muster
    if "read-host" not in code.lower():
        assert pwshteile.zeichenketten(code) == texte


def test_im_code_selbst_steht_die_frage_ohne_doppelpunkt():
    assert pwshteile.zeichenketten("$n = Read-Host 'Name'") == ["Name"], "nur der Mensch liest ihn"


def test_die_maske_ist_gleich_lang_und_zeigt_nur_code():
    code = "$a = 'Get-Nichts' # Get-Nein\n$b = \"x $(Get-Ja 'y') z\"\n<# Get-Nie\n#>\n"
    maske = pwshteile.maske(code)
    assert len(maske) == len(code) and maske.count("\n") == code.count("\n")
    assert "Get-Ja" in maske and not any(w in maske for w in ("Get-Nichts", "Get-Nein", "Get-Nie", "x ", " z"))
    assert pwshteile.maske_code("function F {") is None and pwshteile.maske_code(code) == maske


def test_die_dateien_die_eine_datei_laedt():
    assert pwshteile.geladen(PROGRAMM) == ["logik/aufgaben.ps1", "oberflaeche/menue.ps1"]
    anders = (". (Join-Path $PSScriptRoot 'logik\\x.ps1')\n. (Join-Path -Path $PSScriptRoot -ChildPath 'y.ps1')\n"
              ". \"$PSScriptRoot\\..\\daten\\z.ps1\" # dazu\n")
    assert pwshteile.geladen(anders) == ["logik/x.ps1", "y.ps1", "../daten/z.ps1"]
    assert pwshteile.geladen("# . \"$PSScriptRoot/x.ps1\"\n$t = '. \"$PSScriptRoot/y.ps1\"'\n") == []


# --- (5) Syntaxfehler, und was fehlt ----------------------------------------------------------------------------------

@PWSH
@pytest.mark.parametrize("code, satz", [
    ("function F {\n    if ($x { 1 }\n}\n", "Zeile 2: "), ("$a = 'x\n", "Zeile 1: "), ("$a = 1 +\n", "Zeile 1: "),
    (DATEI, None), (PROGRAMM, None)])
def test_der_syntaxfehler_in_einem_satz(code, satz):
    fehler = pwshteile.syntaxfehler(code)
    assert fehler is None if satz is None else fehler.startswith(satz) and "(in: " in fehler and "\n" not in fehler


def test_ohne_pwsh_sagt_es_der_satz(monkeypatch, tmp_path):
    monkeypatch.setattr(pwshteile.shutil, "which", lambda *_a, **_k: None)
    pwshteile._pruefer.cache_clear()
    assert pwshteile.syntaxfehler("$eindeutig = 387110\n") == "PowerShell 7 fehlt: pwsh ist nicht im PATH"
    assert "fehlt PowerShell 7 (pwsh), tests/pwshbruecke.py, tests/pwshbruecke.ps1;" in pwshteile.vorbereitung(tmp_path)


def test_was_dem_projekt_fehlt(monkeypatch, tmp_path):
    monkeypatch.setattr(pwshteile.shutil, "which", lambda *_a, **_k: "pwsh")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/pwshbruecke.py").write_text("", encoding="utf-8")
    satz = pwshteile.vorbereitung(tmp_path)
    assert satz == ("im Projekt in PowerShell fehlt tests/pwshbruecke.ps1; install -Lokal oder -Update legt die Brücke "
                    "an (Kit-BL-387)")
    (tmp_path / "tests/pwshbruecke.ps1").write_text("", encoding="utf-8")
    assert pwshteile.vorbereitung(tmp_path) == ""
    assert all((WERKBANK / "pwsh" / n).is_file() for n in pwshteile.BRUECKE), "im Kit liegt sie"


@PWSH
def test_was_powershell_mitbringt():
    assert {"get-content", "convertto-json", "foreach-object", "write-host"} <= pwshteile.eingebaute()


# --- (6) Gegen PowerShell selbst --------------------------------------------------------------------------------------

BAUM = r"""
using namespace System.Management.Automation.Language
param([string]$Liste)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
function Get-Kette($Token) {
    foreach ($t in $Token) {
        $k = "$($t.Kind)"
        if ($k -like '*StringLiteral') { , @($t.Extent.StartOffset, $t.Value) }
        if ($t -is [StringExpandableToken] -and $t.NestedTokens) { Get-Kette $t.NestedTokens }
    }
}
$alle = foreach ($datei in [System.IO.File]::ReadAllLines($Liste)) {
    $text = [System.IO.File]::ReadAllText($datei).Replace("`r`n", "`n")
    $fehler = $null; $token = $null
    $baum = [Parser]::ParseInput($text, [ref]$token, [ref]$fehler)
    $teile = [System.Collections.Generic.List[object]]::new()
    foreach ($s in $baum.EndBlock.Statements) {
        $von = $s.Extent.StartLineNumber
        if ($s -is [FunctionDefinitionAst]) {
            $teile.Add(@('funktion', $s.Name, $von, $s.Extent.EndLineNumber))
        }
        elseif ($s -is [TypeDefinitionAst]) {
            foreach ($a in $s.Attributes) { $von = [Math]::Min($von, $a.Extent.StartLineNumber) }
            $teile.Add(@('klasse', $s.Name, $von, $s.Extent.EndLineNumber))
        }
    }
    @{ datei = $datei; text = $text; fehler = $fehler.Count; teile = $teile.ToArray()
       ketten = @(Get-Kette $token | Sort-Object { $_[0] } | ForEach-Object { $_[1] }) }
}
ConvertTo-Json -Compress -Depth 6 -InputObject @($alle)
"""


@PWSH
def test_der_lexer_schneidet_wie_powershell(tmp_path):
    """Jede Datei, die PowerShell mitbringt, dazu die des Kits und die Lösungen der Probe: dieselben Funktionen und
    Klassen in denselben Zeilen und dieselben einfachen Zeichenketten wie im Syntaxbaum von PowerShell."""
    ort = Path(pwshteile.shutil.which("pwsh")).resolve().parent
    heim = subprocess.run([pwshteile.pwsh(), "-NoProfile", "-Command", "$PSHOME"], capture_output=True,
                          encoding="utf-8", errors="replace", timeout=120).stdout.strip()
    dateien = [p for wurzel in {ort, Path(heim)} for p in _skripte(wurzel / "Modules")]
    dateien += LOESUNGEN + sorted((WERKBANK / "pwsh").glob("*.ps1"))
    (tmp_path / "liste.txt").write_text("\n".join(map(str, dateien)), encoding="utf-8")
    (tmp_path / "baum.ps1").write_text(BAUM, encoding="utf-8")
    code, aus, fehler = pwshteile.prozess([pwshteile.pwsh(), "-NoProfile", "-File", str(tmp_path / "baum.ps1"),
                                           "-Liste", str(tmp_path / "liste.txt")], frist=300)
    assert code == 0, fehler
    verglichen = 0
    for e in json.loads(aus):
        if e["fehler"]:
            continue
        text, name = e["text"], Path(e["datei"]).name
        soll = [(a, n.split(":")[-1].lower(), v, b) for a, n, v, b in e["teile"]]
        ist, zeile = [], 1
        for t in pwshteile.teile(text):
            if t.art in ("funktion", "klasse"):
                maske = pwshteile.maske("\n".join(t.zeilen)).split("\n")
                oben = next(i for i, z in enumerate(maske) if z.strip())  # ohne die Kommentare darüber
                ist.append((t.art, t.name.lower(), zeile + oben, zeile + len(t.zeilen) - 1))
            zeile += len(t.zeilen)
        assert ist == soll, name
        rest = iter("".join(s) for s in pwshteile._lex(text)[1])
        fehlend = [k for k in e["ketten"] if k not in rest]  # jede in ihrer Folge
        assert not fehlend, (name, fehlend[:3])
        verglichen += 1
    assert verglichen >= len(LOESUNGEN) + 2, "der Vergleich lief wirklich"


def _skripte(ordner):
    gefunden = []
    for wurzel, _ordner, namen in os.walk(ordner, onerror=lambda _e: None):
        gefunden += [Path(wurzel) / n for n in namen if n.lower().endswith((".ps1", ".psm1"))]
    return sorted(gefunden)
