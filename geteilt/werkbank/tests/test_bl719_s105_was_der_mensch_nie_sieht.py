"""Welle S105 (Kit-BL-719): Leitet eine Seite mit einem Text weiter, den die Zielseite nicht liest, merkt es das Kit.

DER ANLASS (2026-12-28, Probe des Kits: ein kleines Projekt in PHP vom ersten Satz an)
    Der Auftrag wollte nach dem Löschen „Rezept gelöscht.“ über der Liste sehen. Die Seite mit dem Knopf leitete nach
    /index.php?meldung=… weiter, die Liste las meldung nie. Jede Stufe hatte ihren grünen Test, Harry und Marv prüften
    sieben Punkte und fanden nichts; gemerkt hätte es erst der Mensch in der Handabnahme.

GEPRÜFT
    Welche Weiterleitung zählt und welche nicht: ein Text im Code oder aus einer Variable, ein Kürzel, eine Nummer, eine
    Seite, die ihn liest, auch über eine Funktion. Der Fund, sein Test (vorher rot, nachher grün) und die Stufe, die ihn
    im Plan richtet: die Zielseite.
"""
import absturzprobe
import planer
import pytest
from test_bl582_s84a_php_und_mariadb import MARIADB, PHP, _projekt, _schreibe
from test_bl626_bl633_s90_das_kit_probiert_selbst_aus import _pytest

WEG = """<?php
declare(strict_types=1);

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    header(ZIEL, true, 303);
    exit;
}
?>
<form method="post" action="/weg.php"><button type="submit">Löschen</button></form>
"""
LISTE = """<?php
declare(strict_types=1);
VORNE?>
<h1>Liste</h1>
<a href="/weg.php">Weg</a>
MITTE"""
LIEST = ("$meldung = is_string($_GET['meldung'] ?? null) ? $_GET['meldung'] : '';\n",
         "<p><?= htmlspecialchars($meldung) ?></p>\n")
GELOESCHT = "'Location: /index.php?meldung=' . rawurlencode('Rezept gelöscht.')"


def _dateien(ziel=GELOESCHT, vorne="", mitte="", weitere=()):
    return {"src/index.php": LISTE.replace("VORNE", vorne).replace("MITTE", mitte),
            "src/weg.php": WEG.replace("ZIEL", ziel), **dict(weitere)}


def _verloren(wurzel, dateien):
    _projekt(wurzel, dateien)
    return absturzprobe._verloren(wurzel, absturzprobe.seiten(wurzel))


@pytest.mark.parametrize("ziel, text", [
    (GELOESCHT, "Rezept gelöscht."),
    ('"Location: /index.php?meldung=" . urlencode("Weg damit!")', "Weg damit!"),
    ("'Location: index.php?meldung=Rezept+gel%C3%B6scht.'", "Rezept gelöscht."),
    ("'Location: /?hinweis=' . rawurlencode('Ist weg.')", "Ist weg."),
    ("'Location: /index.php?id=' . $id . '&meldung=' . rawurlencode($text)", absturzprobe.STEHT_DA),
    ('"Location: /index.php?meldung=" . rawurlencode("Rezept $name gelöscht.")', absturzprobe.STEHT_DA),
])
def test_dieser_text_kommt_nie_an(tmp_path, ziel, text):
    """Eine Klasse im Stil, die so heißt wie die Angabe, liest sie nicht; so übersah es die Probe in der Sprachrunde."""
    fund, = _verloren(tmp_path, _dateien(ziel, mitte='<p class="meldung" id="hinweis">Gelöscht.</p>\n'))
    assert (fund.art, fund.seite, fund.muster, fund.faelle[0].wert) == ("verloren", "/index.php", "/weg.php", text)
    assert fund.schweregrad == "mittel"


@pytest.mark.parametrize("dateien", [
    _dateien(vorne=LIEST[0], mitte=LIEST[1]),
    _dateien("'Location: /index.php?ok=1'"), _dateien("'Location: /index.php?id=' . $id"),
    _dateien("'Location: /index.php'"), _dateien("'Location: /fehlt.php?meldung=' . rawurlencode('Ist weg.')"),
    _dateien("'Location: https://example.org/?text=' . rawurlencode('Ist weg.')"),
    _dateien(vorne="require_once __DIR__ . '/logik/meldung.php';\n", weitere={
        "src/logik/meldung.php": "<?php\nfunction meldung(array $g): string\n{\n    return $g['meldung'];\n}\n"}),
    _dateien(vorne="foreach ($_GET as $name => $wert) {\n    echo htmlspecialchars($wert);\n}\n"),
], ids=["liest ihn", "Kürzel", "Nummer", "ohne Angabe", "keine Seite", "andere Seite im Netz", "liest ihn in logik",
        "liest alles"])
def test_hier_fehlt_nichts(tmp_path, dateien):
    assert _verloren(tmp_path, dateien) == []


def test_der_fund_sagt_was_der_mensch_nicht_sieht(tmp_path):
    a, = _verloren(tmp_path, _dateien())
    a.dateien = absturzprobe._dateien_des_fixes(tmp_path, a)
    assert a.dateien == ["src/index.php"], "zeigen muss ihn die Zielseite"
    f = absturzprobe.fund(a)
    assert f["titel"] == "/index.php zeigt den Text nicht, mit dem /weg.php weiterleitet: meldung"
    assert f["Reproschritte"] == ["/index.php?meldung=Rezept%20gel%C3%B6scht. öffnen, wohin /weg.php weiterleitet "
                                  "(meldung = Rezept gelöscht.)"]
    assert f["Erwartung"][0].startswith('Zusicherung "Was /weg.php mitgibt, sieht der Mensch": /index.php liest ')
    assert "der Mensch sieht ihn nie" in f["Realität"][0]
    assert planer._stellen(a, {"src/weg.php": 0, "src/index.php": 1}, ["", ""]) == [1]
    assert planer._seiten_fund(a).startswith(f"- {f['titel']}\n  So geschieht es: /index.php?meldung=")


@PHP
def test_sein_test_ist_vorher_rot_und_nachher_gruen(tmp_path):
    a, = _verloren(tmp_path, _dateien())
    _schreibe(tmp_path, "tests/test_hm1.py", absturzprobe.reproducer(a, "HM-1"))
    vorher = _pytest(tmp_path)
    assert "1 failed" in vorher.stdout and "Rezept gelöscht." in vorher.stdout, vorher.stdout[-1500:]
    _schreibe(tmp_path, "src/index.php", _dateien(vorne=LIEST[0], mitte=LIEST[1])["src/index.php"])
    nachher = _pytest(tmp_path)
    assert nachher.returncode == 0 and "1 passed" in nachher.stdout, nachher.stdout[-1500:]
    _schreibe(tmp_path, "src/index.php", _dateien(mitte="<p>Rezept gelöscht.</p>\n")["src/index.php"])
    assert "1 failed" in _pytest(tmp_path).stdout, "fest hingeschrieben gilt nicht"


@MARIADB
def test_die_probe_meldet_es_neben_den_abstuerzen(tmp_path):
    _projekt(tmp_path, _dateien())
    funde, satz = absturzprobe.probe(tmp_path)
    assert [a.art for a in funde] == ["verloren"]
    assert "kein Absturz; diesen Text sieht niemand: /index.php, meldung" in satz
    _projekt(tmp_path, _dateien(vorne=LIEST[0], mitte=LIEST[1]))
    assert absturzprobe.probe(tmp_path)[0] == []
