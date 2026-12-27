"""Welle S90a (Kit-BL-635): Eine Seite in PHP ist ein Ganzes, eine Zeile funktion sagt über sie nichts.

DER ANLASS (2026-12-27, Probe der nächsten Kaskade an einer Kopie von `Feld N`, gleich nach dem Update auf S90)
    Marv fand richtig, dass eine Seite nicht prüft, ob es den Eintrag noch gibt, den sie löschen soll. Als Ort des Fixes
    nannte er zwei Dateien, die Seite und die Datei dahinter, und die Funktion dort. Daraus wurde im Auftrag eine Zeile
    funktion, und bau nahm an der Seite keine Änderung mehr an: „geändert außerhalb von funktion“. Der erste Versuch von
    Frank war Zeichen für Zeichen richtig und wurde abgelehnt, der dritte ebenso; dazwischen schrieb das Modell ein exit
    in die Datei mit den Daten. Einen Namen, den Axel hätte nachtragen können, hat der Code einer Seite nicht.

GEPRÜFT
    Die Seite darf sich ändern, auch wenn der Auftrag eine Funktion nennt. In der Datei dahinter gilt die Zeile weiter,
    und keine Datei wird erst durch den Fix zur Seite.
"""
from types import SimpleNamespace

import aenderung
import bau
import frank
import phpteile
import pytest
from modellwahl import MODELL_TURBO
from test_bl582_s84a_php_und_mariadb import PHP

pytestmark = PHP

DATEN = """<?php
declare(strict_types=1);

function eintrag_loeschen(PDO $db, int $id): bool
{
    $abfrage = $db->prepare('DELETE FROM eintrag WHERE id = ?');
    $abfrage->execute([$id]);
    return $abfrage->rowCount() > 0;
}

function anzahl(PDO $db): int
{
    return (int) $db->query('SELECT COUNT(*) FROM eintrag')->fetchColumn();
}
"""
# Eine Seite mit HTML und eine, die nur antwortet und weiterleitet
LOESCHEN = """    eintrag_loeschen($db, $id);
    header('Location: /index.php', true, 303);
"""
GEPRUEFT = """    if (eintrag_loeschen($db, $id) === false) {
        http_response_code(404);
        exit('Diesen Eintrag gibt es nicht.');
    }
    header('Location: /index.php', true, 303);
"""
SEITE = """<?php
declare(strict_types=1);

require_once __DIR__ . '/daten/eintraege.php';

$id = (int) ($_POST['id'] ?? 0);
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
""" + LOESCHEN + """    exit;
}
?>
<!doctype html>
<html lang="de"><body><h1>Eintrag löschen</h1></body></html>
"""
NUR_CODE = SEITE.split("?>")[0]
FUND = """### HM-7 — Die Seite prüft nicht, ob es den Eintrag gibt

- **Ort des Fixes**: `src/daten/eintraege.php`, `src/loeschen.php` (`eintrag_loeschen`)
"""


class _Halt(Exception):
    """Der Versuch kam bis vor den Commit."""


def _halt():
    raise _Halt


def _block(datei, alt, neu):
    return f"datei: {datei}\n<<<<<<< SEARCH\n{alt}=======\n{neu}>>>>>>> REPLACE\n"


def _versuch(wurzel, monkeypatch, antwort, funktionen, seite=SEITE):
    dateien = {"src/daten/eintraege.php": DATEN, "src/loeschen.php": seite}
    for pfad, text in dateien.items():
        (wurzel / pfad).parent.mkdir(parents=True, exist_ok=True)
        (wurzel / pfad).write_text(text, encoding="utf-8")
    monkeypatch.setattr(bau.lmrest, "auftrag",
                        lambda *a, **k: SimpleNamespace(text=antwort, ausgabe_token=1, stopgrund="stop"))
    monkeypatch.setattr(bau.bausteine, "abnahme", lambda *a, **k: {
        "code": 0, "ausgabe": "1 passed", "gesammelt": 1, "bestanden": 1, "gescheitert": 0, "fehler": 0,
        "uebersprungen": 0})
    monkeypatch.setattr(bau, "_tests_der_aenderung", lambda *a, **k: [])
    monkeypatch.setattr(bau.altbestand, "pruefe", lambda *a, **k: "")
    stand = aenderung.Stand()
    stand.vorher.update({pfad: text.encode("utf-8") for pfad, text in dateien.items()})
    lauf = SimpleNamespace(wurzel=wurzel, aendern=list(dateien), neu=[], ziele=["tests/test_neu.py"], diff=lambda: "",
                           fremd_bewegt=_halt, modell=MODELL_TURBO, modelle=[MODELL_TURBO], stand=stand, stack="php",
                           auftrag=SimpleNamespace(funktionen=funktionen))
    return bau._versuch(lauf, bau._Versuch(1, None), "t", {"code": 1, "gesammelt": 1}, "u")


def _funktionen():
    """Die Zeilen funktion, die Frank aus dem Fund in den Auftrag schreibt."""
    f = {"hm": "HM-7", "titel": "Die Seite prüft nicht", "block": FUND, "reproducer": "tests/test_hm7.py"}
    plan = frank.plan_text(f, ["src/daten/eintraege.php", "src/loeschen.php"], [])
    return [z.split(": ")[1] for z in plan.splitlines() if z.startswith("funktion: ")]


@pytest.mark.parametrize("seite", [SEITE, NUR_CODE], ids=["mit HTML", "nur Code"])
def test_der_richtige_fix_an_der_seite_geht_durch(tmp_path, monkeypatch, seite):
    """Genau der Fund und die Antwort aus der Probe: Der Auftrag nennt die Funktion, der Fix gehört in die Seite."""
    assert _funktionen() == ["eintrag_loeschen"]
    with pytest.raises(_Halt):
        _versuch(tmp_path, monkeypatch, _block("src/loeschen.php", LOESCHEN, GEPRUEFT), _funktionen(), seite)
    assert "exit('Diesen Eintrag gibt es nicht.');" in (tmp_path / "src/loeschen.php").read_text(encoding="utf-8")


def test_in_der_datei_dahinter_gilt_die_zeile_weiter(tmp_path, monkeypatch):
    zeile = "    return (int) $db->query('SELECT COUNT({}) FROM eintrag')->fetchColumn();\n"
    antwort = (_block("src/loeschen.php", LOESCHEN, GEPRUEFT)
               + _block("src/daten/eintraege.php", zeile.format("*"), zeile.format("id")))
    with pytest.raises(bau._Gescheitert) as fehler:
        _versuch(tmp_path, monkeypatch, antwort, _funktionen())
    assert "geändert außerhalb von funktion: eintrag_loeschen (in src/daten/eintraege.php)" in str(fehler.value)


@pytest.mark.parametrize("vorher, nachher, ausserhalb", [
    (SEITE, SEITE.replace(LOESCHEN, GEPRUEFT), False),
    (NUR_CODE, NUR_CODE.replace(LOESCHEN, GEPRUEFT), False),
    (DATEN, DATEN.replace("rowCount() > 0", "rowCount() === 1"), False),   # in der genannten Funktion
    (DATEN, DATEN.replace("COUNT(*)", "COUNT(id)"), True),                 # in einer anderen
    (DATEN, DATEN + "\necho 'fertig';\n", True),                           # die Datei würde erst dadurch zur Seite
], ids=["Seite", "Seite nur aus Code", "genannte Funktion", "andere Funktion", "wird zur Seite"])
def test_was_als_ausserhalb_zaehlt(vorher, nachher, ausserhalb):
    assert vorher != nachher
    assert phpteile.ausserhalb(vorher, nachher, ["eintrag_loeschen"]) is ausserhalb
