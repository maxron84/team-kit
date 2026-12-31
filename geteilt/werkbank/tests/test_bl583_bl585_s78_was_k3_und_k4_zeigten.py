"""Skizze H, Welle S78 (Kit-BL-583 bis Kit-BL-585): was die Kaskaden 3 und 4 im ersten Projekt in JavaScript zeigten.

DER ANLASS
    Beide Kaskaden liefen durch, beide Handabnahmen mit A. Drei Stellen kosteten Zeit oder Wert:
    (a) Kaskade 3 baute nur Logik, die Seite gab es noch nicht. handabnahme sagte für den Stack js trotzdem: Server
        starten, Adresse öffnen, auf der Seite klicken. Der Berater legte genau das vor, und der Mensch sah im Browser
        eine Liste mit der Datei gitter.js statt der neuen Züge. Nach Kaskade 2 hatten Aufrufe in Node getragen.
    (b) Kaskade 4 schnitt den Start, die Seite und den Stil. Das Modell schrieb dafür „funktion: –“, wie man „keine“
        schreibt; der Schnitt hielt mit „funktion – ist kein Name“, und erst der zweite Versuch ging durch (76 s).
    (c) Der Berater rief `werkbank.py wissen javascript`, bekam Exit 2 und brauchte 47 s bis zu `wissen js`.

WAS HIER GEPRUEFT WIRD
    (a) Ohne src/index.html nennt handabnahme in einem Projekt in JavaScript die Module in Node, mit einem Befehl, der
        in die Grenze passt und auf dieser Maschine läuft; Server und Adresse erst mit der Seite. Die Prüfung der
        Schritte nennt einen Server ohne Seite.
    (b) Ein Strich oder „keine“ in der Zeile funktion heißt: keine Funktion. Bei aendern eines Moduls fehlt dann die
        Zeile, und so sagt es der Schnitt; ein Name mit Strich darin bleibt ein Fehler.
    (c) wissen und probe nehmen javascript, node, py und sh.
"""
import subprocess

import pytest
from test_bl395_s75a_stack_und_bau_in_js import NODE, _toml
from test_bl395_s75b_plan_in_js import JS, S, _wurzel
from test_bl487_s43_handabnahme import _commit, _kaskade

import handabnahme
import kitpfade
import planer
import probe
import wissen

# --- (a) die Handabnahme ohne Seite ---------------------------------------------------------------------------------

SERVER = "## Schritte\n\n1. Server:\n\n```bash\npython3 -m http.server -d src 8000\n```\n"
NODE_SCHRITT = ("## Schritte\n\n1. Die Züge:\n\n```bash\n"
                "node -e 'import(\"./src/rechnen.js\").then(m => console.log(m.summe(2, 3)))'\n```\n")


def _js_ohne_seite(repo):
    _kaskade(repo, 1)
    _toml(repo, "js")
    _commit(repo, "stack js")
    (repo / handabnahme.datei(1)).unlink(missing_ok=True)


def test_ohne_seite_nennt_handabnahme_die_module_in_node(git_repo, capsys):
    _js_ohne_seite(git_repo)
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    ordner = kitpfade.produktivcode().rstrip("/")
    modul = handabnahme.MODUL.format(ordner=ordner, seite=f"{ordner}/index.html", zeichen=handabnahme.BEFEHL_ZEICHEN)
    assert modul in aus
    assert "node -e 'import(\"./src/logik/<modul>.js\").then(m => console.log(m.<funktion>(<eingabe>)))'" in modul
    assert "http.server" not in aus, "ohne Seite kein Server"
    assert aus.index("1. Schreib höchstens") < aus.index(modul) < aus.index("2. Trag sie in einem Aufruf ein")


def test_mit_seite_bleibt_es_bei_server_und_adresse(git_repo, capsys):
    _js_ohne_seite(git_repo)
    (git_repo / "src").mkdir(exist_ok=True)
    (git_repo / "src" / "index.html").write_text("<!doctype html>\n", encoding="utf-8")
    _commit(git_repo, "die Seite")
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert handabnahme.SEITE.format(ordner=kitpfade.produktivcode().rstrip("/")) in aus
    assert "probiert der Mensch darum in Node aus" not in aus
    assert handabnahme.schritte_fehler(SERVER, git_repo) == []


def test_die_pruefung_nennt_den_server_ohne_seite(git_repo):
    _js_ohne_seite(git_repo)
    fehler = handabnahme.schritte_fehler(SERVER, git_repo)
    assert fehler == [("Schritt 1: Die Seite gibt es noch nicht (src/index.html fehlt), der Server zeigt nur eine "
                       "Liste der Dateien; probier die Module in Node aus, wie es handabnahme sagt (Kit-BL-583)")]
    assert handabnahme.schritte_fehler(NODE_SCHRITT, git_repo) == [], "der Befehl passt in die Grenze"
    assert handabnahme.schritte_fehler(SERVER) == [], "ohne wurzel wie bisher"


def test_in_python_bleibt_der_server_erlaubt(git_repo):
    _kaskade(git_repo, 1)
    assert handabnahme.seite(git_repo) == ""
    assert handabnahme.schritte_fehler(SERVER, git_repo) == []


@NODE
def test_der_befehl_laeuft_mit_node(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "package.json").write_text('{\n  "type": "module"\n}\n', encoding="utf-8")
    (tmp_path / "src" / "rechnen.js").write_text(
        "export function summe(a, b) {\n  return a + b;\n}\n\n"
        "export function teile(a, b) {\n  if (b === 0) throw new RangeError(\"Division durch null\");\n"
        "  return a / b;\n}\n", encoding="utf-8")
    befehl = handabnahme.schritte(NODE_SCHRITT)[0][0]
    fehler = "node -e 'import(\"./src/rechnen.js\").then(m => m.teile(1, 0)).catch(e => console.log(e.message))'"
    assert len(befehl) <= handabnahme.BEFEHL_ZEICHEN and len(fehler) <= handabnahme.BEFEHL_ZEICHEN
    for zeile, soll in ((befehl, "5"), (fehler, "Division durch null")):
        lauf = subprocess.run(["bash", "-c", zeile], cwd=tmp_path, capture_output=True, text=True, timeout=60,
                              check=False)
        assert (lauf.returncode, lauf.stdout.strip()) == (0, soll), lauf.stderr


# --- (b) ein Strich heißt keine Funktion ------------------------------------------------------------------------------

SCHNITT_K4 = (f"## Stufe 1 {S} Start\nneu: src/main.js\nfunktion: \u2013\ninhalt: verdrahtet beim Laden.\n\n"
              f"## Stufe 2 {S} Seite\naendern: src/index.html\nfunktion: -\ninhalt: die Seite.\n\n"
              f"## Stufe 3 {S} Stil\nneu: src/stil/style.css\nfunktion: keine\ninhalt: der Stil.\n")


def test_ein_strich_ist_keine_funktion(tmp_path):
    w = _wurzel(tmp_path)
    schnitt = planer.schnitt_lesen(SCHNITT_K4, w, JS)
    assert [(s["datei"], s["neu"], s["funktionen"]) for s in schnitt] == [
        ("src/main.js", True, []), ("src/index.html", False, []), ("src/stil/style.css", True, [])]
    mit_namen = SCHNITT_K4.replace("funktion: \u2013", "funktion: `start`, \u2014")
    assert planer.schnitt_lesen(mit_namen, w, JS)[0]["funktionen"] == ["start"]


def test_bei_aendern_eines_moduls_fehlt_dann_die_zeile(tmp_path):
    w = _wurzel(tmp_path)
    aendern = f"## Stufe 1 {S} Leer\naendern: src/regeln.js\nfunktion: \u2014\ninhalt: istLeer.\n"
    with pytest.raises(planer.NichtInForm, match="aendern ohne Zeile funktion"):
        planer.schnitt_lesen(aendern, w, JS)
    with pytest.raises(planer.NichtInForm, match="funktion a-b ist kein Name"):
        planer.schnitt_lesen(aendern.replace("funktion: \u2014", "funktion: a-b"), w, JS)


def test_die_vorgabe_sagt_es():
    assert "bei .html und .css keine Zeile funktion, die Stufe schreibt die ganze Datei" in planer.SCHNITT_JS
    assert {"-", "\u2013", "\u2014", "keine"} <= set(planer.KEINE_FUNKTION)


# --- (c) andere Namen einer Sprache ------------------------------------------------------------------------------------

@pytest.mark.parametrize("anders, soll", [("javascript", "js"), ("JavaScript", "js"), ("node", "js"),
                                         ("py", "python"), ("sh", "bash"), ("js", "js"), ("php", "php"),
                                         ("Dart", "flutter")])
def test_der_name_einer_sprache(anders, soll):
    assert wissen.name(anders) == soll


def test_wissen_javascript_zeigt_die_karten_in_js(capsys):
    assert wissen.main(["javascript"]) == 0
    index = capsys.readouterr().out
    assert wissen.main(["js"]) == 0
    assert capsys.readouterr().out == index
    assert wissen.main(["JavaScript", "tests"]) == 0
    assert capsys.readouterr().out.startswith("# ")
    assert wissen.main(["cobol"]) == 2
    assert "keine Karten für cobol; da sind:" in capsys.readouterr().err


def test_probe_nimmt_den_anderen_namen(monkeypatch, capsys):
    gesehen = []

    def merke(sprache, nur=None, ordner=None):
        gesehen.append(sprache)
        return 0, "notizen/probe/x.md"
    monkeypatch.setattr(probe, "probe", merke)
    assert probe.main(["javascript"]) == 0
    assert gesehen == ["js"]
