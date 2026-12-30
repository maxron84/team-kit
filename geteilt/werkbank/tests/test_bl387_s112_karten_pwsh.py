"""Skizze H, Welle S112 (Kit-BL-387): die Karten für PowerShell, und dass stimmt, was darin steht.

DER ANLASS
    Der Owner am 2026-12-28: PowerShell kommt als Nächstes. In der Probe (Welle S109) schrieb das lokale Modell jede
    Aufgabe richtig auf und scheiterte dann an einer einzelnen Zeile: dem Satz, der den Start vom Laden unterscheidet,
    einem Schalter, den es nicht gibt, „ und “ in einem Text, einer Liste mit einem Eintrag. Die Karten (wissen/pwsh)
    nennen diese Stellen. Beim Schreiben stimmten sechs Sätze nicht, die jeder für wahr hält, etwa dass eine leere Liste
    hinter einem Rohr eine leere Datei schreibt: Die alte bleibt stehen. Darum läuft hier jedes Beispiel, und was eine
    Karte über PowerShell sagt, sagt PowerShell selbst.

WAS HIER GEPRUEFT WIRD
    (1) Der Index nennt jede Datei der Beispiele, und jede steht in genau einer Karte.
    (2) Die Beispiele ergeben zusammen ein Programm. Es besteht, was plan von einer Vorlage verlangt, und die
        Mindestqualität.
    (3) Jeder Test aus dem Beispiel der Karte tests ist grün, und was er nicht berührt, läuft auch; ebenso der Test, den
        das Howto zeigt.
    (4) Was die Karten über PowerShell sagen, stimmt; der Satz steht wörtlich in der Karte.
    (5) Was unter „Nicht so“ steht, findet der Prüfer, wo eine Regel dazu gehört.
    (6) Welche Karten eine Stufe bekommt, sagt der Ordner ihrer Datei; der Testschreiber bekommt nur die zu den Tests.
Ohne pwsh laufen nur (1) und (6).
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import abnahmetest
import planer
import pwshguete
import pwshteile
import wege
import wissen

WERKBANK = Path(__file__).resolve().parents[1]
PS = wege.SPRACHEN["pwsh"]
PWSH = pytest.mark.skipif(shutil.which("pwsh") is None, reason="pwsh fehlt")


def _beispiele():
    """Je Codezaun der Karten (Karte, der Pfad aus der Zeile davor, Code)."""
    for k in wissen.index("pwsh"):
        zeilen = wissen.lesen("pwsh", k).split("\n")
        for i, z in enumerate(zeilen):
            if re.fullmatch(r"```\w+", z):
                m = re.match(r"`((?:src|tests)/[^`]+)`", zeilen[i - 1])
                yield k.datei, m and m.group(1), "\n".join(zeilen[i + 1:zeilen.index("```", i + 1)]) + "\n"


BEISPIELE = list(_beispiele())
PROGRAMM = {pfad: code for _, pfad, code in BEISPIELE if pfad and pfad.endswith(".ps1")}
TESTS = "tests/test_fahrtenbuch.py"


def _glatt(text):
    return " ".join(text.split())


KARTEN = {k.datei[:-3]: _glatt(wissen.lesen("pwsh", k)) for k in wissen.index("pwsh")}


# --- (1) Der Index ----------------------------------------------------------------------------------------------------

def test_der_index_nennt_jede_datei_der_beispiele():
    pfade = [pfad for _, pfad, _ in BEISPIELE]
    assert None not in pfade and len(set(pfade)) == len(pfade) == 12, pfade
    index = _glatt((wissen.ORDNER / "pwsh" / wissen.INDEX).read_text(encoding="utf-8"))
    kopf = index[:index.index("| Thema |")]
    assert {f"src/{p}" for p in re.findall(r"`((?:logik|daten|oberflaeche)/\w+\.ps1|fahrtenbuch\.ps1)`", kopf)} == set(PROGRAMM)


def test_der_index_sagt_wie_ein_auftrag_die_funktionen_nennt():
    """Für die Schnittstelle liest der Berater den Index. In der ersten Kaskade hießen die Funktionen alterBerechnen und
    laden, und die Geburtstage der Freunde lagen in src/daten/ (Welle S115, Kit-BL-741)."""
    index = _glatt((wissen.ORDNER / "pwsh" / wissen.INDEX).read_text(encoding="utf-8"))
    satz = index[index.index("Für die Schnittstelle eines Auftrags:"):index.index("| Thema |")]
    namen = re.findall(r"`([\w-]+)\(([^)]*)\)", satz)
    assert len(namen) == 3 and all(re.fullmatch(r"[A-Z][a-z]+-[A-Z]\w+", n) for n, _ in namen), namen
    assert all(re.match(r"[A-Z]\w*: \[", p.strip()) for _, werte in namen for p in werte.split(",")), namen
    for teil in ("`Verb-Nomen` mit einem englischen Verb von PowerShell", "nicht `alterBerechnen` oder `laden`",
                 "„Name:“; im Fenster setzt ihn PowerShell", "unter `$HOME`, nie unter `src/`"):
        assert teil in satz, teil


# --- (2) Das Programm aus den Beispielen --------------------------------------------------------------------------------

def _regeln(dateien):
    """Je (Pfad, Text, die Texte der Nachbarn) die Befunde des Prüfers, alle in einem Aufruf von PowerShell."""
    berichte = pwshteile._pruefer(json.dumps(
        [{"art": "pruefe", "text": text, "ordner": pwshguete.ordner(pfad), "kopf": True, "andere": list(andere)}
         for pfad, text, andere in dateien], ensure_ascii=False))
    assert all(b["syntax"] == [] for b in berichte), berichte
    return [[(b["zeile"], b["regel"], b["meldung"]) for b in bericht["befunde"]] for bericht in berichte]


@PWSH
def test_die_beispiele_bestehen_was_plan_und_bau_verlangen():
    dateien = [(p, c, [n for q, n in PROGRAMM.items() if q != p]) for p, c in sorted(PROGRAMM.items())]
    assert dict(zip(sorted(PROGRAMM), _regeln(dateien))) == {p: [] for p in PROGRAMM}
    assert [p for p, c in PROGRAMM.items() if pwshteile.tut_nichts(c)] == [p for p in PROGRAMM if p.count("/") > 1]
    for pfad in ("src/fahrtenbuch.ps1", "src/oberflaeche/menue.ps1"):
        text = f"**Umsetzung:** baut es. Alles andere bleibt, wie es ist.\n\n```powershell\n{PROGRAMM[pfad]}```\n"
        assert planer.vorlage_lesen(text, True, planer._fuer(PS, {"datei": pfad, "neu": True})), pfad


# --- (3) Die Tests des Beispiels ----------------------------------------------------------------------------------------

DAZU = '''import json

import pytest
from pwshbruecke import PwshFehler, bediene, liste, objekt, rufe, starte

KIEL = {"Tag": "2026-12-01", "Meter": 900, "Zweck": "Privat"}
BERLIN = {"Tag": "2026-12-24", "Meter": 12500, "Zweck": "Arbeit"}
ERSTATTUNG, SICHERUNG = "src/logik/erstattung.ps1", "src/daten/sicherung.ps1"


def test_erstattung():
    assert rufe(ERSTATTUNG, "Get-Erstattung", 12500) == 375
    assert rufe(ERSTATTUNG, "Get-Erstattung", 50, Fahrzeug="Motorrad", HinUndZurueck=True) == 2
    assert liste(ERSTATTUNG, "Get-Abrechnung", [1000]) == [{"Meter": 1000, "Cent": 60}]
    assert liste(ERSTATTUNG, "Get-Abrechnung", []) == []


def test_auswahl_und_uebersicht():
    fahrten = [objekt(**KIEL), objekt(**BERLIN), objekt(Tag="2027-01-02", Meter=5, Zweck="arbeit")]
    assert liste("src/logik/auswahl.ps1", "Get-Monatsfahrt", fahrten, "2026-12-31") == [BERLIN, KIEL]
    assert rufe("src/logik/auswahl.ps1", "Format-Anzahl", 1, "12,5 km") == "1 Fahrt, 12,5 km"
    assert liste("src/logik/fahrten.ps1", "Get-Uebersicht", fahrten) == [
        {"Zweck": "Arbeit", "Fahrten": 2, "Meter": 12505}, {"Zweck": "Privat", "Fahrten": 1, "Meter": 900}]
    assert liste("src/logik/fahrten.ps1", "Get-Uebersicht", []) == []
    with pytest.raises(PwshFehler, match="ArgumentException: Diese Fahrt gibt es nicht: 4"):
        rufe("src/logik/fahrten.ps1", "Remove-Fahrt", fahrten, 4)


def test_tage_und_reihenfolgen():
    assert liste("src/logik/tage.ps1", "Get-FreierTag", [objekt(**BERLIN)], "2026-12-23", "2026-12-25") == [
        "2026-12-23", "2026-12-25"]
    wege = liste("src/logik/tage.ps1", "Get-Reihenfolge", ["A", "B", "C"])
    assert len(wege) == len(set(wege)) == 6 and wege[0] == "A, B, C" and wege[-1] == "C, B, A"


def test_alte_dateien_ohne_zweck_und_eine_leere(tmp_path):
    pfad = tmp_path / "Fahrten [alt].json"
    pfad.write_text('[{"Tag": "2026-12-01", "Meter": 900}]', encoding="utf-8")
    assert liste("src/daten/fahrten.ps1", "Read-Fahrten", str(pfad)) == [KIEL]
    rufe("src/daten/fahrten.ps1", "Save-Fahrten", str(pfad), [])
    assert json.loads(pfad.read_text(encoding="utf-8")) == [] and [p.name for p in tmp_path.iterdir()] == [pfad.name]
    assert liste("src/daten/fahrten.ps1", "Read-Fahrten", str(pfad)) == []


def test_ausfuhr(tmp_path):
    pfad = tmp_path / "fahrten.csv"
    assert rufe("src/daten/ausfuhr.ps1", "Export-Fahrten", str(pfad), [objekt(**KIEL)]) == 1
    assert pfad.read_bytes().startswith(b"\\xef\\xbb\\xbf")
    assert pfad.read_text(encoding="utf-8-sig") == '"Tag";"Meter";"Zweck"\\n"2026-12-01";"900";"Privat"\\n'
    for ziel, liste_, satz in ((pfad, [objekt(**KIEL)], "InvalidOperationException: Die Datei gibt es schon"),
                               (pfad, [], "InvalidOperationException: Es gibt noch keine Fahrten"),
                               (tmp_path / "nix" / "da.csv", [objekt(**KIEL)], "IOException: .*nicht schreiben")):
        with pytest.raises(PwshFehler, match=satz):
            rufe("src/daten/ausfuhr.ps1", "Export-Fahrten", str(ziel), liste_)


ATTRAPPE = """param([Parameter(ValueFromRemainingArguments)][string[]]$Worte)
Add-Content -LiteralPath "$PSScriptRoot/spur.txt" -Value ($Worte -join '|')
if ($Worte -contains 'status' -and (Test-Path -LiteralPath "$PSScriptRoot/offen.txt")) { ' M fahrten.json' }
if ($Worte -contains 'commit' -and (Test-Path -LiteralPath "$PSScriptRoot/kaputt.txt")) { 'kein Name'; exit 128 }
exit 0
"""


def test_sicherung_mit_einer_attrappe(tmp_path):
    git, spur = tmp_path / "git.ps1", tmp_path / "spur.txt"
    git.write_text(ATTRAPPE, encoding="utf-8")
    pfad = str(tmp_path / "meine daten" / "fahrten.json")
    assert rufe(SICHERUNG, "Save-Stand", pfad, "Stand", Git=str(git)) is False
    (tmp_path / "offen.txt").touch()
    spur.unlink()
    assert rufe(SICHERUNG, "Save-Stand", pfad, "Neuer Stand", Git=str(git)) is True
    ordner = str(tmp_path / "meine daten")
    assert spur.read_text(encoding="utf-8").splitlines() == [
        f"-C|{ordner}|add|--|{pfad}", f"-C|{ordner}|status|--porcelain|--|{pfad}",
        f"-C|{ordner}|commit|-m|Neuer Stand|--|{pfad}"]
    (tmp_path / "kaputt.txt").touch()
    with pytest.raises(PwshFehler, match="endete mit 128: kein Name"):
        rufe(SICHERUNG, "Save-Stand", pfad, "Neuer Stand", Git=str(git))
    with pytest.raises(PwshFehler, match="Das Programm gibt-es-nicht fehlt"):
        rufe(SICHERUNG, "Save-Stand", pfad, "Neuer Stand", Git="gibt-es-nicht")


def test_das_menue_ohne_fahrt_und_mit_falscher_wahl(tmp_path):
    lauf = bediene("src/oberflaeche/menue.ps1", "Start-Menue", str(tmp_path / "neu.json"), eingabe=["2", "9", "0"])
    assert "Noch keine Fahrten." in lauf.ausgabe and "Das steht nicht zur Wahl: 9" in lauf.ausgabe
    assert (lauf.wert, lauf.offen, list(tmp_path.iterdir())) == (None, [], [])


def test_eine_kaputte_datei_beendet_das_programm_mit_einem_satz(tmp_path):
    (tmp_path / "f.json").write_text("{kaputt", encoding="utf-8")
    lauf = starte("src/fahrtenbuch.ps1", "-Pfad", str(tmp_path / "f.json"), eingabe=["0"])
    assert lauf.code == 1 and "Das Fahrtenbuch hört auf: " in lauf.ausgabe and "nicht lesbar" in lauf.ausgabe
'''


def _aus_dem_howto():
    """Der Test aus dem Abschnitt zu PowerShell im Howto; leer, wo es nicht liegt (Installation des Projekts)."""
    howto = WERKBANK.parents[1] / "doku" / "howto-lokal-mit-cline.md"
    if not howto.is_file():
        return ""
    abschnitt = howto.read_text(encoding="utf-8").split("\n### Ein Projekt in PowerShell", 1)[1]
    return re.search(r"^```python\n(.*?)^```$", abschnitt, re.M | re.S).group(1)


@PWSH
def test_die_tests_des_beispiels_sind_gruen(tmp_path):
    howto = _aus_dem_howto() or "def test_ohne_howto():\n    pass\n"
    for pfad, code in {**{p: c for _, p, c in BEISPIELE}, "tests/test_dazu.py": DAZU, "tests/test_howto.py": howto}.items():
        (tmp_path / pfad).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / pfad).write_text(code, encoding="utf-8", newline="\n")
    for name in pwshteile.BRUECKE:
        shutil.copy(WERKBANK / "pwsh" / name, tmp_path / "tests" / name)
    lauf = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=tmp_path,
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    zahl = sum(c.count("\ndef test_") for _, p, c in BEISPIELE if p == TESTS) + 4
    zahl += DAZU.count("\ndef test_") + ("\n" + howto).count("\ndef test_")
    assert lauf.returncode == 0 and f"{zahl} passed" in lauf.stdout, lauf.stdout[-4000:] + lauf.stderr[-1000:]


# --- (4) Was die Karten über PowerShell sagen -----------------------------------------------------------------------------
# (Karte, was wörtlich darin steht, Code, was er liefert: je Wert sein Text; oder der Name der Ausnahme)

NAMEN = "$namen = @('Emil', 'Mia'); "
OBJEKT = "[pscustomobject]@{ Tag = '2026-12-24'; Zweck = 'Arbeit' }"
FAKTEN = [
    ("geruest", "Ohne die zwei Zeilen ist eine verschriebene Variable still leer, und nach einem Fehler läuft der Code "
     "weiter.", "Set-StrictMode -Off; $ErrorActionPreference = 'Continue'; \"[$falsch]\"; "
     "Get-Item gibt-es-nicht 2>$null; 'weiter'", ["[]", "weiter"]),
    ("geruest", "`param(…)` unter `Set-StrictMode`: In einem Skript steht es als Erstes, sonst ist es ein Fehler.",
     "Set-StrictMode -Version Latest\nparam([string]$Pfad = 'x')\n$Pfad", "CommandNotFoundException"),
    ("funktionen", "Sonst lehnt PowerShell `''` und `@()` ab, ehe die Funktion läuft.",
     "function F { param([Parameter(Mandatory)][string]$X) 'lief' }; F -X ''", "ParameterBindingValidationException"),
    ("funktionen", "Sonst lehnt PowerShell `''` und `@()` ab, ehe die Funktion läuft.",
     "function F { param([Parameter(Mandatory)][object[]]$X) 'lief' }; F -X @()", "ParameterBindingValidationException"),
    ("funktionen", "darf der Text leer sein, dazu `[AllowEmptyString()]`, darf die Liste leer sein, "
     "`[AllowEmptyCollection()]`", "function F { param([Parameter(Mandatory)][AllowEmptyString()][string]$X, "
     "[Parameter(Mandatory)][AllowEmptyCollection()][object[]]$L) 'lief' }; F -X '' -L @()", ["lief"]),
    ("funktionen", "`[int]` macht aus `'2,5'` 25 und aus `''` 0", "[int]'2,5'; [int]''", ["25", "0"]),
    ("funktionen", "Zurück kommt alles, was eine Zeile liefert und niemand auffängt",
     "function F { 'eins'; $l = [System.Collections.Generic.HashSet[int]]::new(); $l.Add(1); return 2 }; F",
     ["eins", "True", "2"]),
    ("funktionen", "Eine Liste mit einem Eintrag kommt beim Aufrufer als dieser Eintrag an, eine leere als nichts.",
     "function F($L) { return @($L) }; (F @('a')).GetType().Name; $null -eq (F @()); @(F @('a')).Count; @(F @()).Count",
     ["String", "True", "1", "0"]),
    ("funktionen", "Nach `$summe += 1` in ihr ist die Summe außen, wie sie war.",
     "$summe = 5; function F { $gesehen = $summe; $summe += 1; $gesehen }; F; $summe", ["5", "5"]),
    ("funktionen", "`return` im Block von `ForEach-Object` beendet nur diesen einen Durchgang.",
     "function F { 1..3 | ForEach-Object { if ($_ -eq 2) { return 'zwei' }; $_ } }; F", ["1", "zwei", "3"]),
    ("funktionen", "So ruft man Methoden; bei einer Funktion wirft PowerShell.",
     "function F { param($A, $B) 'lief' }; F(12500, 'Auto')", "RuntimeException"),
    ("funktionen", "`-and` geht als Argument an `Test-Tag`", "function Test-Tag($T) { \"$T $args\" }; Test-Tag 1 -and 2",
     ["1 -and 2"]),
    ("listen", "ein Feld, das es nicht gibt, ist ein Fehler", f"({OBJEKT}).Meter", "PropertyNotFoundException"),
    ("listen", "Das ist eine neue Liste, die alte bleibt.", "$alt = @(1); $neu = @($alt) + 2; $alt.Count; $neu.Count",
     ["1", "2"]),
    ("listen", "Ohne es ist ein einziger Treffer keine Liste und gar keiner `$null`: `$treffer.Count` wirft",
     NAMEN + "$treffer = $namen | Where-Object { $_ -like 'E*' }; $treffer.Count", "PropertyNotFoundException"),
    ("listen", "Ohne es ist ein einziger Treffer keine Liste und gar keiner `$null`: `$treffer.Count` wirft",
     NAMEN + "$treffer = $namen | Where-Object { $_ -like 'X*' }; $treffer.Count", "PropertyNotFoundException"),
    ("listen", "`$treffer[0]` ist der erste Buchstabe",
     NAMEN + "$treffer = $namen | Where-Object { $_ -like 'E*' }; $treffer[0]", ["E"]),
    ("listen", "sie kommen nach Namen geordnet", "('b', 'a', 'c', 'a' | Group-Object).Name", ["a", "b", "c"]),
    ("listen", "Ohne `-Stable` geraten Gleiche durcheinander.",
     "$l = 1..30 | ForEach-Object { [pscustomobject]@{ K = 1; N = $_ } }; "
     "(($l | Sort-Object K).N -join ',') -eq (1..30 -join ','); (($l | Sort-Object K -Stable).N -join ',') -eq "
     "(1..30 -join ',')", ["False", "True"]),
    ("listen", "bei einer leeren Liste 0; `-Maximum` und `-Minimum` liefern dann `$null`",
     "(@() | Measure-Object -Sum).Sum; $null -eq (@() | Measure-Object -Maximum).Maximum; "
     "$null -eq (@() | Measure-Object -Minimum).Minimum", ["0", "True", "True"]),
    ("listen", "einen Schlüssel, den es nicht gibt, liefert `['Rad']` als `$null`",
     "$preise = @{ Auto = 30 }; $null -eq $preise['Rad']; $preise.ContainsKey('Rad')", ["True", "False"]),
    ("listen", "`$namen -contains 'Emil'`, groß und klein sind dabei gleich", NAMEN + "$namen -contains 'EMIL'", ["True"]),
    ("listen", "Sie hat eine feste Größe, es wirft.", "$l = @(1); $l.Add(2)", "MethodInvocationException"),
    ("listen", "Bei einer leeren Liste zählt es 0, -1.", "$l = @(); foreach ($i in 0..($l.Count - 1)) { $i }", ["0", "-1"]),
    ("listen", "Mit einer Liste links liefert `-eq` die Treffer, nicht wahr oder falsch.", NAMEN + "$namen -eq 'Emil'",
     ["Emil"]),
    ("text", "``\"`„$zweck`“ ist weg\"``", "$zweck = 'Arbeit'; \"`„$zweck`“ ist weg\"; 'Tipp „ende“, um aufzuhören.'",
     ["„Arbeit“ ist weg", "Tipp „ende“, um aufzuhören."]),
    ("text", "`\"${nummer}_a\"`, `\"${name}: ja\"`", "$nummer = 3; $name = 'Emil'; \"${nummer}_a\"; \"${name}: ja\"",
     ["3_a", "Emil: ja"]),
    ("text", "`(12.5).ToString('N1', $DEUTSCH)` ist `12,5`, mit Punkt bei Tausend.",
     "$DEUTSCH = [cultureinfo]::GetCultureInfo('de-DE'); (12.5).ToString('N1', $DEUTSCH); "
     "(1234.5).ToString('N1', $DEUTSCH)", ["12,5", "1.234,5"]),
    ("text", "`\"$zahl\"` und `[string]$zahl` schreiben immer einen Punkt, und `'{0:N1}' -f $zahl` hängt davon ab, wie der "
     "Rechner eingestellt ist.", "$zahl = 12.5; foreach ($k in 'de-DE', 'en-US') { [cultureinfo]::CurrentCulture = $k; "
     "\"$zahl\"; [string]$zahl; '{0:N1}' -f $zahl }", ["12.5", "12.5", "12,5", "12.5", "12.5", "12.5"]),
    ("text", "`$minuten.ToString('00')`", "(7).ToString('00')", ["07"]),
    ("text", "`$tag.ToString('dd.MM.yyyy', [cultureinfo]::InvariantCulture)`",
     "([datetime]'2026-02-01').ToString('dd.MM.yyyy', [cultureinfo]::InvariantCulture)", ["01.02.2026"]),
    ("text", "`'a.b' -split '.'` trennt an jedem Zeichen", "('a.b' -split '.').Count; 'a.b'.Split('.').Count", ["4", "2"]),
    ("text", "`$text.Contains('Bahn')`, ohne groß und klein `$text -like '*bahn*'`",
     "'S-Bahn'.Contains('bahn'); 'S-Bahn' -like '*bahn*'", ["False", "True"]),
    ("text", "Es erscheint `Zweck: @{Tag=…}.Zweck`.", f"$fahrt = {OBJEKT}; \"Zweck: $fahrt.Zweck\"",
     ["Zweck: @{Tag=2026-12-24; Zweck=Arbeit}.Zweck"]),
    ("text", "Das liefert Objekte für den Bildschirm, keinen Text.",
     f"@({OBJEKT} | Format-Table | Where-Object {{ $_ -is [string] }}).Count", ["0"]),
    ("text", "bei einem kürzeren Text: Es wirft", "'kurz'.Substring(0, 10)", "MethodInvocationException"),
    ("eingaben", "Aus `'2,5'` wird 25, aus `''` wird 0", "[int]'2,5'; [double]'2,5'; [int]''; [double]''",
     ["25", "25", "0", "0"]),
    ("eingaben", "`'1.5'` ist falsch, nicht 15",
     "$w = 0d; [decimal]::TryParse('1.5', [System.Globalization.NumberStyles]::AllowDecimalPoint, "
     "[cultureinfo]::GetCultureInfo('de-DE'), [ref]$w); [decimal]::TryParse('1,5', "
     "[System.Globalization.NumberStyles]::AllowDecimalPoint, [cultureinfo]::GetCultureInfo('de-DE'), [ref]$w); $w",
     ["False", "True", "1.5"]),
    ("eingaben", "Ein Minus erlaubt erst `[System.Globalization.NumberStyles]'AllowDecimalPoint, AllowLeadingSign'`.",
     "$w = 0d; $k = [cultureinfo]::GetCultureInfo('de-DE'); [decimal]::TryParse('-1,5', "
     "[System.Globalization.NumberStyles]::AllowDecimalPoint, $k, [ref]$w); [decimal]::TryParse('-1,5', "
     "[System.Globalization.NumberStyles]'AllowDecimalPoint, AllowLeadingSign', $k, [ref]$w); $w",
     ["False", "True", "-1.5"]),
    ("eingaben", "liest PowerShell aus einer Datei als `[double]`, und die ist nicht genau: `0.1 + 0.2 -eq 0.3` ist falsch",
     "('{\"a\": 0.1}' | ConvertFrom-Json).a.GetType().Name; 0.1 + 0.2 -eq 0.3", ["Double", "False"]),
    ("eingaben", "Den 31.02. gibt es damit nicht.", "$t = [datetime]::MinValue; [datetime]::TryParseExact('31.02.2026', "
     "'d.M.yyyy', [cultureinfo]::InvariantCulture, 'None', [ref]$t)", ["False"]),
    ("eingaben", "`'01.02.2026'` wäre der 2. Januar", "[cultureinfo]::CurrentCulture = 'de-DE'; "
     "([datetime]'01.02.2026').ToString('yyyy-MM-dd')", ["2026-01-02"]),
    ("eingaben", "`$Text.Trim() -in 'j', 'ja'`; groß und klein sind dabei gleich", "' JA '.Trim() -in 'j', 'ja'", ["True"]),
    ("eingaben", "Das trifft auch `'abc1'`", "'abc1' -match '\\d+'; 'abc1' -match '^\\d+$'", ["True", "False"]),
    ("eingaben", "`'9'` ist dann größer als 10", "$Text = '9'; $Text -gt 10", ["True"]),
    ("menue", "Darin verlassen `break` und `continue` nur das `switch`, nicht die Schleife.",
     "foreach ($i in 1..3) { switch ($i) { 2 { break } }; $i }; foreach ($i in 1..3) { switch ($i) { 2 { continue } }; "
     "$i }", ["1", "2", "3", "1", "2", "3"]),
    ("menue", "Ein Text allein auf einer Zeile landet in der Rückgabe",
     "function F { 'Hallo'; Write-Host 'x' 6>$null; return 1 }; $r = F; $r", ["Hallo", "1"]),
    ("dateien", "Klammern in einem Namen wie `Fahrten [alt].json` wären sonst ein Muster.",
     "Set-Content -LiteralPath 'Fahrten [alt].json' -Value 'x'; Test-Path 'Fahrten [alt].json'; "
     "Test-Path -LiteralPath 'Fahrten [alt].json'", ["False", "True"]),
    ("dateien", "Ohne `-Depth` wird Tiefes zu Text wie `@{Tag=…}`",
     "ConvertTo-Json -Compress -WarningAction Ignore -InputObject @(@{ a = @{ b = [pscustomobject]@{ Tag = 1 } } })",
     ['[{"a":{"b":"@{Tag=1}"}}]']),
    ("dateien", "hinter einem Rohr wird aus einer Liste mit einem Eintrag ein einzelnes Objekt",
     "@([pscustomobject]@{ A = 1 }) | ConvertTo-Json -Compress; ConvertTo-Json -InputObject @([pscustomobject]@{ A = 1 }) "
     "-Compress", ['{"A":1}', '[{"A":1}]']),
    ("dateien", "Ein Tag steht als Text `'2026-12-24'` in der Datei und kommt so zurück. Einen Text mit Uhrzeit, "
     "`'2026-12-24T10:00:00'`, macht `ConvertFrom-Json` von selbst zu einem `[datetime]`.",
     "('\"2026-12-24\"' | ConvertFrom-Json).GetType().Name; ('\"2026-12-24T10:00:00\"' | ConvertFrom-Json).GetType().Name",
     ["String", "DateTime"]),
    ("dateien", "`$eintrag.Zweck` wirft", "$eintrag = '{\"Tag\": \"x\"}' | ConvertFrom-Json; $eintrag.Zweck",
     "PropertyNotFoundException"),
    ("dateien", "Ohne `@(…)` ist eine einzige Zeile ein Text, und `[0]` ist ihr erster Buchstabe. Eine leere Datei liefert "
     "`$null`.", "Set-Content -LiteralPath e.txt -Value 'abc'; (Get-Content -LiteralPath e.txt)[0]; "
     "@(Get-Content -LiteralPath e.txt)[0]; $null = New-Item leer.txt; $null -eq (Get-Content -LiteralPath leer.txt -Raw)",
     ["a", "abc", "True"]),
    ("dateien", "`Import-Csv` liefert jedes Feld als Text, auch Zahlen.",
     "[pscustomobject]@{ A = 5 } | Export-Csv -LiteralPath a.csv -Delimiter ';'; "
     "(Import-Csv -LiteralPath a.csv -Delimiter ';').A.GetType().Name", ["String"]),
    ("dateien", "Bei keiner wird nichts geschrieben, und die gelöschte letzte ist nach dem Neustart wieder da.",
     "$Pfad = 'f.json'; Set-Content $Pfad 'alt'; $Fahrten = @(); $Fahrten | ConvertTo-Json | Set-Content $Pfad; "
     "Get-Content $Pfad", ["alt"]),
    ("dateien", "Methoden von .NET stehen in einem anderen Ordner als PowerShell", "$null = New-Item -ItemType Directory u; "
     "Set-Location u; [System.IO.Path]::GetFullPath('a') -eq (Join-Path $PWD 'a')", ["False"]),
    ("fehler", "`throw 'Text'` hat keine Art, die jemand gezielt fangen kann", "throw 'Text'", "RuntimeException"),
    ("fehler", "`catch [System.ArgumentException] { … }` fängt nur diese Art; zwei stehen mit Komma davor.",
     "try { throw [System.IO.IOException]::new('x') } catch [System.ArgumentException] { 'a' } "
     "catch [System.FormatException], [System.IO.IOException] { $_.Exception.Message }", ["x"]),
    ("fehler", "`Get-Content` bei einer fehlenden Datei `[System.Management.Automation.ItemNotFoundException]`",
     "Get-Content -LiteralPath fehlt.txt", "ItemNotFoundException"),
    ("fehler", "bei einem fehlenden Ordner oder einer gesperrten Datei `[System.IO.IOException]`",
     "try { Set-Content -LiteralPath nix/da.txt -Value 'x' } catch [System.IO.IOException] { 'gefangen' }", ["gefangen"]),
    ("fehler", "`finally { … }` läuft immer, mit und ohne Fehler",
     "try { try { throw 'x' } finally { 'auf' } } catch { 'zu' }; try { 1 } finally { 'auf' }", ["auf", "zu", "1", "auf"]),
    ("fehler", "Es wirft zwar, aber mit einer Art, die niemand gezielt fängt.", "Write-Error 'Kein Tag'",
     "WriteErrorException"),
    ("programme", "Jedes kommt an, wie es ist, auch mit Leerzeichen",
     "Set-Content -LiteralPath w.ps1 -Value '$args | ForEach-Object { \"<$_>\" }'; $angaben = 'a b', 'c\"d', '$x', '', '*.txt'; "
     "& pwsh -NoProfile -File w.ps1 @angaben", ["<a b>", "<c\"d>", "<$x>", "<>", "<*.txt>"]),
    ("programme", "Ein Programm, das scheitert, wirft nicht, auch nicht mit `'Stop'`.",
     "& pwsh -NoProfile -Command 'exit 3'; $LASTEXITCODE", ["3"]),
    ("programme", "`$zeilen = @(& $Programm @angaben)`", "$Programm = 'pwsh'; $angaben = '-NoProfile', '-Command', "
     "\"'eins'; 'zwei'\"; $zeilen = @(& $Programm @angaben); $zeilen.Count; $zeilen[1]", ["2", "zwei"]),
    ("programme", "fehlt sie, ist sie `$null`, ohne Fehler", "$null -eq $env:GIBT_ES_NICHT_387; "
     "$env:GIBT_ES_NICHT_387 ?? 'fahrten.json'", ["True", "fahrten.json"]),
    ("programme", "PowerShell sucht ein Programm, das so heißt.", "$Pfad = 'x'; & \"git add $Pfad\"",
     "CommandNotFoundException"),
    ("stil", "`$ZWECK` und `$zweck` sind dieselbe Variable", "$ZWECK = 1; $zweck", ["1"]),
    ("stil", "Der Parameter verdeckt die Konstante.",
     "$HOECHSTENS = 5; function F { param([int]$Hoechstens) $HOECHSTENS }; F", ["0"]),
    ("fallen", "`'10' -lt '9'` ist wahr, weil links Text steht; `10 -lt '9'` rechnet", "'10' -lt '9'; 10 -lt '9'",
     ["True", "False"]),
    ("fallen", "`-eq`, `-contains`, `-match`, `switch` und die Schlüssel einer Hashtable unterscheiden groß und klein nicht; "
     "`-ceq` und `-cmatch` tun es.", "'a' -eq 'A'; @('a') -contains 'A'; 'a' -match 'A'; switch ('a') { 'A' { 'ja' } }; "
     "@{ a = 1 }['A']; 'a' -ceq 'A'; 'a' -cmatch 'A'", ["True", "True", "True", "ja", "1", "False", "False"]),
    ("fallen", "Als Bedingung ist jeder Text wahr, der nicht leer ist, auch `'0'` und `'False'`; `[bool]'false'` ist wahr.",
     "[bool]'0'; [bool]'False'; [bool]'false'; [bool]''", ["True", "True", "True", "False"]),
    ("fallen", "`7 / 2` ist 3.5. Ganz geteilt: `[Math]::Floor(7 / 2)`, der Rest `7 % 2`; bei negativen Zahlen ist auch der "
     "Rest negativ.", "7 / 2; [Math]::Floor(7 / 2); 7 % 2; -7 % 2", ["3.5", "3", "1", "-1"]),
    ("fallen", "`[int]2.5` und `[Math]::Round(2.5)` sind 2", "[int]2.5; [Math]::Round(2.5); $x = 2.5; "
     "[Math]::Round($x, 0, [MidpointRounding]::AwayFromZero)", ["2", "2", "3"]),
    ("fallen", "`switch` führt jeden Fall aus, der passt, nicht nur den ersten; nur einen gibt es mit `break` am Ende des "
     "Falls.", "switch (5) { { $_ -gt 1 } { 'a' } { $_ -gt 2 } { 'b' } }; switch (5) { { $_ -gt 1 } { 'c'; break } "
     "{ $_ -gt 2 } { 'd' } }", ["a", "b", "c"]),
    ("fallen", "`$kopie = $fahrt` ist dasselbe Objekt noch einmal; eine Kopie ist `$fahrt.PSObject.Copy()`.",
     f"$fahrt = {OBJEKT}; $kopie = $fahrt; $kopie.Zweck = 'x'; $fahrt.Zweck; $kopie = $fahrt.PSObject.Copy(); "
     "$kopie.Zweck = 'y'; $fahrt.Zweck", ["x", "x"]),
    ("fallen", "`$null | ForEach-Object { … }` läuft einmal, `@() | ForEach-Object { … }` nie, `foreach ($x in $null)` auch "
     "nicht.", "$null | ForEach-Object { 'einmal' }; @() | ForEach-Object { 'nie' }; foreach ($x in $null) { 'nie' }",
     ["einmal"]),
    ("fallen", "Während du über die Schlüssel einer Hashtable läufst, darfst du sie nicht ändern",
     "$zahl = @{ a = 1; b = 2 }; foreach ($k in $zahl.Keys) { $zahl[$k] = 0 }", "InvalidOperationException"),
    ("fallen", "`foreach ($k in @($zahl.Keys))`",
     "$zahl = @{ a = 1; b = 2 }; foreach ($k in @($zahl.Keys)) { $zahl[$k] = 0 }; $zahl['a']", ["0"]),
    ("fallen", "`'02.01.2027' -gt '24.12.2026'` ist falsch", "'02.01.2027' -gt '24.12.2026'; '2027-01-02' -gt '2026-12-24'",
     ["False", "True"]),
    ("fallen", "`($bis - $von).Days`", "$von = [datetime]'2026-12-24'; $bis = [datetime]'2026-12-31'; ($bis - $von).Days; "
     "$von.AddDays(8).ToString('yyyy-MM-dd')", ["7", "2027-01-01"]),
    ("fallen", "`Get-Random -Maximum 6` liefert 0 bis 5", "(1..400 | ForEach-Object { Get-Random -Maximum 6 } | "
     "Sort-Object -Unique) -join ' '", ["0 1 2 3 4 5"]),
    ("fallen", "`$zufall.Next(1, 7)` für 1 bis 6", "$zufall = [System.Random]::new(7); (1..400 | ForEach-Object { "
     "$zufall.Next(1, 7) } | Sort-Object -Unique) -join ' '; [System.Random]::new(7).Next(1, 1000) -eq "
     "[System.Random]::new(7).Next(1, 1000)", ["1 2 3 4 5 6", "True"]),
    ("fallen", "Eine Liste mit einem einzigen Eintrag 0 gilt als falsch", "if (@(0)) { 'wahr' } else { 'falsch' }",
     ["falsch"]),
    ("fallen", "250 Cent sind dann 2", "$cent = 250; [Math]::Round($cent / 100)", ["2"]),
    ("eingaben", "Ohne `.Date` trägt heute die Uhrzeit, und ein Tag von heute liegt schon zurück.",
     "[datetime]::Today -lt (Get-Date); (Get-Date).Date -eq [datetime]::Today", ["True", "True"]),
    ("fallen", "`return $i++`: Das liefert nichts", "function F { $i = 1; return $i++ }; @(F).Count", ["0"]),
]
LAEUFER = r"""Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$leser = [System.IO.StreamReader]::new([Console]::OpenStandardInput(), [System.Text.UTF8Encoding]::new($false))
$ort, $kultur = "$PWD", [cultureinfo]::CurrentCulture
$raus = foreach ($code in $leser.ReadToEnd() | ConvertFrom-Json) {
    try { @{ wert = @(& ([scriptblock]::Create($code)) | ForEach-Object { "$_" }) } }
    catch { @{ wert = $_.Exception.GetType().Name } }
    finally {
        Set-Location -LiteralPath $ort
        [cultureinfo]::CurrentCulture = $kultur
    }
}
ConvertTo-Json -InputObject @($raus) -Depth 4 -Compress
"""


@PWSH
def test_was_die_karten_ueber_powershell_sagen(tmp_path):
    """In einem Aufruf von PowerShell: Der Start kostet mehr als alle Sätze zusammen."""
    fehlt = [(karte, satz) for karte, satz, _, _ in FAKTEN if _glatt(satz) not in KARTEN[karte]]
    assert fehlt == [], "der Satz steht so nicht in der Karte"
    (tmp_path / "laeufer.ps1").write_text(LAEUFER, encoding="utf-8")
    code, aus, fehler = pwshteile.prozess(
        [pwshteile.pwsh(), "-NoLogo", "-NoProfile", "-NonInteractive", "-File", "laeufer.ps1"],
        json.dumps([c for _, _, c, _ in FAKTEN], ensure_ascii=False), cwd=tmp_path)
    assert code == 0, fehler[-2000:]
    anders = [(karte, satz[:70], w["wert"], soll) for (karte, satz, _, soll), w in zip(FAKTEN, json.loads(aus))
              if w["wert"] != soll]
    assert anders == [] and {k for k, *_ in FAKTEN} == set(KARTEN) - {"tests"}


# --- (5) „Nicht so“ und der Prüfer ---------------------------------------------------------------------------------------

NICHT_SO = [
    ("geruest", "`. ./logik/fahrten.ps1` ohne `$PSScriptRoot`", "", ". ./logik/fahrten.ps1", "PWSH15"),
    ("funktionen", "`Get-Erstattung(12500, 'Auto')`", "logik",
     "function Get-Erstattung { param($A, $B) return $A + $B }\n$x = Get-Erstattung(12500, 'Auto')", "PWSH04"),
    ("listen", "`foreach ($i in 0..($Fahrten.Count - 1))`", "logik",
     "function F([object[]]$Fahrten) { foreach ($i in 0..($Fahrten.Count - 1)) { $Fahrten[$i] } }", "PWSH19"),
    ("text", "`'a.b' -split '.'` trennt an jedem Zeichen", "logik", "function F { return 'a.b' -split '.' }", "PWSH22"),
    ("text", "Ein Zeichen nach einer Variable", "logik", "function F([string]$name) { return \"$name?\" }", "PWSH14"),
    ("eingaben", "`try { $zahl = [int](Read-Host 'Zahl') } catch { … }`", "oberflaeche",
     "function F { return [int](Read-Host 'Zahl') }", "PWSH12"),
    ("menue", "Mit dem Menschen redet nur `src/oberflaeche/`", "logik", "function F { Write-Host 'x' }", "PWSH11"),
    ("dateien", "`$Fahrten | ConvertTo-Json | Set-Content $Pfad`", "daten",
     "function F($Fahrten, [string]$Pfad) { $Fahrten | ConvertTo-Json | Set-Content -LiteralPath $Pfad }", "PWSH18"),
    ("dateien", "Eine kaputte Datei sieht aus wie eine leere", "daten",
     "function F([string]$Pfad) { try { return Get-Content -LiteralPath $Pfad -Raw | ConvertFrom-Json } "
     "catch { return @() } }", "PWSH17"),
    ("fehler", "`catch { }` und", "daten", "function F([string]$Pfad) { try { Remove-Item -LiteralPath $Pfad } catch { } }",
     "PWSH08"),
    ("fehler", "`exit 1` in einer Funktion", "logik", "function F { exit 1 }", "PWSH10"),
    ("programme", "`Invoke-Expression \"git add $Pfad\"`", "daten",
     "function F([string]$Pfad) { Invoke-Expression \"git add $Pfad\" }", "PWSH09"),
    ("stil", "nicht `?`, `%`, `sort`", "logik", "function F($L) { return @($L | ? { $_ }) }", "PWSH05"),
    ("fallen", "`$null` steht links", "logik", "function F($W) { return $W -eq $null }", "PWSH07"),
    ("eingaben", "Ohne `.Date` trägt heute die Uhrzeit", "logik",
     "function F([datetime]$Heute = (Get-Date)) { return $Heute }", "PWSH24"),
    ("menue", "`Read-Host 'Name:'`: Es erscheint `Name::`.", "oberflaeche", "function F { return Read-Host 'Name:' }",
     "PWSH25"),
    ("menue", "Um das ganze `switch` steht noch ein `try`", "oberflaeche",
     "function Add-Eins($Z) { if ($Z -gt 2) { throw [System.InvalidOperationException]::new('Mehr geht nicht.') }; return $Z + 1 }\n"
     "function F { $z = 0; while ($true) { switch (Read-Host 'Wahl') { '1' { $z = Add-Eins $z } '0' { return } } } }",
     "PWSH26"),
    ("fallen", "`if ($anzahl = 0)`", "logik", "function F($anzahl) { if ($anzahl = 0) { return 1 } }", "PWSH07"),
]


KOPF = "Set-StrictMode -Version Latest\n$ErrorActionPreference = 'Stop'\n\n"


@PWSH
def test_was_die_karten_verbieten_findet_der_pruefer():
    assert [(karte, satz) for karte, satz, *_ in NICHT_SO if _glatt(satz) not in KARTEN[karte]] == []
    funde = _regeln([(f"src/{ordner}/a.ps1" if ordner else "src/a.ps1", f"{KOPF}{code}\n", ())
                     for _, _, ordner, code, _ in NICHT_SO])
    assert [(n[0], n[4], f) for n, f in zip(NICHT_SO, funde) if n[4] not in {r for _, r, _ in f}] == []


@PWSH
def test_belegte_namen_nennt_karte_und_pruefer():
    belegt = re.findall(r"`\$(\w+)`", KARTEN["stil"].split("Belegt sind ")[1].split(": So heißt")[0])
    funde = _regeln([("src/logik/a.ps1", f"{KOPF}function F {{ param(${name}) return 1 }}\n", ()) for name in belegt])
    assert len(belegt) == 10 and {n: [r for _, r, _ in f] for n, f in zip(belegt, funde)} == {n: ["PWSH06"] for n in belegt}


# --- (6) Welche Karten eine Stufe bekommt --------------------------------------------------------------------------------

@pytest.mark.parametrize("datei, titel, inhalt, erste, dabei, nie", [
    ("src/einkauf.ps1", "Das Programm", "nimmt den Pfad und ruft Start-Menue", "geruest", (), ("menue", "listen", "stil")),
    ("src/logik/zettel.ps1", "Posten auf dem Zettel", "Add-Posten legt einen Eintrag auf die Liste, sortiert nach dem Namen",
     "funktionen", ("listen",), ("menue", "dateien", "geruest")),
    ("src/logik/tabelle.ps1", "Die Tabelle als Text", "Format-Tabelle liefert die Zeilen, jede Spalte gleich breit",
     "funktionen", ("text",), ("dateien",)),
    ("src/logik/eingabe.ps1", "Eingaben prüfen", "ConvertTo-Menge macht aus einem Text eine Zahl, sonst ist sie ungültig",
     "funktionen", ("eingaben",), ("menue",)),
    ("src/daten/zettel.ps1", "Den Zettel speichern", "Read-Zettel und Save-Zettel mit einer JSON-Datei; kaputt ist ein Fehler",
     "dateien", ("fehler",), ("menue", "text")),
    ("src/oberflaeche/menue.ps1", "Das Menü", "fragt nach Name und Menge und zeigt die Tabelle", "menue", ("text",),
     ("dateien", "geruest")),
])
def test_der_ordner_waehlt_die_karten(datei, titel, inhalt, erste, dabei, nie):
    stufe = f"## Stufe 1 — {titel}\nneu: {datei}\ninhalt: {inhalt}.\n"
    karten = [k.datei[:-3] for k, _ in wissen.auswahl("pwsh", "Ein Einkaufszettel im Terminal.", stufe, titel=titel,
                                                      datei=datei)]
    assert karten[0] == erste and len(karten) <= wissen.HOECHSTENS, karten
    assert set(dabei) <= set(karten) and not set(nie) & set(karten), karten


def test_die_dateien_der_beispiele_sind_fremd(tmp_path):
    a = {"text": "Ein Einkaufszettel im Terminal.", "dateien": [], "sprache": PS}
    s = {"nr": 1, "titel": "Das Menü", "datei": "src/oberflaeche/menue.ps1", "neu": True, "funktionen": [],
         "inhalt": "fragt nach dem Namen und zeigt den Zettel."}
    text = planer.anfrage_vorlage(a, tmp_path, [s], [], s)
    satz = re.search(r"Diese Dateien daraus gibt es hier nicht, binde sie nicht ein: ([^\n]*?)\. Was du daraus", text)
    assert satz and {"eingabe.ps1", "anzeige.ps1", "fahrten.ps1"} <= set(satz.group(1).split(", ")), text[-3000:]
    assert "menue.ps1" not in satz.group(1), "die Stufe legt sie selbst an"
    assert "So programmiert dieses Projekt in PowerShell" in text


def test_der_testschreiber_bekommt_nur_die_karte_zu_den_tests(tmp_path):
    (tmp_path / "werkbank.toml").write_text('[techstack]\nstack = "pwsh"\n', encoding="utf-8")
    text = abnahmetest._wissen(tmp_path, "Add-Posten legt einen Eintrag auf die Liste; die Datei ist JSON; das Menü fragt.")
    assert re.findall(r"--- wissen/pwsh/(\w+)\.md ---", text) == ["tests"]


def test_das_verb_kennt_die_sprache_unter_jedem_namen(capsys):
    for name in ("pwsh", "powershell", "ps1"):
        assert wissen.main([name, "menue"]) == 0 and "# Menü, Fragen und Ausgabe" in capsys.readouterr().out
