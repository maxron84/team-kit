# Texte: Slug und Kürzen
Ziel: src/text.ps1
Befehl: pwsh -NoProfile -File tests/text_test.ps1

## Auftrag

Lege `src/text.ps1` an, PowerShell 7 (pwsh) ohne Module aus der Galerie, mit `Set-StrictMode -Version Latest` und `$ErrorActionPreference = 'Stop'` oben. Geladen mit `. ./src/text.ps1` legt die Datei nur ihre Funktionen an und gibt nichts aus. Sie trägt zwei Funktionen:

- `ConvertTo-Slug -Text <string>` macht aus einem Titel einen Teil einer Adresse: erst `ä`, `ö`, `ü`, `Ä`, `Ö`, `Ü` zu `ae`, `oe`, `ue` und `ß` zu `ss`, dann alles klein; jede Folge von Zeichen außer `a` bis `z` und `0` bis `9` wird ein einziges `-`; vorn und hinten steht kein `-`. Bleibt nichts, ist es `''`. Auch `-Text ''` ergibt `''`.
- `Limit-Text -Text <string> -Laenge <int>` lässt einen Text mit höchstens `Laenge` Zeichen, wie er ist; einen längeren schneidet sie auf `Laenge - 1` Zeichen und hängt `…` an (ein Zeichen). Auch hier darf der Text leer sein. Ist `Laenge` kleiner als 1, wirft sie eine `[System.ArgumentException]`.

## Prüfung tests/text_test.ps1

```powershell
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$script:Fehler = 0

function Pruefe([bool]$Ok, [string]$Was) {
    if (-not $Ok) {
        [Console]::Error.WriteLine("FEHLER: $Was")
        $script:Fehler++
    }
}

function Wirft([scriptblock]$Block, [type]$Klasse, [string]$Was, [string]$Meldung = '') {
    try {
        $null = & $Block
    } catch {
        $e = $_.Exception
        while ($e -is [System.Management.Automation.MethodInvocationException] -and $e.InnerException) {
            $e = $e.InnerException
        }
        Pruefe ($e -is $Klasse) "${Was}: $($e.GetType().FullName) statt $($Klasse.FullName) ($($e.Message))"
        Pruefe ($e.Message.Contains($Meldung)) "${Was}: die Meldung ist '$($e.Message)', erwartet '$Meldung'"
        return
    }
    Pruefe $false "${Was}: keine Ausnahme, erwartet $($Klasse.FullName)"
}

. (Join-Path $PSScriptRoot '../src/text.ps1')

$slug = [ordered]@{ 'Grüße aus Köln!' = 'gruesse-aus-koeln'; '  Über  Maß & Ziel  ' = 'ueber-mass-ziel'
    'Version 2.0' = 'version-2-0'; 'ÄRGER' = 'aerger'; '---' = ''; '' = '' }
foreach ($text in $slug.Keys) {
    $ist = ConvertTo-Slug -Text $text
    Pruefe ($ist -is [string] -and $ist -ceq $slug[$text]) "ConvertTo-Slug '$text' ergibt '$ist', erwartet '$($slug[$text])'"
}
$kurz = @(@('Hallo Welt', 20, 'Hallo Welt'), @('abc', 3, 'abc'), @('Hallo Welt', 6, 'Hallo…'), @('Größenwahn', 4, 'Grö…'),
    @('Äpfel', 1, '…'), @('', 5, ''))
foreach ($fall in $kurz) {
    $ist = Limit-Text -Text $fall[0] -Laenge $fall[1]
    Pruefe ($ist -is [string] -and $ist -ceq $fall[2]) "Limit-Text '$($fall[0])' auf $($fall[1]) ergibt '$ist', erwartet '$($fall[2])'"
}
Wirft { Limit-Text -Text 'x' -Laenge 0 } ([System.ArgumentException]) 'Limit-Text mit Länge 0'

exit ($script:Fehler -eq 0 ? 0 : 1)
```
