# Bahn: pwsh | Gegenstueck: lib.sh
<#
  team/lib.psm1 — gemeinsame Bibliothek der T.E.A.M.-Rollen, pwsh-Bahn.

  Gegenstueck zu team/lib.sh. Wird per `Import-Module` eingebunden, nicht
  direkt ausgefuehrt.

  DIE AUFRUFKONVENTION IST EIN VERTRAG, KEIN STIL
  Sie steht im Kopf von team/tests/conftest.py und wird hier eingehalten:
    1. Bash `return 0`/`return 1`      -> $true / $false
    2. Bash-Ausgabe auf stdout          -> Write-Output
    3. Eine Funktion tut das eine ODER das andere, nie beides
    4. Diagnose nach stderr             -> [Console]::Error.WriteLine
    5. Abgestufte Exit-Codes            -> [int] + [Console]::Out.WriteLine
    6. Bibliotheks-Defaults             -> $NAME = Team-Default 'NAME' 'wert'
    7. Abgeleitete Bausteine exportiert -> Export-ModuleMember -Variable

  DIE FALLE, DIE ES IN BASH NICHT GIBT
  In PowerShell wird JEDE nicht abgefangene Ausgabe einer Funktion Teil ihres
  Rueckgabewerts. Ein `git checkout ...` ohne `| Out-Null` verwandelt ein
  sauberes $true in ein Array aus git-Zeilen plus $true — und `if (funktion)`
  ist dann IMMER wahr, weil ein nicht-leeres Array wahr ist. Der Guard wuerde
  jeden Uebergriff durchwinken und dabei gruen melden. Deshalb: jeder externe
  Aufruf in einer urteilenden Funktion geht nach Out-Null, und jeder Ausgang
  ist ein ausdrueckliches `return $true`/`return $false`.

  WAS HIER BESSER IST ALS IN DER BASH-FASSUNG
    * Die 13 eingebetteten `python3 -c`-Bloecke entfallen ersatzlos
      (ConvertFrom-Json, [regex], [DateTimeOffset]).
    * team_lock nimmt eine vom Betriebssystem DURCHGESETZTE Sperre
      (FileShare::None) statt des kooperativen flock.

  WAS GLEICH BLEIBT, UND ZWAR ABSICHTLICH
  Die Werkzeuge unter team/tools/ werden NICHT portiert. Ledger, Beutebuch und
  Kostenrechnung — der gesamte Zustand — liegen hier wie dort in denselben
  Python-Dateien. Die pwsh-Bahn ist eine zweite ORCHESTRIERUNG, kein
  zweiter Zustandscode.
#>

# --- Native Befehle: Exit-Code statt Ausnahme ---------------------------------
# BL-122, und hier wiegt es am schwersten. Team-ClaudeSchreiben ruft die
# Agenten-CLI mit `&` auf und LIEST DEREN EXIT-CODE — daran haengen die
# 429-Mechanik, der Abo-nach-Key-Fallback und team_bewerte_ergebnis. Seit
# PowerShell 7.4 macht $PSNativeCommandUseErrorActionPreference aus einem
# Exit-Code != 0 einen terminierenden Fehler, sobald der Aufrufer auf 'Stop'
# steht — und genau das tun alle Rollen-Entrypoints. Die Zeile `$code =
# $LASTEXITCODE` waere dann unerreichbar: Jeder normale CLI-Fehler, jedes 429
# und jeder Timeout risse den Lauf mit, statt behandelt zu werden.
#
# Eine Modulfunktion erbt die Praeferenz des Aufrufers NICHT zuverlaessig
# (Modulscope), deshalb steht sie hier zusaetzlich und nicht nur in den
# Entrypoints.
$PSNativeCommandUseErrorActionPreference = $false

# --- Zeichenkodierung an der Prozessgrenze ------------------------------------
# BL-135. [Console]::OutputEncoding ist unter Windows die OEM-Codepage der
# Konsole — auf dieser Maschine 850. PowerShell benutzt sie fuer ZWEIERLEI,
# und beides war falsch.
#
# BEIM SCHREIBEN. Die Rollen melden mit [Console]::Out.WriteLine (Vertrag
# Punkt 5). cp850 kennt keinen Geviertstrich; .NET ersetzt ihn beim Kodieren
# still durch einen Bindestrich. Aus "DRY-RUN — kein Claude-Aufruf" wird im
# umgelenkten Log "DRY-RUN - kein Claude-Aufruf", und jede Umlautmeldung wird
# zu Zeichensalat. Das ist die harmlose Haelfte.
#
# BEIM LESEN, und hier haengt eine ENTSCHEIDUNG daran. PowerShell dekodiert
# die Ausgabe nativer Prozesse mit derselben Kodierung. Die Werkzeuge unter
# team/tools/ schreiben seit BL-133 ausdruecklich UTF-8; als cp850 gelesen
# wird aus dem "ue" in "ueberholt" (U+00FC) das Paar U+251C U+255D. Der
# Filter in vollautomatik.ps1
#
#     Where-Object { $_ -notmatch 'erledigt|ueberholt' }
#
# trifft dann nicht mehr, und ein ueberholter Fund gilt weiter als OFFENE
# ARBEIT — die Fixphase arbeitet an etwas, das erledigt ist. "erledigt" ist
# reines ASCII und funktionierte; nur der Umlaut fiel durch. Genau die Bauart
# Fehler, die kein Mensch sieht: kein Abbruch, keine Meldung, nur eine
# Entscheidung, die anders ausfaellt.
#
# Vor BL-133 war derselbe Pfad ebenso kaputt (die Werkzeuge schrieben cp1252,
# gelesen als cp850 wurde aus dem Umlaut ein U+00B3) — der Fund ist also
# aelter als die Werkzeugseite und wird hier zum ersten Mal ganz geschlossen.
#
# OHNE BOM: Das ist eine Kodierung fuer einen STROM, nicht fuer eine Datei.
# Ein BOM stuende sonst vor der ersten Ausgabezeile jeder Rolle.
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
# Die Gegenrichtung: was PowerShell an native Prozesse UEBERGIBT. Ohne diese
# Zeile geht ein Argument mit Umlaut — ein Statuswert, ein Dateiname — in der
# alten Codepage hinaus, waehrend die Werkzeuge UTF-8 erwarten.
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)

# --- Projekt-Konfiguration ----------------------------------------------------
# Zuerst gelesen, damit die Team-Default-Zuweisungen unten sie stehen lassen.
# Fehlt die Datei, laufen die Rollen mit den Defaults dieser Bibliothek weiter —
# so bricht ein Lauf nie an einer fehlenden Konfigdatei ab.
# Position und Arbeitsverzeichnis beim Laden angleichen (siehe Team-Pfad).
# Die Entrypoints setzen ihre Position VOR dem Import, hier stimmt sie also
# schon. Das ist der Guertel; Team-Pfad ist der Hosentraeger.
[Environment]::CurrentDirectory = (Get-Location).ProviderPath

# BL-354, Welle S3: Woher ein Weg kommt — Konfiguration, Umgebung (Team-Wert
# laesst einen Wert aus der Umgebung gewinnen) oder Zuruf dieses Laufs.
# Ausfuehrlich in lib.sh. Gemerkt wird VOR der Konfiguration, was die
# Umgebung mitbrachte. Welle S4: ebenso fuer den Weg des Architekten.
$script:_TEAM_WEG_ENV = @{}
foreach ($_teamRolle in @('RALPH', 'HARRY', 'MARV', 'FRANK', 'AXEL', 'ARCHITEKT')) {
    $script:_TEAM_WEG_ENV[$_teamRolle] = "$([Environment]::GetEnvironmentVariable("TEAM_WEG_$_teamRolle"))"
}
$_konfig = Join-Path (Split-Path -Parent $PSScriptRoot) 'team.config.ps1'
if (Test-Path $_konfig) {
    . $_konfig
} else {
    [Console]::Error.WriteLine("[team-lib] WARNUNG: team.config.ps1 fehlt — Bibliotheks-Defaults aktiv.")
}

function Team-Default {
    <#
      Der Ersatz fuer Bashs `NAME="${NAME:-vorgabe}"`. Reihenfolge wie dort:
      Was die Konfiguration (oder die Umgebung ueber sie) gesetzt hat, gewinnt;
      sonst gilt der Bibliotheks-Default.

      Die Zeile, die diese Funktion aufruft, ist greppbar — Tests lesen den
      Default statisch aus der Quelle, weil ein Laden die PROJEKTWERTE
      liefern wuerde und nicht den Default (Lehre aus BL-100).
    #>
    param([string]$Name, [string]$Vorgabe)
    $vorhanden = Get-Variable -Name $Name -Scope Script -ErrorAction SilentlyContinue
    if ($vorhanden -and $vorhanden.Value) { return $vorhanden.Value }
    $ausEnv = [Environment]::GetEnvironmentVariable($Name)
    if ($ausEnv) { return $ausEnv }
    return $Vorgabe
}

function Team-Fehler {
    # Diagnose geht nach stderr (Vertrag Punkt 4). Write-Error scheidet aus: Es
    # formatiert, faerbt und kann unter $ErrorActionPreference='Stop' den Lauf
    # abbrechen — eine Warnung darf keinen Abbruch ausloesen.
    param([string]$Text)
    [Console]::Error.WriteLine($Text)
}

# --- Bedienung: Hilfe und Zurueckweisung (BL-223) -----------------------------
# Gegenstueck zu team_hilfe_kopf/team_argumente_pruefen in lib.sh. Warum das in
# der Bibliothek steht und nicht neunmal daneben: Eine Konvention, die nur
# dasteht, wird an der Haelfte der Stellen nicht befolgt — genau so ist BL-223
# entstanden.

function Team-HilfeKopf {
    <#
      Der DATEIKOPF ist der Hilfetext, keine zweite Fassung daneben (dieselbe
      Bauart wie `install.ps1 -Hilfe`, BL-154/BL-156): Eine Abschrift laeuft
      irgendwann auseinander, und dann sagt die Hilfe etwas anderes als die
      Datei. Gelesen wird der Block-Kommentar am Dateianfang.

      SEIN ENDEZEICHEN STEHT HIER NICHT (BL-229): PowerShell kennt in einem
      Block-Kommentar keine Maskierung. Ein zitiertes Endezeichen schliesst
      den Kommentar an Ort und Stelle — alles danach wird Code, und das
      ganze Modul parst nicht mehr. Genau so ist BL-229 entstanden.

      Der Pfad wird UEBERGEBEN und nicht erraten: In einer Modulfunktion zeigt
      $PSCommandPath auf das Modul, nicht auf das aufrufende Skript.
    #>
    param([Parameter(Mandatory)][string]$Datei)
    $drin = $false
    foreach ($z in @(Get-Content -LiteralPath $Datei -Encoding UTF8)) {
        if (-not $drin) {
            if ($z.TrimStart().StartsWith('<#')) { $drin = $true }
            continue
        }
        if ($z.TrimStart().StartsWith('#>')) { break }
        [Console]::Out.WriteLine(($z -replace '^  ', ''))
    }
}

function Team-BedienungPruefen {
    <#
      Fuer Skripte, die KEINE Argumente kennen. Rueckgabe ist ein [int]:

        -1  nichts uebergeben — der Aufrufer laeuft normal weiter
         0  --hilfe/--help/-h: der Kopf ist gedruckt, der Aufrufer beendet mit 0
         2  unbekanntes Argument: die Meldung steht auf stderr, Exit 2

      WARUM EIN RUECKGABEWERT UND KEIN `exit` IN DER FUNKTION: Diese Bahn wird
      auf der Entwicklungsmaschine geschrieben und auf einer anderen zum
      ersten Mal gefahren (BL-117). `exit` aus einer MODULfunktion heraus ist
      genau die Sorte Feinheit, die dabei still danebengeht — ein Zahlenwert,
      den der Aufrufer selbst auswertet, ist nicht auslegungsfaehig.

      Der EXIT-CODE ist die Zusicherung, nicht der Text: Er ist das, was ein
      aufrufendes Skript auswerten kann (dieselbe Trennung wie bei den
      Buchungsverben aus BL-222).

      -MitZuruf (BL-354, Welle S3): fuer die Einstiege, die genau eines
      kennen, den Zuruf eines Wegs (--lokal, --openrouter, --entfernt) — die
      Rollen und fixphase; Gegenstueck zu team_zuruf_pruefen in lib.sh. Ein
      Zuruf wird angewendet (team_weg_zurufen), und es bleibt bei -1; zwei
      verschiedene Zurufe und jedes andere Argument enden mit 2. Die Hilfe
      geht vor, wo immer sie steht.
    #>
    param([object[]]$Argumente, [Parameter(Mandatory)][string]$Datei, [switch]$MitZuruf)
    $liste = @($Argumente | Where-Object { $null -ne $_ -and "$_" -ne '' } | ForEach-Object { "$_" })
    if ($liste.Count -eq 0) { return -1 }
    $erstes = [string]$liste[0]
    if ($MitZuruf) {
        if ($liste | Where-Object { $_ -in @('--hilfe', '--help', '-h') }) {
            Team-HilfeKopf $Datei
            return 0
        }
        foreach ($a in $liste) {
            $rc = team_zuruf_lesen $a $Datei
            if ($rc -eq 0) { continue }
            if ($rc -eq 2) { return 2 }
            Team-Fehler ("$(Split-Path -Leaf $Datei): unbekanntes Argument '$a' — dieses Skript " +
                         "nimmt nur den Zuruf eines Wegs für diesen Lauf: --lokal, --openrouter " +
                         "oder --entfernt (Kit-BL-354). '--hilfe' zeigt den Dateikopf.")
            return 2
        }
        team_weg_zurufen
        return -1
    }
    if ($erstes -in @('--hilfe', '--help', '-h')) {
        Team-HilfeKopf $Datei
        return 0
    }
    Team-Fehler ("$(Split-Path -Leaf $Datei): unbekanntes Argument '$erstes' — " +
                 "dieses Skript nimmt keine Argumente. '--hilfe' zeigt den Dateikopf.")
    return 2
}

function Team-Werkzeug {
    <#
      Ruft eine als ZEICHENKETTE konfigurierte Werkzeugzeile auf
      ("python3 team/tools/kosten.py"). In Bash erledigt das die Wortzerlegung
      der Shell; PowerShell uebergibt eine Zeichenkette sonst als EIN Argument,
      und der Aufruf scheitert an einer Datei namens "python3 team/tools/…".
    #>
    param([string]$Zeile, [string[]]$Argumente = @())
    $teile = @($Zeile -split '\s+' | Where-Object { $_ })
    $befehl = $teile[0]
    $rest = @()
    if ($teile.Count -gt 1) { $rest = $teile[1..($teile.Count - 1)] }
    & $befehl @($rest + $Argumente)
}

function Team-Pfad {
    <#
      Macht einen relativen Pfad absolut — gegen die POWERSHELL-Position, nicht
      gegen das .NET-Arbeitsverzeichnis.

      WARUM ES DIESE FUNKTION GIBT: `Set-Location` (das Gegenstueck zu `cd`,
      und die BL-3-Invariante jedes Entrypoints) aendert NUR die Position der
      PowerShell-Sitzung. Das Arbeitsverzeichnis des Prozesses bleibt, wo es
      war. Cmdlets wie Get-Content und Test-Path folgen der Position;
      [System.IO.File] folgt dem Prozess. Beide nebeneinander zu benutzen
      heisst: `Test-Path 'plans/x.md'` sagt ja, und `ReadAllText('plans/x.md')`
      im naechsten Ausdruck wirft "Could not find file".

      Der Fehler faellt nur auf, wenn Position und Arbeitsverzeichnis
      auseinanderliegen — also NICHT, wenn man das Skript aus seinem eigenen
      Ordner startet, und GENAU DANN, wenn ein anderes Skript es aufruft. Er
      wartet also auf den Selbsttest und auf die Vollautomatik, nicht auf den
      Handstart.
    #>
    param([string]$Pfad)
    if (-not $Pfad) { return $Pfad }
    if ([System.IO.Path]::IsPathRooted($Pfad)) { return $Pfad }
    return (Join-Path (Get-Location).ProviderPath $Pfad)
}

function Team-JsonLesen {
    # Der Ersatz fuer die 13 `python3 -c`-Bloecke. Nicht lesbar -> $null, und
    # JEDE aufrufende Funktion behandelt $null ausdruecklich: Eine unlesbare
    # Datei ist im Kit nie "leer", sondern immer ein Fehlerfall.
    param([string]$Pfad)
    if (-not (Test-Path $Pfad -PathType Leaf)) { return $null }
    try { return (Get-Content -Raw -LiteralPath $Pfad | ConvertFrom-Json) }
    catch { return $null }
}

# --- Ein Platzhalter ist kein Befehl (BL-149) ---------------------------------
# Jede Weiche unterhalb unterscheidet "konfiguriert" von "nicht konfiguriert"
# ueber leer/nicht-leer. Das ist richtig — nur ist "noch nicht ausgefuellt" im
# Kit jahrelang als TODO-SATZ geschrieben worden, und der ist nicht leer.
#
# Im Feld traf das jede erste Kaskade: Der Satz "TODO: noch keiner — Stufe 1
# der ersten Kaskade" stand als Vorbelegung in team.config.*, galt damit als
# Befehl, landete im Prompt jeder bauenden Rolle, in der Werkzeug-Allowlist des
# Red Teams (Bash(TODO …)) und wurde von team_quittung_selbstpruefung
# WOERTLICH ausgefuehrt. Der vierte Ausgang aus BL-41 konnte in Stufe 1 damit
# nie automatisch quittieren, obwohl genau diese Stufe die Aufgabe hat, den
# Smoke-Test ueberhaupt erst zu bauen.
#
# Die Vorbelegung ist weg (der Installer fuellt team.config.* jetzt LEER). Diese
# Weiche steht trotzdem hier: Ein Mensch traegt in eine leere Zeile gern selbst
# ein "TODO" ein, und ein Platzhalter dieser Sorte wird im Kit
# erfahrungsgemaess an anderer Stelle wieder eingefuehrt. Sie normalisiert
# EINMAL, oben, statt an drei Verbrauchsstellen einzeln.
#
# Bewusst nur der Praefix und bewusst gross geschrieben: "TODO" am Anfang ist
# im ganzen Kit die Marke fuer "noch nicht ausgefuellt". Ein echter Pruefbefehl
# faengt nicht so an; ein Skript namens .\todo.ps1 bleibt unangetastet.
$TEAM_SMOKE_TEST = Team-Default 'TEAM_SMOKE_TEST' ''
if ($TEAM_SMOKE_TEST -cmatch '^TODO') { $TEAM_SMOKE_TEST = '' }

# --- Wie lange der Verifikationsbefehl im Vordergrund laufen darf (BL-207) ----
# Die Auflage "im Vordergrund, nie als Hintergrund-Task" (unten) ist richtig,
# war aber NICHT ERFUELLBAR, sobald die Suite laenger lief als die
# Vordergrundgrenze des Agenten-Werkzeugs (120 s Default). Feld B, 2026-08-28:
# Suite 149-220 s, in EINEM Lauf dreimal in den vierten Ausgang gelaufen
# (Ralph einmal, Frank zweimal), zusammen 4,9480 USD = 32 % der Rollenkosten.
# Die Rolle stand vor der Wahl zwischen Regelverletzung und Werkzeug-Timeout
# und waehlte in drei von drei Faellen dieselbe Verletzung.
#
# BL-201 hatte dieselbe Bauform zweimal mit einer SCHAERFEREN Auflage
# beantwortet. Das hier ist der Beleg, dass Schaerfe nicht hilft: Es ist kein
# Disziplinproblem. Eine Auflage, die die Rolle nicht einhalten KANN, erzeugt
# genau das Verhalten, das sie verbieten soll. Deshalb bekommt die Auflage eine
# Zahl, die die Rolle im Werkzeug einstellen kann — und die Zahl steht im
# Prompt, nicht nur in der Konfiguration.
#
# Default 600 s: grosszuegig gegenueber der 120-s-Wand des Werkzeugs und immer
# noch eine Grenze. Wer laenger braucht, traegt es in team.config.ps1 ein.
$TEAM_SMOKE_TEST_TIMEOUT = Team-Default 'TEAM_SMOKE_TEST_TIMEOUT' '600'
# BL-232 (2): Der schnelle STUFEN-Befehl. Leer = die Stufen verifizieren mit
# TEAM_SMOKE_TEST selbst (wie bisher). Gesetzt = je Stufe dieser Befehl, und
# die Vollautomatik faehrt den vollen Smoke-Test verbindlich am Phasenende.
$TEAM_SMOKE_TEST_SCHNELL = Team-Default 'TEAM_SMOKE_TEST_SCHNELL' ''
# BL-300: Die Zielstand-Pruefung (siehe team.config.ps1). Leer = aus.
$TEAM_ZIELSTAND_PRUEFUNG = Team-Default 'TEAM_ZIELSTAND_PRUEFUNG' ''
# BL-325: Wo das laufende Programm seine Belege schreibt (siehe team.config.ps1).
# Leer = aus.
$TEAM_LAUFZEIT_BELEG = Team-Default 'TEAM_LAUFZEIT_BELEG' ''
# BL-375: Wo die Auswerteregel liegt und welches Praefix ihre Logzeilen tragen
# (siehe team.config.ps1). Beide leer = keine Pruefung.
$TEAM_LAUFZEIT_AUSWERTUNG = Team-Default 'TEAM_LAUFZEIT_AUSWERTUNG' ''
$TEAM_LAUFZEIT_PRAEFIX = Team-Default 'TEAM_LAUFZEIT_PRAEFIX' ''
# BL-351: Der Befehl fuer EINE Testdatei (siehe team.config.ps1). Leer =
# Franks Gegenprobe laeuft nicht, und Frank sagt es bei jedem Fix.
$TEAM_EINZELTEST = Team-Default 'TEAM_EINZELTEST' ''
# BL-352, BL-354 Ebene 1: Der Weg des Baus (siehe team.config.ps1). entfernt =
# je Stufe die Agenten-CLI, wie bisher; lokal = je Stufe das Programm aus
# TEAM_PROGRAMM_BAU, mit der Frist TEAM_PROGRAMM_BAU_FRIST (Sekunden).
$TEAM_WEG_RALPH = Team-Default 'TEAM_WEG_RALPH' 'entfernt'
$TEAM_PROGRAMM_BAU = Team-Default 'TEAM_PROGRAMM_BAU' ''
$TEAM_PROGRAMM_BAU_FRIST = Team-Default 'TEAM_PROGRAMM_BAU_FRIST' '10800'
# BL-352 (3): Was die Pruefrollen im Plan-Ordner als fremdes Eigentum sehen —
# bei `lokal` dazu die Abnahmetests jeder Stufe (<planstamm>/stufe-<N>/).
# Ausfuehrlich in lib.sh. TEAM_PLAN_ORDNER_BESTAND selbst bleibt unveraendert.
$TEAM_PLAN_ORDNER_FREMD = if ($TEAM_PLAN_ORDNER_BESTAND) { "$TEAM_PLAN_ORDNER_BESTAND" } else { '' }
function team_plan_ordner_fremd_nachziehen {
    <#
      Welle S3: die Abnahmetests jeder Stufe dazu, sobald ein Programm baut
      (lokal oder ueber OpenRouter) — hier und nach einem Zuruf; was einmal
      drinsteht, bleibt. Ausfuehrlich in lib.sh. Kein Rueckgabewert.
    #>
    if (@('lokal', 'openrouter') -notcontains "$script:TEAM_WEG_RALPH") { return }
    if (@("$script:TEAM_PLAN_ORDNER_FREMD" -split ' ') -contains '*/stufe-*/*') { return }
    $script:TEAM_PLAN_ORDNER_FREMD = (@("$script:TEAM_PLAN_ORDNER_FREMD", '*/stufe-*/*') | Where-Object { $_ }) -join ' '
}
team_plan_ordner_fremd_nachziehen
# BL-354, Welle S2: Die Wege der Pruefrollen (siehe team.config.ps1) —
# ausfuehrlich in lib.sh. entfernt = die Agenten-CLI, lokal = das Programm aus
# TEAM_PROGRAMM_<ROLLE>; die Token aus dem Protokoll des Programms.
$TEAM_WEG_HARRY = Team-Default 'TEAM_WEG_HARRY' 'entfernt'
$TEAM_WEG_MARV = Team-Default 'TEAM_WEG_MARV' 'entfernt'
$TEAM_WEG_FRANK = Team-Default 'TEAM_WEG_FRANK' 'entfernt'
$TEAM_WEG_AXEL = Team-Default 'TEAM_WEG_AXEL' 'entfernt'
$TEAM_PROGRAMM_HARRY = Team-Default 'TEAM_PROGRAMM_HARRY' ''
$TEAM_PROGRAMM_MARV = Team-Default 'TEAM_PROGRAMM_MARV' ''
$TEAM_PROGRAMM_FRANK = Team-Default 'TEAM_PROGRAMM_FRANK' ''
$TEAM_PROGRAMM_AXEL = Team-Default 'TEAM_PROGRAMM_AXEL' ''
$TEAM_PROGRAMM_ROLLEN_FRIST = Team-Default 'TEAM_PROGRAMM_ROLLEN_FRIST' '10800'
$TEAM_PROGRAMM_PROTOKOLL = Team-Default 'TEAM_PROGRAMM_PROTOKOLL' 'notizen/protokoll.jsonl'
# BL-354, Welle S3: `openrouter` — dasselbe Programm ueber OpenRouter, und
# was das Kit ihm dafuer in die Umgebung setzt (ausfuehrlich in lib.sh).
$TEAM_PROGRAMM_OPENROUTER = Team-Default 'TEAM_PROGRAMM_OPENROUTER' 'WERKBANK_OPENROUTER=1'
# BL-354, Welle S4: der Weg des Architekten (siehe team.config.ps1) —
# ausfuehrlich in lib.sh. entfernt = Claude in der Sitzung des Menschen
# (architekt.ps1 lehnt dann ab), lokal und openrouter = je Verb das Programm.
# Der Architekt steht NICHT in TEAM_WEG_ROLLEN: Kein Orchestrator startet ihn.
$TEAM_WEG_ARCHITEKT = Team-Default 'TEAM_WEG_ARCHITEKT' 'entfernt'
$TEAM_PROGRAMM_PLAN = Team-Default 'TEAM_PROGRAMM_PLAN' ''
$TEAM_PROGRAMM_AUSHAERTUNG = Team-Default 'TEAM_PROGRAMM_AUSHAERTUNG' ''
$TEAM_PROGRAMM_ABSCHLUSS = Team-Default 'TEAM_PROGRAMM_ABSCHLUSS' ''
# Der Zuruf dieses Laufs — gesetzt nur von den Optionen eines Einstiegs.
$TEAM_WEG_ZURUF = ''
# Die Herkunft je Weg: umgebung, wenn der Wert aus der Umgebung stehen
# blieb, sonst konfiguration; ein Zuruf setzt zuruf.
$script:TEAM_WEG_QUELLE = @{}
foreach ($_teamRolle in @('RALPH', 'HARRY', 'MARV', 'FRANK', 'AXEL', 'ARCHITEKT')) {
    $_teamWert = "$(Get-Variable -Name "TEAM_WEG_$_teamRolle" -Scope Script -ValueOnly -ErrorAction SilentlyContinue)"
    $_teamEnv = $script:_TEAM_WEG_ENV[$_teamRolle]
    $script:TEAM_WEG_QUELLE[$_teamRolle.ToLower()] = if ($_teamEnv -and $_teamWert -eq $_teamEnv) { 'umgebung' } else { 'konfiguration' }
}

# --- Der Suitenstand ueberlebt die Rolle, die ihn gemessen hat (BL-256) -------
# WARUM ES DIESE DATEI GIBT. Im Feld aktivierte ein KORREKTER Frank-Fix einen
# latenten Defekt in einem aelteren Waechter. Frank trug den Beifang als
# eigenen Fund ein und belegte regelkonform, dass SEIN Fix keinen NEUEN
# Fehlschlag erzeugt (BL-205). Der Fund bekam Status `offen`; die Fixphase
# fragt nach `an Frank uebergeben` und meldete folgerichtig *nichts zu tun*.
# Der Abschlussbericht meldete den Lauf als fertig, waehrend der Baum seit
# einer Stunde rot war.
#
# JEDE ROLLE HAT SICH REGELKONFORM VERHALTEN. Strukturell fehlte ein ORT: Jede
# Rolle misst den Suitenstand einzeln und keine gibt ihn weiter - und was
# nirgends steht, kann keine Zusammenfassung lesen. Die Regel *ein Fix
# scheitert nicht an fremdem Flackern* bleibt unangetastet; was hier entsteht,
# ist ihre GEGENRICHTUNG: Der Lauf darf weiterlaufen, aber er darf sich nicht
# als fertig melden.
#
# WARUM DIE FUND-EBENE NICHT REICHT: Ein rotes Gate kann ohne Fundeintrag
# entstehen, und ein offener Fund heisst umgekehrt nicht, dass die Suite rot
# ist. Der Suitenstand gehoert an den Suitenstand gebunden.
#
# STEHT HIER und nicht bei den Funktionen weiter unten: Der Prompt-Baustein
# gleich darunter NENNT die Datei. Auf der bash-Bahn faellt eine spaetere
# Definition unter `set -u` sofort auf; auf der pwsh-Bahn waere sie still zu
# einem Leerstring geworden - eine Auflage ohne Ziel.
$TEAM_GATE_DATEI = Team-Default 'TEAM_GATE_DATEI' '.team-gate-rot'

# --- Abgeleitete Prompt-Bausteine ---------------------------------------------
# BL-283: Eine FUNKTION statt eines Blocks beim Laden. Die erste Kaskade eines
# Projekts baut den Smoke-Test in Stufe 1 und traegt ihn in team.config.ps1
# ein — Ralph importiert das Modul aber EINMAL und faehrt dann alle Stufen.
# Die Stufen 2..N bauten deshalb mit "Kein Smoke-Test konfiguriert".
# team_smoke_auffrischen (unten) liest den Wert je Stufe nach. Die Bausteine
# entstehen als lokale Variablen und werden am Ende in den Modulbereich
# geschrieben — exportierte Modulvariablen sind mit dem Aufrufer verknuepft,
# er sieht den neuen Wert ohne neuen Import.
#
# BL-360 (3): Wie lange lief die Suite zuletzt? (siehe lib.sh) Python startet
# nur, wenn ein abgeschlossener Lauf daliegt — das Modul laedt jeder Einstieg,
# und ein Python-Start kostet unter Windows bis zu einer Sekunde (Kit-BL-361).
# Leer heisst: unbekannt. Der Interpreter wie in team_smoke_umgebung_befund:
# der erste Kandidat, den es hier wirklich gibt.
function team_smoke_letzte_dauer {
    $werkzeug = Join-Path $PSScriptRoot 'tools/smoke_warten.py'
    if (-not (Test-Path -LiteralPath $werkzeug)) { return '' }
    $abgeschlossen = @(Get-ChildItem -LiteralPath '.team-logs' -Filter 'smoke-*.rc' -File -ErrorAction SilentlyContinue)
    if (-not $abgeschlossen.Count) { return '' }
    $py = $null
    $kandidaten = @(@(($TEAM_KOSTEN_TOOL -split '\s+') | Where-Object { $_ })[0],
                    $env:TEAM_PYTHON, 'python', 'python3') | Where-Object { $_ }
    foreach ($k in $kandidaten) {
        if (Get-Command $k -CommandType Application -ErrorAction SilentlyContinue) { $py = $k; break }
    }
    if (-not $py) { return '' }
    $global:LASTEXITCODE = 0
    try { $aus = @(& $py $werkzeug 'dauer' 2>$null) } catch { return '' }
    $wert = "$(@($aus | Where-Object { "$_".Trim() })[0])".Trim()
    if ($wert -match '^\d+$') { return $wert }
    return ''
}

function team_smoke_bausteine {
if ($TEAM_SMOKE_TEST) {
    # BL-232 (2): Zweistufige Verifikation als Kit-Begriff. Ist ein schneller
    # Stufen-Befehl konfiguriert, verifizieren die Rollen JE STUFE mit ihm, und
    # die Vollautomatik faehrt den vollen Smoke-Test verbindlich am Phasenende.
    $stufe = if ($TEAM_SMOKE_TEST_SCHNELL) { $TEAM_SMOKE_TEST_SCHNELL } else { $TEAM_SMOKE_TEST }
    $stufeHinweis = if ($TEAM_SMOKE_TEST_SCHNELL) { " (die schnelle Stufen-Fassung; den vollen Smoke-Test $TEAM_SMOKE_TEST fährt die Vollautomatik am Phasenende, Kit-BL-232)" } else { '' }
    # BL-273/BL-281: Die Frist des Werkzeugs ist eine OBERGRENZE — darueber
    # schiebt es den Befehl selbst in den Hintergrund. Der Ausweg wird
    # mitgeliefert, samt der Falle eine Ebene hoeher. Der Interpreter wie beim
    # Kosten-Werkzeug — beide Bahnen nennen damit dieselbe Zeile (BL-117).
    $py = @(($TEAM_KOSTEN_TOOL -split '\s+') | Where-Object { $_ })[0]
    if (-not $py) { $py = 'python' }
    # BL-346/BL-359: Der Warteruf nennt die Kennung, die start als erste
    # Zeile druckt, und start stellt keine zweite Suite neben eine laufende
    # (siehe lib.sh).
    $zweiSchritte = "Reicht die Höchstfrist deines Werkzeugs nicht (oft 600000 Millisekunden), gilt der Zwei-Schritt-Weg (Kit-BL-273): '$py team/tools/smoke_warten.py start --befehl `"$stufe`"' startet den Testlauf im Hintergrund und druckt als erste Zeile seine Kennung; danach rufst du '$py team/tools/smoke_warten.py warten <kennung>' mit genau dieser Kennung IM VORDERGRUND auf, so oft, bis es nicht mehr mit 75 endet — sein Exit-Code ist der des Smoke-Tests (Kit-BL-346). Läuft schon eine Suite dieses Projekts, lehnt start ab (Exit 2) und nennt ihre Kennung: Dann wartest du mit warten und ihrer Kennung, bis sie endet, und startest danach neu — ihr Ergebnis gilt dem Stand, auf dem sie gestartet wurde (Kit-BL-359). Nur der Testlauf gehört in den Hintergrund: 'Ich warte, bis sich der Warteruf meldet' ist derselbe Fehler eine Ebene höher (Kit-BL-281). Den Warteruf startest du NIE mit run_in_background oder einer anderen Hintergrund-Option deines Werkzeugs — er kehrt nach höchstens 540 Sekunden von selbst zurück (Kit-BL-315)."
    # BL-360 (3): Die Dauer des letzten Laufs steht im Prompt; liegt sie ueber
    # der Frist, steht der Zwei-Schritt-Weg VORN (siehe lib.sh).
    $dauer = team_smoke_letzte_dauer
    $zweiHinten = $zweiSchritte
    $frist = 0
    if (-not $dauer) {
        $dauerSatz = "Wie lange die Suite zuletzt lief, ist unbekannt (Kit-BL-360)."
    } elseif ([int]::TryParse("$TEAM_SMOKE_TEST_TIMEOUT", [ref]$frist) -and [int64]$dauer -gt $frist) {
        $dauerSatz = "Die Suite lief zuletzt $dauer Sekunden, länger als die Frist von $TEAM_SMOKE_TEST_TIMEOUT Sekunden (${TEAM_SMOKE_TEST_TIMEOUT}000 Millisekunden): Nimm gleich den Zwei-Schritt-Weg, statt sie erst im Vordergrund zu starten (Kit-BL-360). $zweiSchritte"
        $zweiHinten = ''
    } else {
        $dauerSatz = "Die Suite lief zuletzt $dauer Sekunden (Kit-BL-360)."
    }
    # Der Nachsatz ist eine Notbremse gegen einen teuren Fehlermodus, nicht
    # Ausschmueckung (BL-41, Feld A K27/K28): Eine bauende Rolle
    # startete den Smoke-Test als HINTERGRUND-Task und wartete danach auf eine
    # Benachrichtigung — BL-337: Sie kommt, aber erst wenn die CLI den Task
    # nach bis zu zehn Minuten stoppt, und als zweite Antwort. Der Lauf
    # endet mit subtype=success und is_error=false — er SIEHT AUS WIE EIN
    # ERFOLG —, gibt aber kein Promise und committet nicht. Dreimal passiert,
    # zusammen 13,25 USD, jedes Mal fuer Arbeit, die bereits fertig und gruen
    # war. Der Satz steht hier statt in den Rollen-Briefings, weil er hier
    # JEDE bauende Rolle trifft statt nur eine.
    $SMOKE_ZEILE = @"
Smoke-Test ausführen: $stufe$stufeHinweis — muss grün sein.
   $dauerSatz
   Führe ihn im VORDERGRUND aus und warte auf seine Ausgabe. Starte ihn
   NIEMALS als Hintergrund-Task oder Monitor und plane keinen Wakeup darauf:
   Diese Sitzung ist headless — die CLI hält sie nach deiner Antwort bis zu
   zehn Minuten für den Task offen, stoppt ihn dann und weckt dich mit seiner
   Meldung: Die Zeit ist verloren, oft auch das Ergebnis (Kit-BL-265, Kit-BL-337).
   Er darf dafür bis zu $TEAM_SMOKE_TEST_TIMEOUT Sekunden brauchen: Erhöhe das
   Zeitlimit deines Werkzeugs entsprechend, soweit es das zulässt,
   statt in den Hintergrund auszuweichen — viele Werkzeuge erwarten MILLISEKUNDEN, das
   wären ${TEAM_SMOKE_TEST_TIMEOUT}000 (Kit-BL-258). $zweiHinten
   Läuft er länger als diese Frist, ist das ein Befund für den Menschen —
   melde ihn, weiche nicht aus.
   War der Baum schon VOR deiner Arbeit rot, hänge eine Zeile
   '<ISO-Zeit> | <deine Rolle> | <Namen der roten Tests>' an
   $TEAM_GATE_DATEI an (Kit-BL-256). Dein Auftrag scheitert daran NICHT — aber
   ohne diese Zeile meldet sich der Lauf am Ende als fertig, während das Gate
   aus ist. Ist der Baum am Ende grün, lösche die Datei wieder.
"@.TrimEnd()
    # BL-207: Frank bekommt NUR diesen Nachsatz, nicht SMOKE_ZEILE — und er
    # faehrt den Smoke-Test oefter als Ralph. Im Feld endeten 10 von 28
    # Frank-Laeufen ohne Promise, bei 9 davon stand das Warten auf einen
    # Hintergrundlauf woertlich im Log-Feld `result` (10,7249 USD an EINEM
    # Tag). Bei ihm kostet der vierte Ausgang zusaetzlich einen
    # Fehlversuch (.frank-attempts) und eskaliert ab dem dritten an Axel —
    # das teure Modell wird also fuer einen Formfehler gerufen. Deshalb
    # steht die Auflage hier ausgeschrieben statt nur bei Ralph.
    $SMOKE_SUFFIX = " Smoke-Test grün: $stufe$stufeHinweis. $dauerSatz Führe ihn im VORDERGRUND aus und warte auf seine Ausgabe — er darf bis zu $TEAM_SMOKE_TEST_TIMEOUT Sekunden brauchen, erhöhe das Zeitlimit deines Werkzeugs entsprechend, soweit es das zulässt (viele Werkzeuge erwarten MILLISEKUNDEN — das wären ${TEAM_SMOKE_TEST_TIMEOUT}000, Kit-BL-258). $zweiHinten NIEMALS als Hintergrund-Task, als Monitor oder mit einem Wakeup darauf (Kit-BL-265): Diese Sitzung ist headless: Die CLI hält sie danach bis zu zehn Minuten für den Task offen und stoppt ihn dann — die Zeit ist verloren, und der Lauf endet oft als Erfolg ohne Quittung (Kit-BL-41, Kit-BL-337). War die Suite schon VOR deinem Fix rot, brich nicht ab: Miss beide Staende und belege, dass durch DEINEN Fix kein NEUER Fehlschlag entsteht (Kit-BL-205) — und haenge die Zeile '<ISO-Zeit> | frank | <Namen der roten Tests>' an $TEAM_GATE_DATEI an, sonst meldet sich der Lauf am Ende als fertig, waehrend das Gate aus ist (Kit-BL-256). Ist der Baum am Ende gruen, loesche die Datei wieder."
} else {
    $SMOKE_ZEILE = "(Kein Smoke-Test konfiguriert — Schritt entfällt. Das Team arbeitet ohne Sicherheitsnetz; TEAM_SMOKE_TEST in team.config.ps1 nachtragen.)"
    $SMOKE_SUFFIX = ""
}
# BL-300: Das Gepruefte muss das Gebaute sein (siehe lib.sh).
if ($TEAM_ZIELSTAND_PRUEFUNG) {
    $zielstand = "Zielstand-Prüfung nach jeder Änderung an baubarem Code: $TEAM_ZIELSTAND_PRUEFUNG — sie prüft, ob das, woran geprüft wird (Gerät, Emulator, installierte Fassung), der Stand ist, den du eben gebaut hast. Rot heißt: Das Geprüfte ist nicht das Gebaute — bring den Stand aufs Ziel und prüfe erneut (Kit-BL-300)."
    $SMOKE_ZEILE = @"
$SMOKE_ZEILE
   $zielstand
"@
    $SMOKE_SUFFIX = "$SMOKE_SUFFIX $zielstand"
}
# BL-325: Was ein Programm erst im LAUF zeigt, belegt das Log (siehe lib.sh).
if ($TEAM_LAUFZEIT_BELEG) {
    $laufzeit = "Laufzeit-Belege (Kit-BL-325): Was dieses Programm tut, zeigt sich erst im Lauf; seine Belege stehen in: $TEAM_LAUFZEIT_BELEG. Baust oder fixt du Laufzeitverhalten, schreib an jedem Entscheidungspunkt eine kurze Logzeile mit festem Präfix und wenigen Werten und liefere die Auswerteregel mit, die sie liest — geprüft an einer Testdatei im ECHTEN Logformat und mit einer Mutation, die sie rot macht. Ein Fix an Laufzeitverhalten bringt die Logzeile mit, an der der nächste Lauf ihn belegt. Ändert dein Fix, was im Log steht oder wann es steht, zieh die Auswerteregel im selben Commit nach — auch wenn der Fund sie nicht nennt (Kit-BL-375). Was nur ein Mensch sehen kann (Look and Feel), meldest du als Frage an ihn, nicht als erledigt."
    # BL-375: Wo die Regel liegt, steht dabei (siehe lib.sh).
    if ($TEAM_LAUFZEIT_AUSWERTUNG) { $laufzeit = "$laufzeit Die Auswerteregel liegt in: $TEAM_LAUFZEIT_AUSWERTUNG." }
    $SMOKE_ZEILE = @"
$SMOKE_ZEILE
   $laufzeit
"@
    $SMOKE_SUFFIX = "$SMOKE_SUFFIX $laufzeit"
}
$script:SMOKE_ZEILE = $SMOKE_ZEILE
$script:SMOKE_SUFFIX = $SMOKE_SUFFIX
}
team_smoke_bausteine

function team_smoke_auffrischen {
    # Ist (noch) kein Smoke-Test bekannt, liest es TEAM_SMOKE_TEST frisch aus
    # team.config.ps1 — in einem eigenen Gueltigkeitsbereich, damit kein
    # anderer Wert dieses Laufs angefasst wird — und baut die Zeilen neu,
    # sobald einer eingetragen ist (BL-283). Ein schon bekannter Wert bleibt:
    # Ein Lauf wechselt ein laufendes Sicherheitsnetz nicht still aus.
    # BL-360 (3): Mit bekanntem Wert baut es die Zeilen trotzdem neu — fuer die
    # Dauer des letzten Laufs, die jede Stufe frisch sehen soll (siehe lib.sh).
    if ($script:TEAM_SMOKE_TEST) { team_smoke_bausteine; return }
    $konf = Join-Path (Split-Path -Parent $PSScriptRoot) 'team.config.ps1'
    if (-not (Test-Path -LiteralPath $konf)) { return }
    $neu = & {
        $TEAM_SMOKE_TEST = ''
        try { . $konf *> $null } catch { }
        $TEAM_SMOKE_TEST
    }
    if (-not $neu) { return }
    $script:TEAM_SMOKE_TEST = $neu
    team_smoke_bausteine
    [Console]::Error.WriteLine("[team-lib] Smoke-Test seit dieser Stufe konfiguriert: $neu — die folgenden Stufen bauen mit ihm (Kit-BL-283).")
}

function team_allowed_tools {
    # Werkzeug-Allowlist fuer Guard-Linie 2. Axel bekommt NUR den Plan-Ordner,
    # das Red Team zusaetzlich den Test-Ordner.
    #
    # BL-292: Jede Schreibregel steht zusaetzlich ABSOLUT da. Die CLI loest
    # eine relative Regel gegen das AKTUELLE Arbeitsverzeichnis der Shell auf —
    # nach einem erlaubten `cd <Unterordner>` lehnte sie im Feld jeden
    # Schreibversuch nach plans/ und tests/ ab, und vier Funde standen nur
    # noch im `result`. Absolut heisst `//c/Users/.../plans/**`: kleiner
    # Laufwerksbuchstabe, Schraegstriche — die Form, die im Feld trug, und
    # dieselbe, die die bash-Bahn unter Git Bash aus `pwd` bekommt. Ein
    # Leerzeichen im Projektpfad zerlegte die leerzeichengetrennte Liste —
    # dann bleibt es bei der relativen Form, mit einer Meldung statt still.
    param([string]$Rolle)
    $befehle = @("${TEAM_BEUTEBUCH_TOOL}:*", 'git log:*', 'git diff:*', 'git show:*')
    if ($TEAM_SMOKE_TEST) { $befehle += $TEAM_SMOKE_TEST }
    # BL-232/BL-273: der schnelle Stufen-Befehl und der Zwei-Schritt-Weg.
    if ($TEAM_SMOKE_TEST_SCHNELL) { $befehle += $TEAM_SMOKE_TEST_SCHNELL }
    if ($TEAM_SMOKE_TEST) {
        $py = @(($TEAM_KOSTEN_TOOL -split ' ') | Where-Object { $_ })[0]
        if (-not $py) { $py = 'python' }
        # BL-707: nur die zwei Befehle des Projekts und das Warten — `start
        # --befehl` fuehrt aus, was dahinter steht (siehe lib.sh).
        $py = "$py team/tools/smoke_warten.py"
        $befehle += @("${py} warten:*", "${py} start", "${py} start --befehl `"$TEAM_SMOKE_TEST`"")
        if ($TEAM_SMOKE_TEST_SCHNELL) { $befehle += "${py} start --befehl `"$TEAM_SMOKE_TEST_SCHNELL`"" }
    }
    # BL-319: Jede Freigabe gilt fuer BEIDE Shell-Werkzeuge der CLI — siehe
    # lib.sh. Unter Windows liegt einer Rolle das PowerShell-Werkzeug naeher
    # als Bash, und eine Bash-Regel deckt es nicht.
    $basis = 'Read Grep Glob ' +
             (@($befehle | ForEach-Object { "Bash($_)" }) -join ' ') + ' ' +
             (@($befehle | ForEach-Object { "PowerShell($_)" }) -join ' ')
    $wurzel = (Get-Location).ProviderPath -replace '\\', '/'
    if ($wurzel -match '^([A-Za-z]):/(.*)$') {
        $wurzel = "$($Matches[1].ToLowerInvariant())/$($Matches[2])"
    } else {
        $wurzel = $wurzel.TrimStart('/')
    }
    $wurzel = $wurzel.TrimEnd('/')
    if ($wurzel.Contains(' ')) {
        [Console]::Error.WriteLine("[team-lib] WARNUNG: Der Projektpfad enthält ein Leerzeichen — die Schreibregeln gelten nur relativ. Wechselt eine Rolle mit cd in einen Unterordner, lehnt die CLI ihre Schreibversuche ab (Kit-BL-292).")
        $wurzel = ''
    }
    $regeln = {
        param([string]$Ordner)
        $o = $Ordner.TrimEnd('/')
        $r = "Edit($o/**) Write($o/**)"
        if ($wurzel) { $r = "$r Edit(//$wurzel/$o/**) Write(//$wurzel/$o/**)" }
        return $r
    }
    $plan = & $regeln $TEAM_PLAN_ORDNER
    if ($Rolle -eq 'axel') { return "$basis $plan" }
    return "$basis $plan $(& $regeln $TEAM_TEST_ORDNER)"
}

# --- Modelle ------------------------------------------------------------------
# Loop-Rollen (Ralph, Harry, Marv, Frank): guenstiges Modell.
# Axel & Der Architekt: starkes Modell.
$TEAM_MODEL_LOOP = Team-Default 'TEAM_MODEL_LOOP' 'sonnet'
$TEAM_MODEL_STRONG = Team-Default 'TEAM_MODEL_STRONG' 'opus'

# --- Budget -------------------------------------------------------------------
# BL-286: bis hierher 5/10 — angehoben auf Entscheid des Owners.
$TEAM_ROLE_BUDGET_USD = Team-Default 'TEAM_ROLE_BUDGET_USD' '20'
$TEAM_ROLE_HARDCAP_USD = Team-Default 'TEAM_ROLE_HARDCAP_USD' '40'
# BL-297: team_budget_check prueft den Hard-Cap nur, wenn er UEBER dem
# Soft-Cap liegt. Hebt ein Projekt nur den Soft-Cap (der dokumentierte Weg),
# greift Franks und Axels harter Abbruch nie mehr — und nichts sagte es.
try {
    if ([double]$TEAM_ROLE_HARDCAP_USD -le [double]$TEAM_ROLE_BUDGET_USD) {
        [Console]::Error.WriteLine("[team-lib] WARNUNG: TEAM_ROLE_HARDCAP_USD ($TEAM_ROLE_HARDCAP_USD) liegt nicht über TEAM_ROLE_BUDGET_USD ($TEAM_ROLE_BUDGET_USD) — Frank und Axel haben damit KEINEN harten Abbruch mehr (Kit-BL-297). Wer den Soft-Cap hebt, hebt den Hard-Cap mit.")
    }
} catch { }

# --- Auth ---------------------------------------------------------------------
function Team-CfgDir {
    # Unter Windows %APPDATA%\claude-team, sonst ~/.config/claude-team — dort
    # liegt die Ablage der Bash-Bahn, und eine Maschine hat EINE
    # Auth-Konfiguration, nicht zwei.
    if ($env:APPDATA) { return (Join-Path $env:APPDATA 'claude-team') }
    return (Join-Path $HOME '.config/claude-team')
}

function team_auth_mode_effektiv {
    <#
      Loest NUR den Modus auf (Env AUTH_MODE -> auth-mode-Datei ->
      Rollen-Default) und gibt ihn aus. KEINE Seiteneffekte. Erlaubt
      Orchestratoren, den effektiven Modus zu pruefen, ohne die
      Prozess-Umgebung anzufassen.
    #>
    param([string]$RollenDefault = 'api')
    if ($env:AUTH_MODE) { Write-Output $env:AUTH_MODE; return }
    $cfg = Join-Path (Team-CfgDir) 'auth-mode'
    if (Test-Path $cfg) {
        $wert = (Get-Content -TotalCount 1 -LiteralPath $cfg) -replace '\s', ''
        if ($wert) { Write-Output $wert; return }
    }
    Write-Output $RollenDefault
}

function team_warnung_abo_key {
    <#
      Warnt EINMAL pro Prozessbaum, wenn im Abo-Modus ein ANTHROPIC_API_KEY in
      der Umgebung liegt (das Abo-first-Design still aushebelt). Idempotent
      ueber TEAM_ABO_KEY_WARNUNG_GEZEIGT.
    #>
    if (-not $env:ANTHROPIC_API_KEY) { return $true }
    if ($env:TEAM_ABO_KEY_WARNUNG -eq '0') { return $true }
    if ($env:TEAM_ABO_KEY_WARNUNG_GEZEIGT -eq '1') { return $true }

    if ($env:TEAM_KEY_AUS_FALLBACK -eq '1') {
        # BL-48 (Feld K29/136): Der Key stammt NICHT aus der Umgebung des
        # Menschen, sondern aus einem API-Fallback derselben Prozesskette. Die
        # Profil-Empfehlung zeigte dann auf eine Datei, in der nichts steht,
        # und beschrieb eine Ursache, die nicht vorlag. Deshalb: eigener Satz —
        # und KEIN Setzen der Gezeigt-Marke. Das eine Warnfenster pro
        # Prozessbaum gehoert dem echten Fall (~13,8 USD Leerlauf ueber API).
        Team-Fehler "Hinweis: ANTHROPIC_API_KEY liegt in der Prozess-Umgebung, gesetzt vom API-Fallback"
        Team-Fehler "  eines vorigen Aufrufs (nicht aus dem Profil). Er wird für diesen Abo-Aufruf"
        Team-Fehler "  unmittelbar entfernt — kein Handlungsbedarf (Kit-BL-48)."
        return $true
    }

    $keyfile = Join-Path (Team-CfgDir) 'api-key'
    Team-Fehler "WARNUNG: AUTH_MODE=abo, aber ANTHROPIC_API_KEY liegt in der Prozess-Umgebung —"
    Team-Fehler "  die Claude-CLI kann dann den (teuren) API-Weg dem Abo vorziehen."
    Team-Fehler "  Empfohlen: den Key aus den Benutzer-Umgebungsvariablen nehmen und stattdessen in"
    Team-Fehler "  $keyfile (nur fuer dich lesbar) ablegen — siehe CLAUDE.md 'Auth-Modi'."
    $env:TEAM_ABO_KEY_WARNUNG_GEZEIGT = '1'
    return $true
}

function team_api_weg_vorhanden {
    <#
      BL-174: Gibt es ueberhaupt einen API-Schluessel? Reine ABFRAGE, ohne
      etwas zu setzen und ohne zu meckern.

      `team_resolve_auth_mode` kann das nicht beantworten: Sie MELDET im
      Fehlerfall, und der Aufrufer hat ihren Rueckgabewert bisher als Abbruch
      gelesen. In einer reinen Abo-Installation ist ein fehlender Schluessel
      aber kein Fehler, sondern der ERWARTETE Zustand — seit dem Entscheid
      "keine Rolle ist fest api" ist das der empfohlene Normalfall.
    #>
    if ($env:ANTHROPIC_API_KEY) { return $true }
    return (Test-Path (Join-Path (Team-CfgDir) 'api-key'))
}

function team_resolve_auth_mode {
    param([string]$RollenDefault = 'api')
    $env:AUTH_MODE = (team_auth_mode_effektiv $RollenDefault)
    $keyfile = Join-Path (Team-CfgDir) 'api-key'

    switch ($env:AUTH_MODE) {
        'api' {
            if (-not $env:ANTHROPIC_API_KEY) {
                if (Test-Path $keyfile) {
                    $env:ANTHROPIC_API_KEY = (Get-Content -TotalCount 1 -LiteralPath $keyfile) -replace '\s', ''
                    # BL-48: Merken, dass DIESE Kette den Key gesetzt hat.
                    $env:TEAM_KEY_AUS_FALLBACK = '1'
                } else {
                    Team-Fehler "FEHLER: AUTH_MODE=api, aber weder ANTHROPIC_API_KEY gesetzt noch $keyfile lesbar."
                    return $false
                }
            }
        }
        'abo' {
            team_warnung_abo_key | Out-Null
            # Abo-Abrechnung erzwingen: API-Key aus der Umgebung nehmen.
            $env:ANTHROPIC_API_KEY = $null
        }
        default {
            Team-Fehler "FEHLER: Unbekannter AUTH_MODE '$($env:AUTH_MODE)' (erlaubt: api|abo)."
            return $false
        }
    }
    [Console]::Out.WriteLine("Auth-Modus: $($env:AUTH_MODE)")
    return $true
}

# BL-285 (Beifang): Dieselbe Regel wie auf der bash-Bahn
# (`TEAM_CLAUDE_BIN="${TEAM_CLAUDE_BIN:-claude}"`) — die Konfiguration
# gewinnt, sonst die UMGEBUNG. Ohne diese Zeile las die pwsh-Bahn die Variable
# NUR aus team.config.ps1; fehlte dort die Zeile (eine Konfiguration von vor
# BL-173, oder eine Testablage), ging ein gesetztes $env:TEAM_CLAUDE_BIN
# verloren, und es lief das `claude` aus dem PATH. Gemessen beim Bauen des
# BL-285-Tests: Statt der Attrappe startete dreimal die ECHTE CLI.
$TEAM_CLAUDE_BIN = Team-Default 'TEAM_CLAUDE_BIN' ''

function Team-ClaudeBefehl {
    <#
      R2 aus plans/windows-nativ.md, hier eingeloest: `claude` ist unter Windows
      ein .cmd-Shim, kein Programm. Der Aufrufoperator `&` kommt damit zurecht,
      wenn der Befehl ueber Get-Command aufgeloest wurde; ein roher Aufruf ueber
      System.Diagnostics.Process ohne UseShellExecute nicht.

      Faellt die Aufloesung aus, SIEHT DAS ERGEBNIS AUS WIE EIN AUTH-FEHLER und
      ist keiner — deshalb hier eine eigene, benannte Meldung.

      BL-173: WIE die CLI heisst, entscheidet die MASCHINE — dieselbe Lehre wie
      TEAM_PYTHON (BL-131), und sie wiegt hier schwerer: Claude Code wird
      legitim IDE-GEBUENDELT ausgeliefert (VS Code / VSCodium, Binary unter
      resources/native-binary/claude). Eine Maschine kann eine vollstaendig
      eingerichtete, angemeldete Installation haben, ohne dass `claude` in
      irgendeinem PATH aufloesbar ist. Ein voller Pfad in TEAM_CLAUDE_BIN wird
      deshalb DIREKT genommen, ohne Get-Command.
    #>
    if ($TEAM_CLAUDE_BIN -and ($TEAM_CLAUDE_BIN -match '[\\/]')) {
        if (Test-Path -LiteralPath $TEAM_CLAUDE_BIN -PathType Leaf) {
            return $TEAM_CLAUDE_BIN
        }
        Team-Fehler "FEHLER: TEAM_CLAUDE_BIN zeigt auf '$TEAM_CLAUDE_BIN' — die Datei gibt es nicht."
        Team-Fehler "  Das ist KEIN Auth-Fehler. Pfad in team.config.ps1 pruefen."
        return $null
    }
    $name = if ($TEAM_CLAUDE_BIN) { $TEAM_CLAUDE_BIN } else { 'claude' }
    $cmd = Get-Command $name -ErrorAction SilentlyContinue
    if (-not $cmd) {
        Team-Fehler "FEHLER: '$name' ist ueber PATH nicht auffindbar."
        Team-Fehler "  Das ist KEIN Auth-Fehler — ein API-Schluessel hilft hier nicht."
        Team-Fehler "  Unter Windows ist claude ein .cmd-Shim; nach der Installation"
        Team-Fehler "  braucht es eine NEUE Sitzung, damit PATH greift."
        Team-Fehler "  Ist Claude Code als IDE-Erweiterung installiert, liegt die"
        Team-Fehler "  Binaerdatei unter <erweiterung>/resources/native-binary/ und nicht"
        Team-Fehler "  im PATH — dann den vollen Pfad als TEAM_CLAUDE_BIN in"
        Team-Fehler "  team.config.ps1 eintragen."
        return $null
    }
    return $cmd.Source
}

# --- 429-Konfiguration --------------------------------------------------------
$TEAM_429_MAX_RETRIES = Team-Default 'TEAM_429_MAX_RETRIES' '2'
$TEAM_429_MAX_WARTEN = Team-Default 'TEAM_429_MAX_WARTEN' '1800'
$TEAM_429_PUFFER = Team-Default 'TEAM_429_PUFFER' '30'

function Team-429Int {
    <#
      Erzwingt eine reine, nicht-negative Ganzzahl. In Bash ist das ein Riegel
      gegen Command-Injection (HM-17): "$(befehl)" wuerde in einer
      Arithmetik-Expansion ausgefuehrt. PowerShell rechnet nicht so, aber der
      ZWEITE Grund gilt unveraendert: Ein nicht-numerischer Wert liesse den
      TEAM_429_MAX_WARTEN-Deckel fail-open statt fail-safe wirkungslos werden.
    #>
    param([string]$Name, [string]$Wert, [int]$Default)
    if ($Wert -match '^\d+$') { return [int]$Wert }
    Team-Fehler "[team_claude] Ungültiger Wert für $Name=`"$Wert`" (muss eine nicht-negative Ganzzahl sein) — falle auf Default $Default zurück."
    return $Default
}
$TEAM_429_MAX_RETRIES = Team-429Int 'TEAM_429_MAX_RETRIES' $TEAM_429_MAX_RETRIES 2
$TEAM_429_MAX_WARTEN = Team-429Int 'TEAM_429_MAX_WARTEN' $TEAM_429_MAX_WARTEN 1800
$TEAM_429_PUFFER = Team-429Int 'TEAM_429_PUFFER' $TEAM_429_PUFFER 30

function team_429_sleep {
    # TEAM_DRY_RUN=1 oder TEAM_429_SKIP_SLEEP=1 ueberspringen das echte Warten —
    # ein Test darf niemals real bis zu 30 Minuten blockieren.
    param([int]$Sekunden)
    if ($env:TEAM_DRY_RUN -eq '1' -or $env:TEAM_429_SKIP_SLEEP -eq '1') {
        Team-Fehler "[429] (Test) sleep ${Sekunden}s übersprungen."
        return $true
    }
    Start-Sleep -Seconds $Sekunden
    return $true
}

# --- Ergebnis-Pruefung --------------------------------------------------------
function team_result_is_error {
    # $true, wenn die JSON-Ausgabe einen Fehler meldet ODER gar nicht lesbar
    # ist — dann greift z. B. Ralphs API-Fallback.
    param([string]$Datei)
    $daten = Team-JsonLesen $Datei
    if ($null -eq $daten) { return $true }
    if ($daten.PSObject.Properties.Name -contains 'is_error' -and $daten.is_error) { return $true }
    return $false
}

function team_bewerte_ergebnis {
    <#
      HM-33: Der reine Prozess-Exit-Code der CLI darf ein geschriebenes
      Erfolgs-JSON (is_error:false) nicht ueberstimmen — die CLI endet bei
      gesetztem Key mit einer reinen "connectors disabled"-Warnung und Exit != 0,
      obwohl das Ergebnis inhaltlich erfolgreich ist. Das geschriebene JSON ist
      die letzte Instanz.

      BL-337 (Entscheid des Owners): Eine SPAETE Fehlerantwort nach einem
      Ergebnis mit Promise loest keinen Fallback aus — die Arbeit war schon
      quittiert, der API-Fallback baute sie ein zweites Mal (siehe lib.sh).
    #>
    param([string]$Rolle, [string]$Datei, [int]$CliExit)
    if (team_result_is_error $Datei) {
        if (team_spaete_fehlerantwort $Datei) {
            Team-Fehler "[$Rolle] Späte Fehlerantwort nach einem Ergebnis mit Promise — kein Fallback, gewertet wird das quittierte Ergebnis (Kit-BL-337). Log: $Datei"
            return $true
        }
        return $false
    }
    if ($CliExit -ne 0) {
        Team-Fehler "[$Rolle] CLI-Exit≠0 trotz gültigem Erfolgs-JSON — werte als Erfolg (vermutlich reine CLI-Warnung, siehe HM-33)."
    }
    return $true
}

function team_promise_in {
    # $true, wenn das Ergebnis <promise>TEXT</promise> enthaelt — in
    # IRGENDEINEM Ergebnis der Sitzung (BL-337, Entscheid des Owners; siehe
    # lib.sh). Alle stehen in `team_ergebnisse` (kosten.py normalisieren).
    param([string]$Datei, [string]$Promise)
    $daten = Team-JsonLesen $Datei
    if ($null -eq $daten) { return $false }
    $marke = "<promise>$Promise</promise>"
    $namen = @($daten.PSObject.Properties.Name)
    if ($namen -contains 'result' -and ([string]$daten.result).Contains($marke)) { return $true }
    if ($namen -contains 'team_ergebnisse') {
        foreach ($e in @($daten.team_ergebnisse)) {
            if ($null -ne $e -and @($e.PSObject.Properties.Name) -contains 'result' -and
                ([string]$e.result).Contains($marke)) { return $true }
        }
    }
    return $false
}

function team_spaete_fehlerantwort {
    # BL-337: $true, wenn das LETZTE Ergebnis der Sitzung ein Fehler ist und
    # ein FRUEHERES ein Promise traegt — gleich welches (siehe lib.sh).
    param([string]$Datei)
    $daten = Team-JsonLesen $Datei
    if ($null -eq $daten) { return $false }
    $namen = @($daten.PSObject.Properties.Name)
    if ($namen -notcontains 'team_ergebnisse' -or $namen -notcontains 'is_error' -or -not $daten.is_error) { return $false }
    $liste = @($daten.team_ergebnisse)
    if ($liste.Count -lt 2) { return $false }
    foreach ($e in $liste[0..($liste.Count - 2)]) {
        if ($null -eq $e -or @($e.PSObject.Properties.Name) -notcontains 'result') { continue }
        if ([regex]::IsMatch([string]$e.result, '<promise>[^<>]+</promise>')) { return $true }
    }
    return $false
}

function team_plan_erlaubt_uebersprung {
    # BL-255: $true, wenn der PLAN die zweite Quittungsform fuer genau diese
    # Stufe ausschreibt.
    #
    # WARUM ES DIE ZWEITE QUITTUNGSFORM GIBT. Eine Stufe mit im Plan
    # ausgeschriebener ABBRUCHBEDINGUNG trat im Feld ein: Die Rolle hat
    # gemessen, die Konfiguration unangetastet gelassen, den Befund
    # eingetragen, committet - und REGELKONFORM kein Promise gegeben, weil die
    # Stufe nicht abgeschlossen, sondern abgebrochen wurde. Fuer diese Lage gab
    # es keine Vokabel: Es gab Promise oder kein Promise, und *kein Promise*
    # ist mit dem teuersten Bericht des Werkzeugs belegt (BL-41, Exit 43).
    #
    # Dies ist der Riegel (a) gegen ein Schlupfloch: Die Vokabel gilt nur dort,
    # wo der Architekt die Abbruchbedingung vorher hingeschrieben hat. Geprueft
    # wird die Zeichenkette selbst - sie traegt die Stufennummer, kann also
    # nicht aus dem Block einer anderen Stufe stammen.
    param([int]$Stufe, [string]$Plan)
    if (-not $Plan) { $Plan = team_plan_datei }
    if (-not $Plan -or -not (Test-Path $Plan)) { return $false }
    $text = Get-Content -Raw -Encoding utf8 $Plan
    return $text.Contains("STUFE_${Stufe}_UEBERSPRUNGEN")
}

function team_result_auszug {
    # Der Anfang des `result`-Feldes, in einer Zeile. BL-301: Dort sagt eine
    # Rolle, die nichts gebaut hat, meist selbst warum — im Feld stand die
    # richtige Antwort nur im Log, und die Konsole zeigte daneben einen
    # falschen Rat.
    param([string]$Log)
    try { $r = (Get-Content -Raw -Encoding utf8 $Log | ConvertFrom-Json).result } catch { return '' }
    if (-not $r) { return '' }
    $r = (($r -split '\s+') | Where-Object { $_ }) -join ' '
    if ($r.Length -gt 700) { return $r.Substring(0, 700) + ' …' }
    return $r
}

function team_plan_stufen {
    # Die Nummern, fuer die der Plan einen Block `## Stufe N` hat —
    # aufsteigend; leer, wenn er keinen hat.
    #
    # BL-301: Eine Stufennummer ohne Block ist keine baubare Aufgabe, und das
    # steht VOR dem ersten Token fest. Im Feld zeigte .ralph-state nach einem
    # Closeout versehentlich auf 17, der Plan kannte nur 28-33; Ralph startete
    # trotzdem einen bezahlten Aufruf, und die Selbstpruefung empfahl danach
    # `echo 18 > .ralph-state`. Ebene 2-4 und ein Titel hinter der Nummer sind
    # erlaubt; ein Plan ganz ohne solche Bloecke liefert LEER, und dann prueft
    # der Aufrufer nicht (ein fremdes Format ist kein Befund).
    param([string]$Plan)
    if (-not $Plan) { $Plan = team_plan_datei }
    if (-not $Plan -or -not (Test-Path $Plan)) { return @() }
    $text = Get-Content -Raw -Encoding utf8 $Plan
    $nummern = foreach ($m in [regex]::Matches($text, '(?m)^#{2,4}[ \t]*Stufe[ \t]+(\d+)(?!\d)')) {
        [int]$m.Groups[1].Value
    }
    return @($nummern | Sort-Object -Unique)
}


function team_gate_rot_seit {
    # Erste Zeile der Gate-Datei, sonst nichts. Gelesen wird an genau einer
    # Stelle - der Aufrufer entscheidet, was er damit tut.
    if (-not (Test-Path $TEAM_GATE_DATEI)) { return }
    $zeilen = @(Get-Content -Encoding utf8 $TEAM_GATE_DATEI |
                Where-Object { $_.Trim() })
    if ($zeilen.Count -eq 0) { return }
    Write-Output $zeilen[0]
}

function team_result_meldet_erfolg {
    # $true, wenn das Log sich selbst fuer erfolgreich erklaert (lesbar,
    # is_error falsch UND subtype "success" — beides muss zutreffen, sonst
    # waere jedes lesbare Log ohne is_error-Feld schon ein "Erfolg").
    param([string]$Datei)
    $daten = Team-JsonLesen $Datei
    if ($null -eq $daten) { return $false }
    if ($daten.PSObject.Properties.Name -contains 'is_error' -and $daten.is_error) { return $false }
    return ($daten.subtype -eq 'success')
}

# --- Session-Limit (429) ------------------------------------------------------
# BL-32: Minuten OPTIONAL — die CLI schreibt bei vollen Stunden nur "resets 3pm"
# ohne ":00" (echter Vorfall, stufe-49-20260712-134536.json). Ohne diese
# Optionalitaet wurde ein Doppel-429 faelschlich als harter Fehler gewertet und
# die Auto-Warte-/Retry-Logik uebersprungen.
#
# HM-21: VOLLSTAENDIGER Abgleich, keine Teilstring-Suche. Ein Claude-generierter
# Erklaertext, der die CLI-Meldung woertlich zitiert, hat immer zusaetzliche
# Woerter davor/danach und besteht den Abgleich deshalb nicht.
$TEAM_429_MUSTER = "you.ve hit your session limit\s*[·\-–:]\s*resets\s+\d{1,2}(:\d{2})?\s*[ap]m(\s*\([^)]*\))?\.?"

function team_result_is_429 {
    param([string]$Datei)
    $daten = Team-JsonLesen $Datei
    if ($null -eq $daten) { return $false }
    if ($daten.PSObject.Properties.Name -contains 'api_error_status' -and
        $daten.api_error_status -eq 429) { return $true }
    $text = ([string]$daten.result).Trim()
    return [regex]::IsMatch($text, "^(?:$TEAM_429_MUSTER)$",
        [System.Text.RegularExpressions.RegexOptions]::IgnoreCase)
}

function team_429_reset_epoch {
    <#
      Liest die Reset-Uhrzeit aus dem freien Ergebnistext ("resets HH:MMpm",
      12h-Format, lokale Zeitzone) und gibt einen Epoch-Zeitpunkt in der Zukunft
      aus. Liegt die Uhrzeit heute schon in der Vergangenheit, gilt sie fuer
      morgen (Reset ueber Mitternacht). Kein/unlesbares Datum -> keine Ausgabe.

      HM-22: durchsucht NUR das Feld "result" und verlangt Wortgrenzen — sonst
      liefert ein Doku-Zitat an anderer Stelle einen falschen Zeitpunkt.
    #>
    param([string]$Datei)
    $daten = Team-JsonLesen $Datei
    if ($null -eq $daten) { return }
    $text = [string]$daten.result
    $m = [regex]::Match($text, '\bresets\s+(\d{1,2})(?::(\d{2}))?\s*([ap]m)\b',
         [System.Text.RegularExpressions.RegexOptions]::IgnoreCase)
    if (-not $m.Success) { return }

    $stunde = [int]$m.Groups[1].Value % 12
    if ($m.Groups[3].Value.ToLower() -eq 'pm') { $stunde += 12 }
    $minute = 0
    if ($m.Groups[2].Success) { $minute = [int]$m.Groups[2].Value }
    if ($minute -gt 59) { return }

    $jetzt = Get-Date
    $reset = Get-Date -Year $jetzt.Year -Month $jetzt.Month -Day $jetzt.Day `
                      -Hour $stunde -Minute $minute -Second 0 -Millisecond 0
    if ($reset -le $jetzt) { $reset = $reset.AddDays(1) }
    Write-Output ([DateTimeOffset]::new($reset).ToUnixTimeSeconds())
}

# --- Verworfener Versuch (BL-46) ----------------------------------------------
function team_versuch_sichern {
    <#
      BL-46 (Feld K29/135): Ein gescheiterter Abo-Anlauf hinterliess ein Log von
      0 Byte — nach 47 Minuten Laufzeit. Eine Quittung ueber null ist von "hat
      nichts gekostet" nicht zu unterscheiden: Die Summe addierte still 0.0000,
      der Pro-Stufe-Deckel bekam auf diese Haelfte keinen Griff, und die Stufe
      erschien als die BILLIGSTE der Kaskade, obwohl sie als teuerste angesetzt
      war.

      Deshalb ein ERSATZZETTEL mit dem, was belegbar ist — Dauer und die
      ausdrueckliche Aussage "Kosten unbekannt". NICHT geschaetzt: Der Zettel
      behauptet keine Zahl, er macht die Luecke sichtbar. is_error bleibt
      gesetzt, damit der bestehende Fehlerpfad unveraendert greift.

      $true, wenn ein Zettel geschrieben wurde.
    #>
    param([string]$Rolle, [string]$Datei, [int]$Dauer)
    if ($null -ne (Team-JsonLesen $Datei)) { return $false }
    $zettel = [ordered]@{
        is_error = $true; result = ""; total_cost_usd = $null
        team_versuch = "verworfen"; team_dauer_s = $Dauer
    }
    [System.IO.File]::WriteAllText((Team-Pfad $Datei), ($zettel | ConvertTo-Json -Compress),
        (New-Object System.Text.UTF8Encoding($false)))
    return $true
}

function team_versuch_melden {
    # Die Meldung ist der eigentliche Zweck — im Feld fiel die 0-Byte-Datei nur
    # auf, weil ein Mensch den Ordner ansah (BL-46).
    param([string]$Rolle, [string]$Datei, [long]$StartEpoch)
    $dauer = [int]([DateTimeOffset]::UtcNow.ToUnixTimeSeconds() - $StartEpoch)
    if (team_versuch_sichern $Rolle $Datei $dauer) {
        Team-Fehler "[$Rolle] VERWORFENER VERSUCH: '$Datei' war nach ${dauer}s nicht als JSON lesbar (0 Byte/abgeschnitten)."
        Team-Fehler "  Ersatzzettel geschrieben — die Dauer ist belegt, die Kosten sind UNBEKANNT und werden"
        Team-Fehler "  in keiner Summe geschätzt. Der Aufruf gilt weiter als Fehler (API-Fallback greift)."
    }
    return $true
}

# --- Kosten -------------------------------------------------------------------
function team_summe_cost_usd {
    <#
      Summe von total_cost_usd ueber MEHRERE Logs — die Kosten EINES
      team_claude-Aufrufs inklusive aller gescheiterten Vorversuche.
      Fehlende/kaputte Dateien zaehlen als 0.

      BL-55 (Kaskade 22 Stufe 93): Der Abo-Versuch scheiterte NACH 1.6806 USD,
      der API-Fallback kostete 0.3984 — gemeldet und gegen den Pro-Stufe-Cap
      geprueft wurden nur die 0.3984. Damit war der Cap umgehbar.
    #>
    param([string[]]$Dateien)
    $gesamt = 0.0
    foreach ($p in $Dateien) {
        $daten = Team-JsonLesen $p
        if ($null -eq $daten) { continue }
        $wert = $daten.total_cost_usd
        if ($null -ne $wert) { $gesamt += [double]$wert }
    }
    Write-Output ($gesamt.ToString('F10', [cultureinfo]::InvariantCulture))
}

function team_kein_zug {
    <#
      War in diesem Aufruf ueberhaupt ein Modell am Zug? (BL-228)

      Ein Netzfehler VOR dem ersten Token — Proxy nicht gesetzt,
      VPN-Aussetzer, kurzer Abriss — endet mit `num_turns: 0` und
      `total_cost_usd: 0.0000`: Kein Modell hat den Auftrag je gesehen. Fuer
      die Rolle ist das derselbe Fall wie das Session-Limit (Exit 42, HM-24) —
      kein INHALTLICHER Fehlversuch, sondern gar keiner. Im Feld standen nach
      zwei solchen Aussetzern zwei Fehlversuche gegen einen Fund, den nie ein
      Modell gelesen hatte; nach dreien haette der Fund auf 'an Axel
      uebergeben' gestanden, also auf der teuersten Rolle des Teams.

      WARUM AN DEN ZAHLEN UND NICHT AM FEHLERTEXT: Der Text der CLI ist ihre
      Sache und aendert sich ("Connection refused", "a firewall or proxy may
      be blocking it"); die beiden Zahlen sind der Vertrag. Es ist ausserdem
      die dritte Variante desselben Musters (Session-Limit, unquittierte
      Sitzung, Netzfehler) — ein dritter Textzweig waere genau die Bauform,
      die BL-214 beim Abtragen eng ziehen musste. `0 Turns und 0.0000 USD`
      trifft alle drei und ist maschinell pruefbar.

      BEWEISLAST STATT VERMUTUNG: Verlangt werden BEIDE Zahlen, in JEDEM Log
      dieses Aufrufs (Abo-Versuch, API-Fallback, 429-Retries). Fehlt
      `num_turns` — etwa im Ersatzzettel nach einem abgeschnittenen Log
      (BL-46) — oder fehlt die Datei, sind die Kosten UNBEKANNT, und dann
      bleibt es ein gewoehnlicher Fehlversuch. Die Fehlerrichtung ist gewollt:
      lieber einen Fehlversuch zu viel zaehlen als einen echten verschlucken
      (BL-160).
    #>
    # ValueFromRemainingArguments, nicht ein blankes [string[]]: Sonst bindet
    # PowerShell nur das ERSTE positionale Argument, und `team_kein_zug a b`
    # spraeche ueber a allein — der Rest landete still in $args. Die
    # Doppelbahn hat genau das gemeldet: Auf der bash-Bahn ("$@") war der
    # gemischte Fall rot, auf der pwsh-Bahn gruen. Ein Aufruf mit einem
    # ARRAY (`team_kein_zug $versuchLogs`, so ruft team_claude) bleibt
    # unveraendert moeglich.
    param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Dateien)
    if ($null -eq $Dateien -or @($Dateien).Count -eq 0) { return $false }
    foreach ($p in @($Dateien)) {
        $daten = Team-JsonLesen $p
        if ($null -eq $daten) { return $false }
        if ($null -eq $daten.num_turns -or $null -eq $daten.total_cost_usd) { return $false }
        if ([double]$daten.num_turns -ne 0) { return $false }
        if ([double]$daten.total_cost_usd -ne 0) { return $false }
    }
    return $true
}

function team_extract_cost_usd {
    param([string]$Datei)
    $daten = Team-JsonLesen $Datei
    if ($null -eq $daten -or $null -eq $daten.total_cost_usd) { Write-Output '0'; return }
    Write-Output ([string]$daten.total_cost_usd)
}

# --- Werkzeug-Huellen ---------------------------------------------------------
# Duenne Huellen ueber team/tools/*.py. Sie sind der Grund, warum die
# pwsh-Bahn kein zweiter Zustandscode ist: Ledger und Beutebuch liegen
# hier wie auf der Bash-Bahn in denselben Python-Dateien.

function team_kosten_summe { param([string[]]$Ordner)
    Team-Werkzeug $TEAM_KOSTEN_TOOL (@('summe') + $Ordner) }

function team_kosten_seit { param([string]$Seit, [string[]]$Ordner)
    Team-Werkzeug $TEAM_KOSTEN_TOOL (@('summe', '--since', $Seit) + $Ordner) }

function team_kosten_split { param([string[]]$Ordner)
    Team-Werkzeug $TEAM_KOSTEN_TOOL (@('summe', '--split') + $Ordner) }

function team_ledger_summe { param([string]$Pfad = '.budget-ledger')
    Team-Werkzeug $TEAM_KOSTEN_TOOL @('ledger', $Pfad) }

function team_ledger_domaene { param([string]$Domaene, [string]$Pfad = '.budget-ledger')
    Team-Werkzeug $TEAM_KOSTEN_TOOL @('ledger', $Pfad, '--domaene', $Domaene) }

function team_ledger_split { param([string]$Pfad = '.budget-ledger')
    Team-Werkzeug $TEAM_KOSTEN_TOOL @('ledger', $Pfad, '--split') }

function team_akteur_abschluss {
    <#
      Rollen-agnostischer A1-Abschluss (BL-33) fuer JEDE interaktiv arbeitende
      Rolle. BL-26: Alles nach `repo` sind Schalter des WERKZEUGS (--kaskade,
      --addieren, --ersetzen) und werden UNVERAENDERT durchgereicht. Vorher
      liess der Wrapper sie kommentarlos fallen — im Feld buchte ein Aufruf mit
      `--kaskade vor-23` dadurch auf die falsche Kaskade und ersetzte dort eine
      abgeschlossene Zeile ueber 8,4678 USD. Ein Wrapper, der Schalter still
      verschluckt, ist bei JEDER Erweiterung des Werkzeugs eine neue Falle.
    #>
    param([string]$Rolle, [string]$Auth, [string]$Usd, [string]$Domaene,
          [string]$Notiz = '', [string]$Pfad = '.budget-ledger', [string]$Repo = '.',
          [Parameter(ValueFromRemainingArguments = $true)][string[]]$Weitere = @())
    $argumente = @('akteur-abschluss', '--usd', $Usd, '--domaene', $Domaene,
                   '--rolle', $Rolle, '--auth', $Auth)
    if ($Notiz) { $argumente += @('--notiz', $Notiz) }
    $argumente += @('--pfad', $Pfad, '--repo', $Repo)
    Team-Werkzeug $TEAM_KOSTEN_TOOL ($argumente + $Weitere)
}

# --- Plan und Kaskade ---------------------------------------------------------
function team_plan_datei {
    # Aktive Plan-Datei aus der Zeiger-Datei .ralph-plan. Fehlt sie, ist die
    # Ausgabe leer — der Aufrufer faellt auf seinen Default zurueck (kein
    # Abbruch hier; ralph selbst bricht beim Bau ab).
    if (-not (Test-Path '.ralph-plan')) { return }
    $zeile = Get-Content -TotalCount 1 -LiteralPath '.ralph-plan' -ErrorAction SilentlyContinue
    if ($null -eq $zeile) { return }
    Write-Output ($zeile -replace '\s', '')
}

function team_architekt_kaskade {
    <#
      Nummer der AKTIVEN Kaskade, aus dem Namen der Plan-Datei gelesen
      ("plans/ralph-kaskade-13-…" -> "13"). Leer, wenn keine Nummer erkennbar
      ist (frisches Projekt, benannte Kaskade, fehlende .ralph-plan).

      Diese Fassung reisst den Aufrufer unter keiner Strenge weg: Es gibt
      keine Pipeline, deren Zwischenschritt durchschlagen koennte. Die
      Bash-Bahn hatte hier BL-111 — `| head -1` hielt den Rueckgabewert nur
      gegen `set -e`, nicht gegen `set -o pipefail`; seit dem Fix haelt ihn
      dort `{ … ; } || true` unter jeder Stufe. Beide Bahnen sagen damit
      dasselbe zu, und der Doppelbahn-Test faehrt beide unter voller Strenge.
    #>
    param([string]$PlanDatei = $null)
    if (-not $PlanDatei) { $PlanDatei = (team_plan_datei) }
    if (-not $PlanDatei) { return }
    # BL-209/BL-202: BEIDE Praefixe. Bestandsprojekte heissen
    # `ralph-kaskade-`, kuenftige `team-kaskade-`; beide Formen muessen
    # nebeneinander erkannt werden, sonst schaltet eine Umbenennung diese
    # Ableitung STUMM ab.
    $m = [regex]::Match([string]$PlanDatei, '(?:ralph|team)-kaskade-(\d+)')
    if (-not $m.Success) { return }
    Write-Output $m.Groups[1].Value
}

function team_bau_notiz {
    # Notiztext fuer die ralph-(Bau-)Ledgerzeile, ABGELEITET aus dem Namen der
    # Plandatei statt vom Menschen abgeschrieben (BL-34): Der Mensch denkt beim
    # Abschluss an das Red Team, also stand ueber Ralphs vier Baustufen die
    # Notiz "Harry/Marv-Sweeps + Frank HM-9/HM-10". Zweimal im Feld passiert,
    # beide Male von jemandem, der die Regel kurz vorher zitiert hatte — die
    # Disziplinloesung traegt hier nachweislich nicht.
    param([string]$PlanDatei = $null)
    if (-not $PlanDatei) { $PlanDatei = (team_plan_datei) }
    if (-not $PlanDatei) { return }
    $name = [System.IO.Path]::GetFileNameWithoutExtension($PlanDatei)
    # BL-209/BL-202: BEIDE Praefixe. Bestandsprojekte heissen
    # `ralph-kaskade-`, kuenftige `team-kaskade-`; beide Formen muessen
    # nebeneinander erkannt werden, sonst schaltet eine Umbenennung diese
    # Ableitung STUMM ab.
    $m = [regex]::Match($name, '^(?:ralph|team)-kaskade-(\d+)-?(.*)$')
    if (-not $m.Success) { return }
    $nummer = $m.Groups[1].Value
    $thema = $m.Groups[2].Value
    if ($thema) { Write-Output "K$nummer $thema" } else { Write-Output "K$nummer" }
}

function team_plankopf_wert {
    # Liest eine `<SCHLUESSEL>=<wert>`-Zeile aus dem Kopf einer Plan-Datei.
    # Gemeinsame Ableitung von team_ralph_cap und team_budget_empfehlung —
    # zwei Kopien derselben Ableitung waren schon einmal der eigentliche
    # Befund (BL-151).
    #
    # BL-150: DER PLANKOPF IST MARKDOWN, NICHT KONFIGURATION.
    #
    # Der Anker stand auf '(?m)^\s*' und fing mit '(.*)' den Rest der Zeile.
    # Der Architekt legte den Plankopf aber als `**RALPH_CAP=5**` an — und das
    # ist nicht sein Fehler: Der uebrige Plankopf (`**Plan:**`, `**Stufen:**`,
    # `**Typ:**`) ist durchgehend fett, und sein Briefing verlangte die Zeilen,
    # ohne ein Wort ueber Blank-Pflicht zu sagen. Die fuehrenden Sterne
    # verhinderten den Treffer; selbst bei Treffer waere der Wert '5**'
    # gewesen, also ungueltig.
    #
    # Gefunden im Feld (Feld D) beim ALLERERSTEN Vollautomatik-Start. Das
    # Zeitfenster ist genau ein Plan pro Projekt: Danach wird die Schreibweise
    # vom ersten Plan abgeschrieben und der Fehler ist fuer immer unsichtbar.
    #
    # Geduldet wird die Auszeichnung, nicht der Sonderfall: fuehrende
    # Auszeichnungs- und Aufzaehlungszeichen vor dem Schluessel, nachlaufende
    # hinter dem Wert. Die Werte sind Zahlen, also kann alles davon weg.
    param([string]$Schluessel, [string]$PlanDatei)
    if (-not $PlanDatei -or -not (Test-Path $PlanDatei)) { return }
    $muster = '(?m)^[\s*_`>#+-]*' + [regex]::Escape($Schluessel) + '=(.*)$'
    $m = [regex]::Match([System.IO.File]::ReadAllText((Team-Pfad $PlanDatei)), $muster)
    if (-not $m.Success) { return }
    Write-Output ($m.Groups[1].Value -replace '[\s*_`]', '')
}

function team_ralph_cap {
    param([string]$PlanDatei = $null)
    if (-not $PlanDatei) { $PlanDatei = (team_plan_datei) }
    team_plankopf_wert 'RALPH_CAP' $PlanDatei
}

function team_budget_empfehlung {
    # Liest BUDGET_EMPFEHLUNG_USD aus der Plan-Datei. Fehlt Datei/Zeile, ist die
    # Ausgabe leer — der Aufrufer faellt auf seinen Default zurueck (kein
    # Abbruch, keine Raterei).
    param([string]$PlanDatei = $null)
    if (-not $PlanDatei) { $PlanDatei = (team_plan_datei) }
    team_plankopf_wert 'BUDGET_EMPFEHLUNG_USD' $PlanDatei
}

function team_architekt_schaetzung {
    # A2-Live-Schaetzung der Architekt-Kosten (BL-28) — der Architekt laeuft
    # interaktiv ausserhalb von team_claude und schreibt keine Kosten-JSONs.
    # Ohne bisherigen Ledger-Commit (frisches Repo) ist die Ausgabe 0.0000
    # statt eines Abbruchs.
    $ref = & git log -1 --format=%H -- .budget-ledger 2>$null
    if (-not $ref) { Write-Output '0.0000'; return }
    $wert = Team-Werkzeug $TEAM_KOSTEN_TOOL @('architekt-schaetzung', '--since', $ref) 2>$null
    if ($LASTEXITCODE -ne 0 -or -not $wert) { Write-Output '0.0000'; return }
    Write-Output $wert
}

function team_architekt_stand {
    <#
      "USD<TAB>status" fuer die Architekt-Kosten der AKTIVEN Kaskade.

      HM-46: Die Existenz einer echten Zeile wird ueber die TREFFERANZAHL
      geprueft, nicht ueber einen Wertevergleich der Summe gegen "0.0000" —
      eine echte Zeile mit usd=0.0000 ist am Summenwert allein nicht von
      "keine Zeile vorhanden" zu unterscheiden.
    #>
    param([string]$LedgerPfad = '.budget-ledger', [string]$PlanDatei = $null)
    if (-not $PlanDatei) { $PlanDatei = (team_plan_datei) }
    $kaskade = team_architekt_kaskade $PlanDatei
    if ($kaskade) {
        $anzahl = Team-Werkzeug $TEAM_KOSTEN_TOOL @('ledger', $LedgerPfad,
                  '--rolle', 'architekt', '--kaskade', $kaskade, '--anzahl') 2>$null
        if ($anzahl -match '^\d+$' -and [int]$anzahl -gt 0) {
            $echt = Team-Werkzeug $TEAM_KOSTEN_TOOL @('ledger', $LedgerPfad,
                    '--rolle', 'architekt', '--kaskade', $kaskade) 2>$null
            Write-Output "$echt`techt"
            return
        }
    }
    # BL-141: siehe lib.sh — der Wert ist ein Churn-Proxy, keine Messung.
    Write-Output "$(team_architekt_schaetzung)`tChurn-Proxy"
}

function team_kontostand_gesamt {
    # Kumulierter Kontostand = historische Ledger-Basis + aktuelle lokale Logs.
    $basis = [double](team_ledger_summe)
    $split = (team_kosten_split @('.ralph-logs', '.team-logs')) -split "`t"
    $abo = 0.0; $api = 0.0
    if ($split.Count -ge 1 -and $split[0]) { $abo = [double]$split[0] }
    if ($split.Count -ge 2 -and $split[1]) { $api = [double]$split[1] }
    Write-Output (($basis + $abo + $api).ToString('F4', [cultureinfo]::InvariantCulture))
}

function team_logs_archivieren {
    # Manuelles Werkzeug fuer Sonderfaelle. BL-4/2026-08-01: Der regulaere Weg
    # laeuft NICHT mehr hierueber — die kosten.py-Verben archivieren INTERN, im
    # selben Prozess und auf demselben Snapshot, mit dem gezaehlt wurde
    # (HM-39: ein Zwei-Schritt-Ablauf aus Zaehlen hier und Archivieren dort war
    # genau der Race). Wer sie aufruft, archiviert OHNE zu ledgern.
    param([string]$Ordner)
    if (-not (Test-Path $Ordner -PathType Container)) { return $true }
    $archiv = Join-Path $Ordner 'archiv'
    New-Item -ItemType Directory -Force -Path $archiv | Out-Null
    Get-ChildItem -LiteralPath $Ordner -Filter '*.json' -File -ErrorAction SilentlyContinue |
        Move-Item -Destination $archiv -Force
    return $true
}

# --- Budget -------------------------------------------------------------------
function team_redteam_auftrag {
    <#
      BL-172: Fokus und Grundauftrag VERKETTEN statt gegeneinander ausspielen.

      Bis hierher gewann ein gesetzter TEAM_REDTEAM_FOCUS und ERSETZTE den
      Grundauftrag. Das kollidiert mit einer normativen Aussage der
      Regeldatei: Der Fokus wird bei JEDER Kaskade gesetzt und hat kein
      Verfallsdatum. Wird er pflichtgemaess immer gesetzt, greift der
      Grundauftrag NIE — `TEAM_REDTEAM_AUFTRAG_*` war strukturell tot.

      Die beiden tragen verschiedene Zeitraeume: Der Grundauftrag traegt, was
      sich NICHT pro Kaskade aendert, der Fokus das, was DIESE Kaskade
      beruehrt. Beides zugleich zu brauchen ist der Normalfall.

      NUR HIER, NICHT BEI DER SCOPE-ZEILE: Der Fokus steuert zwei Dinge, die
      auseinanderfallen — WO geprueft wird (dort ist Ersetzen richtig, ein
      Fokus schneidet den Umfang bewusst zu) und WORAUF geachtet wird (hier;
      dort ist Ersetzen falsch).
    #>
    param([string]$Grundauftrag, [string]$Standard)
    $basis = if ($Grundauftrag) { $Grundauftrag } else { $Standard }
    # BL-325: siehe lib.sh — eine Laufzeitbehauptung ohne Beleg ist ein
    # eigener Fund, gleich, was der Fokus sagt.
    if ($TEAM_LAUFZEIT_BELEG) {
        $basis = $basis + "`n`nLAUFZEIT-BELEGE (Kit-BL-325): Dieses Projekt belegt sein " +
                 "Laufzeitverhalten über $TEAM_LAUFZEIT_BELEG. Eigene Fundklasse: " +
                 "Laufzeitverhalten, das der Code behauptet, ohne dass eine Logzeile es " +
                 "belegt oder eine Auswerteregel sie liest — und eine Auswerteregel, die " +
                 "nur gegen eine nachgeahmte Testdatei geprüft ist statt gegen eine Zeile " +
                 "im echten Format."
    }
    $fokus = [Environment]::GetEnvironmentVariable('TEAM_REDTEAM_FOCUS')
    if ($fokus) {
        return ($basis + "`n`nSCHWERPUNKT DIESER KASKADE (zusaetzlich, nicht " +
                "statt des Obigen): " + $fokus)
    }
    return $basis
}

function team_budget_cap_hinweis {
    <#
      BL-185: Die GEGENRICHTUNG war stumm. Gemeldet wurde nur, wenn eine
      Empfehlung den Deckel ANHEBT — wird sie verworfen, stand die falsche
      Zahl nirgends.

      Im Feld: Der Plan empfahl 34, gefahren wurde mit 26 — dem Wert der
      VORKASKADE, der in derselben interaktiven Sitzung weiterlebte. Folgenlos
      blieb das nur, weil der Lauf unter beiden Deckeln blieb; ein 8 USD zu
      tiefer Deckel bricht mitten in der Fixphase ab und rollt bezahlte Arbeit
      zurueck (BL-32-Muster).

      Der Mensch behaelt den Vorrang — er erfaehrt jetzt nur, dass er ihn
      ausuebt. Der Unterschied der beiden Werte ist ihre LEBENSDAUER:
      BUDGET_EMPFEHLUNG_USD haengt am Plan und altert mit ihm, TEAM_BUDGET_USD
      ist eine Umgebungsvariable ohne Verfallsdatum.

      Leere Ausgabe = nichts zu melden.
    #>
    param([string]$Gefahren, [string]$UserGesetzt, [string]$Empfehlung)
    if (-not $Empfehlung) { return }
    if ($Empfehlung -eq $Gefahren) { return }
    Write-Output "Deckel: Der Plan empfiehlt $Empfehlung USD, gefahren wird mit $Gefahren USD."
    if ($UserGesetzt -eq '1') {
        Write-Output "  Grund: TEAM_BUDGET_USD ist gesetzt und hat Vorrang. Stammt der Wert noch aus einer frueheren Kaskade dieser Sitzung, jetzt korrigieren — die Empfehlung altert mit dem Plan, die Variable nicht."
    } else {
        Write-Output "  Grund: Eine Empfehlung senkt den Deckel nie, sie hebt ihn nur an."
    }
}

function team_resolve_budget_cap {
    # "Nur anheben, nie senken": Hat der Mensch TEAM_BUDGET_USD explizit
    # gesetzt, gewinnt IMMER der aktuelle Wert; sonst gewinnt die Empfehlung,
    # aber nur wenn sie groesser ist.
    param([string]$Aktuell, [string]$UserGesetzt, [string]$Empfehlung)
    if ($UserGesetzt -eq '1') { Write-Output $Aktuell; return }
    if ($Empfehlung) {
        # Ohne Kultur laese ein deutsches Windows "40.00" als 4000: Dort trennt
        # der Punkt die Tausender, und die Empfehlung gewaenne immer.
        $e = 0.0; $a = 0.0
        $art = [System.Globalization.NumberStyles]::Float
        $punkt = [cultureinfo]::InvariantCulture
        if ([double]::TryParse($Empfehlung, $art, $punkt, [ref]$e) -and
            [double]::TryParse($Aktuell, $art, $punkt, [ref]$a)) {
            if ($e -gt $a) { Write-Output $Empfehlung; return }
        }
    }
    Write-Output $Aktuell
}

function team_budget_check {
    <#
      Zwei-Schwellen-Modell (HM-32). ABGESTUFTER Rueckgabewert — Vertrag Punkt 5:
        0 = ok · 1 = Warnschwelle (80 %) · 2 = Soft-Cap · 3 = Hard-Cap

      Die Meldung geht ueber [Console]::Out.WriteLine und NICHT ueber
      Write-Output: Sonst landeten Meldung und Code gemeinsam im Ausgabestrom,
      und der Aufrufer koennte sie nicht trennen. Genau an dieser Stelle kostet
      ein verschluckter Code Geld.
    #>
    param([string]$Kosten, [string]$Soft, [string]$Label, [string]$Hard = '')
    $c = [double]::Parse($Kosten, [cultureinfo]::InvariantCulture)
    $s = [double]::Parse($Soft, [cultureinfo]::InvariantCulture)
    $h = $null
    if ($Hard) { $h = [double]::Parse($Hard, [cultureinfo]::InvariantCulture) }

    if ($null -ne $h -and $h -gt $s -and $c -ge $h) {
        [Console]::Out.WriteLine("HARD-CAP ÜBERSCHRITTEN ($Label): $($c.ToString('F2',[cultureinfo]::InvariantCulture)) USD >= Hard-Cap $($h.ToString('F2',[cultureinfo]::InvariantCulture)) USD — harter Abbruch.")
        return 3
    }
    if ($c -ge $s) {
        [Console]::Out.WriteLine("SOFT-CAP ÜBERSCHRITTEN ($Label): $($c.ToString('F2',[cultureinfo]::InvariantCulture)) USD >= Soft-Cap $($s.ToString('F2',[cultureinfo]::InvariantCulture)) USD.")
        return 2
    }
    if ($c -ge 0.8 * $s) {
        [Console]::Out.WriteLine("WARNSCHWELLE ($Label): $($c.ToString('F2',[cultureinfo]::InvariantCulture)) USD >= 80 % von $($s.ToString('F2',[cultureinfo]::InvariantCulture)) USD — Stakeholder informieren.")
        return 1
    }
    return 0
}

# --- Lock ---------------------------------------------------------------------
$script:TeamLockStrom = $null

# Die beiden Sperrartefakte, beim Namen und greppbar wie in lib.sh. Seit
# BL-190 gibt es ZWEI: Die pwsh-Bahn haelt die DATEI (FileShare::None, vom
# Betriebssystem durchgesetzt), die bash-Bahn ohne `flock` den ORDNER.
$TEAM_LOCK_DATEI = '.team-loop.lock'
$TEAM_LOCK_ORDNER = '.team-loop.lock.d'

function team_pipeline_laeuft {
    <#
      Haelt gerade jemand die Sperre?  0 = ja   1 = nein   2 = UNKLAR

      Gegenstueck zu team_pipeline_laeuft in lib.sh, mit demselben abgestuften
      Rueckgabewert (Aufrufkonvention Punkt 5).

      WARUM ES SIE GIBT (BL-199): Beide Bahnen liegen nach einer Installation
      im SELBEN Arbeitsbaum (BL-126), und die Zusicherung heisst "eine Pipeline
      zur Zeit", nicht "eine je Bahn". Seit BL-190 sperrt die bash-Bahn ohne
      `flock` ueber einen ORDNER — fuer die pwsh-Bahn war der unsichtbar. Der
      Kontostand meldete `idle`, und `install.ps1 --update` legte uncommittete
      Dateien in team/ ab: genau der Schaden, gegen den BL-10 gebaut wurde.

      WARUM NICHT DIE PID AUS DEM ORDNER: Sie ist eine MSYS-PID aus einem
      EIGENEN Prozessraum. Gemessen am 2026-08-27: Git-Bash meldete `$$` =
      15946, `Get-Process -Id 15946` fand zeitgleich nichts. Ein Get-Process
      darauf stufte JEDE gehaltene bash-Sperre als verwaist ein — die
      Zusicherung waere nicht wiederhergestellt, sondern schriftlich
      abgeschafft.

      WAS STATTDESSEN: `winpid`. Die bash-Bahn legt sie seit BL-199 zusaetzlich
      ab, wenn der Wirt eine hat (/proc/<pid>/winpid unter Git for Windows).
      Nachgemessen am 2026-08-28, Hin- und Rueckweg: PowerShell findet den
      Prozess darueber.

      UND WENN SIE FEHLT (aeltere Sperre, Linux-Wirt): 2 — UNKLAR. Weder
      "idle" noch "laeuft" waeren hier eine Messung, beide waeren eine
      Behauptung. Der Aufrufer entscheidet, was Vorsicht bei IHM heisst.
    #>
    param([string]$Wurzel = '.')

    $ordner = Join-Path $Wurzel $TEAM_LOCK_ORDNER
    if (Test-Path -LiteralPath $ordner -PathType Container) {
        $winpid = ''
        $wpDatei = Join-Path $ordner 'winpid'
        if (Test-Path -LiteralPath $wpDatei -PathType Leaf) {
            $winpid = (Get-Content -LiteralPath $wpDatei -Raw -ErrorAction SilentlyContinue)
            if ($winpid) { $winpid = $winpid.Trim() }
        }
        if ($winpid -match '^[0-9]+$') {
            if (Get-Process -Id ([int]$winpid) -ErrorAction SilentlyContinue) { return 0 }
            # Lesbares Merkmal, toter Prozess: verwaist. STILL uebergehen — ein
            # toter Prozess haelt nichts, und eine Meldung nach jedem regulaeren
            # Lauf waere nach BL-14 keine.
        } else {
            return 2
        }
    }

    $datei = Join-Path $Wurzel $TEAM_LOCK_DATEI
    if (Test-Path -LiteralPath $datei -PathType Leaf) {
        try {
            $s = [System.IO.File]::Open($datei, [System.IO.FileMode]::Open,
                 [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None)
            $s.Close()
        } catch { return 0 }
    }
    return 1
}

function team_lock {
    <#
      Eine Pipeline zur Zeit. Laeuft das Skript unterhalb der Vollautomatik
      (TEAM_LOCK_HELD=1), wird nicht erneut gelockt.

      HIER IST DER WINDOWS-ZWEIG BESSER ALS DER BASH-ZWEIG: FileShare::None
      wird vom Betriebssystem DURCHGESETZT. flock ist kooperativ — es wirkt nur,
      solange alle Beteiligten mitspielen, und unter WSL 1 gab es dafuer gar
      keine Zusicherung. Genau diese Problemklasse hat die pwsh-Bahn
      ausgeloest.

      Der Strom bleibt im Modulzustand offen, solange der Prozess laeuft — das
      ist die Sperre. Ihn zu schliessen gibt sie frei (team_unlock).
    #>
    param([string]$Label)
    if ($env:TEAM_LOCK_HELD -eq '1') { return $true }
    try {
        $script:TeamLockStrom = [System.IO.File]::Open('.team-loop.lock',
            [System.IO.FileMode]::OpenOrCreate,
            [System.IO.FileAccess]::ReadWrite,
            [System.IO.FileShare]::None)
    } catch {
        Team-Fehler "[$Label] Eine andere T.E.A.M.-Pipeline läuft bereits (.team-loop.lock) — Abbruch."
        return $false
    }
    $env:TEAM_LOCK_HELD = '1'
    return $true
}

function team_unlock {
    # Gegenstueck zu team_lock. In Bash gibt der Prozessexit den Deskriptor
    # frei; hier ebenso, aber ein ausdruecklicher Weg erspart langlebigen
    # Sitzungen (Tests!) das Warten auf den Prozessexit.
    if ($script:TeamLockStrom) {
        $script:TeamLockStrom.Close()
        $script:TeamLockStrom = $null
    }
    $env:TEAM_LOCK_HELD = $null
    return $true
}

# --- Briefings ----------------------------------------------------------------
function team_briefing {
    # Fallback (Pflicht): fehlt die Datei oder ist sie leer, kommt exakt die
    # alte Zeile zurueck — kein Abbruch, keine Fehlermeldung, damit ein Fehler
    # hier nie einen Lauf lahmlegt.
    #
    # BL-283: Ralphs Briefing traegt den Satz zur Smoke-Test-Grenze, wie ihn
    # der Installer gerendert hat — in einem frischen Projekt also "noch KEIN
    # Smoke-Test ... entfaellt". Baut Stufe 1 ihn, widerspraeche das Briefing
    # bis zum naechsten -Update der Konfiguration im SELBEN Prompt. Deshalb
    # wird der Satz hier zur Laufzeit ersetzt, sobald einer bekannt ist.
    param([string]$Rolle)
    $datei = "team/prompts/rolle-$Rolle.md"
    if ((Test-Path $datei -PathType Leaf) -and (Get-Item $datei).Length -gt 0) {
        $text = [System.IO.File]::ReadAllText((Team-Pfad $datei))
        if ($Rolle -eq 'ralph' -and $TEAM_SMOKE_TEST) {
            $neu = "Der Smoke-Test (``$TEAM_SMOKE_TEST``) muss gruen sein, bevor die Stufe fertig ist."
            $text = [regex]::Replace($text,
                'Fuer dieses Projekt ist noch KEIN Smoke-Test konfiguriert\.[^\r\n]*',
                [System.Text.RegularExpressions.MatchEvaluator] { param($m) $neu })
        }
        Write-Output $text
    } else {
        Write-Output "Rolle siehe CLAUDE.md — lies sie zuerst."
    }
}

# --- Read-Only-Guard (Linie 3 — deterministisch, CHIRURGISCH) -----------------
# Laufzeitartefakte, die die SHELL um den Rollenaufruf herum schreibt — nicht
# die Rolle. BL-24 macht diese Liste zur Pflicht statt zur Kosmetik: Seit der
# Rollback Verzeichnisse wirklich entfernen kann, wuerde er hier die Kostenlogs
# DES LAUFENDEN AUFRUFS loeschen — ein selbstverschuldeter BL-4, ausgeloest
# ausgerechnet vom Waechter.
#
# BL-269: Zwei Dateien fehlten hier, beide mit eigenem Schaden. Die Gate-Datei
# (BL-256) raeumte Franks Rollback mit weg — danach meldete sich der Lauf als
# fertig, waehrend das Gate aus war. `.ralph-uebersprungen` (BL-255) blockierte
# den ZWEITEN planmaessigen Uebersprung an Ralphs eigenem Sauberkeits-Riegel.
# Die Gate-Datei ist konfigurierbar, also steht hier ihr Name, nicht der
# Default. Welche Datei hierher gehoert, haelt
# test_bl269_laufzeitartefakte_an_allen_stellen.py gegen das gitignore-Fragment
# und gegen die Namen, die der Code schreibt.
# BL-432 (Welle S19): Python legt __pycache__/ neben jedes Modul, das es laedt, auch neben
# Tests. Im Feld lag nach einem pytest des Beraters tests/__pycache__/ im Baum: Die
# Startpruefung warnte, und Schritt 2 der Sequenz hielt vor dem Loop. Kein Werk einer
# Rolle, darum zaehlt es wie die Zustandsdateien nicht als Arbeit, in jedem Ordner.
$TEAM_GUARD_LAUFZEIT = '^(\.team-logs/|\.ralph-logs/|\.team-protokolle/|\.team-loop\.lock$|\.team-loop\.lock\.d/|\.ralph-state$|\.harry-state$|\.marv-state$|\.vollautomatik-state$|\.ralph-uebersprungen$|\.frank-attempts$|\.team-focus-[a-z]+$|\.budget-ledger\.lock$|([^/]+/)*__pycache__/|' + [regex]::Escape($TEAM_GATE_DATEI) + '$)'

$script:TEAM_GUARD_HASH = ''
$script:TEAM_GUARD_VORHER = @()

# Werkzeug-Ordner des Stakeholders, die das T.E.A.M. KOMPLETT ignoriert
# (BL-263): weder angelastet noch zurueckgesetzt, weder gelesen noch
# ueberwacht. Heute `.obsidian/` — Obsidian schreibt dort bei jedem Klick. Das
# gitignore-Fragment nimmt den Ordner aus Git; diese Ausnahme haelt, wenn die
# Zeile im Projekt fehlt. Angelegt wird der Ordner vom Kit nie. Ausfuehrlich in
# der bash-Fassung.
$TEAM_GUARD_IGNORIERT = '^\.obsidian(/|$)'

# --- Rohmaterial-Zonen des Stakeholders (BL-263) ------------------------------
# TEAM_ROHMATERIAL_ORDNER ist der Eingang des Menschen — eine Leerliste von
# Ordnern (Default `raw/ Clippings/`), in die NUR er ablegt; jede Rolle liest
# dort nur. Nicht versioniert (gitignore-Fragment) — Git und damit Guard und
# Rollback sehen sie nicht. Gesichert werden sie trotzdem doppelt:
# team_pfade_zuruecksetzen fasst keinen Pfad darunter an (auch nicht nach einem
# `git add -f`; BL-24 zeigt, wie knapp das ist), und ein Schnappschuss beim
# Rollenstart meldet jeden Schreibzugriff. Geloescht oder zurueckgesetzt wird
# dabei NICHTS: Ob die Rolle oder der Mensch geschrieben hat, ist nicht zu
# unterscheiden. Ausfuehrlich in der bash-Fassung.
#
# Der Wert bleibt, wie die Konfiguration ihn gesetzt hat — normalisiert wird
# nur beim Gebrauch (team_raw_zonen). BL-182: Was die Konfiguration setzt, muss
# an der Aufrufstelle unveraendert ankommen.
$TEAM_ROHMATERIAL_ORDNER = Team-Default 'TEAM_ROHMATERIAL_ORDNER' 'raw/ Clippings/'
$script:TEAM_RAW_VORHER = @()
$script:TEAM_RAW_ERFASST = $false

function team_raw_zonen {
    # Die Zonen einzeln, ohne abschliessenden Schraegstrich (so nennen
    # Git-Pfade sie). Ordnernamen mit Leerzeichen werden nicht unterstuetzt —
    # dieselbe Grenze wie bei TEAM_WEITERER_CODE.
    return @("$TEAM_ROHMATERIAL_ORDNER" -split '\s+' |
             ForEach-Object { $_.TrimEnd('/', '\') } | Where-Object { $_ })
}

function team_raw_pfad {
    # $true, wenn der Pfad in einer Rohmaterial-Zone liegt — auch der Ordner
    # selbst, wie `git status` ihn als EINEN Eintrag meldet.
    param([string]$Pfad)
    if (-not $Pfad) { return $false }
    foreach ($zone in @(team_raw_zonen)) {
        if ($Pfad -ceq $zone -or $Pfad -ceq "$zone/" -or
            $Pfad.StartsWith("$zone/", [StringComparison]::Ordinal)) { return $true }
    }
    return $false
}

function team_raw_stand {
    <#
      Je Eintrag unter den Zonen eine Zeile: "d`t<pfad>" fuer Ordner,
      "f`t<pfad>`t<bytes>`t<ticks>" sonst — Pfade ab der Repo-Wurzel und mit
      Schraegstrich, wie Git und jede andere Guard-Meldung sie nennen. Eine
      Zone, die es (noch) nicht gibt, traegt nichts bei. Ein unlesbarer Eintrag
      bricht nichts ab: Eine Pruefung darf den Rollenlauf nicht beenden.
    #>
    $zeilen = @(foreach ($ordner in @(team_raw_zonen)) {
        if (-not (Test-Path -LiteralPath $ordner -PathType Container)) { continue }
        $basis = (Resolve-Path -LiteralPath $ordner).ProviderPath.TrimEnd('\', '/')
        foreach ($e in @(Get-ChildItem -LiteralPath $ordner -Recurse -Force -ErrorAction SilentlyContinue)) {
            $rel = $ordner + '/' + $e.FullName.Substring($basis.Length + 1).Replace('\', '/')
            if ($e.PSIsContainer) { "d`t$rel" }
            else { "f`t$rel`t$($e.Length)`t$($e.LastWriteTimeUtc.Ticks)" }
        }
    })
    [Array]::Sort($zeilen, [StringComparer]::Ordinal)
    return $zeilen
}

function team_raw_begin {
    $script:TEAM_RAW_VORHER = @(team_raw_stand)
    $script:TEAM_RAW_ERFASST = $true
}

function team_raw_pruefen {
    <#
      $true = die Zonen sind unveraendert · $false = Uebergriff, laut gemeldet.
      Faengt nie etwas an: kein Loeschen, kein Zuruecksetzen, kein Commit.
    #>
    param([string]$Rolle)
    if (-not $script:TEAM_RAW_ERFASST) {
        Team-Fehler "[$Rolle] Rohmaterial-Zone ($TEAM_ROHMATERIAL_ORDNER): kein Startstand erfasst — NICHT geprüft."
        return $true
    }
    # Ordinal statt der PowerShell-Hashtable: Die vergleicht Schluessel ohne
    # Ruecksicht auf Gross-/Kleinschreibung, Git-Pfade tun das nicht.
    $vorher = [System.Collections.Generic.Dictionary[string, string]]::new([StringComparer]::Ordinal)
    $jetzt  = [System.Collections.Generic.Dictionary[string, string]]::new([StringComparer]::Ordinal)
    foreach ($z in @($script:TEAM_RAW_VORHER)) { if ($z) { $vorher[$z.Split("`t")[1]] = $z } }
    foreach ($z in @(team_raw_stand))           { if ($z) { $jetzt[$z.Split("`t")[1]] = $z } }
    $abweichung = @()
    foreach ($p in $jetzt.Keys) {
        if (-not $vorher.ContainsKey($p))   { $abweichung += "neu:       $p" }
        elseif ($vorher[$p] -cne $jetzt[$p]) { $abweichung += "geändert:  $p" }
    }
    foreach ($p in $vorher.Keys) {
        if (-not $jetzt.ContainsKey($p)) { $abweichung += "entfernt:  $p" }
    }
    if (-not $abweichung.Count) { return $true }
    Team-Fehler "[$Rolle] ÜBERGRIFF in der Rohmaterial-Zone ($TEAM_ROHMATERIAL_ORDNER) — sie gehört dem Stakeholder, jede Rolle liest dort nur:"
    foreach ($z in @($abweichung | Sort-Object { $_.Substring(11) })) { Team-Fehler "  $z" }
    Team-Fehler "  Nichts davon wurde angefasst (Kit-BL-263). Stammt eine Änderung nicht vom Stakeholder, hat die Rolle die Zone verletzt — von Hand prüfen."
    return $false
}

function team_guard_schnappschuss {
    # Je schmutzigem Pfad eine Zeile "<blob-hash> <pfad>". Was sich nicht als
    # Datei lesen laesst (Loeschung, Umbenennung, untracked Verzeichnis)
    # bekommt "-" und gilt nur dann als fremd, wenn es das auch bleibt.
    $zeilen = @()
    foreach ($z in @(& git status --porcelain 2>$null)) {
        if (-not $z -or $z.Length -lt 4) { continue }
        $pfad = $z.Substring(3)
        if (Test-Path -LiteralPath $pfad -PathType Leaf) {
            # BL-271 (2): -w legt den Blob ab (Rollback auf den Stand VOR der
            # Rolle), --no-filters nimmt die Bytes des Arbeitsbaums.
            $hash = & git hash-object -w --no-filters -- $pfad 2>$null
            if (-not $hash) { $hash = '-' }
        } else { $hash = '-' }
        $zeilen += "$hash $pfad"
    }
    Write-Output $zeilen
}

function team_stufen_schnappschuss {
    # Nur der Blob-Schnappschuss, ohne Warnung und ohne Rohmaterial-Erfassung —
    # fuer Ralph, der je STUFE festhaelt, was schon schmutzig war (BL-274).
    # Im MODUL gesetzt: Ein `$script:` im Entrypoint saehe die Bibliothek nicht.
    $script:TEAM_GUARD_VORHER = @(team_guard_schnappschuss)
}

function team_guard_warnung {
    <#
      Der Warnblock fuer einen schmutzigen Baum, je Element ein Pfad; leer
      heisst still. Laut warnen, statt still weiterzulaufen: Der Lauf soll gar
      nicht erst blind starten, und der Mensch am Terminal soll wissen, dass
      hier zwei Schreiber unterwegs sein koennten.

      BL-333: Herausgeloest aus team_guard_begin, damit Ralph ihn einmal vor
      der Stufenschleife ruft — Ralph hat keinen Guard, und im Feld kam die
      erste Warnung erst bei Harry. Ausfuehrlich in der bash-Fassung.
    #>
    param([string[]]$Pfade = @())
    $liste = @($Pfade | Where-Object { $_ })
    if (-not $liste.Count) { return }
    Team-Fehler "[guard] WARNUNG: Der Arbeitsbaum ist beim Rollenstart NICHT sauber:"
    foreach ($p in $liste) { Team-Fehler "  $p" }
    Team-Fehler "[guard] Diese Pfade werden der Rolle nicht angelastet, solange sie unverändert bleiben."
    Team-Fehler "[guard] Zwei schreibende Instanzen auf einem Arbeitsbaum sind trotzdem unzulässig — bitte committen."
}

function team_schmutzige_pfade {
    # Was im Arbeitsbaum uncommittet liegt, ohne die Laufzeitdateien der Shell
    # und ohne die Werkzeugordner des Stakeholders — je Pfad eine Zeile.
    $pfade = @(& git status --porcelain 2>$null | Where-Object { $_ } |
               ForEach-Object { $_.Substring(3) } |
               Where-Object { $_ -notmatch $TEAM_GUARD_LAUFZEIT -and
                              $_ -notmatch $TEAM_GUARD_IGNORIERT })
    foreach ($p in $pfade) { Write-Output $p }
}

function team_stash_anzahl {
    # BL-333 (3): wie viele Eintraege `git stash list` traegt (bash-Fassung).
    Write-Output @(& git stash list 2>$null | Where-Object { $_ }).Count
}

function team_stash_pruefen {
    <#
      BL-333 (3): Ist `git stash list` waehrend des Aufrufs gewachsen, sagt es
      das laut. Im Feld benutzte Ralph `git stash` fuer eine Klon-Probe, und
      ein Stash nimmt jede fremde Aenderung im selben Baum mit. Angehalten
      wird nichts — der Stash ist da, und weggeworfen werden darf er nicht.
    #>
    param([string]$Rolle, [int]$Vorher = 0)
    $liste = @(& git stash list 2>$null | Where-Object { $_ })
    $neu = $liste.Count - $Vorher
    if ($neu -le 0) { return }
    Team-Fehler "[$Rolle] WARNUNG: Der Aufruf hat $neu Eintrag/Einträge in 'git stash list' hinterlassen (Kit-BL-333):"
    foreach ($z in @($liste | Select-Object -First $neu)) { Team-Fehler "  $z" }
    Team-Fehler '  Ein Stash nimmt jede fremde Änderung im selben Arbeitsbaum mit — ansehen, bevor jemand ihn verwirft: git stash show -p stash@{0}'
}

function team_startpruefung {
    <#
      Faehrt team/tools/startpruefung.py (BL-330, BL-333, BL-336) und gibt
      seine Zeilen in den Ausgabestrom; den Exit-Code des Werkzeugs traegt
      $LASTEXITCODE: 0 nichts, 3 Warnungen, 2 Abbruch, 1 nicht geprueft. Die
      Logik steht im Werkzeug, fuer beide Bahnen gleich.

      Die Muster der Laufzeitdateien gehen ueber die Umgebung dieses einen
      Aufrufs mit, nicht als Argument: Ist der Interpreter ein .bat-Shim,
      zerlegte cmd.exe ein `|` oder `^` im Muster.
    #>
    param([string[]]$Argumente = @())
    $werkzeug = Join-Path $PSScriptRoot 'tools/startpruefung.py'
    $py = $null
    $kandidaten = @(@(($TEAM_KOSTEN_TOOL -split '\s+') | Where-Object { $_ })[0],
                    $env:TEAM_PYTHON, 'python', 'python3') | Where-Object { $_ }
    foreach ($k in $kandidaten) {
        if (Get-Command $k -CommandType Application -ErrorAction SilentlyContinue) { $py = $k; break }
    }
    if (-not (Test-Path -LiteralPath $werkzeug -PathType Leaf) -or -not $py) {
        $global:LASTEXITCODE = 1
        Write-Output 'Startprüfung: Werkzeug oder Interpreter fehlt — NICHT geprüft (Kit-BL-330).'
        return
    }
    $altLaufzeit = $env:TEAM_GUARD_LAUFZEIT
    $altIgnoriert = $env:TEAM_GUARD_IGNORIERT
    # BL-352: der Weg des Baus, fuer dieselbe Pruefung (siehe lib.sh).
    $altWeg = $env:TEAM_WEG_RALPH
    $altProgramm = $env:TEAM_PROGRAMM_BAU
    $altFrist = $env:TEAM_PROGRAMM_BAU_FRIST
    # BL-354, Welle S2: die Wege und Programme der Pruefrollen und die Ordner,
    # die die Pruefung mit den festen Pfaden des Programms vergleicht.
    $altWegHarry = $env:TEAM_WEG_HARRY
    $altWegMarv = $env:TEAM_WEG_MARV
    $altWegFrank = $env:TEAM_WEG_FRANK
    $altWegAxel = $env:TEAM_WEG_AXEL
    $altProgrammHarry = $env:TEAM_PROGRAMM_HARRY
    $altProgrammMarv = $env:TEAM_PROGRAMM_MARV
    $altProgrammFrank = $env:TEAM_PROGRAMM_FRANK
    $altProgrammAxel = $env:TEAM_PROGRAMM_AXEL
    $altRollenFrist = $env:TEAM_PROGRAMM_ROLLEN_FRIST
    # Welle S3: OpenRouter, der Zuruf und die Herkunft je Weg.
    $altOpenrouter = $env:TEAM_PROGRAMM_OPENROUTER
    $altZuruf = $env:TEAM_WEG_ZURUF
    $altQuelleRalph = $env:TEAM_WEG_QUELLE_RALPH
    $altQuelleHarry = $env:TEAM_WEG_QUELLE_HARRY
    $altQuelleMarv = $env:TEAM_WEG_QUELLE_MARV
    $altQuelleFrank = $env:TEAM_WEG_QUELLE_FRANK
    $altQuelleAxel = $env:TEAM_WEG_QUELLE_AXEL
    $altProduktivcode = $env:TEAM_PRODUKTIVCODE
    $altTestOrdner = $env:TEAM_TEST_ORDNER
    $altPlanOrdner = $env:TEAM_PLAN_ORDNER
    $altBeutebuch = $env:TEAM_BEUTEBUCH
    $altAkten = $env:TEAM_ERMITTLUNGSAKTEN
    $altChangelog = $env:TEAM_CHANGELOG
    $altFixPraefix = $env:TEAM_FIX_PRAEFIX
    $env:TEAM_GUARD_LAUFZEIT = $TEAM_GUARD_LAUFZEIT
    $env:TEAM_GUARD_IGNORIERT = $TEAM_GUARD_IGNORIERT
    $env:TEAM_WEG_RALPH = $TEAM_WEG_RALPH
    $env:TEAM_PROGRAMM_BAU = $TEAM_PROGRAMM_BAU
    $env:TEAM_PROGRAMM_BAU_FRIST = $TEAM_PROGRAMM_BAU_FRIST
    $env:TEAM_WEG_HARRY = $TEAM_WEG_HARRY
    $env:TEAM_WEG_MARV = $TEAM_WEG_MARV
    $env:TEAM_WEG_FRANK = $TEAM_WEG_FRANK
    $env:TEAM_WEG_AXEL = $TEAM_WEG_AXEL
    $env:TEAM_PROGRAMM_HARRY = $TEAM_PROGRAMM_HARRY
    $env:TEAM_PROGRAMM_MARV = $TEAM_PROGRAMM_MARV
    $env:TEAM_PROGRAMM_FRANK = $TEAM_PROGRAMM_FRANK
    $env:TEAM_PROGRAMM_AXEL = $TEAM_PROGRAMM_AXEL
    $env:TEAM_PROGRAMM_ROLLEN_FRIST = $TEAM_PROGRAMM_ROLLEN_FRIST
    $env:TEAM_PROGRAMM_OPENROUTER = $TEAM_PROGRAMM_OPENROUTER
    $env:TEAM_WEG_ZURUF = $script:TEAM_WEG_ZURUF
    $env:TEAM_WEG_QUELLE_RALPH = "$($script:TEAM_WEG_QUELLE['ralph'])"
    $env:TEAM_WEG_QUELLE_HARRY = "$($script:TEAM_WEG_QUELLE['harry'])"
    $env:TEAM_WEG_QUELLE_MARV = "$($script:TEAM_WEG_QUELLE['marv'])"
    $env:TEAM_WEG_QUELLE_FRANK = "$($script:TEAM_WEG_QUELLE['frank'])"
    $env:TEAM_WEG_QUELLE_AXEL = "$($script:TEAM_WEG_QUELLE['axel'])"
    $env:TEAM_PRODUKTIVCODE = $TEAM_PRODUKTIVCODE
    $env:TEAM_TEST_ORDNER = $TEAM_TEST_ORDNER
    $env:TEAM_PLAN_ORDNER = $TEAM_PLAN_ORDNER
    $env:TEAM_BEUTEBUCH = $TEAM_BEUTEBUCH
    $env:TEAM_ERMITTLUNGSAKTEN = $TEAM_ERMITTLUNGSAKTEN
    $env:TEAM_CHANGELOG = if ($TEAM_CHANGELOG) { $TEAM_CHANGELOG } else { 'CHANGELOG.md' }
    $env:TEAM_FIX_PRAEFIX = $TEAM_FIX_PRAEFIX
    try {
        & $py $werkzeug @Argumente
    } finally {
        $env:TEAM_GUARD_LAUFZEIT = $altLaufzeit
        $env:TEAM_GUARD_IGNORIERT = $altIgnoriert
        $env:TEAM_WEG_RALPH = $altWeg
        $env:TEAM_PROGRAMM_BAU = $altProgramm
        $env:TEAM_PROGRAMM_BAU_FRIST = $altFrist
        $env:TEAM_WEG_HARRY = $altWegHarry
        $env:TEAM_WEG_MARV = $altWegMarv
        $env:TEAM_WEG_FRANK = $altWegFrank
        $env:TEAM_WEG_AXEL = $altWegAxel
        $env:TEAM_PROGRAMM_HARRY = $altProgrammHarry
        $env:TEAM_PROGRAMM_MARV = $altProgrammMarv
        $env:TEAM_PROGRAMM_FRANK = $altProgrammFrank
        $env:TEAM_PROGRAMM_AXEL = $altProgrammAxel
        $env:TEAM_PROGRAMM_ROLLEN_FRIST = $altRollenFrist
        $env:TEAM_PROGRAMM_OPENROUTER = $altOpenrouter
        $env:TEAM_WEG_ZURUF = $altZuruf
        $env:TEAM_WEG_QUELLE_RALPH = $altQuelleRalph
        $env:TEAM_WEG_QUELLE_HARRY = $altQuelleHarry
        $env:TEAM_WEG_QUELLE_MARV = $altQuelleMarv
        $env:TEAM_WEG_QUELLE_FRANK = $altQuelleFrank
        $env:TEAM_WEG_QUELLE_AXEL = $altQuelleAxel
        $env:TEAM_PRODUKTIVCODE = $altProduktivcode
        $env:TEAM_TEST_ORDNER = $altTestOrdner
        $env:TEAM_PLAN_ORDNER = $altPlanOrdner
        $env:TEAM_BEUTEBUCH = $altBeutebuch
        $env:TEAM_ERMITTLUNGSAKTEN = $altAkten
        $env:TEAM_CHANGELOG = $altChangelog
        $env:TEAM_FIX_PRAEFIX = $altFixPraefix
    }
}

function Team-WerkzeugDirekt {
    <#
      BL-352: Faehrt ein Werkzeug unter team/tools/ als eigenen Prozess, der
      Stdout und Stderr dieses Prozesses ERBT. Seine Ausgabe — und die eines
      Programms, das es startet — geht laufend und unveraendert dorthin: am
      Ausgabestrom der Funktion vorbei (der traegt nur den Exit-Code, Vertrag
      Punkt 5) und ohne Umkodierung durch PowerShell. Unter der Vollautomatik
      faengt Rolle-Starten sie damit wie jede Zeile der Rolle.

      Die Argumente gehen einzeln ueber ArgumentList: Ein Befehl mit
      Leerzeichen und Anfuehrungszeichen bleibt EIN Argument. Zusaetzliche
      Umgebung nur fuer diesen Prozess ($Umgebung) — die eigene bleibt.
      Rueckgabe -1, wenn Werkzeug oder Interpreter fehlen.
    #>
    param([string]$Werkzeug, [string[]]$Argumente = @(), [hashtable]$Umgebung = @{})
    $pfad = Join-Path $PSScriptRoot "tools/$Werkzeug"
    $py = $null
    $kandidaten = @(@(($TEAM_KOSTEN_TOOL -split '\s+') | Where-Object { $_ })[0],
                    $env:TEAM_PYTHON, 'python', 'python3') | Where-Object { $_ }
    foreach ($k in $kandidaten) {
        $gefunden = @(Get-Command $k -CommandType Application -ErrorAction SilentlyContinue)
        if ($gefunden.Count) { $py = $gefunden[0].Source; break }
    }
    if (-not (Test-Path -LiteralPath $pfad -PathType Leaf) -or -not $py) { return -1 }
    $psi = [System.Diagnostics.ProcessStartInfo]::new($py)
    $psi.ArgumentList.Add($pfad)
    foreach ($a in @($Argumente)) { $psi.ArgumentList.Add([string]$a) }
    $psi.UseShellExecute = $false
    $psi.WorkingDirectory = (Get-Location).ProviderPath
    foreach ($name in @($Umgebung.Keys)) { $psi.Environment[[string]$name] = [string]$Umgebung[$name] }
    $kind = [System.Diagnostics.Process]::Start($psi)
    $kind.WaitForExit()
    return [int]$kind.ExitCode
}

function team_programmstufe {
    <#
      BL-352, BL-354 Ebene 1: baut die Stufe mit dem Programm aus
      TEAM_PROGRAMM_BAU statt der CLI (team/tools/programmstufe.py fahren) —
      ausfuehrlich in lib.sh. Rueckgabe ein [int] wie das Werkzeug:
      0 quittiert, 47 nicht quittiert, 2 vorab abgelehnt (das Programm lief
      nicht), 130 abgebrochen. Danach stehen TEAM_LAST_OUT (das Ergebnis im
      Format eines CLI-Logs) und TEAM_LAST_COST (0 lokal; der Betrag, wenn
      das Programm entfernt baute).
    #>
    param([string]$Plan, [string]$Stufe, [string]$Out)
    $script:TEAM_LAST_OUT = $Out
    $script:TEAM_LAST_COST = '0'
    $frist = if ($TEAM_PROGRAMM_BAU_FRIST) { "$TEAM_PROGRAMM_BAU_FRIST" } else { '10800' }
    # Welle S3: der Weg (lokal oder openrouter) als Argument, die Zuweisungen
    # fuer OpenRouter ueber die Umgebung — ein `=` zerlegte ein .bat-Shim.
    $rc = Team-WerkzeugDirekt 'programmstufe.py' @(
        'fahren', '--plan', $Plan, '--stufe', "$Stufe",
        '--befehl', "$TEAM_PROGRAMM_BAU", '--log', $Out, '--frist', $frist,
        '--weg', (team_weg_der_rolle 'ralph')) @{
        TEAM_GUARD_LAUFZEIT = "$TEAM_GUARD_LAUFZEIT"
        TEAM_GUARD_IGNORIERT = "$TEAM_GUARD_IGNORIERT"
        TEAM_PROGRAMM_OPENROUTER = "$TEAM_PROGRAMM_OPENROUTER"
        # Welle S5a: die Ordner des Projekts fuer die Werkbank des Kits
        # (team/werkbank/kitpfade.py) — dieselben wie bei den Pruefrollen.
        TEAM_PRODUKTIVCODE = "$TEAM_PRODUKTIVCODE"
        TEAM_TEST_ORDNER = "$TEAM_TEST_ORDNER"
        TEAM_PLAN_ORDNER = "$TEAM_PLAN_ORDNER"
        TEAM_WEITERER_CODE = "$TEAM_WEITERER_CODE"
    }
    if ($rc -eq -1) {
        Team-Fehler '[ralph] team/tools/programmstufe.py oder der Interpreter fehlt — die Stufe wird nicht lokal gebaut (Kit-BL-352).'
        return 2
    }
    if (Test-Path -LiteralPath $Out -PathType Leaf) {
        $script:TEAM_LAST_COST = "$(team_extract_cost_usd $Out)".Trim()
    }
    return [int]$rc
}

function team_programm_changelog {
    <#
      BL-352: der CHANGELOG-Eintrag einer quittierten Programm-Stufe, in einem
      eigenen Commit (Entscheid des Owners, 2026-12-06: der Loop schreibt
      ihn; das Programm kennt den [Unreleased]-Block nicht). Ein Hinweis, kein
      Halt — ausfuehrlich in lib.sh. Kein Rueckgabewert.
    #>
    param([string]$Rolle, [string]$Out)
    $datei = if ($TEAM_CHANGELOG) { "$TEAM_CHANGELOG" } else { 'CHANGELOG.md' }
    $rc = Team-WerkzeugDirekt 'programmstufe.py' @('changelog', '--log', $Out, '--datei', $datei)
    if ($rc -eq -1) {
        Team-Fehler "[$Rolle] CHANGELOG: team/tools/programmstufe.py oder der Interpreter fehlt — kein Eintrag (Kit-BL-352)."
    }
}

function team_log_frei {
    <#
      BL-354, Welle S2: der Pfad, oder ein freier daneben (-2, -3 … vor
      .json), wenn es ihn schon gibt — ausfuehrlich in lib.sh. Zwei Laeufe in
      derselben Sekunde ueberschrieben sonst das Log des ersten.
    #>
    param([string]$Pfad)
    if (-not (Test-Path -LiteralPath $Pfad)) { return $Pfad }
    $stamm = if ($Pfad.EndsWith('.json')) { $Pfad.Substring(0, $Pfad.Length - 5) } else { $Pfad }
    $n = 2
    while (Test-Path -LiteralPath "$stamm-$n.json") { $n++ }
    return "$stamm-$n.json"
}

function team_weg_der_rolle {
    <#
      BL-354, Welle S2: der Weg der Rolle aus TEAM_WEG_<ROLLE> — entfernt,
      wenn leer. Ralph hat seinen eigenen Wert (TEAM_WEG_RALPH).
    #>
    param([string]$Rolle)
    $wert = Get-Variable -Name ("TEAM_WEG_" + $Rolle.ToUpper()) -Scope Script -ValueOnly -ErrorAction SilentlyContinue
    if ($wert) { return "$wert" }
    return 'entfernt'
}

# --- Der Zuruf: ein Weg fuer einen Lauf (BL-354, Welle S3) --------------------
# Gegenstueck zu den Helfern in lib.sh, ausfuehrlich dort. Die Einstiege
# nehmen --lokal, --openrouter und --entfernt: der Weg fuer DIESEN Lauf, fuer
# jede Rolle, die er startet; die Orchestratoren reichen ihn als Argument an
# ihre Kinder weiter (Rolle-Starten). Alles Setzen geschieht HIER, im Modul —
# die Einstiege lesen den Weg ueber team_weg_der_rolle, damit kein Wert an
# der Modulgrenze haengen bleibt (BL-182, BL-275).
$TEAM_WEG_ROLLEN = @('ralph', 'harry', 'marv', 'frank', 'axel')

function team_zuruf_lesen {
    <#
      Ist das Argument ein Zuruf? Rueckgabe ein [int]: -1 nein, 0 ja (der
      Weg steht in TEAM_WEG_ZURUF), 2 ein zweiter, ANDERER Zuruf (die Meldung
      steht auf stderr, der Aufrufer endet mit 2 — ein Lauf hat einen Weg).
    #>
    param([string]$Argument, [string]$Datei = 'team')
    $weg = switch ($Argument) {
        '--lokal' { 'lokal' }
        '--openrouter' { 'openrouter' }
        '--entfernt' { 'entfernt' }
        default { '' }
    }
    if (-not $weg) { return -1 }
    if ($script:TEAM_WEG_ZURUF -and $script:TEAM_WEG_ZURUF -ne $weg) {
        Team-Fehler ("$(Split-Path -Leaf $Datei): zwei Wege zugerufen (--$($script:TEAM_WEG_ZURUF) " +
                     "und --$weg) — ein Lauf hat einen Weg (Kit-BL-354). Kein Lauf gestartet.")
        return 2
    }
    $script:TEAM_WEG_ZURUF = $weg
    return 0
}

function team_weg_zurufen {
    <#
      Wendet den Zuruf auf alle Wege dieses Prozesses an und merkt die
      Herkunft; ohne Zuruf tut es nichts. Kein Rueckgabewert.
    #>
    if (-not $script:TEAM_WEG_ZURUF) { return }
    # Welle S4: der Architekt dazu — nicht in TEAM_WEG_ROLLEN, weil kein
    # Orchestrator ihn startet, aber sein Einstieg nimmt denselben Zuruf.
    foreach ($r in (@($TEAM_WEG_ROLLEN) + @('architekt'))) {
        Set-Variable -Name ("TEAM_WEG_" + $r.ToUpper()) -Value $script:TEAM_WEG_ZURUF -Scope Script
        $script:TEAM_WEG_QUELLE[$r] = 'zuruf'
    }
    team_plan_ordner_fremd_nachziehen
}

function team_zuruf_option {
    <# '--lokal' usw. fuer die Kinder eines Laufs, oder ''. #>
    if ($script:TEAM_WEG_ZURUF) { return "--$($script:TEAM_WEG_ZURUF)" }
    return ''
}

function team_weg_quelle_text {
    <# 'Zuruf --lokal', 'Umgebung, TEAM_WEG_HARRY' oder 'Konfiguration'. #>
    param([string]$Rolle)
    $quelle = "$($script:TEAM_WEG_QUELLE[$Rolle.ToLower()])"
    switch ($quelle) {
        'zuruf' { return "Zuruf --$(team_weg_der_rolle $Rolle)" }
        'umgebung' { return "Umgebung, TEAM_WEG_$($Rolle.ToUpper())" }
        default { return 'Konfiguration' }
    }
}

function team_weg_ist_programm {
    <# $true, wenn die Rolle ueber ihr Programm laeuft (lokal, openrouter). #>
    param([string]$Rolle)
    return (@('lokal', 'openrouter') -contains (team_weg_der_rolle $Rolle))
}

function team_weg_wort {
    <# Wie eine Kopfzeile den Weg nennt. #>
    param([string]$Weg)
    switch ($Weg) {
        'openrouter' { return 'über OpenRouter' }
        'entfernt' { return 'über die Agenten-CLI' }
        default { return "$Weg" }
    }
}

function team_weg_pruefen {
    <#
      $true bei einem bekannten Weg; sonst eine Zeile auf stderr und $false
      — ein vertippter Weg fiele sonst still auf die CLI zurueck.
    #>
    param([string]$Rolle)
    $weg = team_weg_der_rolle $Rolle
    if (@('entfernt', 'lokal', 'openrouter') -contains $weg) { return $true }
    Team-Fehler ("[$Rolle] TEAM_WEG_$($Rolle.ToUpper())='$weg' ($(team_weg_quelle_text $Rolle)) " +
                 "ist unbekannt — erlaubt sind entfernt, lokal und openrouter; für einen Lauf: " +
                 "--lokal, --openrouter oder --entfernt (Kit-BL-354). Kein Lauf gestartet.")
    return $false
}

function team_programmrolle {
    <#
      BL-354, Welle S2: faehrt die Rolle mit dem Programm aus
      TEAM_PROGRAMM_<ROLLE> statt der CLI (team/tools/programmstufe.py rolle)
      — ausfuehrlich in lib.sh. $Zusatz: '--plan', P, '--stand-datei', D fuer
      die Sweeps, '--hm', HM fuer Frank und Axel. Rueckgabe ein [int]: der
      Ausgang der Rolle, wie das Werkzeug ihn abbildet (0, 1, 2, 5, 42, 46,
      47, 130). Danach stehen TEAM_LAST_OUT und TEAM_LAST_COST.
    #>
    param([string]$Rolle, [string]$Out, [string[]]$Zusatz = @())
    $script:TEAM_LAST_OUT = $Out
    $script:TEAM_LAST_COST = '0'
    $befehl = Get-Variable -Name ("TEAM_PROGRAMM_" + $Rolle.ToUpper()) -Scope Script -ValueOnly -ErrorAction SilentlyContinue
    $zone = ''
    if (@('harry', 'marv', 'axel') -contains $Rolle) {
        $zone = "$TEAM_WHITELIST_REDTEAM"
        if (-not $zone -and $TEAM_TEST_ORDNER -and $TEAM_PLAN_ORDNER) {
            $zone = "^($("$TEAM_TEST_ORDNER".TrimEnd('/'))/|$("$TEAM_PLAN_ORDNER".TrimEnd('/'))/)"
        }
    }
    $frist = if ($TEAM_PROGRAMM_ROLLEN_FRIST) { "$TEAM_PROGRAMM_ROLLEN_FRIST" } else { '10800' }
    $argumente = @('rolle', '--rolle', $Rolle, '--befehl', "$befehl", '--log', $Out,
                   '--frist', $frist, '--zone', $zone,
                   '--protokoll', "$TEAM_PROGRAMM_PROTOKOLL",
                   '--weg', (team_weg_der_rolle $Rolle)) + @($Zusatz)
    $changelog = if ($TEAM_CHANGELOG) { "$TEAM_CHANGELOG" } else { 'CHANGELOG.md' }
    $rc = Team-WerkzeugDirekt 'programmstufe.py' $argumente @{
        TEAM_GUARD_LAUFZEIT = "$TEAM_GUARD_LAUFZEIT"
        TEAM_GUARD_IGNORIERT = "$TEAM_GUARD_IGNORIERT"
        TEAM_PRODUKTIVCODE = "$TEAM_PRODUKTIVCODE"
        TEAM_TEST_ORDNER = "$TEAM_TEST_ORDNER"
        TEAM_PLAN_ORDNER = "$TEAM_PLAN_ORDNER"
        TEAM_BEUTEBUCH = "$TEAM_BEUTEBUCH"
        TEAM_ERMITTLUNGSAKTEN = "$TEAM_ERMITTLUNGSAKTEN"
        TEAM_CHANGELOG = $changelog
        TEAM_FIX_PRAEFIX = "$TEAM_FIX_PRAEFIX"
        # Welle S5b: weiterer Code, wie beim Bau (team/werkbank/kitpfade.py).
        TEAM_WEITERER_CODE = "$TEAM_WEITERER_CODE"
        TEAM_PROGRAMM_OPENROUTER = "$TEAM_PROGRAMM_OPENROUTER"
    }
    if ($rc -eq -1) {
        Team-Fehler "[$Rolle] team/tools/programmstufe.py oder der Interpreter fehlt — die Rolle läuft nicht lokal (Kit-BL-354)."
        return 2
    }
    if (Test-Path -LiteralPath $Out -PathType Leaf) {
        $script:TEAM_LAST_COST = "$(team_extract_cost_usd $Out)".Trim()
    }
    return [int]$rc
}

function team_programm_des_architekten {
    <#
      BL-354, Welle S4: der Befehl aus TEAM_PROGRAMM_<VERB> fuer ein Verb des
      Architekten (plan, aushaertung, abschluss), oder ''. Gelesen wird im
      Modul — architekt.ps1 fragt hier, statt die Variable selbst zu lesen.
    #>
    param([string]$Verb)
    $wert = Get-Variable -Name ("TEAM_PROGRAMM_" + $Verb.ToUpper()) -Scope Script -ValueOnly -ErrorAction SilentlyContinue
    return "$wert"
}

function team_programmarchitekt {
    <#
      BL-354, Welle S4: faehrt ein Verb des Architekten mit dem Programm aus
      TEAM_PROGRAMM_<VERB> (team/tools/programmstufe.py architekt) —
      ausfuehrlich in lib.sh. $Ziel ist der Auftrag (plan) oder der Plan.
      Rueckgabe ein [int] wie das Werkzeug: 0, 1, 2, 42, 46 (offen, an den
      Menschen), 47 (nicht quittiert), 130. Der Lauf steht danach im Ledger
      als Architektenzeile unter seiner Kaskade (nicht committet).
    #>
    param([string]$Verb, [string]$Out, [string]$Ziel)
    $script:TEAM_LAST_OUT = $Out
    $script:TEAM_LAST_COST = '0'
    $befehl = team_programm_des_architekten $Verb
    $frist = if ($TEAM_PROGRAMM_ROLLEN_FRIST) { "$TEAM_PROGRAMM_ROLLEN_FRIST" } else { '10800' }
    $ledger = if ($TEAM_LEDGER) { "$TEAM_LEDGER" } else { '.budget-ledger' }
    $option = if ($Verb -eq 'plan') { '--auftrag' } else { '--plan' }
    $argumente = @('architekt', '--verb', $Verb, '--befehl', "$befehl", '--log', $Out,
                   '--frist', $frist, '--protokoll', "$TEAM_PROGRAMM_PROTOKOLL",
                   '--ledger', $ledger, '--weg', (team_weg_der_rolle 'architekt'),
                   $option, $Ziel)
    $rc = Team-WerkzeugDirekt 'programmstufe.py' $argumente @{
        TEAM_GUARD_LAUFZEIT = "$TEAM_GUARD_LAUFZEIT"
        TEAM_GUARD_IGNORIERT = "$TEAM_GUARD_IGNORIERT"
        TEAM_PRODUKTIVCODE = "$TEAM_PRODUKTIVCODE"
        TEAM_TEST_ORDNER = "$TEAM_TEST_ORDNER"
        TEAM_PLAN_ORDNER = "$TEAM_PLAN_ORDNER"
        TEAM_DOMAENEN = "$TEAM_DOMAENEN"
        TEAM_PROGRAMM_OPENROUTER = "$TEAM_PROGRAMM_OPENROUTER"
    }
    if ($rc -eq -1) {
        Team-Fehler '[architekt] team/tools/programmstufe.py oder der Interpreter fehlt — der Architekt läuft nicht über sein Programm (Kit-BL-354).'
        return 2
    }
    return [int]$rc
}

function team_guard_begin {
    <#
      Merkt sich HEAD als Rollback-Punkt UND den Ausgangszustand des
      Arbeitsbaums (BL-16).

      WARUM ES DEN SCHNAPPSCHUSS GIBT (Feld K2, 2026-08-01): Der Guard hatte
      KEINEN Ausgangszustand. Er las nur "welche Pfade sind jetzt schmutzig" und
      schrieb jeden davon der laufenden Rolle zu — jeder fremde Schreiber wurde
      angelastet UND hart zurueckgesetzt. Real eingetreten: Axels korrekte
      Ermittlung zaehlte als Fehlschlag (dritte Stagnation -> Lauf gestoppt),
      und die zurueckgerollten Pfade waren die Arbeit einer parallel laufenden
      Sitzung.

      Der Schnappschuss haelt BLOB-HASHES, nicht nur Pfade: Ein reiner
      Pfadabgleich wuerde eine Rolle freisprechen, die eine ohnehin schon
      schmutzige Datei zusaetzlich veraendert. Unveraendert => fremd.
      Veraendert => ihre Sache.
    #>
    $script:TEAM_GUARD_HASH = (& git rev-parse HEAD 2>$null)
    $script:TEAM_GUARD_VORHER = @(team_guard_schnappschuss)
    if ($script:TEAM_GUARD_VORHER.Count) {
        # BL-432: Laufzeit und Werkzeugordner nennt die Warnung nicht; der Schnappschuss behaelt sie.
        team_guard_warnung @($script:TEAM_GUARD_VORHER | ForEach-Object { $_ -replace '^\S+\s', '' } |
                             Where-Object { $_ -notmatch $TEAM_GUARD_LAUFZEIT -and
                                            $_ -notmatch $TEAM_GUARD_IGNORIERT })
    }
    # BL-263: Git sieht die Rohmaterial-Zone nicht, also braucht sie ihren
    # eigenen Startstand. Hier statt in jedem Aufrufer: Wer den Guard beginnt,
    # hat damit auch die Zone erfasst.
    team_raw_begin
    return $true
}

function team_guard_fremdpfade {
    # Pfade aus dem Schnappschuss, die sich seit dem Rollenstart NICHT
    # veraendert haben. Sie gehoeren nicht dieser Rolle.
    $treffer = @()
    foreach ($eintrag in $script:TEAM_GUARD_VORHER) {
        if (-not $eintrag) { continue }
        $trenn = $eintrag.IndexOf(' ')
        if ($trenn -lt 0) { continue }
        $hash = $eintrag.Substring(0, $trenn)
        $pfad = $eintrag.Substring($trenn + 1)
        if (Test-Path -LiteralPath $pfad -PathType Leaf) {
            $jetzt = & git hash-object --no-filters -- $pfad 2>$null
            if (-not $jetzt) { $jetzt = '-' }
        } else { $jetzt = '-' }
        if ($jetzt -eq $hash) { $treffer += $pfad }
    }
    Write-Output $treffer
}

function team_fremd_ausfiltern {
    <#
      Entfernt aus der Pfadliste alles, was team_guard_fremdpfade als fremd
      ausweist — mit einer Feinheit, die beim Bau von BL-114 aufgefallen ist
      und die auch den Guard betraf:

      `git status --porcelain` meldet ein untracked VERZEICHNIS als EINEN
      Eintrag mit Schraegstrich (`plans/`), nicht als Liste seiner Dateien —
      dieselbe Eigenheit, an der BL-24 haengt. Der Startschnappschuss haelt
      deshalb `plans/` fest. Committet eine Rolle eine fremde Datei aus so
      einem Ordner versehentlich mit (`git add -A` ist bei bypassPermissions
      der Normalfall), taucht sie danach als `plans/closeout.md` auf und passt
      auf KEINEN Eintrag der Fremdliste mehr. Ein reiner Zeichenvergleich
      haette sie geloescht — also genau die uncommittete Closeout-Ausgabe,
      wegen der BL-114 geschrieben wurde. Deshalb gilt ein Pfad auch dann als
      fremd, wenn er UNTER einem fremden Ordnereintrag liegt.

      Bewusst in diese Richtung konservativ: Legt die Rolle eine eigene Datei
      in einen bereits fremden Ordner, bleibt sie liegen. Ein Rest, der liegen
      bleibt, ist sichtbar und behebbar; fremde Arbeit, die geloescht wurde,
      ist weg.
    #>
    param([string[]]$Pfade)

    $fremd = @(team_guard_fremdpfade)
    if (-not $fremd.Count) { return @($Pfade) }
    return @(@($Pfade) | Where-Object {
        $p = $_
        $treffer = @($fremd | Where-Object {
            $p -eq $_ -or ($_.EndsWith('/') -and $p.StartsWith($_))
        })
        -not $treffer.Count
    })
}

function team_eigene_pfade {
    <#
      Gibt die abweichenden Pfade unter <Pfade> (Pathspecs) aus, die dieser
      Rolle GEHOEREN — fremde sind ausgefiltert. Leere Ausgabe = nichts
      Eigenes.

      WARUM ES SIE GIBT (BL-206, Feld B): Der Commit-Block des
      Red-Team-Sweeps war die DRITTE Stelle mit derselben Zustaendigkeit und
      die einzige ohne den Filter. team_guard_verify und team_rollback_rolle
      rufen beide team_fremd_ausfiltern; der Sweep staged stattdessen
      `git add <Testordner>` blanko — und `git add` auf einen Ordner nimmt
      JEDE untracked Datei darin mit, auch die fremde. Sie landet dann unter
      der Sweep-Botschaft, also unter einer Urheberschaft, die nicht stimmt.
      Woertlich die Bauform von BL-114 (dort war der `git clean`
      eingeschraenkt, das `git reset --hard` daneben nicht): zwei Stellen
      nachgezogen, die dritte nicht.

      WARUM --untracked-files=all: `git status --porcelain` meldet ein
      untracked VERZEICHNIS als EINEN Eintrag mit Schraegstrich. Wer den
      blanko staged, hat wieder den Ordner adressiert statt der Datei — der
      Fix waere keiner. team_fremd_ausfiltern kennt die Ordner-Schreibweise
      auf der FREMD-Seite und faengt eine Datei auch unter einem fremden
      Ordnereintrag ab; die Aufloesung hier kostet also nichts.
    #>
    param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Pfade)

    $roh = @(& git status --porcelain --untracked-files=all -- @Pfade 2>$null |
             Where-Object { $_ } | ForEach-Object { $_.Substring(3) })
    if (-not $roh.Count) { return }
    $eigene = @(team_fremd_ausfiltern $roh)
    # Sichtbar machen statt still weglassen: Wer den Sweep-Commit liest, soll
    # wissen, dass hier fremde Arbeit lag — und dass sie unangetastet blieb.
    foreach ($pfad in $roh) {
        if ($eigene -notcontains $pfad) {
            Team-Fehler "[guard] Nicht angefasst, lag vor dem Rollenstart im Baum (Kit-BL-206): $pfad"
        }
    }
    Write-Output $eigene
}

function team_eigene_stagen {
    <#
      Staged NAMENTLICH, was dieser Lauf unter den Pfadangaben angefasst hat —
      ohne fremde Pfade (team_eigene_pfade) und ohne Laufzeitartefakte.
      $true = etwas gestaged, $false = nichts Eigenes.

      BL-274: Drei von vier Commit-Stellen umgingen den Fremdfilter — Axel
      stagte den Plan-Ordner blanko, Frank sein Beutebuch, Ralphs Auffangpfad
      `git add -A`. Begruendung ausfuehrlich in der bash-Fassung.
    #>
    $liste = @(team_eigene_pfade @args | Where-Object {
        $_ -and $_ -notmatch $TEAM_GUARD_LAUFZEIT -and $_ -notmatch $TEAM_GUARD_IGNORIERT })
    if (-not $liste.Count) { return $false }
    & git add -- @liste 2>$null | Out-Null
    return ($LASTEXITCODE -eq 0)
}

function team_pfade_zuruecksetzen {
    <#
      Setzt JEDEN uebergebenen Pfad EINZELN auf den Stand von <Hash> zurueck:
      beim Start getrackt -> `git checkout <Hash> -- <Pfad>`, neu entstanden ->
      gezielt entfernen. Gibt die Pfade zurueck, die danach WEITERHIN abweichen
      (leer = vollzogen).

      Herausgeloest aus team_guard_verify (BL-114). Der Grund ist nicht
      Aufraeumen: Die Einstiegsskripte rollten bis dahin mit einem blanken
      `git reset --hard` + `git clean -fd` zurueck — also mit genau dem, was
      der Kopf dieses Abschnitts sich seit dem 2026-07-10 verbietet. Die Lehre
      war am Guard angewandt und am Aufrufer nicht. Eine gemeinsame Funktion
      macht das Auseinanderlaufen unmoeglich, statt es nur zu verbieten.
    #>
    param([string]$Rolle, [string]$Hash, [string[]]$Pfade)

    $rest = @()
    foreach ($pfad in @($Pfade)) {
        if (-not $pfad) { continue }
        if (team_raw_pfad $pfad) {
            # BL-263: Die Rohmaterial-Zone gehoert dem Stakeholder — nie
            # zuruecksetzen, nie loeschen. Hoechstens aus dem INDEX nehmen, was
            # eine Rolle dort neu eingetragen hat (`git add -f`): Die Datei
            # bleibt liegen, der Ordner bleibt unversioniert.
            & git cat-file -e "$($Hash):$pfad" 2>$null | Out-Null
            if ($LASTEXITCODE -ne 0) { & git rm -r --cached --quiet -- $pfad 2>$null | Out-Null }
            Team-Fehler "[$Rolle] Guard: '$pfad' liegt in der Rohmaterial-Zone — Stakeholder-Eigentum, NICHT angefasst (Kit-BL-263)."
            continue
        }
        # BL-271 (2), BL-206 (2): War der Pfad beim Rollenstart schon geaendert
        # (fremde, uncommittete Arbeit), gehoert der Stand VOR der Rolle
        # hierher — nicht der des Start-COMMITS. Bis hierher war die fremde
        # Arbeit an dieser Datei nach dem Rollback weg.
        $blob = $null
        foreach ($eintrag in @($script:TEAM_GUARD_VORHER)) {
            if (-not $eintrag) { continue }
            $i = $eintrag.IndexOf(' ')
            if ($i -gt 0 -and $eintrag.Substring($i + 1) -eq $pfad) { $blob = $eintrag.Substring(0, $i); break }
        }
        if ($blob -and $blob -ne '-') {
            & git cat-file -e $blob 2>$null | Out-Null
            if ($LASTEXITCODE -eq 0) {
                $ziel = Team-Pfad $pfad
                $tmp = "$ziel.team-rollback"
                $prozess = Start-Process -FilePath git -ArgumentList @('cat-file', 'blob', $blob) -NoNewWindow -Wait -PassThru -RedirectStandardOutput $tmp
                if ($prozess.ExitCode -eq 0) {
                    Move-Item -LiteralPath $tmp -Destination $ziel -Force
                    & git reset -q -- $pfad 2>$null | Out-Null
                    Team-Fehler "[$Rolle] Guard: '$pfad' auf den Stand VOR der Rolle zurückgesetzt — er war beim Start schon geändert, diese Arbeit bleibt (Kit-BL-271)."
                    continue
                }
                Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
            }
        }
        & git cat-file -e "$($Hash):$pfad" 2>$null | Out-Null
        if ($LASTEXITCODE -eq 0) {
            # War beim Start getrackt -> auf Startstand zurueckholen.
            & git checkout $Hash -- $pfad 2>$null | Out-Null
        } else {
            # Neu entstanden -> gezielt entfernen. Die Plausibilitaetspruefung
            # steht davor, weil ein rekursives Entfernen auf einem Pfad aus
            # `git status` genau die Zeile ist, die man einmal richtig schreibt
            # und nie wieder ansieht. Der Pfad kommt ausschliesslich aus
            # `git status --porcelain` innerhalb des Repos, ist also relativ und
            # ohne fuehrenden Schraegstrich. Alles andere wird NICHT entfernt.
            if ($pfad.StartsWith('/') -or $pfad.StartsWith('\') -or
                $pfad.Contains('..') -or $pfad -match '^[A-Za-z]:') {
                Team-Fehler "[$Rolle] Guard: '$pfad' sieht nicht nach einem Repo-Pfad aus — NICHT entfernt."
                $rest += $pfad
                continue
            }
            & git rm -rf --cached -- $pfad 2>$null | Out-Null
            # BL-24: rekursiv. `git status --porcelain` meldet ein untracked
            # Verzeichnis als EINEN Eintrag mit Schraegstrich (`raw/`), nicht
            # als Liste seiner Dateien; ein nicht-rekursives Entfernen
            # scheiterte daran still, waehrend elf Zeilen vorher schon
            # "chirurgischer Rollback" gedruckt stand.
            Remove-Item -LiteralPath $pfad -Recurse -Force -ErrorAction SilentlyContinue
        }
        # Der Erfolg wird GEPRUEFT, nicht angenommen. Sonst wiederholt sich die
        # eigentliche Lehre dieses Fundes bei der naechsten Ursache.
        if (Test-Path -LiteralPath $pfad) {
            & git diff --quiet $Hash -- $pfad 2>$null | Out-Null
            if ($LASTEXITCODE -ne 0) { $rest += $pfad }
        }
    }
    return $rest
}

function team_rollback_rolle {
    <#
      Verwirft den GESAMTEN Beitrag eines Rollenlaufs — Commits, Aenderungen an
      getrackten Dateien und neu angelegte Dateien —, aber NUR seinen.

      BL-114: Hier stand in frank.ps1, axel.ps1 und redteam.ps1 ein blankes
      `git reset --hard $startHash` (in frank zusaetzlich `git clean -fd` ohne
      Pfadeinschraenkung). Das trifft JEDE uncommittete Arbeit im Zielprojekt,
      nicht nur die der Rolle: eine parallele Sitzung, eine Handaenderung, eine
      noch nicht committete Closeout-Ausgabe des Architekten.

      Drei Dinge bleiben ausdruecklich unangetastet:
        * Pfade aus dem Startschnappschuss, die sich seither nicht veraendert
          haben (team_guard_fremdpfade) — fremde Arbeit.
        * Laufzeitartefakte (TEAM_GUARD_LAUFZEIT) — dort liegen die Kostenlogs
          DIESES Aufrufs; sie zu loeschen waere ein selbstverschuldeter BL-4.
        * Gestagte fremde Aenderungen: HEAD wandert mit `--soft` zurueck, der
          Arbeitsbaum bleibt dabei unberuehrt.

      `git clean -fd` deckte den Fall ab, dass Frank mit bypassPermissions auch
      AUSSERHALB des Produktivordners Dateien anlegt (HM-29). Das leistet die
      Pfadliste weiter: `git status --porcelain` meldet jede nicht ignorierte
      neue Datei im ganzen Repo — nur eben namentlich statt pauschal.

      $true = vollzogen · $false = Reste geblieben (gemeldet)
    #>
    param([string]$Rolle, [string]$StartHash, [string]$Eigen = '')

    # BL-236: Der Rollback setzte HEAD auf den beim Start gemerkten Commit
    # zurueck — und warf damit jeden Commit weg, den waehrenddessen ein Mensch
    # in einer zweiten Sitzung gemacht hatte (im Feld ein Doku-Commit, still
    # weg, zurueckgeholt aus dem Reflog). $Eigen sagt, welche Commits EIGEN
    # sind: eine Kennung in der Nachricht (bei Frank die Fundnummer) oder '-'
    # fuer eine Rolle, die nie committet (Axel, Red Team) — dann ist JEDER
    # Commit fremd. Liegt ein fremder vor, wird nichts zurueckgerollt. Ohne
    # Angabe bleibt es beim alten Verhalten (alles gilt als eigen).
    $fremde = @()
    foreach ($c in @(& git rev-list "$StartHash..HEAD" 2>$null)) {
        if (-not $c -or -not $Eigen) { continue }
        $nachricht = (@(& git log -1 --format=%B $c 2>$null) -join "`n")
        if ($Eigen -eq '-' -or -not $nachricht.Contains($Eigen)) {
            $fremde += (@(& git log -1 --format='%h %s' $c 2>$null) -join ' ')
        }
    }
    if ($fremde.Count) {
        Team-Fehler "[$Rolle] ROLLBACK ANGEHALTEN — seit dem Rollenstart liegen Commits auf dem Zweig, die nicht diesem Lauf gehören:"
        foreach ($f in $fremde) { Team-Fehler "  $f" }
        Team-Fehler "  Ein Zurückrollen würfe sie mit weg (Kit-BL-236). NICHTS angefasst — von Hand prüfen: git log --oneline $StartHash..HEAD"
        return $false
    }

    $pfade = @()
    foreach ($p in @(& git diff --name-only $StartHash HEAD 2>$null)) {
        if ($p) { $pfade += $p }
    }
    foreach ($z in @(& git status --porcelain 2>$null)) {
        if ($z -and $z.Length -ge 4) { $pfade += $z.Substring(3) }
    }
    $pfade = @($pfade | Sort-Object -Unique |
               Where-Object { $_ -notmatch $TEAM_GUARD_LAUFZEIT -and $_ -notmatch $TEAM_GUARD_IGNORIERT })
    $pfade = @(team_fremd_ausfiltern $pfade)
    if ((& git rev-parse HEAD 2>$null) -ne $StartHash) {
        & git reset --soft $StartHash 2>$null | Out-Null
    }
    $rest = @(team_pfade_zuruecksetzen $Rolle $StartHash $pfade)
    if ($rest.Count) {
        Team-Fehler "[$Rolle] ROLLBACK UNVOLLSTÄNDIG — diese Pfade stehen weiterhin abweichend im Baum:"
        foreach ($p in $rest) { Team-Fehler "  $p" }
        Team-Fehler "  Von Hand prüfen und zurücknehmen."
        return $false
    }
    return $true
}

function team_guard_verify {
    <#
      Ermittelt geaenderte Pfade (committet seit Start + Arbeitsverzeichnis),
      die NICHT auf die Whitelist passen. Bei Verletzung wird NUR jeder
      einzelne Verletzer-Pfad zurueckgesetzt — NIEMALS blanko
      `git reset --hard`/`clean -fd`. (Lektion 2026-07-10: ein blindes
      reset+clean loeschte einmal die gesamte uncommittete Team-Infrastruktur.
      Nie wieder.)

      $true = sauber · $false = Uebergriff
    #>
    param([string]$Rolle, [string]$Whitelist)

    # BL-263: Die Rohmaterial-Zone prueft ihr eigener Schnappschuss — Git sieht
    # sie nicht. Ein Uebergriff dort zaehlt wie jeder andere, nur ohne Rollback.
    # BL-287: WAS gefunden wurde, fuer team_guard_urteil. Der Rueckgabewert
    # allein trennte "Pfad zurueckgerollt" nicht von "nur die Rohmaterial-Zone
    # hat sich geaendert" — und das Urteil meldete fuer beides einen Rollback.
    $script:TEAM_GUARD_BEFUND = ''
    $rawSauber = [bool](team_raw_pruefen $Rolle)
    if (-not $rawSauber) { $script:TEAM_GUARD_BEFUND = 'rohmaterial' }

    $roh = @()
    foreach ($p in @(& git diff --name-only $script:TEAM_GUARD_HASH HEAD 2>$null)) {
        if ($p) { $roh += $p }
    }
    foreach ($z in @(& git status --porcelain 2>$null)) {
        if ($z -and $z.Length -ge 4) { $roh += $z.Substring(3) }
    }
    $roh = @($roh | Sort-Object -Unique |
             Where-Object { $_ -notmatch $Whitelist -and $_ -notmatch $TEAM_GUARD_LAUFZEIT -and
                            $_ -notmatch $TEAM_GUARD_IGNORIERT })
    if (-not $roh.Count) { return $rawSauber }

    # BL-114: derselbe Filter wie im Rollback — er kennt auch den Fall, dass
    # eine fremde Datei aus einem untracked ORDNER mitcommittet wurde und
    # danach unter ihrem vollen Pfad auftaucht.
    $verletzungen = @(team_fremd_ausfiltern $roh)
    $nichtAngelastet = @($roh | Where-Object { $verletzungen -notcontains $_ })

    if (-not $verletzungen.Count) {
        # Der Verdacht loest sich auf. Genau dieser Fall wurde im Feld einer
        # Rolle angelastet, die ihn nicht verursacht hatte.
        Team-Fehler "[$Rolle] Guard: Pfade außerhalb der Whitelist geändert, aber ALLE waren beim Rollenstart bereits geändert und sind es unverändert — nicht dieser Rolle zugeschrieben, kein Rollback:"
        foreach ($p in $nichtAngelastet) { Team-Fehler "  $p" }
        return $rawSauber
    }

    # Die Meldung trennt die beiden Faelle ausdruecklich sprachlich. Im Feld
    # wurde der Uebergriff zunaechst der falschen Rolle zugeschrieben, weil die
    # Pfadliste im Log neben ihrem Namen stand — belegt war das nirgends.
    Team-Fehler "[$Rolle] GUARD-VERLETZUNG — DIESE ROLLE hat die folgenden Pfade geändert:"
    foreach ($p in $verletzungen) { Team-Fehler $p }
    if ($nichtAngelastet.Count) {
        Team-Fehler "[$Rolle] NICHT angelastet (beim Rollenstart bereits geändert, seither unverändert):"
        foreach ($p in $nichtAngelastet) { Team-Fehler "  $p" }
    }

    $rest = @(team_pfade_zuruecksetzen $Rolle $script:TEAM_GUARD_HASH $verletzungen)
    $rawAusgenommen = @($verletzungen | Where-Object { team_raw_pfad $_ }).Count -gt 0

    if ($rest.Count) {
        Team-Fehler "[$Rolle] Guard: ROLLBACK UNVOLLSTÄNDIG — diese Pfade stehen weiterhin abweichend im Baum:"
        foreach ($p in $rest) { Team-Fehler "  $p" }
        Team-Fehler "  Von Hand prüfen und zurücknehmen; der Lauf gilt als Übergriff."
    } elseif ($rawAusgenommen) {
        # BL-24-Lehre: Die Vollzugsmeldung darf nicht mehr behaupten, als
        # geschehen ist. Die Zone blieb bewusst stehen — das steht hier.
        Team-Fehler "[$Rolle] Guard: chirurgischer Rollback vollzogen — AUSGENOMMEN die Rohmaterial-Zone (siehe oben, von Hand prüfen)."
    } else {
        Team-Fehler "[$Rolle] Guard: chirurgischer Rollback vollzogen."
    }
    $script:TEAM_GUARD_BEFUND = 'rollback'
    return $false
}

function team_guard_urteil {
    <#
      BL-16 Ebene 2: Ein Guard-Uebergriff kassiert den UEBERGRIFF, nicht die
      Arbeit. Liegt das eigentliche Ergebnis der Rolle vor, ist die Leistung
      erbracht — der Grenzuebertritt ist bereits chirurgisch zurueckgerollt und
      laut gemeldet, und ein zusaetzlicher Fehlschlag bestraft nur noch das
      Falsche: Er speist den Stagnationszaehler und stoppt den Lauf. Genau so
      ging im Feld ein fertiger, korrekter Ermittlungsbericht als "Aufruf
      fehlgeschlagen" durch.
    #>
    param([string]$Rolle, [int]$Uebergriff, [int]$Ergebnis)
    if ($Uebergriff -eq 0) { return $true }
    # BL-287: Hat sich NUR die Rohmaterial-Zone geaendert, wurde nichts
    # zurueckgerollt — und meistens war es der Stakeholder selbst, der dort
    # waehrend des Laufs ablegt, wie vorgesehen. Die Meldung sagt, was war,
    # und die Runde zaehlt.
    if ($script:TEAM_GUARD_BEFUND -eq 'rohmaterial') {
        Team-Fehler "[$Rolle] Rohmaterial-Zone verändert (siehe oben), zurückgerollt wurde nichts. Stammt die Änderung vom Stakeholder, ist nichts zu tun."
        return $true
    }
    if ($Ergebnis -eq 1) {
        Team-Fehler "[$Rolle] Guard-Übergriff kassiert, Ergebnis zählt — die Arbeit ist geleistet, zurückgerollt wurde nur der Grenzübertritt."
        return $true
    }
    Team-Fehler "[$Rolle] Guard-Übergriff UND kein vollständiges Ergebnis — Aufruf gilt als gescheitert."
    return $false
}

# --- Substanz-Anker fuer Frank ------------------------------------------------
function team_diff_beruehrt_fund {
    # HM-29: Franks Dreisatz prueft sonst nur FORM (Promise, Commit-Muster,
    # Beutebuch-Status), nie ob der committete Diff mit dem gemeldeten Fund zu
    # tun hat. Nennt der Fund KEINE Datei, gilt die Pruefung als bestanden —
    # kein falscher Blocker bei rein beschreibenden Funden.
    param([string]$Hm, [string]$Start)
    $fundDateien = @(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('dateien', $Hm) 2>$null)
    $fundDateien = @($fundDateien | Where-Object { $_ })
    if (-not $fundDateien.Count) { return $true }
    $diffDateien = @(& git diff --name-only $Start HEAD 2>$null)
    foreach ($f in $fundDateien) {
        foreach ($d in $diffDateien) {
            if ($d -and $d.EndsWith($f)) { return $true }
        }
    }
    return $false
}

function team_reproducer_liegt_vor {
    <#
      BL-28: Der Substanz-Anker oben besteht, sobald IRGENDEINE im Fundblock
      referenzierte Datei im Diff liegt — und das ist regelmaessig die
      Produktivdatei, die der Fix ohnehin anfasst. Im Feld reservierte HM-30
      einen Reproducer-Pfad, Franks Fix beruehrte CHANGELOG und Produktivdatei,
      die Testdatei entstand NIE, und der Anker war zufrieden.

      Diese Funktion prueft die EINE Datei, deren Zweck die Absicherung ist.
      $true, wenn sie existiert ODER der Fund keine lesbare Reproducer-Zeile
      traegt (dafuer ist der Lint VOR dem Lauf zustaendig, BL-29 — nicht diese
      Pruefung nach dem Lauf). $false nur im benannten Fall: Pfad reserviert,
      Datei nicht angelegt.
    #>
    param([string]$Hm)
    $pfad = Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('reproducer', $Hm) 2>$null
    if (-not $pfad) { return $true }
    $pfad = ([string]$pfad).Trim()
    if (-not $pfad) { return $true }
    if (Test-Path -LiteralPath $pfad) { return $true }
    return $false
}

# --- Steuerzeichen im Ergebnis einer schreibenden Rolle (BL-327) -------------
function team_steuerzeichen_pruefen {
    <#
      Prueft die Dateien der Commits <Start>..HEAD im committeten Stand
      (team/tools/steuerzeichen.py). $true = sauber ODER nicht pruefbar (dann
      gemeldet) · $false = Fund — Datei:Zeile, Byte und wahrscheinliches
      Escape stehen auf stderr.

      Ein Backslash-Escape im Code wurde auf dem Weg in die Datei zum
      Steuerzeichen; aus der Wortgrenze eines regulaeren Ausdrucks wurde 0x08,
      und die Zusicherung konnte nie mehr rot werden. Den Guard-Abgleich
      fahren nur Red Team und Axel — das Zeichen schreiben Frank und Ralph,
      also wird dort geprueft, wo ihre Arbeit bewertet wird. Ausfuehrlich in
      der bash-Fassung.

      Kann die Pruefung nicht laufen, wird das GEMELDET und nicht als Fund
      gewertet: Ein Werkzeugfehler ist kein Fehler der Rolle.
    #>
    param([string]$Rolle, [string]$Start)
    $werkzeug = Join-Path $PSScriptRoot 'tools/steuerzeichen.py'
    # Der Interpreter wie beim Kosten-Werkzeug; ohne Konfiguration (Harnisch,
    # fremder Wirt) der erste, den es hier wirklich gibt.
    $py = $null
    $kandidaten = @(@(($TEAM_KOSTEN_TOOL -split '\s+') | Where-Object { $_ })[0],
                    $env:TEAM_PYTHON, 'python', 'python3') | Where-Object { $_ }
    foreach ($k in $kandidaten) {
        if (Get-Command $k -CommandType Application -ErrorAction SilentlyContinue) { $py = $k; break }
    }
    if (-not (Test-Path -LiteralPath $werkzeug -PathType Leaf) -or -not $Start -or -not $py) {
        Team-Fehler "[$Rolle] Steuerzeichen-Prüfung: Werkzeug, Interpreter oder Startstand fehlt — NICHT geprüft (Kit-BL-327)."
        return $true
    }
    $global:LASTEXITCODE = 0
    $aus = @()
    try { $aus = @(& $py $werkzeug 'pruefen' '--seit' $Start 2>$null) } catch { $global:LASTEXITCODE = 99 }
    $rc = $LASTEXITCODE
    if ($rc -eq 0) {
        foreach ($z in $aus) { Team-Fehler "[$Rolle] $z" }
        return $true
    }
    if ($rc -eq 3) {
        Team-Fehler "[$Rolle] STEUERZEICHEN im Ergebnis dieses Laufs (Kit-BL-327):"
        foreach ($z in $aus) { Team-Fehler "  $z" }
        return $false
    }
    foreach ($z in $aus) { Team-Fehler "  $z" }
    Team-Fehler "[$Rolle] Steuerzeichen-Prüfung lief nicht (Exit $rc) — NICHT geprüft (Kit-BL-327)."
    return $true
}

function team_reproducer_gegenprobe {
    <#
      BL-351: Franks Gegenprobe als Mechanik — ausfuehrlich in der
      bash-Fassung. Gibt den Stand fuer das Beutebuch zurueck, wenn der
      Reproducer schon OHNE den Fix gruen ist (Befund); sonst '' — bestanden,
      nicht geprueft oder nicht konfiguriert, alles gemeldet. Die Logik steht
      einmal, in team/tools/gegenprobe.py.
    #>
    param([string]$Rolle, [string]$Hm, [string]$Start)
    $pfad = "$(@(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('reproducer', $Hm) 2>$null)[0])".Trim()
    if (-not $pfad) { return '' }
    $werkzeug = Join-Path $PSScriptRoot 'tools/gegenprobe.py'
    $py = $null
    $kandidaten = @(@(($TEAM_KOSTEN_TOOL -split '\s+') | Where-Object { $_ })[0],
                    $env:TEAM_PYTHON, 'python', 'python3') | Where-Object { $_ }
    foreach ($k in $kandidaten) {
        if (Get-Command $k -CommandType Application -ErrorAction SilentlyContinue) { $py = $k; break }
    }
    if (-not (Test-Path -LiteralPath $werkzeug -PathType Leaf) -or -not $py) {
        Team-Fehler "[$Rolle] Gegenprobe NICHT gefahren: team/tools/gegenprobe.py oder der Interpreter fehlt (Kit-BL-351)."
        return ''
    }
    if (-not $TEAM_EINZELTEST) {
        Team-Fehler "[$Rolle] Gegenprobe NICHT gefahren: TEAM_EINZELTEST ist leer — ob $pfad ohne den Fix rot ist, prüft niemand (Kit-BL-351)."
        $smoke = if ($TEAM_SMOKE_TEST) { $TEAM_SMOKE_TEST } else { '' }
        $vorschlag = "$(@(& $py $werkzeug 'vorschlag' '--smoke' $smoke 2>$null)[0])".Trim()
        if ($vorschlag) { Team-Fehler "  Vorschlag für team.config.ps1: `$TEAM_EINZELTEST = '$vorschlag'" }
        return ''
    }
    $frist = if ($TEAM_SMOKE_TEST_TIMEOUT) { "$TEAM_SMOKE_TEST_TIMEOUT" } else { '600' }
    $global:LASTEXITCODE = 0
    $aus = @(& $py $werkzeug 'pruefen' '--datei' $pfad '--start' $Start '--befehl' $TEAM_EINZELTEST '--frist' $frist 2>$null)
    $rc = $LASTEXITCODE
    foreach ($z in $aus) { Team-Fehler "[$Rolle] $z" }
    if ($rc -eq 3) {
        return "Der Reproducer $pfad ist schon ohne den Fix grün — die Prämisse des Funds trägt nicht (Kit-BL-351)"
    }
    return ''
}

function team_changelog_pruefen {
    <#
      BL-369: Stehen die CHANGELOG-Eintraege der Commits <Start>..HEAD im
      [Unreleased]-Block? Nach einem Versionsschnitt fand eine Rolle die
      Ueberschrift `### Fixes` nur unter der alten Version und trug dort ein —
      im Feld drei von fuenf Fixen und sechs von sieben Stufen. Ein Hinweis,
      kein Urteil (Entscheid des Owners): kein Rueckgabewert, kein Exit, kein
      Rollback. Die Logik steht in team/tools/changelog.py, fuer beide Bahnen
      gleich; $Zusatz ist '--fund HM-N' (Frank) oder '--verlangt' (Ralph).
      Mit -Zurueck kommen die Zeilen zurueck, statt auf stderr zu stehen: Die
      Vollautomatik schreibt ihr Lauf-Log ueber Log, nicht ueber stderr.
    #>
    # Positionen ausdruecklich: Rolle und Start positionell, -Zurueck nur
    # benannt, alles Weitere ('--fund', 'HM-7') sammelt $Zusatz.
    param([Parameter(Position = 0)][string]$Rolle,
          [Parameter(Position = 1)][string]$Start,
          [switch]$Zurueck,
          [Parameter(ValueFromRemainingArguments = $true)][string[]]$Zusatz)
    $werkzeug = Join-Path $PSScriptRoot 'tools/changelog.py'
    $py = $null
    $kandidaten = @(@(($TEAM_KOSTEN_TOOL -split '\s+') | Where-Object { $_ })[0],
                    $env:TEAM_PYTHON, 'python', 'python3') | Where-Object { $_ }
    foreach ($k in $kandidaten) {
        if (Get-Command $k -CommandType Application -ErrorAction SilentlyContinue) { $py = $k; break }
    }
    if (-not (Test-Path -LiteralPath $werkzeug -PathType Leaf) -or -not $Start -or -not $py) { return }
    $datei = if ($TEAM_CHANGELOG) { $TEAM_CHANGELOG } else { 'CHANGELOG.md' }
    $global:LASTEXITCODE = 0
    $aus = @()
    try {
        # Wie bei team_steuerzeichen_pruefen: die Hinweise auf stdout
        # einsammeln, stderr verwerfen — eine stderr-Zeile wird unter
        # ErrorActionPreference 'Stop' sonst zum Fehlerobjekt.
        $aus = @(& $py $werkzeug 'pruefen' '--seit' $Start '--datei' $datei @($Zusatz | Where-Object { $_ }) 2>$null)
    } catch { $global:LASTEXITCODE = 99 }
    $rc = $LASTEXITCODE
    if ($rc -eq 0) { return }
    $zeilen = @()
    if ($rc -eq 3) {
        $zeilen += "[$Rolle] Hinweis (sperrt nicht) — CHANGELOG (Kit-BL-369):"
        foreach ($z in $aus) { $zeilen += "  $z" }
    } else {
        foreach ($z in $aus) { $zeilen += "  $z" }
        $zeilen += "[$Rolle] CHANGELOG-Prüfung lief nicht (Exit $rc) — NICHT geprüft (Kit-BL-369)."
    }
    if ($Zurueck) { return $zeilen }
    foreach ($z in $zeilen) { Team-Fehler $z }
}

function team_konsolenprobe {
    <#
      BL-353: Faehrt den Smoke-Test einmal in einer EIGENEN Konsole mit
      eingeschaltetem Strg+C (team/tools/konsolenprobe.py). Rueckgabe:
      @{ Rc = 0 gruen · 3 rot · sonst nicht geprueft; Text = die Zeile des
      Werkzeugs }. Die Ausgabe des Smoke-Tests steht in $Ausgabe. Ausserhalb
      von Windows tut das Werkzeug nichts und meldet 0.
    #>
    param([string]$Ausgabe)
    $werkzeug = Join-Path $PSScriptRoot 'tools/konsolenprobe.py'
    $py = $null
    $kandidaten = @(@(($TEAM_KOSTEN_TOOL -split '\s+') | Where-Object { $_ })[0],
                    $env:TEAM_PYTHON, 'python', 'python3') | Where-Object { $_ }
    foreach ($k in $kandidaten) {
        if (Get-Command $k -CommandType Application -ErrorAction SilentlyContinue) { $py = $k; break }
    }
    if (-not (Test-Path -LiteralPath $werkzeug -PathType Leaf) -or -not $py) {
        return [pscustomobject]@{ Rc = 1; Text = 'Werkzeug oder Interpreter fehlt.' }
    }
    $frist = if ("$TEAM_SMOKE_TEST_TIMEOUT" -match '^\d+$') { "$TEAM_SMOKE_TEST_TIMEOUT" } else { '600' }
    $global:LASTEXITCODE = 0
    $aus = @()
    try {
        # Der Befehl laeuft in DIESEM Interpreter, wie im Terminal des
        # Menschen getippt — nicht ueber cmd.exe, das ein .\smoke.ps1 nicht
        # kennt.
        $pwshPfad = (Get-Process -Id $PID).Path
        $aus = @(& $py $werkzeug 'pruefen' '--befehl' $TEAM_SMOKE_TEST '--frist' $frist '--ausgabe' $Ausgabe '--schale' 'pwsh' '--pwsh' $pwshPfad 2>$null)
    } catch {
        return [pscustomobject]@{ Rc = 1; Text = "$_" }
    }
    $rc = $LASTEXITCODE
    return [pscustomobject]@{ Rc = $rc; Text = ($aus -join ' ') }
}

function team_auswerteregel_pruefen {
    <#
      BL-375: Fuegt der Diff <Start>..HEAD einer Produktdatei eine Zeile mit
      dem Log-Praefix hinzu oder aendert er eine, ohne die Auswerteregel zu
      beruehren? Ein Hinweis, kein Urteil; ohne beide Werte keine Pruefung.
      Die Logik steht in team/tools/auswerteregel.py. Ausfuehrlich in der
      bash-Fassung.
    #>
    param([string]$Rolle, [string]$Start)
    if (-not $TEAM_LAUFZEIT_AUSWERTUNG -or -not $TEAM_LAUFZEIT_PRAEFIX -or -not $Start) { return }
    $werkzeug = Join-Path $PSScriptRoot 'tools/auswerteregel.py'
    $py = $null
    $kandidaten = @(@(($TEAM_KOSTEN_TOOL -split '\s+') | Where-Object { $_ })[0],
                    $env:TEAM_PYTHON, 'python', 'python3') | Where-Object { $_ }
    foreach ($k in $kandidaten) {
        if (Get-Command $k -CommandType Application -ErrorAction SilentlyContinue) { $py = $k; break }
    }
    if (-not (Test-Path -LiteralPath $werkzeug -PathType Leaf) -or -not $py) { return }
    $code = @(@("$TEAM_PRODUKTIVCODE", "$TEAM_WEITERER_CODE") -join ' ' -split '\s+' | Where-Object { $_ })
    if (-not $code.Count) { $code = @('.') }
    $global:LASTEXITCODE = 0
    $aus = @()
    try {
        $aus = @(& $py $werkzeug 'pruefen' '--seit' $Start '--praefix' $TEAM_LAUFZEIT_PRAEFIX '--regel' $TEAM_LAUFZEIT_AUSWERTUNG '--code' @code 2>$null)
    } catch { $global:LASTEXITCODE = 99 }
    $rc = $LASTEXITCODE
    if ($rc -eq 0) { return }
    if ($rc -eq 3) {
        Team-Fehler "[$Rolle] Hinweis (sperrt nicht) — Auswerteregel (Kit-BL-375):"
        foreach ($z in $aus) { Team-Fehler "  $z" }
        return
    }
    foreach ($z in $aus) { Team-Fehler "  $z" }
    Team-Fehler "[$Rolle] Prüfung der Auswerteregel lief nicht (Exit $rc) — NICHT geprüft (Kit-BL-375)."
}

function team_eskalation_sichern {
    <#
      BL-372: Frank hat den Fund auf 'an Mensch eskaliert' gesetzt — ein
      eigener Ausgang, die Fix-Phase nimmt den naechsten Fund. Damit der auf
      einem sauberen Baum beginnt: (1) die Statusaenderung im Beutebuch wird
      committet, falls Frank es nicht selbst getan hat; (2) was der Lauf sonst
      UNcommittet liegen liess, wird verworfen, seine Commits bleiben
      (dieselbe Abwaegung wie BL-214). Fremde Arbeit vom Start bleibt
      (team_fremd_ausfiltern). Ausfuehrlich in der bash-Fassung.
    #>
    param([string]$Rolle, [string]$Fund)
    if (@(& git status --porcelain -- $TEAM_BEUTEBUCH 2>$null | Where-Object { $_ }).Count) {
        team_eigene_stagen $TEAM_BEUTEBUCH | Out-Null
        & git commit -q -m "docs(beute): $Fund an den Menschen eskaliert (Kit-BL-372)" 2>$null | Out-Null
    }
    $pfade = @()
    foreach ($z in @(& git status --porcelain 2>$null)) {
        if ($z -and $z.Length -ge 4) { $pfade += $z.Substring(3) }
    }
    $pfade = @($pfade | Sort-Object -Unique |
               Where-Object { $_ -notmatch $TEAM_GUARD_LAUFZEIT -and $_ -notmatch $TEAM_GUARD_IGNORIERT })
    $pfade = @(team_fremd_ausfiltern $pfade)
    if (-not $pfade.Count) { return }
    Team-Fehler "[$Rolle] ${Fund}: Uncommittetes dieses Laufs verworfen — die Commits bleiben (Kit-BL-372):"
    foreach ($p in $pfade) { Team-Fehler "  $p" }
    $head = "$(& git rev-parse HEAD 2>$null)".Trim()
    team_pfade_zuruecksetzen $Rolle $head $pfade | Out-Null
}

# --- Vierter Ausgang: Sitzung beendet, Auftrag unquittiert (BL-41) ------------
function team_quittung_fehlt_melden {
    <#
      Neben Erfolg, echtem Fehler und Session-Limit gibt es einen vierten
      Ausgang: Die Rolle beendet ihre Antwort freiwillig, ohne den Auftrag zu
      quittieren — typischerweise, weil sie einen Hintergrund-Task/Wakeup
      gestartet hat und auf eine Benachrichtigung wartet. BL-337: Headless
      haelt die CLI die Sitzung dafuer bis zu zehn Minuten offen, stoppt den
      Task und weckt die Rolle mit seiner Meldung; die Quittung fehlt
      trotzdem oft. Das JSON traegt dann subtype=success, is_error=false — fuer
      team_result_is_error ein sauberer Erfolg. Nur das fehlende Promise
      verraet den Fall.

      NICHT auf Vokabeln geprueft: Die Vorfaelle formulierten es jedes Mal
      anders; die naechste Variante schreibt jemand morgen. Geprueft wird die
      STRUKTUR — kein Promise, aber das Log erklaert sich selbst fuer
      erfolgreich.

      $true = benannter Fall erkannt und gemeldet · $false = gewoehnlicher
      Fehlschlag (der Aufrufer meldet dann wie bisher).
    #>
    param([string]$Rolle, [string]$Datei, [string]$Was,
          [Parameter(ValueFromRemainingArguments = $true)][string[]]$Schritte = @())
    if (-not (team_result_meldet_erfolg $Datei)) { return $false }
    Team-Fehler "[$Rolle] STUFE FERTIG, QUITTUNG FEHLT (Kit-BL-41) — $Was"
    Team-Fehler "  Das Log meldet sich selbst als Erfolg (subtype=success, is_error=false), gibt aber"
    Team-Fehler "  keine Quittung. Das ist der benannte vierte Ausgang: Die Sitzung hat sich beendet,"
    Team-Fehler "  meist nach dem Warten auf einen Hintergrund-Task/Monitor/Wakeup — headless hält die CLI die Sitzung dafür bis zu zehn Minuten offen und stoppt ihn dann (Kit-BL-337)."
    Team-Fehler "  Die Arbeit ist in diesem Fall meist FERTIG — viermal im Feld, 19,47 USD. Prüfe in"
    Team-Fehler "  dieser Reihenfolge, BEVOR du neu startest (ein Neulauf wirft die bezahlte Arbeit weg):"
    foreach ($s in $Schritte) { Team-Fehler "    - $s" }
    # BL-201: siehe die bash-Fassung — im Feld loeste den Fall ALLEIN das
    # Feld `result` im Lauf-Log, und die Anleitung erwaehnte es nirgends.
    Team-Fehler "  Log: $Datei"
    Team-Fehler "  Lies dort ZUERST das Feld ``result`` — die Rolle sagt darin meist selbst,"
    Team-Fehler "  worauf sie gewartet hat. Neunmal im Feld stand dort das Warten auf einen"
    Team-Fehler "  Hintergrundlauf, und kein einziger erfolgreicher Lauf zeigte dieses Muster."
    return $true
}

function team_smoke_parallel_lauf {
    <#
      $true  = ein ZWEITER Lauf des Verifikationsbefehls ist nachweisbar
      $false = keiner nachweisbar (das schliesst "auf diesem Wirt nicht
               feststellbar" ein — im Zweifel bleibt es beim bisherigen
               Verhalten)

      WARUM ES SIE GIBT (BL-207, Feld B 2026-08-28): Die Selbstpruefung
      startete den Verifikationsbefehl bedingungslos ein zweites Mal. Im Feld
      lief der Hintergrund-pytest der Rolle noch, als die Selbstpruefung IHREN
      eigenen startete. Zwei gleichzeitige Testlaeufe kollidieren
      (SQLite-Dateien, Ports, Electron-userData); die Selbstpruefung meldete
      daraufhin ROT fuer einen Baum, der allein gefahren gruen war (199 passed,
      im Closeout nachgemessen) — und schickte den Menschen per BL-61-Text
      ausdruecklich auf die falsche Faehrte "Testaufbau". Wer ihr geglaubt und
      die Stufe neu gebaut haette, haette 2,36 USD bezahlte, fertige Arbeit
      weggeworfen.

      Eine Selbstpruefung, die im Zweifel "rot" BEHAUPTET, ist schlimmer als
      eine, die schweigt. Deshalb: erkannter Parallellauf ⇒ UNBEKANNT.

      Die gefundene Zeile wird mitgegeben ($TEAM_SMOKE_PARALLEL_ZEILE), damit
      ein Fehlalarm — ein Dauerlaeufer, der den Befehl in seiner Kommandozeile
      traegt — in einem Blick als solcher erkennbar ist statt als Raetsel.
    #>
    $script:TEAM_SMOKE_PARALLEL_ZEILE = ''
    # BL-315: Seit BL-232 verifizieren die Stufen mit TEAM_SMOKE_TEST_SCHNELL
    # — der verwaiste Lauf einer Rolle traegt dann DIESEN Befehl. Gesucht
    # wird deshalb nach beiden.
    $muster = @(@($TEAM_SMOKE_TEST, $TEAM_SMOKE_TEST_SCHNELL) | Where-Object { $_ })
    if (-not $muster.Count) { return $false }
    $zeilen = @()
    try {
        $zeilen = @(Get-CimInstance Win32_Process -ErrorAction Stop |
                    Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine } |
                    ForEach-Object { $_.CommandLine })
    } catch {
        # Nicht-Windows-Wirt: Win32_Process gibt es dort nicht.
        # `& ps` waere hier die Falle: `ps` ist in PowerShell ein ALIAS fuer
        # Get-Process, auch unter Linux. Der Aufruf ginge also nie an das
        # externe Programm, sondern an ein Cmdlet, das `-eo` nicht kennt — der
        # Rueckfall waere still tot. Deshalb das Programm ausdruecklich.
        try {
            $psBin = (Get-Command ps -CommandType Application -ErrorAction Stop |
                      Select-Object -First 1).Source
            $zeilen = @(& $psBin -eo args= 2>$null | Where-Object { $_ })
        } catch { $zeilen = @() }
    }
    if (-not $zeilen.Count) { return $false }
    $treffer = @($zeilen | Where-Object {
        $zeile = $_
        @($muster | Where-Object { $zeile.Contains($_) }).Count -gt 0
    })
    if (-not $treffer.Count) { return $false }
    $script:TEAM_SMOKE_PARALLEL_ZEILE = $treffer[0]
    return $true
}

function team_selbstpruefung_wartefrist {
    # BL-315: Wie lange die Selbstpruefung auf einen laufenden
    # Verifikationslauf wartet, bevor sie UNBEKANNT meldet. Default ist die
    # Frist, die ein Smoke-Test ueberhaupt brauchen darf — der verwaiste Lauf
    # hat dann schon einen Teil davon hinter sich. TEAM_SELBSTPRUEFUNG_WARTEN=0
    # schaltet das Warten ab (das alte Verhalten).
    foreach ($kandidat in @($env:TEAM_SELBSTPRUEFUNG_WARTEN, "$TEAM_SMOKE_TEST_TIMEOUT")) {
        $wert = 0
        if ("$kandidat" -match '^\d+$' -and [int]::TryParse("$kandidat", [ref]$wert)) { return $wert }
    }
    return 600
}

function team_smoke_umgebung_pruefen {
    <#
      BL-320: Kann der Befehl in dieser Umgebung ueberhaupt laufen? Traegt er
      pytest-xdist-Optionen und fehlt xdist im Interpreter, bricht pytest am
      Parser ab — und die Selbstpruefung meldete "ROT, kein Flackern" und
      schickte den Menschen in den Produktivcode. Im Feld dreimal lokal
      nachgetragen und dreimal von einem Update entfernt.

      $true = kein Befund ODER nicht feststellbar (im Zweifel nichts
      behaupten) · $false = Befund, Text auf stderr. Die Pruefung selbst
      steckt im geteilten Werkzeug, damit beide Bahnen dieselbe fahren;
      team_smoke_umgebung_befund liefert ihren Text (leer = kein Befund).
    #>
    param([string]$Befehl)
    $befund = @(team_smoke_umgebung_befund $Befehl)
    if (-not $befund.Count) { return $true }
    foreach ($z in $befund) { Team-Fehler "    $z" }
    return $false
}

function team_smoke_umgebung_befund {
    param([string]$Befehl)
    $werkzeug = Join-Path $PSScriptRoot 'tools/smoke_warten.py'
    if (-not (Test-Path -LiteralPath $werkzeug)) { return @() }
    # Der Interpreter wie beim Kosten-Werkzeug; ohne Konfiguration (Harnisch,
    # fremder Wirt) der erste, den es hier wirklich gibt.
    $py = $null
    $kandidaten = @(@(($TEAM_KOSTEN_TOOL -split '\s+') | Where-Object { $_ })[0],
                    $env:TEAM_PYTHON, 'python', 'python3') | Where-Object { $_ }
    foreach ($k in $kandidaten) {
        if (Get-Command $k -CommandType Application -ErrorAction SilentlyContinue) { $py = $k; break }
    }
    if (-not $py) { return @() }
    $global:LASTEXITCODE = 0
    try { $aus = @(& $py $werkzeug 'umgebung' '--befehl' $Befehl 2>$null) } catch { return @() }
    if ($LASTEXITCODE -ne 3) {
        # BL-363: Kein Befund, aber ein Hinweis (eine pyproject.toml, die
        # dieses Python nicht lesen kann) — er geht auf stderr, nicht in den
        # Befund (siehe lib.sh).
        if ($LASTEXITCODE -eq 0) {
            foreach ($z in $aus) { if ("$z".Trim()) { Team-Fehler "    $z" } }
        }
        return @()
    }
    return $aus
}

# BL-301: Beim Laden ANLEGEN, nicht erst in der Funktion. Export-ModuleMember
# exportiert nur, was beim Laden existiert — eine erst spaeter angelegte
# Variable sah ralph.ps1 nie, und die Weiche dort blieb blind.
$TEAM_SELBSTPRUEFUNG_LEER = 0

function team_quittung_selbstpruefung {
    <#
      BL-110: Die Erkennung oben ist richtig, aber sie haelt den Lauf an und
      legt einem Menschen eine Pruefliste vor, deren Schritte IMMER dieselben
      sind. Im Feld ist der Fall in NEUN Kaskaden aufgetreten und JEDES Mal
      lautete das Ergebnis "Arbeit fertig, nur die Quittung fehlt". Eine
      Pruefliste, die neunmal dasselbe ergibt, ist eine Funktion, die noch
      niemand geschrieben hat.

      WAS SIE NICHT TUT: auf Verdacht quittieren. Faellt auch nur eine Pruefung
      durch, gibt sie $false zurueck und der Aufrufer meldet unveraendert an
      den Menschen. Der teure Fehler waere, eine unfertige Stufe
      durchzuwinken — deshalb ist jede Pruefung ein UND, keine Mehrheit, und im
      Zweifel gilt "nicht bestanden".
    #>
    param([string]$Rolle, [string]$Stufe)
    # BL-301 (Befund 2): Der Aufrufer muss wissen, ob die Pruefung an "nichts
    # hinterlassen" scheiterte — sonst druckt er den Plan des vierten
    # Ausgangs samt "N+1 eintragen", also den Rat, eine nie gebaute Stufe zu
    # quittieren.
    $script:TEAM_SELBSTPRUEFUNG_LEER = 0
    if ($env:TEAM_QUITTUNG_AUTO -eq '0') { return $false }
    $testOrdner = if ($TEAM_TEST_ORDNER) { $TEAM_TEST_ORDNER } else { 'tests/' }

    Team-Fehler "[$Rolle] Selbstprüfung des vierten Ausgangs (Kit-BL-41) für Stufe ${Stufe}:"

    # (1) Hat die Sitzung ueberhaupt etwas hinterlassen? Ohne Arbeit gibt es
    #     nichts zu quittieren — dann ist es kein "fertig ohne Quittung",
    #     sondern eine Stufe, die nie angefangen hat.
    # BL-269: Laufzeitartefakte (das eigene Log dieser Stufe, .ralph-logs/)
    # sind keine Arbeit — ohne Filter galt eine Sitzung, die nichts gebaut
    # hatte, in jedem Projekt ohne die gitignore-Zeile als "Arbeit vorhanden".
    # --untracked-files=all: Sonst meldet git einen neuen Ordner als EINEN
    # Eintrag (`app/`), und ein Testordner darin (`app/tests/`) gilt in (2)
    # als nicht beruehrt.
    $uncommittet = @(& git status --porcelain --untracked-files=all 2>$null | Where-Object { $_ } |
                     ForEach-Object { $_.Substring(3) } |
                     Where-Object { $_ -notmatch $TEAM_GUARD_LAUFZEIT -and
                                    $_ -notmatch $TEAM_GUARD_IGNORIERT })
    $betreff = & git log -1 --pretty=%s 2>$null
    $hatArbeit = $uncommittet.Count -gt 0 -or
                 ($betreff -and ($betreff -like "*stufe$Stufe*" -or $betreff -like "*Stufe $Stufe*"))
    if (-not $hatArbeit) {
        Team-Fehler "    ✗ Kein Commit für Stufe $Stufe und keine uncommitteten Änderungen."
        Team-Fehler "      Die Sitzung hat nichts hinterlassen — das ist NICHT der vierte Ausgang."
        $script:TEAM_SELBSTPRUEFUNG_LEER = 1
        return $false
    }
    Team-Fehler "    ✓ Arbeit vorhanden (uncommittet und/oder Commit der Stufe)."

    # (2) BL-135: Gibt es eine ZUSICHERUNG? Genau der Punkt, an dem die
    #     Pruefliste fuer den Menschen blind war. Eine Stufe, die Produktivcode
    #     baut und keine einzige Testdatei beruehrt, ist nicht fertig — egal wie
    #     gruen der Baum ist, denn der Bestand deckt das Neue nicht ab.
    if ($uncommittet.Count) {
        # Schon ohne Statusspalte (siehe oben) — ein zweites Abschneiden
        # machte aus `tests/` ein `ts/`, und jede Stufe galt als ungesichert.
        $dateien = $uncommittet
    } else {
        $dateien = @(& git show --name-only --pretty=format: HEAD 2>$null | Where-Object { $_ })
    }
    $hatZusicherung = @($dateien | Where-Object { $_ -match "^`"?$([regex]::Escape($testOrdner))" }).Count -gt 0
    if (-not $hatZusicherung) {
        Team-Fehler "    ✗ Keine Datei unter $testOrdner berührt (Kit-BL-135)."
        Team-Fehler "      Die Stufe hat keine nachweisbare Zusicherung — grüner Baum beweist hier"
        Team-Fehler "      nichts, weil der Bestand das Neue nicht prüft. Das gehört an den Menschen."
        return $false
    }
    Team-Fehler "    ✓ Zusicherung vorhanden — mindestens eine Datei unter $testOrdner berührt (Kit-BL-135)."

    # (3) Ist der Baum gruen? Der teuerste, aber unverzichtbare Schritt.
    if (-not $TEAM_SMOKE_TEST) {
        Team-Fehler "    ✗ Kein TEAM_SMOKE_TEST konfiguriert — ohne Verifikationsbefehl wird nicht"
        Team-Fehler "      automatisch quittiert."
        return $false
    }
    # BL-232: Verifiziert wird mit dem STUFEN-Befehl (schnell, wenn
    # konfiguriert). Die Messung ist die ZWEITE desselben Stands — die Rolle
    # hat ihn selbst gefahren; sie bleibt, wird aber BENANNT und gemessen.
    $smoke = if ($TEAM_SMOKE_TEST_SCHNELL) { $TEAM_SMOKE_TEST_SCHNELL } else { $TEAM_SMOKE_TEST }
    # BL-320: Kann dieser Befehl hier ueberhaupt laufen? Sonst ist der Baum
    # nicht rot, sondern ungeprueft — und die Meldung muss das sagen.
    if (-not (team_smoke_umgebung_pruefen $smoke)) {
        Team-Fehler "      Es wird NICHT automatisch quittiert: Der Baum ist nicht rot, er ist ungeprüft."
        return $false
    }
    # BL-207: Kein zweiter Lauf neben einen laufenden stellen. Zwei
    #     gleichzeitige Testlaeufe kollidieren, und das Ergebnis waere eine
    #     Eigenschaft der MASCHINE statt eine des Codes.
    # BL-315: ...aber auch nicht aufgeben. Der laufende ist meist der der
    #     Rolle, die ihn gestartet und nicht abgewartet hat (im Feld schob sie
    #     sogar die Warteschleife in den Hintergrund) — das Warten ist genau
    #     der Schritt, den sie nicht geschafft hat. Die Selbstpruefung uebernimmt
    #     ihn, bis zur Frist, und misst danach selbst.
    if (team_smoke_parallel_lauf) {
        $frist = team_selbstpruefung_wartefrist
        $t0w = [DateTime]::UtcNow
        if ($frist -gt 0) {
            Team-Fehler "    … Es läuft noch ein Verifikationslauf — meist der der Rolle, die ihn gestartet und nicht abgewartet hat."
            Team-Fehler "      Gefunden: $TEAM_SMOKE_PARALLEL_ZEILE"
            Team-Fehler "      Die Selbstprüfung wartet bis zu $frist s auf sein Ende, statt einen zweiten danebenzustellen (Kit-BL-315) …"
        }
        $laeuft = $true
        $gemeldet = 0
        while ($laeuft) {
            $vergangen = [int]([DateTime]::UtcNow - $t0w).TotalSeconds
            if ($vergangen -ge $frist) { break }
            if ($vergangen - $gemeldet -ge 60) {
                Team-Fehler "      … läuft nach $vergangen s noch"
                $gemeldet = $vergangen
            }
            Start-Sleep -Seconds 2
            $laeuft = team_smoke_parallel_lauf
        }
        if ($laeuft) {
            Team-Fehler "    ? Es läuft bereits ein Verifikationslauf — Ergebnis UNBEKANNT, nicht rot (Kit-BL-207)."
            if ($frist -gt 0) { Team-Fehler "      Er lief nach $frist s Wartezeit immer noch (Kit-BL-315)." }
            Team-Fehler "      Gefunden: $TEAM_SMOKE_PARALLEL_ZEILE"
            Team-Fehler "      Ein zweiter Lauf daneben kollidiert (Datenbankdateien, Ports,"
            Team-Fehler "      Nutzerverzeichnisse) und meldete ROT für einen Baum, der allein gefahren"
            Team-Fehler "      grün ist. Es wird deshalb NICHT automatisch quittiert und NICHTS behauptet."
            Team-Fehler "      Miss von Hand nach, wenn der laufende Test fertig ist: $TEAM_SMOKE_TEST"
            return $false
        }
        Team-Fehler "    ✓ Der laufende Verifikationslauf ist beendet ($([int]([DateTime]::UtcNow - $t0w).TotalSeconds) s gewartet) — jetzt misst die Selbstprüfung selbst (Kit-BL-315)."
    }
    Team-Fehler "    … Smoke-Test läuft ($smoke) — zweite Messung desselben Stands, die Rolle hat ihn schon gefahren (Kit-BL-232) …"
    $t0 = [DateTime]::UtcNow
    Team-Werkzeug $smoke @() 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) {
        $dauer = [int]([DateTime]::UtcNow - $t0).TotalSeconds
        # BL-232 (3): Flackern vom Regress trennen, BEVOR der Mensch geweckt
        # wird — genau diese Handbewegung loeste den Feldfall auf.
        Team-Fehler "    … ROT nach $dauer s — ein zweiter Lauf trennt Flackern vom Regress (Kit-BL-232) …"
        Team-Werkzeug $smoke @() 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) {
            Team-Fehler "    ? Der zweite Lauf ist GRÜN — das Rot war flackernd oder lastbedingt, nicht reproduzierbar (Kit-BL-232)."
            Team-Fehler "      Nicht automatisch quittiert: Ein flackernder Baum ist ein Befund für den Menschen, kein grüner."
            return $false
        }
        Team-Fehler "    ✗ $smoke ist ROT. Auch der zweite Lauf war rot — kein Flackern."
        Team-Fehler "      Das gehört an den Menschen: Erst prüfen, WO — sind ausschließlich die von"
        Team-Fehler "      DIESER Stufe neu angelegten Testdateien rot, ist der Testaufbau der"
        Team-Fehler "      wahrscheinlichere Schuldige als der Produktivcode (Kit-BL-61)."
        # BL-201: siehe die bash-Fassung — der Befund kann eine Eigenschaft
        # des LAUFS statt des Codes sein.
        Team-Fehler "      ABER: Dieser Befund ist nicht sicher. Wurde der Test vorher als"
        Team-Fehler "      Hintergrundlauf angestossen und nie zu Ende gefuehrt, misst du seinen"
        Team-Fehler "      halben Zustand statt deinen Code. Miss im VORDERGRUND nach, bevor du den"
        Team-Fehler "      Befund verwendest — und lies das Feld ``result`` im Lauf-Log (Kit-BL-201)."
        return $false
    }
    $dauer = [int]([DateTime]::UtcNow - $t0).TotalSeconds
    Team-Fehler "    ✓ $smoke ist grün ($dauer s)."
    # BL-232 (4): Fruehwarnung statt Deckel.
    $frist = 0
    if ([int]::TryParse("$TEAM_SMOKE_TEST_TIMEOUT", [ref]$frist) -and $frist -gt 0 -and ($dauer * 100) -ge ($frist * 75)) {
        Team-Fehler "    ⚠ Die Suite braucht $dauer s — mehr als 75 % von TEAM_SMOKE_TEST_TIMEOUT ($frist s). Wächst sie weiter, reißt sie die Frist (Kit-BL-232). Jetzt planen: TEAM_SMOKE_TEST_SCHNELL für die Stufen oder die Frist anheben."
    }
    Team-Fehler "[$Rolle] Alle drei Prüfungen bestanden — Stufe $Stufe wird automatisch quittiert."
    return $true
}

# --- Der CLI-Aufruf: Stub vorher, Abschluss danach (BL-326) -------------------
# Ausfuehrlich in der bash-Fassung (team_claude_schreiben). WAS IM FELD
# PASSIERT IST (`Feld F`, 2026-10-10, genau diese Bahn): Eine Vollautomatik
# wurde mitten in einer Ralph-Stufe beendet. Team-ClaudeSchreiben schrieb das
# Kostenlog erst nach dem Ende der CLI — also nie. Im Ledger fehlten
# 0,3661 USD, und kein Pruefer zeigte die Luecke.
#
# Der eine Aufruf hat deshalb drei Schritte:
#   1. STUB in $Out: der Ersatzzettel aus BL-46, vorab geschrieben —
#      `team_versuch: "abgebrochen"`, Rolle, Start und eine Sitzungskennung,
#      die als `--session-id` an die CLI geht (ueber sie ist das Transkript
#      spaeter zu finden und mit `kosten.py sitzung-messen` zu messen).
#   2. Die Ausgabe der CLI geht in eine NEBENDATEI, die NICHT auf .json endet:
#      kosten.py liest jedes *.json der Log-Ordner. Seit BL-337 steht darin
#      der Rohstrom (`stream-json`), Zeile fuer Zeile geschrieben, und er
#      bleibt dort liegen.
#   3. Erst der benannte ABSCHLUSSSCHRITT bringt das Ergebnis nach $Out und
#      ersetzt damit den Stub. Endet der Lauf vorher, bleibt der Stub stehen.
#
# Die Umgebung des Aufrufs (BL-362, BL-370) — ausfuehrlich in der
# bash-Fassung: Die CLI bekommt die Sitzungsvariablen des Aufrufers NICHT
# (feste Liste, nachgemessen an einer echten Sitzung, CLI 2.1.332, 17 Namen,
# und CLI 2.1.358, 21 Namen; dieselbe Liste wie in lib.sh), und ihre Auto-Memory ist abgeschaltet. Die
# Werte werden vor dem Aufruf gesichert und im `finally` zurueckgesetzt: Der
# aufrufende Prozess traegt danach wieder alle. Nicht pauschal CLAUDE* —
# CLAUDE_CONFIG_DIR und CLAUDE_CODE_USE_BEDROCK sind gewollt.
$TEAM_SITZUNGSVARIABLEN = @(
    'CLAUDECODE', 'CLAUDE_AGENT_SDK_VERSION', 'CLAUDE_CODE_CHILD_NOTES_DIR',
    'CLAUDE_CODE_CHILD_SESSION', 'CLAUDE_CODE_EMIT_STARTUP_TIMING',
    'CLAUDE_CODE_ENABLE_SDK_FILE_CHECKPOINTING', 'CLAUDE_CODE_ENABLE_TASKS',
    'CLAUDE_CODE_ENTRYPOINT', 'CLAUDE_CODE_EXECPATH',
    'CLAUDE_CODE_HOST_HONORS_DEFAULT_TO_NO_IN_CHROME',
    'CLAUDE_CODE_HOST_HONORS_DEFAULT_TO_NO_IN_DIFF',
    'CLAUDE_CODE_MESSAGING_SOCKET', 'CLAUDE_CODE_MESSAGING_TOKEN',
    'CLAUDE_CODE_PERSONS_COREDUMP_FILTER', 'CLAUDE_CODE_QUESTION_PREVIEW_FORMAT',
    'CLAUDE_CODE_SESSION_ATTENDED', 'CLAUDE_CODE_SESSION_ID',
    'CLAUDE_CODE_STARTER_READS_FOLDER_SETTINGS',
    'CLAUDE_CODE_STARTUP_FAILURE_RESULTS', 'CLAUDE_EFFORT', 'CLAUDE_PID'
)

function Team-ClaudeStub {
    # Schreibt den Stub nach $Out und gibt die Sitzungskennung zurueck. Die
    # Zeit invariant formatiert: Ein Kulturformat schriebe sonst etwa
    # "10.10.2026 21.47" — dieselbe Datei liest die bash-Bahn und kosten.py.
    param([string]$Rolle, [string]$Out)
    $sitzung = [guid]::NewGuid().ToString()
    $stub = [ordered]@{
        is_error = $true; result = ''; total_cost_usd = $null
        team_versuch = 'abgebrochen'; team_rolle = $Rolle
        team_start = (Get-Date).ToString('yyyy-MM-ddTHH:mm:ss', [cultureinfo]::InvariantCulture)
        session_id = $sitzung
    }
    [System.IO.File]::WriteAllText((Team-Pfad $Out), ($stub | ConvertTo-Json -Compress),
        (New-Object System.Text.UTF8Encoding($false)))
    return $sitzung
}

function Team-ClaudeAbschluss {
    <#
      Der benannte Abschlussschritt des CLI-Aufrufs (BL-326). BL-337: Der
      Normalisierer (`kosten.py normalisieren`, fuer beide Bahnen derselbe)
      macht aus dem Rohstrom das EINE Ergebnisobjekt fuer $Out — VOR
      team_versuch_melden. Findet er kein Ergebnis, leert er $Out; dann
      schreibt team_versuch_melden den Ersatzzettel (BL-46). Ohne Werkzeug
      oder Interpreter (ein Harnisch, der nur die Bibliothek kopiert) bleibt
      es beim Umbenennen — das traegt die alte Form, ein einzelnes Objekt.
    #>
    param([string]$Out, [string]$Neben, [string]$Rolle = 'team')
    $werkzeug = Join-Path $PSScriptRoot 'tools/kosten.py'
    $py = $null
    $kandidaten = @(@(($TEAM_KOSTEN_TOOL -split '\s+') | Where-Object { $_ })[0],
                    $env:TEAM_PYTHON, 'python', 'python3') | Where-Object { $_ }
    foreach ($k in $kandidaten) {
        if (Get-Command $k -CommandType Application -ErrorAction SilentlyContinue) { $py = $k; break }
    }
    if ($py -and (Test-Path -LiteralPath $werkzeug -PathType Leaf)) {
        $global:LASTEXITCODE = 0
        & $py $werkzeug 'normalisieren' (Team-Pfad $Neben) (Team-Pfad $Out) '--rolle' $Rolle
        $rc = $LASTEXITCODE
        if ($rc -eq 0 -or $rc -eq 3) { return $true }
        Team-Fehler "[team_claude] WARNUNG: Der Normalisierer endete mit Exit $rc — die Ausgabe der CLI bleibt in '$Neben', der Aufruf gilt als nicht lesbar (Kit-BL-337)."
        [System.IO.File]::WriteAllText((Team-Pfad $Out), '', (New-Object System.Text.UTF8Encoding($false)))
        return $false
    }
    try {
        Move-Item -LiteralPath (Team-Pfad $Neben) -Destination (Team-Pfad $Out) -Force -ErrorAction Stop
        return $true
    } catch {
        Team-Fehler "[team_claude] WARNUNG: Die Ausgabe der CLI ('$Neben') liess sich nicht nach '$Out' bringen — dort steht weiter der Stub (Kit-BL-326)."
        return $false
    }
}

function Team-ClaudeSchreiben {
    <#
      Der EINE Aufruf der CLI (BL-326): Stub nach $Out, Ausgabe der CLI als
      UTF-8 OHNE BOM in die Nebendatei, dann der Abschlussschritt. Gibt den
      Exit-Code der CLI zurueck.

      WARUM NICHT EINFACH `> $Out`: Die Umlenkung schreibt mit der
      Standardkodierung der Sitzung. Unter pwsh 7 ist das heute UTF8NoBOM, unter
      Windows PowerShell 5.1 war es UTF-16LE, und ein `$PSDefaultParameterValues`
      im Benutzerprofil kann es jederzeit umstellen.

      Was daran teuer ist: Diese Datei liest anschliessend team/tools/kosten.py
      mit `json.load`, und Python bricht an einem BOM ab
      ("Unexpected UTF-8 BOM"). kosten.py faengt solche Fehler ab und zaehlt die
      Datei still als 0.0000 — also genau die Fehlerklasse aus BL-46 und BL-55:
      eine bezahlte Stufe erscheint als die billigste der Kaskade, der
      Pro-Stufe-Deckel bekommt keinen Griff, und niemand merkt es.

      Die Kodierung der Kostenlogs darf deshalb nicht an einer Voreinstellung
      haengen. Sie wird hier festgelegt.
    #>
    param([string]$Claude, [string]$Prompt, [string]$Modell, [string]$Out,
          [string[]]$Weitere = @(), [string]$Rolle = 'team')
    $neben = ($Out -replace '\.json$', '') + '.jsonl'
    $sitzung = Team-ClaudeStub $Rolle $Out
    # BL-362: die Sitzungsvariablen des Aufrufers sichern und entfernen;
    # BL-370: die Auto-Memory abschalten. Beides nur fuer diesen Aufruf.
    $gesichert = @{}
    foreach ($name in $TEAM_SITZUNGSVARIABLEN) {
        $wert = [Environment]::GetEnvironmentVariable($name)
        if ($null -ne $wert) {
            $gesichert[$name] = $wert
            Remove-Item -LiteralPath "Env:$name" -ErrorAction SilentlyContinue
        }
    }
    # BL-706: Hintergrundlaeufe sind abgeschaltet statt nur verboten, und die
    # Frist darf ueber zehn Minuten liegen, wenn die Suite sie braucht. $null
    # im Speicher entfernt eine Variable wieder, die der Aufrufer nicht hatte.
    foreach ($name in 'CLAUDE_CODE_DISABLE_AUTO_MEMORY', 'CLAUDE_CODE_DISABLE_BACKGROUND_TASKS', 'BASH_MAX_TIMEOUT_MS') {
        $gesichert[$name] = [Environment]::GetEnvironmentVariable($name)
    }
    $env:CLAUDE_CODE_DISABLE_AUTO_MEMORY = '1'
    $env:CLAUDE_CODE_DISABLE_BACKGROUND_TASKS = '1'
    if ("$TEAM_SMOKE_TEST_TIMEOUT" -match '^\d+$' -and [int]$TEAM_SMOKE_TEST_TIMEOUT -gt 600) {
        $env:BASH_MAX_TIMEOUT_MS = "${TEAM_SMOKE_TEST_TIMEOUT}000"
    }
    # BL-337: stream-json, Zeile fuer Zeile in die Nebendatei statt am Ende
    # gesammelt — endet der Lauf mittendrin, liegt der Strom bis dahin da.
    $schreiber = New-Object System.IO.StreamWriter((Team-Pfad $neben), $false,
        (New-Object System.Text.UTF8Encoding($false)))
    $schreiber.NewLine = "`n"
    $schreiber.AutoFlush = $true
    $code = 0
    try {
        & $Claude -p $Prompt --model $Modell --output-format stream-json --verbose --session-id $sitzung `
            --disallowedTools 'Monitor,ScheduleWakeup,CronCreate' @Weitere |
            ForEach-Object { $schreiber.WriteLine([string]$_) }
        $code = $LASTEXITCODE
    } finally {
        $schreiber.Dispose()
        foreach ($name in $gesichert.Keys) {
            [Environment]::SetEnvironmentVariable($name, $gesichert[$name])
        }
    }
    Team-ClaudeAbschluss $Out $neben $Rolle | Out-Null
    return $code
}

# --- Wiederanlauf nach einem abgebrochenen Rollenaufruf (BL-326) --------------
function Team-AbgebrocheneAufrufe {
    <#
      Die noch nicht gesichteten Stubs in .ralph-logs/ und .team-logs/ (nicht
      im Archiv), als Objekte mit Pfad, Rolle, Start, Sitzung und Weg (der Weg
      seit Welle S36, Kit-BL-469; ohne team_weg '?'). Gelesen wird
      nur, was das Wort ueberhaupt enthaelt — ein Log-Ordner mit Hunderten
      Dateien kostet so keinen JSON-Lauf je Datei.

      ConvertFrom-Json macht aus einem ISO-Zeitstempel ein [datetime]; fuer
      die Anzeige wird er deshalb invariant zurueckgeschrieben, damit beide
      Bahnen dieselbe Zeile drucken.
    #>
    $treffer = @()
    foreach ($ordner in @('.ralph-logs', '.team-logs')) {
        if (-not (Test-Path -LiteralPath $ordner -PathType Container)) { continue }
        $dateien = @(Get-ChildItem -LiteralPath $ordner -Filter '*.json' -File -ErrorAction SilentlyContinue |
                     Where-Object { $_.Name.EndsWith('.json') } | Sort-Object Name)
        foreach ($datei in $dateien) {
            $daten = $null
            try {
                $text = [System.IO.File]::ReadAllText($datei.FullName)
                if ($text.Contains('"abgebrochen"')) { $daten = $text | ConvertFrom-Json -ErrorAction Stop }
            } catch { $daten = $null }
            if ($null -eq $daten) { continue }
            $namen = @($daten.PSObject.Properties.Name)
            if ($namen -notcontains 'team_versuch' -or $daten.team_versuch -ne 'abgebrochen') { continue }
            if ($namen -contains 'team_gesichtet' -and $daten.team_gesichtet) { continue }
            # Jedes Feld nur, wenn es da ist: Unter Set-StrictMode wirft schon
            # der Zugriff auf ein fehlendes.
            $start = if ($namen -contains 'team_start') { $daten.team_start } else { $null }
            if ($start -is [datetime]) {
                $start = $start.ToString('yyyy-MM-ddTHH:mm:ss', [cultureinfo]::InvariantCulture)
            }
            $start = if ($start) { [string]$start } else { '?' }
            $rolle = if ($namen -contains 'team_rolle' -and $daten.team_rolle) { [string]$daten.team_rolle } else { '?' }
            $sitzung = if ($namen -contains 'session_id' -and $daten.session_id) { [string]$daten.session_id } else { '?' }
            $weg = if ($namen -contains 'team_weg' -and $daten.team_weg) { [string]$daten.team_weg } else { '?' }
            $treffer += [pscustomobject]@{
                Pfad = "$ordner/$($datei.Name)"; Voll = $datei.FullName
                Rolle = $rolle; Start = $start; Sitzung = $sitzung; Weg = $weg
            }
        }
    }
    return $treffer
}

function Team-StubSichten {
    <#
      Der Vermerk "gesichtet" im Stub, mit unveraendertem Zeitstempel (siehe
      team_wiederanlauf_pruefen). Eingefuegt wird er als Text vor der
      schliessenden Klammer, NICHT ueber ConvertFrom-Json/ConvertTo-Json: Der
      Umweg machte aus dem Startzeitpunkt ein [datetime] und schriebe ihn in
      einer anderen Form zurueck. Der Stub ist ein flaches Objekt, das diese
      Bibliothek selbst geschrieben hat.
    #>
    param([string[]]$Pfade = @())
    $jetzt = (Get-Date).ToString('yyyy-MM-ddTHH:mm:ss', [cultureinfo]::InvariantCulture)
    foreach ($pfad in $Pfade) {
        try {
            $alt = [System.IO.File]::GetLastWriteTimeUtc($pfad)
            $text = [System.IO.File]::ReadAllText($pfad).TrimEnd()
            if (-not $text.EndsWith('}')) { continue }
            $neu = $text.Substring(0, $text.Length - 1).TrimEnd() + ', "team_gesichtet": "' + $jetzt + '"}'
            [System.IO.File]::WriteAllText($pfad, $neu, (New-Object System.Text.UTF8Encoding($false)))
            [System.IO.File]::SetLastWriteTimeUtc($pfad, $alt)
        } catch { }
    }
}

function team_wiederanlauf_pruefen {
    <#
      VOR dem ersten Rollenaufruf eines Laufs (BL-326). Rueckgabe [int]:
      0 = weiter, 42 = anhalten — die Pause: Der State bleibt stehen, der
      Mensch sichtet und startet dieselbe Zeile neu.

      Liegt ein Stub `abgebrochen` vor und ist der Arbeitsbaum (ohne
      Laufzeitartefakte) schmutzig, nennt die Pruefung Rolle, Sitzung und
      Pfade und gibt 42 zurueck. Bei sauberem Baum geht der Lauf weiter, und
      der Stub bleibt als Kostenluecke liegen. Ein Stub haelt HOECHSTENS
      EINMAL an: Er wird in beiden Faellen als gesichtet vermerkt. Begruendung
      und Feldfall ausfuehrlich in der bash-Fassung.

      -NurLesen (fuer `vollautomatik --pruefen`): dieselbe Pruefung OHNE den
      Vermerk — sonst verbrauchte die Probe das eine Anhalten. Rueckgabe dann
      0 = nichts, 3 = Hinweis (sauberer Baum), 42 = ein Start hielte an.

      Welle S36 (Kit-BL-469): Lief jeder abgebrochene Aufruf lokal (team_weg
      lokal), gibt es keine Kostenluecke; bei sauberem Baum ist das auch fuer
      -NurLesen nichts zu melden (0 statt 3). Feldfall in der bash-Fassung.
    #>
    param([switch]$NurLesen)
    $stubs = @(Team-AbgebrocheneAufrufe)
    if ($stubs.Count -eq 0) { return 0 }
    $lokal = @($stubs | Where-Object { $_.Weg -ne 'lokal' }).Count -eq 0
    $schmutzig = @(team_schmutzige_pfade)
    if ($schmutzig.Count -and $NurLesen) {
        Team-Fehler '[wiederanlauf] Ein Start hielte hier an — ein Rollenaufruf wurde abgebrochen, und im Arbeitsbaum liegen uncommittete Änderungen (Kit-BL-326):'
    } elseif ($schmutzig.Count) {
        Team-Fehler '[wiederanlauf] ANGEHALTEN — ein Rollenaufruf wurde abgebrochen, und im Arbeitsbaum liegen uncommittete Änderungen (Kit-BL-326):'
    } else {
        Team-Fehler '[wiederanlauf] Hinweis: Ein Rollenaufruf wurde abgebrochen; der Arbeitsbaum ist sauber — der Lauf geht weiter (Kit-BL-326).'
    }
    foreach ($s in $stubs) {
        Team-Fehler "  abgebrochen: $($s.Rolle), gestartet $($s.Start), Sitzung $($s.Sitzung) ($($s.Pfad))"
    }
    if (-not $NurLesen) { Team-StubSichten -Pfade @($stubs | ForEach-Object { $_.Voll }) }
    if (-not $schmutzig.Count -and $lokal) {
        Team-Fehler '  Lokal gelaufen: Er kostet keine USD, eine Kostenlücke gibt es nicht (Kit-BL-469).'
        return 0
    }
    if (-not $schmutzig.Count) {
        Team-Fehler '  Der Stub bleibt als Kostenlücke liegen: Kosten UNBEKANNT, zu messen über das Transkript der Sitzung (kosten.py sitzung-messen).'
        if ($NurLesen) { return 3 }
        return 0
    }
    Team-Fehler '  uncommittet:'
    foreach ($p in @($schmutzig | Select-Object -First 20)) { Team-Fehler "    $p" }
    if ($schmutzig.Count -gt 20) { Team-Fehler "    … und $($schmutzig.Count - 20) weitere" }
    Team-Fehler '  Das ist vermutlich die halbe Arbeit des abgebrochenen Aufrufs — sein Guard lief nie zu Ende, geprüft hat sie niemand.'
    Team-Fehler '  Sichten: übernehmen (committen) oder verwerfen, dann dieselbe Zeile erneut starten.'
    if ($NurLesen) {
        Team-Fehler '  Nur geprüft: Der Stub bleibt ungesichtet — erst ein Start vermerkt ihn, und der hält dabei einmal an.'
    } else {
        Team-Fehler '  Der Stub ist als gesichtet vermerkt — er hält den nächsten Start nicht noch einmal an.'
    }
    if ($lokal) {
        Team-Fehler '  Lokal gelaufen: Er kostet keine USD (Kit-BL-469).'
        return 42
    }
    Team-Fehler '  Seine Kosten sind UNBEKANNT; zu messen über das Transkript der Sitzung (kosten.py sitzung-messen).'
    return 42
}

# --- Abo-Fehler mit Grund (BL-316) ---------------------------------------------
function team_abo_fehlergrund {
    <#
      'anmeldung', 'schutzregeln[ <kategorie>]' oder ''.

      Bis hierher hiess JEDER Fehler eines Abo-Aufrufs "Timeout/Limit/429?"
      und lief in den API-Fallback. Zwei Ursachen sehen im Log genauso aus und
      verlangen etwas anderes: Eine ABGELAUFENE ANMELDUNG geht nicht von selbst
      vorueber — im Feld liefen danach die naechsten Stufen ganz ueber die API
      (rund 12,5 USD, wo ein Mensch sich nur haette neu anmelden muessen). Eine
      ABLEHNUNG DURCH DIE SCHUTZREGELN des Modells traf einen Sweep ueber
      Sicherheitscode; der Fallback half, aber die Zeile nannte die falsche
      Ursache. Geprueft wird nur ein Log mit is_error und nur der ANFANG von
      `result` — ein Erklaertext, der so eine Meldung zitiert, faellt heraus
      (dieselbe Vorsicht wie HM-21). `Not logged in` steht dabei, weil die
      CLI eine abgewiesene Anmeldung loescht und ab dem naechsten Aufruf nur
      noch das meldet (BL-687, ausfuehrlich in kosten.py).
    #>
    param([string]$Datei)
    $daten = Team-JsonLesen $Datei
    if ($null -eq $daten) { return '' }
    $namen = $daten.PSObject.Properties.Name
    if (-not ($namen -contains 'is_error' -and $daten.is_error)) { return '' }
    $text = ([string]$daten.result).Trim()
    $opt = [System.Text.RegularExpressions.RegexOptions]::IgnoreCase
    if (($namen -contains 'api_error_status' -and $daten.api_error_status -eq 401) -or
        [regex]::IsMatch($text, '^(Failed to authenticate|API Error:\s*401\b|Invalid API key|Not logged in\b|OAuth (session|token)\b[^\n]*expired)', $opt)) {
        return 'anmeldung'
    }
    $opt = $opt -bor [System.Text.RegularExpressions.RegexOptions]::Singleline
    if ([regex]::IsMatch($text, '^API Error:.*\b(safeguards flagged|Usage Policy)', $opt)) {
        $m = [regex]::Match($text, '\[([A-Za-z][\w-]*)\]')
        if ($m.Success) { return "schutzregeln $($m.Groups[1].Value)" }
        return 'schutzregeln'
    }
    return ''
}

function team_pause_grund {
    # Der Grund des letzten Pausen-Signals (Exit 42), in der Form, in der ihn
    # die Rollen melden (BL-316): 42 heisst nicht mehr nur "Session-Limit".
    if ($script:TEAM_LAST_PAUSE_GRUND -eq 'anmeldung') {
        return 'Abo-Anmeldung abgelaufen — neu anmelden (claude starten, /login)'
    }
    $reset = if ($script:TEAM_LAST_RESET) { $script:TEAM_LAST_RESET } else { 'unbekannt' }
    return "Session-Limit (Reset: $reset)"
}

# --- Zentraler Claude-Aufruf --------------------------------------------------
function team_claude {
    <#
      Abo-first mit automatischem API-Fallback: Auth wird pro Aufruf frisch
      aufgeloest; scheitert der Abo-Aufruf, folgt genau EIN API-Retry. Danach
      stehen $TEAM_LAST_COST (USD) und $TEAM_LAST_OUT (Log-Datei).

      TEAM_LAST_COST ist die Summe ALLER Versuche dieses Aufrufs — sonst waere
      der Pro-Stufe-Cap durch einen teuren Fehlversuch umgehbar (BL-55: 4,9 USD
      Abo-Fehlversuch + 4,9 USD API meldeten 4,9 gegen einen 5-USD-Deckel).

      Der API-Key wird dem Aufruf AUFRUF-LOKAL vorangestellt: Ein blosses
      Setzen der Prozessvariablen reichte auf der Bash-Bahn nicht — die CLI
      bevorzugte im selben Prozess weiterhin die limitierte Abo-Session und
      der Fallback lief real erneut ins Abo-429.

      Rueckgabe: 0 = Erfolg · 1 = Fehler · 42 = Pausen-Signal (429)
      Das ist ein ABGESTUFTER Code (Vertrag Punkt 5).
    #>
    param([string]$Rolle, [string]$Modell, [string]$Out, [string]$Prompt,
          [Parameter(ValueFromRemainingArguments = $true)][string[]]$Weitere = @())

    $script:TEAM_LAST_PAUSE = 0
    $script:TEAM_LAST_PAUSE_GRUND = ''
    $script:TEAM_LAST_RESET = ''
    $script:TEAM_LAST_KEIN_ZUG = 0

    if ($env:TEAM_DRY_RUN -eq '1') {
        $stub = [ordered]@{ result = [string]$env:TEAM_DRY_RESULT
                            total_cost_usd = 0.01; is_error = $false }
        [System.IO.File]::WriteAllText((Team-Pfad $Out), ($stub | ConvertTo-Json -Compress),
            (New-Object System.Text.UTF8Encoding($false)))
        $script:TEAM_LAST_COST = '0.01'
        $script:TEAM_LAST_OUT = $Out
        [Console]::Out.WriteLine("[$Rolle] DRY-RUN — kein Claude-Aufruf.")
        return 0
    }

    $env:AUTH_MODE = $script:TEAM_AUTH_USER
    if (-not (team_resolve_auth_mode 'abo')) { return 1 }
    $claude = Team-ClaudeBefehl
    if (-not $claude) { return 1 }

    $versuchLogs = @()
    $fehler = $false

    $t0 = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
    # BL-326: jeder Versuch ueber Team-ClaudeSchreiben — Stub vorher,
    # Abschluss danach; hier und in beiden Pfaden unten.
    $cliExit = Team-ClaudeSchreiben $claude $Prompt $Modell $Out $Weitere -Rolle $Rolle
    team_versuch_melden $Rolle $Out $t0 | Out-Null
    $versuchLogs += $Out
    $fehler = -not (team_bewerte_ergebnis $Rolle $Out $cliExit)

    # Bei JEDEM Abo-Fehler — Timeout, normaler Fehler ODER 429 — SOFORT den
    # API-Fallback versuchen: Der Key hat ein eigenes, separates Kontingent
    # (bewiesen 2026-07-11), hilft also auch bei einem Abo-429.
    # BL-174: ZUERST fragen, ob es ueberhaupt einen API-Weg gibt.
    #
    # Vorher stand im Fallback `if (-not (team_resolve_auth_mode)) { return 1 }`.
    # In einer reinen Abo-Installation gibt die Funktion fuer AUTH_MODE=api
    # $false zurueck — team_claude verliess sich also SOFORT, und die gesamte
    # 429-Sonderbehandlung darunter wurde nie erreicht. Ein Session-Limit,
    # genau die Klasse, fuer die BL-20/BL-25 den Exit 42 eingefuehrt haben,
    # kam als Exit 1 heraus: "ECHTER Fehler, Mensch gefragt". Kein Warten bis
    # zum Reset, kein Pausen-Signal, keine der drei Zusicherungen.
    #
    # Der Airbag war damit ausgerechnet im empfohlenen Normalfall ausgebaut,
    # und unsichtbar: Der Fehler zeigt sich erst, wenn das Kontingent voll ist.
    #
    # BL-316: Erst fragen, WARUM der Abo-Aufruf scheiterte (team_abo_fehlergrund).
    $grund = ''
    $kategorie = ''
    $auszug = ''
    if ($fehler -and $env:AUTH_MODE -eq 'abo') {
        $teile = @((team_abo_fehlergrund $Out) -split ' ', 2)
        $grund = $teile[0]
        if ($teile.Count -gt 1) { $kategorie = $teile[1] }
        $auszug = team_result_auszug $Out
        if ($auszug.Length -gt 160) { $auszug = $auszug.Substring(0, 160) }
    }
    if ($grund -eq 'anmeldung') {
        # Kein Fallback, mit oder ohne Schluessel: Die Anmeldung geht nicht von
        # selbst vorueber, und jeder weitere Aufruf liefe still ueber die API.
        # Exit 42 haelt den Lauf an, wo alle Aufrufer ihn ohnehin anhalten —
        # kein Fehlversuch, State steht.
        $script:TEAM_LAST_PAUSE = 1
        $script:TEAM_LAST_PAUSE_GRUND = 'anmeldung'
        $script:TEAM_LAST_RESET = 'nach neuer Anmeldung'
        $script:TEAM_LAST_COST = team_summe_cost_usd $versuchLogs
        $script:TEAM_LAST_OUT = $Out
        Team-Fehler "[$Rolle] Abo-Anmeldung abgelaufen oder ungültig: `„$auszug`“"
        Team-Fehler "  KEIN API-Fallback (Kit-BL-316): Eine Anmeldung geht nicht von selbst vorüber — jeder"
        Team-Fehler "  weitere Aufruf dieses Laufs liefe sonst über die API. Der Lauf hält an wie beim"
        Team-Fehler "  Session-Limit (Exit 42). Neu anmelden (claude starten, /login), dann denselben Lauf"
        Team-Fehler "  erneut starten. Log: $Out"
        return 42
    }
    $grundText = if ($auszug) { $auszug } else { 'kein Grund im Log' }
    if ($fehler -and $env:AUTH_MODE -eq 'abo' -and -not (team_api_weg_vorhanden)) {
        Team-Fehler "[$Rolle] Abo-Aufruf fehlgeschlagen ($grundText) — kein API-Schluessel hinterlegt, also kein Fallback. Weiter mit der regulaeren Limit-Behandlung."
    }
    elseif ($fehler -and $env:AUTH_MODE -eq 'abo') {
        if ($grund -eq 'schutzregeln') {
            $kat = if ($kategorie) { " ($kategorie)" } else { '' }
            [Console]::Out.WriteLine("[$Rolle] Abo-Aufruf von den Schutzregeln des Modells abgelehnt$kat — einmaliger API-Fallback; ob der API-Weg durchkommt, ist nicht zugesichert (Kit-BL-316). Log: $Out")
        } else {
            [Console]::Out.WriteLine("[$Rolle] Abo-Aufruf fehlgeschlagen ($grundText) — einmaliger API-Fallback. Log: $Out")
        }
        $env:AUTH_MODE = 'api'
        if (-not (team_resolve_auth_mode)) { return 1 }
        $Out = ($Out -replace '\.json$', '') + '-api-fallback.json'
        $t0 = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
        $cliExit = Team-ClaudeSchreiben $claude $Prompt $Modell $Out $Weitere -Rolle $Rolle
        team_versuch_melden $Rolle $Out $t0 | Out-Null
        $versuchLogs += $Out
        $fehler = -not (team_bewerte_ergebnis $Rolle $Out $cliExit)
    }

    # 429-Sonderbehandlung auf dem FINALEN Ergebnis: nur wenn auch der API-Weg
    # noch einen 429 liefert, wird gewartet/gepausiert.
    if ($fehler -and (team_result_is_429 $Out)) {
        $versuch = 1
        $pausieren = $true
        $resetHhmm = ''
        while ($versuch -le $TEAM_429_MAX_RETRIES) {
            $resetEpoch = team_429_reset_epoch $Out
            if (-not $resetEpoch) {
                Team-Fehler "[$Rolle] 429 erkannt, Reset-Zeit unbekannt — kein Warten, Pausen-Signal."
                break
            }
            $jetzt = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
            $warten = [int]($resetEpoch - $jetzt + $TEAM_429_PUFFER)
            $resetHhmm = [DateTimeOffset]::FromUnixTimeSeconds([long]$resetEpoch).LocalDateTime.ToString('HH:mm')
            if ($TEAM_429_MAX_WARTEN -le 0 -or $warten -gt $TEAM_429_MAX_WARTEN) {
                Team-Fehler "[$Rolle] 429 erkannt, Reset erst in ${warten}s (> TEAM_429_MAX_WARTEN=${TEAM_429_MAX_WARTEN}s) — kein Warten, Pausen-Signal."
                break
            }
            Team-Fehler "[$Rolle] 429/Session-Limit erkannt (Versuch $versuch/$TEAM_429_MAX_RETRIES) — warte ${warten}s bis Reset (${resetHhmm}) + Puffer."
            team_429_sleep $warten | Out-Null

            $Out = ($Out -replace '\.json$', '') + "-429-retry$versuch.json"
            $t0 = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
            $cliExit = Team-ClaudeSchreiben $claude $Prompt $Modell $Out $Weitere -Rolle $Rolle
            team_versuch_melden $Rolle $Out $t0 | Out-Null
            $versuchLogs += $Out
            $fehler = -not (team_bewerte_ergebnis $Rolle $Out $cliExit)

            if (-not $fehler) {
                Team-Fehler "[$Rolle] Retry nach 429 erfolgreich. Log: $Out"
                $pausieren = $false
                break
            }
            if (-not (team_result_is_429 $Out)) {
                Team-Fehler "[$Rolle] Retry lieferte einen normalen (nicht-429) Fehler — weiter im normalen Fehlerpfad."
                $pausieren = $false
                break
            }
            $versuch++
        }

        if ($fehler -and $pausieren) {
            $script:TEAM_LAST_PAUSE = 1
            $script:TEAM_LAST_PAUSE_GRUND = 'limit'
            $script:TEAM_LAST_RESET = if ($resetHhmm) { $resetHhmm } else { 'unbekannt' }
            $script:TEAM_LAST_COST = team_summe_cost_usd $versuchLogs
            $script:TEAM_LAST_OUT = $Out
            Team-Fehler "[$Rolle] 429/Session-Limit — Retries erschöpft oder Reset zu weit entfernt. Pausen-Signal (Reset: $($script:TEAM_LAST_RESET))."
            return 42
        }
    }

    $script:TEAM_LAST_COST = team_summe_cost_usd $versuchLogs
    $script:TEAM_LAST_OUT = $Out
    if ($fehler) {
        # BL-228: Kam ueberhaupt ein Modell zum Zug? Der Rueckgabewert bleibt
        # 1 — ein Lauf ohne Ergebnis ist ein Lauf ohne Ergebnis, und die
        # Stagnations-Bremse der Vollautomatik muss ihn weiter sehen. Was sich
        # aendert, ist die ZURECHNUNG: Der Aufrufer erfaehrt ueber
        # TEAM_LAST_KEIN_ZUG, dass die Rolle nichts dafuer kann.
        $script:TEAM_LAST_KEIN_ZUG = if (team_kein_zug $versuchLogs) { 1 } else { 0 }
        if ($script:TEAM_LAST_KEIN_ZUG -eq 1) {
            Team-Fehler "[$Rolle] Kein Modell kam zum Zug (0 Turns, 0.0000 USD) — Netz/Proxy vor dem ersten Token. Log: $Out"
        } else {
            Team-Fehler "[$Rolle] Claude-Aufruf endgültig fehlgeschlagen, Log: $Out"
        }
        return 1
    }
    return 0
}

$script:TEAM_AUTH_USER = if ($env:AUTH_MODE) { $env:AUTH_MODE } else { '' }
$script:TEAM_LAST_COST = ''
$script:TEAM_LAST_OUT = ''
$script:TEAM_LAST_PAUSE = 0
$script:TEAM_LAST_PAUSE_GRUND = ''
$script:TEAM_LAST_RESET = ''
$script:TEAM_LAST_KEIN_ZUG = 0
$script:TEAM_SMOKE_PARALLEL_ZEILE = ''

Export-ModuleMember -Function * -Variable @(
    'SMOKE_ZEILE', 'SMOKE_SUFFIX', 'TEAM_SMOKE_TEST_TIMEOUT', 'TEAM_SMOKE_TEST_SCHNELL',
    'TEAM_ZIELSTAND_PRUEFUNG', 'TEAM_LAUFZEIT_BELEG',
    'TEAM_LAUFZEIT_AUSWERTUNG', 'TEAM_LAUFZEIT_PRAEFIX', 'TEAM_EINZELTEST',
    # BL-352: den Weg des Baus lesen ralph.ps1 und vollautomatik.ps1, die
    # abgeleitete Liste fremden Eigentums redteam.ps1, axel.ps1 und
    # team-status.ps1 — alle ausserhalb des Moduls.
    'TEAM_WEG_RALPH', 'TEAM_PROGRAMM_BAU', 'TEAM_PROGRAMM_BAU_FRIST',
    'TEAM_PLAN_ORDNER_FREMD',
    # BL-354: die Wege der Pruefrollen lesen redteam.ps1, frank.ps1, axel.ps1
    # und vollautomatik.ps1 — ausserhalb des Moduls.
    'TEAM_WEG_HARRY', 'TEAM_WEG_MARV', 'TEAM_WEG_FRANK', 'TEAM_WEG_AXEL',
    'TEAM_PROGRAMM_HARRY', 'TEAM_PROGRAMM_MARV', 'TEAM_PROGRAMM_FRANK',
    'TEAM_PROGRAMM_AXEL', 'TEAM_PROGRAMM_ROLLEN_FRIST', 'TEAM_PROGRAMM_PROTOKOLL',
    # BL-354, Welle S3: den Zuruf und die Rollen liest auch, wer ausserhalb
    # des Moduls die Wege nennt (vollautomatik.ps1, halbautomatik.ps1,
    # team-status.ps1); gesetzt werden sie nur hier (team_weg_zurufen).
    'TEAM_PROGRAMM_OPENROUTER', 'TEAM_WEG_ZURUF', 'TEAM_WEG_ROLLEN',
    # BL-354, Welle S4: der Weg des Architekten und seine drei Befehle.
    # architekt.ps1 liest sie nicht selbst (BL-275), sondern ueber
    # team_weg_der_rolle und team_programm_des_architekten; team-status.ps1
    # nennt den Weg des Architekten nicht (offen, Uebergabe zu S4).
    'TEAM_WEG_ARCHITEKT', 'TEAM_PROGRAMM_PLAN', 'TEAM_PROGRAMM_AUSHAERTUNG',
    'TEAM_PROGRAMM_ABSCHLUSS',
    'TEAM_SMOKE_PARALLEL_ZEILE',
    'TEAM_MODEL_LOOP', 'TEAM_MODEL_STRONG',
    'TEAM_ROLE_BUDGET_USD', 'TEAM_ROLE_HARDCAP_USD',
    'TEAM_429_MAX_RETRIES', 'TEAM_429_MAX_WARTEN', 'TEAM_429_PUFFER',
    'TEAM_GUARD_LAUFZEIT', 'TEAM_LOCK_DATEI', 'TEAM_LOCK_ORDNER',
    'TEAM_LAST_COST', 'TEAM_LAST_OUT', 'TEAM_LAST_PAUSE', 'TEAM_LAST_RESET',
    'TEAM_LAST_KEIN_ZUG',
    'TEAM_PROJEKT', 'TEAM_FELD_KUERZEL',
    'TEAM_PRODUKTIVCODE', 'TEAM_TEST_ORDNER', 'TEAM_PLAN_ORDNER',
    'TEAM_WEITERER_CODE', 'TEAM_TEST_ORDNER_BESTAND', 'TEAM_PLAN_ORDNER_BESTAND',
    'TEAM_ROHMATERIAL_ORDNER', 'TEAM_GUARD_IGNORIERT',
    'TEAM_BEUTEBUCH', 'TEAM_ERMITTLUNGSAKTEN', 'TEAM_ROADMAP', 'TEAM_BACKLOG',
    'TEAM_CHANGELOG', 'TEAM_SMOKE_TEST', 'TEAM_FIX_PRAEFIX', 'TEAM_FEAT_PRAEFIX',
    'TEAM_BEUTEBUCH_TOOL', 'TEAM_KOSTEN_TOOL', 'TEAM_MELDUNG_TOOL',
    'TEAM_CLAUDE_BIN', 'TEAM_PREISE',
    # BL-182, zweite Haelfte: TEAM_KIT_PFAD stand in team.config.ps1 und kam
    # trotzdem nie an — die Konfiguration wird ins MODUL geladen, und was hier
    # nicht steht, sieht ein Entrypoint nicht. Auf der bash-Bahn gibt es diese
    # Grenze nicht (`source` legt alles in dieselbe Shell), also war der Fund
    # dort strukturell unsichtbar. Wirkung: `kit-melden kit-pfad` meldete "Kein
    # Kit gefunden — weder TEAM_KIT_PFAD noch die ueblichen Ablagen" GENAU
    # dann, wenn der Wert eingetragen war. Das ist der Fund, den BL-153
    # abstellen wollte, einmal um die Modulgrenze herum wiedergekehrt.
    'TEAM_KIT_PFAD',
    # BL-275: Dieselbe Bauform ein zweites Mal — BL-256 fuehrte die Gate-Datei
    # ein, schrieb und pruefte sie IM Modul und vergass sie hier. Gelesen wird
    # sie aber in vollautomatik.ps1, also draussen: Dort war sie $null, und
    # der Bericht ueber ein rotes Gate stuerzte genau dann ab, wenn er
    # gebraucht wurde (im Feld dreimal). Die Gattung haelt jetzt
    # test_bl275_modulvariablen_sind_exportiert.py: Jede $TEAM_*-Variable, die
    # ein Entrypoint liest, muss in dieser Liste stehen.
    'TEAM_GATE_DATEI',
    # BL-301: den Befund der Selbstpruefung liest ralph.ps1 ausserhalb.
    'TEAM_SELBSTPRUEFUNG_LEER',
    'TEAM_DOMAENEN', 'TEAM_LEDGER',
    'TEAM_REDTEAM_AUFTRAG_HARRY', 'TEAM_REDTEAM_AUFTRAG_MARV',
    'TEAM_WHITELIST_REDTEAM', 'TEAM_WHITELIST_AXEL'
)
