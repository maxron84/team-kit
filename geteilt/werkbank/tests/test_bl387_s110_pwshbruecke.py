"""Skizze H, Welle S110 (Kit-BL-387): die Brücke von pytest zu PowerShell (pwsh/pwshbruecke.py und .ps1).

DER ANLASS
    Der Owner am 2026-12-28: PowerShell kommt als Nächstes. Die Tests eines Projekts bleiben pytest, wie in JavaScript,
    PHP und Flutter: Eine Rolle schreibt nur eine Sprache für Tests, und jede Prüfung der Werkbank gilt weiter. Dafür
    ruft die Brücke Funktionen in PowerShell auf, bedient ein Menü mit vorgegebenen Antworten und startet das ganze
    Programm wie der Mensch in seinem Terminal.

WAS HIER GEPRUEFT WIRD
    (1) rufe und liste: Werte hin und zurück, Schalter, das Rohr; eine Liste mit einem Eintrag und eine leere, die
        PowerShell sonst als Einzelwert oder als nichts liefert.
    (2) Fehler des Codes gegen Fehler des Aufrufs, mit Datei und Zeile; exit, eine Funktion, die fehlt, eine Datei, die
        beim Laden redet oder sich nicht lesen lässt.
    (3) Jeder Aufruf beginnt mit leerem Gedächtnis, im Ordner und mit den Umgebungsvariablen des Tests, deutsch.
    (4) bediene: Fragen, Ausgaben und Antworten eines Menüs. starte: das Programm mit Umlauten und Zeichen wie ∧ und €.
    (5) Code, der nie endet, endet mit einem Satz; der nächste Aufruf geht wieder.
    (6) Endet der Testlauf, bleibt kein Prozess liegen; ohne pwsh nennt die Brücke den Grund.
"""
import datetime
import importlib.util
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

QUELLE = Path(__file__).resolve().parents[1] / "pwsh"
PWSH = shutil.which("pwsh")
P = "src/logik/proben.ps1"
M = "src/oberflaeche/menue.ps1"

DATEIEN = {
    P: """# Proben für die Brücke
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$GRENZE = 5

class Konto {
    [string]$Name
    [int]$Stand = 3
    Konto([string]$Name) { $this.Name = $Name }
}
enum Farbe { Rot; Gruen }

function Get-Gleiches { param($Wert) return $Wert }
function Get-Art { param($Wert) if ($null -eq $Wert) { return 'null' }; return $Wert.GetType().Name }
function Get-Jahr { param([object[]]$Liste) return $Liste | ForEach-Object { $_.Tag.Year } }
function Get-Liste { param([int]$Anzahl) return 1..3 | Where-Object { $_ -le $Anzahl } }
function Get-Fest { param([int]$Anzahl) return , @(1..3 | Where-Object { $_ -le $Anzahl }) }
function Get-Matrix { return , @(, @(1, 2)) }
function Get-Konto { return [Konto]::new('Ada') }
function Get-Farbe { return [Farbe]::Gruen }
function Get-Paar {
    return [pscustomobject]@{ Name = 'Käse'; Liste = @(1); Leer = @(); Datum = [datetime]'2026-12-29T10:00'; Nichts = $null }
}
function Get-Hash { return [ordered]@{ b = 1; a = @{ x = 2.5 } } }
function Get-Rand { return [double]::NaN, [double]::PositiveInfinity, [double]::NegativeInfinity }
function Get-Gross { return [bigint]::Pow(2, 80) }
function Get-Grenze { return $GRENZE }
function Get-Text { return 3.5.ToString() + " $(3.5)" }
function Test-Schalter { param([switch]$Kurz, [string]$Text = 'x') return "$Kurz $Text" }
function Measure-Wort {
    param([Parameter(ValueFromPipeline)][string]$Text)
    begin { $n = 0 }
    process { $n += @($Text -split ' ').Count }
    end { return $n }
}
function Assert-Zahl {
    param([string]$Text)
    if ($Text -cnotmatch '^\\d+$') { throw [System.FormatException]::new("keine Zahl: $Text") }
    return [int]$Text
}
function Invoke-Umweg { return Assert-Zahl 'zwölf' }
function Invoke-Wurf { throw 'einfach so' }
function Invoke-Net { return [int]::Parse('zwölf') }
function Invoke-Weiter { Write-Error 'leise' -ErrorAction Continue; return 3 }
function Invoke-Unbekannt { return $gibtEsNicht }
function Invoke-Ende { exit 3 }
function Set-Merker {
    $global:Merker = 1 + $(if (Test-Path variable:global:Merker) { $global:Merker } else { 0 })
    return $global:Merker
}
function Get-Ort { return (Get-Location).Path, [System.Environment]::CurrentDirectory }
function Get-Umgebung { return $env:PROBE }
function Get-Ewig { while ($true) { $null = 1 } }
""",
    M: """# Ein Menü
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/../logik/proben.ps1"

function Read-Antwort { return Read-Host 'Was' }
function Start-Menue {
    Clear-Host
    while ($true) {
        Write-Host 'Grüß dich' -ForegroundColor Green
        Write-Host "1 zählen`n0 Ende"
        $wahl = Read-Host 'Deine Wahl'
        if ($wahl -eq '0') { Write-Host 'Bis bald!'; Start-Sleep 5; return 7 }
        [Console]::WriteLine("Zahl: $(Assert-Zahl $wahl)")
        Write-Warning 'Vorsicht'
        Write-Host a b -NoNewline
        Write-Host ''
        [pscustomobject]@{ Spalte = 'Wert' } | Format-Table | Out-Host
    }
}
""",
    "src/logik/kaputt.ps1": "function F {\n  if (\n}\n",
    "src/logik/laut.ps1": "'laut'\nfunction F { return 1 }\n",
    "src/logik/geht.ps1": "exit 4\n",
    "src/ewig.ps1": "while ($true) { Start-Sleep 1 }\n",
    "src/rechner.ps1": """param([Parameter(ValueFromRemainingArguments)][string[]]$Werte = @())
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/logik/proben.ps1"

if ($MyInvocation.InvocationName -ne '.') {
    if ($Werte.Count -eq 0) {
        $name = Read-Host 'Name'
        Write-Host "Grüß dich, $name!"
        exit 0
    }
    [Console]::Error.WriteLine("Fehler: zwölf $($Werte -join '|')")
    exit 2
}
""",
    "src/zeichen.ps1": """Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if ($MyInvocation.InvocationName -ne '.') {
    Write-Host "`\u201eGrüße`\u201c aus $env:ORT ∧ ∨ ¬ → 3 €"
    $term = Read-Host 'Term'
    Write-Host "$term $($term.Length)"
    Write-Output (Get-Location).Path
    [Console]::Error.WriteLine('WARNUNG ß')
}
""",
}


def _lade(ort, name):
    angabe = importlib.util.spec_from_file_location(name, ort / "pwshbruecke.py")
    modul = importlib.util.module_from_spec(angabe)
    sys.modules[name] = modul
    angabe.loader.exec_module(modul)
    return modul


@pytest.fixture(scope="module")
def pb(tmp_path_factory):
    """Die Brücke in einem Projekt mit den Dateien oben."""
    if PWSH is None:
        pytest.skip("pwsh fehlt")
    projekt = tmp_path_factory.mktemp("pwsh")
    for name, inhalt in DATEIEN.items():
        (projekt / name).parent.mkdir(parents=True, exist_ok=True)
        (projekt / name).write_text(inhalt, encoding="utf-8", newline="\n")
    (projekt / "tests").mkdir()
    for datei in QUELLE.glob("pwshbruecke.*"):
        shutil.copy(datei, projekt / "tests")
    modul = _lade(projekt / "tests", "pwshbruecke_probe")
    yield modul
    modul._ende()


# --- (1) rufe und liste -----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("wert, art", [
    (1, "Int32"), (2**40, "Int64"), (1.5, "Double"), ("ä€ „x“", "String"), ("", "String"), ("$x `n '", "String"),
    (True, "Boolean"), (None, "null"), ([1, 2], "Object[]"), ({"a": 1, "b": [None]}, "Hashtable")])
def test_werte_gehen_hin_und_zurueck(pb, wert, art):
    assert pb.rufe(P, "Get-Art", wert) == art
    assert pb.rufe(P, "Get-Gleiches", wert) == wert
    assert pb.rufe(P, "Get-Gleiches", Wert=wert) == wert


def test_ein_objekt_geht_hin_und_kommt_als_dict(pb):
    assert pb.rufe(P, "Get-Art", pb.objekt(Name="Ada")) == "PSCustomObject"
    assert pb.rufe(P, "Get-Gleiches", pb.objekt(Name="Ada", L=[1])) == {"Name": "Ada", "L": [1]}


def test_ein_datum_geht_als_datum_hin(pb):
    """Aus der ersten Kaskade in PowerShell: Eine Liste mit Geburtstagen, deren Tag im Code ein [datetime] ist, konnte
    kein Test übergeben; als Text hat er dort weder Jahr noch Monat."""
    tag, zeit = datetime.date(1985, 12, 5), datetime.datetime(2026, 12, 29, 10, 0, 7)
    assert pb.rufe(P, "Get-Art", tag) == pb.rufe(P, "Get-Art", Wert=zeit) == "DateTime"
    assert pb.rufe(P, "Get-Gleiches", tag) == "1985-12-05T00:00:00" and pb.rufe(P, "Get-Gleiches", zeit) == zeit.isoformat()
    for hinein in (pb.objekt(Name="Ada", Tag=tag), {"Name": "Ada", "Tag": tag}):
        assert pb.rufe(P, "Get-Art", [hinein]) == "Object[]" and pb.rufe(P, "Get-Jahr", [hinein]) == 1985
    assert pb.rufe(P, "Get-Jahr", rohr=None, Liste=[pb.objekt(Tag=tag), pb.objekt(Tag=zeit)]) == [1985, 2026]


def test_ein_text_bleibt_ein_text_auch_wenn_er_ein_datum_ist(pb, monkeypatch):
    """ConvertFrom-Json macht aus „2026-12-29T10:00:00“ ein Datum; beim Code kam „12/29/2026 10:00:00“ an."""
    text = "2026-12-29T10:00:00"
    monkeypatch.setenv("PROBE", text)
    for wert in (text, f"{text}Z", f"{text}.123+01:00", "/Date(1198908717056)/", "2026-12-29", "Dies ist eTwas"):
        assert pb.rufe(P, "Get-Art", wert) == "String" and pb.rufe(P, "Get-Gleiches", wert) == wert
    assert pb.rufe(P, "Get-Gleiches", pb.objekt(T=[text])) == {"T": [text]} and pb.rufe(P, "Get-Umgebung") == text
    assert pb.bediene(M, "Read-Antwort", eingabe=[text]).wert == text
    lauf = pb.starte("src/rechner.ps1", text)
    assert (lauf.code, lauf.fehler) == (2, f"Fehler: zwölf {text}\n")
    assert pb.starte("src/rechner.ps1", eingabe=[text]).ausgabe.endswith(f"Grüß dich, {text}!\n")


def test_eine_liste_bleibt_mit_liste_eine_liste(pb):
    """PowerShell liefert eine Liste mit einem Eintrag als Einzelwert und eine leere als nichts."""
    assert [pb.rufe(P, "Get-Liste", n) for n in (0, 1, 2)] == [None, 1, [1, 2]]
    assert [pb.liste(P, "Get-Liste", n) for n in (0, 1, 2)] == [[], [1], [1, 2]]
    assert [pb.liste(P, "Get-Fest", n) for n in (0, 1, 2)] == [[], [1], [1, 2]]
    assert pb.rufe(P, "Get-Fest", 1) == [1] and pb.rufe(P, "Get-Matrix") == [[1, 2]]
    assert pb.rufe(P, "Get-Art", []) == "Object[]"


def test_was_eine_funktion_sonst_liefert(pb):
    assert pb.rufe(P, "Get-Konto") == {"Name": "Ada", "Stand": 3}
    assert pb.rufe(P, "Get-Farbe") == "Gruen"
    assert pb.rufe(P, "Get-Paar") == {"Name": "Käse", "Liste": [1], "Leer": [], "Datum": "2026-12-29T10:00:00",
                                      "Nichts": None}
    assert pb.rufe(P, "Get-Hash") == {"b": 1, "a": {"x": 2.5}}
    nan, unendlich, minus = pb.rufe(P, "Get-Rand")
    assert math.isnan(nan) and (unendlich, minus) == (math.inf, -math.inf)
    assert math.isnan(pb.rufe(P, "Get-Gleiches", math.nan)) and pb.rufe(P, "Get-Gross") == 2**80
    assert pb.rufe(P, "Get-Grenze") == 5, "eine Konstante der Datei"


def test_schalter_und_das_rohr(pb):
    assert pb.rufe(P, "Test-Schalter") == "False x" and pb.rufe(P, "Test-Schalter", "ö") == "False ö"
    assert pb.rufe(P, "Test-Schalter", Kurz=True, Text="ü") == "True ü"
    assert pb.rufe(P, "Measure-Wort", rohr=["a b", "a"]) == 3 and pb.rufe(P, "Measure-Wort", rohr=[]) == 0


# --- (2) Fehler -------------------------------------------------------------------------------------------------------

def test_ein_fehler_des_codes_nennt_art_meldung_und_stelle(pb):
    with pytest.raises(pb.PwshFehler, match="^FormatException: keine Zahl: zwölf") as e:
        pb.rufe(P, "Invoke-Umweg")
    assert (e.value.klasse, e.value.meldung) == ("FormatException", "keine Zahl: zwölf")
    zeilen = DATEIEN[P].split("\n")
    assert zeilen[e.value.zeile - 1].lstrip().startswith("if ($Text -cnotmatch")
    umweg = next(i for i, z in enumerate(zeilen, 1) if z.startswith("function Invoke-Umweg"))
    assert e.value.stellen == [f"{P}:{e.value.zeile}", f"{P}:{umweg}"], "der ganze Weg, die innerste zuerst"


@pytest.mark.parametrize("funktion, satz", [
    ("Invoke-Wurf", "^RuntimeException: einfach so"), ("Invoke-Net", "^FormatException: "),
    ("Invoke-Weiter", "leise"), ("Invoke-Unbekannt", "gibtEsNicht"),
    ("Invoke-Ende", "^Exit: exit beendete den Lauf in Invoke-Ende"),
    ("Get-Nichts", "^FunktionFehlt: src/logik/proben.ps1 hat keine Funktion Get-Nichts; es gibt dort: .*Get-Art")])
def test_jeder_fehler_mit_seinem_satz(pb, funktion, satz):
    with pytest.raises(pb.PwshFehler, match=satz):
        pb.rufe(P, funktion)


def test_eine_datei_die_sich_nicht_laden_laesst(pb):
    with pytest.raises(pb.PwshFehler, match="AusgabeBeimLaden"):
        pb.rufe("src/logik/laut.ps1", "F")
    with pytest.raises(pb.PwshFehler, match="^FunktionFehlt: src/logik/geht.ps1 hat keine Funktion F; .* keine"):
        pb.rufe("src/logik/geht.ps1", "F")
    with pytest.raises(pb.PwshFehler, match="^ParseException") as e:
        pb.rufe("src/logik/kaputt.ps1", "F")
    assert e.value.zeile == 2


def test_was_die_bruecke_nicht_traegt_liegt_am_test(pb):
    mit_zone = datetime.datetime(2026, 12, 29, tzinfo=datetime.timezone.utc)
    for wert, satz in (({1}, "set geht nicht"), (b"x", "bytes geht nicht"), ({None: 1}, "ein Schlüssel"),
                       (mit_zone, "mit Zeitzone"), (datetime.timedelta(1), "timedelta geht nicht")):
        with pytest.raises(pb.BrueckenFehler, match=satz):
            pb.rufe(P, "Get-Art", wert)
    for ruf in (pb.rufe, pb.starte):
        with pytest.raises(pb.BrueckenFehler, match="src/fehlt.ps1: die Datei gibt es nicht"):
            ruf("src/fehlt.ps1", "F")
    with pytest.raises(pb.BrueckenFehler, match="nur Texte und Zahlen"):
        pb.starte("src/rechner.ps1", ["x"])


# --- (3) Gedächtnis, Ordner, Umgebung ---------------------------------------------------------------------------------

def test_jeder_aufruf_beginnt_mit_leerem_gedaechtnis(pb):
    assert [pb.rufe(P, "Set-Merker") for _ in range(3)] == [1, 1, 1]


def test_ordner_umgebung_und_sprache_wie_im_test(pb, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PROBE", "grün")
    assert {Path(p).resolve() for p in pb.rufe(P, "Get-Ort")} == {tmp_path.resolve()}
    assert pb.rufe(P, "Get-Umgebung") == "grün"
    monkeypatch.delenv("PROBE")
    assert pb.rufe(P, "Get-Umgebung") is None
    assert pb.rufe(P, "Get-Text") == "3,5 3.5", "ToString() ist deutsch, ein Wert in einem Text nie"


# --- (4) bediene und starte -------------------------------------------------------------------------------------------

def test_ein_menue_bedienen(pb):
    beginn = time.monotonic()
    lauf = pb.bediene(M, "Start-Menue", eingabe=["12", "0", "zuviel"])
    assert time.monotonic() - beginn < 4.5, "Start-Sleep wartet hier nicht"
    assert (lauf.wert, lauf.offen) == (7, ["zuviel"])
    zeilen = lauf.ausgabe.split("\n")
    assert zeilen[:6] == ["Grüß dich", "1 zählen", "0 Ende", "Deine Wahl: 12", "Zahl: 12", "WARNING: Vorsicht"]
    assert "a b" in zeilen and "Bis bald!" in zeilen and any(z.strip() == "Spalte" for z in zeilen)


def test_ein_menue_das_oefter_fragt_oder_wirft(pb):
    with pytest.raises(pb.PwshFehler, match=r"Der Code fragt noch einmal \(Deine Wahl\)"):
        pb.bediene(M, "Start-Menue", eingabe=["12"])
    with pytest.raises(pb.PwshFehler, match="FormatException: keine Zahl: x"):
        pb.bediene(M, "Start-Menue", eingabe=["x"])
    with pytest.raises(pb.PwshFehler, match="Der Code fragt noch einmal"):
        pb.rufe(M, "Start-Menue")


def test_das_ganze_programm(pb):
    lauf = pb.starte("src/rechner.ps1", "-2", "3,5", "ä b", 4)
    assert (lauf.code, lauf.ausgabe, lauf.fehler) == (2, "", "Fehler: zwölf -2|3,5|ä b|4\n")
    lauf = pb.starte("src/rechner.ps1", eingabe=["Jörg"])
    assert (lauf.code, lauf.fehler) == (0, "") and "Grüß dich, Jörg!\n" in lauf.ausgabe
    assert "Name" not in lauf.ausgabe, "die Frage steht nur bei bediene in der Ausgabe"


def test_das_programm_mit_jedem_zeichen(pb, tmp_path, monkeypatch):
    """Nicht jedes Zeichen gibt es in der Schriftart der alten Konsole; der Mensch sieht sie in seinem Terminal alle."""
    monkeypatch.setenv("ORT", "Köln")
    monkeypatch.chdir(tmp_path)
    lauf = pb.starte("src/zeichen.ps1", eingabe="A ∧ ¬B\nzweite\n")
    assert lauf.code == 0 and "WARNUNG ß" in lauf.fehler
    zeilen = lauf.ausgabe.split("\n")
    assert zeilen[0] == "\u201eGrüße\u201c aus Köln ∧ ∨ ¬ → 3 €" and "A ∧ ¬B 6" in zeilen
    assert Path(zeilen[-2]).resolve() == tmp_path.resolve() and zeilen[-1] == ""
    lauf = pb.starte("src/zeichen.ps1", eingabe=["x"] * 60000)
    assert lauf.code == 0 and "x 1" in lauf.ausgabe, "wer nicht alles liest, was da ist, hält den Test nicht auf"


# --- (5) Code, der nie endet ------------------------------------------------------------------------------------------

def test_ein_programm_das_nie_endet(pb, monkeypatch):
    monkeypatch.setattr(pb, "FRIST_S", 2)
    with pytest.raises(RuntimeError, match="src/ewig.ps1 lief länger als 2 s; fragt es noch"):
        pb.starte("src/ewig.ps1")
    assert pb.rufe(P, "Get-Gleiches", 1) == 1


def test_eine_funktion_die_nie_endet(pb):
    pb.rufe(P, "Get-Gleiches", 1)
    pb._DIENST[0].leitung.settimeout(2)
    with pytest.raises(RuntimeError, match="die Brücke zu PowerShell scheiterte: der Code lief länger"):
        pb.rufe(P, "Get-Ewig")
    assert pb.rufe(P, "Get-Gleiches", 1) == 1, "der nächste Aufruf bekommt ein neues pwsh"


# --- (6) Ende und ohne pwsh -------------------------------------------------------------------------------------------

LEBT = """import sys
sys.path.insert(0, sys.argv[1])
import pwshbruecke
assert pwshbruecke.rufe("src/logik/proben.ps1", "Get-Gleiches", 3) == 3
print(pwshbruecke._DIENST[0].prozess.pid, flush=True)
"""


def _laeuft(pid):
    if os.name == "nt":
        liste = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=60).stdout
        return f'"{pid}"' in liste
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def test_endet_der_testlauf_bleibt_kein_prozess(pb):
    tests = Path(pb.__file__).parent
    lauf = subprocess.run([sys.executable, "-B", "-c", LEBT, str(tests)], cwd=tests.parent, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=120)
    assert lauf.returncode == 0, lauf.stderr
    pid, frist = int(lauf.stdout), time.monotonic() + 20
    while _laeuft(pid) and time.monotonic() < frist:
        time.sleep(0.2)
    assert not _laeuft(pid)


def test_ohne_pwsh_nennt_die_bruecke_den_grund(tmp_path, monkeypatch):
    (tmp_path / "tests").mkdir()
    (tmp_path / "src").mkdir()
    (tmp_path / "src/a.ps1").write_text("function F { }\n", encoding="utf-8")
    shutil.copy(QUELLE / "pwshbruecke.py", tmp_path / "tests")
    modul = _lade(tmp_path / "tests", "pwshbruecke_ohne")
    monkeypatch.setattr(modul.shutil, "which", lambda *_a, **_k: None)
    with pytest.raises(RuntimeError, match=r"die Brücke zu PowerShell scheiterte: pwsh ist nicht im PATH"):
        modul.rufe("src/a.ps1", "F")
