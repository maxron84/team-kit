"""Welle S117 (Kit-BL-750): Passt eine Datei nicht mehr in die Gegenprobe, stehen ihre Funktionen einzeln da, zuerst die
aus dem Fund, und von jeder, die zu lang ist, was sie wirft.

DER ANLASS
    In der ersten Kaskade eines Programms in PowerShell (Kit-BL-636) fand Harry, dass ein Fehler der Logik das Programm
    beendet. Die Gegenprobe verwarf den Fund: Von der Datei, deren Funktion ihn wirft, stand in der Frage nur der Name
    und „hier zu lang“, und das Modell hielt den Fall für unmöglich. Mit dem Modell des Feldes nachgemessen: vorher
    erkannte es den Fund in keinem von vier Läufen, jetzt in drei von vier; zwei falsche Funde aus demselben Lauf
    verwirft es weiter in acht von acht.
"""
import shutil

import pytest

import sweep
import wege

START = "src/oberflaeche/menue.ps1"
ORT = "src/logik/kisten.ps1"
MENUE = """. "$PSScriptRoot/../logik/kisten.ps1"

function Start-Menue {
    while ($true) {
        switch (Read-Host 'Deine Wahl') {
            '1' { $kisten = Add-Kiste -Anzahl $kisten }
            '2' { Show-Liste -Zeilen (Get-Zeilen -Anzahl $kisten) }
        }
    }
}
"""
KISTEN = """function Get-Zeilen {
    param([int]$Anzahl)
    if ($Anzahl -gt 99) { throw [System.ArgumentException]::new('Zu viele Zeilen.') }
""" + "    # eine lange Funktion\n" * 40 + """    if ($Anzahl -lt 0) { throw [System.ArgumentException]::new('Zu wenige Zeilen.') }
    return 1..$Anzahl
}

function Add-Kiste {
    param([int]$Anzahl)
    if ($Anzahl -ge 3) { throw [System.InvalidOperationException]::new('Mehr passen nicht.') }
    return $Anzahl + 1
}

function Remove-Kiste { return 0 }
"""


@pytest.fixture
def projekt(tmp_path):
    (tmp_path / "werkbank.toml").write_text('[techstack]\nstack = "pwsh"\n', encoding="utf-8")
    for name, text in {START: MENUE, ORT: KISTEN}.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text, encoding="utf-8")
    return tmp_path


def _gerufen(projekt, meldung, platz):
    return sweep.gerufen(projekt, {START: MENUE}, (), meldung, platz)


def test_die_kurze_funktion_steht_da_auch_wenn_die_lange_nicht_passt(projekt):
    text = _gerufen(projekt, "ein Fehler beendet das Menü", 600)
    assert "function Add-Kiste {" in text and "Mehr passen nicht." in text
    assert "function Get-Zeilen" not in text and "Remove-Kiste" not in text, "die eine zu lang, die andere ruft niemand"
    rest = text.split("```\n")[-1].strip()
    assert rest == ("(rufen sie auch, hier zu lang: Get-Zeilen (darin steht: throw [System.ArgumentException]::new('Zu "
                    "viele Zeilen.') } · throw [System.ArgumentException]::new('Zu wenige Zeilen.') }))"), rest


def test_zuerst_die_funktion_aus_dem_fund(projekt):
    platz = len(KISTEN) - 100  # für beide zu wenig
    ohne, mit = _gerufen(projekt, "", platz), _gerufen(projekt, "`Add-Kiste` wirft", platz)
    assert "function Get-Zeilen {" in ohne and "function Add-Kiste {" not in ohne
    assert "function Add-Kiste {" in mit and "function Get-Zeilen {" not in mit
    assert "hier zu lang: Add-Kiste (darin steht: throw [System.InvalidOperationException]::new('Mehr" in ohne


def test_passt_alles_steht_nichts_von_zu_lang(projekt):
    text = _gerufen(projekt, "", sweep.GERUFEN_ZEICHEN)
    assert "zu lang" not in text and "function Remove-Kiste" in text, "dann steht die Datei ganz da"


def test_auch_wer_die_datei_benutzt_nennt_was_er_wirft(projekt):
    lang = MENUE.replace("    while ($true) {", "    # viel Text\n" * 60 + "    if (-not $kisten) { throw 'keine Kiste' }\n"
                         "    while ($true) {")
    (projekt / START).write_text(lang, encoding="utf-8")
    text = sweep.rufer(projekt, {ORT: KISTEN}, hoechstens=300)
    assert text.rstrip().endswith("(benutzt sie auch, hier zu lang: Start-Menue (darin steht: throw 'keine Kiste' }))"), text


def test_hoechstens_sechs_zeilen_je_funktion():
    viele = "def f(x):\n" + "".join(f"    if x == {i}:\n        raise ValueError('{i}')\n" for i in range(9))
    text, zu_lang = sweep._je_teil(viele, [("f", 1, viele.count("\n"))], 50)
    assert text == "" and zu_lang[0].count("raise ValueError") == sweep.WIRFT_HOECHSTENS == 6
    assert sweep._je_teil("a = 1\n", [("a", 1, 1)], 2) == ("", ["a"]), "wer nichts wirft, steht nur mit Namen da"


def test_die_regeln_trennen_eingabe_und_unerwarteten_fehler():
    regeln = sweep.GEGENPROBE
    assert "meint er Fehler, mit denen niemand rechnet, nie eine Eingabe des Menschen." in regeln
    assert "etwa tausend Klammern ineinander, ist in einem Programm auf dem eigenen Rechner kein Fund" in regeln
    assert "außer der Auftrag nennt dafür eine Grenze" in regeln


@pytest.mark.skipif(shutil.which("pwsh") is None, reason="pwsh fehlt")
def test_das_beispiel_ist_powershell():
    import pwshteile
    assert wege.sprache("pwsh").zaun == "powershell"
    assert [pwshteile.syntaxfehler(t) for t in (MENUE, KISTEN)] == [None, None]
