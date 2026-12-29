# Fehler melden und fangen

## Regel

- Eine Funktion, die nicht tun kann, was ihr Name sagt, wirft:
  `throw [System.ArgumentException]::new("Kein Tag: $Text")`. Der Satz ist deutsch, für den Menschen, und nennt den
  falschen Wert.
- Die Art sagt, was los ist: `[System.ArgumentException]` für eine falsche Eingabe,
  `[System.InvalidOperationException]` für etwas, das jetzt nicht geht („Es gibt noch keine Fahrten.“),
  `[System.IO.InvalidDataException]` für eine Datei, die sich nicht lesen lässt.
- `throw 'Text'` hat keine Art, die jemand gezielt fangen kann: immer mit `[…Exception]::new(…)`.
- Geprüft wird am Anfang der Funktion, ehe sich etwas ändert.
- `catch [System.ArgumentException] { … }` fängt nur diese Art; zwei stehen mit Komma davor. Darin ist `$_` der Fehler
  und `$_.Exception.Message` sein Satz. Gefangen wird dort, wo jemand etwas damit anfängt: `src/oberflaeche/` zeigt
  den Satz und fragt noch einmal, das Programm meldet den Rest und endet mit `exit 1`. Ein `catch` ohne Art steht nur
  dort.
- Mit `$ErrorActionPreference = 'Stop'` wirft auch jeder Befehl: `Get-Content` bei einer fehlenden Datei
  `[System.Management.Automation.ItemNotFoundException]`, ohne Rechte `[System.UnauthorizedAccessException]`, bei
  einem fehlenden Ordner oder einer gesperrten Datei `[System.IO.IOException]`. Ihr Satz ist englisch: Fang die Art
  und wirf deinen eigenen, den alten dahinter.
- Ob es eine Datei gibt, fragst du mit `Test-Path -LiteralPath $Pfad`, nicht mit `try`.
- `finally { … }` läuft immer, mit und ohne Fehler: aufräumen, was der Code angelegt hat.
- Nichts wird verschluckt: kein leeres `catch`, kein `-ErrorAction SilentlyContinue`, kein `$null` statt eines
  Fehlers.

## Beispiel

`src/daten/ausfuhr.ps1`: erst prüfen, dann schreiben, den Fehler von Windows übersetzen
```powershell
# Die Fahrten für eine Tabellenkalkulation
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# Schreibt die Fahrten als CSV-Datei für Excel und liefert ihre Zahl. InvalidOperationException ohne Fahrten oder wenn
# es die Datei schon gibt, IOException, wenn sie sich nicht schreiben lässt.
function Export-Fahrten {
    param(
        [Parameter(Mandatory)][string]$Pfad,
        [Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Fahrten
    )
    if ($Fahrten.Count -eq 0) {
        throw [System.InvalidOperationException]::new('Es gibt noch keine Fahrten.')
    }
    if (Test-Path -LiteralPath $Pfad) {
        throw [System.InvalidOperationException]::new("Die Datei gibt es schon: $Pfad")
    }
    try {
        $Fahrten | Export-Csv -LiteralPath $Pfad -Delimiter ';' -Encoding utf8BOM
    }
    catch [System.UnauthorizedAccessException], [System.IO.IOException] {
        throw [System.IO.IOException]::new("$Pfad lässt sich nicht schreiben: $($_.Exception.Message)")
    }
    return $Fahrten.Count
}
```

## Nicht so

- `catch { }` und `catch { return $null }`: Der Fehler ist weg, und niemand erfährt, warum nichts geschah.
- `catch { throw "Es ging schief" }`: Die Art und der Grund sind weg.
- `Write-Error 'Kein Tag'`: Es wirft zwar, aber mit einer Art, die niemand gezielt fängt.
- `Write-Host 'Fehler'` in der Logik: Wer aufruft, merkt nichts davon und rechnet weiter.
- `if (-not $?) { … }` nach einem Befehl von PowerShell: Mit `'Stop'` kommt der Code dort nicht mehr hin.
- `exit 1` in einer Funktion: Es beendet das ganze Programm, auch den Test.
