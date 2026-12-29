# Fallen

## Regel

- Beim Vergleich bestimmt die linke Seite, wie verglichen wird: `'10' -lt '9'` ist wahr, weil links Text steht;
  `10 -lt '9'` rechnet. Was eine Zahl ist, wird vorher eine (Karte `eingaben`).
- `-eq`, `-contains`, `-match`, `switch` und die Schlüssel einer Hashtable unterscheiden groß und klein nicht; `-ceq`
  und `-cmatch` tun es.
- `$null` steht links: `$null -eq $wert`. Steht links eine Liste, liefert `-eq` ihre Treffer.
- Als Bedingung ist jeder Text wahr, der nicht leer ist, auch `'0'` und `'False'`; `[bool]'false'` ist wahr.
- `7 / 2` ist 3.5. Ganz geteilt: `[Math]::Floor(7 / 2)`, der Rest `7 % 2`; bei negativen Zahlen ist auch der Rest
  negativ.
- `[int]2.5` und `[Math]::Round(2.5)` sind 2: Gerundet wird zur geraden Zahl. Wie in der Schule rundet
  `[Math]::Round($x, 0, [MidpointRounding]::AwayFromZero)`.
- `0.1 + 0.2 -eq 0.3` ist falsch. Beträge sind ganze Cent.
- `switch` führt jeden Fall aus, der passt, nicht nur den ersten; nur einen gibt es mit `break` am Ende des Falls.
- `$kopie = $fahrt` ist dasselbe Objekt noch einmal; eine Kopie ist `$fahrt.PSObject.Copy()`.
- `$null | ForEach-Object { … }` läuft einmal, `@() | ForEach-Object { … }` nie, `foreach ($x in $null)` auch nicht.
- Während du über die Schlüssel einer Hashtable läufst, darfst du sie nicht ändern: `foreach ($k in @($zahl.Keys))`.
- Tage als Text ordnen und vergleichen sich nur als `'2026-12-24'` richtig; `'02.01.2027' -gt '24.12.2026'` ist
  falsch. Tage dazwischen: `($bis - $von).Days`, einen Tag weiter `$tag.AddDays(1)`.
- `Get-Random -Maximum 6` liefert 0 bis 5: Die obere Grenze zählt nicht mit. Zufall, den ein Test festhalten kann,
  beginnt mit einer Saat: `param([int]$Saat = (Get-Random))`, dann `$zufall = [System.Random]::new($Saat)` und
  `$zufall.Next(1, 7)` für 1 bis 6.
- Eine Funktion, die sich selbst ruft, braucht ein Ende: erst der einfache Fall mit `return`, dann der Rest. Ihre
  Teile holt sie mit `@(…)`.
- `F $a -and $b` gibt `-and` an `F` weiter: `(F $a) -and $b`.

## Beispiel

`src/logik/tage.ps1`: Tage zählen, eine Hashtable ändern, sich selbst rufen
```powershell
# Tage und Strecken, bei denen man sich leicht verrechnet
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# Die Tage ohne Fahrt von Von bis Bis, beide zählen mit, als '2026-12-24'.
function Get-FreierTag {
    param(
        [Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Fahrten,
        [Parameter(Mandatory)][datetime]$Von,
        [Parameter(Mandatory)][datetime]$Bis
    )
    $belegt = @{}
    foreach ($fahrt in $Fahrten) { $belegt[$fahrt.Tag] = $true }
    return @(for ($tag = $Von.Date; $tag -le $Bis.Date; $tag = $tag.AddDays(1)) {
            $text = $tag.ToString('yyyy-MM-dd')
            if (-not $belegt.ContainsKey($text)) { $text }
        })
}

# Alle Reihenfolgen, in denen man die Ziele anfahren kann, je eine als Text 'A, B, C'.
function Get-Reihenfolge {
    param([Parameter(Mandatory)][string[]]$Ziele)
    if ($Ziele.Count -eq 1) { return @($Ziele[0]) }
    return @(foreach ($ziel in $Ziele) {
            $rest = @($Ziele | Where-Object { $_ -ne $ziel })
            foreach ($weg in @(Get-Reihenfolge -Ziele $rest)) { "$ziel, $weg" }
        })
}
```

## Nicht so

- `if ($anzahl = 0)`: Das setzt den Wert, statt zu vergleichen; es heißt `-eq`.
- `if ($liste)`: Eine Liste mit einem einzigen Eintrag 0 gilt als falsch; frag `$liste.Count -gt 0`.
- `[Math]::Round($cent / 100)` für Euro: 250 Cent sind dann 2.
- `return $i++`: Das liefert nichts; erst `$i++`, dann `return $i`.
