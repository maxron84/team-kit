# Bahn: pwsh | Gegenstueck: install.sh
<#
  install.ps1 — installiert das T.E.A.M. in ein Zielprojekt (Windows, nativ).

  Aufruf:  pwsh -File install.ps1 <zielpfad> [-NichtInteraktiv] [-Force|-Update]
           [-OhneSelbsttest]  ueberspringt den Regressionslauf am Ende;
                              NUR fuer den Selbsttest des Kits (BL-195)
                                             [-NurBash|-NurPwsh|-BeideBahnen]
           pwsh -File install.ps1 -Hilfe

    <zielpfad>        Das Projekt, in das das Team einziehen soll. Muss ein
                      Git-Repository sein. Pflichtangabe (ausser bei -Hilfe).
    -NichtInteraktiv  Keine Rueckfragen; Werte aus den TEAM_INIT_*-Umgebungs-
                      variablen oder den Defaults. Fuer Skripte und Tests.
    -Update           Nur die Team-INFRASTRUKTUR aktualisieren — Entrypoints,
                      team\lib.psm1, team\tools, team\prompts, team\tests und
                      TEAM.md, die Bedienungsanleitung. Ueberschreibt KEINE
                      Projektdaten: team.config.*, CLAUDE.md (mit -Lokal
                      AGENTS.md), CHANGELOG.md, Ledger, State und plans\
                      bleiben. In .gitignore, team.config.* und CLAUDE.md
                      traegt es nur nach, was das Kit seit dem letzten Update
                      neu hat (Kit-BL-311). Der richtige Weg, um ein
                      bestehendes Projekt auf eine neue Kit-Version zu heben.
    -Force            Vorhandene Dateien ueberschreiben (Standard: ueberspringen).

    ACHTUNG  -Force ist NUR fuer eine kaputte Erstinstallation gedacht, NIE fuer
             ein gelebtes Projekt: Es ueberschreibt auch .budget-ledger
             (Kostenhistorie weg), .ralph-state (Kaskadenstand zurueck auf 1),
             das Beutebuch (alle Funde weg), CHANGELOG.md, plans\*.md und die
             Konfiguration (Smoke-Test weg). Empirisch nachgestellt, BL-8.
             Fuer Updates: -Update.

    -NurBash          Nur die bash-Bahn ablegen (Entrypoints *.sh,
                      team/lib.sh, team.config.sh).
    -NurPwsh          Nur die pwsh-Bahn ablegen (Entrypoints *.cmd/*.ps1,
                      team/lib.psm1, team.config.ps1).
                      Ohne beide Schalter kommen BEIDE Bahnen — die Abwahl
                      ist ausdruecklich und kommt vom Anwender (BL-119).
                      Mit -Update stellen -NurBash und -NurPwsh ein
                      bestehendes Projekt um: Die andere Bahn wird entfernt,
                      soweit sie unveraendert aus dem Kit stammt (Kit-BL-526).
    -BeideBahnen      Nur mit -Update: eine frueher abgewaehlte Bahn wieder
                      zurueckholen. Schliesst -NurBash/-NurPwsh aus (BL-147).
    -Lokal            Dazu die Werkbank des local kit (Skizze H, Welle S5a):
                      team/werkbank/ samt ihren Tests, werkbank.toml in der
                      Wurzel (nur wenn sie fehlt) und /notizen/ in der
                      .gitignore. Bei der Erstinstallation steht
                      TEAM_PROGRAMM_BAU dann auf ihr, und alle sechs Rollen
                      laufen lokal (Kit-BL-529). Interaktiv fragt das
                      Interview nur Zweck, Sprache, Technik und Auslieferung,
                      und der Installer committet selbst (Kit-BL-531). Mit
                      -Update holt es die Werkbank nach; ein Projekt, das sie
                      hat, bekommt sie bei jedem Update neu.
    -Hilfe            Diesen Kopf ausgeben und sonst nichts tun.
                      Auch als -Help und -h.

  Umgebungsvariablen fuer den nicht-interaktiven Betrieb:
    TEAM_INIT_PROJEKT TEAM_INIT_PRODUKTIVCODE TEAM_INIT_TEST_ORDNER
    TEAM_INIT_PLAN_ORDNER TEAM_INIT_SMOKE_TEST TEAM_INIT_TECH_STACK
    TEAM_INIT_WEITERER_CODE TEAM_INIT_DOMAENEN TEAM_INIT_COMMIT_MODUS
    Mit -Lokal dazu: TEAM_INIT_ZWECK TEAM_INIT_SPRACHE TEAM_INIT_DEPLOY

  Der Installer ist idempotent: ein zweiter Lauf ueberschreibt nichts, sondern
  meldet, was bereits vorhanden ist.

  ZWEI DINGE SIND HIER BESSER ALS IM BASH-ORIGINAL, nicht nur anders:
    * Die Platzhalter-Ersetzung braucht kein eingebettetes Python mehr. In
      install.sh steckt dafuer ein Here-Doc mit einem Python-Skript darin —
      ein Fremdkoerper, den hier .NET-Bordmittel ersetzen.
    * Die Sperrpruefung vor einem Update ist eine ECHTE, vom Betriebssystem
      durchgesetzte Sperre (FileShare::None) statt des kooperativen flock.

  UND EINES IST SCHLECHTER, ausdruecklich benannt: Der Selbsttest kann die
  .sh-Entrypoints nicht syntaktisch pruefen, weil unter Windows keine bash
  vorliegt. Er prueft die .ps1-Dateien und SAGT, was er nicht geprueft hat.
#>
[CmdletBinding()]
param(
    [Parameter(Position = 0)][string]$Ziel = "",
    # BL-195: Ueberspringt den Regressionslauf am Ende. NUR fuer den Selbsttest
    # des Kits gedacht — er betaetigt den Installer neunmal, und sechs dieser
    # Laeufe pruefen, was dieselbe Stufe gleich darauf ohnehin explizit prueft
    # (gemessen 2026-08-26: 19:20 je Durchgang, rund zwei Stunden Wiederholung
    # in EINEM Selbsttest). Bei einer ERSTINSTALLATION ist derselbe Lauf die
    # einzige Stelle, an der ein Anwender erfaehrt, dass seine Maschine das Kit
    # nicht traegt — die Voreinstellung bleibt deshalb "fahren", und der
    # Uebersprung ist LAUT.
    [switch]$OhneSelbsttest,
    [switch]$NichtInteraktiv,
    [switch]$Force,
    [switch]$Update,
    # Ausdrueckliche Abwahl einer Bahn durch den Anwender (BL-119). Default
    # ist BEIDES — die Begruendung steht am Kopierblock: Die zwei
    # Konfigurationen sind zwei Generate EINER Quelle, und wer nur eine Bahn
    # bekommt, schreibt die andere irgendwann von Hand. Genau dort faengt
    # Drift an. Zurueckgeholt wird mit -Update -BeideBahnen (BL-147).
    [switch]$NurBash,
    [switch]$NurPwsh,
    # BL-147: Der Rueckweg aus BL-119 war bis hierher der Default und damit ein
    # Automatismus — ein Update ohne Schalter legte die zweite Bahn dazu, auch
    # in ein Projekt, das nie eine wollte. Jetzt ist er ein Schalter.
    # Begruendung am Erkennungsblock im Update-Pfad.
    [switch]$BeideBahnen,
    # Skizze H, Welle S5a: die Werkbank des local kit (Entscheid des Owners vor
    # S5: nur mit diesem Schalter, oder bei einem Update in ein Projekt, das sie
    # schon hat). Gegenstueck zu --lokal in install.sh.
    [switch]$Lokal,
    # BL-156: Das Gegenstueck zu --hilfe in install.sh. Die Aliasse bilden die
    # drei Schreibweisen der bash-Fassung (-h/--hilfe/--help) nach, damit ein
    # Wechsel der Bahn nicht auch ein Wechsel der Gewohnheit ist.
    [Alias('Help', 'h')]
    [switch]$Hilfe
)

$ErrorActionPreference = 'Stop'
# BL-122: Seit PowerShell 7.4 ist $PSNativeCommandUseErrorActionPreference
# standardmaessig $true — ein Exit-Code != 0 aus einem NATIVEN Befehl ist damit
# ein TERMINIERENDER Fehler und nicht mehr nur ein Wert in $LASTEXITCODE. Diese
# Bahn ist durchgehend fuer den klassischen Vertrag geschrieben: aufrufen,
# $LASTEXITCODE lesen, entscheiden. Ohne diese Zeile ist jede dieser
# Entscheidungen unerreichbar — der Abbruch kommt vorher.
$PSNativeCommandUseErrorActionPreference = $false
# BL-135: Dieses Skript faengt die Ausgabe nativer Prozesse auf. PowerShell
# dekodiert sie mit [Console]::OutputEncoding, und das ist unter Windows die
# OEM-Codepage der Konsole (auf der Fundmaschine 850). Alles im Kit spricht
# UTF-8 — als cp850 gelesen wird aus einem Umlaut ein Paar Rahmenzeichen, und
# aus einem Geviertstrich drei Zeichen. Wer lib.psm1 importiert, erbt die
# Einstellung von dort; diese Datei tut es nicht und setzt sie deshalb selbst.
# Ohne BOM: Das ist eine Kodierung fuer einen STROM, nicht fuer eine Datei.
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)

# BL-156: Der Hilfetext IST der Dateikopf, keine zweite Fassung daneben —
# dieselbe Bauart wie --hilfe in install.sh und dieselbe Lehre wie BL-154: Eine
# Abschrift laeuft auseinander, und dann sagt -Hilfe etwas anderes als die
# Datei. Waechst der Kopf, waechst die Hilfe mit.
#
# WARUM NICHT comment-based help. Das waere der pwsh-uebliche Weg und braechte
# -? geschenkt. Auf dieser Maschine gemessen (pwsh 7.6.5): Get-Help findet den
# <# … #>-Block NICHT, wenn die Zeile `# Bahn: pwsh | Gegenstueck: install.sh`
# davorsteht — die Ausgabe schrumpft auf die blosse Syntaxzeile. Ohne die
# Bahn-Zeile funktioniert es. Die Bahn-Zeile ist aber nicht verhandelbar: Sie
# muss laut test_bahn_kopfzeile.py in den ersten drei Zeilen stehen, und sie
# ist die einzige Stelle, an der eine Datei ihre Bahn selbst nennt. Also liest
# die Hilfe die eigene Datei, statt den Kopf fuer ein Werkzeug umzubauen.
#
# Gelesen wird ab Zeile 2 — Zeile 1 ist die Bahn-Kopfzeile, Maschinensache —
# vom oeffnenden <# bis zum schliessenden #>. Die zwei fuehrenden Leerzeichen
# des Blocks fallen weg, damit die Einrueckung dieselbe ist wie in der
# bash-Fassung (dort faellt das "# " weg).
function Zeige-Hilfe {
    $zeilen = [System.IO.File]::ReadAllLines($PSCommandPath)
    $drin = $false
    foreach ($z in $zeilen[1..($zeilen.Count - 1)]) {
        if (-not $drin) {
            if ($z.TrimStart() -eq '<#') { $drin = $true }
            continue
        }
        if ($z.TrimStart() -eq '#>') { break }
        Write-Host ($z -replace '^  ', '')
    }
}

if ($Hilfe) { Zeige-Hilfe; exit 0 }

if ($NurBash -and $NurPwsh) {
    Write-Host "FEHLER: -NurBash und -NurPwsh schliessen einander aus." -ForegroundColor Red
    exit 2
}
$NurBahn = if ($NurBash) { 'bash' } elseif ($NurPwsh) { 'pwsh' } else { '' }
# Kit-BL-420 (Skizze H, Welle S15a): die Datei, die das Projekt beschreibt. Im
# local kit liest niemand eine CLAUDE.md — die Rollen tragen ihre Vorgaben in
# der Werkbank, und Cline laedt nur .clinerules/ und AGENTS.md. Mit -Lokal
# kommt deshalb eine kurze AGENTS.md statt der 850 Zeilen fuer Claude Code.
$Regeln = if ($Lokal) { 'AGENTS.md' } else { 'CLAUDE.md' }
if ($BeideBahnen -and $NurBahn) {
    $abwahl = if ($NurBahn -eq 'pwsh') { '-NurPwsh' } else { '-NurBash' }
    Write-Host "FEHLER: -BeideBahnen und $abwahl schliessen sich aus." -ForegroundColor Red
    Write-Host "  -BeideBahnen holt eine fehlende Bahn zurueck, -Nur* waehlt eine ab."
    exit 2
}

function Test-BahnAbgewaehlt {
    <#
      Gehoert die Datei zu einer abgewaehlten Bahn? Entschieden wird ueber die
      ENDUNG, weil der Installer hier Kit-Pfade (bash\entry\…) auf
      Projekt-Pfade (ralph.sh in der Wurzel) abbildet — der Bahn-Ordner ist an
      dieser Stelle schon weg.
    #>
    param([string]$Pfad)
    switch ($script:NurBahn) {
        'bash' { return $Pfad -match '\.(ps1|psm1|cmd)$' }
        'pwsh' { return $Pfad -match '\.sh$' }
    }
    return $false
}

function Get-KitBahnDateien {
    <#
      BL-147: Die Dateien, die das KIT fuer eine Bahn ausliefert — als Paare
      aus Zielname und Unterordner. Grundlage fuer die Erkennung UND fuer die
      Reste-Meldung: Beide duerfen nicht an der Endung entscheiden. Ein
      projekteigenes deploy.ps1 ist keine pwsh-Bahn, und ein build.sh macht
      aus einem Windows-Projekt kein zweibahniges.
    #>
    param([string]$Bahn)
    $liste = @()
    if ($Bahn -eq 'bash') {
        foreach ($f in (Get-ChildItem (Join-Path $KIT 'bash\entry') -Filter '*.sh' -File)) {
            $liste += @{ Name = $f.Name; Ordner = '' }
        }
        $liste += @{ Name = 'lib.sh';     Ordner = 'team/' }
        $liste += @{ Name = 'redteam.sh'; Ordner = 'team/' }
    } else {
        foreach ($muster in @('*.ps1', '*.cmd')) {
            foreach ($f in (Get-ChildItem (Join-Path $KIT 'pwsh\entry') -Filter $muster -File)) {
                $liste += @{ Name = $f.Name; Ordner = '' }
            }
        }
        $liste += @{ Name = 'lib.psm1';    Ordner = 'team/' }
        $liste += @{ Name = 'redteam.ps1'; Ordner = 'team/' }
    }
    return $liste
}

function Test-BahnLiegtDa {
    <# BL-147: Liegt diese Bahn im Zielprojekt? #>
    param([string]$Bahn)
    foreach ($d in (Get-KitBahnDateien $Bahn)) {
        if (Test-Path (Join-Path $Ziel "$($d.Ordner)$($d.Name)") -PathType Leaf) { return $true }
    }
    return $false
}

# Zwei Anker seit der Bahn-Trennung: BAHN ist <kit>\pwsh (hier liegt dieses
# Skript), KIT die Wurzel des Kits. Der Installer liest aus BEIDEN Bahnen —
# er installiert bewusst auch die Bash-Seite (Begruendung weiter unten).
$BAHN = Split-Path -Parent $PSCommandPath
$KIT  = Split-Path -Parent $BAHN
$Interaktiv = -not $NichtInteraktiv -and -not [Console]::IsInputRedirected

function Team-CfgDir {
    # %APPDATA% ist der richtige Ort unter Windows. Der Rueckfall haelt das
    # Skript auf Nicht-Windows lauffaehig und zeigt dort auf DIESELBE Ablage,
    # die die Bash-Bahn benutzt — eine Maschine, eine Auth-Konfiguration.
    # Bewusst in jedem Bootstrap-Skript einzeln: Sie duerfen von team/lib.psm1
    # nicht abhaengen, denn sie laufen, BEVOR es die Bibliothek gibt.
    if ($env:APPDATA) { return (Join-Path $env:APPDATA 'claude-team') }
    return (Join-Path $HOME '.config/claude-team')
}

function Rot($t)   { Write-Host $t -ForegroundColor Red }
function Gruen($t) { Write-Host $t -ForegroundColor Green }
function Gelb($t)  { Write-Host $t -ForegroundColor Yellow }
function Kopf($t)  { Write-Host ""; Write-Host $t -ForegroundColor White }

function Sage-Bahnen {
    # Kit-BL-525 (Welle S55): welche Bahnen liegen, und wie man umstellt (Gegenstueck zu bahnen_satz in install.sh)
    $da = @()
    if (Test-BahnLiegtDa 'bash') { $da += 'bash' }
    if (Test-BahnLiegtDa 'pwsh') { $da += 'pwsh' }
    $text = if ($da.Count) { $da -join ' und ' } else { 'keine' }
    Write-Host "  Bahnen: $text. Umstellen: pwsh -File '$KIT\pwsh\install.ps1' '$Ziel' -Update"
    Write-Host "    mit -NurBash, -NurPwsh oder -BeideBahnen (Kit-BL-526)"
}

if (-not $Ziel) {
    Rot "FEHLER: Kein Zielpfad angegeben."
    Write-Host "Aufruf: pwsh -File install.ps1 <zielpfad>"
    Write-Host "Alle Optionen: pwsh -File install.ps1 -Hilfe"
    exit 2
}
try { $Ziel = (Resolve-Path $Ziel -ErrorAction Stop).Path }
catch { Rot "FEHLER: Zielpfad existiert nicht: $Ziel"; exit 2 }

if ($Update -and $Force) {
    Rot "FEHLER: -Update und -Force schliessen sich aus."
    Write-Host "  -Update hebt ein gelebtes Projekt sicher auf eine neue Kit-Version."
    Write-Host "  -Force ueberschreibt ALLES, auch Ledger, State und Beutebuch."
    exit 2
}

# --- Platzhalter ---------------------------------------------------------------
# Die Werte, die das Aufnahme-Interview sammelt. Ein Buch statt vieler
# Einzelvariablen: Es wandert als Ganzes in Fuelle-Datei und laesst sich damit
# nicht versehentlich halb weitergeben.
$script:Werte = @{}

function Team-Kodierung {
    <#
      BL-113 — die Kodierungsregel des Kits, an EINER Stelle:

          .ps1 / .psm1  ->  UTF-8 MIT BOM
          alles andere  ->  UTF-8 OHNE BOM

      Beide Haelften sind aus dem Feld bezahlt, und sie widersprechen sich nur
      scheinbar.

      OHNE BOM, weil ein BOM am Anfang einer .sh-Datei aus der Shebang-Zeile
      Zeichensalat macht — dasselbe Fehlerbild wie CRLF, nur seltener und
      deshalb schwerer zuzuordnen. Und weil Pythons json.load ueber einem BOM
      abbricht: kosten.py hat eine so verdorbene Datei stillschweigend als
      0.0000 gezaehlt.

      MIT BOM fuer PowerShell-Quelltext, weil Windows PowerShell 5.1 eine Datei
      ohne BOM NICHT als UTF-8 liest, sondern in der ANSI-Codepage (bei uns
      1252). Ein Geviertstrich (U+2014, in UTF-8 E2 80 94) wird dabei zu
      `â€"` — und das letzte Zeichen davon ist U+201D, ein typografisches
      Anfuehrungszeichen. PowerShell akzeptiert die als echte Stringgrenze.
      Jeder Gedankenstrich in einer Zeichenkette SCHLIESST sie also mitten im
      Satz, der Rest der Zeile zerfaellt in nackte Bezeichner, und die Datei
      stirbt beim Parsen:

          Unexpected token 'wird' in expression or statement.
          Missing argument in parameter list.

      Das Fehlerbild ist besonders teuer, weil es VOR jeder Zeile Code
      auftritt: Die Versionspruefung in kit-einrichten.ps1, die genau diesen
      Fall erklaeren wuerde ("PowerShell 5.1 ist zu alt, nimm pwsh"), wird nie
      erreicht. Der Anwender sieht zehn Syntaxfehler statt eines Hinweises.

      Unter Linux ist das nicht messbar: pwsh 7 liest UTF-8 ohne BOM korrekt.
      Die ganze pwsh-Bahn ist gegen pwsh 7 gefahren worden und blieb
      trotzdem gruen. Deshalb ist die Regel jetzt eine Pruefung (kit-test.sh
      Schritt 10) und nicht nur ein Kommentar.
    #>
    param([string]$Pfad)
    $mitBom = [System.IO.Path]::GetExtension($Pfad) -in @('.ps1', '.psm1')
    return (New-Object System.Text.UTF8Encoding($mitBom))
}

function Abgleich-Unterschiede {
    <#
      BL-178: Die Zeilen, in denen sich zwei Textdateien unterscheiden —
      OHNE dass die Zeilenenden ins Gewicht fallen.

      Eigene Funktion, damit ein Test sie aus der ECHTEN Datei holen und
      fahren kann. Ein Test gegen einen nachgebauten Zwilling beweist etwas
      ueber den Zwilling (Lehre BL-142); und die Zeilenenden sind hier genau
      die Stelle, an der die bash-Fassung schon einmal falsch lag (BL-137).

      `diff --strip-trailing-cr` hat auf dieser Bahn kein Gegenstueck — es
      wird auch keines gebraucht: `Get-Content` zerlegt an CRLF UND an LF und
      liefert die Zeilen ohne Wagenruecklauf. Eine vor BL-137 unter Windows
      installierte Fassung mit CRLF vergleicht sich damit sauber gegen die
      frisch gerenderte mit LF, statt JEDE Zeile als abgewichen zu melden.
      Ein stiller Fehler, gegen einen lauten Fehlalarm getauscht, waere kein
      Fortschritt (Bauart BL-14). Dass es so ist, steht unter Test — nicht
      nur in diesem Kommentar.

      Compare-Object vergleicht als MENGE, nicht Zeile gegen Zeile: Eine
      reine Umsortierung faellt damit nicht auf. Bewusst in Kauf genommen —
      `-SyncWindow 0` laesst eine einzige eingefuegte Zeile alle folgenden
      als abgewichen gelten, und eine Zahl, die bei jeder Kleinigkeit
      dreistellig wird, sagt dem Leser nichts.
    #>
    param([string]$Links, [string]$Rechts)
    return @(Compare-Object (Get-Content -LiteralPath $Links) `
                            (Get-Content -LiteralPath $Rechts))
}

function Fuelle-Datei {
    <#
      Ersetzt die {{PLATZHALTER}} in einer Datei. In install.sh macht das ein
      eingebettetes Python-Here-Doc; hier reichen Bordmittel.
    #>
    param([string]$Pfad)
    if (-not (Test-Path $Pfad -PathType Leaf)) { return }
    # ReadAllText erkennt ein vorhandenes BOM und entfernt es aus dem Text;
    # welche Kodierung beim Schreiben gilt, entscheidet allein Team-Kodierung.
    $text = [System.IO.File]::ReadAllText($Pfad)
    foreach ($schluessel in $script:Werte.Keys) {
        $text = $text.Replace($schluessel, [string]$script:Werte[$schluessel])
    }
    [System.IO.File]::WriteAllText($Pfad, $text, (Team-Kodierung $Pfad))
}

function Einzeltest-Vorschlag {
    # BL-351: TEAM_EINZELTEST aus dem Smoke-Test, wenn der pytest faehrt —
    # gefragt wird gegenprobe.py (vorschlag), dieselbe Regel wie in
    # install.sh. Ohne Python oder ohne pytest: leer.
    param([string]$SmokeTest)
    if (-not $SmokeTest) { return '' }
    $py = Finde-Python
    $werkzeug = Join-Path $KIT 'geteilt\tools\gegenprobe.py'
    if (-not $py -or -not (Test-Path -LiteralPath $werkzeug -PathType Leaf)) { return '' }
    $global:LASTEXITCODE = 0
    $aus = @(& $py $werkzeug 'vorschlag' '--smoke' $SmokeTest 2>$null)
    return "$(@($aus | Where-Object { "$_".Trim() })[0])".Trim()
}

function Setze-Werte {
    <#
      Baut das Platzhalter-Buch. Die Liste ist zeichengleich mit der in
      install.sh — wer hier etwas ergaenzt, ergaenzt es dort auch, sonst
      bekommt eine der beiden Konfigurationen einen ungefuellten Platzhalter
      und niemand merkt es, bis eine Rolle laeuft.
    #>
    param($Projekt, $Produktivcode, $TestOrdner, $PlanOrdner, $SmokeTest,
          $TechStack, $Deploy, $DeployAusnahmen, $Domaenen, $CommitEntscheid,
          $WeitererCode, $TestBestand, $PlanBestand, $Python, $ClaudeBin)
    $planKurz = $PlanOrdner.TrimEnd('/')
    $script:Werte = [ordered]@{
        '{{PROJEKTNAME}}'      = $Projekt
        '{{PRODUKTIVCODE}}'    = $Produktivcode
        '{{TEST_ORDNER}}'      = $TestOrdner
        '{{PLAN_ORDNER}}'      = $planKurz
        '{{BEUTEBUCH}}'        = "$planKurz/beutebuch.md"
        '{{CHANGELOG}}'        = 'CHANGELOG.md'
        '{{FIX_PRAEFIX}}'      = 'fix(uat)'
        '{{FEAT_PRAEFIX}}'     = 'feat'
        # BL-149: ZWEI Platzhalter fuer einen Wert. {{SMOKE_TEST}} steht in
        # Regeltexten — dort sagt der TODO-Satz einem Menschen, was fehlt.
        # {{SMOKE_TEST_KONFIG}} steht NUR in team.config.*, und dort war er ein
        # Schaden: Die Weichen der Bibliothek unterscheiden "konfiguriert" von
        # "nicht konfiguriert" ueber leer/nicht-leer, also galt der Platzhalter
        # als KONFIGURIERTER Befehl. In Kaskade 1 jedes Projekts landete er im
        # Prompt der Rollen, in der Werkzeug-Allowlist des Red Teams und wurde
        # von der Selbstpruefung woertlich ausgefuehrt (Exit 127). Ausfuehrliche
        # Begruendung in der Fuell-Routine von install.sh.
        '{{SMOKE_TEST}}'       = $(if ($SmokeTest) { $SmokeTest } else { 'TODO: noch keiner — Stufe 1 der ersten Kaskade' })
        # BL-170: Die VIERTE Einsetzstelle. In Ralphs Briefing steht der Satz
        # unter den EISERNEN GRENZEN und in Backticks — also in der
        # Auszeichnung, an der eine ausfuehrende Instanz einen Befehl erkennt.
        # Ein TODO-Satz dort ist derselbe Fehler wie ein nicht-leerer Default
        # in team.config.*, nur eine Ebene hoeher: Das Briefing ist eine
        # statische Datei, die TODO-Weiche der Bibliothek greift dort nicht,
        # und im Prompt derselben Stufe steht daneben SMOKE_ZEILE mit der
        # richtigen Aussage ("kein Smoke-Test konfiguriert, Schritt entfaellt").
        # Zwei einander widersprechende Anweisungen im selben Prompt.
        #
        # Deshalb ein eigener Platzhalter fuer den GANZEN Satz: Ohne
        # Smoke-Test steht dort Prosa ohne Backticks.
        '{{SMOKE_TEST_GRENZE}}' = $(if ($SmokeTest) {
            "Der Smoke-Test (``$SmokeTest``) muss gruen sein, bevor die Stufe fertig ist."
        } else {
            'Fuer dieses Projekt ist noch KEIN Smoke-Test konfiguriert. Ihn zu bauen ist Aufgabe von Stufe 1 dieser Kaskade; bis dahin entfaellt der Schritt, und ich erfinde keinen Befehl.'
        })
        '{{SMOKE_TEST_KONFIG}}' = $SmokeTest
        # BL-351: der Befehl fuer EINE Testdatei, vorbelegt, wenn der
        # Smoke-Test pytest faehrt — die Regel steht EINMAL, in gegenprobe.py.
        '{{EINZELTEST_KONFIG}}' = (Einzeltest-Vorschlag $SmokeTest)
        '{{TECH_STACK}}'       = $TechStack
        '{{DEPLOY}}'           = $Deploy
        '{{DEPLOY_AUSNAHMEN}}' = $DeployAusnahmen
        '{{DOMAENEN}}'         = $Domaenen
        '{{COMMIT_ENTSCHEID}}' = $CommitEntscheid
        '{{PYTHON}}'           = $Python
        # BL-173: dasselbe fuer die Agenten-CLI. Steht sie im PATH, landet
        # hier der NAME; ist sie nur IDE-gebuendelt vorhanden, der volle Pfad
        # — sonst startet das Team auf dieser Maschine gar nicht, und die
        # Meldung nennt einen Auth-Fehler statt des wahren Grundes.
        '{{CLAUDE_BIN}}'       = $ClaudeBin
        '{{WEITERER_CODE}}'    = $WeitererCode
        '{{TEST_BESTAND}}'     = $TestBestand
        '{{PLAN_BESTAND}}'     = $PlanBestand
        # BL-153: Wo das Kit auf DIESER Maschine liegt. Stand bis einschliesslich 2.12.0 als
        # ~/Source/team-kit in der Prosa und zeigte damit ueberall dorthin, wo
        # der Autor geklont hatte. Steht nur in team.config.*; das Werkzeug
        # kit_meldung.py kann ohne ihn arbeiten, aber nicht ohne Suchen.
        #
        # BL-163: Schraegstriche statt Rueckstriche — und zwar in BEIDE
        # Konfigurationen, denn dieser Installer schreibt team.config.sh mit.
        # Bis 2026-08-25 setzte die pwsh-Bahn hier `C:\Users\...`, die
        # bash-Bahn `C:/Users/...`; Stufe 11 des Selbsttests ("beide Installer
        # erzeugen denselben Baum") war damit auf Windows dauerhaft rot.
        #
        # Nachgemessen sind BEIDE Formen funktionsfaehig — in bash (auch nach
        # dem Sourcen), in Python und in PowerShell. Der Fix ist deshalb keine
        # Fehlerbehebung, sondern eine Vereinheitlichung: Eine Pruefung, die
        # immer rot steht, wird nicht gelesen (BL-14) — und sie ist die
        # einzige, die einen ECHTEN Auseinanderlauf der beiden Installer
        # faende. Genommen wird die Schraegstrich-Form, weil sie in allen drei
        # Sprachen ohne Maskierung durch jeden Kontext geht.
        '{{KIT_PFAD}}'         = $KIT.Replace('\', '/')
    }
    # BL-139: die bahnabhaengigen Pfade. Nannten die Regeltexte frueher fest,
    # und in einer einbahnigen Ablage schickten sie damit jede Rolle an Dateien,
    # die es dort nicht gibt — still, ohne Meldung. Am teuersten war
    # team.config.sh: Der Regeltext verlangte Eintraege dort, waehrend
    # team/lib.psm1 team.config.ps1 liest.
    #
    # Vorbelegt ist die bash-Bahn, wie in install.sh: In einer zweibahnigen
    # Ablage (dem Default) liegt beides, und der gerenderte Text bleibt Byte
    # fuer Byte der von vorher. Nur die Abwahl der bash-Bahn aendert etwas.
    if ($script:NurBahn -eq 'pwsh') {
        $script:Werte['{{RUF}}']     = '.\'
        $script:Werte['{{ENDUNG}}']  = '.cmd'
        $script:Werte['{{KONFIG}}']  = 'team.config.ps1'
        $script:Werte['{{LIB}}']     = 'team/lib.psm1'
        $script:Werte['{{REDTEAM}}'] = 'team/redteam.ps1'
        # Kit-BL-387 (Welle S114): der Ordner zum Ausprobieren und das Ende einer Zeile, das den Exit zeigt
        $script:Werte['{{TEMP}}']    = '$env:TEMP'
        $script:Werte['{{ENDE}}']    = '; "Exit $LASTEXITCODE"'
    } else {
        $script:Werte['{{RUF}}']     = './'
        $script:Werte['{{ENDUNG}}']  = '.sh'
        $script:Werte['{{KONFIG}}']  = 'team.config.sh'
        $script:Werte['{{LIB}}']     = 'team/lib.sh'
        $script:Werte['{{REDTEAM}}'] = 'team/redteam.sh'
        $script:Werte['{{TEMP}}']    = '/tmp'
        $script:Werte['{{ENDE}}']    = '; echo "Exit $?"'
    }
}

function Finde-Python {
    <#
      BL-122. Drei Dinge, die diese Fassung anders macht als die alte:

      1. REIHENFOLGE NACH PLATTFORM. Der Windows-Installer von python.org und
         `winget install Python.Python.3.x` legen python.exe und den
         py-Launcher an — KEIN python3.exe. Was Get-Command unter Windows als
         python3 findet, ist deshalb meist der App-Execution-Alias aus
         %LOCALAPPDATA%\Microsoft\WindowsApps: ein Platzhalter, der keinen
         Interpreter startet, sondern den Microsoft Store oeffnet und mit 9009
         endet. Unter Linux ist es genau umgekehrt — dort kann `python`
         fehlen oder auf Python 2 zeigen. Also fragt jede Plattform zuerst
         nach dem Namen, der bei ihr der richtige ist.

      2. try/catch UM DIE PROBE. Der Platzhalter endet mit Exit-Code != 0, und
         dieses Skript laeuft unter $ErrorActionPreference = 'Stop'. Auch mit
         dem Pin oben ist der Griff hier billig und die Absicht steht dabei:
         Ein Kandidat, der nicht laeuft, wird UEBERSPRUNGEN, nie zum Abbruch.

      3. VERSION STATT LEBENSZEICHEN. `print(1)` beantwortet auch ein Python 2
         klaglos. Gefragt wird deshalb nach der Version, und 3.11 ist die
         Untergrenze — dieselbe wie in kit-einrichten.ps1 (seit Skizze H,
         Welle S5; die Werkbank braucht tomllib).

      Rueckgabe: der Befehlsname, oder $null. KEIN stiller Rueckfall mehr auf
      'python3': Der trug sich unter Windows in team.config.ps1 ein und liess
      Kosten und Beutebuch dort auf einen Namen zeigen, den es auf der
      Maschine nachweislich nicht gibt.
    #>
    if (Get-Variable -Name GefundenesPython -Scope Script -ErrorAction SilentlyContinue) {
        if ($script:GefundenesPython) { return $script:GefundenesPython }
    }
    $kandidaten = if ($IsWindows) { @('python', 'python3', 'py') }
                  else            { @('python3', 'python', 'py') }
    foreach ($kandidat in $kandidaten) {
        if (-not (Get-Command $kandidat -ErrorAction SilentlyContinue)) { continue }
        $v = $null
        try { $v = & $kandidat -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>$null }
        catch { continue }
        if ($LASTEXITCODE -ne 0 -or -not $v) { continue }
        # Bewusst -match statt -notmatch: Ob -notmatch $Matches fuellt, ist eine
        # Feinheit, die man nachschlaegt statt sie zu wissen. Hier wird nichts
        # gelesen, was nicht sichtbar gesetzt wurde.
        if ("$v".Trim() -match '^(\d+)\.(\d+)$') {
            $gross = [int]$Matches[1]; $klein = [int]$Matches[2]
            if ($gross -gt 3 -or ($gross -eq 3 -and $klein -ge 11)) {
                $script:GefundenesPython = $kandidat
                return $kandidat
            }
        }
    }
    return $null
}

function Finde-Pytest {
    <#
      BL-124. Bevorzugt wird der MODULAUFRUF ueber denselben Interpreter, unter
      dem auch team/tools/ laeuft. Zwei Gruende, und der zweite ist der, der im
      Feld zuschlug:

      1. Eine pytest.exe im PATH kann zu einer ANDEREN Python-Installation
         gehoeren. Dann testet man etwas anderes, als man betreibt.
      2. Unter Windows legt `pip install pytest` die ausfuehrbare Datei in ein
         Scripts-Verzeichnis, das oft NICHT im PATH steht — bei `--user` warnt
         pip beim Installieren sogar davor. Get-Command findet dann nichts,
         waehrend das Modul laengst installiert ist, und der Installer meldete
         "pytest nicht installiert — Regressionstests uebersprungen".

      Rueckgabe: @{ Befehl = ...; Vorab = @(...) } oder $null.
    #>
    $py = Finde-Python
    if ($py) {
        $ok = $false
        try { & $py -m pytest --version 2>$null | Out-Null; $ok = ($LASTEXITCODE -eq 0) } catch { $ok = $false }
        if ($ok) { return @{ Befehl = $py; Vorab = @('-m', 'pytest') } }
    }
    if (Get-Command pytest -ErrorAction SilentlyContinue) {
        return @{ Befehl = 'pytest'; Vorab = @() }
    }
    return $null
}

# BL-314: Wo eine Nummer steht, haengt an ihrem Praefix, nicht am Projekt.
# `BL-` fuehrt der Backlog als Tabellenzeile, `HM-` das Beutebuch als
# Ueberschrift. Im Backlog nach einer HM-Nummer zu suchen, findet zuverlaessig
# nichts und meldet "keine solche Nummer" — eine Aussage, die dann falsch ist.
function Gegenstand {
    param([string]$Wurzel, [string]$Nummer)
    $stamm = if ($Nummer.StartsWith('HM-')) { 'beutebuch' } else { 'backlog' }
    foreach ($name in @("$stamm.md", "$stamm-archiv.md")) {
        $pfad = Join-Path (Join-Path $Wurzel 'plans') $name
        if (-not (Test-Path $pfad)) { continue }
        $inhalt = [System.IO.File]::ReadAllText($pfad)
        foreach ($muster in @(('(?m)^\|\s*' + [regex]::Escape($Nummer) + '\s*\|(.{0,160})'),
                              ('(?m)^#+\s*' + [regex]::Escape($Nummer) + '\s*[\u2014-]?(.{0,160})'))) {
            $m = [regex]::Match($inhalt, $muster)
            if ($m.Success) {
                $roh = ($m.Groups[1].Value -replace '[*`]', '').Trim()
                return ($roh -replace '\s+', ' ')
            }
        }
    }
    return ''
}

# BL-314: Der Satz um eine Fundstelle — grob, aber genug fuer die Frage, ob
# der Autor an dieser Stelle schon selbst zwischen den Traegern unterscheidet.
function Satz-Um {
    param([string]$Voll, [System.Text.RegularExpressions.Match]$Treffer)
    $a = [Math]::Max($Voll.LastIndexOf('.', $Treffer.Index),
                     $Voll.LastIndexOf("`n`n", $Treffer.Index))
    $b = $Voll.IndexOf('.', $Treffer.Index + $Treffer.Length)
    $von = if ($a -ge 0) { $a + 1 } else { 0 }
    $bis = if ($b -ge 0) { $b } else { $Voll.Length }
    return $Voll.Substring($von, $bis - $von)
}

function Melde-VeraltetenRegeltext {
    <#
      BL-177. Der Rest, den BL-175 ausgewiesen hat.

      BL-139 hat die bahnabhaengigen Stellen der VORLAGEN auf Platzhalter
      gestellt, BL-140 die Backlognummern auf `Kit-`. Beides wirkt beim
      RENDERN — also nur bei der naechsten Erstinstallation. Ein Projekt, das
      vorher eingezogen ist, behaelt seine CLAUDE.md unveraendert, und das
      Update fasst sie zu Recht nicht an: Sie traegt Projektarbeit.

      Damit steht in einem gelebten Projekt weiter ein Regeltext, der
      Dateien nennt, die es dort nicht gibt — und der Fehlermodus ist STILL.
      Ein totes `.\ralph.cmd` scheitert sichtbar; ein `team.config.sh`, in das
      eine Rolle `TEAM_SMOKE_TEST` eintragen soll, waehrend `team/lib.psm1`
      `team.config.ps1` liest, scheitert nie: Der Wert wird eingetragen und
      nie gelesen. Jede Rolle hat diesen Text im Systemprompt.

      Im Feld (`duke-itam-2026`) war das am 2026-08-25 nachweisbar: 14 tote
      Pfade und 5 blanke Kit-Nummern in CLAUDE.md, ein Jahr nach dem Einzug
      und ueber mehrere Updates hinweg — niemandem gemeldet.

      REPARIERT WIRD NICHT AUTOMATISCH (Lehre BL-12). CLAUDE.md ist
      Projektdatei; ein Installer, der darin ersetzt, ueberschreibt fremde
      Arbeit. Gemeldet wird mit der Zuordnung, die der Anwender braucht.
    #>
    $datei = Join-Path $Ziel 'CLAUDE.md'
    if (-not (Test-Path $datei)) { return }
    $text = [System.IO.File]::ReadAllText($datei)

    # Die Zwei-Bahnen-Region ausschneiden: Dort ist das Nennen BEIDER Bahnen
    # die Aufgabe, kein Fehler. An ihrem TEXT erkannt, nicht an Zeilennummern
    # — die verschieben sich beim naechsten Absatz, und eine Ausnahme, die
    # dann die falsche Stelle schuetzt, faellt niemandem auf (BL-139).
    $regionAuf = 'Installiert mit dem **T.E.A.M.-Starterkit**. Ablage:'
    $regionZu  = '**Der `team/`-Ordner gehört der Infrastruktur'
    $i = $text.IndexOf($regionAuf)
    if ($i -ge 0) {
        $j = $text.IndexOf($regionZu, $i)
        if ($j -lt 0) { $j = $text.Length }
        $text = $text.Substring(0, $i) + $text.Substring($j)
    }

    # (1) Pfade, die der Text nennt und die es hier nicht gibt. Kit-Pfade sind
    # ausgenommen: Sie liegen im Kit bzw. global, nicht im Zielprojekt, und
    # ihre Abwesenheit ist keine Aussage ueber die Bahn.
    $kitPfade = @('install.sh', 'install.ps1', 'team-auth-setup.sh',
                  'team-auth-setup.ps1', 'team-init.sh', 'team-init.ps1')
    $tot = [System.Collections.Generic.List[string]]::new()
    $muster = '(?<![\w/.\\-])(?:\./|\.\\)?((?:team/)?[A-Za-z0-9_.-]+\.(?:sh|ps1|psm1|cmd))'
    foreach ($m in [regex]::Matches($text, $muster)) {
        $rel = $m.Groups[1].Value
        if ($kitPfade -contains ($rel -split '/')[-1]) { continue }
        if (Test-Path (Join-Path $Ziel $rel)) { continue }
        if (-not $tot.Contains($rel)) { $tot.Add($rel) }
    }

    # (2) Blanke Backlognummern, die die VORLAGE inzwischen `Kit-` schreibt.
    # Die Vorlage ist der Massstab, nicht eine Liste hier: Eine Liste waere ab
    # der naechsten neuen Nummer falsch (BL-154).
    # BL-314: Eine blanke Nummer, die das Kit auch kennt, MEINT nicht deshalb
    # das Kit. Gemessen an einem gelebten Feldprojekt traf die alte Form bei
    # vier Nummern einmal zu und dreimal nicht — und die eine Zeile, die die
    # Regel VORBILDLICH anwendet (eigene Nummer blank, Kit-Nummern mit
    # Praefix), stand mit in der Liste. Deshalb: Saetze uebergehen, die daneben
    # schon eine Nummer MIT `Kit-` schreiben, und den Rest nicht behaupten,
    # sondern belegen.
    $blank = [System.Collections.Generic.List[string]]::new()
    $vorlage = Join-Path $KIT 'bootstrap\CLAUDE.md.vorlage'
    if (Test-Path $vorlage) {
        $vorlagentext = [System.IO.File]::ReadAllText($vorlage)
        foreach ($m in [regex]::Matches($vorlagentext, 'Kit-((?:BL|HM)-\d+)')) {
            $nummer = $m.Groups[1].Value
            if ($blank.Contains($nummer)) { continue }
            $treffer = [regex]::Match($text, '(?<!Kit-)\b' + [regex]::Escape($nummer) + '\b')
            if (-not $treffer.Success) { continue }
            if ((Satz-Um $text $treffer) -match 'Kit-') { continue }
            $blank.Add($nummer)
        }
    }

    if ($tot.Count -eq 0 -and $blank.Count -eq 0) { return }

    Kopf "CLAUDE.md stammt aus einer Fassung vor Kit-BL-139/Kit-BL-140 (Kit-BL-177)"
    Write-Host "  Diese Datei steht im Systemprompt JEDER Rolle. Das Update hat sie"
    Write-Host "  nicht angefasst — sie traegt Projektarbeit, und die gehoert dir."
    if ($tot.Count) {
        Rot "  [x] $($tot.Count) genannte Pfade gibt es in dieser Ablage nicht:"
        foreach ($p in $tot) { Write-Host "        $p" }
        Gelb "      Der teuerste Fall ist der leiseste: Verlangt der Text Eintraege"
        Gelb "      in einer Konfiguration, die hier nicht gelesen wird, wird der"
        Gelb "      Wert eingetragen und wirkt nie. Kein Abbruch, keine Meldung."
        Write-Host "      Zuordnung fuer diese Ablage:"
        Write-Host "        $($script:Werte['{{KONFIG}}'])  <- team.config.*"
        Write-Host "        $($script:Werte['{{LIB}}'])  <- team/lib.*"
        Write-Host "        $($script:Werte['{{REDTEAM}}'])  <- team/redteam.*"
        Write-Host "        $($script:Werte['{{RUF}}'])<name>$($script:Werte['{{ENDUNG}}'])  <- Entrypoints in der Wurzel"
    }
    if ($blank.Count) {
        Gelb "  ! $($blank.Count) blanke Nummern sind mehrdeutig — das Kit kennt sie auch:"
        foreach ($nummer in $blank) {
            Write-Host "        $nummer"
            $imKit = Gegenstand $KIT $nummer
            $beiDir = Gegenstand $Ziel $nummer
            if ($imKit)  { Write-Host "          im Kit:  $imKit" }
            if ($beiDir) { Write-Host "          bei dir: $beiDir" }
            else         { Write-Host "          bei dir: keine solche Nummer" }
        }
        Gelb '      Meint die Stelle das KIT, gehoert `Kit-` davor (Kit-BL-140).'
        Gelb '      Meint sie DEINEN Backlog, ist sie richtig, wie sie ist.'
        Gelb '      Meint sie ein DRITTES Projekt, nenne es im Satz (Kit-BL-180).'
        Gelb '      Zuordnen kann das nur, wer den Satz gelesen hat.'
    }
    Gelb "  Nicht automatisch ersetzt (Lehre BL-12): In CLAUDE.md steckt deine"
    Gelb "  Arbeit. Die Zwei-Bahnen-Region ('Ablage:') bleibt ausdruecklich, wie"
    Gelb "  sie ist — dort ist das Nennen beider Bahnen die Aufgabe."
}

# Kit-BL-623 und Kit-BL-685 (Wellen S89 und S99), auf dieser Bahn seit Welle
# S108: Beide Suiten laufen auf mehrere Prozesse verteilt, wenn pytest-xdist da
# ist; gemessen am 2026-12-29 ergeben sie unter Windows dasselbe wie einer nach
# dem anderen. Die Regeln sind die aus install.sh: ein eigenes Plugin
# (kit_verteilt.py, im Projekt mit -Lokal, sonst aus dem Kit), die Haelfte der
# Kerne, hoechstens acht Prozesse. Keine Schalter heisst einer nach dem anderen:
# ohne xdist, ohne das Plugin, ohne pytest als Modul oder mit weniger als vier
# Kernen.
function Verteilt-Ordner {
    $imProjekt = Join-Path $Ziel 'team\werkbank\pytest_plugin'
    if (Test-Path -LiteralPath $imProjekt -PathType Container) { return $imProjekt }
    return (Join-Path $KIT 'geteilt\werkbank\pytest_plugin')
}

function Verteilt-Schalter {
    param([hashtable]$Pt)
    if (@($Pt.Vorab)[0] -ne '-m') { return }
    if (-not (Test-Path -LiteralPath (Join-Path (Verteilt-Ordner) 'kit_verteilt.py') -PathType Leaf)) { return }
    $n = $null
    try { $n = & $Pt.Befehl -c 'import os, xdist; print(min(8, (os.cpu_count() or 1) // 2))' 2>$null } catch { return }
    if ($LASTEXITCODE -ne 0 -or "$n" -notmatch '^\s*(\d+)\s*$' -or [int]$Matches[1] -lt 2) { return }
    '-p', 'kit_verteilt', '-n', $Matches[1], '--dist', 'loadfile', '-o', 'tmp_path_retention_policy=failed'
}

function Nochmal-Einzeln {
    <#
      Zum Urteil zaehlt, was einer nach dem anderen ergibt: Hoechstens fuenf rote
      Testdateien laufen noch einmal, allein; was dann noch rot ist, ist rot.
      Mehr rote Dateien sind keine Frage der Last. Rueckgabe: $true, wenn sie
      allein gruen sind.
    #>
    param([hashtable]$Pt, [string]$Log)
    if (-not (Test-Path -LiteralPath $Log -PathType Leaf)) { return $false }  # ohne eine Zeile legt Tee-Object keins an
    $dateien = @(Select-String -LiteralPath $Log -CaseSensitive -Pattern '^(?:FAILED|ERROR) (team/[^:]+\.py)(?:::.*| - .*)?$' |
                 ForEach-Object { $_.Matches[0].Groups[1].Value } | Sort-Object -Unique)
    if ($dateien.Count -lt 1 -or $dateien.Count -gt 5) { return $false }
    Write-Host "  · Rot, während mehrere Prozesse zugleich liefen; noch einmal allein: $($dateien -join ' ')"
    $vorab = @($Pt.Vorab)
    & $Pt.Befehl @vorab -q @dateien 2>&1 |
        Tee-Object -FilePath $Log -Append |
        ForEach-Object { Write-Host "      $_" }
    if ($LASTEXITCODE -ne 0) { return $false }
    Write-Host '  · Allein grün; das zählt.'
    return $true
}

function Pytest-Mitschnitt {
    <#
      Faehrt die Regressionssuite und zeigt sie GLEICHZEITIG auf dem Bildschirm
      und im Log.

      Vorher ging alles nur ins Log (`*> $log`). Der Bildschirm zeigte dann
      "Selbsttest" und danach minutenlang nichts — im Feld sah das aus wie ein
      Haenger und war keiner: Die Suite lief, nur stumm. Einer nach dem anderen
      sind das einbahnig rund drei bis vier Minuten, zweibahnig rund zwanzig. Wer
      das nicht weiss, bricht ab und haelt einen gesunden Installer fuer kaputt.

      Zwei Feinheiten, ohne die es nur halb wirkt:

      1. PYTHONUNBUFFERED. Schreibt Python nicht auf ein Terminal, sondern in
         eine Pipe, puffert es blockweise. Die Fortschrittszeilen kaemen dann in
         Schueben von einigen KB, also praktisch erst am Schluss — der Haenger
         waere nur kuerzer geworden, nicht weg. Die Variable schaltet das ab und
         wird danach auf ihren alten Wert zurueckgesetzt (auch wenn sie vorher
         gar nicht gesetzt war).
      2. Tee-Object schreibt ROH ins Log; die Einrueckung entsteht erst danach
         fuer den Bildschirm. Damit bleibt die Datei genau das, was pytest
         geschrieben hat — `Select-String '\d+ passed'` und `Get-Content -Tail`
         der Aufrufer lesen unveraendert weiter, und wer das Log verschickt,
         verschickt kein eingeruecktes Zerrbild.

      Rueckgabe: der Exit-Code von pytest. Seit Welle S54 (Kit-BL-524) nimmt er
      auch die Suite der Werkbank (-Ordner team/werkbank/tests).
    #>
    param([hashtable]$Pt, [string]$Log, [string]$Ordner = 'team/tests')

    # Nur fuer diesen Aufruf: `2>&1` macht aus Fremdprozess-stderr Fehlerobjekte
    # im Datenstrom. Unter 'Stop' waere die erste stderr-Zeile von pytest ein
    # Abbruch statt einer Ausgabe. Die Zuweisung gilt nur in dieser Funktion.
    $ErrorActionPreference = 'Continue'

    $vorab = @($Pt.Vorab)
    $verteilt = @(Verteilt-Schalter $Pt)
    if ($Ordner -eq 'team/tests') {
        if ($verteilt.Count) { Write-Host '  · Die Tests des Kits laufen auf mehrere Prozesse verteilt, ein paar Minuten.' }
        else { Write-Host '  · Die Tests des Kits laufen einer nach dem anderen; schneller mit pytest-xdist (python -m pip install pytest-xdist).' }
    }
    $gemerktPuffer = $env:PYTHONUNBUFFERED
    $gemerktPfad = $env:PYTHONPATH
    $env:PYTHONUNBUFFERED = '1'
    try {
        if ($verteilt.Count) {
            $env:PYTHONPATH = @((Verteilt-Ordner), $gemerktPfad | Where-Object { $_ }) -join [System.IO.Path]::PathSeparator
        }
        & $Pt.Befehl @vorab @verteilt -q $Ordner 2>&1 |
            Tee-Object -FilePath $Log |
            ForEach-Object { Write-Host "      $_" }
        $rc = $LASTEXITCODE
        if ($verteilt.Count -and $rc -eq 1) {
            if ($null -eq $gemerktPfad) { Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue }
            else { $env:PYTHONPATH = $gemerktPfad }
            if (Nochmal-Einzeln -Pt $Pt -Log $Log) { $rc = 0 }
        }
        return $rc
    } finally {
        if ($null -eq $gemerktPuffer) { Remove-Item Env:PYTHONUNBUFFERED -ErrorAction SilentlyContinue }
        else { $env:PYTHONUNBUFFERED = $gemerktPuffer }
        if ($null -eq $gemerktPfad) { Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue }
        else { $env:PYTHONPATH = $gemerktPfad }
    }
}

function Python-Fuer-Config {
    # Was als {{PYTHON}} in team.config.ps1 landet. Faellt die Probe aus, wird
    # der Wert trotzdem gesetzt — aber die Luecke wird GENANNT statt verdeckt.
    $p = Finde-Python
    if ($p) { return $p }
    $vorgabe = if ($IsWindows) { 'python' } else { 'python3' }
    Gelb "  [!] Kein lauffaehiger Python 3.11+ gefunden (geprueft: Start UND Version)."
    Gelb "      team.config.ps1 bekommt '$vorgabe' — Kosten und Beutebuch laufen"
    Gelb "      erst, wenn ein Interpreter unter diesem Namen im PATH steht."
    return $vorgabe
}

function Finde-ClaudeCli {
    <#
      BL-173: Derselbe Handgriff wie Finde-Python, und der Grund wiegt hier
      schwerer. Claude Code wird legitim IDE-GEBUENDELT ausgeliefert — als
      VS-Code-/VSCodium-Erweiterung mit der Binaerdatei unter
      resources/native-binary/. Eine Maschine kann eine vollstaendig
      eingerichtete, ANGEMELDETE Installation haben, ohne dass `claude` in
      irgendeinem PATH aufloesbar ist; genau diese Lage lag im Feld vor, und
      der allererste Lauf starb daran.

      Steht die CLI im PATH, wird der NAME eingetragen, nicht der Fundort —
      wie bei TEAM_PYTHON (BL-131). Ein Pfad waere dort nur eine Fessel an das
      heute installierte Verzeichnis; unter Windows ist `claude` ohnehin ein
      .cmd-Shim, dessen Ort sich beim naechsten npm-Update verschiebt. Erst
      wenn der PATH nichts hergibt, wird der volle Pfad eingetragen — dann ist
      er der einzige Weg, unter dem das Team ueberhaupt laeuft.
    #>
    if (Get-Command claude -ErrorAction SilentlyContinue) { return 'claude' }
    $heim = if ($env:HOME) { $env:HOME } else { $env:USERPROFILE }
    if (-not $heim) { return $null }
    foreach ($wurzel in '.vscode', '.vscode-server', '.vscode-insiders',
                        '.vscode-oss', '.vscodium', '.cursor', '.windsurf') {
        $ext = Join-Path $heim (Join-Path $wurzel 'extensions')
        if (-not (Test-Path $ext)) { continue }
        # Neueste Fassung gewinnt: Die Ordnernamen tragen die Version, und
        # Sort-Object bringt sie in eine stabile Reihenfolge.
        $treffer = Get-ChildItem -Path $ext -Filter '*claude-code*' -Directory `
                       -ErrorAction SilentlyContinue |
                   Sort-Object Name |
                   ForEach-Object {
                       Get-ChildItem -Path (Join-Path $_.FullName 'resources\native-binary') `
                           -Filter 'claude*' -File -ErrorAction SilentlyContinue
                   } | Select-Object -Last 1
        # BL-163: Schraegstriche, nicht Rueckstriche — dieser Installer
        # schreibt team.config.sh mit, und dort liest eine bash den Wert.
        if ($treffer) { return ($treffer.FullName -replace '\\', '/') }
    }
    return $null
}

function ClaudeBin-Fuer-Config {
    # Was als {{CLAUDE_BIN}} in beide Konfigurationen landet. Faellt die Suche
    # aus, wird der Vorgabename gesetzt — aber die Luecke wird GENANNT statt
    # verdeckt, denn sie kostet den ersten Lauf.
    $c = Finde-ClaudeCli
    if ($c) { return $c }
    Gelb "  [!] Keine Agenten-CLI gefunden (weder im PATH noch IDE-gebuendelt)."
    Gelb "      Die Konfigurationen bekommen 'claude'. Laeuft das Team damit"
    Gelb "      nicht an, den vollen Pfad als TEAM_CLAUDE_BIN nachtragen —"
    Gelb "      das ist KEIN Auth-Problem, auch wenn die Meldung so klingt."
    return 'claude'
}

# --- .gitignore ----------------------------------------------------------------
function Gitattributes-Abgleich {
    <#
      BL-136, dieselbe Bauart wie Gitignore-Abgleich und aus demselben Grund
      geschrieben. Das Kit-Repo haelt diese Regel seit Langem fuer sich selbst;
      die ZIELPROJEKTE bekamen nie eine .gitattributes. Sie schuetzte damit
      genau dort nicht, wo das Kit im Feld laeuft.

      Der Fall entsteht NICHT bei der Installation — der Installer schreibt mit
      LF. Er entsteht beim naechsten Klon oder Checkout, unter Git for Windows
      mit dem Auslieferungswert core.autocrlf=true: Dann traegt jede .sh CRLF,
      an die Shebang-Zeile haengt sich ein Wagenruecklauf, und bash sucht einen
      Interpreter, dessen Name auf genau dieses unsichtbare Zeichen endet. Die
      Meldung lautet "bad interpreter" und sieht nach einer kaputten
      Installation aus. Weit weg von der Ursache, auf einer anderen Maschine,
      oft Wochen spaeter.

      Ergaenzt wird nur bei der ERSTINSTALLATION, gemeldet beim Update — die
      Datei gehoert dem Projekt.
    #>
    param([ValidateSet('ergaenzen', 'melden')][string]$Modus)
    $fragment = Join-Path $KIT 'bootstrap\gitattributes.fragment'
    $datei = Join-Path $Ziel '.gitattributes'
    $vorhanden = if (Test-Path $datei) { [System.IO.File]::ReadAllText($datei) } else { "" }

    if ($Modus -eq 'ergaenzen' -and $vorhanden -notmatch 'T\.E\.A\.M\.-Zeilenenden') {
        Add-Content -Path $datei -Value ([System.IO.File]::ReadAllText($fragment)) -NoNewline
        Gruen "  [ok] .gitattributes ergaenzt"
        return
    }
    $bestand = @($vorhanden -split "`r?`n")
    $fehlende = @()
    foreach ($zeile in ([System.IO.File]::ReadAllLines($fragment))) {
        if (-not $zeile.Trim() -or $zeile.TrimStart().StartsWith('#')) { continue }
        if ($bestand -notcontains $zeile) { $fehlende += $zeile }
    }
    if ($fehlende.Count -eq 0) {
        Gruen "  [ok] .gitattributes enthaelt den Block vollstaendig"
        return
    }
    Gelb "  [!] .gitattributes liegt $($fehlende.Count) Zeile(n) hinter der Vorlage — es fehlen:"
    foreach ($z in $fehlende) { Gelb "        $z" }
    Gelb "    Nicht automatisch ergaenzt (die Datei gehoert dem Projekt) —"
    Gelb "    nachtragen mit:"
    Gelb "      `"$($fehlende -join "``n")`" | Add-Content `"$datei`""
    Gelb "    Danach EINMAL neu einlesen, sonst wirkt es erst beim naechsten"
    Gelb "    Klon:  git -C `"$Ziel`" add --renormalize ."
}

function Gitignore-Abgleich {
    <#
      BL-109: "Der Block ist da" heisst NICHT "der Block ist vollstaendig". Das
      Fragment waechst mit dem Kit; wer frueh installiert und seither brav
      -Update gefahren hat, bliebe sonst dauerhaft auf dem Fragmentstand seines
      Installationstages — waehrend der Installer Erfolg meldet.

      Ergaenzt wird nur bei der ERSTINSTALLATION und nur der ganze Block.
      Fehlende Einzelzeilen werden ausschliesslich GEMELDET: Eine fehlende
      Zeile kann eine bewusst entfernte sein, und -Update fasst Projektdateien
      grundsaetzlich nicht an.
    #>
    param([ValidateSet('ergaenzen', 'melden')][string]$Modus)
    $fragment = Join-Path $KIT 'bootstrap\gitignore.fragment'
    $datei = Join-Path $Ziel '.gitignore'
    $vorhanden = if (Test-Path $datei) { [System.IO.File]::ReadAllText($datei) } else { "" }

    if ($Modus -eq 'ergaenzen' -and $vorhanden -notmatch 'T\.E\.A\.M\.-Loop-Laufzeitartefakte') {
        Add-Content -Path $datei -Value ([System.IO.File]::ReadAllText($fragment)) -NoNewline
        Gruen "  [ok] .gitignore ergaenzt"
        return
    }
    # BL-233 (2): Eine Datei, die schon im INDEX liegt, ignoriert Git nicht —
    # eine reine Vorlagenaenderung erreicht ein Bestandsprojekt dort nie.
    # Gemeldet, nicht ausgetragen: -Update fasst den Index nicht an.
    $imIndex = @()
    foreach ($zeile in ([System.IO.File]::ReadAllLines($fragment))) {
        $z = $zeile.Trim()
        if (-not $z -or $z.StartsWith('#') -or $z.StartsWith('!')) { continue }
        # Ein fuehrender Schraegstrich verankert an der Wurzel — als Pathspec
        # waere er ein absoluter Pfad.
        $imIndex += @(& git -C $Ziel ls-files -- $z.TrimStart('/') 2>$null | Where-Object { $_ })
    }
    $imIndex = @($imIndex | Sort-Object -Unique)
    if ($imIndex.Count) {
        Gelb "  [!] Diese Laufzeitdateien liegen im Git-Index — die .gitignore greift fuer sie NICHT (Kit-BL-233):"
        foreach ($z in $imIndex) { Gelb "        $z" }
        Gelb '      Austragen (die Dateien bleiben liegen):'
        Gelb "        git -C `"$Ziel`" rm --cached -- $($imIndex -join ' ')"
    }
    # Zeile fuer Zeile, nicht der Block als Ganzes: Der Block kann seit Jahren
    # dastehen und trotzdem die Haelfte der Vorlage vermissen.
    $bestand = @($vorhanden -split "`r?`n")
    $fehlende = @()
    foreach ($zeile in ([System.IO.File]::ReadAllLines($fragment))) {
        if (-not $zeile.Trim() -or $zeile.TrimStart().StartsWith('#')) { continue }
        if ($bestand -notcontains $zeile) { $fehlende += $zeile }
    }
    if ($fehlende.Count -eq 0) {
        Gruen "  [ok] .gitignore enthaelt den Block vollstaendig"
        return
    }
    Gelb "  [!] .gitignore liegt $($fehlende.Count) Zeile(n) hinter der Vorlage — es fehlen:"
    foreach ($z in $fehlende) { Gelb "        $z" }
    Gelb "    Nicht automatisch ergaenzt (eine fehlende Zeile kann eine bewusst"
    Gelb "    entfernte sein) — nachtragen mit:"
    Gelb "      `"$($fehlende -join "``n")`" | Add-Content `"$datei`""
}

function Python-Aus-Config {
    <#
      Der Interpretername, auf den eine INSTALLIERTE Konfiguration zeigt.
      Gelesen wird die Werkzeugzeile, nicht die Variable: In der .sh kann sie
      auf $TEAM_PYTHON zeigen (dann wird der eine Zeile hoeher aufgeloest), in
      der .ps1 steht der Name direkt im Default von Team-Wert.
    #>
    param([string]$Pfad)
    $text = [System.IO.File]::ReadAllText($Pfad)
    if ($text -notmatch '[-:"''$ ]([A-Za-z0-9_.]+) team/tools/kosten\.py') { return '' }
    $name = $Matches[1]
    if ($name -eq 'TEAM_PYTHON') {
        # Der optionale Wagenruecklauf vor dem Zeilenanker: Eine
        # team.config.sh, die unter Windows liegt, hat CRLF. .NET liest die
        # Datei roh, und der Anker im Mehrzeilenmodus steht VOR dem
        # Zeilenvorschub, also HINTER dem Wagenruecklauf. Ohne ihn findet der
        # Ausdruck die Zeile auf genau der Plattform nicht, fuer die er
        # gebaut ist.
        if ($text -match '(?m)^TEAM_PYTHON="\$\{TEAM_PYTHON:-(.*)\}"\r?$') { $name = $Matches[1] }
        else { return '' }
    }
    return $name
}

function Konfig-Schluessel {
    <#
      Die Namen, die eine Konfigurationsdatei SETZT. Gegenstueck zu
      konfig_schluessel in install.sh, mit derselben Ausgabe.
    #>
    param([string]$Pfad, [string]$Bahn)
    if (-not (Test-Path -LiteralPath $Pfad)) { return @() }
    $text = Get-Content -Raw -LiteralPath $Pfad -ErrorAction SilentlyContinue
    if (-not $text) { return @() }
    $muster = if ($Bahn -eq 'sh') { '(?m)^(TEAM_[A-Z0-9_]+)=' }
              else                { '(?m)^\$(TEAM_[A-Z0-9_]+)\s*=' }
    return @([regex]::Matches($text, $muster) |
             ForEach-Object { $_.Groups[1].Value }) | Select-Object -Unique
}

function Konfig-Abgleich {
    <#
      BL-200. Der Grundsatz "-Update fasst team.config.* nicht an" ist richtig;
      die Datei traegt Projektwerte. Es gab aber KEINEN Schritt, der die
      SCHLUESSELMENGE abgleicht: Ein Wert, den die Vorlage neu einfuehrt,
      erreichte eine bestehende Installation nie — und wurde auch nicht
      gemeldet.

      GEMESSEN IM FELD (Feld B, 2026-08-27), nicht vermutet: Nach einem Update
      fehlten in team.config.ps1 VIER Werte, die die Vorlage inzwischen setzt.
      TEAM_MELDUNG_TOOL (BL-182) ist dabei HART — `Team-Werkzeug ''` laeuft in
      `& $null` und bricht ab, fuer JEDES Verb des Rueckkanals. Das Update hat
      dort den Fix ausgeliefert und den Fehler mit woertlich derselben Meldung
      wiederhergestellt, nur eine Zeile tiefer. Jeder kuenftige Fix, der einen
      neuen Konfigurationswert einfuehrt, waere im Feld ab dem Update ein
      REGRESS statt eines Fixes.

      Derselbe Schnitt wie Python-Abgleich (BL-133), nur fuer die ganze
      Schluesselmenge statt fuer EINEN Wert.

      GEMELDET, NICHT REPARIERT: Der Installer kennt die Werte dieses Projekts
      nicht, und TEAM_KIT_PFAD ist Maschinensache.
    #>
    $hart = $false
    $gefunden = $false
    foreach ($eintrag in @(
        @{ Datei = 'team.config.sh';  Bahn = 'sh';  Vorlage = 'bash/entry/team.config.sh' },
        @{ Datei = 'team.config.ps1'; Bahn = 'ps1'; Vorlage = 'pwsh/entry/team.config.ps1' })) {
        $installiert = Join-Path $Ziel $eintrag.Datei
        $vorlage = Join-Path $KIT $eintrag.Vorlage
        if (-not (Test-Path -LiteralPath $installiert)) { continue }
        if (-not (Test-Path -LiteralPath $vorlage)) { continue }
        $gefunden = $true
        $soll = @(Konfig-Schluessel $vorlage $eintrag.Bahn)
        $ist  = @(Konfig-Schluessel $installiert $eintrag.Bahn)
        $fehlend = @($soll | Where-Object { $ist -notcontains $_ })
        if (-not $fehlend.Count) {
            Gruen "  [ok] $($eintrag.Datei): alle Werte der Vorlage sind da"
            continue
        }
        $vorlagenText = Get-Content -LiteralPath $vorlage -ErrorAction SilentlyContinue
        foreach ($name in $fehlend) {
            # Ein Wert, der OHNE Inhalt hart abbricht, verdient einen ROTEN
            # Befund statt eines gelben Hinweises: Die Installation ist danach
            # nicht unvollstaendig, sondern kaputt. Erkannt an der GATTUNG und
            # nicht an einer Namensliste — eine leere Werkzeugzeile laeuft in
            # einen Aufruf ohne Programm.
            if ($name -like '*_TOOL') {
                $hart = $true
                Rot  "  [x] $($eintrag.Datei): $name fehlt — OHNE diesen Wert bricht der Aufruf ab (BL-200)."
            } else {
                Gelb "  [!] $($eintrag.Datei): $name fehlt — die Bibliothek hat einen Rueckfall (BL-200)."
            }
            # Die kopierbare Zeile kommt aus der VORLAGE und nicht aus dem Kopf
            # des Lesers. Steht darin noch ein Platzhalter, ist der Wert
            # Projekt- oder Maschinensache; das wird ausdruecklich gesagt.
            $zeile = @($vorlagenText | Where-Object {
                $_ -match ('^\$?' + [regex]::Escape($name) + '[\s=]')
            }) | Select-Object -First 1
            if ($zeile) {
                Gelb "        $zeile"
                if ($zeile -match '\{\{') {
                    Gelb "        (Der Platzhalter ist Projekt- oder Maschinensache — von Hand fuellen.)"
                }
            }
        }
        Gelb "      Nachtragen von Hand — -Update fasst die Datei bewusst nicht an."
    }
    if (-not $gefunden) { Gelb "  [!] keine Konfiguration gefunden" }
    return (-not $hart)
}

function Basis-Werkzeug {
    <#
      Kit-BL-311: Das Update traegt Neues aus der Kit-Fassung selbst nach — was
      seit dem letzten Update in .gitignore-Fragment, Konfigurationsvorlage
      oder CLAUDE.md-Vorlage dazugekommen ist. Was damals schon da war und im
      Projekt fehlt, ist bewusst entfernt und wird weiter nur gemeldet
      (BL-109, BL-200). Die Logik steht EINMAL in geteilt/tools/kit_basis.py,
      fuer beide Bahnen; hier nur die Darstellung (Gegenstueck zu
      basis_werkzeug in install.sh).

      Rueckgabe: der Exit-Code des Werkzeugs (11: keine Basis oder kein
      Python — dann gilt der bisherige Weg).
    #>
    param([string[]]$Argumente)
    $py = Finde-Python
    if (-not $py) { return 11 }
    # Das Werkzeug schreibt UTF-8 (BL-133); ohne diese Umstellung laese
    # PowerShell seine Ausgabe in der OEM-Codepage, und jeder Pfad mit Umlaut
    # kaeme verstuemmelt an.
    $gemerkt = [Console]::OutputEncoding
    try {
        [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
        $zeilen = @(& $py (Join-Path $KIT 'geteilt\tools\kit_basis.py') @Argumente 2>&1)
        $rc = $LASTEXITCODE
    } finally { [Console]::OutputEncoding = $gemerkt }
    foreach ($z in $zeilen) {
        $t = "$z"
        if ($t -match '^ok (.*)$')     { Gruen "  [ok] $($Matches[1])" }
        elseif ($t -match '^! (.*)$')  { Gelb "  [!] $($Matches[1])" }
        elseif ($t -match '^- (.*)$')  { Write-Host "  $($Matches[1])" }
        elseif ($t)                    { Write-Host "  $t" }
    }
    return $rc
}

function Python-Abgleich {
    <#
      BL-133, derselbe Schnitt wie BL-109 bei der .gitignore: "-Update fasst
      team.config.* nicht an" ist richtig; "sieht sie gar nicht an" war es
      nicht.

      Ein Projekt, das vor BL-122/BL-131 eingerichtet wurde, traegt in BEIDEN
      Konfigurationen den Namen `python3` — die Vorlagen hatten damals gar
      keinen Platzhalter, es gab nichts zu fuellen. Unter Windows ist dieser
      Name nicht abwesend, sondern BELEGT: der App-Execution-Alias aus dem
      Microsoft Store. Er startet, schreibt "Python was not found" und endet
      mit 49.

      Die Wirkung ist deshalb keine Fehlermeldung, sondern eine LEERE Zahl.
      `.\team-status.ps1 -Budget` zeigte "Ralph-Logs (Bau, o. Archiv):
      USD" — nicht null, nicht Fehler, leer. Der Kostenpfad war seit dem
      Installationstag tot, und jedes Update meldete Erfolg.

      Geprueft wird der START, nicht die Existenz (Lehre BL-122). Gemeldet,
      nicht repariert: Die Konfiguration traegt Projektdaten, und der Nachtrag
      steht als kopierbare Zeile daneben.
    #>
    $kaputt = $false
    $gefunden = $false
    foreach ($name in @('team.config.sh', 'team.config.ps1')) {
        $pfad = Join-Path $Ziel $name
        if (-not (Test-Path $pfad)) { continue }
        $gefunden = $true
        $interpreter = Python-Aus-Config $pfad
        if (-not $interpreter) {
            Gelb "  [!] ${name}: kein Interpretername auffindbar — bitte die Zeile"
            Gelb "      mit team/tools/kosten.py von Hand ansehen."
            continue
        }
        $laeuft = $false
        if (Get-Command $interpreter -ErrorAction SilentlyContinue) {
            try {
                & $interpreter -c 'import sys; sys.exit(0 if sys.version_info[:2] >= (3, 11) else 1)' 2>$null | Out-Null
                $laeuft = ($LASTEXITCODE -eq 0)
            } catch { $laeuft = $false }
        }
        if ($laeuft) {
            Gruen "  [ok] ${name}: '$interpreter' startet und ist Python 3.11+"
            continue
        }
        $kaputt = $true
        # Startet er, ist er nur zu alt (seit Skizze H, Welle S5 verlangt das
        # Kit 3.11): Die Abhilfe ist ein neueres Python, nicht ein anderer Name
        # — dieselbe Unterscheidung wie in kit-einrichten.ps1.
        $alt = $null
        if (Get-Command $interpreter -ErrorAction SilentlyContinue) {
            try {
                $alt = & $interpreter -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>$null
                if ($LASTEXITCODE -ne 0) { $alt = $null }
            } catch { $alt = $null }
        }
        if ($alt) {
            Rot  "  [x] ${name}: '$interpreter' ist Python $("$alt".Trim()) — zu alt (gebraucht wird 3.11 oder neuer)."
        } else {
            Rot  "  [x] ${name}: '$interpreter' antwortet auf dieser Maschine nicht."
        }
        $hier = Finde-Python
        if ($hier)    { Gelb "      Hier laeuft Python 3.11+ unter dem Namen '$hier'." }
        elseif ($alt) { Gelb "      Es liess sich kein Python 3.11+ finden — erst Python aktualisieren."; $hier = 'python' }
        else          { Gelb "      Es liess sich auch kein anderer Name finden — Python fehlt."; $hier = 'python' }
        Gelb "      Nachtragen (-Update fasst die Datei nicht an):"
        if ($name -eq 'team.config.sh') {
            Gelb "        TEAM_PYTHON=`"`${TEAM_PYTHON:-$hier}`""
            Gelb "        TEAM_BEUTEBUCH_TOOL=`"`${TEAM_BEUTEBUCH_TOOL:-`$TEAM_PYTHON team/tools/beutebuch.py}`""
            Gelb "        TEAM_KOSTEN_TOOL=`"`${TEAM_KOSTEN_TOOL:-`$TEAM_PYTHON team/tools/kosten.py}`""
        } else {
            Gelb "        `$TEAM_BEUTEBUCH_TOOL = Team-Wert 'TEAM_BEUTEBUCH_TOOL' '$hier team/tools/beutebuch.py'"
            Gelb "        `$TEAM_KOSTEN_TOOL    = Team-Wert 'TEAM_KOSTEN_TOOL'    '$hier team/tools/kosten.py'"
            # BL-200, Nebenbefund: TEAM_MELDUNG_TOOL ist seit BL-182 die DRITTE
            # Zeile derselben Bauart und fehlte hier.
            Gelb "        `$TEAM_MELDUNG_TOOL   = Team-Wert 'TEAM_MELDUNG_TOOL'   '$hier team/tools/kit_meldung.py'"
        }
    }
    if (-not $gefunden) { Gelb "  [!] keine Konfiguration gefunden" }
    return (-not $kaputt)
}

# --- Kopieren -------------------------------------------------------------------
$script:Geschrieben = 0
$script:Uebersprungen = 0
$script:Abweichend = @()

function Kopiere {
    param([string]$Quelle, [string]$Rel, [switch]$Immer)
    $zielDatei = Join-Path $Ziel $Rel
    $ordner = Split-Path -Parent $zielDatei
    if ($ordner) { New-Item -ItemType Directory -Force -Path $ordner | Out-Null }
    if ((Test-Path $zielDatei) -and -not $Force -and -not $Immer) {
        $script:Uebersprungen++
        return
    }
    # BL-12: Wich die installierte Fassung vom Kit ab, kann darin ein LOKALER
    # Fix stecken, den noch niemand ans Kit zurueckgemeldet hat. Genau so ging
    # im Feld ein 12-USD-Fix an beutebuch.py verloren.
    #
    # Zwei Ausnahmen, beide aus demselben Grund: Briefings UND TEAM.md werden
    # nach dem Kopieren gerendert. Ihre installierte Fassung weicht deshalb
    # IMMER von der Kit-Fassung ab — die Platzhalter sind dort gefuellt. Ein
    # Warner, der bei jedem Lauf dieselben Dateien meldet, erzieht dazu, ihn zu
    # ueberlesen; dann geht der echte Fund darin unter (BL-175).
    if ($Immer -and (Test-Path $zielDatei) -and
        $Rel -notlike 'team/prompts/*' -and $Rel -ne 'TEAM.md') {
        $a = [System.IO.File]::ReadAllBytes($Quelle)
        $b = [System.IO.File]::ReadAllBytes($zielDatei)
        if ($a.Length -ne $b.Length -or [System.Convert]::ToBase64String($a) -ne [System.Convert]::ToBase64String($b)) {
            $script:Abweichend += $Rel
        }
    }
    Copy-Item -Path $Quelle -Destination $zielDatei -Force
    $script:Geschrieben++
}

function Schreibe {
    param([string]$Rel, [string]$Inhalt)
    $zielDatei = Join-Path $Ziel $Rel
    $ordner = Split-Path -Parent $zielDatei
    if ($ordner) { New-Item -ItemType Directory -Force -Path $ordner | Out-Null }
    if ((Test-Path $zielDatei) -and -not $Force) { $script:Uebersprungen++; return }
    [System.IO.File]::WriteAllText($zielDatei, $Inhalt, (Team-Kodierung $zielDatei))
    $script:Geschrieben++
}

function Kopiere-Infrastruktur {
    <#
      Die Dateien, die BEIDE Bahnen ausmachen. Aufgerufen von Erstinstallation
      und Update — damit kann keiner der beiden Wege eine Datei vergessen, die
      der andere kennt.
    #>
    param([switch]$Immer, [switch]$OhneConfig)
    # Je Bahn ein eigener Ordner, seit die Ablage getrennt ist. Die Paarung
    # Ordner/Muster steht ausdruecklich da: Ein Glob ueber beide Ordner wuerde
    # sonst wieder zusammenwerfen, was hier gerade getrennt wurde.
    foreach ($quelle in @(
            @{ Ordner = 'bash\entry'; Muster = '*.sh'  },
            @{ Ordner = 'pwsh\entry'; Muster = '*.ps1' },
            @{ Ordner = 'pwsh\entry'; Muster = '*.cmd' })) {
        foreach ($f in (Get-ChildItem (Join-Path $KIT $quelle.Ordner) -Filter $quelle.Muster -File -ErrorAction SilentlyContinue)) {
            if ($OhneConfig -and $f.Name -in @('team.config.sh', 'team.config.ps1')) { continue }
            if (Test-BahnAbgewaehlt $f.Name) { continue }
            Kopiere $f.FullName $f.Name -Immer:$Immer
        }
    }
    foreach ($f in @('bash\lib.sh', 'bash\redteam.sh')) {
        if (Test-BahnAbgewaehlt $f) { continue }
        Kopiere (Join-Path $KIT $f) "team/$(Split-Path -Leaf $f)" -Immer:$Immer
    }
    # *.psm1 UND *.ps1: team/redteam.ps1 ist die gemeinsame Sweep-Logik von
    # Harry und Marv. Sie fiel zuerst durch das Raster, weil unter team/ nur
    # nach lib-Modulen gesucht wurde — die Rollen starteten dann mit
    # "term './team/redteam.ps1' is not recognized". Die Gleichstandspruefung
    # in kit-test.sh sieht so etwas NICHT: Beide Installer waren gleich falsch.
    # Gefunden hat es der Trockenlauf, und genau dafuer steht er im Plan.
    # Ausdruecklich aufgezaehlt statt per Glob: pwsh\ enthaelt seit der
    # Bahn-Trennung AUCH install.ps1, kit-test.ps1, kit-einrichten.ps1 und
    # pruefe-windows.ps1. Ein '*.ps1' ueber den Ordner kopierte die vier
    # Kit-Werkzeuge in das team/ des Zielprojekts.
    foreach ($f in @('pwsh\lib.psm1', 'pwsh\redteam.ps1')) {
        if (Test-BahnAbgewaehlt $f) { continue }
        $voll = Join-Path $KIT $f
        if (Test-Path $voll) { Kopiere $voll "team/$(Split-Path -Leaf $f)" -Immer:$Immer }
    }
    foreach ($f in (Get-ChildItem (Join-Path $KIT 'geteilt\tools') -Filter '*.py' -File)) {
        Kopiere $f.FullName "team/tools/$($f.Name)" -Immer:$Immer
    }
    foreach ($f in (Get-ChildItem (Join-Path $KIT 'geteilt\prompts') -Filter '*.md' -File)) {
        Kopiere $f.FullName "team/prompts/$($f.Name)" -Immer:$Immer
    }
    foreach ($f in (Get-ChildItem (Join-Path $KIT 'geteilt\tests') -Filter 'test_*.py' -File)) {
        Kopiere $f.FullName "team/tests/$($f.Name)" -Immer:$Immer
    }
    # conftest.py ist KEIN Test, aber ohne sie laeuft keiner der Tests, die den
    # Doppelbahn-Harnisch nehmen. Sie faellt durch das test_*.py-Muster.
    Kopiere (Join-Path $KIT 'geteilt\tests\conftest.py') 'team/tests/conftest.py' -Immer:$Immer
}

# --- Die Werkbank des local kit (Skizze H, Welle S5a) -------------------------
# Gegenstueck zu den werkbank_*-Helfern in install.sh, ausfuehrlich dort.
function Werkbank-Gewollt {
    return ($Lokal -or (Test-Path -LiteralPath (Join-Path $Ziel 'team\werkbank') -PathType Container))
}

# Die Zeilen der Werkbank in team.config.* (Welle S5a bis S5c): der Bau, die
# vier Pruefrollen und der Architekt, je ihr Verb mit den Platzhaltern, die programmstufe.py
# verlangt. Gegenstueck zu werkbank_zeilen in install.sh.
$script:WerkbankVerben = [ordered]@{
    BAU   = 'bau {plan} {stufe}'
    HARRY = 'harry --plan {plan} --von {von}'
    MARV  = 'marv --plan {plan} --von {von}'
    FRANK = 'frank {hm}'
    AXEL  = 'axel {hm}'
    PLAN        = 'plan {auftrag}'
    AUSHAERTUNG = 'aushaertung {plan} --lokal'
    ABSCHLUSS   = 'abschluss {plan} --lokal'
}

function Werkbank-Zeilen {
    <# Die Zuweisungen fuer team.config.sh ('sh') oder team.config.ps1 ('ps1');
       mit -NurFehlende <datei> nur die, die dort noch nicht auf die Werkbank zeigen. #>
    param([string]$Art, [string]$Python, [string]$NurFehlende = '')
    $zeilen = @()
    foreach ($name in $script:WerkbankVerben.Keys) {
        $verb = $script:WerkbankVerben[$name]
        if ($NurFehlende -and (Test-Path -LiteralPath $NurFehlende) -and
            (Select-String -LiteralPath $NurFehlende -Pattern "^[^#]*TEAM_PROGRAMM_$name[^A-Z_].*team/werkbank/werkbank\.py" -Quiet)) {
            continue
        }
        if ($Art -eq 'sh') {
            $zeilen += 'TEAM_PROGRAMM_' + $name + '="$TEAM_PYTHON team/werkbank/werkbank.py ' + $verb + '"'
        } else {
            $zeilen += "`$TEAM_PROGRAMM_$name = Team-Wert 'TEAM_PROGRAMM_$name' '$Python team/werkbank/werkbank.py $verb'"
        }
    }
    return $zeilen
}

function Kopiere-Werkbank {
    param([switch]$Immer)
    foreach ($f in (Get-ChildItem (Join-Path $KIT 'geteilt\werkbank') -Filter '*.py' -File)) {
        Kopiere $f.FullName "team/werkbank/$($f.Name)" -Immer:$Immer
    }
    foreach ($f in (Get-ChildItem (Join-Path $KIT 'geteilt\werkbank\tests') -Filter '*.py' -File)) {
        Kopiere $f.FullName "team/werkbank/tests/$($f.Name)" -Immer:$Immer
    }
    foreach ($f in (Get-ChildItem (Join-Path $KIT 'geteilt\werkbank\tests\daten') -File -ErrorAction SilentlyContinue)) {
        Kopiere $f.FullName "team/werkbank/tests/daten/$($f.Name)" -Immer:$Immer
    }
    # Welle S89 (Kit-BL-623): das Plugin, mit dem install.sh den Selbsttest verteilt; diese Bahn faehrt ihn
    # noch einen nach dem anderen (plans/windows-nachweis.md)
    foreach ($f in (Get-ChildItem (Join-Path $KIT 'geteilt\werkbank\pytest_plugin') -Filter '*.py' -File -ErrorAction SilentlyContinue)) {
        Kopiere $f.FullName "team/werkbank/pytest_plugin/$($f.Name)" -Immer:$Immer
    }
    # Welle S5d: der Messstand samt Sieb und Stichprobe aus K5; die Datensaetze laedt
    # `werkbank.py benchmark laden` je Maschine nach ~/.werkbank/, nie ins Projekt.
    foreach ($f in (Get-ChildItem (Join-Path $KIT 'geteilt\werkbank\messstand') -File -ErrorAction SilentlyContinue |
                    Where-Object { $_.Extension -in '.py', '.md' })) {
        Kopiere $f.FullName "team/werkbank/messstand/$($f.Name)" -Immer:$Immer
    }
    foreach ($f in (Get-ChildItem (Join-Path $KIT 'geteilt\werkbank\messstand\ergebnisse') -Filter '*.json' -File -ErrorAction SilentlyContinue)) {
        Kopiere $f.FullName "team/werkbank/messstand/ergebnisse/$($f.Name)" -Immer:$Immer
    }
    # Welle S9a (Kit-BL-397): das Wissen je Sprache — je Ordner wissen\<sprache>\
    # der Index und die Karten, die Berater und Planer nachschlagen.
    foreach ($sprache in (Get-ChildItem (Join-Path $KIT 'geteilt\werkbank\wissen') -Directory -ErrorAction SilentlyContinue)) {
        foreach ($f in (Get-ChildItem $sprache.FullName -Filter '*.md' -File)) {
            Kopiere $f.FullName "team/werkbank/wissen/$($sprache.Name)/$($f.Name)" -Immer:$Immer
        }
    }
    # Welle S74 (Kit-BL-394): die Proben je Sprache — je Ordner proben\<sprache>\
    # die Aufgaben und unter loesungen\ je eine Loesung, die ihre Tests pruefen.
    foreach ($sprache in (Get-ChildItem (Join-Path $KIT 'geteilt\werkbank\proben') -Directory -ErrorAction SilentlyContinue)) {
        foreach ($f in (Get-ChildItem $sprache.FullName -Filter '*.md' -File)) {
            Kopiere $f.FullName "team/werkbank/proben/$($sprache.Name)/$($f.Name)" -Immer:$Immer
        }
        foreach ($f in (Get-ChildItem (Join-Path $sprache.FullName 'loesungen') -File -ErrorAction SilentlyContinue)) {
            Kopiere $f.FullName "team/werkbank/proben/$($sprache.Name)/loesungen/$($f.Name)" -Immer:$Immer
        }
    }
    # Welle S75a (Kit-BL-395): die Bruecke von pytest zu Node und die package.json eines Projekts in JavaScript;
    # Werkbank-Js legt sie von hier ins Projekt.
    foreach ($f in (Get-ChildItem (Join-Path $KIT 'geteilt\werkbank\js') -File -ErrorAction SilentlyContinue)) {
        Kopiere $f.FullName "team/werkbank/js/$($f.Name)" -Immer:$Immer
    }
    # Welle S84a (Kit-BL-582): der Tokenizer fuer PHP und die Bruecke zu PHP; Werkbank-Php legt sie ins Projekt.
    foreach ($f in (Get-ChildItem (Join-Path $KIT 'geteilt\werkbank\php') -File -ErrorAction SilentlyContinue)) {
        Kopiere $f.FullName "team/werkbank/php/$($f.Name)" -Immer:$Immer
    }
    # Welle S92 (Kit-BL-396): die Bruecke zu Flutter; Werkbank-Flutter legt sie ins Projekt.
    foreach ($f in (Get-ChildItem (Join-Path $KIT 'geteilt\werkbank\flutter') -File -ErrorAction SilentlyContinue)) {
        Kopiere $f.FullName "team/werkbank/flutter/$($f.Name)" -Immer:$Immer
    }
    # Welle S113 (Kit-BL-387): der Pruefer fuer PowerShell und die Bruecke dorthin; Werkbank-Pwsh legt sie ins Projekt.
    foreach ($f in (Get-ChildItem (Join-Path $KIT 'geteilt\werkbank\pwsh') -File -ErrorAction SilentlyContinue)) {
        Kopiere $f.FullName "team/werkbank/pwsh/$($f.Name)" -Immer:$Immer
    }
    $anzahl = @(Get-ChildItem (Join-Path $KIT 'geteilt\werkbank\tests') -Filter 'test_*.py' -File).Count
    Gruen "  [ok] team/werkbank/ — die Werkbank des local kit, $anzahl Testdateien"
}

function Werkbank-Berater {
    # Das Briefing des Beraters fuer Cline (Skizze H, Welle S7b; Gegenstueck zu
    # werkbank_berater in install.sh): gehoert dem Projekt — gelegt nur, wenn es fehlt.
    # Kit-BL-389: Im Update gleicht kit_basis.py es ab. Gleicht es einer frueheren
    # Fassung des Kits, hat das Projekt es nie angepasst, und es wird auf die
    # jetzige gehoben; sonst bleibt es, und ein Vorschlag liegt im Temp-Bereich.
    $datei = Join-Path $Ziel '.clinerules\consultant.md'
    if (Test-Path -LiteralPath $datei) {
        if ($Update) {
            $ablage = Join-Path ([System.IO.Path]::GetTempPath()) `
                                ("team-kit-briefing-" + [guid]::NewGuid().ToString('N').Substring(0, 8))
            New-Item -ItemType Directory -Force -Path $ablage | Out-Null
            $gerendert = Join-Path $ablage 'consultant.md'
            Copy-Item -LiteralPath (Join-Path $KIT 'bootstrap\consultant.md') -Destination $gerendert -Force
            Fuelle-Datei -Pfad $gerendert
            $rc = Basis-Werkzeug @('briefing', '--ziel', $Ziel, '--kit', $KIT, '--neu', $gerendert,
                                   '--ablage', $ablage, '--bahn', 'ps1')
            Remove-Item -LiteralPath $gerendert -Force -ErrorAction SilentlyContinue
            if ($rc -ne 10) { Remove-Item -LiteralPath $ablage -Recurse -Force -ErrorAction SilentlyContinue }
            if ($rc -eq 0 -or $rc -eq 10) { return }
        }
        Gelb "  - .clinerules/consultant.md liegt schon — unangetastet (Projektdatei)."
        return
    }
    New-Item -ItemType Directory -Force -Path (Join-Path $Ziel '.clinerules') | Out-Null
    Copy-Item -LiteralPath (Join-Path $KIT 'bootstrap\consultant.md') -Destination $datei
    Fuelle-Datei -Pfad $datei
    $script:Geschrieben++
    Gruen "  [ok] .clinerules/consultant.md (das Briefing des Beraters fuer Cline)"
}

function Werkbank-Hooks {
    # Hooks fuer Cline (Welle S114, Kit-BL-387; Gegenstueck zu werkbank_hooks in install.sh). Laeuft der Berater
    # nicht, tippt der Hook seinen Befehl in das Terminal, in dem er zuletzt lief; geht das nicht, haelt Cline die
    # Nachricht an. Cline ruft unter Windows .clinerules\hooks\<Ereignis>.ps1, unter Linux die ausfuehrbare Datei ohne
    # Endung: Die legt nur ab, wer sie ausfuehrbar machen kann. Eine fremde Datei dieses Namens bleibt unangetastet.
    foreach ($name in @('TaskStart', 'TaskResume', 'UserPromptSubmit')) {
        $paare = [ordered]@{ "$name.ps1" = 'pwsh\cline_hook.ps1' }
        if (-not $IsWindows) { $paare[$name] = 'cline_hook.py' }
        foreach ($datei in $paare.Keys) {
            $rel = ".clinerules/hooks/$datei"
            $da = Join-Path $Ziel $rel
            if ((Test-Path -LiteralPath $da) -and
                -not (Select-String -LiteralPath $da -SimpleMatch 'Kit-BL-446' -Quiet)) {
                Gelb "  - $rel liegt schon und ist nicht vom Kit — unangetastet."
                continue
            }
            Kopiere (Join-Path $KIT "geteilt\werkbank\$($paare[$datei])") $rel -Immer:$Update
            if ($datei -eq $name) { & chmod 755 $da }
        }
    }
    Gruen "  [ok] .clinerules/hooks/ (laeuft der Berater nicht, startet Cline ihn in seinem Terminal wieder)"
}

function Sprache-Aus([string]$Wert) {
    # Welle S75a (Kit-BL-395): die Sprache des Produkts aus der Antwort: bash, js (auch javascript), php, flutter
    # (auch dart), pwsh (auch powershell) oder python; leer, wenn das Kit sie nicht kennt (Kit-BL-701, siehe install.sh)
    switch ($Wert.Trim().ToLower()) {
        { $_ -like 'bash*' -or $_ -in 'sh', 'shell' } { return 'bash' }
        { $_ -eq 'js' -or $_ -like 'javascript*' -or $_ -like 'html*' -or $_ -eq 'css' } { return 'js' }
        { $_ -like 'php*' } { return 'php' }  # Welle S84a (Kit-BL-582)
        { $_ -like 'dart*' -or $_ -like 'flutter*' } { return 'flutter' }  # Welle S92 (Kit-BL-396)
        { $_ -like 'pwsh*' -or $_ -like 'powershell*' -or $_ -eq 'ps1' } { return 'pwsh' }  # Welle S113 (Kit-BL-387)
        { $_ -in '', 'py' -or $_ -like 'python*' } { return 'python' }
        default { return '' }
    }
}
function Sprache-Klaeren([string]$Wert) {
    # Welle S99 (Kit-BL-701): Bis dahin wurde aus einer unbekannten Sprache still Python. Jetzt fragt der Installer
    # noch einmal; ohne Mensch endet er mit Exit 2.
    while (-not ($kennt = Sprache-Aus $Wert)) {
        Gelb "  [!] `"$Wert`" baut das local kit noch nicht. Es kann: Python, Bash, JavaScript, PHP, Flutter (Dart) und PowerShell."
        if (-not $Interaktiv) { exit 2 }
        $Wert = Read-Host "  Sprache [python]"
    }
    return $kennt
}

function Pruefbefehl-Klaeren([string]$Befehl) {
    # Kit-BL-424 (Welle S100): Gegenstueck zu pruefbefehl_klaeren in install.sh. Ohne Ordner faehrt pytest bei jedem
    # Lauf auch die Tests des Kits mit; einen falschen Ordner findet es nicht. Wer bei seinem Befehl bleibt, tippt
    # ihn noch einmal.
    $py = Finde-Python
    while ($Befehl -and $py) {
        $befund = @(& $py (Join-Path $KIT 'geteilt/tools/smoke_warten.py') ordner --befehl $Befehl `
                        --projekt $Ziel --test-ordner $TestOrdner 2>$null)
        if ($LASTEXITCODE -ne 3 -or -not $befund) { break }
        Gelb "  [!] $($befund[0])"
        $vorschlag = if ($befund.Count -gt 1) { $befund[1] -replace '^[^:]*: ', '' } else { $Befehl }
        if (-not $Interaktiv) {
            if ($vorschlag -ne $Befehl) { Gelb "      Besser waere: $vorschlag" }
            break
        }
        $neu = Read-Host "  Pruefbefehl [$vorschlag]"
        if (-not $neu) { $Befehl = $vorschlag; break }
        if ($neu -eq $Befehl) { break }
        $Befehl = $neu
    }
    $global:LASTEXITCODE = 0
    return $Befehl
}

function Werkbank-Js {
    # Welle S75a (Kit-BL-395): ein Projekt in JavaScript (stack = "js") bekommt die Bruecke von pytest zu Node unter
    # dem Testordner (sie gehoert dem Kit: jedes Update legt sie neu ab) und die package.json mit "type": "module"
    # (sie gehoert dem Projekt: gelegt nur, wenn sie fehlt).
    $toml = Join-Path $Ziel 'werkbank.toml'
    if (-not (Test-Path -LiteralPath $toml)) { return }
    if (-not (Select-String -LiteralPath $toml -Pattern '^\s*stack\s*=\s*"js"' -Quiet)) { return }
    $tests = if ($TestOrdner) { $TestOrdner.TrimEnd('/', '\') } else { 'tests' }
    New-Item -ItemType Directory -Force -Path (Join-Path $Ziel $tests) | Out-Null
    foreach ($name in @('jsbruecke.py', 'jsbruecke.mjs', 'browserblick.py', 'browserblick.mjs')) {
        Kopiere (Join-Path $KIT "geteilt\werkbank\js\$name") "$tests/$name" -Immer:$Update
    }
    Gruen "  [ok] $tests/jsbruecke.py und jsbruecke.mjs — die Bruecke von pytest zu Node"
    # Welle S122 (Kit-BL-777): der Blick in den echten Browser; ohne Firefox sagt die Probe, dass niemand hinsah
    Gruen "  [ok] $tests/browserblick.py und browserblick.mjs — der Blick in den Browser (Firefox, ohne Fenster)"
    $paket = Join-Path $Ziel 'package.json'
    if (-not (Test-Path -LiteralPath $paket)) {
        Copy-Item -LiteralPath (Join-Path $KIT 'geteilt\werkbank\js\package.json') -Destination $paket
        $script:Geschrieben++
        Gruen '  [ok] package.json mit "type": "module" (ES-Module, ohne Pakete)'
    } elseif (-not (Select-String -LiteralPath $paket -Pattern '"type"\s*:\s*"module"' -Quiet)) {
        Gelb '  [!] package.json traegt kein "type": "module" — ohne es prueft node --check ein'
        Gelb '      Modul .js nicht verlaesslich, und bau lehnt ab. Eintragen: "type": "module"'
    }
    if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
        Gelb '  [!] Node.js fehlt: Die Tests rufen den Code ueber node auf.'
    }
}

function Werkbank-Php {
    # Welle S84a (Kit-BL-582): ein Projekt in PHP (stack = "php") bekommt die Bruecke von pytest zu PHP unter dem
    # Testordner (sie gehoert dem Kit: jedes Update legt sie neu ab). Die Zeilen fuer .gitignore traegt
    # Werkbank-Gitignore ein (Kit-BL-604).
    $toml = Join-Path $Ziel 'werkbank.toml'
    if (-not (Test-Path -LiteralPath $toml)) { return }
    if (-not (Select-String -LiteralPath $toml -Pattern '^\s*stack\s*=\s*"php"' -Quiet)) { return }
    $tests = if ($TestOrdner) { $TestOrdner.TrimEnd('/', '\') } else { 'tests' }
    New-Item -ItemType Directory -Force -Path (Join-Path $Ziel $tests) | Out-Null
    foreach ($name in @('phpbruecke.py', 'phpbruecke.php')) {
        Kopiere (Join-Path $KIT "geteilt\werkbank\php\$name") "$tests/$name" -Immer:$Update
    }
    Gruen "  [ok] $tests/phpbruecke.py und phpbruecke.php — die Bruecke von pytest zu PHP"
    if (-not (Get-Command php -ErrorAction SilentlyContinue)) {
        Gelb '  [!] PHP fehlt: Die Tests rufen den Code ueber php auf.'
    }
}

function Werkbank-Flutter {
    # Welle S92 (Kit-BL-396): ein Projekt in Flutter (stack = "flutter") bekommt die Bruecke von pytest zu Flutter unter
    # dem Testordner (sie gehoert dem Kit: jedes Update legt sie neu ab) und, was der App an Geruest fehlt; das legt
    # flutterprojekt.py an, nie ueber etwas, das da ist (Gegenstueck zu werkbank_flutter in install.sh). Laeuft nach dem
    # Anlegen der .gitignore, denn es traegt dort Zeilen nach.
    $toml = Join-Path $Ziel 'werkbank.toml'
    if (-not (Test-Path -LiteralPath $toml)) { return }
    if (-not (Select-String -LiteralPath $toml -Pattern '^\s*stack\s*=\s*"flutter"' -Quiet)) { return }
    $tests = if ($TestOrdner) { $TestOrdner.TrimEnd('/', '\') } else { 'tests' }
    New-Item -ItemType Directory -Force -Path (Join-Path $Ziel $tests) | Out-Null
    foreach ($f in (Get-ChildItem (Join-Path $KIT 'geteilt\werkbank\flutter') -File)) {
        Kopiere $f.FullName "$tests/$($f.Name)" -Immer:$Update
    }
    Gruen "  [ok] $tests/flutterbruecke.py und zwei Dateien .dart — die Bruecke von pytest zu Flutter"
    $py = Finde-Python
    if (-not $py) { return }
    Push-Location -LiteralPath $Ziel
    try { & $py -X utf8 'team/werkbank/flutterprojekt.py' } finally { Pop-Location }
}

function Werkbank-Pwsh {
    # Welle S113 (Kit-BL-387): ein Projekt in PowerShell (stack = "pwsh") bekommt die Bruecke von pytest zu PowerShell
    # unter dem Testordner (sie gehoert dem Kit: jedes Update legt sie neu ab). PowerShell 7 ist da: Dieser Installer
    # laeuft darin.
    $toml = Join-Path $Ziel 'werkbank.toml'
    if (-not (Test-Path -LiteralPath $toml)) { return }
    if (-not (Select-String -LiteralPath $toml -Pattern '^\s*stack\s*=\s*"pwsh"' -Quiet)) { return }
    $tests = if ($TestOrdner) { $TestOrdner.TrimEnd('/', '\') } else { 'tests' }
    New-Item -ItemType Directory -Force -Path (Join-Path $Ziel $tests) | Out-Null
    foreach ($name in @('pwshbruecke.py', 'pwshbruecke.ps1')) {
        Kopiere (Join-Path $KIT "geteilt\werkbank\pwsh\$name") "$tests/$name" -Immer:$Update
    }
    Gruen "  [ok] $tests/pwshbruecke.py und pwshbruecke.ps1 — die Bruecke von pytest zu PowerShell"
}

function Werkbank-Datenbank {
    # Welle S86 (Kit-BL-602): Fehlt einem Projekt in PHP die Datenbank zum Ausprobieren (einstellungen.ini), nennt der
    # Installer den Befehl, der sie einrichtet (Gegenstueck zu werkbank_datenbank in install.sh). Den Schritt als root
    # tippt immer der Mensch selbst (S86b, Kit-BL-603). Unter Windows faehrt der Installer den Befehl nicht: Ohne den
    # Socket von MariaDB ist dieser Weg dort noch nicht gebaut.
    $toml = Join-Path $Ziel 'werkbank.toml'
    if (-not (Test-Path -LiteralPath $toml)) { return }
    if (-not (Select-String -LiteralPath $toml -Pattern '^\s*stack\s*=\s*"php"' -Quiet)) { return }
    if (Test-Path -LiteralPath (Join-Path $Ziel 'einstellungen.ini')) { return }
    $py = if ($IsWindows) { 'python' } else { 'python3' }
    Write-Host ""
    Gelb "  [!] Die Datenbank zum Ausprobieren fehlt noch (einstellungen.ini). Einmal in deinem Terminal:"
    Write-Host "    cd `"$Ziel`"; $py team/werkbank/werkbank.py datenbank"
    Gelb "      Der Befehl schreibt einstellungen.ini und zeigt dir die eine Zeile, die du selbst als root tippst."
}

function Werkbank-Toml {
    # werkbank.toml gehoert dem Projekt: gelegt nur, wenn sie fehlt.
    $datei = Join-Path $Ziel 'werkbank.toml'
    if (Test-Path -LiteralPath $datei) {
        Gelb "  - werkbank.toml liegt schon — unangetastet (Projektdatei)."
        if (Select-String -LiteralPath $datei -Pattern '^\[wege\]' -Quiet) {
            Gelb "    Die Tabelle [wege] darin gilt im Kit nicht: Den Weg gibt das Kit"
            Gelb "    (TEAM_WEG_RALPH, Zuruf); bau nennt sie als Hinweis."
        }
        return
    }
    Copy-Item -LiteralPath (Join-Path $KIT 'bootstrap\werkbank.toml') -Destination $datei
    $script:Geschrieben++
    Gruen "  [ok] werkbank.toml (OpenRouter-Modell, Stack; kein Weg)"
}

function Werkbank-Wege-Lokal {
    # Kit-BL-529 (Welle S56): die Wege der sechs Rollen in einer Konfiguration auf lokal (sh und ps1). Gegenstueck zu
    # werkbank_wege_lokal in install.sh; die BOM bleibt, wie sie war.
    param([string]$Datei)
    $roh = [System.IO.File]::ReadAllBytes($Datei)
    $bom = ($roh.Length -ge 3 -and $roh[0] -eq 0xEF -and $roh[1] -eq 0xBB -and $roh[2] -eq 0xBF)
    $text = [System.IO.File]::ReadAllText($Datei, [System.Text.Encoding]::UTF8)
    $r = 'RALPH|HARRY|MARV|FRANK|AXEL|ARCHITEKT'
    $text = [regex]::Replace($text, '(?m)^(TEAM_WEG_(?:' + $r + ')="\$\{TEAM_WEG_(?:' + $r + '):-)entfernt(\}")',
                             '${1}lokal${2}')
    $text = [regex]::Replace($text, '(?m)^(\$TEAM_WEG_(?:' + $r + ") = Team-Wert 'TEAM_WEG_(?:" + $r +
                             ")' ')entfernt(')", '${1}lokal${2}')
    [System.IO.File]::WriteAllText($Datei, $text, (New-Object System.Text.UTF8Encoding($bom)))
}

function Ersetze-Einmal {
    # Kit-BL-531 (Welle S56): ersetzt in einer Datei die erste Fundstelle; die BOM bleibt, wie sie war.
    # Rueckgabe: $true, wenn es die Stelle gab.
    param([string]$Datei, [string]$Alt, [string]$Neu)
    if (-not (Test-Path -LiteralPath $Datei)) { return $false }
    $roh = [System.IO.File]::ReadAllBytes($Datei)
    $bom = ($roh.Length -ge 3 -and $roh[0] -eq 0xEF -and $roh[1] -eq 0xBB -and $roh[2] -eq 0xBF)
    $text = [System.IO.File]::ReadAllText($Datei, [System.Text.Encoding]::UTF8)
    $i = $text.IndexOf($Alt, [System.StringComparison]::Ordinal)
    if ($i -lt 0) { return $false }
    $text = $text.Substring(0, $i) + $Neu + $text.Substring($i + $Alt.Length)
    [System.IO.File]::WriteAllText($Datei, $text, (New-Object System.Text.UTF8Encoding($bom)))
    return $true
}

function Werkbank-Gitignore {
    # /notizen/: bau lehnt einen Notizordner ab, den Git nicht ignoriert.
    $datei = Join-Path $Ziel '.gitignore'
    # Kit-BL-604 (Welle S86b): Ein Projekt in PHP haelt die Zugangsdaten seiner Datenbank und das SQL fuer root aus
    # git. Bis S86 trug Werkbank-Php die Zeile ein, bevor es in einem frischen Projekt eine .gitignore gab.
    $toml = Join-Path $Ziel 'werkbank.toml'
    if ((Test-Path -LiteralPath $toml) -and (Select-String -LiteralPath $toml -Pattern '^\s*stack\s*=\s*"php"' -Quiet)) {
        $fehlt = @('/einstellungen.ini', '/einstellungen.sql') | Where-Object {
            -not ((Test-Path -LiteralPath $datei) -and
                  (Select-String -LiteralPath $datei -Pattern ('^' + [regex]::Escape($_) + '$') -Quiet))
        }
        if ($fehlt) {
            $php = "`n# Die Datenbank zum Ausprobieren: Zugangsdaten und SQL fuer root, nie in git (Kit-BL-582, Kit-BL-603)`n" +
                   (($fehlt -join "`n") + "`n")
            [System.IO.File]::AppendAllText($datei, $php, (New-Object System.Text.UTF8Encoding($false)))
            Gruen "  [ok] .gitignore: /einstellungen.ini und /einstellungen.sql (die Datenbank zum Ausprobieren)"
        }
    }
    # Kit-BL-443 (Welle S24): Die Tests des local kit laufen immer mit pytest; der Cache __pycache__/ entsteht neben
    # jedem Test und gehoert nie in Git. Auch das Update traegt die Zeile nach.
    if (-not ((Test-Path -LiteralPath $datei) -and
              (Select-String -LiteralPath $datei -Pattern '^__pycache__/$' -Quiet))) {
        $cache = "`n# --- Tests des local kit (pytest) -----------------------------------------------`n" +
                 "# Der Cache von Python entsteht neben jedem Test; nie versionieren (Kit-BL-443).`n__pycache__/`n"
        [System.IO.File]::AppendAllText($datei, $cache, (New-Object System.Text.UTF8Encoding($false)))
        Gruen "  [ok] .gitignore: __pycache__/ (Tests des local kit)"
    }
    if ((Test-Path -LiteralPath $datei) -and
        (Select-String -LiteralPath $datei -Pattern '^/notizen/$' -Quiet)) { return }
    $versioniert = @(& git -C $Ziel ls-files -- notizen 2>$null)
    if ($versioniert.Count -gt 0 -and $versioniert[0]) {
        Gelb "  [!] notizen/ ist in diesem Projekt versioniert — die Werkbank braucht einen"
        Gelb "      eigenen Notizordner: WERKBANK_NOTIZEN auf einen Ordner ausserhalb setzen."
        return
    }
    $block = "`n# --- Werkbank des local kit (install --lokal) -------------------------------`n" +
             "# Notizen und Protokoll der Werkbank; bau lehnt einen Notizordner ab, den Git`n" +
             "# nicht ignoriert (WERKBANK_NOTIZEN setzt einen anderen Ort).`n/notizen/`n"
    [System.IO.File]::AppendAllText($datei, $block, (New-Object System.Text.UTF8Encoding($false)))
    Gruen "  [ok] .gitignore: /notizen/ (Werkbank)"
}

function Werkbank-Selbsttest {
    <#
      Die Suite der Werkbank fuer sich: Die Kit-Tests holen ihre Helfer mit
      `from conftest import …`, und zwei conftest.py in EINEM Lauf lieferten
      ihnen die falsche. Laeuft im Zielordner (Push-Location des Aufrufers).
      Rueckgabe: $true, wenn gruen oder keine Werkbank da ist.
    #>
    param([hashtable]$Pt)
    if (-not (Test-Path -LiteralPath (Join-Path $Ziel 'team\werkbank\tests') -PathType Container)) { return $true }
    $log = Join-Path ([System.IO.Path]::GetTempPath()) "team-werkbank-pytest-$PID-$(Get-Date -Format 'yyyyMMddHHmmss').log"
    # Kit-BL-524 (Welle S54): sichtbar wie die Regressionstests (BL-179); bis dahin
    # lief die Suite vollstaendig ins Log, und im Feld sah der Installer eingefroren aus.
    Write-Host '  Suite der Werkbank, einige Minuten:'
    # Kit-BL-685 (Welle S99): Tests mit dem echten Werkzeug einer Sprache laufen nur in einem Projekt dieser Sprache.
    # $env: gilt fuer den ganzen Prozess, darum danach wieder weg.
    $toml = Join-Path $Ziel 'werkbank.toml'
    $stack = if (Test-Path -LiteralPath $toml) { Select-String -LiteralPath $toml -Pattern '^\s*stack\s*=\s*"([a-z]+)"' | Select-Object -First 1 }
    if ($stack) { $env:WERKBANK_TESTS_SPRACHE = $stack.Matches[0].Groups[1].Value }
    try { $rc = Pytest-Mitschnitt -Pt $Pt -Log $log -Ordner 'team/werkbank/tests' }
    finally { Remove-Item Env:WERKBANK_TESTS_SPRACHE -ErrorAction SilentlyContinue }
    if ($rc -eq 0) {
        $zeile = (Select-String -Path $log -Pattern '\d+ passed' | Select-Object -First 1)
        Gruen "  [ok] Suite der Werkbank gruen ($($zeile.Matches[0].Value))"
        Remove-Item -LiteralPath $log -ErrorAction SilentlyContinue  # Kit-BL-731: gebraucht nur, wenn etwas rot ist
        return $true
    }
    Rot "  [x] Suite der Werkbank NICHT gruen — Log: $log"
    Get-Content -Tail 3 $log | ForEach-Object { Write-Host "      $_" }
    return $false
}

# BL-318: Den Arbeitsbaum festhalten, BEVOR der Installer etwas schreibt — die
# Commit-Zeile am Ende nimmt dann genau das, was er geaendert hat, und nennt,
# was schon vorher dalag. Dort stand `add -A`, und im Feld landete eine halbe
# Produktaenderung im Commit "chore: T.E.A.M. aktualisiert".
$commitPy = Finde-Python
$commitTool = Join-Path $KIT 'geteilt\tools\kit_stand.py'
if ($commitPy) { & $commitPy $commitTool vorher --ziel $Ziel 2>$null | Out-Null }

function Commit-Vorschlag {
    # Die Commit-Zeilen ueber genau die Pfade des Installers (BL-318). Ohne
    # Python bleibt nur der Rat, vorher hinzusehen.
    param([string]$Nachricht, [string]$Einzug = '')
    if ($commitPy) {
        $zeilen = @(& $commitPy $commitTool commit-vorschlag --ziel $Ziel --nachricht $Nachricht 2>$null)
        if ($LASTEXITCODE -eq 0 -and $zeilen.Count) {
            foreach ($z in $zeilen) { Write-Host "$Einzug$z" }
            return
        }
    }
    Write-Host "$Einzug    git -C `"$Ziel`" status    # erst ansehen: nur die Dateien des T.E.A.M. gehoeren hinein"
    Write-Host "$Einzug    git -C `"$Ziel`" add -- <diese Pfade>; git -C `"$Ziel`" commit -m `"$Nachricht`""
}

# ================================================================ Update-Pfad
if ($Update) {
    Kopf "Update — nur Team-Infrastruktur"
    # BL-126: Als Merkmal einer Installation zaehlt JEDE der beiden
    # Konfigurationen. Bis hierher zaehlte nur die Bash-Fassung — und damit
    # war der Rueckweg, den BL-119 ausdruecklich verspricht ("ein Update ohne
    # Schalter macht das Projekt wieder vollstaendig"), fuer ein mit -NurPwsh
    # installiertes Projekt versperrt: Der Installer erklaerte es fuer keine
    # Installation und stieg aus, bevor er die fehlende Bahn nachziehen
    # konnte. Auf dieser Bahn wiegt es schwerer als auf der anderen — ein
    # Windows-Projekt OHNE bash ist der Normalfall, fuer den sie gebaut ist.
    $configSh  = Join-Path $Ziel 'team.config.sh'
    $configPs1 = Join-Path $Ziel 'team.config.ps1'
    if (-not (Test-Path $configSh) -and -not (Test-Path $configPs1)) {
        Rot "FEHLER: $Ziel sieht nicht nach einer T.E.A.M.-Installation aus"
        Write-Host "  (weder team.config.sh noch team.config.ps1). Fuer eine"
        Write-Host "  Erstinstallation ohne -Update aufrufen."
        exit 2
    }

    # BL-147: Welche Bahn ein Projekt faehrt, sagt die ABLAGE — nicht der
    # Schalter, den beim Update gerade niemand tippt. Bis hierher galt der
    # Umkehrschluss: Ein Update ohne Schalter machte das Projekt "wieder
    # vollstaendig" (BL-119) und legte die zweite Bahn dazu. Als Rueckweg aus
    # einer Abwahl gedacht — im Feld ist es der Normalfall geworden, und der
    # Normalfall will keine zweite Bahn.
    #
    # Feld A, 2026-08-22: Ein Routine-Update legte 21 pwsh-Dateien in ein
    # reines Bash-Projekt. Untracked, unbestellt, und weil sie im Baum lagen,
    # fuhr die Testsuite ab da eine Bahn mit, die dort niemand faehrt (conftest
    # entscheidet an der ANWESENHEIT der Dateien). Auf dieser Bahn gilt es
    # spiegelbildlich: Ein Windows-Projekt bekommt keine .sh dazu.
    #
    # Der Rueckweg bleibt, er wird nur ausdruecklich: -BeideBahnen. Derselbe
    # Schnitt wie bei der Abwahl selbst ("kommt vom Anwender, nie vom
    # Installer") — nur jetzt in beide Richtungen.
    if (-not $NurBahn -and -not $BeideBahnen) {
        $hatBash = Test-BahnLiegtDa 'bash'
        $hatPwsh = Test-BahnLiegtDa 'pwsh'
        if ($hatBash -and -not $hatPwsh)      { $script:NurBahn = 'bash' }
        elseif ($hatPwsh -and -not $hatBash)  { $script:NurBahn = 'pwsh' }
        if ($script:NurBahn) {
            # Setze-Werte laeuft weiter unten und liest $script:NurBahn — die
            # Regeltexte bekommen ihre Pfade damit aus der ERKANNTEN Bahn.
            # Sonst nennt der Systemprompt jeder Rolle Dateien, die es hier
            # nicht gibt (BL-139).
            Gruen "  [ok] Einbahnige Ablage erkannt: nur die $($script:NurBahn)-Bahn (BL-147)"
            Write-Host "    Das Update haelt sie einbahnig und legt keine Dateien der"
            Write-Host "    anderen Bahn dazu. Zweibahnig machen (ausdruecklich):"
            Write-Host "      pwsh -File '$KIT\pwsh\install.ps1' '$Ziel' -Update -BeideBahnen"
        }
    }

    # BL-10: NIEMALS in einen laufenden Lauf hinein aktualisieren. Real
    # passiert: Ein Update waehrend eines aktiven Laufs legte frische,
    # uncommittete Dateien in team/ ab; der naechste Read-Only-Lauf wertete sie
    # als Guard-Verletzung, rollte sie zurueck und buchte seine Runde als
    # Fehlschlag — dritte Stagnation in Folge, Lauf gestoppt.
    #
    # Hier steht eine ECHTE Sperrpruefung: FileShare::None wird vom
    # Betriebssystem durchgesetzt, anders als das kooperative flock.
    #
    # BL-199, dritte Stelle derselben Gattung: Seit BL-190 gibt es ZWEI
    # Sperrartefakte, und der Ordner der bash-Bahn war hier unsichtbar — ein
    # bash-Lauf auf einer Windows-Maschine lief also genau in den Schaden
    # hinein, gegen den dieser Block gebaut ist. Ausgewertet wird `winpid`
    # (eine MSYS-PID liegt ausserhalb des Windows-Prozessraums, gemessen);
    # fehlt sie, gilt die Sperre als GEHALTEN. Vorsicht ist hier die richtige
    # Richtung: Ein zu Unrecht abgelehntes Update kostet einen Satz, ein zu
    # Unrecht erlaubtes hat im Feld einen laufenden Lauf gestoppt.
    #
    # Ausgeschrieben und nicht aus lib.psm1 geholt, weil der Installer bewusst
    # nichts importiert — die Zusicherung, dass beide Stellen dieselbe Frage
    # gleich beantworten, haengt deshalb an einem Testfall (wie auf der
    # bash-Bahn seit BL-190).
    $laufLaeuft = $false
    $lockOrdner = Join-Path $Ziel '.team-loop.lock.d'
    if (Test-Path -LiteralPath $lockOrdner -PathType Container) {
        $wp = Join-Path $lockOrdner 'winpid'
        $wpWert = ''
        if (Test-Path -LiteralPath $wp -PathType Leaf) {
            $wpWert = (Get-Content -LiteralPath $wp -Raw -ErrorAction SilentlyContinue)
            if ($wpWert) { $wpWert = $wpWert.Trim() }
        }
        if ($wpWert -match '^[0-9]+$') {
            if (Get-Process -Id ([int]$wpWert) -ErrorAction SilentlyContinue) { $laufLaeuft = $true }
        } else {
            $laufLaeuft = $true
        }
    }
    $lock = Join-Path $Ziel '.team-loop.lock'
    if (-not $laufLaeuft -and (Test-Path $lock)) {
        $frei = $false
        try {
            $s = [System.IO.File]::Open($lock, [System.IO.FileMode]::Open,
                 [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None)
            $s.Close(); $frei = $true
        } catch { $frei = $false }
        if (-not $frei) { $laufLaeuft = $true }
    }
    if ($laufLaeuft) {
        Rot "FEHLER: In $Ziel laeuft gerade ein Team-Lauf (die Sperre ist gehalten)."
        Write-Host "  Ein Update wuerde uncommittete Dateien in team\ ablegen. Der naechste"
        Write-Host "  Read-Only-Lauf (Harry/Marv/Axel) wertet die als Guard-Verletzung,"
        Write-Host "  raeumt sie weg und bucht seine Runde als Fehlschlag — im Feld hat das"
        Write-Host "  einen laufenden Lauf gestoppt (BL-10)."
        Write-Host "  Erst den Lauf beenden lassen, dann erneut aufrufen."
        Write-Host "  Liegt .team-loop.lock.d von einem beendeten bash-Lauf, entferne den Ordner"
        Write-Host "  von Hand: Remove-Item -Recurse -Force '$lockOrdner' (BL-199)."
        exit 2
    }

    $dreckig = & git -C $Ziel status --porcelain 2>$null
    if ($dreckig) {
        Gelb "  [!] Der Arbeitsbaum ist nicht sauber. Das Update mischt seine Dateien"
        Gelb "      unter deine. Empfehlung: abbrechen (Strg+C), erst committen."
        Gelb "      Weiter in 5 s ..."
        Start-Sleep -Seconds 5
    }

    # Projektwerte aus der INSTALLIERTEN Konfiguration lesen, nicht aus den
    # Defaults — sonst bekaemen die Rollen-Briefings die falschen Pfade und
    # damit eine falsche Guard-Grenze.
    #
    # Bevorzugt die .sh-Fassung: Sie liegt in jeder zweibahnigen Ablage, auch
    # in einer, die vor der pwsh-Bahn entstanden ist. Sie liegt aber NICHT in
    # einem mit -NurPwsh installierten Projekt (BL-126) — dort stehen die
    # Werte nur in der .ps1, und die hat eine eigene, ebenso feste Form:
    # $TEAM_X = Team-Wert 'TEAM_X' 'wert'. Gelesen statt gesourct, wie auf der
    # anderen Bahn: Ein Dot-Sourcing wuerde die Konfiguration des ZIELS in
    # den Installer laden und dessen eigene Variablen ueberschreiben.
    $konf = @{}
    if (Test-Path $configSh) {
        $konfQuelle = 'team.config.sh'
        foreach ($zeile in [System.IO.File]::ReadAllLines($configSh)) {
            $m = [regex]::Match($zeile, '^(TEAM_[A-Z_]+)="\$\{\1:-(.*)\}"\s*$')
            if ($m.Success) { $konf[$m.Groups[1].Value] = $m.Groups[2].Value }
        }
    } else {
        $konfQuelle = 'team.config.ps1'
        foreach ($zeile in [System.IO.File]::ReadAllLines($configPs1)) {
            $m = [regex]::Match($zeile, '^\$(TEAM_[A-Z_]+)\s*=\s*Team-Wert\s+''\1''\s+''(.*)''\s*$')
            if ($m.Success) { $konf[$m.Groups[1].Value] = $m.Groups[2].Value }
        }
    }
    function Konf($name, $vorgabe) {
        if ($konf.ContainsKey($name) -and $konf[$name]) { return $konf[$name] }
        return $vorgabe
    }
    $Projekt       = Konf 'TEAM_PROJEKT' (Split-Path -Leaf $Ziel)
    $Produktivcode = Konf 'TEAM_PRODUKTIVCODE' 'src/'
    $TestOrdner    = Konf 'TEAM_TEST_ORDNER' 'tests/'
    $PlanOrdner    = Konf 'TEAM_PLAN_ORDNER' 'plans/'
    $SmokeTest     = Konf 'TEAM_SMOKE_TEST' ''
    $Domaenen      = Konf 'TEAM_DOMAENEN' 'produkt'
    Gruen "  [ok] Projektwerte aus $konfQuelle gelesen (Projekt: $Projekt)"

    # BL-51: -Update ist der einzige Zeitpunkt, zu dem jemand von aussen auf die
    # Installation schaut. Gemeldet wird NUR, was in der Config steht — keine
    # Heuristik ueber den Ordnerinhalt. Eine Warnung, die bei jedem Aufruf
    # erscheint, erzieht zum Wegsehen (BL-14).
    $planBestand = Konf 'TEAM_PLAN_ORDNER_BESTAND' ''
    $testBestand = Konf 'TEAM_TEST_ORDNER_BESTAND' ''
    if ($planBestand -or $testBestand) {
        Kopf "Bestand in der Schreibzone (BL-51)"
        if ($planBestand) { Write-Host "  - ${PlanOrdner}: $planBestand" }
        if ($testBestand) { Write-Host "  - ${TestOrdner}: $testBestand" }
        Gelb "  Diese Dateien lagen beim Einzug des Teams schon da und stehen"
        Gelb "  auf der Guard-Whitelist — die Read-Only-Rollen duerfen sie"
        Gelb "  aendern und loeschen. Die Rollen-Prompts nennen sie als fremdes"
        Gelb "  Eigentum; erzwingen kann der Guard es nicht."
    }

    # BL-52: Ein Projekt von vor 2.6.0 kennt TEAM_WEITERER_CODE nicht, und
    # -Update fasst die Konfiguration bewusst nicht an. Der Hinweis kommt nur,
    # wenn in der Projektwurzel ueberhaupt fremder Code liegt — sonst waere er
    # in jedem gruenen Projekt Rauschen (BL-14).
    #
    # BL-155: Diese Haelfte fehlte auf der pwsh-Bahn GANZ — nicht ungeprueft,
    # sondern ungebaut. Ein einbahnig-pwsh installiertes Bestandsprojekt erfuhr
    # damit nie, dass sein Einstiegspunkt in der Wurzel ausserhalb des
    # Pruefumfangs liegt, und genau so wird unter Windows installiert.
    if (-not (Konf 'TEAM_WEITERER_CODE' '')) {
        # BL-154: Gefragt wird das KIT, nicht eine abgeschriebene Namensliste.
        # Was in bash\entry\ oder pwsh\entry\ liegt, ist ein Entrypoint des
        # Kits und damit kein Projektcode. Eine eigene Liste an dieser Stelle
        # waere die Abschrift, die auf der bash-Bahn gerade abgeschafft wurde —
        # nur umgezogen, und ab dem naechsten neuen Entrypoint wieder falsch.
        $wurzelCode = @()
        foreach ($f in (Get-ChildItem -LiteralPath $Ziel -File)) {
            # Punktdateien fallen raus — .ralph-state, .budget-ledger,
            # .gitignore, .gitattributes sind der Zustand des Teams und nicht
            # der Code des Projekts. In der bash-Fassung erledigt das die
            # Shell nebenbei (`"$ZIEL"/*` fasst keine Punktdatei an); hier
            # muss es DASTEHEN, denn eine Punktdatei traegt unter Windows kein
            # Hidden-Attribut und Get-ChildItem liefert sie ganz normal mit.
            # Ohne diese Zeile meldete das Update den eigenen Zustand des
            # Teams als ungepruefen Projektcode — eine Warnung in jedem
            # gruenen Projekt, also genau der Fehler aus BL-154/BL-14.
            if ($f.Name.StartsWith('.')) { continue }
            if ((Test-Path (Join-Path $KIT "bash\entry\$($f.Name)")) -or
                (Test-Path (Join-Path $KIT "pwsh\entry\$($f.Name)"))) { continue }
            # Doku und Konfigdateien greift kein Red Team an. Alles andere MIT
            # Endung ist Code, der heute ausserhalb des Pruefumfangs liegt.
            if ($f.Name -like 'LICENSE*' -or $f.Name -eq 'Makefile') { continue }
            if ($f.Name -match '(?i)\.(md|toml|cfg|ini|txt|json|ya?ml|lock|iml)$') { continue }
            if ($f.Name -notmatch '\.') { continue }
            $wurzelCode += $f.Name
        }
        if ($wurzelCode) {
            Kopf "Pruefumfang endet an ${Produktivcode} (BL-52)"
            Write-Host "  Ungeprueft in der Wurzel: $($wurzelCode -join ' ')"
            Gelb "  Das Red Team prueft ausschliesslich ${Produktivcode} — Einstiegs-"
            Gelb "  punkte und Build-Skripte daneben sieht es nie, und ein sauberer"
            Gelb "  Sweep liest sich trotzdem wie ein sauberes Projekt."
            # Die Abhilfe nennt die Datei, die dieses Projekt WIRKLICH hat, und
            # die Schreibweise, die dort gilt. Die bash-Fassung sagt fest
            # team.config.sh — in einer einbahnig-pwsh-Ablage waere das ein
            # Verweis auf eine Datei, die es nicht gibt.
            Gelb "  Abhilfe ($konfQuelle, -Update fasst sie nicht an):"
            if ($konfQuelle -eq 'team.config.ps1') {
                Gelb "    `$TEAM_WEITERER_CODE = Team-Wert 'TEAM_WEITERER_CODE' '<pfade>'"
            } else {
                Gelb "    TEAM_WEITERER_CODE=`"`${TEAM_WEITERER_CODE:-<pfade>}`""
            }
        }
    }

    # Der Commit-Entscheid steht NUR im Architekten-Briefing, nicht in der
    # Config. Aus der bestehenden Datei retten, statt ihn stillschweigend auf
    # den Default zurueckzusetzen.
    $architektAlt = Join-Path $Ziel 'team\prompts\rolle-architekt.md'
    $commitEntscheid = ""
    if (Test-Path $architektAlt) {
        $t = [regex]::Match([System.IO.File]::ReadAllText($architektAlt),
                            '(?m)^\*\*Committen:\*\* (.+)$')
        if ($t.Success) { $commitEntscheid = $t.Groups[1].Value.TrimEnd() }
    }
    # BL-270/BL-139: Ein ungefuellter Platzhalter ist kein Entscheid (siehe
    # install.sh) — sonst rettet jedes Update ihn weiter.
    if ($commitEntscheid -like '*{{*') { $commitEntscheid = '' }
    if ($commitEntscheid) {
        Gruen "  [ok] Commit-Entscheid aus dem bisherigen Briefing uebernommen"
    } else {
        $commitEntscheid = 'Ich committe NICHT selbst — ich liefere die fertigen Commit-Befehle zum Kopieren, der Stakeholder führt sie aus.'
        Gelb "  [!] Commit-Entscheid nicht lesbar — Default (nicht selbst committen) gesetzt."
    }

    Setze-Werte $Projekt $Produktivcode $TestOrdner $PlanOrdner $SmokeTest `
                'TODO: in CLAUDE.md nachtragen' 'TODO: in CLAUDE.md nachtragen' 'keine' `
                $Domaenen $commitEntscheid '' $testBestand $planBestand (Python-Fuer-Config) (ClaudeBin-Fuer-Config)

    # BL-270: Pruefsummenliste, Sicherung und Meldung — siehe install.sh. Ohne
    # Python gibt es keine Liste; das wird gesagt, nicht verschwiegen.
    $standTool = Join-Path $KIT 'geteilt\tools\kit_stand.py'
    $standStempel = Get-Date -Format 'yyyyMMdd-HHmmss'
    $standPy = Finde-Python
    $standLiegt = $false
    $lokalGeaendert = @()
    # Kit-BL-526 (Welle S55): welche Kit-Dateien beider Bahnen unveraendert daliegen, VOR jedem Schreiben (siehe
    # install.sh: danach gaelte auch eine geaenderte Datei als unveraendert).
    $unveraendertVorher = @()
    if ($standPy) {
        $kandidaten = @(@(Get-KitBahnDateien 'bash') + @(Get-KitBahnDateien 'pwsh') | ForEach-Object { "$($_.Ordner)$($_.Name)" })
        $unveraendertVorher = @(& $standPy $standTool unveraendert --ziel $Ziel @kandidaten 2>$null | Where-Object { $_ })
    }
    if ($standPy) {
        $aus = @(& $standPy $standTool pruefen --ziel $Ziel --kit $KIT --test-ordner $TestOrdner 2>$null)
        if ($LASTEXITCODE -eq 0) {
            $standLiegt = $true
            $lokalGeaendert = @($aus | Where-Object { $_ })
            if ($lokalGeaendert.Count) {
                & $standPy $standTool sichern --ziel $Ziel --stempel $standStempel @lokalGeaendert | Out-Null
            }
        } else {
            & $standPy $standTool sichern --ziel $Ziel --kit $KIT --test-ordner $TestOrdner --stempel $standStempel --alle 2>$null | Out-Null
            if ($LASTEXITCODE -ne 0) { Rot "FEHLER: Die Sicherung unter backups\ ist nicht gelungen; es ist nichts ersetzt."; exit 1 }
        }
    } else {
        Gelb "  [!] Kein Python — ohne Pruefsummenliste meldet das Update keine Aenderungen im Projekt (Kit-BL-270)."
    }

    Kopiere-Infrastruktur -Immer -OhneConfig
    if (Werkbank-Gewollt) {
        Kopiere-Werkbank -Immer
        Werkbank-Toml
        Werkbank-Js
        Werkbank-Php
        Werkbank-Pwsh
        Werkbank-Berater
        Werkbank-Hooks
        Werkbank-Gitignore
        Werkbank-Flutter
        # Das Update fasst die Konfiguration nicht an — die Zeilen nennt es nur.
        $pyHier = Python-Fuer-Config
        foreach ($n in @('team.config.sh', 'team.config.ps1')) {
            $d = Join-Path $Ziel $n
            if (-not (Test-Path -LiteralPath $d)) { continue }
            $art = if ($n -eq 'team.config.sh') { 'sh' } else { 'ps1' }
            $fehlend = @(Werkbank-Zeilen -Art $art -Python $pyHier -NurFehlende $d)
            if ($fehlend.Count -eq 0) { continue }
            Gelb "  [!] ${n}: Diese Befehle zeigen noch nicht auf die Werkbank (das Update"
            Gelb "      fasst die Konfiguration nicht an). Eintragen:"
            foreach ($z in $fehlend) { Gelb "        $z" }
        }
    }

    # BL-119, die Gegenprobe zum Abwahl-Schalter: Ein Update OHNE Schalter
    # macht das Projekt wieder vollstaendig. Der Haken sitzt an einer Stelle,
    # die man leicht uebersieht — die Entrypoints kommen zurueck, die
    # KONFIGURATION nicht: -OhneConfig oben schliesst team.config.* aus, weil
    # sie Projektdaten traegt. Richtig, solange sie DA ist. Fehlt sie, ist
    # "nicht anfassen" kein Schutz mehr, sondern eine halbe Bahn — ralph.sh
    # laege da und faende keine Werte.
    foreach ($paar in @(
            @{ Quelle = 'bash\entry\team.config.sh';  Name = 'team.config.sh'  },
            @{ Quelle = 'pwsh\entry\team.config.ps1'; Name = 'team.config.ps1' })) {
        $quelle = Join-Path $KIT $paar.Quelle
        if (-not (Test-Path $quelle))                { continue }
        if (Test-BahnAbgewaehlt $paar.Name)          { continue }
        if (Test-Path (Join-Path $Ziel $paar.Name))  { continue }
        Kopiere $quelle $paar.Name -Immer
        Fuelle-Datei (Join-Path $Ziel $paar.Name)
        Gelb "  [!] $($paar.Name) fehlte und ist neu erzeugt worden — aus den Werten"
        Write-Host "      der vorhandenen Konfiguration, nicht aus den Auslieferungswerten."
        Write-Host "      Bitte gegenlesen: $(Join-Path $Ziel $paar.Name)"
    }

    $fremdeTests = @()
    $zielTests = Join-Path $Ziel 'team\tests'
    if (Test-Path $zielTests) {
        foreach ($f in (Get-ChildItem $zielTests -Filter 'test_*.py' -File)) {
            if (-not (Test-Path (Join-Path $KIT "geteilt\tests\$($f.Name)"))) { $fremdeTests += $f.Name }
        }
    }
    foreach ($f in (Get-ChildItem (Join-Path $Ziel 'team\prompts') -Filter '*.md' -File)) {
        Fuelle-Datei $f.FullName
    }

    # BL-175: TEAM.md ist Kit-Doku, keine Projektdatei — und fiel bis
    # hierher durch JEDES Update. Geschrieben wurde sie nur bei der
    # Erstinstallation; in der Liste "Unangetastet geblieben (Projektdaten)"
    # weiter unten steht sie auch nicht. Sie fiel zwischen beide Listen, und
    # das faellt nicht auf: Eine veraltete Anleitung sieht aus wie eine
    # Anleitung.
    #
    # Der Schaden ist zweigeteilt, und der zweite Teil ist der schwerere:
    #
    #   1. Die Bedienungsanleitung eines aktualisierten Projekts bleibt auf dem
    #      Stand des Einzugstags. Exit-Codes, Befehle, Fehlersuche — alles, was
    #      das Kit seither gelernt hat, kommt dort nie an.
    #   2. In einer EINBAHNIGEN Ablage nennt die alte Fassung die ABGEWAEHLTE
    #      Bahn. Im Feld standen in einer -NurPwsh-Installation 15 tote
    #      .sh-Pfade in TEAM.md; der Text schickte jeden Leser an Dateien, die
    #      es dort nicht gibt. Das ist genau der Befund, den BL-139 fuer die
    #      Vorlagen abgestellt hat — TEAM.md blieb uebrig, weil die Reparatur
    #      am Rendern ansetzte und diese Datei nie neu gerendert wurde.
    #
    # CLAUDE.md bleibt bewusst aussen vor. Die traegt Projektarbeit — gefuellte
    # TODO-Stellen, projekteigene Regeln — und gehoert zu den Projektdaten.
    # TEAM.md traegt keine: Sie wird gerendert und sonst nicht angefasst.
    Kopiere (Join-Path $KIT 'bootstrap\TEAM.md') 'TEAM.md' -Immer
    Fuelle-Datei (Join-Path $Ziel 'TEAM.md')
    $weggefallen = @()
    if ($standPy) {
        $weggefallen = @(& $standPy $standTool weggefallen --ziel $Ziel --kit $KIT --test-ordner $TestOrdner 2>$null | Where-Object { $_ })
        & $standPy $standTool schreiben --ziel $Ziel --kit $KIT --test-ordner $TestOrdner
        if ($LASTEXITCODE -ne 0) { Gelb "  [!] team/.kit-stand nicht geschrieben (Kit-BL-270) — das naechste Update sichert dann alles." }
    }

    Gruen "  [ok] $($script:Geschrieben) Infrastruktur-Dateien aktualisiert"
    if ($weggefallen.Count) {  # Kit-BL-700 (Welle S99): nur nennen, nie loeschen (Lehre BL-12)
        Gelb "  [!] Aus einer früheren Fassung des Kits, heute nicht mehr dabei; du kannst sie löschen:"
        foreach ($f in $weggefallen) { Write-Host "      $f" }
    }

    if ($lokalGeaendert.Count) {
        Kopf "Im Projekt geaendert und ersetzt — gesichert unter backups/update-$standStempel/ (Kit-BL-270)"
        foreach ($f in $lokalGeaendert) { Write-Host "  ! $f" }
        Gelb "  Diese Dateien standen anders da, als das letzte Update sie geschrieben"
        Gelb "  hat — eine Anpassung im Projekt. Ersetzt durch die Kit-Fassung; die"
        Gelb "  alte liegt in der Sicherung. Gehoert die Anpassung ins Kit: melden"
        Gelb "  (kit-melden). Muss sie bleiben: aus der Sicherung zurueckholen."
        # Kit-BL-378 (Skizze H, Welle S6): die Tests des Projekts, die den
        # Modulnamen einer ersetzten .py-Datei nennen — gefahren wird nichts.
        try {
            $betroffen = @(& $standPy $standTool tests-zu --ziel $Ziel `
                             --test-ordner $TestOrdner @lokalGeaendert 2>$null | Where-Object { $_ })
            if ($betroffen.Count) {
                Gelb "  Tests des Projekts, die eine ersetzte Datei nennen (Kit-BL-378) —"
                Gelb "  vor dem naechsten Lauf fahren, sie pruefen womoeglich die alte Fassung:"
                foreach ($b in $betroffen) { Write-Host "    $b" }
            }
        } catch { }
    } elseif ($standPy -and -not $standLiegt) {
        Gelb "  [!] Erstes Update mit Pruefsummenliste: alle Kit-Dateien gesichert unter"
        Gelb "      backups/update-$standStempel/ (Kit-BL-270). Ab dem naechsten Update"
        Gelb "      nennt es jede Datei einzeln, die im Projekt geaendert wurde."
    }
    # Mit Liste ist eine Abweichung von der Kit-Fassung nur noch eine aeltere
    # Version — die Aenderungen im Projekt nennt der Block darueber.
    if ($script:Abweichend.Count -and -not $standLiegt) {
        Kopf "Ersetzt, obwohl abweichend — bitte gegenlesen"
        foreach ($f in $script:Abweichend) { Write-Host "  ! $f" }
        Gelb "  Diese Dateien wichen von der Kit-Fassung ab. Meist ist das nur"
        Gelb "  eine aeltere Version — es kann aber ein LOKALER Fix sein, den"
        Gelb "  niemand ans Kit zurueckgemeldet hat. Im Feld ging so ein Fix"
        Gelb "  ueber 12,00 USD verloren (BL-12)."
        Gelb "  Pruefen mit:  git -C $Ziel diff -- $($script:Abweichend -join ' ')"
    }
    if ($fremdeTests.Count) {
        Kopf "Unbekannte Tests in team\tests (unangetastet gelassen)"
        foreach ($f in $fremdeTests) { Write-Host "  - $f" }
        Write-Host "  Kennt das Kit nicht — entweder vom Projekt ergaenzt (dann ans Kit"
        Write-Host "  melden) oder Rest einer Altversion (dann loeschen)."
    }

    # Seit Kit-BL-311 ERGAENZT das Update .gitignore, Konfiguration und
    # CLAUDE.md um das, was die Kit-Fassung seit dem letzten Update neu hat;
    # ersetzt wird keine davon. Die Abschnitte unten nennen jede Ergaenzung.
    Kopf "Nicht ersetzt (Projektdaten)"
    foreach ($d in @('team.config.sh', 'team.config.ps1', 'CLAUDE.md', 'AGENTS.md', 'CHANGELOG.md',
                     '.budget-ledger', '.ralph-state', '.gitignore', $PlanOrdner)) {
        if (Test-Path (Join-Path $Ziel $d)) { Write-Host "  - $d" }
    }
    Write-Host "  Neues aus der Kit-Fassung tragen die Abschnitte unten nach —"
    Write-Host "  ergaenzt, nie ueberschrieben (Kit-BL-311)."

    Kopf ".gitignore gegen die Vorlage (BL-109)"
    # Kit-BL-311: zuerst eintragen, was seit dem letzten Update NEU ist — was
    # danach noch fehlt, stand damals schon da und ist bewusst entfernt.
    Basis-Werkzeug @('gitignore', '--ziel', $Ziel, '--kit', $KIT) | Out-Null
    Gitignore-Abgleich melden

    # BL-136: dieselbe Bauart, dieselbe Begruendung. Ein Projekt ohne diese
    # Regel checkt seine .sh unter Windows mit CRLF aus, und jeder Aufruf
    # endet mit "bad interpreter" — weit weg von der Ursache.
    Kopf ".gitattributes gegen die Vorlage (BL-136)"
    Gitattributes-Abgleich melden

    # BL-133: dieselbe Bauart wie die Zeile darueber — was -Update nicht
    # anfasst, muss es trotzdem ANSEHEN. Ein Interpretername, der auf dieser
    # Maschine nicht startet, macht den Kostenpfad tot und die Anzeige leer,
    # ohne je einen Fehler zu melden.
    Kopf "Interpreter der Team-Werkzeuge (BL-131/BL-133)"
    Python-Abgleich | Out-Null

    # BL-200: Dieselbe Bauart, eine Ebene hoeher — nicht EIN Wert, sondern
    # die ganze SCHLUESSELMENGE. Ohne diesen Schritt erreicht ein Wert, den
    # die Vorlage neu einfuehrt, eine bestehende Installation nie, und der
    # zugehoerige Fix wird im Feld ab dem Update zum Regress.
    Kopf 'Werte der Vorlage in der Konfiguration (BL-200)'
    # Kit-BL-311: dieselbe Regel fuer die Schluessel — neu seit dem letzten
    # Update wird mit dem Vorgabewert der Vorlage eingetragen.
    Basis-Werkzeug @('konfig', '--ziel', $Ziel, '--kit', $KIT) | Out-Null
    Konfig-Abgleich | Out-Null

    # BL-133: Die Abwahl einer Bahn wirkt bisher nur bei der ERSTinstallation.
    # Test-BahnAbgewaehlt laesst den Installer die Dateien der anderen Bahn
    # ueberspringen — was schon daliegt, bleibt liegen. Fuer ein bestehendes
    # zweibahniges Projekt heisst -NurPwsh beim Update also "ab jetzt nicht
    # mehr aktualisieren", nicht "weg damit". Der Unterschied ist folgenreich:
    # Die Testsuite entscheidet an der ANWESENHEIT der Dateien, welche Bahn
    # sie faehrt (conftest: bahnen_in_der_ablage) — sie faehrt also weiter
    # eine Bahn, die der Anwender gerade abgewaehlt hat, mit einer Bibliothek,
    # die von diesem Update an veraltet.
    #
    # Ein pauschales Loeschen gibt es trotzdem nicht (Lehre BL-12: Es hat im Feld
    # einen projekteigenen Test mitgenommen). Seit Welle S55 (Kit-BL-526) stellt
    # die Abwahl per Update die Bahn aber wirklich um: Entfernt wird nur, was
    # unveraendert aus dem Kit daliegt (Pruefsumme in team/.kit-stand), dazu die
    # Konfiguration der Bahn, wenn Git sie sauber fuehrt. Alles andere bleibt
    # und wird genannt, mit dem Befehl daneben.
    if ($script:NurBahn) {
        # Gezaehlt wird nur, was das KIT ausliefert (BL-147, dieselbe
        # Ueberlegung wie bei der Erkennung): Ein projekteigenes deploy.ps1
        # gehoert nicht der abgewaehlten Bahn, und ein "git rm" darauf waere
        # ein Rat, der fremde Arbeit loescht.
        $reste = @()
        $andereBahn = if ($script:NurBahn -eq 'pwsh') { 'bash' } else { 'pwsh' }
        foreach ($d in (Get-KitBahnDateien $andereBahn)) {
            if (Test-Path (Join-Path $Ziel "$($d.Ordner)$($d.Name)") -PathType Leaf) {
                $reste += "$($d.Ordner)$($d.Name)"
            }
        }
        if ($reste.Count) {
            # Kit-BL-526 (Welle S55): wie install.sh, die Abwahl per Update stellt die Bahn wirklich um.
            $weg = @(); $bleibt = @()
            $unveraendert = $unveraendertVorher  # vor dem Neuschreiben von team/.kit-stand erhoben
            foreach ($r in $reste) {
                # Die Vorlage der Konfiguration liegt unter */entry/; die Konfiguration behandelt der Zweig darunter.
                if ($r -in @('team.config.sh', 'team.config.ps1')) { continue }
                if ($unveraendert -contains $r) {
                    Remove-Item -LiteralPath (Join-Path $Ziel $r) -Force
                    $weg += $r
                } else { $bleibt += $r }
            }
            $konfigWeg = if ($script:NurBahn -eq 'pwsh') { 'team.config.sh' } else { 'team.config.ps1' }
            if (Test-Path (Join-Path $Ziel $konfigWeg) -PathType Leaf) {
                & git -C $Ziel ls-files --error-unmatch -- $konfigWeg *> $null
                $gefuehrt = ($LASTEXITCODE -eq 0)
                $sauber = $false
                if ($gefuehrt) {
                    & git -C $Ziel diff --quiet HEAD -- $konfigWeg *> $null
                    $sauber = ($LASTEXITCODE -eq 0)
                }
                if ($gefuehrt -and $sauber) {
                    Remove-Item -LiteralPath (Join-Path $Ziel $konfigWeg) -Force
                    $weg += $konfigWeg
                } else { $bleibt += $konfigWeg }
            }
            Kopf "Bahn abgewaehlt: nur noch die $($script:NurBahn)-Bahn (Kit-BL-526)"
            if ($weg.Count) {
                Gruen "  [ok] Entfernt, unveraendert aus dem Kit oder sauber in Git (der Commit unten nimmt es mit):"
                foreach ($r in $weg) { Write-Host "    - $r" }
            }
            if ($bleibt.Count) {
                Gelb "  [!] Geblieben, weil geaendert oder nicht sauber in Git (Lehre BL-12):"
                foreach ($r in $bleibt) { Write-Host "    - $r" }
                Gelb "  Solange sie liegen, faehrt .\team-test.ps1 die andere Bahn weiter. Entfernen, wenn du sicher bist:"
                Gelb "    git -C '$Ziel' rm $($bleibt -join ' ')"
            }
            Write-Host "  Zurueck: pwsh -File '$KIT\pwsh\install.ps1' '$Ziel' -Update -BeideBahnen"
        }
    }

    Melde-VeraltetenRegeltext

    # BL-178: Diesen Block hatte NUR install.sh — auf einer reinen pwsh-Ablage,
    # unter Windows der Normalfall, bekam ihn also niemand je zu sehen.
    #
    # Doku-Dateien tragen Projektanpassungen (gefuellte TODOs, eigene
    # Abschnitte) und werden deshalb NICHT ueberschrieben. Der Mensch muss aber
    # erfahren, dass sich die Kit-Fassung geaendert hat — sonst laufen die
    # REGELN im Projekt der Mechanik hinterher, und das war die Haelfte des
    # BL-4-Fehlers. Es ist dieselbe Gattung wie BL-145 ("gruen bedeutet auf den
    # beiden Bahnen verschieden viel"), nur bei den REGELN statt bei den Tests.
    # `Feld B` ist pwsh-only, ist mehrfach aktualisiert worden und hat diese
    # Meldung nie bekommen — ein Teil der Antwort darauf, warum die kaputte
    # CLAUDE.md dort so lange unbemerkt blieb (BL-177).
    #
    # PORTIERUNG, KEIN NEUENTWURF: Die bash-Fassung ist erprobt und traegt ihre
    # Feldlehren im Quelltext. Verglichen wird die MIT DENSELBEN WERTEN
    # gerenderte Kit-Vorlage gegen die installierte Datei — sonst meldet der
    # Abgleich immer eine Abweichung (gefuellte gegen ungefuellte Platzhalter)
    # und wird zur Warnung, die man wegklickt (BL-14).
    Kopf "Bitte von Hand abgleichen"
    $abgleich = 0
    # Gerendert wird in den TEMP-Bereich, NICHT ins Projekt: Eine uncommittete
    # Datei ausserhalb der Whitelist sieht fuer den Read-Only-Guard aus wie ein
    # Regelbruch.
    $abgleichDir = Join-Path ([System.IO.Path]::GetTempPath()) `
                             ("team-kit-abgleich-" + [guid]::NewGuid().ToString('N').Substring(0, 8))
    New-Item -ItemType Directory -Force -Path $abgleichDir | Out-Null
    $vorschlaege = 0
    foreach ($paar in @(
        @{ Quelle = 'bootstrap/TEAM.md';           Name = 'TEAM.md' },
        @{ Quelle = 'bootstrap/CLAUDE.md.vorlage'; Name = 'CLAUDE.md' })) {
        $installiert = Join-Path $Ziel $paar.Name
        if (-not (Test-Path $installiert -PathType Leaf)) { continue }
        $gerendert = Join-Path $abgleichDir $paar.Name
        Copy-Item (Join-Path $KIT $paar.Quelle) $gerendert -Force
        Fuelle-Datei $gerendert
        # Kit-BL-311: Die CLAUDE.md geht zuerst durch den Dreiwege-Abgleich
        # (Projekt, Kit-Fassung beim letzten Update, Kit-Fassung jetzt). 0:
        # erledigt — eingearbeitet oder nichts Neues. 10: ein Vorschlag liegt
        # in der Ablage; der Vergleich darunter steht trotzdem da, als zweiter
        # Weg zum selben Ziel. Sonst (keine Basis, keine Kit-Geschichte): der
        # Weg darunter allein, wie bisher.
        if ($paar.Name -eq 'CLAUDE.md') {
            $basisRc = Basis-Werkzeug @('claude', '--ziel', $Ziel, '--kit', $KIT,
                '--neu', $gerendert,
                '--sicherung', (Join-Path $Ziel "backups\update-$standStempel"),
                '--ablage', $abgleichDir, '--bahn', 'ps1')
            if ($basisRc -eq 0) { Remove-Item -LiteralPath $gerendert -Force; continue }
            if ($basisRc -eq 10) { $vorschlaege++ }
        }
        # Die Begruendung zu Zeilenenden und Mengenvergleich steht bei
        # Abgleich-Unterschiede — dort, wo sie auch unter Test steht.
        $unterschied = Abgleich-Unterschiede $gerendert $installiert
        if ($unterschied.Count) {
            Write-Host "  ! $($paar.Name) weicht von der Kit-Fassung ab ($($unterschied.Count) Zeilen)"
            # Der genannte Befehl muss AUF DIESER BAHN ausfuehrbar sein. Ein
            # `diff`-Aufruf, den Windows nicht kennt, ist die Bauart BL-44
            # (angekuendigt, aber nicht am wirksamen Ort ausfuehrbar) — und
            # genau der Fehler, den die bash-Fassung schon einmal gemacht hat.
            # Es ist WOERTLICH derselbe Aufruf, den Abgleich-Unterschiede eine
            # Zeile hoeher gefahren hat: Wer hier ein anderes Bild saehe als
            # der Installer, suchte den Fehler an der falschen Stelle.
            Write-Host "      Compare-Object (Get-Content -LiteralPath '$gerendert') (Get-Content -LiteralPath '$installiert')"
            $abgleich++
        } else {
            Remove-Item -LiteralPath $gerendert -Force
        }
    }
    if ($abgleich -eq 0 -and $vorschlaege -eq 0) {
        Remove-Item -LiteralPath $abgleichDir -Force -Recurse -ErrorAction SilentlyContinue
        Gruen "  [ok] nichts offen"
    } else {
        if ($abgleich) {
            # Ohne diesen Absatz ist der Block eine Warnung, die man wegklickt
            # (BL-14): Bei CLAUDE.md ist eine Abweichung der NORMALFALL, und
            # wer das nicht weiss, haelt den Befund fuer Rauschen.
            Gelb "  Bei CLAUDE.md ist eine Abweichung normal (Projektanpassungen,"
            Gelb "  gefuellte TODOs). Entscheidend ist, ob dir REGELN aus der neuen"
            Gelb "  Kit-Fassung fehlen — die Mechanik ist aktualisiert, die Regeln"
            Gelb "  im Projekt sind es nicht (das war die Haelfte von BL-4)."
            Write-Host "  Die gerenderte Kit-Fassung liegt unter $abgleichDir\ bereit;"
            Write-Host "  sie traegt bereits deine Werte. Behalte deine Projekt-Spezifika"
            Write-Host "  und eigene Regeln, uebernimm den Rest."
        }
        # BL-196: Die Lebensdauer der Ablage BENENNEN und den Loeschbefehl
        # kopierfertig danebenstellen — in der Schreibweise DIESER Bahn.
        # Vorher stand hier nur "temporaer — nach dem Abgleich loeschen": ein
        # Verzeichnis, dessen Lebensdauer niemand benennt, wird entweder nie
        # geloescht (gemessen: elf Stueck in %TEMP% nach einem Arbeitstag)
        # oder im falschen Moment, naemlich bevor der Vergleich gefahren ist.
        Write-Host "  Es ist eine KOPIE zum Nachlesen im Temp-Bereich, kein Teil deines"
        Write-Host "  Projekts. Wenn du fertig verglichen hast, weg damit:"
        Write-Host "      Remove-Item -Recurse -Force -LiteralPath $abgleichDir"
    }
    # Kit-BL-311: die Kit-Seite fuer das naechste Update — NACH den
    # Abgleichen, die die alte noch brauchten. Die CLAUDE.md-Basis setzt der
    # Abgleich selbst, und nur, wenn das Projekt die Kit-Fassung aufgenommen hat.
    Basis-Werkzeug @('schreiben', '--ziel', $Ziel, '--kit', $KIT) | Out-Null

    Kopf "Selbsttest"
    $fehler = 0
    foreach ($f in (Get-ChildItem $Ziel -Filter '*.ps1' -File)) {
        $syntax = $null
        [System.Management.Automation.Language.Parser]::ParseFile($f.FullName, [ref]$null, [ref]$syntax) | Out-Null
        if ($syntax) { Rot "  [x] Syntaxfehler: $($f.Name)"; $fehler = 1 }
    }
    if ($fehler -eq 0) { Gruen "  [ok] Alle PowerShell-Skripte syntaktisch korrekt" }
    # BL-308: wie in der Erstinstallation unten — einbahnig gibt es keine .sh.
    if (@(Get-ChildItem $Ziel -Filter '*.sh' -File).Count -eq 0) {
        Gruen "  [ok] keine .sh zu pruefen (Bash-Bahn abgewaehlt)"
    } else {
        Gelb "  [!] Die .sh-Entrypoints wurden NICHT geprueft — hier liegt keine bash."
        Gelb "      Sie sind mitinstalliert und gelten unveraendert aus dem Kit."
    }

    $pt = if ($OhneSelbsttest) { $null } else { Finde-Pytest }
    if ($OhneSelbsttest) {
        Gelb "  [!] Regressionstests AUF VERLANGEN uebersprungen (-OhneSelbsttest)."
        Gelb "      Das ist KEIN gruenes Ergebnis, sondern eine fehlende Probe."
    }
    if ($pt) {
        # OHNE die TEAM_*-Variablen, die dieser Prozess geerbt haben koennte:
        # Sonst gilt z. B. TEAM_DOMAENEN des Projekts auch fuer die Fixtures.
        # Die Annahme dahinter, .\team-test.cmd laufe beim Anwender ohne
        # TEAM_*, galt nur ausserhalb eines Rollenlaufs: Im Rollenlauf erbt es
        # die Exporte der Config, und die Suite war dort rot (Kit-BL-328).
        # Seither loescht der Harnisch selbst jedes TEAM_* ausser TEAM_PYTHON
        # (team/tests/conftest.py); das Entfernen hier bleibt als zweite
        # Sicherung.
        $gemerkt = @{}
        foreach ($v in (Get-ChildItem Env: | Where-Object { $_.Name -like 'TEAM_*' })) {
            $gemerkt[$v.Name] = $v.Value
            Remove-Item "Env:$($v.Name)"
        }
        try {
            Push-Location $Ziel
            # BL-309: je Lauf eine eigene Datei, wie seit BL-306 bei der
            # Erstinstallation — der feste Name war hier stehengeblieben.
            $log = Join-Path ([System.IO.Path]::GetTempPath()) "team-update-pytest-$PID-$(Get-Date -Format 'yyyyMMddHHmmss').log"
            $rc = Pytest-Mitschnitt -Pt $pt -Log $log
            if ($rc -eq 0) {
                $zeile = (Select-String -Path $log -Pattern '\d+ passed' | Select-Object -First 1)
                Gruen "  [ok] Regressionstests gruen ($($zeile.Matches[0].Value))"
                Remove-Item -LiteralPath $log -ErrorAction SilentlyContinue  # Kit-BL-731: gebraucht nur, wenn etwas rot ist
            } else {
                Rot "  [x] Regressionstests NICHT gruen — Log: $log"
                Get-Content -Tail 3 $log | ForEach-Object { Write-Host "      $_" }
                # BL-261: Wem gehoert der rote Fall? Die Suite prueft in einer
                # INSTALLATION auch den Code des Projekts; ein roter Fall dort
                # liest sich ohne diesen Hinweis wie ein gescheitertes Update.
                Gelb "    Die Dateien SIND installiert. Dieser Ausgang bewertet den"
                Gelb "    SUITENSTAND, nicht das Update (BL-261)."
                Gelb "    In einer Installation prüft die Suite auch DEINEN Code"
                Gelb "    (z. B. scripts\). Der Testname steht immer unter"
                Gelb "    team\tests\ — welche Datei gemeint ist, sagt die Meldung"
                Gelb "    im Log. Liegt sie außerhalb von team\, ist es ein Befund"
                Gelb "    an deinem Projekt, und das Update ist davon unberührt."
                $fehler = 1
            }
            if (-not (Werkbank-Selbsttest -Pt $pt)) { $fehler = 1 }
        } finally {
            Pop-Location
            foreach ($k in $gemerkt.Keys) { Set-Item "Env:$k" $gemerkt[$k] }
        }
    }

    Kopf "Update fertig"
    Sage-Bahnen  # Kit-BL-525
    if (Werkbank-Gewollt) { Werkbank-Datenbank }  # Kit-BL-602
    Rot  "  JETZT COMMITTEN — vor dem naechsten Lauf, nicht danach. Genau die Pfade des Updates:"
    Commit-Vorschlag 'chore: T.E.A.M. aktualisiert'
    Write-Host ""
    if (Werkbank-Gewollt) {
        Write-Host "  Erst committen, dann weiterarbeiten: Mit offenen Dateien hält der nächste Lauf an."
    } else {
        Write-Host "  Warum das keine Formalie ist: Die neuen Dateien liegen uncommittet in"
        Write-Host "  team\. Der naechste Read-Only-Lauf sieht sie ausserhalb seiner Whitelist,"
        Write-Host "  wertet sie als Guard-Verletzung und raeumt sie weg — das Update waere"
        Write-Host "  still wieder verschwunden (BL-10)."
    }
    exit $fehler
}

# ========================================================= A.1 Vorbedingungen
Kopf "A.1 — Vorbedingungen"
& git -C $Ziel rev-parse --is-inside-work-tree 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) {
    Rot "FEHLER: $Ziel ist kein Git-Repository."
    Write-Host "  Die Rollen committen, rollen zurueck und pruefen Commit-Bereiche —"
    Write-Host "  ohne Git funktioniert davon nichts. Zuerst: git -C `"$Ziel`" init"
    exit 2
}
# Kit-BL-701 (Welle S99): Ein Rollback einer Rolle traefe sonst das ganze Repository darueber.
if (& git -C $Ziel rev-parse --show-prefix 2>$null) {
    Rot "FEHLER: $Ziel ist nur ein Ordner in einem anderen Repository: $(& git -C $Ziel rev-parse --show-toplevel)"
    Write-Host "  Das T.E.A.M. braucht ein eigenes. Zuerst: git -C `"$Ziel`" init"
    exit 2
}
Gruen "  [ok] Git-Repository"

# Das local kit braucht weder die Claude-CLI noch eine Anmeldung (Kit-BL-701).
$claude = Get-Command claude -ErrorAction SilentlyContinue
if ($Lokal) {
} elseif ($claude) {
    Gruen "  [ok] Claude-CLI: $(@(& claude --version 2>&1)[0])"
} else {
    Gelb "  [!] Claude-CLI nicht gefunden — die Dateien werden trotzdem installiert,"
    Gelb "      aber kein Loop kann laufen, bis 'claude' im PATH ist."
}

$cfgDir = Team-CfgDir
if ($Lokal) {
} elseif ((Test-Path (Join-Path $cfgDir 'api-key')) -or (Test-Path (Join-Path $cfgDir 'auth-mode'))) {
    Gruen "  [ok] Auth-Konfiguration unter $cfgDir"
} else {
    Gelb "  [!] Keine Auth-Konfiguration gefunden. Vor dem ersten Lauf:"
    Gelb "      pwsh -File `"$KIT\pwsh\scripts\team-auth-setup.ps1`""
    Gelb "      (oder gleich die ganze Maschine: pwsh -File `"$KIT\pwsh\kit-einrichten.ps1`")"
}

# ==================================================== Aufnahme-Interview
function Frage {
    param([string]$Name, [string]$Text, [string]$Vorgabe)
    $ausEnv = [Environment]::GetEnvironmentVariable("TEAM_INIT_$Name")
    if ($ausEnv) { return $ausEnv }
    if (-not $Interaktiv) { return $Vorgabe }
    # Kit-BL-531 (Welle S56): Mit -Lokal fragt der Installer nur, was der Mensch entscheidet. Was im local kit immer
    # Enter bekommt, nimmt er mit der Vorgabe, ohne zu fragen (der Owner: "Das ist mir viel zu verbos.").
    if ($Lokal -and ($script:LokalStill -contains $Name)) { return $Vorgabe }
    $eingabe = if ($Vorgabe) { Read-Host "  $Text [$Vorgabe]" } else { Read-Host "  $Text" }
    if ($eingabe) { return $eingabe }
    return $Vorgabe
}

function Erklaerung {
    # Leerzeile davor, damit Frage und Erklaerung im Terminal nicht zu einer
    # Wand verschwimmen — wer die Frage nicht findet, liest sie nicht (BL-53).
    param([string[]]$Zeilen)
    if (-not $Interaktiv) { return }
    if ($Lokal) { return }  # Kit-BL-531: im local kit nur die kurzen Erklaerungen (Lokal-Erklaerung)
    Write-Host ""
    foreach ($z in $Zeilen) { Write-Host "  $z" }
}

function Lokal-Erklaerung {
    # Kit-BL-531 (Welle S56): die kurze Erklaerung einer Frage des local kit
    param([string[]]$Zeilen)
    if (-not $Interaktiv) { return }
    Write-Host ""
    foreach ($z in $Zeilen) { Write-Host "  $z" }
}

function Kandidaten-Ausserhalb {
    # Eine Liste zum Abschreiben schlaegt jede Erklaerung — die BL-52-Frage
    # wird sonst verneint, weil dem Anwender im Moment der Frage nicht
    # einfaellt, was er hat.
    param([string]$Prod, [string]$Test, [string]$Plan)
    $ignorieren = @('team', 'node_modules', '__pycache__', 'venv', '.venv', 'dist',
                    'build', 'target', 'docs', 'doku', 'data', 'assets', 'static', 'media',
                    'raw', 'Clippings', 'notizen')
    $namen = @()
    foreach ($e in (Get-ChildItem $Ziel -Force -ErrorAction SilentlyContinue)) {
        $n = $e.Name
        if ($n.StartsWith('.')) { continue }
        if ($n -in @($Prod.TrimEnd('/'), $Test.TrimEnd('/'), $Plan.TrimEnd('/'))) { continue }
        if ($n -in $ignorieren) { continue }
        if ($n -match '^(ralph|frank|harry|marv|axel|architekt|vollautomatik|halbautomatik|fixphase|install)\.(sh|ps1|cmd)$') { continue }
        if ($n -match '^team[-.].*\.(sh|ps1|cmd)$') { continue }
        if ($n -match '\.(md|txt|json|toml|yaml|yml|cfg|ini|lock)$') { continue }
        if ($n -match '^(LICENSE|Makefile)') { continue }
        if ($n -match '^test_|_test\.') { continue }
        $namen += $(if ($e.PSIsContainer) { "$n/" } else { $n })
    }
    if ($namen.Count -gt 10) { return (($namen | Select-Object -First 10) -join ' ') + ' ...' }
    return ($namen -join ' ')
}

function Wurzel-Ordner {
    # Abschreibhilfe fuer den Tippfehler-Fall (BL-121). Dieselbe Erwaegung wie
    # bei Kandidaten-Ausserhalb: Eine Liste zum Abschreiben schlaegt jede
    # Erklaerung.
    $namen = @()
    foreach ($e in (Get-ChildItem -LiteralPath $Ziel -Directory -Force -ErrorAction SilentlyContinue)) {
        $n = $e.Name
        if ($n.StartsWith('.')) { continue }
        if ($n -in @('team', 'node_modules', '__pycache__', 'venv', 'dist', 'build', 'target')) { continue }
        $namen += "$n/"
    }
    if ($namen.Count -gt 12) { return (($namen | Select-Object -First 12) -join ' ') + ' ...' }
    return ($namen -join ' ')
}

function Produktivcode-Anlegen {
    # Legt den Ordner an und sichert ihn gegen den naechsten Commit ab. Ein
    # LEERER Ordner ist fuer Git nicht vorhanden — und der Schritt direkt nach
    # der Installation heisst "Committen, VOR dem ersten Guard-Lauf". Ohne
    # Platzhalter waere der Ordner nach dem naechsten Klon wieder weg und der
    # Fehler von vorn da. Dieselbe Loesung wie bei ermittlungsakten/.
    param([string]$Pfad)
    $voll = Join-Path $Ziel $Pfad.TrimEnd('/', '\')
    New-Item -ItemType Directory -Force -Path $voll | Out-Null
    if (-not (Get-ChildItem -LiteralPath $voll -Force -ErrorAction SilentlyContinue)) {
        New-Item -ItemType File -Force -Path (Join-Path $voll '.gitkeep') | Out-Null
        return $true
    }
    return $false
}

function Produktivcode-Sichern {
    <#
      Guard-Grenze, Pruefumfang und die Briefings der drei Read-Only-Rollen
      zeigen ab hier auf den Produktivcode-Ordner. Ein Name, den es nicht gibt,
      ist deshalb kein Schoenheitsfehler: Das Red Team prueft dann einen leeren
      Suchraum, und der erste Bericht meldet "sauber" ueber nichts. Vorher wurde
      der Name nur eingesetzt, nie geprueft und nie angelegt (BL-121).

      Im BESTAND ist ein nicht vorhandener Ordner eher ein Tippfehler als ein
      neues Projekt. Deshalb wird nicht wortlos angelegt, sondern erst gezeigt,
      was da ist — und angelegt wird trotzdem, wenn der Name so gewollt war.

      Rueckgabe: der (moeglicherweise korrigierte) Ordnername.
    #>
    param([string]$Pfad)
    while ($true) {
        $voll = Join-Path $Ziel $Pfad.TrimEnd('/', '\')
        if (Test-Path -LiteralPath $voll -PathType Container) {
            Gruen "  [ok] Produktivcode-Ordner $Pfad ist vorhanden."
            return $Pfad
        }
        if (-not $Interaktiv -or $Lokal) {  # Kit-BL-531: das local kit legt ihn ohne Frage an
            if (Produktivcode-Anlegen $Pfad) {
                Gelb "  [!] $Pfad gab es nicht — angelegt, mit .gitkeep."
            } else {
                Gelb "  [!] $Pfad gab es nicht — angelegt."
            }
            if (-not $Interaktiv) { Gelb "      Nicht-interaktiv: ohne Rueckfrage, aber nicht ohne Ansage." }
            return $Pfad
        }
        Gelb "  [!] Den Ordner '$Pfad' gibt es in diesem Projekt nicht."
        $vorhandene = Wurzel-Ordner
        if ($vorhandene) {
            Write-Host "      Hier liegen: $vorhandene"
            Write-Host "      Ist der gesuchte dabei, tipp ihn ab — ein Tippfehler faellt"
            Write-Host "      sonst erst auf, wenn das Red Team `"sauber`" ueber einen leeren"
            Write-Host "      Ordner meldet."
        } else {
            Write-Host "      Das Projekt ist noch leer. Bei einem neuen Projekt ist das der Normalfall."
        }
        $neu = Read-Host "      Enter = '$Pfad' anlegen, oder anderen Namen eingeben"
        if ([string]::IsNullOrWhiteSpace($neu)) {
            if (Produktivcode-Anlegen $Pfad) {
                Gruen "  [ok] $Pfad angelegt — mit .gitkeep, sonst faellt der leere Ordner"
                Gruen "       bei dem Commit weg, den der naechste Schritt verlangt."
            } else {
                Gruen "  [ok] $Pfad angelegt."
            }
            return $Pfad
        }
        $Pfad = $neu.TrimEnd('/', '\') + '/'
    }
}

# Kit-BL-531 (Welle S56): die Fragen, die das local kit ohne Rueckfrage mit ihrer Vorgabe beantwortet
$script:LokalStill = @('PROJEKT', 'PRODUKTIVCODE', 'TEST_ORDNER', 'PLAN_ORDNER', 'WEITERER_CODE', 'SMOKE_TEST',
                       'DOMAENEN', 'COMMIT_MODUS')
$Zweck = ''; $Sprache = 'python'
# Der Name von Python im Pruefbefehl und im Befehl fuer den Berater: unter Windows python, sonst python3.
$pyKurz = if ($IsWindows) { 'python' } else { 'python3' }
if ($Lokal -and $Interaktiv) {
    Kopf "Aufnahme-Interview — vier Fragen (local kit)"
    Write-Host "  Enter nimmt den Vorschlag in [Klammern]. Fest stehen im local kit: src/, tests/,"
    Write-Host "  plans/ und der Pruefbefehl $pyKurz -m pytest -q tests. Alles laesst sich spaeter"
    Write-Host "  in team.config.ps1 und AGENTS.md aendern."
} else {
    Kopf "Aufnahme-Interview — neun Fragen"
}
if ($Interaktiv -and -not $Lokal) {
    Write-Host "  Hinter jeder Frage steht in [Klammern] eine Vorgabe. Enter nimmt sie an."
    Write-Host "  Nichts davon ist endgueltig: Alle Antworten landen in team.config.sh"
    Write-Host "  und team.config.ps1 und lassen sich dort jederzeit aendern."
}

Erklaerung @("Unter welchem Namen soll das Projekt in Berichten und in der",
             "Kostenabrechnung auftauchen?")
$Projekt = Frage 'PROJEKT' 'Projektname' (Split-Path -Leaf $Ziel)

Erklaerung @("In welchem Ordner liegt dein Programmcode?",
             "Harry, Marv und Axel — die drei pruefenden Rollen — lesen ihn und",
             "suchen dort Fehler. Aendern duerfen sie ihn nie; das macht allein",
             "Frank, der Reparateur. Ein Waechter setzt das durch: Fasst eine der",
             "drei den Ordner doch an, wird die Aenderung automatisch zurueckgenommen.")
$Produktivcode = (Frage 'PRODUKTIVCODE' 'Ordner mit dem Programmcode' 'src/').TrimEnd('/', '\') + '/'
$Produktivcode = Produktivcode-Sichern $Produktivcode

Erklaerung @("Wohin duerfen die pruefenden Rollen Testdateien schreiben?",
             "Findet Harry einen Fehler, legt er hier den Test ab, der ihn zeigt.",
             "Das ist einer von zwei Ordnern, in denen die drei schreiben UND",
             "loeschen duerfen — der Waechter greift hier nicht. Dein eigener",
             "Testbefehl bleibt davon unberuehrt.")
$TestOrdner = (Frage 'TEST_ORDNER' 'Ordner fuer Tests' 'tests/').TrimEnd('/', '\') + '/'

Erklaerung @("Wohin schreiben die Rollen ihre Plaene, Berichte und Fundlisten?",
             "Der zweite Ordner mit Schreib- und Loeschrecht. Am saubersten ist ein",
             "eigener, leerer Ordner (z. B. team-plans/): Dann kommen die Rollen",
             "mit deinen vorhandenen Dokumenten gar nicht erst in Beruehrung.")
$PlanOrdner = (Frage 'PLAN_ORDNER' 'Ordner fuer Plaene und Berichte' 'plans/').TrimEnd('/', '\') + '/'

$hinweis = @("Liegt weiterer Programmcode AUSSERHALB von ${Produktivcode}?",
             "Gemeint ist Code, der beim Benutzen wirklich laeuft: der Startpunkt in",
             "der Wurzel (main.py), Build- und Deploy-Skripte (bin/, deploy/).",
             "Was hier nicht steht, sieht sich nie jemand an — der Bericht meldet",
             "dann `"sauber`" und meint bloss `"${Produktivcode} ist sauber`".",
             "NICHT eintragen: ${TestOrdner} und ${PlanOrdner}. Die hast du gerade",
             "als Schreibordner vergeben, beides zugleich geht nicht.",
             "Neues Projekt oder alles unter ${Produktivcode}: einfach Enter.")
$kandidaten = Kandidaten-Ausserhalb $Produktivcode $TestOrdner $PlanOrdner
if ($kandidaten) {
    $hinweis += @("", "Neben ${Produktivcode} liegt hier: $kandidaten",
                  "Uebernimm davon, was echter Programmcode ist.")
}
Erklaerung $hinweis
$WeitererCode = Frage 'WEITERER_CODE' 'Weiterer Code, mit Leerzeichen getrennt (leer = keiner)' ''

Erklaerung @("Gibt es EINEN Befehl, der zeigt, ob das Projekt noch heil ist?",
             "Beispiele: 'pytest -q', 'npm test'.",
             "Die Rollen rufen ihn nach jeder Aenderung auf. Schlaegt er fehl, wird",
             "die Aenderung zurueckgenommen — er ist das Sicherheitsnetz des Teams.",
             "Kennst du keinen: leer lassen. Dann ist es die erste Aufgabe des",
             "Teams, einen zu bauen, und bis dahin sagt jede Rolle offen, dass sie",
             "ohne Netz arbeitet.")
$smokeVorgabe = ''
# Kit-BL-531: Im local kit laufen die Tests immer mit pytest, im Ordner der Tests.
if ($Lokal -and $Interaktiv) { $smokeVorgabe = "$pyKurz -m pytest -q " + $TestOrdner.TrimEnd('/', '\') }
$SmokeTest = Frage 'SMOKE_TEST' 'Pruefbefehl (leer = gibt es noch nicht)' $smokeVorgabe
$SmokeTest = Pruefbefehl-Klaeren $SmokeTest

Erklaerung @("Womit ist das Projekt gebaut? Eine Zeile, die den Rollen sagt,",
             "worauf sie sich einstellen muessen. Reine Beschreibung, nichts wird",
             "davon ausgefuehrt.")
$techVorgabe = 'TODO: in ' + $Regeln + ' nachtragen'
if ($Lokal -and $Interaktiv) {
    Lokal-Erklaerung @("1. Wofuer gibt es das Projekt? Ein Satz, wie du es jemandem erklaeren wuerdest.",
                       "   Beispiel: Ein Python-Programm mit sqlite-Datenbank und HTML/CSS/JS als Bedienoberflaeche",
                       "   im Browser.")
    $Zweck = Frage 'ZWECK' 'Zweck' ''
    Lokal-Erklaerung @("2. In welcher Sprache schreibt das Team dein Programm: python, bash, js, php, flutter oder powershell?",
                       "   js heisst: eine Seite im Browser mit HTML, CSS und JavaScript, ohne Pakete; Node.js 20 muss da sein.",
                       "   php heisst: Seiten, die PHP auf dem Server baut, mit einer Datenbank in MariaDB; PHP und MariaDB muessen da sein.",
                       "   flutter heisst: eine App in Dart fuer das Handy (Android) und den Browser; Flutter muss da sein.",
                       "   powershell heisst: ein Programm fuer das Terminal, vor allem unter Windows; PowerShell 7 muss da sein.")
    $Sprache = Sprache-Klaeren (Frage 'SPRACHE' 'Sprache' 'python')
    $techVorgabe = "Python 3 unter $Produktivcode, Tests mit pytest"
    if ($Sprache -eq 'bash') { $techVorgabe = "Bash 5 unter $Produktivcode, Tests mit pytest" }
    if ($Sprache -eq 'js') {
        $techVorgabe = "JavaScript als ES-Module unter $Produktivcode, dazu index.html und style.css, Tests mit pytest über die Brücke zu Node"
    }
    if ($Sprache -eq 'php') {  # Welle S84a (Kit-BL-582)
        $techVorgabe = "PHP 8.4 unter $Produktivcode, Seiten auf dem Server, Datenbank MariaDB über PDO, Tests mit pytest über die Brücke zu PHP"
    }
    if ($Sprache -eq 'flutter') {  # Welle S92 (Kit-BL-396)
        $techVorgabe = "Dart mit Flutter unter $Produktivcode, eine App für Android und den Browser, Tests mit pytest über die Brücke zu Flutter"
    }
    if ($Sprache -eq 'pwsh') {  # Welle S113 (Kit-BL-387)
        $techVorgabe = "PowerShell 7 unter $Produktivcode, ein Programm im Terminal, Tests mit pytest über die Brücke zu PowerShell"
    }
    Lokal-Erklaerung @("3. Womit ist es gebaut? Ein Satz: Sprache, Ort des Codes, Bausteine, Tests. Beispiele:",
                       "   Python 3 unter src/, Datenbank mit sqlite3, Tests mit pytest",
                       "   Bash 5 unter src/, ruft git und sed auf, Tests mit pytest",
                       "   JavaScript unter src/, eine Seite mit HTML und CSS im Browser, Tests mit pytest",
                       "   Dart mit Flutter unter src/, eine App für Android, Tests mit pytest",
                       "   PowerShell 7 unter src/, ruft git auf, Tests mit pytest")
} elseif ($Lokal) {
    $Zweck = Frage 'ZWECK' 'Zweck' ''
    $Sprache = Sprache-Klaeren (Frage 'SPRACHE' 'Sprache' 'python')
}
$TechStack = Frage 'TECH_STACK' 'Technik in einer Zeile' $techVorgabe
$Deploy = 'TODO: in ' + $Regeln + ' nachtragen'
if ($Lokal) {
    $deployVorgabe = $Deploy
    if ($Interaktiv) {
        $deployVorgabe = 'Keine: läuft aus dem Ordner im Terminal, nur CLI.'
        if ($Sprache -eq 'js') {  # Welle S75a: ein Modul braucht einen Server, file:// laedt es nicht
            $deployVorgabe = "Keine: die Seite läuft aus dem Ordner im Browser, gestartet mit python -m http.server -d $($Produktivcode.TrimEnd('/', '\')) 8000."
        }
        if ($Sprache -eq 'php') {  # Welle S84a (Kit-BL-582): der eingebaute Server von PHP
            $deployVorgabe = "Keine: die Seiten laufen aus dem Ordner im Browser, gestartet mit php -S localhost:8000 -t $($Produktivcode.TrimEnd('/', '\')); die Datenbank in MariaDB."
        }
        if ($Sprache -eq 'flutter') {  # Welle S92 (Kit-BL-396)
            $deployVorgabe = "Keine: die App läuft aus dem Ordner, im Browser oder auf dem virtuellen Handy, gestartet mit python team/werkbank/werkbank.py app."
        }
        Lokal-Erklaerung @("4. Wie kommt das Programm zu seinen Nutzern? Beispiele:",
                           "   Als Paket über pip; die Version steht im CHANGELOG.",
                           "   Als Release auf GitHub mit Archiv; die Version steht im CHANGELOG.",
                           "   Startest du es nur selbst im Ordner: Enter.")
    }
    $Deploy = Frage 'DEPLOY' 'Auslieferung' $deployVorgabe  # Kit-BL-531: mit -Lokal aus dem Interview
}

Erklaerung @("Auf welches Konto sollen die Kosten gebucht werden?",
             "EIN Konto ist fast immer richtig: Dann landet jeder Lauf auf",
             "'produkt' und du musst nie ueberlegen, wohin er gehoert.",
             "Mehrere Konten nur, wenn du die Ausgaben wirklich getrennt sehen",
             "willst.")
$Domaenen = Frage 'DOMAENEN' 'Kostenkonten, mit Leerzeichen getrennt' 'produkt'

Erklaerung @("Der Architekt plant im Gespraech mit dir die naechste Runde und legt",
             "den Plan in ${PlanOrdner} ab. Soll er ihn selbst ins Git eintragen (j),",
             "oder dir die fertigen Befehle zum Kopieren geben (n)?")
$CommitModus = Frage 'COMMIT_MODUS' 'Architekt committet selbst? (j/n)' 'n'

# --- BL-169: paketgebundener Stack gegen die Auslieferungswerte --------------
# Siehe die bash-Fassung fuer die volle Begruendung. Kurz: `src/` + `tests/`
# traegt, solange der Testlaeufer die Dateien am PFAD findet (pytest). Sobald
# er sie am PAKET findet (Dart/Flutter, Cargo, Go, Gradle), liegt der vom Kit
# vorgesehene Testordner ausserhalb seines Suchraums — und der Schaden ist
# STUMM: Franks Reproducer wird nie ausgefuehrt, der Smoke-Test bleibt gruen.
# GEMELDET, NICHT REPARIERT (dieselbe Entscheidung wie BL-200): Der Stack ist
# freie Prosa, und ein Installer, der daraus Ordner umschreibt, raet.
$stackKlein = "$TechStack".ToLower()
# Welle S92 (Kit-BL-396): Im local kit sind die Tests einer App in Flutter pytest unter tests/, und lib zeigt auf src/.
if ($Lokal -and $Sprache -eq 'flutter') { $stackKlein = '' }
$stackTreffer = ''; $stackProd = ''; $stackTest = ''; $stackMuster = ''
switch -Regex ($stackKlein) {
    'dart|flutter'        { $stackTreffer = 'Dart/Flutter'; $stackProd = 'lib/'; $stackTest = 'test/'; $stackMuster = '<stichwort>_test.dart'; break }
    'cargo|rust'          { $stackTreffer = 'Cargo/Rust';   $stackProd = 'src/'; $stackTest = 'tests/'; $stackMuster = '<stichwort>.rs'; break }
    '(^|\s)go(\s|$)|golang' { $stackTreffer = 'Go';           $stackProd = './';   $stackTest = '(Paketverzeichnis)'; $stackMuster = '<stichwort>_test.go'; break }
    'gradle|kotlin|maven' { $stackTreffer = 'JVM/Gradle';   $stackProd = 'src/main/'; $stackTest = 'src/test/'; $stackMuster = '<Stichwort>Test.java'; break }
}
if ($stackTreffer -and ($TestOrdner -in @('tests/', 'tests')) -and $stackTest -ne 'tests/') {
    Write-Host ''
    Gelb "  ! $stackTreffer erkannt, aber der Testordner steht auf `"$TestOrdner`"."
    Gelb '    Dieser Läufer sucht seine Tests nicht am PFAD, sondern am PAKET —'
    Gelb "    er wird `"$TestOrdner`" nie lesen. Üblich sind hier:"
    Gelb "        Programmcode: $stackProd     Tests: $stackTest"
    Gelb "        Reproducer-Dateiname: $stackMuster"
    Gelb '    Bleibt es so, wird Franks Reproducer NIE ausgeführt: Der Smoke-Test'
    Gelb '    bleibt grün, das Beutebuch zeigt einen Fund mit Reproducer, geprüft'
    Gelb '    wird nichts. Das fällt nur beim Erstlauf auf (Kit-BL-169).'
    Gelb '    Geändert wird hier nichts — trag die Werte bei Bedarf selbst nach:'
    Gelb '        TEAM_PRODUKTIVCODE / TEAM_TEST_ORDNER in team.config.*'
}

# Kollision Pruefumfang/Schreibzone: Derselbe Ordner kann nicht beides sein.
# Stand er in beiden Antworten, sagte der Rollen-Prompt in EINEM Absatz "tabu"
# und "schreib hierhin".
if ($WeitererCode) {
    $bereinigt = @(); $entfernt = @()
    foreach ($e in ($WeitererCode -split '\s+' | Where-Object { $_ })) {
        if (($e.TrimEnd('/', '\') + '/') -in @($TestOrdner, $PlanOrdner)) { $entfernt += $e }
        else { $bereinigt += $e }
    }
    if ($entfernt.Count) {
        Write-Host ""
        Gelb "  [!] Wieder aus dem Pruefumfang genommen: $($entfernt -join ' ')"
        Gelb "      Das hast du eben schon als Schreibordner der Rollen vergeben."
        Gelb "      Beides zugleich ginge nicht: Ihr Auftrag wuerde `"nicht anfassen`""
        Gelb "      und `"hier ablegen`" im selben Absatz sagen."
        $WeitererCode = $bereinigt -join ' '
    }
}

# ---------------------------------------------------------------------- BL-51
function Bestand-Eintraege {
    param([string]$Ordner)
    $d = Join-Path $Ziel $Ordner.TrimEnd('/', '\')
    if (-not (Test-Path $d)) { return "" }
    # Kit-BL-386: Was Python und Betriebssystem von selbst anlegen, gehoert niemandem.
    $speicher = '__pycache__', '.pytest_cache', '.ruff_cache', '.mypy_cache', '.gitkeep', '.DS_Store', 'Thumbs.db'
    $namen = @(Get-ChildItem $d -Force -ErrorAction SilentlyContinue | ForEach-Object { $_.Name } |
               Where-Object { $_ -notin $speicher })
    if ($namen.Count -gt 12) { return (($namen | Select-Object -First 12) -join ' ') + ' ...' }
    return ($namen -join ' ')
}

function Bestand-Pruefen {
    <#
      Test- und Plan-Ordner sind die Schreibzone der drei Read-Only-Rollen: Die
      Guard-Whitelist ist POSITIV, dort schlaegt er nicht an. In einem neuen
      Projekt ist das folgenlos. In einer gewachsenen Codebasis bekommen Harry,
      Marv und Axel stillschweigend Schreib- und Loeschrecht auf
      Bestandsdokumente.

      Gewarnt wird, nicht verboten: Ein bewusst geteilter Ordner kann legitim
      sein. Wer den Vorschlag annimmt, bekommt die Mechanik (eigener leerer
      Ordner); wer ihn ablehnt, bekommt den Bestand in die Konfiguration und
      damit in die Rollen-Prompts.
    #>
    param([string]$Ordner, [string]$Text, [string]$Rollen)
    while ($true) {
        $eintraege = Bestand-Eintraege $Ordner
        if (-not $eintraege) { return @($Ordner, "") }
        Gelb "  [!] Der $Text '$Ordner' ist nicht leer:"
        foreach ($e in ($eintraege -split ' ')) { Write-Host "        - $e" }
        Gelb "      Hier duerfen $Rollen schreiben und loeschen. Der Waechter, der sie"
        Gelb "      von deinem Code fernhaelt, greift in diesem Ordner NICHT (BL-51)."
        Gelb "      Deine Dateien verschwinden nicht einfach: Der Installer merkt sie"
        Gelb "      sich und nennt sie den Rollen ausdruecklich als fremdes Eigentum."
        Gelb "      Das ist aber eine Auflage an die KI, keine Sperre. Wirklich sicher"
        Gelb "      ist nur ein eigener, leerer Ordner — z. B. team-$Ordner"
        if (-not $Interaktiv) {
            Gelb "      Nicht-interaktiv: Ordner bleibt. Der Bestand wird vermerkt und"
            Gelb "      den Rollen als fremdes Eigentum genannt."
            return @($Ordner, $eintraege)
        }
        $neu = Read-Host "      Anderen, leeren Ordner nehmen? (Name, Enter = '$Ordner' behalten)"
        if (-not $neu) { return @($Ordner, $eintraege) }
        $Ordner = $neu.TrimEnd('/', '\') + '/'
    }
}

Kopf "Liegt in den Schreibordnern der Rollen schon etwas? (BL-51)"
$r = Bestand-Pruefen $PlanOrdner 'Plan-Ordner' 'Harry, Marv und Axel'
$PlanOrdner = $r[0]; $PlanBestand = $r[1]
$r = Bestand-Pruefen $TestOrdner 'Test-Ordner' 'Harry und Marv'
$TestOrdner = $r[0]; $TestBestand = $r[1]
if (-not $PlanBestand -and -not $TestBestand) {
    Gruen "  [ok] beide Ordner leer oder neu — nichts fremdes in der Schreibzone"
}

$CommitEntscheid = if ($CommitModus.ToLower() -in @('j', 'ja', 'y', 'yes')) {
    'Ich committe Plan-/Doku-Änderungen selbst (docs(plan): …).'
} else {
    'Ich committe NICHT selbst — ich liefere die fertigen Commit-Befehle zum Kopieren, der Stakeholder führt sie aus.'
}

Setze-Werte $Projekt $Produktivcode $TestOrdner $PlanOrdner $SmokeTest `
            $TechStack $Deploy 'keine' `
            $Domaenen $CommitEntscheid $WeitererCode $TestBestand $PlanBestand (Python-Fuer-Config) (ClaudeBin-Fuer-Config)

# ------------------------------------------------------------------ Kopieren
Kopf "A.2 — Dateien installieren"
# Welle S5a: Nur eine Konfiguration, die DIESER Lauf schreibt, bekommt die Zeile
# der Werkbank (-Lokal) — eine vorhandene gehoert dem Projekt.
$konfigNeu = @(foreach ($n in @('team.config.sh', 'team.config.ps1')) {
    if ($Force -or -not (Test-Path -LiteralPath (Join-Path $Ziel $n))) { $n }
})
Kopiere-Infrastruktur
if ($Lokal) { Kopiere-Werkbank }
$anzahlTests = @(Get-ChildItem (Join-Path $KIT 'geteilt\tests') -Filter 'test_*.py' -File).Count
Gruen "  [ok] Entrypoints (Wurzel$(if ($NurBahn) { ", nur $NurBahn" } else { ", beide Bahnen" })) + team/ (lib, tools, prompts, $anzahlTests Tests)"
if ($NurBahn) {
    $andere = if ($NurBahn -eq 'pwsh') { 'bash' } else { 'pwsh' }
    Gelb   "  [!] Nur die $NurBahn-Bahn installiert — die $andere-Bahn fehlt in"
    Write-Host "    diesem Projekt, samt ihrer Konfiguration. Das ist deine Abwahl,"
    Write-Host "    kein Versehen des Installers."
    Write-Host "    Zurueckholen (macht das Projekt wieder vollstaendig):"
    Write-Host "      pwsh -File `"$KIT\pwsh\install.ps1`" `"$Ziel`" -Update -BeideBahnen"
}

# ------------------------------------------------------------- A.0 Bootstrap
Kopf "A.0 — Bootstrap-Dateien"
# Kit-BL-311: Schreibt dieser Lauf die CLAUDE.md, ist sie danach genau die
# gerenderte Vorlage — die Basis fuer den Abgleich des naechsten Updates. Eine
# vorgefundene CLAUDE.md ist es nicht; dann schaetzt das erste Update.
$claudeFrisch = $false
if ($Lokal) {
    # Kit-BL-420: AGENTS.md statt CLAUDE.md; eine vorhandene CLAUDE.md eines
    # Bestandsprojekts bleibt, wie sie ist, und bekommt keine Basis.
    Kopiere (Join-Path $KIT 'bootstrap\AGENTS.md.vorlage') 'AGENTS.md'
} else {
    $claudeFrisch = $Force -or -not (Test-Path (Join-Path $Ziel 'CLAUDE.md'))
    Kopiere (Join-Path $KIT 'bootstrap\CLAUDE.md.vorlage') 'CLAUDE.md'
}
Kopiere (Join-Path $KIT 'bootstrap\TEAM.md')           'TEAM.md'
Kopiere (Join-Path $KIT 'bootstrap\CHANGELOG.md')      'CHANGELOG.md'
Kopiere (Join-Path $KIT 'bootstrap\beutebuch.md')      "${PlanOrdner}beutebuch.md"
Kopiere (Join-Path $KIT 'bootstrap\roadmap-skizzen.md') "${PlanOrdner}roadmap-skizzen.md"
Kopiere (Join-Path $KIT 'bootstrap\backlog.md')        "${PlanOrdner}backlog.md"
Schreibe "${PlanOrdner}ermittlungsakten/.gitkeep" ""
Schreibe '.budget-ledger' ""
Schreibe '.ralph-state' "1`n"
New-Item -ItemType Directory -Force -Path (Join-Path $Ziel $TestOrdner) | Out-Null
# BL-263: der Eingang des Stakeholders. Nur der Ordner — sein Inhalt gehoert
# dem Menschen, und ein vorhandener bleibt, wie er ist (-Force legt nur an).
# Nicht versioniert: Das gitignore-Fragment unten nimmt ihn heraus.
New-Item -ItemType Directory -Force -Path (Join-Path $Ziel 'raw') | Out-Null
Gruen "  [ok] $Regeln, CHANGELOG, Beutebuch, Roadmap, Backlog, Ledger, State"
Gruen "  [ok] raw/ — Rohmaterial des Stakeholders, das T.E.A.M. liest dort nur (nicht versioniert)"

# Platzhalter fuellen — auch in den Briefings: sie sind selbst Prompts und
# nennen sonst die Pfade des Ursprungsprojekts (falsche Guard-Grenze!).
foreach ($d in @($Regeln, 'TEAM.md', 'team.config.sh', 'team.config.ps1', 'CHANGELOG.md',
                 "${PlanOrdner}roadmap-skizzen.md", "${PlanOrdner}backlog.md",
                 "${PlanOrdner}beutebuch.md")) {
    Fuelle-Datei (Join-Path $Ziel $d)
}
foreach ($f in (Get-ChildItem (Join-Path $Ziel 'team\prompts') -Filter '*.md' -File)) {
    Fuelle-Datei $f.FullName
}
# Welle S5a: Mit -Lokal zeigt TEAM_PROGRAMM_BAU auf die Werkbank des Kits. bash
# als EINFACHE Zuweisung: In der Vorgabeform endete "${NAME:-…}" an der ersten
# "}" (Kit-BL-377). Seit Welle S56 (Kit-BL-529) stehen auch die Wege aller sechs
# Rollen auf lokal: Wer -Lokal installiert, will lokal, und mit der Vorgabe
# 'entfernt' liefe eine vergessene Rolle ueber die Agenten-CLI, also in der
# Cloud. Der Owner: "Warum muss ich das noch selbst einstellen wenn ich das
# teamkit lokal installiere?" Ein Update fasst die Wege nicht an.
$tomlNeu = -not (Test-Path -LiteralPath (Join-Path $Ziel 'werkbank.toml'))
$wegeLokal = $false
if ($Lokal) {
    $pyKonfig = Python-Fuer-Config
    $ohneBom = New-Object System.Text.UTF8Encoding($false)
    foreach ($n in $konfigNeu) {
        $datei = Join-Path $Ziel $n
        if (-not (Test-Path -LiteralPath $datei)) { continue }
        if ($n -eq 'team.config.sh') {
            $kopf = "`n# --- Die Werkbank des local kit (install --lokal, Skizze H Welle S5) -----------`n" +
                    "# Gesetzt von install --lokal: Bau, Pruefrollen, Architekt. Der Weg bleibt`n" +
                    "# TEAM_WEG_<ROLLE> (oben) oder ein Zuruf (./ralph.sh --lokal); als EINFACHE`n" +
                    "# Zuweisung, wegen der Klammern (Kit-BL-377).`n"
            $zeilen = $kopf + ((Werkbank-Zeilen -Art 'sh' -Python $pyKonfig) -join "`n") + "`n"
        } else {
            $kopf = "`n# --- Die Werkbank des local kit (install --lokal, Skizze H Welle S5) -----------`n" +
                    "# Gesetzt von install --lokal: Bau, Pruefrollen, Architekt. Der Weg bleibt`n" +
                    "# TEAM_WEG_<ROLLE> (oben) oder ein Zuruf (.\ralph.cmd --lokal).`n"
            $zeilen = $kopf + ((Werkbank-Zeilen -Art 'ps1' -Python $pyKonfig) -join "`n") + "`n"
        }
        [System.IO.File]::AppendAllText($datei, $zeilen, $ohneBom)
        Werkbank-Wege-Lokal $datei  # Kit-BL-529
        $wegeLokal = $true
    }
    if ($wegeLokal) {
        Gruen "  [ok] Alle sechs Rollen laufen lokal: Ralph, Harry, Marv, Frank, Axel und der Architekt (Kit-BL-529)"
    }
    Werkbank-Toml
    if ($tomlNeu -and $Sprache -and $Sprache -ne 'python') {  # Kit-BL-531
        if (Ersetze-Einmal (Join-Path $Ziel 'werkbank.toml') 'stack = "python"' "stack = `"$Sprache`"") {
            Gruen "  [ok] werkbank.toml: stack = `"$Sprache`""
        }
    }
    Werkbank-Js
    Werkbank-Php
    Werkbank-Pwsh
    if ($Zweck) {  # Kit-BL-531: der Zweck aus dem Interview, nur wo die Vorlage ihr TODO noch hat
        $zweckTodo = 'TODO: in AGENTS.md nachtragen — ein Satz, wofür es das Projekt gibt'
        $zweckZeile = $Zweck.Replace('|', '/').Trim()
        if (Ersetze-Einmal (Join-Path $Ziel $Regeln) $zweckTodo $zweckZeile) {
            Gruen "  [ok] ${Regeln}: Zweck eingetragen"
        }
    }
    Werkbank-Berater
    Werkbank-Hooks
}

# ----------------------------------------------------------------- .gitignore
Gitignore-Abgleich ergaenzen
Gitattributes-Abgleich ergaenzen
if ($Lokal) {
    Werkbank-Gitignore
    Werkbank-Flutter
}

# BL-270: Die Pruefsummenliste — was das Kit hier geschrieben hat, nach dem
# Rendern. Das erste -Update erkennt daran eine Aenderung im Projekt.
$standPyErst = Finde-Python
if ($standPyErst) {
    # Ein zweiter Lauf ohne -Force ueberspringt, was daliegt; die Liste nimmt dann nur dazu, was neu ist (Kit-BL-700).
    $standArgumente = @('schreiben', '--ziel', $Ziel, '--kit', $KIT, '--test-ordner', $TestOrdner)
    if (-not $Force) { $standArgumente += '--ergaenzen' }
    & $standPyErst (Join-Path $KIT 'geteilt\tools\kit_stand.py') @standArgumente
    if ($LASTEXITCODE -ne 0) { Gelb "  [!] team/.kit-stand nicht geschrieben (Kit-BL-270) — das erste Update sichert dann alles." }
}
# Kit-BL-311: die Kit-Seite von .gitignore, Konfiguration und CLAUDE.md, wie
# sie heute ist — das erste Update traegt nach, was danach dazukommt.
$basisArgumente = @('schreiben', '--ziel', $Ziel, '--kit', $KIT)
if ($claudeFrisch) { $basisArgumente += @('--claude', (Join-Path $Ziel 'CLAUDE.md')) }
# Ein zweiter Lauf: Sie steht schon da, und die von heute ist nicht die von damals (Kit-BL-700).
if ($Force -or $claudeFrisch -or -not (Test-Path -LiteralPath (Join-Path $Ziel 'team\.kit-basis'))) {
    Basis-Werkzeug $basisArgumente | Out-Null
}

# ----------------------------------------------------------------- Selbsttest
Kopf "Selbsttest"
$fehler = 0
foreach ($f in (Get-ChildItem $Ziel -Filter '*.ps1' -File)) {
    $syntax = $null
    [System.Management.Automation.Language.Parser]::ParseFile($f.FullName, [ref]$null, [ref]$syntax) | Out-Null
    if ($syntax) {
        Rot "  [x] Syntaxfehler: $($f.Name)"
        $syntax | ForEach-Object { Write-Host "      Zeile $($_.Extent.StartLineNumber): $($_.Message)" }
        $fehler = 1
    }
}
if ($fehler -eq 0) { Gruen "  [ok] Alle PowerShell-Skripte syntaktisch korrekt" }
# BL-308: Das Gegenstueck zu BL-128 in install.sh. In einer mit -NurPwsh
# installierten Ablage gibt es keine .sh — der Satz "Sie sind
# mitinstalliert" war dort schlicht falsch.
if (@(Get-ChildItem $Ziel -Filter '*.sh' -File).Count -eq 0) {
    Gruen "  [ok] keine .sh zu pruefen (Bash-Bahn abgewaehlt)"
} else {
    Gelb "  [!] Die .sh-Entrypoints wurden NICHT geprueft — hier liegt keine bash."
    Gelb "      Sie sind mitinstalliert und gelten unveraendert aus dem Kit."
}

$py = Finde-Python
if (-not $py) {
    Gelb "  [!] Python-Werkzeuge NICHT geprueft — kein Interpreter auf dieser Maschine."
    Gelb "      Das ist kein Befund ueber die Dateien, sondern das Fehlen einer Probe."
} else {
    & $py -m py_compile (Get-ChildItem (Join-Path $Ziel 'team\tools') -Filter '*.py' -File | ForEach-Object { $_.FullName }) 2>$null
    if ($LASTEXITCODE -eq 0) { Gruen "  [ok] Python-Werkzeuge kompilieren" }
    else { Rot "  [x] Python-Werkzeuge fehlerhaft"; $fehler = 1 }
}

$pt = if ($OhneSelbsttest) { $null } else { Finde-Pytest }
if ($OhneSelbsttest) {
    Gelb "  [!] Regressionstests AUF VERLANGEN uebersprungen (-OhneSelbsttest)."
    Gelb "      Das ist KEIN gruenes Ergebnis, sondern eine fehlende Probe."
} elseif ($pt) {
    Push-Location $Ziel
    try {
        # BL-306: je Lauf eine eigene Datei (siehe install.sh) — zwei
        # gleichzeitige Installationen teilten sich sonst denselben Namen.
        $log = Join-Path ([System.IO.Path]::GetTempPath()) "team-init-pytest-$PID-$(Get-Date -Format 'yyyyMMddHHmmss').log"
        $rc = Pytest-Mitschnitt -Pt $pt -Log $log
        if ($rc -eq 0) {
            $zeile = (Select-String -Path $log -Pattern '\d+ passed' | Select-Object -First 1)
            Gruen "  [ok] Regressionstests gruen ($($zeile.Matches[0].Value))"
            Remove-Item -LiteralPath $log -ErrorAction SilentlyContinue  # Kit-BL-731: gebraucht nur, wenn etwas rot ist
        } else {
            Gelb "  [!] Regressionstests nicht vollstaendig gruen — Log: $log"
            Get-Content -Tail 3 $log | ForEach-Object { Gelb "      $_" }
        }
        if (-not (Werkbank-Selbsttest -Pt $pt)) { $fehler = 1 }
    } finally { Pop-Location }
} else {
    Gelb "  - pytest nicht gefunden — Regressionstests uebersprungen"
    Gelb "    Gesucht als Modul (<python> -m pytest) UND als Befehl im PATH."
}

# ------------------------------------------------------------------ Abschluss
Kopf "Fertig — $($script:Geschrieben) Dateien geschrieben, $($script:Uebersprungen) uebersprungen"
Sage-Bahnen  # Kit-BL-525
if ($Lokal) {
    # Kit-BL-531 und Kit-BL-421 (Welle S56): Im local kit endet der Installer kurz. Er committet selbst, wenn ein
    # Mensch ihn fuhr; die Schritte fuer Claude Code (Architekt mit Opus, Budget in USD, Closeout) gelten hier nicht.
    # Committet wird nur bei einem sauberen Vorschlag: mit eigenen Pfaden (Kit-BL-318), mit Vorher-Stand und ohne
    # Dateien, die schon vorher geaendert waren. Die Merkmale sind ASCII, damit keine Codepage sie verdirbt.
    $nachricht = 'chore: T.E.A.M. eingerichtet'
    $pfade = Join-Path $Ziel '.git\team-commit-pfade'
    $vorschlag = @()
    $vorschlagRc = 1
    if ($commitPy) {
        $vorschlag = @(& $commitPy $commitTool commit-vorschlag --ziel $Ziel --nachricht $nachricht 2>$null)
        $vorschlagRc = $LASTEXITCODE
    }
    $text = $vorschlag -join "`n"
    $sauber = ($vorschlagRc -eq 0 -and $text.Contains('Kit-BL-318)') -and -not $text.Contains('ACHTUNG') -and
               -not $text.Contains('Nicht im Commit') -and -not $text.Contains('schon VORHER'))
    $committet = $false
    $liste = (Test-Path -LiteralPath $pfade) -and (Get-Item -LiteralPath $pfade).Length -gt 0
    if ($Interaktiv -and $sauber -and $liste) {
        & git -C $Ziel add --pathspec-file-nul "--pathspec-from-file=$pfade" 2>$null | Out-Null
        if ($LASTEXITCODE -eq 0) {
            & git -C $Ziel commit -q -m $nachricht --pathspec-file-nul "--pathspec-from-file=$pfade" 2>$null | Out-Null
            $committet = ($LASTEXITCODE -eq 0)
        }
    }
    if ($committet) {
        Gruen "  [ok] Committet: $(& git -C $Ziel log -1 '--format=%h %s')"
    } else {
        Gelb "  [!] Committen, genau das, was die Einrichtung angelegt hat (Kit-BL-318):"
        if ($vorschlag.Count) { foreach ($z in $vorschlag) { Write-Host "  $z" } }
        else { Commit-Vorschlag $nachricht '  ' }
    }
    Werkbank-Datenbank  # Kit-BL-602
    if (-not $Zweck) {
        Gelb "  [!] Der Zweck fehlt: in $Regeln bei `"Zweck`" einen Satz eintragen und committen:"
        Write-Host "    codium `"$Ziel\$Regeln`""
    }
    Write-Host ""
    Write-Host "  Weiter mit dem Berater (Anleitung: $KIT\doku\howto-lokal-mit-cline.md, Abschnitt 5):"
    Write-Host "    cd `"$Ziel`"; $pyKurz team/werkbank/werkbank.py consultant"
    if ($Sprache -eq 'flutter') {  # Kit-BL-396
        Write-Host ""
        Write-Host "  Ein virtuelles Handy richtest du nebenher ein (dieselbe Anleitung, Flutter und Android):"
        Write-Host "    cd `"$Ziel`"; $pyKurz team/werkbank/werkbank.py android"
    }
} else {
Write-Host @"

>>> Alles Weitere steht in $Ziel\TEAM.md <<<
    Bedienung, Befehle, Exit-Codes und Fehlersuche — fuer dich, nicht fuer die KI.
    Diese Terminal-Ausgabe scrollt weg; TEAM.md bleibt im Git.

Naechste Schritte im Zielprojekt:

  1. Werte pruefen:      notepad "$Ziel\team.config.ps1"
  2. Regeln pruefen:     notepad "$Ziel\$Regeln"   (TODO-Stellen fuellen)
  3. Committen — genau das, was die Einrichtung angelegt hat (Kit-BL-318):
"@
Commit-Vorschlag 'chore: T.E.A.M. eingerichtet' '  '
Write-Host @"
     ^ WICHTIG: vor dem ersten Lauf committen. Der Waechter haelt uncommittete
       Dateien fuer einen Uebergriff der Rollen und raeumt sie weg.
  4. Team-Tests:         cd "$Ziel"; .\team-test.cmd
  5. Erste Kaskade planen — Sitzung im Projektordner, starke Stufe (Default Opus):
       "Du bist unser Architekt, lies team/prompts/rolle-architekt.md."
  6. Lauf starten:       cd "$Ziel"; `$env:TEAM_BUDGET_USD='50'; .\vollautomatik.cmd
     ^ Deckel fuer DIESEN Lauf (50 USD ist auch der Default, BL-304). Er liegt
       ueber dem Soft-Cap einer Rolle (20 USD), sonst stoppt er den Lauf vor
       dem Rollen-Cap. Lieber nachziehen als zu tief ansetzen: ein zu
       tiefer Deckel wirft bezahlte Arbeit per Rollback weg und vervielfacht
       die Kosten, statt zu sparen (Feld-Lehre HM-32).
  7. NACH dem Lauf — Closeout, sonst sind die Kosten blind:
       .\team-status.cmd --rollen-abschluss <N> <domaene>
       .\team-status.cmd --architekt-abschluss <USD> <domaene> "Kaskade N geplant"
"@
if (-not $SmokeTest) {
    Write-Host ""
    Gelb "Hinweis: Kein Smoke-Test konfiguriert. Die Rollen laufen, aber ohne"
    Gelb "Verifikationsschritt — sie melden das in jedem Prompt."
    Gelb ""
    Gelb "In ${PlanOrdner}roadmap-skizzen.md liegt dafuer bereits 'Skizze 1:"
    Gelb "Verifikationsfaehigkeit herstellen'. Der Architekt haertet sie als erste"
    Gelb "Kaskade aus. Danach den Befehl bei TEAM_SMOKE_TEST eintragen."
}
}  # Kit-BL-531: Ende des Schlusses ohne -Lokal
exit $fehler
