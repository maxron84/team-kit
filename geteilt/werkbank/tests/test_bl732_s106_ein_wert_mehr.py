"""Welle S106 (Kit-BL-732): Eine Funktion bekommt in der zweiten Kaskade einen Wert mehr, und es läuft trotzdem weiter.

DER ANLASS (2026-12-29, zweite Kaskade einer Einkaufsliste in JavaScript mit dem echten Modell)
    „Als Nächstes möchte ich zu jeder Sache eine Menge eintragen.“ Der Auftrag gab hoereZu(form, feld, beiEingabe) ein
    Feld mehr mit, vor dem Rückruf. plan verlangte vom alten Test einen Aufruf, der zu beiden Fassungen passt, fragte
    dreimal und gab nach elf Minuten auf. Ein fertiger Plan wäre in bau stehen geblieben: Bis zur Stufe von main.js ruft
    main.js die Funktion wie bisher, und einen Test der Seite, den die erste Stufe rot macht, sah plan gar nicht.

WAS HIER GEPRÜFT WIRD
    (1) aufrufe: die Parameter einer Funktion, ob ein alter Aufruf noch geht, der Auftrag umgestellt, wer sie ruft.
    (2) plan sagt es dem Modell vorher und nimmt keinen Code, der einen alten Aufruf bricht.
    (3) plan sieht die alten Tests, die eine Datei nur über andere erreichen.
    (4) Geht der alte Aufruf wirklich nicht mehr, gilt ein angepasster Fall nur nach der Stufe.
"""
import pytest

import aufrufe
import planer
import wege
from test_bl452_bl454_s29_was_kaskade3_zeigte import KOPF, PLAN, Z, _git, _schreibe, modell  # noqa: F401

PY, JS, PHP = (wege.SPRACHEN[n] for n in ("python", "js", "php"))
ANSICHT = "src/oberflaeche/ansicht.js"
SEITE = {
    "src/index.html": '<ul id="liste"></ul>\n<script type="module" src="main.js"></script>\n',
    "src/main.js": ('import { hoch } from "./logik/posten.js";\nimport { hoereZu } from "./oberflaeche/ansicht.js";\n\n'
                    "// hoereZu meldet den Namen\nconst form = document.getElementById(\"hinzu\");\n"
                    "hoereZu(form, form.feld, (name) => hoch([], name));\n"),
    ANSICHT: "export function hoereZu(form, feld, beiEingabe) {\n  beiEingabe(feld.value);\n}\n",
    "src/logik/posten.js": "export function hoch(liste, name) {\n  return [...liste, { name }];\n}\n",
    "tests/test_seite.py": 'def test_seite():\n    assert "src/index.html"\n',
    "tests/test_ansicht.py": 'def test_ansicht():\n    assert "src/oberflaeche/ansicht.js"\n',
    "tests/test_fremd.py": "def test_fremd():\n    assert 1\n",
}


@pytest.fixture
def seite(tmp_path):
    for name, text in SEITE.items():
        _schreibe(tmp_path, name, text)
    return tmp_path


# --- (1) aufrufe ------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("sprache, text, erwartet", [
    (JS, "export function hoereZu(form, { feld, menge }, ruf = (a, b) => a) {", {"hoereZu": [
        "form", "{ feld, menge }", "ruf = (a, b) => a"]}),
    (JS, "export const summe = (a, b = 1) => a + b;\nconst GRENZE = (3 + 4);\nlet n = 1;\n", {"summe": ["a", "b = 1"]}),
    (JS, "export default async function f(\n  a,\n  ...rest\n) {}\n", {"f": ["a", "...rest"]}),
    (PY, "def lade(pfad: str, *, teile: dict[str, int] = {}, wer=\",\") -> list:\n    pass\n", {"lade": [
        "pfad: str", "*", "teile: dict[str, int] = {}", 'wer=","']}),
    (PHP, "function speichere(PDO $db, ?string $name = null, array ...$rest): int\n{\n", {"speichere": [
        "PDO $db", "?string $name = null", "array ...$rest"]}),
])
def test_die_parameter_einer_funktion(sprache, text, erwartet):
    assert aufrufe.koepfe(sprache, text) == erwartet


@pytest.mark.parametrize("sprache, alt, neu, bricht", [
    (JS, "form, feld, beiEingabe", "form, feld, menge, beiEingabe", True),
    (JS, "form, feld, beiEingabe", "form, feld, beiEingabe, menge", True),
    (JS, "form, feld, beiEingabe", "form, feld, beiEingabe, menge = null", False),
    (JS, "liste, name", "posten, wort", False),  # andere Namen an derselben Stelle
    (JS, "a, b", "a", False),
    (PY, "a, b", "a", True),
    (PY, "a", "a, *, b=1", False),
    (PY, "a, b=1", "a, b", True),
    (PHP, "PDO $db", "PDO $db, string $art", True),
    (PHP, "PDO $db", "PDO $db, string $art = ''", False),
])
def test_ob_ein_alter_aufruf_noch_geht(sprache, alt, neu, bricht):
    assert aufrufe.unvertraeglich(sprache, aufrufe.parameter(alt), aufrufe.parameter(neu)) is bricht


@pytest.mark.parametrize("sprache, alt, neu, soll", [
    (JS, "form, feld, beiEingabe", "form: HTMLFormElement, feld: HTMLInputElement, menge: HTMLInputElement, beiEingabe: Function",
     "form: HTMLFormElement, feld: HTMLInputElement, beiEingabe: Function, menge: HTMLInputElement = null"),
    (JS, "liste, name", "liste: Object[], name: string, menge: string, wie: number, an: boolean",
     'liste: Object[], name: string, menge: string = "", wie: number = 0, an: boolean = false'),
    (PY, "liste, name", "liste: list, menge: str, name: str, frist: date, wer: Wer | None",
     'liste: list, name: str, menge: str = "", frist: date | None = None, wer: Wer | None = None'),
    (PHP, "PDO $db, string $name", "PDO $db, string $art, string $name, Rezept $rezept, array $teile",
     "PDO $db, string $name, string $art = '', ?Rezept $rezept = null, array $teile = []"),
    (JS, "liste, name", "liste, posten", None),  # ein alter fehlt: Das ist kein Wert dazu
])
def test_ein_neuer_wert_steht_hinten_und_hat_eine_vorgabe(sprache, alt, neu, soll):
    neu = aufrufe.umgestellt(sprache, aufrufe.parameter(alt), aufrufe.parameter(neu))
    assert neu == (soll and aufrufe.parameter(soll))


def test_der_auftrag_wird_umgestellt_bevor_das_modell_ihn_liest(seite):
    text = ("`hoereZu(form: HTMLFormElement, feld: HTMLInputElement, menge: HTMLInputElement,\n  beiEingabe: Function): "
            "void` übergibt Name und Menge.\n`hoch(liste, name)` bleibt, `neu(name, id, menge)` kommt dazu, etwa "
            "hoch([], \"Milch\", 2).\n")
    neu, was = aufrufe.angleichen(seite, JS, text)
    assert neu == text.replace("menge: HTMLInputElement,\n  beiEingabe: Function)",
                               "beiEingabe: Function, menge: HTMLInputElement = null)")
    assert [w[0] for w in was] == ["hoereZu"]
    assert "hoereZu(form: HTMLFormElement, feld: HTMLInputElement, beiEingabe: Function, " in aufrufe.annahme(was)
    assert aufrufe.angleichen(seite, wege.SPRACHEN["bash"], text) == (text, [])
    _schreibe(seite, "src/logik/anders.js", "export function hoereZu(x) {\n  return x;\n}\n")
    assert aufrufe.angleichen(seite, JS, text) == (text, [])  # zwei Funktionen dieses Namens: Welche, weiß niemand


def test_wer_eine_datei_ruft_und_wer_sie_ueber_andere_laedt(seite, tmp_path_factory):
    assert aufrufe.stellen(seite, JS, ANSICHT, ["hoereZu", "gibtesnicht"]) == [
        ("src/main.js", 6, "hoereZu(form, form.feld, (name) => hoch([], name));")]  # weder import noch Kommentar
    assert aufrufe.nutzer(seite, JS, "src/logik/posten.js", "hoch") == ["src/main.js"]
    assert aufrufe.nutzer(seite, JS, "src/logik/posten.js", "hoch", {"src/main.js": "const x = { hoch: 1 };\n"}) == []
    assert aufrufe.erreicht(seite, JS, "src/logik/posten.js") == ["src/main.js", "src/index.html"]
    py, php = tmp_path_factory.mktemp("py"), tmp_path_factory.mktemp("php")
    _schreibe(py, "src/daten/speicher.py", "def lade(pfad):\n    return []\n")
    _schreibe(py, "src/liste.py", "from daten import speicher\n\n\ndef zeige():\n    return speicher.lade('x')\n")
    _schreibe(py, "src/main.py", "import liste\n\nliste.zeige()\n")
    assert aufrufe.nutzer(py, PY, "src/daten/speicher.py", "lade") == ["src/liste.py"]
    assert aufrufe.erreicht(py, PY, "src/daten/speicher.py") == ["src/liste.py", "src/main.py"]
    _schreibe(php, "src/daten/rezepte.php", "<?php\nfunction alle(PDO $db): array\n{\n    return [];\n}\n")
    _schreibe(php, "src/index.php", "<?php\nrequire_once __DIR__ . '/daten/rezepte.php';\n$liste = alle($db);\n")
    assert aufrufe.nutzer(php, PHP, "src/daten/rezepte.php", "alle") == ["src/index.php"]
    assert aufrufe.erreicht(php, PHP, "src/daten/rezepte.php") == ["src/index.php"]


# --- (2) der Code einer Stufe -----------------------------------------------------------------------------------------

def _stufe(datei, funktionen, nr=1):
    return {"nr": nr, "titel": "Menge", "datei": datei, "neu": False, "funktionen": funktionen, "inhalt": "mit Menge"}


def _js(code):
    return f"**Umsetzung:** mit Menge.\n\n{Z}javascript\n{code}{Z}\n"


def test_code_der_einen_alten_aufruf_bricht_gilt_nicht(seite):
    a, s = {"sprache": JS}, _stufe(ANSICHT, ["hoereZu"])
    kopf = "export function hoereZu({}) {{\n  beiEingabe(feld.value, menge?.value ?? \"\");\n}}\n"
    falsch, gut = _js(kopf.format("form, feld, menge, beiEingabe")), _js(kopf.format("form, feld, beiEingabe, menge = null"))
    for _ in range(2):
        with pytest.raises(planer.NichtInForm) as e:
            planer.mit_alten_aufrufen(seite, a, [s], [falsch], s, falsch)
        assert "src/main.js ruft sie nach dieser Stufe noch wie bisher, als hoereZu(form, feld, beiEingabe)" in str(e.value)
        assert str(e.value).endswith("was sie bisher tat: hoereZu(form, feld, beiEingabe, menge = null)")
    planer.mit_alten_aufrufen(seite, a, [s], [falsch], s, falsch)  # nach zweien urteilen die Tests
    planer.mit_alten_aufrufen(seite, a, [s], [gut], _stufe(ANSICHT, ["hoereZu"]), gut)
    (seite / "src/main.js").write_text("// niemand ruft sie\n", encoding="utf-8")
    planer.mit_alten_aufrufen(seite, a, [s], [falsch], _stufe(ANSICHT, ["hoereZu"]), falsch)


def test_das_modell_erfaehrt_vorher_wer_die_funktion_ruft(seite):
    a, s = {"sprache": JS}, _stufe(ANSICHT, ["hoereZu"])
    danach = _stufe("src/main.js", ["starte"], 2)
    satz = planer._nutzer_im_code(seite, a, [s, danach], ["", ""], s)
    assert "src/main.js (Stufe 2), Zeile 6: hoereZu(form, form.feld, (name) => hoch([], name));" in satz
    assert "Ein neuer Parameter steht darum hinter den alten und hat eine Vorgabe" in satz
    assert planer._nutzer_im_code(seite, a, [danach], [""], {**danach, "nr": 1}) == ""  # main.js ruft niemand
    assert planer._nutzer_im_code(seite, a, [s], [""], {**s, "neu": True}) == ""


# --- (3) Tests, die eine Datei über andere erreichen ------------------------------------------------------------------

def test_der_plan_sieht_auch_die_tests_der_seite(seite):
    a = {"sprache": JS}
    for datei, tests in (("src/logik/posten.js", ["tests/test_seite.py"]), ("src/index.html", ["tests/test_seite.py"]),
                         (ANSICHT, ["tests/test_ansicht.py", "tests/test_seite.py"])):
        assert planer.bestand_tests(seite, a, [_stufe(datei, [])], 1) == tests


# --- (4) ein Aufruf, der nur noch danach geht -------------------------------------------------------------------------

ALT = "def gruss(name):\n    return 'Hallo ' + name\n\n\ndef rest():\n    return 1\n"
NEU = "def gruss(anrede, name):\n    return anrede + ' ' + name\n"
TEST = ("import sys\nfrom pathlib import Path\n\nsys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))\n"
        "import text  # noqa: E402\n\n\ndef test_gruss():\n    assert text.gruss('Eva') == 'Hallo Eva'\n\n\n"
        "def test_rest():\n    assert text.rest() == 1\n")


def _pruefe(repo, modell, tmp_path, code, *antworten):  # noqa: F811
    _schreibe(repo, "src/text.py", ALT)
    _schreibe(repo, "tests/test_text.py", TEST)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "stand")
    rumpf = "## Lage\n\n- Geänderte Datei: tests/test_text.py\n"
    a = {"plan": PLAN, "text": KOPF + rumpf, "rumpf": rumpf, "sprache": PY}
    s = {**_stufe("src/text.py", ["gruss", "rest"]), "titel": "Gruß"}
    modell.antworten = [f"{Z}python\n{x}{Z}\n" for x in antworten]
    return planer.bestand_pruefen(repo, a, "http://x", tmp_path / "notizen", [s], [
        f"**Umsetzung:** neu.\n\n{Z}python\n{code}{Z}\n"], s, {})


def test_der_neue_aufruf_gilt_nur_nach_der_stufe(git_repo, modell, tmp_path):  # noqa: F811
    neu = TEST.replace("text.gruss('Eva')", "text.gruss('Hallo', 'Eva')")
    code, satz = _pruefe(git_repo, modell, tmp_path, NEU, neu)
    assert code == 0 and "bringt angepasste vorhandene Tests mit: tests/test_text.py" in satz, satz
    assert "vorher: gruss(name)\ndanach: gruss(anrede, name)\n" in modell.anfragen[0]


def test_auch_ein_anderer_fall_gilt_nur_nach_der_stufe(git_repo, modell, tmp_path):  # noqa: F811
    """Bis Welle S127 musste er vor und nach ihr gelten (Kit-BL-796)."""
    neu = TEST.replace("text.gruss('Eva')", "text.gruss('Hallo', 'Eva')").replace("rest() == 1", "rest() == 2")
    code, satz = _pruefe(git_repo, modell, tmp_path, NEU + "\n\ndef rest():\n    return 2\n", neu)
    assert code == 0 and len(modell.anfragen) == 1, satz
