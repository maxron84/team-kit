"""Skizze H, Welle S111 (Kit-BL-387): Die Werkbank baut Programme in PowerShell — der Stack, Plan, Bau, Testschreiber,
Prüfrollen, Diagramm und Handabnahme.

DER ANLASS
    Der Owner am 2026-12-28 nach der Überarbeitung des ganzen Kits: PowerShell kommt als Nächstes, dann ein Lernprogramm
    für Wahrheitstabellen. Der Weg ist der von JavaScript, PHP und Flutter: Das Produkt ist PowerShell unter src/, die
    Tests bleiben pytest und rufen es über die Brücke (pwsh/pwshbruecke.py).

WAS HIER GEPRUEFT WIRD
    (1) Die Tabelle der Sprachen trägt pwsh.
    (2) Plan: Vorgaben, Ordner und Form einer Stufe, das Programm als Ganzes, die Übersicht des Codes, eine Datei, die
        erst später kommt, die Mindestqualität vor dem Commit.
    (3) Selbstprüfung, Testschreiber, Bauauftrag, Aushärtung, Aufrufe über Dateien hinweg.
    (4) Bau: eine Stufe grün, ein Syntaxfehler, eine Änderung außerhalb, ohne Brücke.
    (5) Frank, Harry und Marv, Axel, Dienstfelder, Doppel und das Diagramm lesen PowerShell.
    (6) Handabnahme: Das Programm startet mit pwsh; ohne Programm ruft ein Befehl eine Funktion. Das Interview schreibt
        den Stack.
Die Brücke, die Teile einer Datei und die Mindestqualität haben ihre eigenen Testdateien (test_bl387_s110_*.py).
"""
import ast
import json
import re
import shutil
from pathlib import Path

import pytest

import abnahmetest
import aufbau_sprachen
import aufrufe
import aushaertung
import axel
import bau
import bauauftrag
import bausteine
import brueckennamen
import dienstfelder
import doppel
import frank
import guete
import handabnahme
import interview
import kitpfade
import lmzeiten
import planer
import pwshteile
import selbstpruefung
import sweep
import wege
from attrappe_server import Attrappe
from test_bau import PLAN, Umg, _commit, _schreibe, antwort_strom, eigen

WERKBANK = Path(bau.__file__).resolve().parent
PS = wege.SPRACHEN["pwsh"]
L, D, M, P = "src/logik/einkauf.ps1", "src/daten/speicher.ps1", "src/oberflaeche/menue.ps1", "src/einkauf.ps1"
PWSH = pytest.mark.skipif(shutil.which("pwsh") is None, reason="pwsh fehlt")
KOPF = "Set-StrictMode -Version Latest\n$ErrorActionPreference = 'Stop'\n"

DATEIEN = {
    L: f"""# Der Einkaufszettel: Regeln ohne Bildschirm und ohne Dateien
{KOPF}
$HOECHSTENS = 99

# Legt einen Posten auf den Zettel und liefert den neuen Zettel.
function Add-Posten {{
    param(
        [AllowEmptyCollection()][object[]]$Zettel,
        [Parameter(Mandatory)][AllowEmptyString()][string]$Name,
        [int]$Menge = 1
    )
    if ($Name.Trim() -eq '') {{ throw [System.ArgumentException]::new('Der Name fehlt.') }}
    if ($Menge -gt $HOECHSTENS) {{ throw [System.ArgumentException]::new("Zu viel: $Menge") }}
    return @($Zettel) + [pscustomobject]@{{ Name = $Name.Trim(); Menge = $Menge }}
}}

# Zählt die Posten.
function Get-Anzahl {{
    param([AllowEmptyCollection()][object[]]$Zettel)
    return @($Zettel).Count
}}
""",
    D: f"""# Der Zettel als Datei
{KOPF}
# Liest den Zettel; leer, wenn es noch keinen gibt.
function Read-Zettel {{
    param([Parameter(Mandatory)][string]$Pfad)
    if (-not (Test-Path -LiteralPath $Pfad)) {{ return @() }}
    return @(Get-Content -LiteralPath $Pfad -Raw | ConvertFrom-Json)
}}

function Save-Zettel {{
    param([Parameter(Mandatory)][string]$Pfad, [AllowEmptyCollection()][object[]]$Zettel)
    ConvertTo-Json -InputObject @($Zettel) -Depth 10 | Set-Content -LiteralPath $Pfad -Encoding utf8NoBOM
}}
""",
    M: f"""# Das Menü
{KOPF}
. "$PSScriptRoot/../logik/einkauf.ps1"
. "$PSScriptRoot/../daten/speicher.ps1"

# Fragt nach Posten, bis jemand ende eintippt.
function Start-Menue {{
    param([Parameter(Mandatory)][string]$Pfad)
    $zettel = @(Read-Zettel -Pfad $Pfad)
    while ($true) {{
        $name = Read-Host 'Neuer Posten'
        if ($name -eq 'ende') {{
            Write-Host 'Bis bald!'
            return
        }}
        try {{
            $zettel = @(Add-Posten -Zettel $zettel -Name $name)
            Save-Zettel -Pfad $Pfad -Zettel $zettel
            Write-Host "$(Get-Anzahl -Zettel $zettel) auf dem Zettel"
        }}
        catch [System.ArgumentException] {{ Write-Host $_.Exception.Message }}
    }}
}}
""",
    P: f"""# Der Einkaufszettel im Terminal
param([string]$Pfad = (Join-Path $HOME 'einkauf.json'))
{KOPF}
. "$PSScriptRoot/oberflaeche/menue.ps1"

if ($MyInvocation.InvocationName -ne '.') {{
    Start-Menue -Pfad $Pfad
}}
""",
}


def _toml(wurzel, stack="pwsh"):
    _schreibe(wurzel, "werkbank.toml", f'[techstack]\nstack = "{stack}"\n')


def _projekt(wurzel, namen=tuple(DATEIEN), **anders):
    """Das Programm Einkauf mit der Brücke; anders ersetzt oder ergänzt Dateien."""
    for name, text in {**{n: DATEIEN[n] for n in namen}, **anders}.items():
        _schreibe(wurzel, name, text)
    for name in pwshteile.BRUECKE:
        _schreibe(wurzel, f"tests/{name}", (WERKBANK / "pwsh" / name).read_bytes())
    _toml(wurzel)


# --- (1) die Tabelle ------------------------------------------------------------------------------------------------

def test_stack_und_tabelle(tmp_path):
    _toml(tmp_path)
    assert wege.stack(tmp_path) == "pwsh" and wege.sprache("pwsh") is PS
    assert (PS.endung, PS.zaun, PS.projekt, PS.guete) == (".ps1", "powershell", "PowerShell", ("pwshguete",))
    assert guete.EIGENE["pwshguete"].name == "pwshguete.py" and "pwshguete" in guete.MIT_NACHBARN
    assert wege.sprache_aus_dateien([L]) is PS and wege.zaun(P) == "powershell"
    assert wege.funktionen(PS, DATEIEN[L]) == ["HOECHSTENS", "Add-Posten", "Get-Anzahl"]
    assert bausteine.mit_pytest("pwsh"), "die Tests bleiben pytest"
    assert brueckennamen.BRUECKEN["pwshbruecke"] == "pwsh"


# --- (2) der Plan ---------------------------------------------------------------------------------------------------

def test_die_vorgaben_fuer_powershell():
    v = planer.vorgaben(PS)
    assert v["schnitt"] is planer.SCHNITT_PWSH and v["vorlage"] is planer.VORLAGE_PWSH
    assert "eines PowerShell-Projekts" in v["fokus"] and "<modul>.programm" in v["fokus"]
    assert "Codeblock powershell;" in v["runde"] and "pwsh" not in v["runde"].split("Der Test ruft")[0]
    for teil in ("src/logik/<name>.ps1", "src/daten/<name>.ps1", "src/oberflaeche/<name>.ps1",
                 "das Programm ist eine eigene Stufe", "Erst logik/ und daten/, dann oberflaeche/"):
        assert teil in planer.SCHNITT_PWSH, teil
    for teil in (pwshteile.WAECHTER, "$null = $liste.Add($x)", "[int]::TryParse(", "-Encoding utf8NoBOM", "utf8NoBOM",
                 "[System.ArgumentException]::new(", "[datetime]$Heute = (Get-Date).Date", "`„$name`“",
                 "Read-Host 'Name' zeigt „Name:“"):
        assert teil in planer.VORLAGE_PWSH, teil
    assert "Python" not in "".join(v[k] for k in ("schnitt", "vorlage", "fokus", "runde", "runde_frueher"))


SCHNITT_GUT = f"""## Stufe 1 — Die Menge
aendern: {L}
funktion: Add-Posten, $HOECHSTENS
inhalt: Ein Posten kennt seine Menge.

## Stufe 2 — Die Summe
neu: src/logik/summe.ps1
inhalt: Get-Summe zählt die Mengen.

## Stufe 3 — Das Programm
aendern: {P}
funktion: Start-Menue
inhalt: Es zeigt am Ende die Summe.
"""


def test_der_schnitt_eines_programms(tmp_path):
    _projekt(tmp_path)
    stufen = planer.schnitt_lesen(SCHNITT_GUT, tmp_path, sprache=PS)
    assert [(s["datei"], s["neu"], s["funktionen"]) for s in stufen] == [
        (L, False, ["Add-Posten", "HOECHSTENS"]), ("src/logik/summe.ps1", True, []), (P, False, [])], \
        "das Programm schreibt die Stufe ganz, ohne funktion"
    for kopf, satz in (("neu: src/logik/teil/summe.ps1", "Funktionen ohne Bildschirm und ohne Dateien gehören nach"),
                       ("neu: src/hilfe/summe.ps1", "das Programm, das er startet, direkt nach src/"),
                       ("neu: src/logik/summe.psm1", "ein Modul (.psm1, .psd1) braucht das Projekt nicht"),
                       ("aendern: src/speicher.ps1", f"die Datei gibt es nicht; sie liegt unter {D}"),
                       ("aendern: src/logik/speicher.ps1\nfunktion: Read-Zettel", f"sie liegt unter {D}"),
                       (f"aendern: {L}", "funktion"), (f"neu: {L}", "die Datei gibt es schon"),
                       ("neu: tests/test_summe.py", "tests/test_summe.py")):
        with pytest.raises(planer.NichtInForm) as e:
            planer.schnitt_lesen(f"## Stufe 1 — Falsch\n{kopf}\ninhalt: x\n", tmp_path, sprache=PS)
        assert satz in str(e.value), (kopf, str(e.value))


def test_dateien_im_auftrag(tmp_path):
    _projekt(tmp_path)
    auftrag = "plans/team-kaskade-2-summe/auftrag.md"
    _schreibe(tmp_path, auftrag, "Plan: Kaskade 2 — Summe\nTyp: feature\nAuftrag: x\nVorbild: keins\n\n---\n\n"
                                 f"## Lage\n\n- `{L}` und `{P}` gibt es, `src/logik/summe.ps1` nicht.\n")
    assert planer.auftrag_lesen(tmp_path, auftrag)["dateien"] == [L, P]


def _vorlage(code, datei, neu=False, zaun="powershell"):
    text = f"**Umsetzung:** baut es. Alles andere bleibt, wie es ist.\n\n```{zaun}\n{code}```\n"
    return planer.vorlage_lesen(text, neu, planer._fuer(PS, {"datei": datei, "neu": neu}))


@PWSH
def test_die_form_einer_vorlage():
    for name in DATEIEN:
        assert _vorlage(DATEIEN[name], name, True), name
    assert "```powershell\n" in _vorlage("function Get-Zwei { return 2 }\n", L, zaun="pwsh"), "das Kit richtet den Zaun"
    ohne = P and DATEIEN[P].replace(f"{pwshteile.WAECHTER}\n", "").replace("$Pfad\n}\n", "$Pfad\n")
    assert _vorlage(ohne, P, True), "ein Programm ohne eigene Funktionen darf auch so aussehen"
    for code, datei, satz in (
            ("function Get-Zwei {\n    return (2\n}\n", L, "der Code ist kein PowerShell: Zeile 2: "),
            ("function Get-Zwei { return 2 }\nWrite-Host 'x'\n", L, "beim Laden tut sie nichts. Hier steht auch: Write-Host"),
            (DATEIEN[P], M, "beim Laden tut sie nichts"),
            (ohne.replace("Start-Menue", "function Start-Eins { }\n\nStart-Menue", 1), P, "steht im Wächter, genau so: if ("),
            ("\n", L, "der Codeblock ist leer")):
        with pytest.raises(planer.NichtInForm) as e:
            _vorlage(code, datei)
        assert satz in str(e.value), (datei, code, str(e.value))
    with pytest.raises(planer.NichtInForm, match="der Codeblock ist python, nicht powershell"):
        _vorlage("x = 1\n", L, zaun="python")


def test_die_namen_einer_vorlage():
    zaun = "**Umsetzung:** x\n\n```powershell\n{}```\n"
    assert planer.zaun_namen(zaun.format(DATEIEN[L]), PS) == ["HOECHSTENS", "Add-Posten", "Get-Anzahl"]
    assert planer.zaun_namen(zaun.format(DATEIEN[P]), PS) == [], "ein Programm ist ein Ganzes"


def test_die_uebersicht_nennt_was_der_naechste_schritt_braucht(tmp_path):
    _projekt(tmp_path)
    assert planer._datei_zeilen(tmp_path / L, L, PS) == [
        f"{L}: Der Einkaufszettel: Regeln ohne Bildschirm und ohne Dateien", "  $HOECHSTENS",
        "  Add-Posten([AllowEmptyCollection()][object[]]$Zettel, [Parameter(Mandatory)][AllowEmptyString()][string]$Name, "
        "[int]$Menge = 1)", "  Get-Anzahl([AllowEmptyCollection()][object[]]$Zettel)"]
    assert planer._datei_zeilen(tmp_path / P, P, PS) == [
        f"{P}: das Programm, als Ganzes (Der Einkaufszettel im Terminal), "
        "param([string]$Pfad = (Join-Path $HOME 'einkauf.json'))"]


def test_der_stand_vor_einer_stufe_und_was_die_kaskade_nicht_anfasst(tmp_path):
    _projekt(tmp_path)
    schnitt = [{"nr": n, "datei": d, "neu": False, "funktionen": ["get-anzahl"]} for n, d in ((1, L), (2, M), (3, L))]
    texte = [f"**Umsetzung:** x\n\n```powershell\n{code}```\n" for code in
             ("function Get-Anzahl {\n    param([object[]]$Zettel)\n    return 7\n}\n", "function X {\n")]
    stand = planer.stand_vor(tmp_path, schnitt, texte, 3)
    assert list(stand) == [L], "eine Vorlage, die sich nicht einsetzen lässt, fällt weg"
    assert "return 7" in stand[L] and "function Add-Posten" in stand[L] and "@($Zettel).Count" not in stand[L]
    codes = planer.unberuehrter_code(tmp_path, schnitt[:1], PS)
    assert any("Der Name fehlt." in c for c in codes), "Add-Posten bleibt, wie es ist"
    assert not any("function Get-Anzahl" in c for c in codes), "Get-Anzahl ist dran, groß und klein ist dasselbe"


def test_eine_datei_die_erst_spaeter_kommt(tmp_path):
    """Lädt der Code einer Stufe eine Datei, die erst eine spätere anlegt, ist nach dieser Stufe alles rot."""
    _projekt(tmp_path, (L, D))
    schnitt = [{"nr": 1, "datei": M, "neu": True, "funktionen": []},
               {"nr": 2, "datei": "src/logik/summe.ps1", "neu": True, "funktionen": []}]
    dazu = DATEIEN[M].replace("speicher.ps1\"\n", "speicher.ps1\"\n. \"$PSScriptRoot/../logik/summe.ps1\"\n")
    text = "**Umsetzung:** x\n\n```powershell\n{}```\n"
    planer.nur_was_da_ist(tmp_path, schnitt, schnitt[0], text.format(DATEIEN[M]))
    with pytest.raises(planer.NichtInForm, match="src/logik/summe.ps1"):
        planer.nur_was_da_ist(tmp_path, schnitt, schnitt[0], text.format(dazu))


@PWSH
def test_plan_prueft_den_code_mit_dem_projekt(git_repo):
    """Einen Schalter, den Add-Posten nicht kennt, merkt PowerShell erst, wenn die Zeile läuft; plan sagt es vorher."""
    _projekt(git_repo)
    _commit(git_repo, "programm")
    schnitt = [{"nr": 1, "datei": L, "neu": False}, {"nr": 2, "datei": M, "neu": False}]
    eins = ("**Umsetzung:** x\n\n```powershell\nfunction Get-Summe {\n    param([object[]]$Zettel)\n"
            "    return @($Zettel).Count\n}\n```\n")

    def zwei(ruf):
        return f"**Umsetzung:** x\n\n```powershell\nfunction Show-Summe {{\n    Write-Host \"$({ruf})\"\n}}\n```\n"

    assert planer.mit_tabellen(git_repo, {"sprache": PS}, schnitt, [eins], schnitt[1], zwei("Get-Summe -Zettel @()"))
    with pytest.raises(planer.NichtInForm) as e:
        planer.mit_guete(git_repo, {"sprache": PS}, schnitt, [eins], schnitt[1], zwei("Get-Summe -Liste @()"))
    assert "PWSH04" in str(e.value) and "Get-Summe kennt -Liste nicht" in str(e.value), str(e.value)
    assert "Get-Summe" not in (git_repo / L).read_text(encoding="utf-8"), "geprüft wird in einer Kopie"


# --- (3) Selbstprüfung, Testschreiber, Bauauftrag, Aushärtung, Aufrufe ------------------------------------------------

def test_die_selbstpruefung_setzt_powershell_ein(tmp_path):
    _projekt(tmp_path)
    code, neu = "function Get-Anzahl { return 7 }\n", "function Get-Zwei { return 2 }\n"
    assert selbstpruefung._vorlagen_einsetzen(tmp_path, [(L, code, False), ("src/logik/zwei.ps1", neu, True)]) is None
    text = (tmp_path / L).read_text(encoding="utf-8")
    assert "return 7" in text and "function Add-Posten" in text and "@($Zettel).Count" not in text
    assert (tmp_path / "src/logik/zwei.ps1").read_text(encoding="utf-8") == neu
    satz = selbstpruefung._vorlagen_einsetzen(tmp_path, [(L, "function F {\n", False)])
    assert satz is None or satz.startswith(f"{L}: Vorlage nicht einsetzbar"), satz
    assert selbstpruefung._zeichenketten("$t = \"Rang $i. $($s.Name)!\"", "pwsh") == ["Rang ", ". ", "!"]
    assert selbstpruefung.muster("$t = \"Rang $i. $($s.Name)!\"", "pwsh") == ["Rang <>. <>!"]


def test_eine_frage_steht_im_code_ohne_ihren_doppelpunkt():
    """In der ersten Kaskade verlangte der Auftrag die Frage „Name:“, und plan nahm nur Read-Host 'Name:' an. Im
    Fenster stand dann „Name::“, denn den Doppelpunkt setzt PowerShell selbst."""
    stuecke = [("zitat", "Name:"), ("zitat", "Geburtsdatum (TT.MM.JJJJ):"), ("zitat", "Menge von {name}:")]
    code = ("$a = Read-Host 'Name'\n$b = (Read-Host 'Geburtsdatum (TT.MM.JJJJ)').Trim()\n"
            "$c = Read-Host \"Menge von $name\"\n")
    assert selbstpruefung.fehlende(stuecke, [code], "pwsh") == []
    assert [s for _, s, _ in selbstpruefung.fehlende(stuecke, ["Write-Host 'Name'\n"], "pwsh")] == [
        s for _, s in stuecke], "nur Read-Host setzt ihn"
    ohne = "Ist es eine Frage von Read-Host, steht sie dort ohne den Doppelpunkt: Den setzt PowerShell."
    satz = planer.wortlaut_fehler("Name:", "$a = Read-Host 'Nahme'\n", PS)
    assert "deine Zeichenkette „Nahme:“" in satz and satz.endswith(ohne)
    assert ohne not in planer.wortlaut_fehler("Name", "$a = Read-Host 'Nahme'\n", PS)
    assert ohne not in planer.wortlaut_fehler("Name:", "a = input('Nahme')\n")


def _auftrag(aendern=(), neu=(), aufgabe=""):
    return type("A", (), {"aendern": list(aendern), "neu": list(neu), "aufgabe": aufgabe, "funktionen": [],
                          "abnahme": [], "bestand": []})()


def test_der_testschreiber_in_powershell(tmp_path):
    _projekt(tmp_path)
    vorlage = abnahmetest.vorlage_fuer(tmp_path)
    assert vorlage is abnahmetest.AUFTRAG_TEST_PWSH and "in einem PowerShell-Projekt" in vorlage
    assert abnahmetest.gelesene_pwsh(tmp_path, _auftrag([P])) == [M, L, D] or set(
        abnahmetest.gelesene_pwsh(tmp_path, _auftrag([P]))) == {M, L, D}, "was das Programm lädt, liest er mit"
    code = "```powershell\n. \"$PSScriptRoot/../logik/einkauf.ps1\"\n```\n"
    assert abnahmetest.gelesene_pwsh(tmp_path, _auftrag(neu=["src/oberflaeche/x.ps1"], aufgabe=code)) == [L]


def test_was_die_regeln_nennen_gibt_es_in_der_bruecke():
    """Nennt der Auftrag etwas, das die Brücke nicht hat, scheitert jeder Test des Modells daran."""
    bruecke = ast.parse((WERKBANK / "pwsh/pwshbruecke.py").read_text(encoding="utf-8"))
    oben = {k.name for k in bruecke.body if isinstance(k, (ast.FunctionDef, ast.ClassDef))}
    felder = {k.name: {f.target.id if isinstance(f, ast.AnnAssign) else f.name for f in k.body
                       if isinstance(f, (ast.AnnAssign, ast.FunctionDef))} for k in bruecke.body
              if isinstance(k, ast.ClassDef)}
    regeln = abnahmetest.REGELN_PWSH
    (geladen,) = re.findall(r"from pwshbruecke import ([\w, ]+)\.", regeln)
    assert set(geladen.split(", ")) == {"PwshFehler", "bediene", "liste", "objekt", "rufe", "starte"} <= oben
    genannt = set(re.findall(r"\blauf\.(\w+)", regeln))
    assert genannt <= felder["Lauf"] | felder["Prozess"]
    assert {"ausgabe", "wert", "code", "fehler", "rot", "farbe"} <= genannt


def test_der_reproducer_folgt_denselben_regeln():
    text = frank.testschreiber([L])
    assert text is frank.TESTSCHREIBER_PWSH and abnahmetest.REGELN_PWSH in text
    assert "eines PowerShell-Projekts" in text and "LM Studio" not in text and "Python-Projekt" not in text


def test_der_bauauftrag_in_powershell(tmp_path):
    _projekt(tmp_path)
    _schreibe(tmp_path, PLAN, f"# Plan\n\n## Stufe 1 — x\n\nbaut es.\n\n```bauauftrag\naendern: {L}\n"
                              "funktion: Get-Anzahl\nabnahme: tests/test_x.py\n```\n")
    auftrag = bauauftrag.lies(tmp_path, PLAN, 1, "pwsh")
    inhalte = {L: DATEIEN[L], "tests/test_x.py": "def test_x():\n    pass\n"}
    text = bauauftrag.baue(auftrag, inhalte, "1 failed", "pwsh")
    assert text.count(bauauftrag.REGEL_PWSH) == 1 and "PowerShell-Projekt" in text and "Python-Projekt" not in text
    assert f"--- {L} (" in text and "```powershell\n" in text
    assert bauauftrag.REGEL_PWSH not in bauauftrag.baue(auftrag, inhalte, "1 failed", "js"), "nur in PowerShell"


def test_die_aushaertung_kennt_die_teile(tmp_path):
    _projekt(tmp_path)

    def plan(funktion, code="", datei=L):
        _schreibe(tmp_path, PLAN, f"# Plan\n\n## Stufe 1 — x\n\nbaut es.\n\n{code}```bauauftrag\naendern: {datei}\n"
                                  f"{funktion}abnahme: tests/test_x.py\n```\n")
        return aushaertung.funktion_pruefen(tmp_path, PLAN)

    assert plan("funktion: get-anzahl\nfunktion: HOECHSTENS\n") == ([], []), "groß und klein ist dasselbe"
    fehler, _ = plan("funktion: Get-Summe\n")
    assert fehler and "Get-Summe" in fehler[0]
    assert plan("funktion: Get-Summe\n", "```powershell\nfunction Get-Summe { }\n```\n\n") == ([], [])
    _, hinweise = plan("")
    assert hinweise == [f"Stufe 1: ändert {L} ohne Zeile funktion (kein Zaun, keine Teile)"]
    assert plan("", datei=P) == ([], []), "das Programm schreibt die Stufe ganz"


def test_was_andere_dateien_von_einer_funktion_erwarten(tmp_path):
    _projekt(tmp_path)
    kopf = aufrufe.koepfe(PS, DATEIEN[L])
    assert list(kopf) == ["Add-Posten", "Get-Anzahl"]
    assert kopf["Add-Posten"][1:] == ["[Parameter(Mandatory)][AllowEmptyString()][string]$Name", "[int]$Menge = 1"]
    assert aufrufe.koepfe(PS, "function F([string]$A, [int]$B = 2) { }\nfunction G { return 1 }\n") == {
        "F": ["[string]$A", "[int]$B = 2"], "G": []}
    alt = ["[Parameter(Mandatory)][string]$Name", "[int]$Menge = 1"]
    for neu, schlimm in ((alt, False), ([*alt, "[string]$Einheit"], False), ([alt[0].lower(), alt[1]], False),
                         ([*alt, "[Parameter(Mandatory)][string]$Einheit"], True), (alt[:1], True),
                         ([alt[1], alt[0]], True)):  # rufe(datei, "Add-Posten", [], "Milch") zählt die Stellen
        assert bool(aufrufe.unvertraeglich(PS, alt, neu)) is schlimm, neu
    zeilen = DATEIEN[M].split("\n")
    treffer = aufrufe.stellen(tmp_path, PS, L, ["get-anzahl", "Add-Posten"])
    assert [(d, zeilen[z - 1].strip()) for d, z, _ in treffer] == [(M, t) for _, _, t in treffer] and len(treffer) == 2
    assert aufrufe.nutzer(tmp_path, PS, L, "Add-Posten") == [M] and aufrufe.nutzer(tmp_path, PS, M, "Start-Menue") == [P]


# --- (4) der Bau ----------------------------------------------------------------------------------------------------

STUFE = (f"# Plan\n\n## Stufe 1 — Die Summe\n\nGet-Summe zählt alles.\n\n```bauauftrag\naendern: {L}\n"
         "funktion: Get-Summe\nabnahme: tests/test_summe.py\n```\n")
TEST_SUMME = f"""from pwshbruecke import bediene, rufe


def test_summe():
    assert rufe('{L}', 'Get-Summe', [{{'Name': 'Milch', 'Menge': 2}}, {{'Name': 'Brot', 'Menge': 1}}]) == 3


def test_das_menue_laeuft_noch(tmp_path):
    lauf = bediene('{M}', 'Start-Menue', str(tmp_path / 'z.json'), eingabe=['Milch', 'ende'])
    assert '1 auf dem Zettel' in lauf.ausgabe
"""
FALSCH = "function Get-Summe {\n    param([AllowEmptyCollection()][object[]]$Zettel)\n    return @($Zettel).Count\n}\n"
GUT = ("function Get-Summe {\n    param([AllowEmptyCollection()][object[]]$Zettel)\n    $summe = 0\n"
       "    foreach ($p in $Zettel) { $summe += $p.Menge }\n    return $summe\n}\n")


def _antwort(alt, neu):
    return f"datei: {L}\n<<<<<<< SEARCH\n{alt}=======\n{neu}>>>>>>> REPLACE\n"


def _repo(git_repo, **dateien):
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _projekt(git_repo, **{L: DATEIEN[L] + "\n" + FALSCH, **dateien})
    _schreibe(git_repo, PLAN, STUFE)
    _schreibe(git_repo, "plans/plan/stufe-1/tests/test_summe.py", TEST_SUMME)
    _commit(git_repo, "programm in powershell")
    return git_repo


@PWSH
def test_bau_baut_eine_stufe_in_powershell(tmp_path, git_repo):
    repo = _repo(git_repo)
    with eigen(_antwort(FALSCH, GUT)) as a:
        r = Umg(tmp_path, repo).starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr[-2500:]
    assert "$summe += $p.Menge" in (repo / L).read_text(encoding="utf-8")
    (anfrage,) = a.anfragen
    text = json.dumps(anfrage["koerper"], ensure_ascii=False)
    assert "PowerShell-Projekt" in text and "In PowerShell beginnt jede Datei" in text and "Python-Projekt" not in text


@PWSH
@pytest.mark.parametrize("neu, satz", [
    (GUT.replace("return $summe", "return ($summe"), "Syntax: PowerShell " + L + ": "),
    (GUT.replace("return $summe", "return Get-Nichts"), "PWSH03"),
    (GUT + ">>>>>>> REPLACE\n<<<<<<< SEARCH\n$HOECHSTENS = 99\n=======\n$HOECHSTENS = 7\n",
     f"geändert außerhalb von funktion: Get-Summe (in {L})")], ids=["syntax", "guete", "ausserhalb"])
def test_was_nicht_passt_faellt_vor_den_tests_auf(tmp_path, git_repo, neu, satz):
    umg = Umg(tmp_path, _repo(git_repo))
    vorher = umg.zustand_repo()
    with Attrappe("drehbuch", drehbuch=[antwort_strom(_antwort(FALSCH, neu))] * bau.VERSUCHE) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6 and satz in r.stderr, r.stderr[-2500:]
    assert umg.zustand_repo() == vorher


def test_ohne_bruecke_lehnt_bau_ab(tmp_path, git_repo):
    repo = _repo(git_repo)
    (repo / "tests" / pwshteile.BRUECKE[1]).unlink()
    _commit(repo, "ohne Brücke")
    with eigen("") as a:
        r = Umg(tmp_path, repo).starte(a.url, PLAN, 1)
    assert r.returncode == bau.EXIT_ABGELEHNT and "bau: abgelehnt: im Projekt in PowerShell fehlt" in r.stderr, \
        r.stderr[-1500:]
    assert not a.anfragen


# --- (5) die Prüfrollen und das Diagramm ----------------------------------------------------------------------------

def test_frank_harry_marv_und_axel_lesen_powershell(tmp_path):
    _projekt(tmp_path)
    assert [name for name, _, _ in sweep._knoten(L, DATEIEN[L])] == ["HOECHSTENS", "Add-Posten", "Get-Anzahl"]
    assert sweep.SPRACHFAKTEN["pwsh"], "jeden Satz belegt test_bl638"
    for name in ("einkauf.Add-Posten", "Add-Posten", "add-posten -Name ''"):
        fund = {"block": f"### HM-1 — x\n- **Erwartung**: `{name}` wirft bei leerem Namen\n"}
        code = frank.code_aus_erwartung(tmp_path, fund, set())
        assert code.count(f"--- {L}: Add-Posten ---") == 1 and "```powershell" in code, name
        assert not frank.code_aus_erwartung(tmp_path, fund, {L}), "die Datei steht schon ganz im Auftrag"
    fund = {"block": "### HM-2 — x\n- **Realität**: wirft `ArgumentException`\n"}
    zeile = next(i for i, z in enumerate(DATEIEN[L].split("\n"), 1) if "Der Name fehlt." in z)
    assert f"{L}:{zeile}: " in frank.raise_zeilen(tmp_path, fund)
    test = (f"from pwshbruecke import bediene, rufe\n\n\ndef test_a():\n    p = rufe('{L}', 'Add-Posten', [], 'Milch')\n"
            f"    assert p['Menge'] == 1 and p['Farbe'] == 'rot'\n"
            f"    assert 'Bis bald!' in bediene('{M}', 'Start-Menue', 'x', eingabe=['ende']).ausgabe\n")
    fehlt = axel.fehlende_namen(tmp_path, test)
    assert "Farbe" in fehlt and not {"Menge", "ausgabe", "rufe", "bediene"} & set(fehlt), fehlt


def test_ein_name_meint_die_funktion_groß_wie_klein():
    akte = "# AX-1\n\n## Schrittweiser Fix-Plan\n\n1. `add-posten -Menge 2` prüft die Menge, `Get-Anzahl` bleibt\n"
    assert frank.akte_namen(akte, {L: DATEIEN[L]}) == ["Add-Posten", "Get-Anzahl"]
    assert frank.zitat_namen("`throw [System.ArgumentException]::new('Der Name fehlt.')`", {L: DATEIEN[L]}) == [
        "Add-Posten"]


SPUR = (f"tests/test_hm1_einkauf.py:7: in test_ohne_namen\n    rufe('{L}', 'Add-Posten', [], '')\n"
        "tests/pwshbruecke.py:298: in rufe\n    raise PwshFehler(f[\"klasse\"])\n")


@pytest.mark.parametrize("nachricht, am_code", [
    ("pwshbruecke.PwshFehler: ArgumentException: Der Name fehlt. (einkauf.ps1:14)", True),
    ("PwshFehler: AusgabeBeimLaden: Die Datei gibt beim Laden etwas aus", True),
    ("RuntimeError: die Brücke zu PowerShell scheiterte: der Code lief länger als 60 s", True),
    ("pwshbruecke.PwshFehler: FunktionFehlt: src/logik/einkauf.ps1 hat keine Funktion Get-X; es gibt dort: x", False),
    ("RuntimeError: die Brücke zu PowerShell scheiterte: pwsh ist nicht im PATH (PowerShell 7)", False),
    ("pwshbruecke.BrueckenFehler: src/fehlt.ps1: die Datei gibt es nicht", False)])
def test_was_der_code_wirft_ist_kein_fehler_des_tests(nachricht, am_code):
    assert bausteine.aus_dem_code(nachricht) == am_code
    assert bausteine.an_sich_selbst(SPUR, nachricht, ["tests/test_hm1_einkauf.py"]) != am_code


def test_texte_modell_und_bruecke(tmp_path):
    _projekt(tmp_path)
    texte = dienstfelder.code_texte(tmp_path)
    assert {"Der Name fehlt.", "Neuer Posten", " auf dem Zettel"} <= set(texte), texte
    assert set(doppel.bruecke_heute(tmp_path)) == {f"tests/{n}" for n in pwshteile.BRUECKE}
    assert not lmzeiten.programm_nutzt_modell(tmp_path)
    _schreibe(tmp_path, "src/daten/modell.ps1", "$ADRESSE = 'http://localhost:1234/v1/chat/completions'\n")
    assert lmzeiten.programm_nutzt_modell(tmp_path)


def test_das_diagramm_zeigt_programm_funktionen_und_wege(tmp_path):
    _projekt(tmp_path)
    knoten, gruppen, kanten, fehler = aufbau_sprachen.aufbau_pwsh(tmp_path)
    assert fehler == [] and sorted(gruppen.values()) == sorted(DATEIEN), gruppen
    namen = {k: v[0] for k, v in knoten.items()}
    assert sorted(namen.values()) == ["Add-Posten", "Get-Anzahl", "Read-Zettel", "Save-Zettel", "Start-Menue",
                                      f"Start: {P}"]
    wege_ = {(namen.get(a, a), namen.get(b, b)) for a, b, *_ in kanten}
    assert {(f"Start: {P}", "Start-Menue"), ("Start-Menue", "Add-Posten"), ("Start-Menue", "Read-Zettel")} <= wege_
    assert ("Start-Menue", "q__terminal") in wege_ and ("Save-Zettel", "q__dateien") in wege_, wege_
    assert all(aufbau_sprachen._ist_test(n) for n in pwshteile.BRUECKE), "die Brücke gehört zu den Tests"


# --- (6) die Handabnahme --------------------------------------------------------------------------------------------

def test_die_handabnahme_startet_das_programm_mit_pwsh(tmp_path):
    assert handabnahme.SO_STARTEN[".ps1"] == "pwsh" and handabnahme.SO_STARTEN[".py"] == kitpfade.PYTHON
    _projekt(tmp_path)
    satz = handabnahme.seite(tmp_path)
    assert "Schritt 1 startet es im Ordner des Projekts: pwsh src/einkauf.ps1. " in satz, satz
    assert "was der Mensch eintippt" in satz and "Neustart" in satz
    schritte = ("## Schritte\n\n1. `pwsh src/einkauf.ps1` starten.\n   Du siehst: „Was brauchst du?“\n"
                "2. Milch eintragen.\n   Du tippst: `Milch`\n   Du siehst: „1 auf dem Zettel“\n")
    assert handabnahme.schritte(schritte) == [["pwsh src/einkauf.ps1"], []]
    assert handabnahme.schritte_fehler(schritte, tmp_path) == []


@PWSH
def test_ohne_programm_ruft_die_handabnahme_eine_funktion(tmp_path):
    """In Kaskade 1 gibt es oft nur Logik. Der Befehl aus dem Satz läuft, wie er dasteht: mit " außen, in jedem Terminal."""
    _projekt(tmp_path, namen=(L,), **{"src/helfer.ps1": KOPF + "\nfunction Get-Hilfe { return 1 }\n"})
    satz = handabnahme.seite(tmp_path)
    assert "Ein Programm zum Starten gibt es noch nicht (direkt unter src/ liegt keins)" in satz, satz
    muster = re.search(r'pwsh -NoProfile -Command "([^"]+)"', satz).group(1)
    befehl = (muster.replace("<datei>", "einkauf").replace("<Funktion>", "Add-Posten").replace("<Parameter>", "Zettel")
              .replace("<Wert>", "@() -Name 'Milch'"))
    code, aus, fehler = pwshteile.prozess([pwshteile.pwsh(), "-NoProfile", "-Command", befehl], cwd=tmp_path)
    assert (code, fehler) == (0, "") and re.search(r"(?m)^Milch\s+1$", aus), (befehl, aus, fehler)
    assert len(f'pwsh -NoProfile -Command "{befehl}"') <= handabnahme.BEFEHL_ZEICHEN


def test_das_interview_schreibt_den_stack_wie_ihn_die_werkbank_kennt(tmp_path):
    daten = {"aufgabe": "A", "plattform": "kommandozeile", "kenntnis": {"powershell": 3}, "unbekannt": [],
             "vorlieben": "", "gewicht": "stark", "entscheid": "powershell"}
    assert interview.empfehlung(daten)[0][:2] == ("powershell", 12)
    interview.eintragen(tmp_path, daten)
    interview.eintragen(tmp_path, daten)  # ein zweiter Lauf ersetzt die Tabelle
    assert wege.stack(tmp_path) == "pwsh"
