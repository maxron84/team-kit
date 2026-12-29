"""Welle S105 (Kit-BL-718): Das Kit füllt die Formulare einer Anwendung in PHP schon aus dem Plan aus.

DER ANLASS (2026-12-28, Probe des Kits: ein kleines Projekt in PHP vom ersten Satz an)
    Der Plan stand nach zehn Minuten, der Bau nach vier. Dann fand die Absturzprobe auf drei Seiten zehn Ursachen für
    einen Absturz: Jede Seite las ihre Felder mit $_POST['name'] ?? '' und stürzte bei name[]=x ab, und keine prüfte die
    Länge, obwohl die Spalte 200 Zeichen fasst. Beides sagen die Karten. Frank bekam für jede Ursache einen Auftrag mit
    einem eigenen Test. An den Vorlagen findet die Probe dieselben Ursachen in vier Sekunden, ohne Modell, und jede
    Seite bekommt ihre auf einmal.

WAS DER OWNER SAGTE
    „Vor allem was erheblich Verzögerungen wie heute angeht, und allgemeine unnötige Verzögerungen, das ist
    selbstredend zu beheben.“

GEPRÜFT
    Der ganze Weg mit MariaDB, die Antworten des Modells als Attrappe: Ein Plan ohne gebaute Anwendung, sechs Ursachen;
    jede Stufe, die etwas richten kann, bekommt ihre Funde in einer Anfrage, danach stürzt nichts mehr ab, und im
    Projekt ändert sich nichts. Mit einer Attrappe der Probe: welche Stufe einen Fund bekommt. Der Plan sagt, was
    behoben und was offen ist.
"""
import contextlib
from types import SimpleNamespace

import absturzprobe
import planer
import pytest
import wege
from absturzprobe import Absturz, Fall
from test_bl582_s84a_php_und_mariadb import MARIADB
from test_bl626_bl633_s90_das_kit_probiert_selbst_aus import KAPUTT, _richtig, _vorlage
from test_bl675_s93_die_app_schon_im_plan import modell  # noqa: F401

PHP = wege.SPRACHEN["php"]
RUMPF = "## Lage\n\nNeu.\n\n## Schnittstelle\n\n- Eine Liste mit dem Vorrat.\n"
LISTE = ("TypeError", "trim(): Argument #1 ($string) must be of type string, array given", "/src/neu.php", "9")
ZU_LANG = ("PDOException", "SQLSTATE[22001]: 1406 Data too long for column 'name' at row 1", "/src/daten/vorrat.php",
           "25")


def _plan(dateien):
    a = {"plan": "plans/team-kaskade-1-vorrat.md", "pfad": "plans/team-kaskade-1-vorrat/auftrag.md", "rumpf": RUMPF,
         "text": RUMPF, "dateien": [], "sprache": PHP,
         "kopf": {"Plan": "Kaskade 1 — Vorrat", "Typ": "Bau", "Auftrag": "Ein Vorrat.", "Vorbild": "keins"}}
    schnitt = [{"nr": i, "titel": f"Datei {i}", "neu": True, "datei": d, "funktionen": [], "inhalt": "Ihr Code."}
               for i, d in enumerate(dateien, 1)]
    return a, schnitt, [_vorlage(code) for code in dateien.values()]


@MARIADB
def test_was_beim_ausfuellen_abstuerzt_richtet_schon_der_plan(tmp_path, modell, capsys):  # noqa: F811
    a, schnitt, texte = _plan(KAPUTT)
    namen, gut = list(KAPUTT), _richtig()
    betroffen = ["src/logik/eingabe.php", "src/index.php", "src/neu.php", "src/aendern.php", "src/loeschen.php",
                 "src/bericht.php"]
    modell.antworten = [_vorlage(gut[d]) for d in betroffen]
    planer.app_vorab(tmp_path, a, "http://x", tmp_path / "notizen", schnitt, texte)
    aus = capsys.readouterr().err
    assert "werkbank: plan: Das Kit ruft die Seiten aus den Vorlagen auf und füllt ihre Formulare aus" in aus
    assert "6 Ursachen für einen Absturz (Kit-BL-718)" in aus and "kein Absturz (Kit-BL-718)" in aus, aus
    behoben, offen = a["app_vorab"]
    assert len(behoben) == 6 and offen == [] and "/bericht.php stürzt beim Öffnen ab" in behoben
    assert len(modell.anfragen) == len(betroffen) and not modell.antworten, "je Stufe eine Anfrage mit allen Funden"
    for d, anfrage in zip(betroffen, modell.anfragen):
        assert texte[namen.index(d)] == _vorlage(gut[d]).strip(), d
        assert "is_string($_POST['name'] ?? null)" in anfrage and "Namen, Parameter und Rückgaben bleiben" in anfrage
        assert "steht bei den übrigen" not in anfrage, "eine Stufe schreibt nur ihre Datei"
    regel, liste, neu = modell.anfragen[:3]
    assert "stürzen bei manchen Werten für menge ab" in regel and "INT und fasst" in regel, "die gemeinsame Prüfung"
    assert "stürzt bei manchen Werten für seit ab" in liste and "Ohne Datenbank" in liste, "alles auf einmal"
    assert "wenn name vorher einen extremen Wert bekam" in neu and "für menge ab" not in neu
    assert not (tmp_path / "src").exists(), "im Projekt steht davon noch nichts"
    assert planer.plan_text(a, schnitt, texte, ["naht: x"]).endswith("(Kit-BL-718)\n")


def _absturz(art, grund, *dateien, seiten=("/neu.php",)):
    return Absturz(art, seiten[0], grund, [Fall(s, {"name": "x"}, "name", "x" * 300, True, grund=grund)
                                           for s in seiten], dateien=list(dateien))


NEU, AENDERN, INDEX, REGEL = "src/neu.php", "src/aendern.php", "src/index.php", "src/logik/eingabe.php"
PRUEFT, RECHNET = "function vorrat_fehler(array $e): array", "function betrag_text(int $cent): string"


@pytest.mark.parametrize("absturz, regel, stellen", [
    (_absturz("eingabe", LISTE, NEU, AENDERN, REGEL, seiten=("/neu.php", "/aendern.php")), PRUEFT, [1, 2]),
    (_absturz("eingabe", ZU_LANG, NEU, AENDERN, REGEL, seiten=("/neu.php", "/aendern.php")), PRUEFT, [0]),
    (_absturz("eingabe", ZU_LANG, NEU, AENDERN, REGEL, seiten=("/neu.php", "/aendern.php")), RECHNET, [1, 2]),
    (_absturz("eingabe", ZU_LANG, NEU), PRUEFT, [1]),
    (_absturz("ohne-db", ZU_LANG, NEU, AENDERN, INDEX), PRUEFT, [1, 2, 3]),
    (_absturz("verweis", LISTE, INDEX, "src/daten/vorrat.php", REGEL, seiten=("/index.php",)), PRUEFT, [3]),
    (_absturz("oeffnen", LISTE, INDEX, REGEL, seiten=("/index.php",)), PRUEFT, [3]),
    (_absturz("schreibweise", LISTE, "src/alt.php", REGEL), PRUEFT, [0]),
    (_absturz("eingabe", LISTE, "src/alt.php"), PRUEFT, [None]),
], ids=["Liste", "zu lang mit Prüfung", "zu lang ohne Prüfung", "zu lang ohne logik", "ohne Datenbank", "Adresse",
        "Öffnen", "nur logik im Plan", "keine Stufe"])
def test_welche_stufe_einen_fund_bekommt(absturz, regel, stellen):
    wo = {REGEL: 0, NEU: 1, AENDERN: 2, INDEX: 3}
    assert planer._stellen(absturz, wo, [regel, "", "", ""]) == stellen


@pytest.mark.parametrize("ergebnis", [
    RuntimeError("kein MariaDB"), ([], ""), ([], "Absturzprobe: keine Seite unter src/")],
    ids=["wirft", "nichts", "keine Seite"])
def test_die_probe_haelt_den_plan_nie_auf(tmp_path, modell, monkeypatch, capsys, ergebnis):  # noqa: F811
    def probe(wurzel, zeit_s=None, stufen=None):
        if isinstance(ergebnis, Exception):
            raise ergebnis
        return ergebnis
    monkeypatch.setattr(absturzprobe, "probe", probe)
    a, schnitt, texte = _plan({NEU: "<?php\n"})
    vorher = list(texte)
    planer.app_vorab(tmp_path, a, "http://x", tmp_path / "notizen", schnitt, texte)
    assert texte == vorher and modell.anfragen == [] and "app_vorab" not in a
    assert ("Absturzprobe: nicht gelaufen, RuntimeError: kein MariaDB (Kit-BL-718)" in capsys.readouterr().err) is (
        isinstance(ergebnis, RuntimeError))


@pytest.mark.parametrize("status, fragt", [("überholt", False), ("offen", False), ("erledigt (S1)", True)])
def test_was_im_beutebuch_steht_zaehlt_hier_nicht(tmp_path, monkeypatch, status, fragt):
    a = _absturz("eingabe", ZU_LANG, NEU)
    (tmp_path / "plans").mkdir()
    (tmp_path / "plans" / "beutebuch.md").write_text(
        f"### HM-3 — {absturzprobe.titel(a)}\n- **Status**: {status}\n", encoding="utf-8")
    monkeypatch.setattr(absturzprobe, "probe", lambda *_, **__: ([a], "Absturzprobe: 1 Seite"))
    _, schnitt, texte = _plan({NEU: "<?php\n"})
    assert planer._app_proben(tmp_path, schnitt, texte, "php") == ([(0, a)] if fragt else [])


def test_eine_vorlage_die_nicht_passt_haelt_nichts_auf(tmp_path):
    abstuerze, satz = absturzprobe.probe(tmp_path, stufen=[("../weg.php", "<?php\n", True)])
    assert abstuerze == [] and satz.startswith("Absturzprobe: nicht gelaufen, ../weg.php: Pfad verlässt die Kopie")


@pytest.mark.parametrize("typ, satz", [
    ("text", "Die Spalte rezept.name ist TEXT und fasst 65535 Bytes (strlen), ein Umlaut zählt zwei."),
    ("varchar(200)", "Die Spalte rezept.name fasst 200 Zeichen."), ("longtext", "")])
def test_auch_eine_lange_spalte_sagt_was_sie_fasst(typ, satz):
    lauf = SimpleNamespace(weg=[], datenbank=lambda: contextlib.nullcontext("db"),
                           b=SimpleNamespace(abfrage=lambda *_: [{"t": "rezept", "typ": typ}]))
    assert absturzprobe._grenze(lauf, _absturz("eingabe", ZU_LANG, NEU)) == satz


def test_was_behoben_und_was_offen_ist():
    assert planer.app_annahme(["/neu.php stürzt bei manchen Werten für name ab"], ["/index.php stürzt beim Öffnen ab"],
                              "php") == (
        "- Bevor etwas gebaut war, hat das Kit die Seiten aus diesem Plan schon aufgerufen und ihre Formulare "
        "ausgefüllt. Behoben ist: /neu.php stürzt bei manchen Werten für name ab. Offen ist: /index.php stürzt beim "
        "Öffnen ab. Das findet es nach dem Bau wieder, und Frank behebt es. (Kit-BL-718)\n")
