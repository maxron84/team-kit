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
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import planer
import sweep

WURZEL = Path(__file__).resolve().parents[3]

# Je Satz aus SPRACHFAKTEN ein Beleg: Code, der ja ausgibt, wenn der Satz stimmt.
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
}


# --- (1) die Regel ----------------------------------------------------------------------------------------------------

def test_die_gegenprobe_kennt_die_kurzfassung():
    assert "eine Kurzfassung dessen, was sie zusagen" in sweep.GEGENPROBE.split("\n")[0]
    regel = next(z for z in sweep.GEGENPROBE.split("\n") if z.startswith("- Vermisst er einen Text"))
    for teil in ("lies den Satz des Auftrags dazu ganz, mit allem in Backticks",
                 "an eine Adresse, einen Dateinamen oder einen Befehl hängt",
                 "gehört in den Code und nicht in den Text, den der Mensch liest", "gilt der Fund nicht"):
        assert teil in regel, teil


# --- (2) die Sätze zur Sprache ----------------------------------------------------------------------------------------

@pytest.fixture
def naht(git_repo):
    """Ein Plan mit einem Punkt der Schnittstelle zu src/a.<endung>, damit es eine Gegenprobe gibt."""
    def anfrage(name, inhalt):
        (git_repo / "src").mkdir(exist_ok=True)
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
    ("src/a.sh", "f() { echo 1; }\n", "bash", "BASH"), ("src/a.py", "def f():\n    return 1\n", "python", "PYTHON")])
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
def test_jeder_satz_stimmt(sprache, nr):
    aufruf, rahmen = RAHMEN[sprache]
    if shutil.which(aufruf[0]) is None:
        pytest.skip(f"{aufruf[0]} fehlt")
    lauf = subprocess.run([*aufruf, rahmen.format(BELEGE[sprache][nr])], capture_output=True, text=True, timeout=60,
                          check=False)
    assert (lauf.stdout, lauf.stderr) == ("ja", ""), sweep.SPRACHFAKTEN[sprache][nr]


# --- (3) der Auftrag des Beraters -------------------------------------------------------------------------------------

def test_der_berater_schreibt_adressen_ganz():
    briefing = WURZEL / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("das Briefing liegt nur im Kit")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("steht sie ganz in Backticks, der Wert als Platzhalter: `/bearbeiten.php?id={id}`, nie "
            "„`/bearbeiten.php?id=` gefolgt von der Nummer“; das liest eine Prüfrolle als Text auf der Seite "
            "(Kit-BL-638).") in text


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
    quelle = Path(planer.__file__).read_text(encoding="utf-8")
    assert len(re.findall(r"(?<!def )anfrage_fokus\(", quelle)) == 1, "eine Stelle fragt nach dem Fokus"
    danach = quelle.split("lambda t: fokus_lesen(t, schnitt)", 1)[1]
    assert danach.index("fokus = mit_adressen(fokus, a[\"text\"])") < danach.index("plan_text(a, schnitt, ")
