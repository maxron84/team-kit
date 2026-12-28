"""Skizze H, Welle S91 (Kit-BL-640, 642 und 643): Was ein Feldprojekt noch gezeigt hatte und bis dahin vorgemerkt war.

DER ANLASS (`Feld N`, 2026-12-26 und 2026-12-27)
    BL-640: In der Handabnahme lehnte eine Seite eine Zahl ab, weil der Punkt der Tausender fehlte. Keine Rolle hatte es
    gemeldet, denn abgestürzt war nichts. BL-642: Spätere Kaskaden ändern, wie etwas gespeichert ist; der Mensch hat
    dann schon Daten. Für PHP prüft das Kit es seit S90 selbst, für die anderen Sprachen sagte es niemand. BL-643: plan
    hielt an einem Beispiel ohne „etwa“ an; Frank durfte in JavaScript den Start einer Seite nicht ändern, wenn der
    Fund auch eine Funktion dahinter nannte; und ein Testserver von MariaDB lief weiter, wenn sein Testlauf abgeschossen
    wurde.

WAS HIER GEPRUEFT WIRD
    (1) BL-640: Die Absturzprobe gibt jedem Feld für Beträge dieselbe Zahl in drei Schreibweisen. Abgelehnt oder still
        als andere Zahl gespeichert ist ein Fund mit eigenem Test, rot vorher und grün mit der Karte. Lehnt die Seite
        alle drei ab, ist es keiner. Harry prüft ihn gegen den Auftrag gegen, ein Frank-Fix meldet ihn nicht.
    (2) BL-640: Die Funktion der Karte nimmt an, was Menschen tippen, und sonst nichts.
    (3) BL-642: Die Karte zu sqlite ergänzt eine Spalte in einer vorhandenen Tabelle; das Briefing verlangt es für alle.
    (4) BL-643: Was als Beispiel gilt und was nicht; der Start einer Seite in JavaScript; der Server endet mit dem Lauf.
"""
import ast
import os
import re
import signal
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

import pytest
from test_bl582_s84a_php_und_mariadb import MARIADB, PHP, _karten_projekt, _projekt, _pytest, _schreibe

import absturzprobe
import frank
import jsteile
import lmsteuerung
import selbstpruefung
import sweep

WERKBANK = Path(absturzprobe.__file__).resolve().parent
KIT = WERKBANK.parents[1]
RUMPF = re.compile(r"(function betrag_aus_text\(string \$text\): int\n\{\n).*?\n\}\n", re.S)
# wie im Feld: Der Punkt der Tausender ist Pflicht
STRENG = r"""    if (!preg_match('/^\s*(-?)(\d{1,3}(?:\.\d{3}){0,2})(?:,(\d{1,2}))?\s*$/', $text, $teile)) {
        throw new InvalidArgumentException("Kein Betrag: $text");
    }
    $cent = (int) str_replace('.', '', $teile[2]) * 100 + (int) str_pad($teile[3] ?? '0', 2, '0');
    return $teile[1] === '-' ? -$cent : $cent;"""
# nimmt alles an, liest den Punkt der Tausender aber als Komma
STILL = r"""    if (!preg_match('/^\s*-?[\d.,]{1,12}\s*$/', $text)) {
        throw new InvalidArgumentException("Kein Betrag: $text");
    }
    return max(-999999, min(999999, (int) round((float) str_replace(',', '.', $text) * 100)));"""
# lehnt jede Zahl über 1000 ab: eine Grenze, keine Schreibweise
GRENZE = STRENG.replace(r"(\d{1,3}(?:\.\d{3}){0,2})", r"(\d{1,3})")


def _mit_rumpf(rumpf):
    dateien = _karten_projekt()
    neu, wie_oft = RUMPF.subn(lambda m: m.group(1) + rumpf + "\n}\n", dateien["src/logik/geld.php"])
    assert wie_oft == 1
    return {**dateien, "src/logik/geld.php": neu}


@pytest.fixture(scope="module")
def weisen(tmp_path_factory):
    """Je Fassung (Ordner, die Funde zu Schreibweisen, der Satz)."""
    ergebnis = {}
    for name, rumpf in (("streng", STRENG), ("still", STILL), ("grenze", GRENZE)):
        ort = tmp_path_factory.mktemp(name)
        _projekt(ort, _mit_rumpf(rumpf))
        funde, satz = absturzprobe.probe(ort)
        ergebnis[name] = ort, [a for a in funde if a.art == "schreibweise"], satz
    return ergebnis


# --- (1) BL-640: dieselbe Zahl, anders getippt ------------------------------------------------------------------------

@MARIADB
def test_was_die_seite_ablehnt_ist_ein_fund(weisen):
    _, funde, satz = weisen["streng"]
    assert [(a.schweregrad, absturzprobe.titel(a)) for a in funde] == [
        ("mittel", "/neu.php lehnt im Feld betrag 1234 und 1234,00 ab, 1.234,00 nicht")]
    assert "; dieselbe Zahl gilt nicht in jeder üblichen Schreibweise: /neu.php, betrag" in satz
    assert "kein Absturz" in satz
    f = absturzprobe.fund(funde[0])
    assert [re.sub(r"datum = [\d-]+", "datum = …", s) for s in f["Reproschritte"]] == [
        "1. /neu.php ausfüllen und abschicken: datum = …, betrag = 1.234,00, text = Test",
        "2. /neu.php ausfüllen und abschicken: datum = …, betrag = 1234, text = Test"]
    assert f["Erwartung"][0] == ('Zusicherung "Eine Zahl gilt in jeder üblichen Schreibweise": 1234 und 1234,00 '
                                 "speichert dasselbe wie 1.234,00.")
    assert f["Realität"] == ["Dieselbe Zahl, anders getippt: betrag = 1.234,00 nimmt die Seite an und speichert sie; "
                             "betrag = 1234 und 1234,00 lehnt sie ab (Status 422)."]
    assert funde[0].dateien[0] == "src/neu.php" and "src/logik/geld.php" in funde[0].dateien
    assert not [d for d in funde[0].dateien if "/daten/" in d], "umgewandelt wird in der Seite und unter logik/"


@MARIADB
def test_was_sie_still_falsch_speichert_wiegt_schwerer(weisen):
    _, funde, _ = weisen["still"]
    assert [(a.schweregrad, absturzprobe.titel(a)) for a in funde] == [
        ("hoch", "/neu.php speichert 1.234,00 im Feld betrag als eine andere Zahl als 1234")]
    assert absturzprobe.fund(funde[0])["Realität"][0].endswith(
        "betrag = 1.234,00 nimmt sie an, speichert aber eine andere Zahl. Der Mensch merkt es nicht.")


@MARIADB
def test_eine_grenze_ist_keine_schreibweise(weisen):
    _, funde, satz = weisen["grenze"]
    assert funde == [] and "Schreibweise" not in satz


@MARIADB
def test_der_test_des_kits_ist_rot_und_mit_der_karte_gruen(weisen, tmp_path):
    _projekt(tmp_path, _karten_projekt())
    faelle = 0
    for i, name in enumerate(("streng", "still"), 1):
        ort, funde, _ = weisen[name]
        text = absturzprobe.reproducer(funde[0], f"HM-{i}")
        assert text.startswith(f'"""Reproducer zu HM-{i}, geschrieben von der Absturzprobe des Kits (Kit-BL-640): ')
        assert max(len(z) for z in text.split("\n")) <= 120 and frank._geteilte_datei(text) is False
        baum = ast.parse(text)
        geladen = {n.name for k in ast.walk(baum) if isinstance(k, (ast.Import, ast.ImportFrom)) for n in k.names}
        assert geladen == geladen & {k.id for k in ast.walk(baum) if isinstance(k, ast.Name)}, "nichts umsonst geladen"
        for ziel in (ort, tmp_path):
            _schreibe(ziel, f"tests/test_hm{i}.py", text)
        rot = _pytest(ort, f"tests/test_hm{i}.py")
        assert f"\n{len(funde[0].faelle)} failed in " in rot.stdout, rot.stdout[-1500:]
        faelle += len(funde[0].faelle)
    gruen = _pytest(tmp_path, "tests/test_hm1.py", "tests/test_hm2.py")
    assert gruen.returncode == 0 and f"\n{faelle} passed in " in gruen.stdout, gruen.stdout[-1500:]


@pytest.fixture
def ein_fund(monkeypatch):
    a = absturzprobe.Absturz("schreibweise", "/neu.php", ("", "", "", 0), muster="1.234,00", faelle=[
        absturzprobe.Fall("/neu.php", {"betrag": "1234"}, "betrag", "1234", True, [])])
    monkeypatch.setattr(absturzprobe, "_pruefen", lambda *_: ([a], "Absturzprobe: 1 Seite"))
    return a


def _gegenprobe(monkeypatch, antwort):
    gerufen = []

    def gegenprobe(wurzel, rolle, plan, punkt, url, meldung, inhalte):
        gerufen.append((rolle, plan, meldung))
        if isinstance(antwort, Exception):
            raise antwort
        return antwort

    monkeypatch.setattr(sweep, "gegenprobe", gegenprobe)
    return gerufen


@pytest.mark.parametrize("antwort, funde, zeile", [
    ((True, ""), 1, "Absturzprobe: Fund HM-1: angelegt"),
    ((False, "Der Auftrag verlangt den Punkt."), 0,
     "Absturzprobe: „/neu.php lehnt im Feld betrag 1234 ab, 1.234,00 nicht“ gilt nicht: Der Auftrag verlangt den "
     "Punkt."),
    ((False, ""), 0, "gilt nicht: die Gegenprobe nennt keinen Grund"),
    (lmsteuerung.LmStudioFehler("aus"), 0, "gilt nicht: nicht gegengeprüft, LM Studio: aus")])
def test_harry_prueft_ihn_gegen_den_auftrag_gegen(tmp_path, monkeypatch, capsys, ein_fund, antwort, funde, zeile):
    gerufen = _gegenprobe(monkeypatch, antwort)
    monkeypatch.setattr(absturzprobe, "anlegen", lambda *a: ("HM-1", "Fund HM-1: angelegt"))
    assert absturzprobe.harry(tmp_path, "plans/team-kaskade-2-x.md") == funde
    assert zeile in capsys.readouterr().out
    rolle, plan, meldung = gerufen[0]
    assert rolle == "harry" and plan == "plans/team-kaskade-2-x.md"
    for teil in ("### /neu.php lehnt im Feld betrag 1234 ab", "- **Reproschritte**: 1. ",
                 "- **Erwartung**: Zusicherung", "- **Realität**: Dieselbe Zahl, anders getippt"):
        assert teil in meldung, teil


def test_ein_absturz_braucht_keine_gegenprobe(tmp_path, monkeypatch, ein_fund):
    ein_fund.art = "oeffnen"
    gerufen = _gegenprobe(monkeypatch, (False, "x"))
    monkeypatch.setattr(absturzprobe, "anlegen", lambda *a: ("HM-1", "x"))
    assert absturzprobe.harry(tmp_path, "plans/team-kaskade-2-x.md") == 1 and gerufen == []


def test_nach_einem_frank_fix_meldet_ihn_niemand(tmp_path, monkeypatch, ein_fund):
    monkeypatch.setattr(absturzprobe, "anlegen", lambda *a: pytest.fail("Harry prüft ihn in der nächsten Kaskade"))
    assert absturzprobe.nach_fix(tmp_path, lambda *a: pytest.fail("nichts zu beheben")) == ([], True)


# --- (2) BL-640: die Karte --------------------------------------------------------------------------------------------

@PHP
def test_die_karte_nimmt_an_was_menschen_tippen(tmp_path):
    _schreibe(tmp_path, "geld.php", _karten_projekt()["src/logik/geld.php"])
    ja = {"5": 500, "5,00": 500, "5.00": 500, "5,5": 550, "1234": 123400, "1234,5": 123450, "1.234": 123400,
          "1.234,50": 123450, "1234.50": 123450, "1.234.567,89": 123456789, "-12,3": -1230, " 7 ": 700,
          "1234,50 €": 123450, "0,05€": 5}
    nein = ["", "zwölf", "1,234.50", "1.23.4", "12.34,5", "1,2,3", "--5", "5-", "1 234", "12,345", "€", ",50", "1.234,"]
    zeilen = "\n".join(f"zeige({text!r});" for text in [*ja, *nein])
    code = ("<?php\nrequire __DIR__ . '/geld.php';\nfunction zeige(string $t): void\n{\n    try {\n"
            "        echo betrag_aus_text($t), PHP_EOL;\n    } catch (InvalidArgumentException) {\n"
            "        echo 'nein', PHP_EOL;\n    }\n}\n" + zeilen + "\n")
    _schreibe(tmp_path, "zeige.php", code)
    r = subprocess.run(["php", str(tmp_path / "zeige.php")], capture_output=True, text=True, check=False)
    assert r.returncode == 0, r.stdout + r.stderr
    assert dict(zip([*ja, *nein], r.stdout.split("\n"))) == {**{k: str(v) for k, v in ja.items()},
                                                            **{k: "nein" for k in nein}}


# --- (3) BL-642: der Mensch hat schon Daten ---------------------------------------------------------------------------

def test_die_regel_der_karte_zu_sqlite_ergaenzt_die_spalte():
    karte = " ".join((WERKBANK / "wissen/python/sqlite.md").read_text(encoding="utf-8").split())
    assert ("Eine vorhandene Tabelle ändert das nicht: Fehlt in `PRAGMA table_info(<tabelle>)` eine neue Spalte, "
            "ergänzt sie `ALTER TABLE … ADD COLUMN … DEFAULT …`.") in karte
    db = sqlite3.connect(":memory:")  # und so ist es: CREATE TABLE IF NOT EXISTS lässt die alte Tabelle, wie sie ist
    db.execute("CREATE TABLE IF NOT EXISTS t (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
    db.execute("INSERT INTO t (name) VALUES ('alt')")
    db.execute("CREATE TABLE IF NOT EXISTS t (id INTEGER PRIMARY KEY, name TEXT NOT NULL, farbe TEXT NOT NULL)")
    assert "farbe" not in [z[1] for z in db.execute("PRAGMA table_info(t)")]
    db.execute("ALTER TABLE t ADD COLUMN farbe TEXT NOT NULL DEFAULT 'rot'")
    assert db.execute("SELECT name, farbe FROM t").fetchall() == [("alt", "rot")]
    db.close()


def test_das_briefing_verlangt_schreibweisen_und_alte_daten():
    briefing = KIT / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Das Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("Nimmt das Programm eine Zahl, einen Betrag oder ein Datum vom Menschen an, nennt die Schnittstelle die "
            "Schreibweisen: auf jeden Fall die, in der das Programm sie selbst anzeigt, und was man sonst "
            "tippt") in text
    assert "Der Mensch hat schon Daten darin (Kit-BL-642)." in text and "(Kit-BL-640)" in text


# --- (4) BL-643: die kleinen Funde ------------------------------------------------------------------------------------

@pytest.mark.parametrize("zeile, sucht", [
    # Beispiele: Davor steht, was hineingeht
    ("- `betrag_text(int)`: 123456 wird „1.234,56 €“, -5 wird „-0,05 €“.", []),
    ("- `f`: `123456` ergibt „1.234,56 €“", []),
    ("- `f`: „12,3“ → „12,30 €“", []),
    ("- `rang(1)` gibt „Rang 1“ zurück", []),
    ("- `[]` liefert „keine Einträge“", []),
    ("- 0 wird „0,00 €“", []),
    # feste Texte: Sie müssen im Code stehen
    ("- Fehlt der Name, wird „Name fehlt.“ gezeigt.", ["Name fehlt."]),
    ("- Bei 0 wird „Verloren“ gezeigt", ["Verloren"]),
    ("- Unter 10 wird „Knapp“ gezeigt", ["Knapp"]),
    ("- Am 3. wird „Heute“ gezeigt", ["Heute"]),
    ("- Die Seite 3 gibt „Ende“ aus", ["Ende"]),
    ("- `hilfe()` gibt „Aufruf: x“ zurück", ["Aufruf: x"]),
    ("- `src/a.php` gibt „Hallo“ aus", ["Hallo"]),
    ("- Der Titel wird „Meine Liste“", ["Meine Liste"]),
])
def test_was_als_beispiel_gilt(zeile, sucht):
    assert [t for art, t in selbstpruefung._zitate([zeile]) if art == "zitat"] == sucht


START = ('import { zeige } from "./liste.js";\n\nexport function malen(x) {\n  return x;\n}\n\n'
         'const knopf = document.querySelector("#neu");\nknopf.addEventListener("click", () => zeige(1));\n')


@pytest.mark.parametrize("alt, neu, namen, draussen", [
    # der Fund nennt eine Funktion in einer anderen Datei: Der Start darf sich ändern …
    ("zeige(1)", "zeige(2)", ["zeige"], False),
    # … ein Teil mit Namen nicht
    ("return x;", "return 2;", ["zeige"], True),
    ('"#neu"', '"#alt"', ["zeige"], True),
    # steht die Funktion in dieser Datei, gilt nur sie
    ("zeige(1)", "zeige(2)", ["malen"], True),
    ("return x;", "return 2;", ["malen"], False)])
def test_der_start_einer_seite_in_javascript(alt, neu, namen, draussen):
    assert START.count(alt) == 1
    assert jsteile.ausserhalb(START, START.replace(alt, neu), namen) is draussen


# MariaDB nimmt schon Verbindungen an, bevor es seine pid-Datei schreibt: Auf einem vollen Rechner fehlte sie bei 2 von
# 60 Starts noch, eine Millisekunde lang (gemessen in Welle S94)
SERVER = ("import sys, time\nsys.path.insert(0, {php!r})\nimport phpbruecke\ns = phpbruecke._server()\n"
          "pid = s.ordner / 'pid'\nfor _ in range(3000):\n    if pid.exists() and pid.read_text().strip():\n"
          "        break\n    time.sleep(0.01)\n"
          "print(s.ordner, pid.read_text().strip(), flush=True)\n{rest}")


def _laeuft(pid):
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


@MARIADB
@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="liest /proc")
@pytest.mark.parametrize("rest, signal_", [("time.sleep(60)", signal.SIGKILL), ("time.sleep(60)", signal.SIGINT),
                                           ("", None)])
def test_der_testserver_endet_mit_seinem_lauf(rest, signal_):
    code = SERVER.format(php=str(WERKBANK / "php"), rest=rest)
    lauf = subprocess.Popen([sys.executable, "-B", "-c", code], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                            text=True)
    ordner, pid = lauf.stdout.readline().split()
    if signal_:
        assert _laeuft(pid)
        lauf.send_signal(signal_)
    lauf.wait(timeout=60)
    lauf.stdout.close()
    ende = time.monotonic() + 30
    while time.monotonic() < ende and (_laeuft(pid) or Path(ordner).exists()):
        time.sleep(0.05)
    assert not _laeuft(pid) and not Path(ordner).exists()


@pytest.mark.skipif(os.name == "nt", reason="die Wache ist ein Skript für sh")
def test_auch_ein_server_der_die_bitte_ueberhoert_ist_danach_weg(tmp_path, monkeypatch):
    """Kit-BL-684: MariaDB verliert SIGTERM, solange es noch startet. Der echte Server tat das unter Last bei 3 von 72
    Läufen, dieser hier immer."""
    monkeypatch.syspath_prepend(str(WERKBANK / "php"))
    import phpbruecke
    ordner = tmp_path / "server"
    ordner.mkdir()
    taub = ("import signal, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); print('da', flush=True); "
            "time.sleep(60)")
    with subprocess.Popen(["sh", "-c", phpbruecke.WACHE, str(ordner), sys.executable, "-c", taub],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as wache:
        assert wache.stdout.readline() == b"da\n" and ordner.is_dir()
        wache.stdin.close()
        wache.wait(timeout=30)
    assert not ordner.exists()


@MARIADB
def test_startet_der_testserver_nicht_steht_sein_log_in_der_meldung(monkeypatch):
    monkeypatch.syspath_prepend(str(WERKBANK / "php"))
    import phpbruecke
    monkeypatch.setattr(phpbruecke, "WACHE", phpbruecke.WACHE.replace('"$@" 3<&-', '"$@" --gibt-es-nicht 3<&-', 1))
    with pytest.raises(RuntimeError, match="MariaDB startete für die Tests nicht; das Log: .*gibt-es-nicht"):
        phpbruecke._Server()
