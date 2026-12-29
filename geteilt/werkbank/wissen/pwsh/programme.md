# Andere Programme und Umgebung

## Regel

- Ein anderes Programm (`git`, `robocopy`, `winget`) startet der Code mit `&`, seine Argumente als Liste mit `@`
  davor: `& $Programm @angaben`. Jedes kommt an, wie es ist, auch mit Leerzeichen; Anführungszeichen setzt du nicht
  dazu.
- Ob es gut ging, sagt `$LASTEXITCODE`, gleich in der Zeile danach: 0 ist gut. Ein Programm, das scheitert, wirft
  nicht, auch nicht mit `'Stop'`. Ehe das erste gelaufen ist, gibt es `$LASTEXITCODE` nicht.
- Seine Ausgabe kommt als Zeilen: `$zeilen = @(& $Programm @angaben)`. Mit `2>&1` sind auch die Meldungen dabei;
  `"$_"` macht aus jeder einen Text.
- Umlaute aus einem Programm stimmen erst mit `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8`; das steht im
  Programm, im Wächter.
- Ob es das Programm gibt: `Get-Command -Name $Programm -ErrorAction Ignore`. Fehlt es, sagt ein deutscher Satz, was
  fehlt.
- Das Programm ist ein Parameter mit einer Vorgabe, `[string]$Git = 'git'`: Ein Test gibt eine Attrappe mit, ein
  kleines Skript `.ps1`, das seine Argumente aufschreibt. Kein Test ruft das echte Programm, wenn es etwas ändert.
- Was Rechte als Administrator braucht oder etwas löscht, führt der Code nicht selbst aus: Er zeigt dem Menschen den
  Befehl zum Kopieren.
- Eine Umgebungsvariable ist `$env:FAHRTENBUCH_PFAD`; fehlt sie, ist sie `$null`, ohne Fehler. Mit Vorgabe:
  `$env:FAHRTENBUCH_PFAD ?? 'fahrten.json'`.
- Der Ordner des Menschen ist `$HOME`, der für Vorläufiges `[System.IO.Path]::GetTempPath()`. Windows oder nicht sagt
  `$IsWindows`.
- `Set-Location` ändert den Ordner für alles, was danach kommt. Nimm volle Pfade oder die Angabe des Programms
  (`git -C $Ordner`).

## Beispiel

`src/daten/sicherung.ps1`: den Stand der Daten in git ablegen
```powershell
# Sichert die Daten mit git
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# Startet ein Programm und liefert seine Zeilen. InvalidOperationException, wenn es fehlt oder scheitert.
function Invoke-Programm {
    param([Parameter(Mandatory)][string]$Programm, [string[]]$Angaben = @())
    if (-not (Get-Command -Name $Programm -ErrorAction Ignore)) {
        throw [System.InvalidOperationException]::new("Das Programm $Programm fehlt auf diesem Rechner.")
    }
    $zeilen = @(& $Programm @Angaben 2>&1 | ForEach-Object { "$_" })
    if ($LASTEXITCODE -ne 0) {
        throw [System.InvalidOperationException]::new("$Programm endete mit ${LASTEXITCODE}: $($zeilen -join ' ')")
    }
    return $zeilen
}

# Legt die Datei als neuen Stand in git ab; liefert, ob es etwas zu sichern gab.
function Save-Stand {
    param([Parameter(Mandatory)][string]$Pfad, [Parameter(Mandatory)][string]$Satz, [string]$Git = 'git')
    $ordner = Split-Path -Path $Pfad -Parent
    $null = Invoke-Programm -Programm $Git -Angaben '-C', $ordner, 'add', '--', $Pfad
    $offen = @(Invoke-Programm -Programm $Git -Angaben '-C', $ordner, 'status', '--porcelain', '--', $Pfad)
    if ($offen.Count -eq 0) { return $false }
    $null = Invoke-Programm -Programm $Git -Angaben '-C', $ordner, 'commit', '-m', $Satz, '--', $Pfad
    return $true
}
```

## Nicht so

- `Invoke-Expression "git add $Pfad"`: Ein Leerzeichen im Pfad zerlegt ihn, ein `;` darin startet etwas anderes.
- `& "git add $Pfad"`: PowerShell sucht ein Programm, das so heißt.
- `try { & git push } catch { … }` als Prüfung: Scheitert git, kommt der Code nie in das `catch`.
- `Start-Process git -ArgumentList …`: Es wartet nicht und liefert keine Ausgabe.
