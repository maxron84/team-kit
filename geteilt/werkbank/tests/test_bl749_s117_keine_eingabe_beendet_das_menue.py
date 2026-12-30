"""Welle S117 (Kit-BL-749): Was die Logik ablehnt, zeigt das Menü, und es fragt weiter; nur der Punkt dafür beendet es.

DER ANLASS
    Die erste Kaskade eines Programms in PowerShell (Kit-BL-636). Um die eine Frage stand das catch aus der Karte, um den
    Aufruf der Logik danach nicht: Was sie erst dort ablehnte, lief bis ganz nach außen, und das Programm endete. Die
    Karte und die Vorgabe des Planers kannten nur den ersten Fall, und keine Prüfung sah den zweiten.

WAS HIER GEPRUEFT WIRD
    (1) PWSH26: ein Fund je Menü, mit der Stelle und dem Satz der Logik; kein Fund, wo ihn jemand fängt.
    (2) Die Karte zeigt das try um das ganze switch, und so geschrieben überlebt das Menü den Satz.
    (3) Die Brücke: Fragt ein Menü mit so einem catch öfter, als der Test Antworten hat, ist der Test rot und endet.
"""
import re
import shutil
import sys
from pathlib import Path

import pytest

import planer
import pwshguete
import pwshteile

WERKBANK = Path(pwshguete.__file__).resolve().parent
pytestmark = pytest.mark.skipif(shutil.which("pwsh") is None, reason="pwsh fehlt")
KOPF = "Set-StrictMode -Version Latest\n$ErrorActionPreference = 'Stop'\n"
LOGIK = KOPF + """
function Add-Kiste {
    param([int]$Anzahl)
    if ($Anzahl -ge 3) { throw [System.InvalidOperationException]::new("Mehr als $Anzahl passen nicht.") }
    return $Anzahl + 1
}
function Test-Name {
    param([string]$Name)
    if ($Name.Trim() -eq '') { throw [System.ArgumentException]::new('Der Name fehlt.') }
    return $Name.Trim()
}
"""
FANG = "catch [System.ArgumentException], [System.InvalidOperationException] { Write-Host $_.Exception.Message -ForegroundColor Red }"


def _menue(vorn="", hinten="", mehr=""):
    """Ein Menü, das Kisten zählt; vorn und hinten stehen um das switch."""
    return f"""{KOPF}. "$PSScriptRoot/../logik/kisten.ps1"

function Read-Name {{
    while ($true) {{
        try {{ return Test-Name -Name (Read-Host 'Name') }}
        catch [System.ArgumentException] {{ Write-Host $_.Exception.Message -ForegroundColor Red }}
    }}
}}
{mehr}
function Start-Menue {{
    $anzahl = 0
    while ($true) {{
        Write-Host "$anzahl Kisten"
        {vorn}
        switch (Read-Host 'Deine Wahl') {{
            '1' {{
                $name = Read-Name
                $anzahl = Add-Kiste -Anzahl $anzahl
                Write-Host "$name ist da" -ForegroundColor Green
            }}
            '0' {{ return }}
            default {{ Write-Host 'Das gibt es nicht.' }}
        }}
        {hinten}
    }}
}}
"""


def _funde(menue, *dazu, ordner="oberflaeche"):
    return [(z, m) for z, _, regel, m in pwshguete.befunde(menue, f"src/{ordner}/menue.ps1", [LOGIK, *dazu])
            if regel == "PWSH26"]


# --- (1) die Regel --------------------------------------------------------------------------------------------------

def test_ein_menue_ohne_try_ist_ein_fund():
    menue = _menue()
    funde = _funde(menue)
    assert len(funde) == 1, funde
    zeile, satz = funde[0]
    assert "Add-Kiste" in menue.split("\n")[zeile - 1]
    assert "in Start-Menue fängt niemand" in satz and "Add-Kiste: InvalidOperationException" in satz
    assert "Mehr als $Anzahl passen nicht." in satz, "der Satz, den der Mensch nie sähe"
    assert "Der Name fehlt." not in satz, "den fängt Read-Name"
    assert "try { switch … } catch [System.ArgumentException], [System.InvalidOperationException]" in satz


@pytest.mark.parametrize("menue", [
    _menue("try {", "} " + FANG),
    _menue("try {", "} catch { Write-Host $_.Exception.Message }"),
    _menue().replace("$anzahl = Add-Kiste -Anzahl $anzahl", "try { $anzahl = Add-Kiste -Anzahl $anzahl } " + FANG),
], ids=["um das switch", "jeder Fehler", "um den Aufruf"])
def test_wer_ihn_faengt_hat_keinen_fund(menue):
    assert _funde(menue) == []


def test_nur_den_anderen_fehler_zu_fangen_reicht_nicht():
    assert len(_funde(_menue("try {", "} catch [System.ArgumentException] { Write-Host $_.Exception.Message }"))) == 1


def test_faengt_ihn_erst_der_aufrufer_zaehlt_er():
    """Der Fehler geht über zwei Funktionen; der Fund steht einmal da, in der Schleife."""
    menue = _menue(mehr="function Add-MitSatz {\n    param([int]$Anzahl)\n    return Add-Kiste -Anzahl $Anzahl\n}\n")
    menue = menue.replace("$anzahl = Add-Kiste", "$anzahl = Add-MitSatz")
    funde = _funde(menue)
    assert len(funde) == 1 and "in Start-Menue fängt niemand" in funde[0][1] and "Add-MitSatz: " in funde[0][1]
    # Ruft das Menü eine andere Schleife mit try, fängt die es: Start-Menue allein betrachtet zählt nicht
    aussen = ("function Start-Alles {\n    while ($true) {\n        Read-Host 'Weiter'\n        try { Start-Menue } "
              + FANG + "\n    }\n}\n")
    assert _funde(menue + aussen) == []


def test_ohne_schleife_ohne_frage_und_ausserhalb_der_oberflaeche():
    einmal = KOPF + "function Show-Kiste {\n    Read-Host 'Los'\n    Write-Host (Add-Kiste -Anzahl 3)\n}\n"
    ohne_frage = KOPF + "function Show-Kisten {\n    foreach ($i in 1..3) { Write-Host (Add-Kiste -Anzahl $i) }\n}\n"
    assert _funde(einmal) == [] and _funde(ohne_frage) == []
    assert _funde(_menue(), ordner="logik") == [], "Bildschirm in der Logik meldet schon PWSH11"


# --- (2) die Karte und der Planer ------------------------------------------------------------------------------------

def test_die_karte_und_der_planer_zeigen_das_try_um_das_ganze_switch():
    karte = (WERKBANK / "wissen" / "pwsh" / "menue.md").read_text(encoding="utf-8")
    beispiel = "\n".join(re.findall(r"```powershell\n(.*?)```", karte, re.S))
    assert re.search(r"try \{\s+switch \(.*?\n        catch \[System\.ArgumentException\], "
                     r"\[System\.InvalidOperationException\] \{", beispiel, re.S), beispiel
    assert "Um das ganze `switch` steht noch ein `try`" in karte
    assert "steht um das ganze switch noch ein try mit catch [System.ArgumentException]" in planer.VORLAGE_PWSH


# --- (3) die Brücke --------------------------------------------------------------------------------------------------

@pytest.fixture
def bruecke(tmp_path, monkeypatch):
    import importlib.util
    (tmp_path / "tests").mkdir()
    for name in pwshteile.BRUECKE:
        shutil.copyfile(WERKBANK / "pwsh" / name, tmp_path / "tests" / name)
    for name, text in {"src/logik/kisten.ps1": LOGIK, "src/oberflaeche/menue.ps1": _menue("try {", "} " + FANG),
                       "src/oberflaeche/alles.ps1": _menue("try {", "} catch { Write-Host $_.Exception.Message }")}.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text, encoding="utf-8")
    spec = importlib.util.spec_from_file_location("pwshbruecke_s117", tmp_path / "tests" / "pwshbruecke.py")
    modul = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, modul)
    spec.loader.exec_module(modul)
    yield modul
    modul._ende()


def test_das_menue_mit_try_ueberlebt_den_satz(bruecke):
    lauf = bruecke.bediene("src/oberflaeche/menue.ps1", "Start-Menue",
                           eingabe=["1", "a", "1", "", "b", "1", "c", "1", "zu viel", "0"])
    assert lauf.rot == "Der Name fehlt.\nMehr als 3 passen nicht.\n" and lauf.offen == []
    assert lauf.ausgabe.rstrip().endswith("Deine Wahl: 0") and lauf.farbe("green").count(" ist da\n") == 3
    assert lauf.teile[0] == "0 Kisten\nDeine Wahl: " and len(lauf.teile) == 11
    assert lauf.teile[1] == "1\nName: " and "".join(lauf.teile) == lauf.ausgabe


@pytest.mark.parametrize("datei", ["menue", "alles"])
def test_fragt_ein_menue_oefter_ist_der_test_rot_und_endet(bruecke, datei):
    """Mit dem try fängt das Menü auch den Fehler der Brücke und fragte ewig weiter; der Test liefe bis zur Frist."""
    with pytest.raises(bruecke.PwshFehler, match=r"Der Code fragt noch einmal \(Deine Wahl\)"):
        bruecke.bediene(f"src/oberflaeche/{datei}.ps1", "Start-Menue", eingabe=["1", "a"])
    with pytest.raises(bruecke.PwshFehler, match=r"Der Code fragt noch einmal \(Name\)"):
        bruecke.bediene(f"src/oberflaeche/{datei}.ps1", "Start-Menue", eingabe=["1"])
