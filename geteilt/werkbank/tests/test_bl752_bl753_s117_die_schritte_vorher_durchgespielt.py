"""Welle S117 (Kit-BL-752, Kit-BL-753): Das Kit spielt die Schritte einer Handabnahme durch, bevor der Mensch sie bekommt;
ein bestellter Fix kommt vor ihr; und der Auftrag zeigt zu jeder Rechnung ein Beispiel.

DER ANLASS
    Die erste Kaskade eines Programms in PowerShell (Kit-BL-636). Ein Schritt versprach ein Ergebnis, das der Berater im
    Kopf ausgerechnet hatte, und das Programm sagte zu Recht das Gegenteil. Den Fix eines Fehlers, den der Mensch vorher
    haben wollte, stellte stand hinter die Handabnahme. Und eine Funktion tat, was im Auftrag stand, aber nicht, was der
    Mensch mit dem Wort meinte: Niemand hatte ihm vorher ein Ergebnis gezeigt.

WAS HIER GEPRUEFT WIRD
    (1) Was in den Schritten steht: Du tippst, Du siehst, Befehle; was fehlt.
    (2) Der Lauf in einer Kopie: ein falsches Ergebnis, ein Programm, das zu früh endet, ein Neustart, die Daten des
        Menschen, ein Befehl ohne Programm, Angaben hinter der Datei.
    (3) Wann das Kit das Programm nicht startet.
    (4) handabnahme sagt es dem Berater; stand stellt den Fix vor die Handabnahme.
    (5) Die Regeln für alle Sprachen: kein Ergebnis aus dem Kopf, ein Beispiel im Auftrag.
"""
import shutil
import tempfile
from pathlib import Path

import pytest

import handabnahme
import handprobe
import pwshteile
import stand
from test_bl487_s43_handabnahme import _commit, _kaskade, _schreibe, _schritt, _stand

KIT = Path(__file__).resolve().parents[3]
PWSH = pytest.mark.skipif(shutil.which("pwsh") is None, reason="pwsh fehlt")
KOPF = "Set-StrictMode -Version Latest\n$ErrorActionPreference = 'Stop'\n"
PROGRAMM = """# Kisten zählen
param([string]$Name = 'Lager', [switch]$Kurz)
""" + KOPF + """
. "$PSScriptRoot/logik/kisten.ps1"

if ($MyInvocation.InvocationName -ne '.') {
    if ($Kurz) { "Das ist $Name"; return }
    $datei = "$PSScriptRoot/../daten/kisten.txt"
    $kisten = if (Test-Path -LiteralPath $datei) { [int](Get-Content -LiteralPath $datei) } else { 0 }
    try {
        while ($true) {
            Write-Host "$Name`n1  Mehr`n2  Doppelt`n0  Ende"
            switch (Read-Host 'Deine Wahl') {
                '1' {
                    $kisten = Add-Kiste -Anzahl $kisten -Dazu (Read-Host 'Wie viele')
                    $null = New-Item -ItemType Directory -Force -Path "$PSScriptRoot/../daten"
                    Set-Content -LiteralPath $datei -Value $kisten
                    Write-Host "Es sind $kisten Kisten." -ForegroundColor Green
                }
                '2' { [pscustomobject]@{ Kisten = $kisten; Doppelt = Get-Doppelt -Anzahl $kisten } | Format-Table }
                '0' { Write-Host 'Bis bald!'; return }
            }
        }
    }
    catch {
        Write-Host "Schluss: $($_.Exception.Message)" -ForegroundColor Red
        exit 1
    }
}
"""
LOGIK = KOPF + """
function Add-Kiste {
    param([int]$Anzahl, [string]$Dazu)
    if ($Dazu -notmatch '^\\d+$') { throw [System.ArgumentException]::new("Keine Zahl: $Dazu") }
    return $Anzahl + [int]$Dazu
}
function Get-Doppelt { param([int]$Anzahl) return 2 * $Anzahl }
"""
START = "1. Das Programm starten.\n   ```\n   pwsh src/kisten.ps1\n   ```\n   Du siehst: „Lager“ und „Deine Wahl:“\n"
GUT = START + """2. Kisten dazu.
   Du tippst: `1`, `4`
   Du siehst: „Es sind 4 Kisten.“
3. Doppelt.
   Du tippst: `2`
   Du siehst: „Kisten Doppelt“, darunter `4 8`
4. Beenden und neu starten: Die Zahl ist noch da.
   Du tippst: `0`
   Du siehst: „Bis bald!“
   `pwsh src/kisten.ps1`
   Du tippst: `1`, `1`
   Du siehst: „Es sind 5 Kisten.“
"""


def _projekt(wurzel, **anders):
    for name, text in {"src/kisten.ps1": PROGRAMM, "src/logik/kisten.ps1": LOGIK,
                       "werkbank.toml": '[techstack]\nstack = "pwsh"\n', **anders}.items():
        _schreibe(wurzel, name, text)
    return wurzel


# --- (1) was in den Schritten steht ---------------------------------------------------------------------------------

def test_die_zeilen_eines_schritts():
    punkt = ("2. Eintragen, etwa `A und B`.\n   - **Du tippst:** `1`, `Milch`,\n     `3`, dann `Enter`\n"
             "   - **Du siehst:** „Gespeichert.“ in Grün, eine Zeile `Milch 3` und \"Deine Wahl\"\n\nMehr Text `x`.\n")
    assert handprobe.ereignisse(punkt) == [("tippst", ["1", "Milch", "3", ""]),
                                           ("siehst", ["Gespeichert.", "Milch 3", "Deine Wahl"])]
    assert handprobe.ereignisse("3. Du tippst: nur Enter\n   du siehst „Ende“") == [("tippst", [""]), ("siehst", ["Ende"])]
    assert handprobe.ereignisse("1. Los\n   Du tippst: `pwsh src/a.ps1`, `1`\n   und drückst Enter\n") == [
        ("start", "pwsh src/a.ps1"), ("tippst", ["1"])], "auch der Start ist etwas, das er tippt"


def test_jeder_befehl_ist_ein_lauf():
    laeufe = handprobe.laeufe(GUT)
    assert [(b, [(nr, e) for nr, e, _ in p]) for b, p in laeufe] == [
        ("pwsh src/kisten.ps1", [(1, []), (2, ["1", "4"]), (3, ["2"]), (4, ["0"])]),
        ("pwsh src/kisten.ps1", [(4, ["1", "1"])])]
    assert handprobe.laeufe("1. Los\n   Du tippst: `1`\n   Du siehst: „x“\n2. Du tippst: `2`\n") == [
        ("", [(1, ["1"], ["x"]), (2, ["2"], [])])]


def test_was_fehlt():
    assert handprobe.form(GUT) == [] and handprobe.form("") == []
    ohne = START + "2. Tipp eine Zahl ein, es sagt, wie viele es sind.\n3. Du tippst: `2`\n"
    assert handprobe.form(ohne) == [
        "Schritt 2 sagt nicht was er tippt und was er dann sieht, wörtlich, je in einer eigenen Zeile, etwa "
        + handprobe.BEISPIEL,
        "Schritt 3 sagt nicht was er dann sieht, wörtlich, je in einer eigenen Zeile, etwa " + handprobe.BEISPIEL]


@pytest.mark.parametrize("befehl, aufruf", [
    ("pwsh src/a.ps1", ("src/a.ps1", [], {})),
    (r"pwsh .\src\a.ps1 -Name 'Mein Lager' -Kurz -Zahl: 3", ("src/a.ps1", [], {"Name": "Mein Lager", "Kurz": True, "Zahl": "3"})),
    ("pwsh -NoProfile -File ./src/a.ps1 eins zwei", ("src/a.ps1", ["eins", "zwei"], {})),
    ("pwsh -NoProfile -Command \". ./src/logik/a.ps1; Get-A -B 'x y'\"", ("", [". ./src/logik/a.ps1; Get-A -B 'x y'"], {})),
    ("pwsh", None), ("git status", None), ("pwsh 'offen", None), ("pwsh -Command", None)])
def test_ein_befehl(befehl, aufruf):
    assert handprobe._aufruf(befehl) == aufruf


def test_steht_da():
    ausgabe = "Ergebnis:   4\n\nKisten Doppelt\n------ -------\n     4       8\n"
    for text in ("Ergebnis: 4", "4 8", "Kisten … 8", "Ergebnis: {zahl}", "Kisten Doppelt ------ -------"):
        assert handprobe.steht_da(text, ausgabe), text
    for text in ("Ergebnis: 5", "ergebnis: 4", "8 … Kisten", "Ergebnis: 4."):
        assert not handprobe.steht_da(text, ausgabe), text


# --- (2) der Lauf ---------------------------------------------------------------------------------------------------

@PWSH
def test_stimmt_alles_sagt_es_nichts(tmp_path, monkeypatch):
    (tmp_path / "temp").mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path / "temp"))
    projekt = _projekt(tmp_path / "projekt")
    vorher = sorted(p.relative_to(projekt).as_posix() for p in projekt.rglob("*"))
    assert handprobe.probiere(projekt, GUT) == ("", [])
    assert sorted(p.relative_to(projekt).as_posix() for p in projekt.rglob("*")) == vorher, "nichts im Projekt"
    assert list((tmp_path / "temp").iterdir()) == [], "die Kopie ist wieder weg"


@PWSH
def test_ein_falsches_ergebnis(tmp_path):
    grund, funde = handprobe.probiere(_projekt(tmp_path), GUT.replace("`4 8`", "`4 16`").replace("5 Kisten", "4 Kisten"))
    assert grund == "" and len(funde) == 2, funde
    assert funde[0].startswith("Schritt 3: nach `2` steht „4 16“ nicht da. Das Programm zeigt dort:\n```\n2\n")
    assert " 4 " in funde[0] and " 8" in funde[0], "was wirklich dasteht"
    assert funde[1].startswith("Schritt 4: nach `1`, `1` steht „Es sind 4 Kisten.“ nicht da.")
    assert "Es sind 5 Kisten." in funde[1]


@PWSH
def test_eine_eingabe_beendet_das_programm(tmp_path):
    """Der Satz steht da, und trotzdem stimmt etwas nicht: Danach fragt niemand mehr."""
    schritte = START + ("2. Eine falsche Zahl.\n   Du tippst: `1`, `vier`\n   Du siehst: „Keine Zahl: vier“ in Rot\n"
                        "3. Schluss.\n   Du tippst: `0`\n   Du siehst: „Bis bald!“\n")
    assert handprobe.probiere(_projekt(tmp_path), schritte) == ("", [
        "Schritt 2: nach `1`, `vier` endet das Programm mit Exit 1: „Schluss: Keine Zahl: vier“; `0` nimmt es nicht mehr "
        "an."])
    ohne_schluss = schritte.split("3. ")[0]
    assert handprobe.probiere(tmp_path, ohne_schluss)[1] == [
        "Schritt 2: nach `1`, `vier` endet das Programm mit Exit 1: „Schluss: Keine Zahl: vier“."]
    schluss = START + "2. Schluss.\n   Du tippst: `0`, `1`\n   Du siehst: „Bis bald!“\n"
    assert handprobe.probiere(tmp_path, schluss)[1] == [
        "Schritt 2: nach `0` hört das Programm auf; `1` nimmt es nicht mehr an."]


@PWSH
def test_ein_programm_ohne_waechter_bricht_ab(tmp_path):
    _projekt(tmp_path, **{"src/kisten.ps1": PROGRAMM.replace("exit 1", "throw")})
    funde = handprobe.probiere(tmp_path, START + "2. Du tippst: `1`, `x`\n   Du siehst: „Keine Zahl: x“\n")[1]
    assert funde == ["Schritt 2: nach `1`, `x` bricht das Programm ab (ArgumentException: Keine Zahl: x)."]


@PWSH
def test_die_daten_des_menschen_sind_dabei_und_bleiben(tmp_path):
    _projekt(tmp_path, **{"daten/kisten.txt": "10\n", "tests/daten.txt": "x", "team/daten.txt": "x"})
    schritte = START + "2. Du tippst: `1`, `4`\n   Du siehst: „Es sind 14 Kisten.“\n"
    assert handprobe.probiere(tmp_path, schritte) == ("", [])
    assert (tmp_path / "daten/kisten.txt").read_text(encoding="utf-8") == "10\n"
    ort = tmp_path / "kopie"
    handprobe._kopie(tmp_path, ort, PROGRAMM)
    assert sorted(p.name for p in ort.iterdir()) == ["daten", "src"], "nur, was der Code nennt"


@PWSH
def test_der_ordner_des_benutzers_ist_ein_anderer(tmp_path, monkeypatch):
    heim = tmp_path / "mensch"
    heim.mkdir()
    for name in handprobe.HEIM[:4]:
        monkeypatch.setenv(name, str(heim))
    _projekt(tmp_path / "p", **{"src/kisten.ps1": PROGRAMM.replace("$PSScriptRoot/../daten", "$HOME/kisten")})
    assert handprobe.probiere(tmp_path / "p", GUT) == ("", [])
    assert not list(heim.rglob("kisten*")), "der Ordner des Menschen bleibt, wie er war"


@PWSH
def test_ohne_menue(tmp_path):
    _projekt(tmp_path)
    angaben = ("1. Mit Angaben.\n   ```\n   pwsh src/kisten.ps1 -Kurz -Name 'Mein Lager'\n   ```\n"
               "   Du siehst: „Das ist Mein Lager“\n")
    assert handprobe.probiere(tmp_path, angaben) == ("", [])
    funktion = ("1. Verdoppeln.\n   ```\n   pwsh -NoProfile -Command \". ./src/logik/kisten.ps1; Get-Doppelt -Anzahl 21\"\n"
                "   ```\n   Du siehst: „{}“\n2. Ein Wort.\n   ```\n   pwsh -NoProfile -Command \". ./src/logik/kisten.ps1; "
                "Add-Kiste -Dazu 'fünf'\"\n   ```\n   Du siehst: „Keine Zahl: fünf“\n")
    assert handprobe.probiere(tmp_path, funktion.format("42")) == ("", [])
    funde = handprobe.probiere(tmp_path, funktion.format("44"))[1]
    assert funde == ["Schritt 1: nach dem Befehl steht „44“ nicht da. Er zeigt:\n```\n42\n```"]


# --- (3) wann das Kit das Programm nicht startet ----------------------------------------------------------------------

@PWSH
@pytest.mark.parametrize("zeile, wort", [
    ("Start-Process notepad", "Start-Process"), ("$w = [System.Net.WebClient]::new()", "[System.Net.WebClient]::new"),
    ("& git status", "git"), ("Set-Content 'C:\\temp\\a.txt' 'x'", "C:\\temp\\a.txt"),
    ("$p = [Environment]::GetFolderPath('MyDocuments')", "[Environment]::GetFolderPath"),
    ("$env:PATH = 'x'", "$env:PATH"), ("$x = New-Object -ComObject Excel.Application", "New-Object -ComObject"),
    ("[Console]::Clear()", "[Console]::Clear"), ("$b = $Host.UI.RawUI.WindowSize.Width", "$Host.UI.RawUI.WindowSize.Width"),
    ("$w = $Host.UI.PromptForChoice('a', 'b', @('&Ja'), 0)", "$Host.UI.PromptForChoice")])
def test_mehr_als_das_terminal_und_die_eigenen_dateien(tmp_path, zeile, wort):
    _projekt(tmp_path, **{"src/logik/kisten.ps1": f"{LOGIK}\nfunction Invoke-Mehr {{ {zeile} }}\n"})
    grund, funde = handprobe.probiere(tmp_path, GUT)
    assert funde == [] and grund.startswith("das Programm benutzt ") and wort in grund, grund


@PWSH
def test_was_ein_programm_darf():
    texte = [PROGRAMM, LOGIK, """
. (Join-Path $PSScriptRoot 'logik/kisten.ps1')
class Kiste { [string]$Name }
function Read-Angabe { param([string]$Frage, [scriptblock]$Wandeln) return & $Wandeln (Read-Host $Frage) }
$zahl = 0
$ok = [int]::TryParse('3', [System.Globalization.NumberStyles]::None, [cultureinfo]::InvariantCulture, [ref]$zahl)
$l = [System.Collections.Generic.List[Kiste]]::new()
$k = [Kiste]::new()
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
[Console]::Title = 'Kisten'
[System.Threading.Thread]::CurrentThread.CurrentCulture = 'de-DE'
$Host.UI.WriteLine("$($Host.Version) $((Get-Culture).Name)")
$pfad = Join-Path $env:APPDATA 'kisten' "liste-$(Get-Date -Format 'yyyy').json"
$o = [pscustomobject]@{ A = [Environment]::NewLine; B = [Math]::Round(2.5) }
"""]
    assert pwshteile.fremdes(texte) == []
    eingebaut = pwshteile.eingebaute() | {"clear-host"}
    harmlos = (Path(pwshteile.HELFER)).read_text(encoding="utf-8").split("$script:Harmlos = @(", 1)[1].split(")", 1)[0]
    namen = [n.strip().strip("'").lower() for n in harmlos.replace("\n", " ").split(",")]
    assert len(namen) > 60 and [n for n in namen if n not in eingebaut] == [], "jeden davon gibt es"


@PWSH
def test_andere_gruende(tmp_path, monkeypatch):
    _projekt(tmp_path)
    for schritte, grund in (
            ("1. Du tippst: `1`\n   Du siehst: „x“\n", "vor dem ersten Eintippen fehlt der Start"),
            ("1. `pwsh src/anders.ps1`\n   Du siehst: „x“\n", "src/anders.ps1 gibt es nicht"),
            ("1. `pwsh src`\n   Du siehst: „x“\n", "„pwsh src“ ist kein Aufruf des Programms"),
            (START + "2. Du tippst: `C:\\daten\\a.txt`\n   Du siehst: „x“\n",
             "„C:\\daten\\a.txt“ liegt außerhalb der Kopie, in der es das Programm startet")):
        assert handprobe.probiere(tmp_path, schritte) == (grund, [])
    _projekt(tmp_path, **{"src/kisten.ps1": KOPF + "while ($true) { $null = 1 }\n"})
    monkeypatch.setattr(handprobe, "FRIST_S", 1)
    assert handprobe.probiere(tmp_path, START)[0] == "der Code lief länger als 1 s"
    ohne_ende = "1. Los.\n   ```\n   pwsh -NoProfile -Command \"while ($true) { }\"\n   ```\n   Du siehst: „x“\n"
    assert handprobe.probiere(tmp_path, ohne_ende)[0] == "der Befehl lief länger als 1 s"
    monkeypatch.setattr(pwshteile.shutil, "which", lambda *_: None)
    pwshteile._pruefer.cache_clear()
    assert handprobe.probiere(tmp_path, START + "\n")[0] == "PowerShell 7 fehlt: pwsh ist nicht im PATH"


def test_alle_laeufe_zusammen_enden_bevor_cline_abbricht():
    """Cline beendet einen Befehl nach 30 Sekunden; davor und danach arbeitet handabnahme selbst noch."""
    assert handprobe.FRIST_S <= 15


# --- (4) handabnahme und stand ----------------------------------------------------------------------------------------

def _mit_schritten(repo, schritte, capsys):
    ziel = Path(repo) / handabnahme.datei(1)
    if not ziel.exists():
        _projekt(repo)
        _kaskade(repo, 1)
        assert handabnahme.main([], repo) == 0
    text = handabnahme.vorlage({"n": 1, "umfasst": [1]}).replace("## Schritte\n", f"## Schritte\n\n{schritte}")
    ziel.write_text(text, encoding="utf-8")
    capsys.readouterr()
    assert handabnahme.main([], repo) == 0
    return capsys.readouterr().out


def test_die_vorgaben_nennen_die_beiden_zeilen(tmp_path):
    satz = handabnahme.seite(_projekt(tmp_path))
    assert "Du tippst: `1`, `Milch`, `3`\n" in satz and "Du siehst: „Gespeichert.“\n" in satz
    (tmp_path / "src/kisten.ps1").unlink()
    ohne = handabnahme.seite(tmp_path)
    assert "Ein Programm zum Starten gibt es noch nicht" in ohne and "entfällt „Du tippst“" in ohne


@PWSH
def test_handabnahme_sagt_wo_etwas_anderes_dasteht(git_repo, capsys):
    aus = _mit_schritten(git_repo, GUT.replace("`4 8`", "`4 16`"), capsys)
    assert "An diesen Stellen steht etwas anderes da, als du versprichst:\n- Schritt 3: nach `2` steht „4 16“" in aus, aus
    assert handabnahme.ANDERS in aus and "schlag als A den Frank-Fix vor; er kommt vor der Handabnahme" in aus
    assert "Schreib ihm genau" not in aus and "So gehst du vor" not in aus, "erst stimmen die Schritte"
    aus = _mit_schritten(git_repo, GUT, capsys)
    assert ("Die Schritte passen (Kit-BL-504). Das Kit hat sie eben in einer Kopie selbst durchgespielt, und alles "
            "steht da (Kit-BL-752).") in aus, aus
    assert "3. Schreib ihm genau diese Nachricht." in aus


@PWSH
def test_handabnahme_sagt_warum_es_nicht_ging(git_repo, capsys):
    _schreibe(git_repo, "src/logik/mehr.ps1", "function Invoke-Mehr { Start-Process notepad }\n")
    aus = _mit_schritten(git_repo, GUT, capsys)
    assert ("Selbst durchgespielt hat das Kit sie nicht (das Programm benutzt Start-Process): Prüf jeden Text darin noch "
            "einmal am Code, an einem Test oder am Auftrag, nie im Kopf (Kit-BL-752).") in aus, aus
    assert "3. Schreib ihm genau diese Nachricht." in aus


def test_ohne_die_zeilen_ist_es_noch_keine_handabnahme(git_repo, capsys):
    schritte = "1. `pwsh src/kisten.ps1` starten, es zeigt das Menü.\n2. Eine Zahl eintippen.\n"
    aus = _mit_schritten(git_repo, schritte, capsys)
    assert "Die Schritte sind noch keine Handabnahme: Schritt 1 sagt nicht was er dann sieht, wörtlich" in aus, aus
    assert "Schritt 2 sagt nicht was er tippt und was er dann sieht" in aus and "1. Schreib höchstens 5 Schritte" in aus


FIX = ("Gemeldet: Die Summe stimmt nicht.\n### Die Summe\n- **Schweregrad**: hoch\n- **Reproschritte**:\n  1. x\n"
       "- **Erwartung**: Zusicherung \"Summe\": 5\n- **Realität**: 4\n- **Ort des Fixes**: `src/werkzeug.sh`\n")


def test_ein_bestellter_fix_kommt_vor_der_handabnahme(git_repo, capsys):
    _kaskade(git_repo, 1)
    assert _schritt(_stand(git_repo, capsys)).startswith("Schritt 5: die Handabnahme nach Kaskade 1.")
    _schreibe(git_repo, "plans/frankfix.md", FIX)
    _commit(git_repo, "docs(plan): Frank-Fix")
    assert _schritt(_stand(git_repo, capsys)).startswith("Frank-Fix (Kit-BL-552): Frank behebt, was in plans/frankfix.md")
    # auch, wenn der Auftrag der nächsten schon daliegt und auf die Handabnahme wartet
    _schreibe(git_repo, "plans/team-kaskade-2-mehr/auftrag.md",
              "**Plan:** Kaskade 2 — Mehr\n**Typ:** Bau\n**Auftrag:** Mehr.\n**Vorbild:** keins\n---\n## Lage\n\nNeu.\n")
    _commit(git_repo, "docs(plan): Auftrag Kaskade 2")
    assert _schritt(_stand(git_repo, capsys)).startswith("Frank-Fix (Kit-BL-552): Frank behebt, was in plans/frankfix.md")
    (git_repo / "plans/frankfix.md").unlink()
    _commit(git_repo, "docs(plan): Fix erledigt")
    assert _schritt(_stand(git_repo, capsys)).startswith("Schritt 5 von Kaskade 1 fehlt noch: die Handabnahme.")


def test_ohne_einen_fix_draengt_sich_nichts_vor(git_repo):
    hand = {"n": 1, "noetig": True}
    fertig, auftrag = {"auftrag": True, "plan": True, "doc": True}, {"auftrag": True, "plan": False, "doc": False}
    assert stand.frankfix_lage(git_repo, 1, fertig, True, hand, None) == (False, False, False)
    assert stand.frankfix_lage(git_repo, 2, auftrag, False, hand, True) == (False, False, False)
    assert stand.frankfix_lage(git_repo, 1, fertig, True, {**hand, "noetig": False}, None)[2] is True


# --- (5) die Regeln für alle Sprachen ----------------------------------------------------------------------------------

def test_kein_ergebnis_aus_dem_kopf(git_repo, capsys):
    _kaskade(git_repo, 1)  # ein Programm in Bash
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert ("Rechnet das Programm etwas aus, nimmst du Eingabe und Ergebnis zusammen aus einem Test oder dem Auftrag, nie aus "
            "dem Kopf (Kit-BL-752).") in aus, aus
    assert "Du tippst" not in aus, "die beiden Zeilen verlangt das Kit nur, wo es sie durchspielt"


@pytest.mark.skipif(not (KIT / "bootstrap" / "consultant.md").is_file(), reason="consultant.md liegt nur im Kit")
def test_der_auftrag_zeigt_ein_beispiel_je_rechnung():
    briefing = " ".join((KIT / "bootstrap" / "consultant.md").read_text(encoding="utf-8").split())
    auftrag = briefing.split("## Schritt 1: der Auftrag", 1)[1].split("## Selbst fahren", 1)[0]
    assert "steht zu jeder solchen Zusage ein Beispiel" in auftrag and "bevor du den Auftrag schreibst" in auftrag
    fix = briefing.split("## Frank-Fix: ein Fehler ohne Kaskade", 1)[1]
    assert "dann nennt `stand` den Lauf, auch vor einer Handabnahme," in fix
