# Ein Konto mit Stand und Verlauf; Beträge sind Cent.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

class Konto {
    [string]$Inhaber
    [int]$Stand
    hidden [System.Collections.Generic.List[string]]$Buchungen

    Konto([string]$inhaber) { $this.Anlegen($inhaber, 0) }

    Konto([string]$inhaber, [int]$stand) { $this.Anlegen($inhaber, $stand) }

    hidden [void] Anlegen([string]$inhaber, [int]$stand) {
        if ([string]::IsNullOrWhiteSpace($inhaber)) { throw [System.ArgumentException]::new('Der Inhaber ist leer.') }
        if ($stand -lt 0) { throw [System.ArgumentException]::new("Der Stand ist negativ: $stand") }
        $this.Inhaber = $inhaber
        $this.Stand = $stand
        $this.Buchungen = [System.Collections.Generic.List[string]]::new()
    }

    [void] Einzahlen([int]$cent) {
        if ($cent -le 0) { throw [System.ArgumentException]::new("Kein Betrag: $cent") }
        $this.Stand += $cent
        $this.Buchungen.Add("+$cent")
    }

    [void] Abheben([int]$cent) {
        if ($cent -le 0) { throw [System.ArgumentException]::new("Kein Betrag: $cent") }
        if ($cent -gt $this.Stand) {
            throw [System.InvalidOperationException]::new(
                "Nicht genug Guthaben: $($this.Stand) Cent, verlangt $cent Cent")
        }
        $this.Stand -= $cent
        $this.Buchungen.Add("-$cent")
    }

    [string[]] Verlauf() { return $this.Buchungen.ToArray() }
}
