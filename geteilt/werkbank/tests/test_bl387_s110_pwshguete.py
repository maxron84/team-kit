"""Skizze H, Welle S110 (Kit-BL-387): die Mindestqualität für PowerShell (pwshguete), wie phpguete für PHP.

DER ANLASS
    Der Owner am 2026-12-28: PowerShell kommt als Nächstes. Für jede Sprache hält der Bau eine Untergrenze (Welle S9c,
    Kit-BL-397). In der Probe (Welle S109) schrieb das lokale Modell in PowerShell Typen und Schalter, die es nicht
    gibt, und machte aus "3,5" ohne Fehler die Zahl 35. Beides fällt erst dem Menschen auf, wenn kein Test genau dort
    hinsieht: PowerShell prüft einen Befehl erst, wenn die Zeile läuft.

WAS HIER GEPRUEFT WIRD
    (1) Jede Regel (PWSH01 bis PWSH26) mit Code, der sie auslöst, und mit ähnlichem, der richtig ist.
    (2) Die Meldung nennt den Ort und den Ausweg.
    (3) Die Lösungen der Probe und die eigenen Dateien des Kits haben keinen Befund.
    (4) Als Werkzeug: Zeilen wie ein anderer Prüfer, die Nachbarn aus dem Projekt, und guete.neue meldet nur, was neu
        ist.
    (5) Ohne pwsh und ohne Datei steht der Grund auf stderr.
Alle Beispiele laufen in einem Aufruf von PowerShell: Der Start kostet mehr als hundert Prüfungen.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

import guete
import pwshguete
import pwshteile
import wege

PWSH = pytest.mark.skipif(pwshteile.shutil.which("pwsh") is None, reason="pwsh fehlt")
WERKBANK = Path(pwshguete.__file__).resolve().parent
LOESUNGEN = sorted((WERKBANK / "proben" / "pwsh" / "loesungen").glob("*.ps1"))
KOPF = "Set-StrictMode -Version Latest\n$ErrorActionPreference = 'Stop'\n"

MENUE = """function Add-Eins([int]$Zahl) {{
    if ($Zahl -gt 2) {{ throw [System.InvalidOperationException]::new('Mehr geht nicht.') }}
    return $Zahl + 1
}}
function Start-Menue {{
    $zahl = 0
    while ($true) {{
        {}switch (Read-Host 'Wahl') {{ '1' {{ $zahl = Add-Eins -Zahl $zahl }} '0' {{ return $zahl }} }}{}
    }}
}}
"""

# Je Regel falscher Code: (Regel, Ordner unter src/, Code); und richtiger, der ihm ähnlich sieht: (Ordner, Code)
ROT = [
    ("PWSH01", "", 'if ($x -is [System.Management.Automation.Internal.PSCustomObject]) { 1 }'),
    ("PWSH01", "", 'function F { param([Kunto]$K) return $K }'),
    ("PWSH01", "", '$l = [System.Collections.Generic.List[Kunto]]::new()'),
    ("PWSH01", "", 'function F { param([ValidateNichts()][string]$K) return $K }'),
    ("PWSH02", "", '[Console]::ErrorEncoding = [System.Text.Encoding]::UTF8'),
    ("PWSH02", "", "$x = [string]::IsEmpty('a')"),
    ("PWSH02", "", 'enum Farbe { Rot; Gruen }\n$x = [Farbe]::Blau'),
    ("PWSH03", "", "$x = Get-Inhalt 'a'"),
    ("PWSH03", "", 'function Get-Zahl { return 1 }\n$x = Get-Zahll'),
    ("PWSH04", "", '$d = Split-Path -LiteralPath $p -Parent'),
    ("PWSH04", "", '$t = Get-Content -LiteralPath $p -Encodingg utf8'),
    ("PWSH04", "", 'function Get-Summe { param($A, $B) return $A + $B }\n$x = Get-Summe -A 1 -C 2'),
    ("PWSH04", "", 'function Get-Summe { param($A, $B) return $A + $B }\n$x = Get-Summe 1 2 3'),
    ("PWSH04", "", 'function Get-Summe { param($A, $B) return $A + $B }\n$x = Get-Summe(1, 2)'),
    ("PWSH05", "", '1..3 | % { $_ }'),
    ("PWSH05", "", '$x = 3, 1 | sort'),
    ("PWSH06", "", 'function sort { param($L) return $L }'),
    ("PWSH06", "", 'function F { param($Input) return $Input }'),
    ("PWSH06", "", 'function F { $matches = 3; return $matches }'),
    ("PWSH06", "", 'foreach ($host in 1..3) { $host }'),
    ("PWSH06", "", 'class Konto { [string[]]$verlauf; [string[]] Verlauf() { return $this.verlauf } }'),
    ("PWSH07", "", 'if ($x -eq $null) { 1 }'),
    ("PWSH07", "", 'if ($x -ne $null) { 1 }'),
    ("PWSH07", "", 'if ($x = 5) { 1 }'),
    ("PWSH07", "", 'if ($x > 5) { 1 }'),
    ("PWSH08", "", "try { Get-Item 'x' } catch { }"),
    ("PWSH08", "", "try { Get-Item 'x' } catch { # egal\n}"),
    ("PWSH09", "", 'Invoke-Expression $x'),
    ("PWSH09", "", '$b = [scriptblock]::Create($x)'),
    ("PWSH10", "", 'function F { exit 1 }'),
    ("PWSH11", "logik", "function F { Write-Host 'x' }"),
    ("PWSH11", "daten", "function F { [Console]::Error.WriteLine('x') }"),
    ("PWSH11", "logik", "function F { return Read-Host 'x' }"),
    ("PWSH12", "", '$ok = [double]::TryParse($t, [ref]$z)'),
    ("PWSH12", "", '$ok = [double]::TryParse($t, [cultureinfo]::InvariantCulture, [ref]$z)'),
    ("PWSH12", "", 'function F { param([string]$Text) return [double]$Text }'),
    ("PWSH12", "", 'function F([string]$Text) { return [int]$Text }'),
    ("PWSH12", "oberflaeche", "function Start-Menue {\n    [int]$menge = Read-Host 'Menge'\n    return $menge\n}\n"),
    ("PWSH12", "oberflaeche", "function Start-Menue {\n    return [int](Read-Host 'Menge')\n}\n"),
    ("PWSH12", "oberflaeche", "function Start-Menue {\n    $t = Read-Host 'Menge'\n    return [decimal]$t\n}\n"),
    ("PWSH12", "oberflaeche",
     'function Add-Sache([string]$Name, [int]$Menge = 1) { return "$Name $Menge" }\nfunction Start-Menue {\n'
     "    $wieviel = (Read-Host 'Menge').Trim()\n    return Add-Sache -Name 'x' -Menge $wieviel\n}\n"),
    ("PWSH12", "oberflaeche",
     'function Add-Sache([string]$Name, [int]$Menge = 1) { return "$Name $Menge" }\n'
     "function Start-Menue([string]$Menge) {\n    return Add-Sache 'x' $Menge\n}\n"),
    ("PWSH12", "oberflaeche",
     'function Set-Preis([decimal]$Preis) { return $Preis }\nfunction Start-Menue {\n'
     "    return Set-Preis (Read-Host 'Preis')\n}\n"),
    ("PWSH13", "", 'function F { $l = [System.Collections.ArrayList]::new(); $l.Add(1); return $l }'),
    ("PWSH13", "", "function F { $s = [System.Collections.Generic.HashSet[string]]::new()\n$s.Add('a')\nreturn 3 }"),
    ("PWSH13", "", "function F { $s = [System.Text.StringBuilder]::new()\n$s.Append('a')\nreturn $s.ToString() }"),
    ("PWSH13", "", 'function F { param($P) New-Item -ItemType Directory -Path $P\nreturn 3 }'),
    ("PWSH13", "",
     'function F { param($P) $s = [System.Collections.Generic.HashSet[string]]::new()\n'
     'if ($P) { foreach ($x in $P) { $s.Add($x) } }\nreturn 3 }'),
    ("PWSH13", "",
     'function F { $r = [runspacefactory]::CreateRunspace(); $r.Open(); '
     "$r.SessionStateProxy.Path.SetLocation('x'); return 3 }"),
    ("PWSH14", "", '$n = 1; $t = "Wirklich $n?"'),
    ("PWSH15", "", '. ./logik/x.ps1'),
    ("PWSH15", "", '. .\\x.ps1'),
    ("PWSH17", "",
     'function F { param($P) try { $t = Get-Content -LiteralPath $P -Raw } catch { return @() }; return $t }'),
    ("PWSH17", "",
     'function F { param($P) try { return ConvertFrom-Json $P } catch [System.ArgumentException] { $x = @{}; '
     'return $x } }'),
    ("PWSH17", "",
     'function Read-Alles { param($P) return [System.IO.File]::ReadAllText($P) }\n'
     "function F { $e = @(); try { $e = Read-Alles 'x' } catch { $e = @() }; return $e }"),
    ("PWSH17", "", '$t = Get-Content -LiteralPath $p -Raw -ErrorAction SilentlyContinue'),
    ("PWSH17", "", '$t = Get-Content -LiteralPath $p -Raw -ea:Ignore'),
    ("PWSH17", "", "$ErrorActionPreference = 'SilentlyContinue'"),
    ("PWSH18", "", '$x | ConvertTo-Json -Depth 5'),
    ("PWSH18", "", '$j = ConvertTo-Json -InputObject $x'),
    ("PWSH19", "", 'foreach ($i in 0..($liste.Count - 1)) { $liste[$i] }'),
    ("PWSH19", "", 'function F { param([int[]]$L) return $L[0..($L.Length - 2)] }'),
    ("PWSH20", "", 'function F { param($L) $t = $L | Where-Object { $_ -gt 3 }; return $t.Count }'),
    ("PWSH20", "", 'function F { param($L) $t = Get-ChildItem $L; return $t[0] }'),
    ("PWSH20", "", 'function F { param($L) return ($L | Where-Object { $_ -gt 3 }).Count }'),
    ("PWSH21", "", '$n = \'Milch\'\nWrite-Output "\u201eMilch\u201c ist da"'),
    ("PWSH21", "", '$n = \'Milch\'\nWrite-Output "\u201e$n\u201c ist da"'),
    ("PWSH22", "logik", "function Split-Name([string]$Text) { return $Text -split '.' }\n"),
    ("PWSH22", "logik", "function Split-Name([string]$Text) { return $Text -replace '|', ' ' }\n"),
    ("PWSH22", "logik", 'function Test-Wort([string]$Text, [string]$Wort) { return $Text -match $Wort }\n'),
    ("PWSH22", "logik",
     'function Find-Eintrag([object[]]$Liste, [string]$Suche) { return @($Liste | Where-Object { $_.Name '
     '-match "^$Suche" }) }\n'),
    ("PWSH22", "logik", 'function Split-Text([string]$Text, [string]$Trenner) { return $Text -split $Trenner }\n'),
    ("PWSH24", "", 'function F { param([datetime]$Heute = (Get-Date)) return $Heute }'),
    ("PWSH24", "", 'function F { param([datetime]$Stichtag = [datetime]::Now) return $Stichtag }'),
    ("PWSH24", "", '$heute = Get-Date'),
    ("PWSH24", "", '[datetime]$datum = (Get-Date)'),
    ("PWSH24", "", 'function F { param([datetime]$Heute) return $Heute }\nF -Heute (Get-Date)'),
    ("PWSH25", "oberflaeche", "function F { return Read-Host 'Name:' }"),
    ("PWSH25", "oberflaeche", 'function F($Was) { return (Read-Host "Menge von $Was: ").Trim() }'.replace("$Was:", "${Was}:")),
    ("PWSH25", "", "$x = Read-Host -Prompt 'Name :'"),
    ("PWSH26", "oberflaeche", MENUE.format("", "")),
]

GRUEN = [
    ("oberflaeche", MENUE.format("try { ", " } catch [System.InvalidOperationException] { Write-Host $_.Exception.Message }")),
    ("", '$h = [ordered]@{ a = 1 }'),
    ("", "using namespace System.IO\n$x = [File]::Exists('a')"),
    ("",
     "function F { param([Parameter(Mandatory)][ValidateSet('a', 'b')][string]$K, [switch]$S) return $K }\n"
     'F -K a -S'),
    ("", 'enum Farbe { Rot; Gruen }\n$x = [Farbe]::Rot'),
    ("", 'class A { [int]$X; static [A] Neu() { return [A]::new() } }\n$x = [A]::Neu()'),
    ("", '$t = Get-Content -LiteralPath $p -Raw -Encoding utf8'),
    ("", 'ConvertTo-Json -InputObject $x -Depth 5 | Set-Content -LiteralPath $p -Encoding utf8NoBOM'),
    ("", "$d = Split-Path -Parent $p\n$j = Join-Path $d 'a' 'b'"),
    ("",
     'function Get-Summe { param($A, $B) return $A + $B }\n$x = Get-Summe -A 1 -B 2\n$y = Get-Summe 1 2\n'
     '$z = Get-Summe -B 2 1'),
    ("", 'function Get-Summe { param($A, $B) return $A + $B }\n$h = @{ A = 1; B = 2 }\n$x = Get-Summe @h'),
    ("",
     'function G { [CmdletBinding()] param($A) return $A }\n$x = G -A 1 -ErrorAction Ignore -Verbose\n'
     '$y = G 1 -WarningAction Ignore'),
    ("",
     'function F { $s = [System.Collections.Generic.HashSet[string]]::new()\n'
     "if ($s.Contains('a')) { return 1 }\nforeach ($x in $s.GetEnumerator()) { return 2 }\nreturn 3 }"),
    ("", 'function F { return $args.Count }\n$x = F 1 2 3'),
    ("", 'function Get-Eins { param($A) return $A }\n$x = Get-Eins (1, 2)\n$y = Get-Eins (1 + 2)'),
    ("", 'git status\npython -m pytest\napt-get update'),
    ("", 'if ($null -eq $x) { 1 }'),
    ("", "if ($x = Get-Item 'a') { 1 }"),
    ("", "try { Get-Item 'x' } catch { throw }"),
    ("oberflaeche", "function Zeige-Menue { Write-Host 'x'; $w = Read-Host 'Wahl'; [Console]::Error.WriteLine($w) }"),
    ("logik", 'function Get-X { param($A) return $A }'),
    ("",
     "$art = [System.Globalization.NumberStyles]'AllowLeadingSign, AllowDecimalPoint'\n"
     '$ok = [double]::TryParse($t, $art, [cultureinfo]::InvariantCulture, [ref]$z)'),
    ("", '$ok = [int]::TryParse($t, [ref]$z)'),
    ("", 'function F { param([double]$Zahl) return [int]$Zahl }'),
    ("", "function F { param([string]$Text) if ($Text -notmatch '^\\d+$') { throw 'x' }; return [int]$Text }"),
    ("", "function F { $l = [System.Collections.Generic.List[string]]::new(); $l.Add('a'); return $l }"),
    ("", 'function F { $l = [System.Collections.ArrayList]::new(); $null = $l.Add(1); return $l }'),
    ("", 'function F { param($P) $null = New-Item -ItemType Directory -Path $P\nreturn 3 }'),
    ("", 'function F { param($P) New-Item -ItemType Directory -Path $P | Out-Null }'),
    ("",
     'function F { $q = [System.Collections.Generic.Queue[int]]::new(); $q.Enqueue(1); $x = if ($true) { '
     '$q.Peek() } else { 2 }; return "$($q.Peek())$x" }'),
    ("", "function F { return New-Item 'x' }\nfunction G { New-Item 'x' }"),
    ("", 'class A { [int[]]$L; [int] F() { $s = [System.Collections.ArrayList]::new(); $s.Add(1); return 1 } }'),
    ("", '$t = "Wirklich ${n}?"\n$u = "$n!"\n$v = $x ? 1 : 2'),
    ("", '. "$PSScriptRoot/logik/x.ps1"\n. (Join-Path $PSScriptRoot \'y.ps1\')'),
    ("", '$global:LASTEXITCODE = 0'),
    ("", "if ($MyInvocation.InvocationName -ne '.') { exit 3 }"),
    ("",
     '1..3 | ForEach-Object { $_ } | Where-Object { $_ -gt 1 } | Sort-Object -Descending -Unique | '
     'Select-Object -First 1 -Skip 1'),
    ("",
     '$x = @(1, 2) | Measure-Object -Sum -Average\nWrite-Output -NoEnumerate $x\n'
     "Start-Process pwsh -ArgumentList '-File' -Wait -PassThru"),
    ("", '[System.Windows.Forms.Form]$f = $null; Add-Type -AssemblyName System.Windows.Forms'),
    ("",
     "$n = 'Milch'\n"
     'Write-Output "`\u201e$n`\u201c ist da" \'\u201eMilch\u201c ist da\' (\'\u201e{0}\u201c\' -f $n)'),
    ("", '$t = @"\n\u201eMilch\u201c\n"@'),
    ("",
     'function F { param($P) try { return Get-Content -LiteralPath $P -Raw } catch '
     "[System.Management.Automation.ItemNotFoundException] { return '' } }"),
    ("",
     'function F { param($P) try { return Get-Content -LiteralPath $P -Raw } catch { throw "$P ist nicht '
     'lesbar: $($_.Exception.Message)" } }'),
    ("oberflaeche",
     "function F { param($P) try { $t = Get-Content -LiteralPath $P -Raw } catch { Write-Host 'Nicht lesbar'; "
     'return }; Write-Host $t }'),
    ("",
     'function F { param($P) $kaputt = $false; try { $t = Get-Content -LiteralPath $P -Raw } catch { $kaputt = '
     "$true; $t = '' }; return @{ kaputt = $kaputt; text = $t } }"),
    ("",
     "function F { param([string]$T) try { return [datetime]::ParseExact($T, 'dd.MM.yyyy', $null) } catch { "
     'return $null } }'),
    ("", '$g = Get-Command git -ErrorAction SilentlyContinue'),
    ("", "$ErrorActionPreference = 'Stop'"),
    ("",
     '@{ a = 1 } | ConvertTo-Json -Depth 5\n[pscustomobject]@{ a = 1 } | ConvertTo-Json -Depth 5\n'
     ', $x | ConvertTo-Json -Depth 5'),
    ("", 'for ($i = 0; $i -lt $liste.Count; $i++) { $liste[$i] }'),
    ("", 'function F { param([int[]]$L) if ($L.Count -lt 2) { return @() }; return $L[0..($L.Count - 2)] }'),
    ("", 'while ($l.Count -gt 1) { $l = $l[0..($l.Count - 2)] }'),
    ("", 'function F { param($L) $t = @($L | Where-Object { $_ -gt 3 }); return $t.Count }'),
    ("", 'function F { param($L) $t = $L | Where-Object { $_ -gt 3 } | Select-Object -First 1; return $t }'),
    ("", 'function F { param($P) $t = Get-Content -LiteralPath $P -Raw; return $t.Length }'),
    ("", 'function F { param([string]$T) $t = $T.Trim(); return $t.ToUpper() }'),
    ("", 'function F { param([string]$T) $T.Trim() }'),
    ("", "function F { $a = $b.Path; $b = $a.Path; $a.Path.SetLocation('x'); return 3 }"),
    ("", 'function F { param($P) New-Item -ItemType Directory -Path $P > $null\nreturn 3 }'),
    ("",
     'function Test-Datei { param($P) try { $null = Get-Content -LiteralPath $P -Raw; return $true } catch { '
     'return $false } }'),
    ("oberflaeche",
     "function Start-Menue {\n    $t = Read-Host 'Menge'\n    $zahl = 0\n"
     "    if (-not [int]::TryParse($t, [ref]$zahl)) { Write-Host 'keine Zahl' }\n    return $zahl\n}\n"),
    ("oberflaeche",
     'function Add-Sache([string]$Name, [int]$Menge = 1) { return "$Name $Menge" }\nfunction Start-Menue {\n'
     "    $wieviel = Read-Host 'Menge'\n    if ($wieviel -notmatch '^\\d+$') { return }\n"
     '    return Add-Sache -Name $wieviel -Menge $wieviel\n}\n'),
    ("oberflaeche",
     'function Add-Sache([string]$Name, [int]$Menge = 1) { return "$Name $Menge" }\n'
     "function Start-Menue([int]$Menge) {\n    $name = Read-Host 'Name'\n    return Add-Sache $name $Menge\n}\n"),
    ("logik", "function Split-Name([string]$Text) { return $Text -split '\\.' }\n"),
    ("logik", "function Split-Name([string]$Text) { return $Text -split ' ' -replace ',', '.' }\n"),
    ("logik",
     'function Test-Wort([string]$Text, [string]$Wort) { return $Text -match [regex]::Escape($Wort) -or '
     '$Text.Contains($Wort) }\n'),
    ("logik", 'function Test-Muster([string]$Text, [string]$Muster) { return $Text -match $Muster }\n'),
    ("logik", "function Test-Datum([string]$Text) { return $Text -match '^\\d\\d\\.\\d\\d\\.\\d{4}$' }\n"),
    ("", 'function F { param([datetime]$Heute = (Get-Date).Date) return $Heute }\n$heute = (Get-Date).Date\nF -Heute $heute'),
    ("", "$jetzt = Get-Date\n$datum = Get-Date -Format 'yyyy-MM-dd'\n$tag = [datetime]::Today\n$auftrag = Get-Date"),
    ("oberflaeche",
     "function F { $n = Read-Host 'Name'; $m = Read-Host \"Menge ($n)\"; Write-Host 'Summe:'; return Read-Host }"),
]


@pytest.fixture(scope="module")
def berichte():
    """Was der Prüfer zu jedem Beispiel sagt, aus einem Aufruf: Code → Bericht."""
    faelle = {(o, c) for _, o, c in ROT} | set(GRUEN)
    folge = sorted(faelle)
    auftrag = [{"art": "pruefe", "text": c, "ordner": o} for o, c in folge]
    return dict(zip(folge, pwshteile._pruefer(json.dumps(auftrag, ensure_ascii=False))))


# --- (1) Die Regeln ---------------------------------------------------------------------------------------------------

@PWSH
@pytest.mark.parametrize("regel, ordner, code", ROT, ids=[f"{r}-{i}" for i, (r, _, _) in enumerate(ROT)])
def test_falscher_code_hat_genau_diesen_befund(berichte, regel, ordner, code):
    bericht = berichte[ordner, code]
    assert (bericht["syntax"], [b["regel"] for b in bericht["befunde"]]) == ([], [regel])


@PWSH
@pytest.mark.parametrize("ordner, code", GRUEN, ids=range(len(GRUEN)))
def test_richtiger_code_hat_keinen_befund(berichte, ordner, code):
    bericht = berichte[ordner, code]
    assert (bericht["syntax"], [(b["regel"], b["meldung"]) for b in bericht["befunde"]]) == ([], [])


def test_jede_regel_hat_ein_beispiel():
    genannt = {w for w in pwshguete.__doc__.split() if w.startswith("PWSH") and w[4:].isdigit()}
    assert genannt == {r for r, _, _ in ROT} | {"PWSH16", "PWSH23"} and len(genannt) == 26
    quelle = (WERKBANK / "pwsh" / "pwshpruefer.ps1").read_text(encoding="utf-8")
    # PWSH23 prüft pwshguete.py: Es hängt am Ort der Datei
    assert all(f"'{r}'" in quelle for r in genannt - {"PWSH23"}), "was der Kopf nennt, prüft das Skript auch"


@PWSH
def test_der_kopf_einer_datei():
    """Ohne Set-StrictMode liest PowerShell eine verschriebene Variable als leer; jede Datei unter src/ trägt beides."""
    def regeln(code):
        return [(z, r) for z, _, r, _ in pwshguete.befunde(code, "src/logik/a.ps1")]
    assert regeln(f"{KOPF}\nfunction Get-Eins {{ return 1 }}\n") == []
    assert regeln("function Get-Eins { return 1 }\n") == [(1, "PWSH16")]
    assert regeln("Set-StrictMode -Version Latest\n\nfunction Get-Eins { return 1 }\n") == [(1, "PWSH16")]
    assert pwshguete.befunde("function Get-Eins {\n", "src/logik/a.ps1") == [], "das meldet die Syntaxprüfung davor"


# --- (2) Die Meldung --------------------------------------------------------------------------------------------------

@PWSH
@pytest.mark.parametrize("code, zeile, teile", [
    ("function Get-Preis([string]$Text) {\n    return [double]$Text\n}\n", 4,
     ("PWSH12", "macht aus \"3,5\" 35", "[double]::TryParse(")),
    ("function Get-Preis([string]$Text) {\n    return Get-Inhalt $Text\n}\n", 4,
     ("PWSH03", "den Befehl Get-Inhalt gibt es weder in PowerShell noch im Projekt")),
    ("function Get-Preis($Liste) {\n    $da = $Liste | Where-Object { $_ }\n    return $da.Count\n}\n", 4,
     ("PWSH20", "schreib $da = @(…)")),
    ("function Get-Preis([string]$Text) {\n    return $Text -split '.'\n}\n", 4,
     ("PWSH22", "-split '\\.'", ".Split('.')")),
    ("function Get-Preis($Liste) {\n    foreach ($i in 0..($Liste.Count - 1)) { $Liste[$i] }\n}\n", 4,
     ("PWSH19", "for ($i = 0;")),
])
def test_die_meldung_nennt_ort_und_ausweg(code, zeile, teile):
    befunde = pwshguete.befunde(KOPF + code, "src/logik/a.ps1")
    assert len(befunde) == 1 and befunde[0][0] == zeile, befunde
    assert all(t in f"{befunde[0][2]} {befunde[0][3]}" for t in teile), befunde


WAECHTER = "if ($MyInvocation.InvocationName -ne '.') {\n    Start-Menue\n}\n"


@PWSH
@pytest.mark.parametrize("pfad, code, rot", [
    ("src/menue.ps1", "function Start-Menue { Write-Host 'da' }\n", True),
    ("src/menue.ps1", "param([string]$Name = 'a')\n" + KOPF + "\nfunction Start-Menue { Write-Host $Name }\n", True),
    ("src/menue.ps1", "function Start-Menue { Write-Host 'da' }\n\n" + WAECHTER, False),
    ("src/menue.ps1", "Write-Host 'da'\n", False),
    ("src/oberflaeche/menue.ps1", "function Start-Menue { Write-Host 'da' }\n", False),
    ("src/menue.ps1", "function Start-Menue {\n", False)])
def test_ein_programm_das_beim_start_nichts_tut(pfad, code, rot):
    """Seine Funktionen sind geprüft und grün, und der Mensch startet es und sieht nichts (Kit-BL-541 für Python)."""
    text = code if "param(" in code else KOPF + "\n" + code
    befunde = pwshguete.befunde(text, pfad)
    assert [b[2] for b in befunde] == ["PWSH23"] * rot, befunde
    assert not rot or befunde[0][0] == text.count("\n") and pwshteile.WAECHTER in befunde[0][3]


# --- (3) Richtige Dateien ---------------------------------------------------------------------------------------------

@PWSH
def test_die_loesungen_der_probe_und_die_dateien_des_kits_haben_keinen_befund():
    dateien = LOESUNGEN + sorted((WERKBANK / "pwsh").glob("*.ps1"))
    # Aufgabe 11 und 12 laden im Test, was die Lösung ruft
    fremd = {"11-loesungsweg.ps1": ("New-Wert", "ConvertTo-Text"),
             "12-aufgaben.ps1": ("New-Buchstabe", "New-Und", "New-Oder", "New-Nicht")}
    auftrag = [{"art": "pruefe", "text": p.read_text(encoding="utf-8"), "ordner": "", "kopf": True,
                "andere": [f"function {n} {{ $args }}\n" for n in fremd.get(p.name, ())]} for p in dateien]
    berichte = pwshteile._pruefer(json.dumps(auftrag, ensure_ascii=False))
    assert len(LOESUNGEN) == 11 and len(dateien) == 14
    for pfad, bericht in zip(dateien, berichte):
        assert (bericht["syntax"], bericht["befunde"]) == ([], []), pfad.name


# --- (4) Als Werkzeug -------------------------------------------------------------------------------------------------

LOGIK = KOPF + "\nfunction Get-Summe([int]$A, [int]$B) { return $A + $B }\n"
MENUE = KOPF + "\n. \"$PSScriptRoot/../logik/summe.ps1\"\n\nfunction Start-Menue { Write-Host (Get-Summe -A 1 -B 2) }\n"


def _projekt(wurzel, **dateien):
    for name, text in {"logik/summe": LOGIK, "oberflaeche/menue": MENUE, **dateien}.items():
        ziel = wurzel / "src" / f"{name}.ps1"
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(text, encoding="utf-8", newline="\n")
    return wurzel


def _werkzeug(wurzel, *worte):
    lauf = subprocess.run([sys.executable, "-B", str(WERKBANK / "pwshguete.py"), *worte], cwd=wurzel,
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    return lauf.returncode, lauf.stdout.splitlines(), lauf.stderr


@PWSH
def test_als_werkzeug_mit_den_nachbarn_aus_dem_projekt(tmp_path):
    wurzel = _projekt(tmp_path)
    assert _werkzeug(wurzel, "src/oberflaeche/menue.ps1", "src/logik/summe.ps1") == (0, [], "")
    _projekt(tmp_path, **{"oberflaeche/menue": MENUE.replace("-B 2", "-C 2"),
                          "logik/summe": LOGIK.replace("return", "Write-Host 'ä'; return")})
    code, zeilen, fehler = _werkzeug(wurzel, "src/oberflaeche/menue.ps1", "src/logik/summe.ps1")
    assert (code, fehler, len(zeilen)) == (1, "", 2)
    assert zeilen[0].startswith("src/oberflaeche/menue.ps1:6:") and ": PWSH04 " in zeilen[0] and "-C" in zeilen[0]
    assert zeilen[1].startswith("src/logik/summe.ps1:4:") and ": PWSH11 " in zeilen[1]
    assert [(b.zeile, b.code) for b in guete.befunde("\n".join(zeilen))] == [(6, "PWSH04"), (4, "PWSH11")]


@PWSH
def test_der_bau_meldet_nur_was_neu_ist(tmp_path):
    """Über guete.neue, wie bau und plan: Der Stand von vorher liegt allein in einem leeren Ordner; dass Get-Summe im
    Projekt steht, weiß der Prüfer trotzdem."""
    alt = MENUE.replace("Start-Menue {", "Start-Menue {\n    $x = $null -eq 1 | % { $_ }\n   ")
    neu = alt.replace("-B 2", "-B 2 -C 3")
    wurzel = _projekt(tmp_path, **{"oberflaeche/menue": neu})
    befunde, hinweis = guete.neue(wege.sprache("pwsh"), wurzel, "src/oberflaeche/menue.ps1", alt.encode())
    assert ([(b.zeile, b.code) for b in befunde], hinweis) == ([(8, "PWSH04")], "")
    befunde, _ = guete.neue(wege.sprache("pwsh"), wurzel, "src/oberflaeche/menue.ps1", None)
    assert sorted(b.code for b in befunde) == ["PWSH04", "PWSH05"]


# --- (5) Ohne pwsh und ohne Datei -------------------------------------------------------------------------------------

def test_ohne_pwsh_und_ohne_datei_steht_der_grund_auf_stderr(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert pwshguete.main([]) == 2 and capsys.readouterr().err == "Aufruf: pwshguete.py <datei.ps1> …\n"
    assert pwshguete.main(["src/weg.ps1"]) == 2 and capsys.readouterr().err.startswith("pwshguete: src")
    monkeypatch.setattr(pwshteile.shutil, "which", lambda *_a, **_k: None)
    pwshteile._pruefer.cache_clear()
    (tmp_path / "a.ps1").write_text("$eindeutig = 387111\n", encoding="utf-8")
    assert pwshguete.main(["a.ps1"]) == 2
    aus = capsys.readouterr()
    assert (aus.out, aus.err) == ("", "pwshguete: PowerShell 7 fehlt: pwsh ist nicht im PATH\n")


def test_der_ordner_einer_datei():
    dateien = ("src/logik/a.ps1", "src/daten/x/a.ps1", "src/a.ps1", "tests/logik/a.ps1")
    assert [pwshguete.ordner(p) for p in dateien] == ["logik", "daten", "", ""]
    assert [pwshguete.ist_programm(p) for p in dateien] == [False, False, True, False]
