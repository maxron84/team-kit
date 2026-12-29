"""Skizze H, Welle S91 (Kit-BL-638): Die Gegenprobe lässt einen Fehlalarm nicht mehr durch, und der Prüfauftrag nennt
Adressen ganz.

DER ANLASS
    Kaskade 4 in `Feld N` (2026-12-27): Der Auftrag verlangte zwei Links, „auf `/bearbeiten.php?id=` gefolgt von der
    Nummer“. Die Zeile naht: im Plan ließ die Adresse weg; übrig blieb „die Links Bearbeiten und Löschen, jeweils
    gefolgt von der Nummer“. Harry vermisste die Nummer als Text auf der Seite, die Gegenprobe (Welle S89) ließ den
    Fund durch, und Frank baute sie ein: „Bearbeiten 3 Löschen 3“. Am echten Modell nachgestellt, ließ sie ihn in zwei
    von vier Läufen durch; mit der neuen Regel fiel er in sieben von acht. Dabei verwarf sie in jedem dritten Lauf
    einen echten Fund, weil das Modell glaubte, eine zu große Zahl laufe in PHP ins Negative um; mit den Sätzen zur
    Sprache bestätigte sie ihn fünfmal von fünf.

WAS HIER GEPRUEFT WIRD
    (1) Die Regel zu vermissten Texten steht in der Anfrage, und dass der Fund auf einer Kurzfassung ruht.
    (2) Je Sprache steht dabei, wie sie sich an den Grenzen verhält; jeder Satz ist an der Sprache selbst nachgeprüft.
    (3) Der Berater schreibt eine Adresse ganz in Backticks, mit Platzhalter.
    (4) Das Kit trägt die Adressen, die der Auftrag zu einer Datei nennt, selbst in ihre Naht ein. Bat es das Modell
        darum, dachte es je Plan rund 50 s länger.
"""
import inspect
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import planer
import sweep

WURZEL = Path(__file__).resolve().parents[3]


def _speichern_im_paket():
    """Der Satz zu SharedPreferencesAsync, am Quelltext des Pakets, das jede App des Kits lädt (Welle S92)."""
    lager = Path(os.environ.get("PUB_CACHE") or Path.home() / ".pub-cache")
    ordner = sorted(lager.glob("hosted/pub.dev/shared_preferences-2*/lib/src"))
    if not ordner:
        pytest.skip("shared_preferences liegt hier nicht")
    neu, alt = ((ordner[-1] / f"shared_preferences_{x}.dart").read_text(encoding="utf-8") for x in ("async", "legacy"))
    for art in ("String", "Bool", "Int", "Double", "StringList"):
        assert f"Future<void> set{art}(" in neu and f"Future<bool> set{art}(" in alt, art
    assert "return _platform.setString(key, value, _options);" in neu, "was die Plattform wirft, kommt beim Aufrufer an"


# Je Satz aus SPRACHFAKTEN ein Beleg: Code, der ja ausgibt, wenn der Satz stimmt, oder eine Funktion, die nachsieht.
BELEGE = {
    "php": [
        "is_float(PHP_INT_MAX + 1) && PHP_INT_MAX * 100 > 9.2e20",
        "(int) '99999999999999999999999' === PHP_INT_MAX && PHP_INT_MAX === 9223372036854775807",
        "wirft(fn() => nimm(1.0), TypeError::class) && wirft(fn() => gib(), TypeError::class)",
        "@((string) ['x']) === 'Array' && error_get_last()['message'] === 'Array to string conversion' "
        "&& (int) ['x'] === 1 && (int) [] === 0"],
    "js": [
        "9007199254740991 + 2 === 9007199254740992 && Number.MAX_SAFE_INTEGER === 9007199254740991 && 2 ** 64 > 0",
        'Number("") === 0 && Number.isNaN(Number("abc")) && Number.isNaN(Number("1,5")) && parseInt("12abc") === 12',
        'NaN !== NaN && JSON.stringify([NaN]) === "[null]"',
        "[1][5] === undefined"],
    "bash": [
        '[ "$((9223372036854775807 + 1))" = "-9223372036854775808" ]',
        "! (: $((08))) 2>/dev/null",
        '[ "$((gibt_es_nicht))" = 0 ] && ! (set -u; : $((gibt_es_nicht))) 2>/dev/null',
        '{ [ "abc" -gt 1 ]; } 2>/dev/null; [ $? = 2 ]'],
    "python": [
        "2 ** 64 * 100 > 0 and 0.1 + 0.2 != 0.3",
        'int(" 12 ") == 12 and int("1_000") == 1000 and wirft("1,5")',
        '"²".isdigit() and wirft("²")',
        "round(2.5) == 2 and round(3.5) == 4"],
    "flutter": [  # Welle S92 (Kit-BL-396): in der VM von Dart, wie die App auf dem Handy
        "9223372036854775807 + 1 == -9223372036854775808 && 7 / 2 == 3.5 && 7 ~/ 2 == 3",
        "wirft<FormatException>(() => int.parse('1,5')) && wirft<FormatException>(() => int.parse('')) "
        "&& int.tryParse('1,5') == null && int.parse(' 12 ') == 12",
        "wirft<RangeError>(() => <int>[][0]) && wirft<StateError>(() => <int>[].first) && <String, int>{}['a'] == null",
        "DateTime(2026, 2, 30) == DateTime(2026, 3, 2) && DateTime.parse('2026-02-30') == DateTime(2026, 3, 2) "
        "&& DateTime(2026, 3, 30).difference(DateTime(2026, 3, 29)).inDays == 0",
        """jsonEncode([Ding()]) == '[{"a":1}]' && wirft<JsonUnsupportedObjectError>(() => jsonEncode([Stumm()])) """
        "&& wirft<JsonUnsupportedObjectError>(() => jsonEncode(DateTime(2026)))",
        _speichern_im_paket],
    "pwsh": [  # Welle S111 (Kit-BL-387)
        "([int]::MaxValue + 1) -is [double] -and (Test-Wurf { [int]$z = [int]::MaxValue; $z = $z + 1 })",
        "(Get-Zahl '') -eq 0 -and (Get-Zahl '2.5') -eq 2 -and (Get-Zahl '2,5') -eq 25 -and (Test-Wurf { Get-Zahl 'abc' })",
        "(Get-Liste 1) -is [string] -and $null -eq (Get-Liste 0) -and @(Get-Liste 1) -is [array] "
        "-and @(Get-Liste 0).Count -eq 0",
        "(Test-Wurf { @(1)[5] }) -and (Test-Wurf { $null.Count }) -and (Test-Wurf { $gibtEsNicht }) "
        "-and $null -eq @{ a = 1 }['x'] -and (Test-Wurf { $h = @{ a = 1 }; $h.x })",
        "'A' -eq 'a' -and @('A') -contains 'a' -and 'xA' -match 'a' -and @{ A = 1 }['a'] -eq 1 -and -not ('A' -ceq 'a') "
        "-and -not (@('A') -ccontains 'a') -and -not ('xA' -cmatch 'a')",
        "'10' -lt '9' -and (('9', '10' | Sort-Object) -join ' ') -eq '10 9'",
        "[int]2.5 -eq 2 -and [Math]::Round(2.5) -eq 2 -and [Math]::Round(3.5) -eq 4",
        "(ConvertTo-Json -InputObject @()) -eq '[]' -and @(ConvertFrom-Json -InputObject '[]').Count -eq 0 "
        "-and (ConvertTo-Json -InputObject $null) -eq 'null'"],
}
RAHMEN = {
    "php": (["php", "-r"], "declare(strict_types=1); function nimm(int $x): void {{}} function gib(): int "
                           "{{ return 1.5; }} function wirft(callable $f, string $art): bool {{ try {{ $f(); }} "
                           "catch (Throwable $e) {{ return $e instanceof $art; }} return false; }} "
                           "echo ({}) ? 'ja' : 'nein';"),
    "js": (["node", "-e"], 'process.stdout.write(({}) ? "ja" : "nein")'),
    "bash": (["bash", "-c"], "if {}; then printf ja; else printf nein; fi"),
    "python": ([sys.executable, "-c"], "def wirft(t):\n    try:\n        int(t)\n    except ValueError:\n"
                                       "        return True\nprint('ja' if ({}) else 'nein', end='')"),
    "flutter": (["dart", "--suppress-analytics", "run"],  # dart nimmt keinen Code als Argument, nur eine Datei
                "import 'dart:convert'; import 'dart:io'; class Ding {{ Map<String, int> toJson() => {{'a': 1}}; }} "
                "class Stumm {{}} bool wirft<T>(Object? Function() f) {{ try {{ f(); }} catch (e) {{ return e is T; }}"
                " return false; }} void main() => stdout.write(({}) ? 'ja' : 'nein');"),
    "pwsh": (["pwsh", "-NoProfile", "-Command"],
             "Set-StrictMode -Version Latest; $ErrorActionPreference = 'Stop'; function Get-Zahl([int]$Z) {{ return $Z }}; "
             "function Get-Liste([int]$N) {{ return @(@('a', 'b')[0..1] | Select-Object -First $N) }}; "
             "function Test-Wurf([scriptblock]$Tat) {{ try {{ $null = & $Tat }} catch {{ return $true }}; return $false }}; "
             "[Console]::Write($(if ({}) {{ 'ja' }} else {{ 'nein' }}))"),
}


# --- (1) die Regel ----------------------------------------------------------------------------------------------------

def test_die_gegenprobe_kennt_die_kurzfassung():
    assert "eine Kurzfassung dessen, was sie zusagen" in sweep.GEGENPROBE.split("\n")[0]
    regel = next(z for z in sweep.GEGENPROBE.split("\n") if z.startswith("- Vermisst er einen Text"))
    for teil in ("lies den Satz des Auftrags dazu ganz, mit allem in Backticks",
                 "an eine Adresse, einen Dateinamen oder einen Befehl hängt",
                 "gehört in den Code und nicht in den Text, den der Mensch liest", "gilt der Fund nicht"):
        assert teil in regel, teil


def test_eine_meldung_vor_dem_ende_ist_ein_absturz():
    """Welle S115 (Kit-BL-741): In der ersten Kaskade in PowerShell fand Harry den Absturz bei einem Geburtstag am
    29. Februar, und die Gegenprobe verwarf ihn: Der Start des Programms fing ihn mit einer Meldung und war zu Ende."""
    zeilen = sweep.GEGENPROBE.split("\n")
    stelle = next(i for i, z in enumerate(zeilen) if z.startswith("- Er gilt nicht, wenn eine andere Stelle"))
    assert zeilen[stelle + 1].startswith("- Abgefangen heißt: Der Mensch kann danach weiterarbeiten. Beendet das Programm")
    for teil in ("an einer Eingabe, die der Auftrag erlaubt", "ist das ein Absturz", "ganz außen", "eine Meldung zeigt"):
        assert teil in zeilen[stelle + 1], teil


# --- (2) die Sätze zur Sprache ----------------------------------------------------------------------------------------

@pytest.fixture
def naht(git_repo):
    """Ein Plan mit einem Punkt der Schnittstelle zu src/a.<endung>, damit es eine Gegenprobe gibt."""
    def anfrage(name, inhalt):
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8")
        plan = "plans/team-kaskade-1-a.md"
        (git_repo / "plans").mkdir(exist_ok=True)
        (git_repo / plan).write_text(f"# Kaskade 1 — A\n\n## Schnittstelle\n\n- `{name}`: `f` gibt die Zahl zurück.\n",
                                     encoding="utf-8")
        return sweep.anfrage_gegenprobe(git_repo, plan, "### f: falsch", {name: inhalt})
    return anfrage


@pytest.mark.parametrize("name, inhalt, sprache, kopf", [
    ("src/a.php", "<?php\nfunction f(): int { return 1; }\n", "php", "PHP"),
    ("src/a.js", "export function f() { return 1; }\n", "js", "JAVASCRIPT"),
    ("src/a.sh", "f() { echo 1; }\n", "bash", "BASH"), ("src/a.py", "def f():\n    return 1\n", "python", "PYTHON"),
    ("src/logik/a.dart", "int f() => 1;\n", "flutter", "FLUTTER"),
    ("src/logik/a.ps1", "function Get-F { return 1 }\n", "pwsh", "POWERSHELL")])
def test_die_saetze_stehen_vor_dem_fund(naht, name, inhalt, sprache, kopf):
    text = naht(name, inhalt)
    block = text.split(f"=== SO VERHÄLT SICH {kopf} ===\n", 1)[1].split("\n\n=== DER FUND ===\n", 1)[0]
    assert block.split("\n") == [f"- {satz}" for satz in sweep.SPRACHFAKTEN[sprache]]
    assert text.count("=== SO VERHÄLT SICH") == 1


def test_eine_sprache_ohne_saetze_bleibt_ohne_abschnitt(naht, monkeypatch):
    monkeypatch.setattr(sweep, "SPRACHFAKTEN", {})
    text = naht("src/a.py", "def f():\n    return 1\n")
    assert "SO VERHÄLT SICH" not in text and "\n\n=== DER FUND ===\n### f: falsch\n" in text


def test_jeder_satz_hat_einen_beleg():
    assert {s: len(f) for s, f in sweep.SPRACHFAKTEN.items()} == {s: len(b) for s, b in BELEGE.items()}


@pytest.mark.parametrize("sprache, nr", [(s, i) for s, b in BELEGE.items() for i in range(len(b))])
def test_jeder_satz_stimmt(sprache, nr, tmp_path):
    if callable(BELEGE[sprache][nr]):
        BELEGE[sprache][nr]()
        return
    aufruf, rahmen = RAHMEN[sprache]
    if shutil.which(aufruf[0]) is None:
        pytest.skip(f"{aufruf[0]} fehlt")
    code = rahmen.format(BELEGE[sprache][nr])
    if sprache == "flutter":  # Welle S92: aus einer Datei, und die Zeitumstellung braucht eine Zeitzone, die sie hat
        (tmp_path / "beleg.dart").write_text(code, encoding="utf-8")
        code = str(tmp_path / "beleg.dart")
    lauf = subprocess.run([*aufruf, code], capture_output=True, text=True, timeout=60, check=False,
                          env={**os.environ, "TZ": "Europe/Berlin"})
    assert (lauf.stdout, lauf.stderr) == ("ja", ""), sweep.SPRACHFAKTEN[sprache][nr]


# --- (3) der Auftrag des Beraters -------------------------------------------------------------------------------------

# --- (4) der Fokus ----------------------------------------------------------------------------------------------------

AUFTRAG = """# Auftrag

## Lage

Heute zeigt `src/index.php` nur `/neu.php`.

## Schnittstelle

- `src/daten/eintraege.php`: `eintrag_loeschen(PDO $db, int $id): bool` entfernt einen Eintrag.
- `src/loeschen.php`: neue Seite mit einem Formular (action `/loeschen.php`).
  - Bei POST: Weiterleitung nach `/index.php`.
- `src/index.php`: in jeder Reihe der Link „Bearbeiten“ auf `/bearbeiten.php?id={id}` und der Link „Löschen“ auf
  `/loeschen.php?id={id}`.

## Sonst

- `src/index.php`: nichts, auch nicht `/anders.php`.
"""
FOKUS = ["naht: eintraege.eintrag_loeschen: Entfernt den Eintrag",
         "naht: loeschen.seite: Fragt nach und leitet mit Status 303 nach /index.php weiter",
         "naht: index.seite: Zeigt in jeder Reihe die Links Bearbeiten und Löschen gefolgt von der Nummer",
         "naht: index.liste: Baut die Reihen", "bewusst: Löschen fragt erst nach", "marv: index.php ohne Eintrag"]


def test_die_naht_nennt_die_adressen_aus_dem_auftrag():
    neu = planer.mit_adressen(FOKUS, AUFTRAG)
    assert neu == [FOKUS[0], FOKUS[1] + " (Adressen laut Auftrag: /loeschen.php)",
                   FOKUS[2] + " (Adressen laut Auftrag: /bearbeiten.php?id={id}, /loeschen.php?id={id})", *FOKUS[3:]]
    assert planer.mit_adressen(neu, AUFTRAG) == neu, "was schon dasteht, kommt nicht noch einmal"
    assert planer.mit_adressen(FOKUS, "# Auftrag ohne Schnittstelle\n") == FOKUS
    assert planer.fokus_lesen("\n".join(neu)) == neu, "die Zeilen bleiben in Form"


def test_plan_traegt_sie_ein():
    """Eine Stelle liest den Fokus (_fokus_fragen), und jede, die einen Plan schreibt, nimmt ihn mit den Adressen."""
    quelle = Path(planer.__file__).read_text(encoding="utf-8")
    assert len(re.findall(r"(?<!def )fokus_lesen\(", quelle)) == 1, "eine Stelle liest den Fokus"
    assert "return mit_adressen(fokus, a[\"text\"])" in inspect.getsource(planer._fokus_fragen)
    ablauf = inspect.getsource(planer._schritte)
    woher = re.findall(r"^\s*fokus = (.*)$", ablauf, re.M)
    assert woher and all(w.startswith(("_fokus_fragen(", "mit_adressen(")) for w in woher), woher
