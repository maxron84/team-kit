"""Welle S107 (Kit-BL-733): Zu jeder Seite führt ein Weg, und der Plan sagt nur, was am Ende stimmt.

DER ANLASS (2026-12-29, Probe des Kits: die zweite Kaskade in einem kleinen Projekt in PHP)
    Die Sammlung für Rezepte war fertig, 70 Tests grün, Harry und Marv ohne Fund. Von Hand bedient fehlte ihr der
    Anfang: Zur Seite „Neues Rezept“ führte von nirgends ein Verweis, der Mensch hätte die Adresse kennen und eintippen
    müssen. Die Tests rufen jede Seite selbst auf, darum fiel es keinem auf.
    Im selben Lauf stand im Plan „Behoben ist: /index.php löscht schon, wenn jemand die Adresse öffnet“, gebaut war es
    nicht: Ein alter Test ruft die Adresse so auf, und wegen ihm nahm der Plan die Reparatur eine Minute später zurück.

GEPRÜFT
    Ohne PHP: wer einen Zugang hat (Verweis, Umweg, gemeinsamer Kopf, Liste, JavaScript, Weiterleitung, Ordner) und was
    keiner braucht; mehrere Seiten, die einander nennen, sind ein Fund; der Fund und wer ihn bekommt; welche Adresse ein
    Test festhält; der Satz im Plan. Mit PHP: Der Test des Kits ist vorher rot und nachher grün, und die Probe meldet
    es; der Weg im Plan läuft mit einer Attrappe des Modells, die Antwort prüft das echte PHP.
"""
import absturzprobe
import planer
import pytest
import wege
from absturzprobe import Absturz, Fall
from test_bl582_s84a_php_und_mariadb import MARIADB, PHP, _projekt, _pytest, _schreibe
from test_bl675_s93_die_app_schon_im_plan import modell  # noqa: F401
from test_bl718_s105_die_seiten_schon_im_plan import _plan

KOPF = "<?php\ndeclare(strict_types=1);\n"
LISTE = KOPF + "OBEN?>\n<!doctype html>\n<title>Meine Rezepte</title>\n<h1>Meine Rezepte</h1>\nMITTE"
NEU = KOPF + ('$titel = is_string($_POST["titel"] ?? null) ? trim($_POST["titel"]) : "";\n?>\n<h1>Neues Rezept</h1>\n'
              '<form method="post" action="/rezept_neu.php"><input name="titel"><button>Speichern</button></form>\n'
              '<p><a href="/index.php">Zur Liste</a></p>\n')
VERWEIS = '<p><a href="/rezept_neu.php">Neues Rezept</a></p>\n'


def _dateien(mitte="", oben="", **weitere):
    return {"src/index.php": LISTE.replace("OBEN", oben).replace("MITTE", mitte), "src/rezept_neu.php": NEU,
            **{name.replace("__", "/") + ".php": text for name, text in weitere.items()}}


def _ohne(wurzel, dateien):
    for name, text in dateien.items():
        _schreibe(wurzel, name, text)
    return absturzprobe._ohne_zugang(wurzel, absturzprobe.seiten(wurzel))


def test_zu_neues_rezept_fuehrt_nichts(tmp_path):
    a, = _ohne(tmp_path, _dateien())
    a.dateien = absturzprobe._dateien_des_fixes(tmp_path, a)
    assert (a.art, a.seite, a.muster, a.satz, a.schweregrad, a.dateien) == (
        "zugang", "/rezept_neu.php", "/index.php", "Neues Rezept", "hoch", ["src/index.php"])
    f = planer._seiten_fund(a)
    assert f.startswith("- Zu /rezept_neu.php führt kein Verweis und kein Knopf\n  So geschieht es: 1. /index.php öffnen.")
    assert '<a href="/rezept_neu.php">Neues Rezept</a>, auch wenn noch nichts eingetragen ist' in f
    assert "Adresse kennen und eintippen" in f
    assert planer._stellen(a, {"src/rezept_neu.php": 0, "src/index.php": 1}, ["", ""]) == [1], "die Startseite"
    assert planer._stellen(a, {"src/rezept_neu.php": 0}, [""]) == [None], "nicht im Plan: offen, nach dem Bau Frank"


@pytest.mark.parametrize("dateien", [
    _dateien(VERWEIS),
    _dateien('<form action="/rezept_neu.php"><button>Neu</button></form>\n'),
    _dateien('<a href="/hilfe.php">Hilfe</a>\n', src__hilfe=LISTE.replace("OBEN", "").replace("MITTE", VERWEIS)),
    _dateien(oben="require __DIR__ . '/teile/kopf.php';\n", src__teile__kopf="<?php\nfunction kopf(): void { ?>\n"
             "<a href='rezept_neu.php'>Neu</a>\n<?php }\n"),
    _dateien("<?php foreach (['index' => 'Liste', 'rezept_neu' => 'Neu'] as $s => $n): ?>"
             "<a href=\"/<?= $s ?>.php\"><?= $n ?></a><?php endforeach; ?>\n"),
    _dateien(oben="if (!is_file('rezepte.txt')) {\n    header('Location: /rezept_neu.php');\n    exit;\n}\n"),
    {**_dateien(), "src/js/menue.js": "neu.onclick = () => { location.href = '/rezept_neu.php'; };\n"},
], ids=["Verweis", "Knopf", "Umweg", "gemeinsamer Kopf", "Liste von Verweisen", "Weiterleitung", "JavaScript"])
def test_hier_fuehrt_ein_weg_hin(tmp_path, dateien):
    assert _ohne(tmp_path, dateien) == []


ZEIGT = "<!doctype html>\n<h1>Seite</h1>\n"


@pytest.mark.parametrize("dateien", [
    {"src/rezept_neu.php": NEU},
    {"src/index.php": KOPF + "header('Location: /rezept_neu.php');\n", "src/rezept_neu.php": NEU},
    _dateien(VERWEIS, src__daten_holen=KOPF + "echo json_encode([1, 2]);\n"),
    _dateien(VERWEIS, **{"src__404": ZEIGT, "src__fehler": ZEIGT, "src__einrichten": ZEIGT}),
    _dateien(VERWEIS + '<a href="/verwaltung/">Verwaltung</a>\n', src__verwaltung__index=ZEIGT),
    {**_dateien(), "plans/team-kaskade-1-rezepte/auftrag.md":
     "# Rezepte\n- Zu `src/rezept_neu.php` führt kein Verweis, nur der Betreiber kennt die Adresse.\n"},
], ids=["keine Startseite", "Start leitet nur weiter", "ohne HTML", "Fehler und Einrichtung", "Ordner", "so gewollt"])
def test_das_braucht_keinen_verweis(tmp_path, dateien):
    assert _ohne(tmp_path, dateien) == []


def test_seiten_die_einander_nennen_sind_ein_fund(tmp_path):
    """Fehlt der Verweis zur ersten, sind mit ihm auch die übrigen da."""
    dateien = _dateien(src__a_drucken=ZEIGT, src__bericht=ZEIGT + '<a href="/a_drucken.php">Drucken</a>\n')
    funde = _ohne(tmp_path, {**dateien, "src/index.php": dateien["src/index.php"] + VERWEIS})
    assert [a.seite for a in funde] == ["/bericht.php"]
    assert funde[0].satz == "Seite"


@PHP
def test_sein_test_ist_vorher_rot_und_nachher_gruen(tmp_path):
    a, = _ohne(tmp_path, _dateien())
    _projekt(tmp_path, {"tests/test_hm1.py": absturzprobe.reproducer(a, "HM-1")})
    vorher = _pytest(tmp_path)
    assert "1 failed" in vorher.stdout and "rezept_neu.php" in vorher.stdout, vorher.stdout[-1500:]
    _schreibe(tmp_path, "src/index.php", _dateien(VERWEIS)["src/index.php"])
    nachher = _pytest(tmp_path)
    assert nachher.returncode == 0 and "1 passed" in nachher.stdout, nachher.stdout[-1500:]


@MARIADB
def test_die_probe_meldet_es(tmp_path):
    _projekt(tmp_path, _dateien())
    funde, satz = absturzprobe.probe(tmp_path)
    assert [a.art for a in funde] == ["zugang"]
    assert satz.endswith("kein Absturz; dorthin führt kein Verweis: /rezept_neu.php")
    _schreibe(tmp_path, "src/index.php", _dateien(VERWEIS)["src/index.php"])
    funde, satz = absturzprobe.probe(tmp_path)
    assert funde == [] and "Verweis" not in satz


# --- Was ein alter Test festhält, und was der Plan am Ende sagt --------------------------------------------------------

def _adresse(pfad="/index.php?loeschen=1", feld="loeschen"):
    return Absturz("adresse", "/index.php", ("", "", "", 0), [Fall(pfad, None, feld, "1")], dateien=["src/index.php"])


@pytest.mark.parametrize("ruf, haelt", [
    ('seite("/index.php", get={"loeschen": str(nummer)}, db=db)', True),
    ('seite("/index.php?loeschen=1", db=db)', True),
    ('seite("/index.php?suche=x&loeschen=1", db=db)', True),
    ('seite("/index.php", post={"loeschen": "1"}, db=db)', False),
    ('seite("/index.php", get={"suche": "x"}, db=db)', False),
    ('seite("/anders.php", get={"loeschen": "1"}, db=db)', False)])
def test_ein_test_haelt_an_der_adresse_fest(tmp_path, monkeypatch, ruf, haelt):
    """Dann stellt der Plan sie nicht um: Der Test wäre danach rot, und bestand_vorab nähme es wieder zurück."""
    _schreibe(tmp_path, "tests/test_k1_stufe5.py", f"def test_loeschen():\n    html = {ruf}.html\n")
    a = _adresse()
    assert absturzprobe.gehalten(tmp_path, a) is haelt
    monkeypatch.setattr(absturzprobe, "probe", lambda *_, **__: ([a], "Absturzprobe: 1 Seite"))
    _, schnitt, texte = _plan({"src/index.php": KOPF})
    assert planer._app_proben(tmp_path, schnitt, texte, "php") == [(None if haelt else 0, a)]


def test_nur_eine_adresse_haelt_ein_test_fest(tmp_path):
    _schreibe(tmp_path, "tests/test_a.py", 'seite("/index.php", get={"loeschen": "1"})\n')
    assert not absturzprobe.gehalten(tmp_path, Absturz("zugang", "/index.php", ("", "", "", 0), [Fall("/index.php")]))


def test_mehrere_angaben_in_der_adresse(tmp_path):
    _schreibe(tmp_path, "tests/test_a.py", 'seite("/index.php", get={"loeschen": "1", "suche": "x"})\n')
    assert absturzprobe.gehalten(tmp_path, _adresse("/index.php?loeschen=1&suche=x", "loeschen und suche"))


NIMMT_ZURUECK, REPARIERT, KAPUTT = "zurückgenommen", "repariert", "kaputt"


@PHP
@pytest.mark.parametrize("spaeter, noch, behoben, offen, laeufe", [
    (REPARIERT, [], ["/index.php"], [], 2),
    (NIMMT_ZURUECK, ["/index.php"], [], ["/index.php"], 3),
    ("anders, aber gut", [], ["/index.php"], [], 3),
    (NIMMT_ZURUECK, None, None, None, 3)],
    ids=["unverändert", "zurückgenommen", "noch einmal geändert", "Probe läuft nicht"])
def test_der_plan_sagt_was_am_ende_stimmt(tmp_path, modell, monkeypatch, spaeter, noch, behoben, offen, laeufe):  # noqa: F811
    """app_vorab ließ eine Vorlage richten, danach änderte der Plan sie noch einmal."""
    a, schnitt, texte = _plan({"src/index.php": KOPF + f"// {KAPUTT}\n"})
    gezaehlt = []

    def probe(wurzel, zeit_s=None, stufen=None):
        gezaehlt.append(stufen)
        namen = {1: ["/index.php"], 2: []}.get(len(gezaehlt), noch)
        if namen is None:
            raise RuntimeError("kein MariaDB")
        return [Absturz("oeffnen", n, ("Error", "x", "/src/index.php", 3), [Fall(n)], dateien=["src/index.php"])
                for n in namen], "Absturzprobe: 1 Seite"
    monkeypatch.setattr(absturzprobe, "probe", probe)
    monkeypatch.setattr(planer, "_richten", lambda a, wurzel, notizen, text, *_: text)
    modell.antworten = [texte[0].replace(KAPUTT, REPARIERT)]
    planer.app_vorab(tmp_path, a, "http://x", tmp_path / "notizen", schnitt, texte)
    satz = "/index.php stürzt beim Öffnen ab"
    assert a["app_vorab"] == ([satz], []) and REPARIERT in texte[0]
    texte[0] = texte[0].replace(REPARIERT, spaeter)
    (tmp_path / "plans").mkdir(exist_ok=True)
    planer.app_nachsehen(tmp_path, a, schnitt, texte, ["naht: x"])
    assert len(gezaehlt) == laeufe
    plan = tmp_path / a["plan"]
    if behoben is None:
        assert "app_vorab" not in a and "Kit-BL-718" not in plan.read_text(encoding="utf-8")
        return
    assert a["app_vorab"] == ([satz] * bool(behoben), [satz] * bool(offen))
    assert plan.exists() is (laeufe == 3)
    if offen:
        text = plan.read_text(encoding="utf-8")
        assert f"Offen ist: {satz}." in text and "Behoben ist" not in text


def test_ohne_probe_gibt_es_nichts_nachzusehen(tmp_path):
    a, schnitt, texte = _plan({"src/index.php": KOPF})
    planer.app_nachsehen(tmp_path, a, schnitt, texte, [])
    assert "app_vorab" not in a and not (tmp_path / a["plan"]).exists()


def test_der_satz_zur_adresse_nennt_den_ausweg():
    satz = planer.app_annahme([], [absturzprobe.titel(_adresse())], "php")
    assert "denn Tests halten daran fest" in satz and "gehört das in einen Auftrag" in satz
    assert wege.SPRACHEN["php"].name == "php"
