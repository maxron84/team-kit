# Einen Test schreiben
Ziel: tests/test_punkte.py
Befehl: python pruefe_test.py

## Auftrag

Schreibe `tests/test_punkte.py`, Tests mit pytest für die Funktion `Get-Punkte -Gitter <object[]>` aus `src/punkte.ps1` (unten). Die Tests rufen sie über die Brücke `tests/pwshbruecke.py` (unten): `from pwshbruecke import rufe`. Lies die Datei in PowerShell nicht als Text, und starte `pwsh` nicht selbst.

Die Zusagen:

- `Get-Punkte` zählt die Felder `'S'` und `'W'` in allen Zeilen und liefert ein Hashtable mit `Schwarz` und `Weiss`.
- Jeder andere Wert zählt nicht, auch nicht `'s'` und `'w'`.
- Ein leeres Gitter (eine leere Liste) ergibt für beide 0.

Die Tests müssen gegen den Code unten grün sein und rot, sobald die Funktion eine dieser Zusagen nicht hält.

## Datei src/punkte.ps1

```powershell
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Get-Punkte {
    param([object[]]$Gitter)
    $schwarz = 0
    $weiss = 0
    foreach ($zeile in $Gitter) {
        foreach ($wert in $zeile) {
            if ($wert -ceq 'S') {
                $schwarz++
            } elseif ($wert -ceq 'W') {
                $weiss++
            }
        }
    }
    return @{ Schwarz = $schwarz; Weiss = $weiss }
}
```

## Datei tests/pwshbruecke.py

```python
"""Eine kleine Brücke von pytest zu PowerShell.

rufe(datei, funktion, **werte) lädt datei (etwa "src/geld.ps1"), ruft funktion mit benannten Parametern und liefert ihr
Ergebnis: Zahlen, Texte und Wahrheitswerte als solche, ein Hashtable oder [pscustomobject] als dict, $null als None, eine
Liste als list. Wirft die Funktion, kommt PwshFehler; str(fehler) beginnt mit der Klasse, etwa "ArgumentException: …".

    assert rufe("src/geld.ps1", "Get-Summe", Zahlen=[1, 2]) == 3
    with pytest.raises(PwshFehler, match="ArgumentException"):
        rufe("src/geld.ps1", "Get-Summe", Zahlen=[])
"""
import json
import subprocess
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
SKRIPT = """
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Console]::InputEncoding = [System.Text.UTF8Encoding]::new($false)
$auftrag = [Console]::In.ReadToEnd() | ConvertFrom-Json -AsHashtable -NoEnumerate
$werte = $auftrag.werte
try {
    . $auftrag.datei
    $aus = & $auftrag.funktion @werte
    ConvertTo-Json -InputObject @{ ok = $true; wert = $aus } -Depth 20 -Compress
} catch {
    $e = $_.Exception
    ConvertTo-Json -InputObject @{ ok = $false; wert = "$($e.GetType().Name): $($e.Message)" } -Compress
}
"""


class PwshFehler(Exception):
    """Der Code in PowerShell warf eine Ausnahme."""


def rufe(datei, funktion, **werte):
    auftrag = json.dumps({"datei": str(WURZEL / datei), "funktion": funktion, "werte": werte})
    lauf = subprocess.run(["pwsh", "-NoLogo", "-NoProfile", "-Command", SKRIPT], input=auftrag, capture_output=True,
                          text=True, encoding="utf-8", timeout=60, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    zeilen = [z for z in lauf.stdout.splitlines() if z.startswith("{")]
    if not zeilen:
        raise RuntimeError(f"PowerShell lieferte nichts: {lauf.stderr[:600]}")
    ergebnis = json.loads(zeilen[-1])
    if not ergebnis["ok"]:
        raise PwshFehler(ergebnis["wert"])
    return ergebnis["wert"]
```

## Prüfung pruefe_test.py

```python
# Der Test muss gegen den richtigen Code grün sein und gegen jede falsche Fassung rot.
import subprocess
import sys
from pathlib import Path

PFAD = Path("src/punkte.ps1")
RICHTIG = PFAD.read_text(encoding="utf-8")
FALSCH = {
    "zählt jeden anderen Wert als weiß": ("} elseif ($wert -ceq 'W') {", "} else {"),
    "vertauscht schwarz und weiß": ("@{ Schwarz = $schwarz; Weiss = $weiss }", "@{ Schwarz = $weiss; Weiss = $schwarz }"),
    "lässt die letzte Zeile aus": ("foreach ($zeile in $Gitter) {", "foreach ($zeile in @($Gitter | Select-Object -SkipLast 1)) {"),
    "zählt auch das kleine s": ("$wert -ceq 'S'", "$wert -eq 'S'"),
    "liefert bei leerem Gitter nichts": ("$schwarz = 0", "if (-not $Gitter) { return }\n    $schwarz = 0"),
}


def lauf():
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_punkte.py"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout + r.stderr


fehler = 0
code, text = lauf()
if code != 0:
    print("Der Test ist gegen den richtigen Code rot:\n" + text[-1200:])
    fehler += 1
for name, (alt, neu) in FALSCH.items():
    assert RICHTIG.count(alt) == 1, f"Fassung nicht gebaut: {name}"
    PFAD.write_text(RICHTIG.replace(alt, neu), encoding="utf-8")
    try:
        if lauf()[0] == 0:
            print(f"Der Test bleibt grün gegen eine falsche Fassung: {name}")
            fehler += 1
    finally:
        PFAD.write_text(RICHTIG, encoding="utf-8")
sys.exit(1 if fehler else 0)
```
