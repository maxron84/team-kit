# Bahn: pwsh | Gegenstueck: keines (unter Linux ruft Cline cline_hook.py selbst)
# Hook des local kit fuer Cline unter Windows (Kit-BL-446, Kit-BL-451; Welle S114, Kit-BL-387). Nicht von Hand aendern:
# Ein Update des Kits legt ihn neu ab.
#
# Cline ruft .clinerules/hooks/<Ereignis>.ps1 mit PowerShell, schreibt die Daten des Ereignisses auf die
# Standardeingabe und liest die Antwort als JSON. Was der Hook tut, steht in team/werkbank/cline_hook.py, fuer Linux und
# Windows: Laeuft der Berater nicht, tippt er den Befehl in das Terminal, in dem er zuletzt lief, und wartet, bis er
# lauscht. Geht das nicht, haelt Cline die Nachricht an.
#
# Nur ASCII: Findet Cline kein PowerShell 7, nimmt es Windows PowerShell, und das liest die Datei nicht als UTF-8.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$null = [Console]::In.ReadToEnd()
& python (Join-Path $PSScriptRoot '../../team/werkbank/cline_hook.py')
exit $LASTEXITCODE
