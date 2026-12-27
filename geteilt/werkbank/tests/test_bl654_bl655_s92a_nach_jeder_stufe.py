"""Welle S92a (Kit-BL-654, Kit-BL-655): Nach jeder Stufe läuft die App, und ein angepasster Test prüft noch etwas.

DER ANLASS (2026-12-27, Generalprobe einer zweiten Kaskade in Flutter mit dem echten Modell)
    Die Eingabe sollte über ihren Rückruf neben dem Text auch ein Datum mitgeben. Ihre Stufe kam vor der Stufe der
    Hauptseite, die den Rückruf übergibt. Dazwischen ließ sich die Hauptseite nicht übersetzen, und alle ihre alten
    Tests waren rot. Das Modell sollte sie anpassen und schrieb um neun Prüfungen try … except RuntimeError: pass; das
    Kit nahm die Fassung an, denn grün war sie vor der Stufe und nach ihr. Am zehnten Test scheiterte es dreimal, und
    plan hielt nach 34 Minuten an.

WAS HIER GEPRÜFT WIRD
    (1) nachzug: was ein Rückruf mitgibt, wie die Stelle danach heißt, hin und zurück.
    (2) Der Prüfer von Dart findet, was eine Datei an den anderen bricht; das Kit zieht nur den Rückruf nach.
    (3) plan: bis zur Stufe der Datei nachgezogen, dann ihr eigener Code; vergaß der Schnitt sie, bekommt sie eine
        Stufe; alles andere geht mit der Stelle zurück an das Modell.
    (4) bau: der Commit einer Stufe trägt die nachgezogene Datei, und die Zeile bleibt nicht liegen.
    (5) Ein angepasster alter Test, der nichts mehr merkt, gilt nicht, in keiner Sprache.
"""
import shutil

import pytest

import bau
import bauauftrag
import dartguete
import dartteile
import nachzug
import planer
import selbstpruefung
import testanpassung
from attrappe_server import Attrappe
from test_bau import PLAN, Umg, _commit, _git, _schreibe, antwort_strom
from test_bl396_s92_der_weg_in_flutter import FLUTTER, MIT_FLUTTER, SEITE, _projekt, werkstatt  # noqa: F401
from test_bl396_s92_flutterbruecke import DATEIEN, E, L

M = nachzug.MARKE
LOESCHEN = "beiLoeschen: _loeschen,"
NACHGEZOGEN = f"beiLoeschen: (wert, _ {M}) => _loeschen(wert),"
MEHR = DATEIEN[L].replace("void Function(int index) beiLoeschen", "void Function(int index, String name) beiLoeschen"
                          ).replace("beiLoeschen(i)", "beiLoeschen(i, zettel[i].name)")


# --- (1) nachzug ------------------------------------------------------------------------------------------------------

def test_was_ein_rueckruf_mitgibt():
    for typ, erwartet in (("void Function(String, DateTime?)", (2, 0, {})), ("ValueChanged<int>", (1, 0, {})),
                          ("VoidCallback", (0, 0, {})), ("void Function(Map<String, int>, List<int>)?", (2, 0, {})),
                          ("void Function(String, [int, bool])", (3, 2, {})), ("Future<void> Function()", (0, 0, {})),
                          ("void Function(String, {required int menge, bool? an})",
                           (1, 0, {"menge": True, "an": False})),
                          ("ValueChanged<(int, bool)>?", (1, 0, {})), ("Melder", None), ("int", None)):
        assert nachzug.angaben(typ) == erwartet, typ


@pytest.mark.parametrize("ausdruck, alt, neu, danach", [
    ("_an", "void Function(int)", "void Function(int, bool)", f"(wert, _ {M}) => _an(wert)"),
    ("_zwei", "void Function(int, int)", "void Function(int, int, bool)",
     f"(wert1, wert2, _ {M}) => _zwei(wert1, wert2)"),
    ("_auf", "VoidCallback", "ValueChanged<int>", f"(_ {M}) => _auf()"),
    ("_an", "void Function(int)", "void Function(int, bool, String)", f"(wert, _, _ {M}) => _an(wert)"),
    ("_an", "void Function(int)", "void Function(int, {bool? an})", f"(wert, {{an {M}}}) => _an(wert)"),
    ("_an", "void Function(int)", "void Function(int, {required bool an})",
     f"(wert, {{required an {M}}}) => _an(wert)"),
    ("_an", "void Function(int)", "void Function(int, [bool])", f"(wert, [Object? _ {M}]) => _an(wert)"),
    ("_an", "void Function(int)", "void Function(int, String, [bool])", f"(wert, _, [Object? _ {M}]) => _an(wert)"),
    ("widget.beiAn", "ValueChanged<int>?", "void Function(int, bool)?", f"(wert, _ {M}) => widget.beiAn?.call(wert)"),
    ("ja ? _an : _aus", "void Function(int)", "void Function(int, bool)", f"(wert, _ {M}) => (ja ? _an : _aus)(wert)"),
    ("melder", "Melder", "void Function(int, bool)", f"(wert, _ {M}) => melder(wert)"),
    ("melder", "Melder", "void Function(int, {bool? an})", f"(wert, {{an {M}}}) => melder(wert)"),
    ("(i) => _an(i)", "void Function(int)", "void Function(int, bool)", f"(i, _ {M}) => _an(i)"),
    ("(int i,) async { _an(i); }", "void Function(int)", "void Function(int, bool)",
     f"(int i, _ {M}) async {{ _an(i); }}"),
    ("() { _auf(); }", "void Function()", "void Function(int)", f"(_ {M}) {{ _auf(); }}"),
    ("(this).an", "void Function(int)", "void Function(int, bool)", f"(wert, _ {M}) => ((this).an)(wert)"),
])
def test_die_stelle_nimmt_den_neuen_wert_entgegen(ausdruck, alt, neu, danach):
    assert nachzug.umschlag(ausdruck, alt, neu) == danach


@pytest.mark.parametrize("ausdruck, alt, neu", [
    ("_zwei", "void Function(int, int)", "void Function(int)"),  # gibt weniger mit
    ("_an", "void Function(int)", "String Function(int)"),  # gibt gleich viel mit, etwas anderes ist falsch
    ("_an", "void Function(int, {bool? an})", "void Function(int, String, {bool? an})"),
    ("(i, [b]) => 1", "void Function(int, [bool])", "void Function(int, bool, String)"),
    ("name", "String", "int"), ("melder", "Melder", "void Function()"),
])
def test_was_kein_rueckruf_mit_mehr_werten_ist_bleibt(ausdruck, alt, neu):
    assert nachzug.umschlag(ausdruck, alt, neu) is None


def test_zeilen_hin_und_zurueck():
    """Zwei Stellen in einer Zeile, und davor ein Zeichen, das der Prüfer von Dart doppelt zählt."""
    text = "a\n  W('🙂', a: _an, b: _an),\nende\n"
    zeile = text.split("\n")[1]
    satz = "The argument type 'void Function(int)' can't be assigned to the parameter type 'void Function(int, bool)'."
    fund = [("x.dart", "argument_type_not_assignable", satz, (2, i), (2, i + 3)) for i in (14, 22)]
    neu, paare = nachzug._paare(text, fund)
    assert neu.count(M) == 2 and "'🙂', a: (wert, _ " in neu and neu.endswith("=> _an(wert)),\nende\n"), neu
    assert nachzug.anwenden(text, paare) == neu and nachzug.zuruecknehmen(neu, paare) == text
    assert paare[0][0] == zeile and nachzug.noch_da(neu).startswith("W('🙂'") and nachzug.noch_da(text) == ""
    fremd = ("x.dart", "undefined_method", "The method 'x' isn't defined", (1, 1), (1, 2))
    assert nachzug._paare(text, [*fund, fremd]) is None, "auch danach lässt sich die Datei nicht übersetzen"


# --- (2) was eine Datei an den anderen bricht -------------------------------------------------------------------------

def _oder_ohne(ruf):
    """Das Ergebnis von ruf; ohne die Pakete von Flutter wird der Test übersprungen."""
    try:
        return ruf()
    except dartguete.OhneDart as fehler:
        pytest.skip(str(fehler)[:200])


@MIT_FLUTTER
def test_das_kit_zieht_die_seite_nach(tmp_path, werkstatt):  # noqa: F811
    _projekt(tmp_path)
    assert _oder_ohne(lambda: nachzug.nachziehen(tmp_path, L)) == ({}, []), "alles passt"
    _schreibe(tmp_path, L, MEHR)
    vorher = (tmp_path / SEITE).read_bytes()
    getan, rest = nachzug.nachziehen(tmp_path, L, {E})
    assert getan == {} and [f[:2] for f in rest] == [(SEITE, "argument_type_not_assignable")]
    assert (tmp_path / SEITE).read_bytes() == vorher, "nur die Dateien, die erlaubt sind"
    getan, rest = nachzug.nachziehen(tmp_path, L, {SEITE})
    seite = (tmp_path / SEITE).read_text(encoding="utf-8")
    assert rest == [] and list(getan) == [SEITE] and NACHGEZOGEN in seite and LOESCHEN not in seite
    assert dartguete.fehler(tmp_path) == [], "danach lässt sich die ganze App übersetzen"
    assert nachzug.zuruecknehmen(seite, getan[SEITE]).encode() == vorher


@MIT_FLUTTER
def test_was_kein_rueckruf_ist_bleibt_ein_fehler(tmp_path, werkstatt):  # noqa: F811
    """Ein anderer Name lässt sich nicht nachziehen; steht beides in einer Datei, bleibt sie, wie sie ist."""
    _projekt(tmp_path, **{E: DATEIEN[E].replace("List<Posten> dazu(", "List<Posten> hinzu(")})
    getan, rest = _oder_ohne(lambda: nachzug.nachziehen(tmp_path, E))
    assert getan == {} and [f[:2] for f in rest] == [(SEITE, "undefined_method")], rest
    _schreibe(tmp_path, L, MEHR)
    vorher = (tmp_path / SEITE).read_bytes()
    getan, rest = nachzug.nachziehen(tmp_path, L)
    assert getan == {} and {f[1] for f in rest} == {"undefined_method", "argument_type_not_assignable"}, rest
    assert (tmp_path / SEITE).read_bytes() == vorher


@MIT_FLUTTER
def test_was_danach_nicht_passt_kommt_zurueck(tmp_path, werkstatt):  # noqa: F811
    """Der Rückruf gibt mehr mit, und der erste Wert ist jetzt ein anderer: Nachgezogen passte es auch nicht."""
    anders = MEHR.replace("(int index, String name) beiLoeschen", "(String name, int index) beiLoeschen")
    _projekt(tmp_path, **{L: anders.replace("beiLoeschen(i, zettel[i].name)", "beiLoeschen(zettel[i].name, i)")})
    vorher = (tmp_path / SEITE).read_bytes()
    getan, rest = _oder_ohne(lambda: nachzug.nachziehen(tmp_path, L))
    assert getan == {} and [f[0] for f in rest] == [SEITE] and "Function(int)' can't" in rest[0][2], rest
    assert (tmp_path / SEITE).read_bytes() == vorher


@MIT_FLUTTER
def test_nur_fehler_in_anderen_dateien_zaehlen(tmp_path, werkstatt):  # noqa: F811
    """Die Datei der Stufe prüft plan schon davor, und mit einer Warnung lässt sich alles übersetzen."""
    _projekt(tmp_path, **{L: DATEIEN[L] + "\nint kaputt() => 'a';\n",
                          "src/logik/alt.dart": "import 'dart:math';\n\nint alt() => 1;\n"})
    assert _oder_ohne(lambda: nachzug.nachziehen(tmp_path, L)) == ({}, [])
    assert [f[:2] for f in dartguete.fehler(tmp_path)] == [(L, "return_of_invalid_type")]


def test_ohne_bruecke_sagt_der_pruefer_es(tmp_path):
    with pytest.raises(dartguete.OhneDart):
        dartguete.fehler(tmp_path)


# --- (3) plan ---------------------------------------------------------------------------------------------------------

def _teil(text, name):
    return next("\n".join(t.zeilen) for t in dartteile.teile(text) if t.name == name) + "\n"


def _text(code):
    return f"**Umsetzung:** baut es. Alles andere bleibt, wie es ist.\n\n```dart\n{code}```\n"


def _stufe(nr, datei, name):
    return {"nr": nr, "titel": f"Teil {nr}", "datei": datei, "neu": False, "funktionen": [name], "inhalt": "x"}


LISTE = _text(_teil(MEHR, "EinkaufListe"))
STATE = _teil(DATEIEN[SEITE], "_EinkaufSeiteState")
FERTIG = _text(STATE.replace("_loeschen(int i) async", "_loeschen(int i, String name) async"
                             ).replace("'${_zettel![i].name} löschen?'", "'$name löschen?'"))


def _plan_projekt(repo, **dateien):
    _projekt(repo, **dateien)
    _commit(repo, "app")
    return {"sprache": FLUTTER}, [_stufe(1, L, "EinkaufListe"), _stufe(2, SEITE, "_EinkaufSeiteState")]


def _mit(repo, a, schnitt, texte, nr, text):
    try:
        return planer.mit_tabellen(repo, a, schnitt, texte, schnitt[nr - 1], text)
    except planer.NichtInForm as fehler:
        if "nicht da" in str(fehler):
            pytest.skip(str(fehler)[:200])
        raise


@MIT_FLUTTER
def test_plan_zieht_bis_zur_stufe_der_seite_nach(tmp_path, git_repo, werkstatt):  # noqa: F811
    a, schnitt = _plan_projekt(git_repo)
    eins = _mit(git_repo, a, schnitt, [], 1, LISTE)
    if "mit" not in schnitt[0]:
        pytest.skip("dart lief nicht")
    assert list(schnitt[0]["mit"]) == [SEITE] and schnitt[0]["ohne_stufe"] == []
    assert not (git_repo / "tests" / ".x").exists() and NACHGEZOGEN not in (git_repo / SEITE).read_text("utf-8"), \
        "plan schreibt nur in seine Kopie"
    zwei = _mit(git_repo, a, schnitt, [eins], 2, FERTIG)
    assert schnitt[1]["mit"] == {}
    staende = []
    for bis in (1, 2):
        ort = tmp_path / str(bis)
        shutil.copytree(git_repo / "src", ort / "src")
        assert selbstpruefung._vorlagen_einsetzen(ort, planer._stufen(schnitt[:bis], [eins, zwei])) is None
        staende.append((ort / SEITE).read_text(encoding="utf-8"))
    assert NACHGEZOGEN in staende[0] and "_loeschen(int i) async" in staende[0]
    assert M not in staende[1] and LOESCHEN in staende[1] and "_loeschen(int i, String name) async" in staende[1]
    kopf = {"kopf": {"Plan": "Kaskade 2 — Namen", "Typ": "Bau", "Auftrag": "neu", "Vorbild": "keins"}, "rumpf": "R",
            "pfad": "plans/team-kaskade-2-namen/auftrag.md", **a}
    plan = planer.plan_text(kopf, schnitt, [eins, zwei], ["naht: x: y."])
    assert f"Stufe 1 ({L}): {SEITE} (Kit-BL-654)" in plan and M in plan.split("## Annahmen")[1]
    assert "Kit-BL-654" not in planer.plan_text(kopf, [_stufe(1, L, "EinkaufListe")], [eins], ["naht: x: y."])
    assert _mit(git_repo, a, schnitt, [eins, zwei], 1, LISTE.replace("Icons.delete", "Icons.clear"))
    assert list(schnitt[0]["mit"]) == [SEITE], "eine neue Fassung, die weiter mehr mitgibt"
    ohne = _text(_teil(DATEIEN[L], "EinkaufListe").replace("Icons.delete", "Icons.clear"))
    assert _mit(git_repo, a, schnitt, [eins, zwei], 1, ohne) == ohne, "eine neue Fassung, die nicht mehr mitgibt"
    assert schnitt[0]["mit"] == {}


@MIT_FLUTTER
def test_die_stufe_der_seite_muss_den_wert_annehmen(tmp_path, git_repo, werkstatt):  # noqa: F811
    """Ihr Code gilt gegen die neue Liste, nicht gegen die Zeile, die das Kit bis dahin nachzog."""
    a, schnitt = _plan_projekt(git_repo)
    eins = _mit(git_repo, a, schnitt, [], 1, LISTE)
    if "mit" not in schnitt[0]:
        pytest.skip("dart lief nicht")
    with pytest.raises(planer.NichtInForm) as e:
        _mit(git_repo, a, schnitt, [eins], 2, _text(STATE.replace("'Dazu'", "'Neu'")))
    assert SEITE in str(e.value) and "void Function(int, String)" in str(e.value), str(e.value)


@MIT_FLUTTER
def test_auch_wenn_ihre_stufe_die_zeile_nicht_anfasst(tmp_path, git_repo, werkstatt):  # noqa: F811
    """Die Seite übergibt den Rückruf in einer Funktion, die ihre Stufe nicht ändert: Dort gilt die Zeile des Kits
    nicht mehr, sonst bliebe der neue Wert still liegen."""
    seite = DATEIEN[SEITE].replace("child: EinkaufListe(", "child: _liste(") + (
        "\nWidget _liste({\n  required List<Posten> zettel,\n  required void Function(int) beiHaken,\n"
        "  required void Function(int) beiLoeschen,\n}) => EinkaufListe(zettel: zettel, beiHaken: beiHaken, "
        "beiLoeschen: beiLoeschen);\n")
    a, schnitt = _plan_projekt(git_repo, **{SEITE: seite})
    eins = _mit(git_repo, a, schnitt, [], 1, LISTE)
    if "mit" not in schnitt[0]:
        pytest.skip("dart lief nicht")
    assert list(schnitt[0]["mit"]) == [SEITE]
    zwei = _text(_teil(seite, "_EinkaufSeiteState").replace("'Dazu'", "'Neu'"))
    with pytest.raises(planer.NichtInForm, match=r"void Function\(int, String\)"):
        _mit(git_repo, a, schnitt, [eins], 2, zwei)
    assert selbstpruefung._vorlagen_einsetzen(git_repo, planer._stufen(schnitt, [eins, zwei])) is None
    assert (git_repo / SEITE).read_text(encoding="utf-8") == seite.replace("'Dazu'", "'Neu'")


@MIT_FLUTTER
def test_vergisst_der_schnitt_die_seite_bekommt_sie_eine_stufe(tmp_path, git_repo, werkstatt, capsys):  # noqa: F811
    a, schnitt = _plan_projekt(git_repo)
    del schnitt[1]
    schnitt.append(_stufe(2, E, "offen"))
    eins = _mit(git_repo, a, schnitt, [], 1, LISTE)
    if "mit" not in schnitt[0]:
        pytest.skip("dart lief nicht")
    assert schnitt[0]["ohne_stufe"] == [SEITE]
    planer._stufe_dazu(git_repo, schnitt, [eins], schnitt[0], SEITE)
    assert [(s["nr"], s["datei"]) for s in schnitt] == [(1, L), (2, SEITE), (3, E)]
    neu = schnitt[1]
    assert neu["funktionen"] == ["_EinkaufSeiteState"] and neu["neu"] is False
    assert neu["titel"] == "einkauf_seite.dart nimmt den neuen Wert an"
    assert L in neu["inhalt"] and SEITE in neu["inhalt"]
    assert "Stufe 2 kam dazu" in capsys.readouterr().err
    ohne = [_stufe(1, L, "EinkaufListe")]
    with pytest.raises(planer.NichtInForm, match="keine Stufe danach ändert sie"):
        _mit(git_repo, a, ohne, [eins], 1, LISTE)  # eine spätere Runde: Der Schnitt steht schon


@MIT_FLUTTER
def test_was_andere_dateien_bricht_geht_mit_der_stelle_zurueck(tmp_path, git_repo, werkstatt):  # noqa: F811
    """Ein neuer Parameter, der sein muss. Ein Fehler, den es schon vorher gab, ist nicht die Sache der Stufe."""
    a, schnitt = _plan_projekt(git_repo, **{"src/logik/alt.dart": "int alt() => 'a';\n"})
    muss = LISTE.replace("required this.beiLoeschen}", "required this.beiLoeschen, required this.titel}").replace(
        "  final List<Posten> zettel;\n", "  final List<Posten> zettel;\n  final String titel;\n")
    with pytest.raises(planer.NichtInForm) as e:
        _mit(git_repo, a, schnitt, [], 1, muss)
        pytest.skip("dart lief nicht")
    satz = str(e.value)
    assert satz.startswith(f"dein Code bricht andere Dateien der App: {SEITE} (Zeile ") and "titel" in satz, satz
    assert "ihre Stufe 2 kommt erst danach" in satz and "alt.dart" not in satz, satz
    assert _mit(git_repo, a, schnitt, [], 1, LISTE.replace("Icons.delete", "Icons.clear"))


def test_eine_datei_die_keine_stufe_nachzog_bleibt(tmp_path):
    """Die Stufen anderer Sprachen tragen nichts Nachgezogenes, und selbstpruefung nimmt weiter schlichte Tupel."""
    _schreibe(tmp_path, "src/a.py", "def a():\n    return 1\n")
    stufen = planer._stufen([{"datei": "src/a.py", "neu": False}], ["```python\ndef a():\n    return 2\n```\n"])
    assert stufen == [("src/a.py", "def a():\n    return 2\n", False)] and stufen[0].mit == {}
    assert selbstpruefung._vorlagen_einsetzen(tmp_path, [tuple(stufen[0])]) is None
    assert (tmp_path / "src/a.py").read_text(encoding="utf-8") == "def a():\n    return 2\n"
    x, y = planer.Stufe(("a", "", False)), planer.Stufe(("b", "", False))
    x.mit = {"b": [("1", "2")], "c": [("3", "4")]}
    assert selbstpruefung.nachgezogen([x], "b") == [("1", "2")] and selbstpruefung.nachgezogen([x, y], "b") == []
    assert selbstpruefung.nachgezogen([x, y], "c") == [("3", "4")] and selbstpruefung.nachgezogen([y, x], "b")


# --- (4) bau ----------------------------------------------------------------------------------------------------------

ZWEI_STUFEN = (f"# Plan\n\n## Stufe 1 — Die Liste\n\nsie gibt den Namen mit.\n\n```bauauftrag\naendern: {L}\n"
               "funktion: EinkaufListe\nabnahme: tests/test_eins.py\n```\n\n## Stufe 2 — Die Seite\n\nsie nimmt ihn an."
               f"\n\n```bauauftrag\naendern: {SEITE}\nfunktion: _EinkaufSeiteState\nabnahme: tests/test_zwei.py\n```\n")
TEXT = ("from pathlib import Path\n\n\ndef test_a():\n"
        "    assert {was!r} in Path({datei!r}).read_text(encoding='utf-8')\n")
ANTWORT_1 = (f"datei: {L}\n<<<<<<< SEARCH\n  final void Function(int index) beiLoeschen;\n=======\n"
             "  final void Function(int index, String name) beiLoeschen;\n>>>>>>> REPLACE\n"
             "<<<<<<< SEARCH\n      trailing: IconButton(icon: const Icon(Icons.delete), tooltip: 'Löschen', "
             "onPressed: () => beiLoeschen(i)),\n=======\n      trailing: IconButton(icon: const Icon(Icons.delete), "
             "tooltip: 'Löschen', onPressed: () => beiLoeschen(i, zettel[i].name)),\n>>>>>>> REPLACE\n")
KOPF_2 = (f"datei: {SEITE}\n<<<<<<< SEARCH\n  Future<void> _loeschen(int i) async {{\n=======\n"
          "  Future<void> _loeschen(int i, String name) async {\n>>>>>>> REPLACE\n"
          "<<<<<<< SEARCH\n        title: Text('${_zettel![i].name} löschen?'),\n=======\n"
          "        title: Text('$name löschen?'),\n>>>>>>> REPLACE\n")
ANTWORT_2 = KOPF_2 + (f"<<<<<<< SEARCH\n                    {NACHGEZOGEN}\n=======\n                    {LOESCHEN}\n"
                      ">>>>>>> REPLACE\n")


def _baue(tmp_path, repo, stufe, *antworten):
    tmp_path.mkdir(exist_ok=True)
    with Attrappe("drehbuch", drehbuch=[antwort_strom(t) for t in antworten]) as a:
        return Umg(tmp_path, repo).starte(a.url, PLAN, stufe)


@MIT_FLUTTER
def test_bau_zieht_nach_und_die_naechste_stufe_nimmt_es_zurueck(tmp_path, git_repo, werkstatt):  # noqa: F811
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _projekt(git_repo)
    _schreibe(git_repo, PLAN, ZWEI_STUFEN)
    _schreibe(git_repo, "plans/plan/stufe-1/tests/test_eins.py", TEXT.format(was="String name) beiLoeschen", datei=L))
    _schreibe(git_repo, "plans/plan/stufe-2/tests/test_zwei.py", TEXT.format(was="int i, String name", datei=SEITE))
    _commit(git_repo, "app in flutter")
    r = _baue(tmp_path, git_repo, 1, "datei: unbrauchbar\n", ANTWORT_1)
    if "nichts nachgezogen" in r.stderr or "sind nicht da" in r.stderr:
        pytest.skip("die Pakete von Flutter fehlen")
    assert r.returncode == 0 and f"nachgezogen: {SEITE}" in r.stderr, r.stderr[-2500:]
    assert set(_git(git_repo, "show", "--name-only", "--format=", "HEAD").split()) == {L, SEITE, "tests/test_eins.py"}
    assert NACHGEZOGEN in (git_repo / SEITE).read_text(encoding="utf-8")
    assert _git(git_repo, "status", "--short") == "" and dartguete.fehler(git_repo) == []
    liegen = _baue(tmp_path / "x", git_repo, 2, *[KOPF_2] * bau.VERSUCHE)
    assert liegen.returncode == 6 and "bleibt der neue Wert liegen" in liegen.stderr, liegen.stderr[-1500:]
    assert _git(git_repo, "status", "--short") == ""
    r = _baue(tmp_path / "y", git_repo, 2, ANTWORT_2)
    assert r.returncode == 0, r.stderr[-2500:]
    seite = (git_repo / SEITE).read_text(encoding="utf-8")
    assert M not in seite and LOESCHEN in seite and "_loeschen(int i, String name)" in seite


def test_nur_was_eine_spaetere_stufe_aendert(git_repo):
    """Frank hat einen Plan mit einer Stufe: Dort zieht bau nichts nach, der Fix muss für sich stimmen."""
    _schreibe(git_repo, PLAN, ZWEI_STUFEN)
    for n, name in ((1, "eins"), (2, "zwei")):
        _schreibe(git_repo, f"plans/plan/stufe-{n}/tests/test_{name}.py", "x = 1\n")
    for datei in (L, SEITE):
        _schreibe(git_repo, datei, DATEIEN[datei])
    _schreibe(git_repo, "werkbank.toml", '[techstack]\nstack = "flutter"\n')
    _commit(git_repo, "plan")
    assert bau._spaetere_dateien(git_repo, bauauftrag.lies(git_repo, PLAN, 1)) == {SEITE}
    assert bau._spaetere_dateien(git_repo, bauauftrag.lies(git_repo, PLAN, 2)) == set()


# --- (5) ein angepasster Test prüft noch etwas ------------------------------------------------------------------------

ALT = ("import text\n\n\ndef test_gruss():\n    assert text.gruss() == 'alt'\n\n\n"
       "def test_rest():\n    assert text.rest()\n")
VORHER = "def gruss():\n    return 'alt'\n\n\ndef rest():\n    return True\n"


def _fassung(rumpf):
    return ALT.replace("    assert text.gruss() == 'alt'\n", "".join(f"    {z}\n" for z in rumpf.split("\n")))


def _lies(repo, neu, code="def gruss():\n    return 'neu'\n", alt=ALT, faelle=("test_gruss",)):
    _schreibe(repo, "pyproject.toml", '[tool.pytest.ini_options]\npythonpath = ["src"]\n')
    _schreibe(repo, "src/text.py", VORHER)
    _schreibe(repo, "tests/test_text.py", alt)
    _commit(repo, "stand")
    stufen = planer._stufen([{"datei": "src/text.py", "neu": False}], [f"```python\n{code}```\n"])
    return planer.bestand_lesen(f"```python\n{neu}```\n", repo, stufen, "tests/test_text.py", alt, list(faelle), {})


@pytest.mark.parametrize("rumpf", [
    "assert text.gruss() in ('alt', 'neu')",
    "try:\n    wort = text.gruss(1)\nexcept TypeError:\n    wort = text.gruss()\nassert wort in ('alt', 'neu')",
    "if text.gruss() == 'alt':\n    assert text.rest()\nelse:\n    assert text.gruss() == 'neu'",
])
def test_was_noch_prueft_gilt(git_repo, rumpf):
    """Ein try, das alten und neuen Aufruf zulässt, ist erlaubt: Die Prüfung danach greift."""
    assert "def test_gruss" in _lies(git_repo, _fassung(rumpf))


@pytest.mark.parametrize("rumpf, wann", [
    ("try:\n    assert text.gruss() == 'alt'\nexcept AssertionError:\n    pass", "nach der Stufe"),
    ("import contextlib\nwith contextlib.suppress(Exception):\n    assert text.gruss() == 'alt'", "nach der Stufe"),
    ("if text.gruss() == 'alt':\n    assert text.rest()", "nach der Stufe"),
    ("if text.gruss() == 'neu':\n    assert text.rest()", "vor der Stufe"),
    ("text.gruss()", "nach der Stufe"),
    ("for wort in []:\n    assert wort == text.gruss()", "nach der Stufe"),
])
def test_was_nichts_mehr_prueft_gilt_nicht(git_repo, rumpf, wann):
    with pytest.raises(planer.NichtInForm) as e:
        _lies(git_repo, _fassung(rumpf))
    assert str(e.value).startswith(f"test_gruss: {wann} auch dann grün, wenn jede Prüfung"), str(e.value)


def test_nur_die_stummen_faelle_nennt_die_meldung(git_repo):
    """Zwei Fälle angepasst, einer prüft noch: Genannt ist der andere."""
    code = "def gruss():\n    return 'neu'\n\n\ndef rest():\n    return False\n"
    neu = _fassung("assert text.gruss()").replace("assert text.rest()", "try:\n        assert text.rest()\n"
                                                                      "    except AssertionError:\n        pass")
    with pytest.raises(planer.NichtInForm) as e:
        _lies(git_repo, neu, code, faelle=("test_gruss", "test_rest"))
    assert str(e.value).startswith("test_rest: nach der Stufe"), str(e.value)


def _mit_rumpf(rumpf, kopf=""):
    """Ein Test mit einem Fall aus dem Rumpf und daneben einem, der mit assert prüft."""
    return ALT.replace("import text\n", f"import pytest\n\nimport text\n{kopf}").replace(
        "    assert text.gruss() == 'alt'\n", "".join(f"    {z}\n" for z in rumpf.split("\n")))


RAISES = "with pytest.raises(TypeError, match='argument'):\n    text.gruss(1, 2)"
SCHLUCKT = "try:\n    with pytest.raises(TypeError):\n        text.gruss(1, 2)\nexcept Exception:\n    pass"
HILFE = "\n\ndef pruefe(wort):\n    assert wort in ('alt', 'neu')\n\n\ndef ueber(wort):\n    pruefe(wort)\n"


@pytest.mark.parametrize("alt, neu, kopf, gilt", [
    ("with pytest.raises(TypeError):\n    text.gruss(1)", RAISES, "", True),
    ("with pytest.raises(TypeError):\n    text.gruss(1)", SCHLUCKT, "", False),
    ("text.gruss()", "text.gruss(*[])", "", True),  # lief schon vorher nur durch
    ("ueber(text.gruss())", "wort = text.gruss()\nueber(wort)", HILFE, True),
    ("ueber(text.gruss())", "try:\n    ueber(text.gruss())\nexcept AssertionError:\n    pass", HILFE, False),
])
def test_auch_raises_und_eine_hilfsfunktion_pruefen(git_repo, alt, neu, kopf, gilt):
    """Neben einem Fall mit assert: So hätte die Sperre einen guten Test ohne assert abgelehnt."""
    neu = _mit_rumpf(neu, kopf)
    if gilt:
        assert _lies(git_repo, neu, "def gruss(wort='neu'):\n    return wort\n", _mit_rumpf(alt, kopf)) == neu
        return
    with pytest.raises(planer.NichtInForm, match="^test_gruss: nach der Stufe auch dann grün"):
        _lies(git_repo, neu, "def gruss(wort='neu'):\n    return wort\n", _mit_rumpf(alt, kopf))


def test_ohne_einen_fall_der_prueft_faehrt_sie_nichts(monkeypatch):
    """pytest ohne Namen führe die ganze Suite."""
    monkeypatch.setattr(selbstpruefung, "tests_gruen", lambda *a: pytest.fail("ein Lauf ohne Fall"))
    assert planer._stumm(".", [], "tests/test_text.py", _mit_rumpf("text.gruss()"), "", ["test_gruss"], {}) == []


def test_wie_eine_falsche_pruefung_aussieht():
    text = ("with pytest.raises(ValueError, match='x') as e:\n    f()\nassert e\nraises(expected_exception=A)\n"
            "pytest.raises(A, f, 1, menge=2)\nmock.raises\n")
    nie = "type('Nie', (Exception,), {})"
    assert testanpassung.jede_pruefung_falsch(text) == (
        f"with pytest.raises({nie}) as e:\n    f()\nassert False\nraises({nie})\n"
        f"pytest.raises({nie}, f, 1, menge=2)\nmock.raises\n")


def test_unter_vielen_nennt_sie_nur_den_stummen(git_repo):
    """Die Ausgabe von pytest ist gekürzt; vierzig rote Zeilen passen nicht hinein."""
    namen = [f"test_ein_recht_langer_name_fuer_den_fall_nummer_{n}" for n in range(40)]
    alt = "import text\n" + "".join(f"\n\ndef {n}():\n    assert text.gruss() == 'alt'\n" for n in namen)
    neu = alt.replace("== 'alt'", "in ('alt', 'neu')").replace(
        f"def {namen[0]}():\n    assert text.gruss() in ('alt', 'neu')", f"def {namen[0]}():\n    text.gruss()")
    with pytest.raises(planer.NichtInForm, match=f"^{namen[0]}: nach der Stufe"):
        _lies(git_repo, neu, alt=alt, faelle=namen)


def test_die_anfrage_sagt_es_vorher():
    assert "Jeder Fall merkt weiter, wenn etwas kaputt ist: kein try mit except" in planer.BESTAND


@pytest.mark.parametrize("rumpf, stumm", [
    ("assert text.gruss() == 'neu'", False),
    ("try:\n    assert text.gruss() == 'alt'\nexcept AssertionError:\n    pass", True),
])
def test_auch_ein_fix_von_frank_macht_keinen_test_stumm(git_repo, rumpf, stumm):
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\npythonpath = ["src"]\n')
    _schreibe(git_repo, "src/text.py", VORHER.replace("'alt'", "'neu'"))
    _commit(git_repo, "nach dem Fix")
    grund = testanpassung.pruefen(git_repo, "tests/test_text.py", ALT, _fassung(rumpf))
    assert (grund or "").startswith("test_gruss: auch dann grün") if stumm else grund is None, grund


@pytest.mark.parametrize("alt, neu", [
    ("with pytest.raises(KeyError):\n    text.gruss()", "with pytest.raises(ValueError):\n    text.gruss()"),
    ("text.gruss()", "text.gruss(1)"),  # prüfte schon vorher nur, dass nichts abbricht
])
def test_ein_fix_von_frank_darf_einen_fall_ohne_assert_anpassen(git_repo, alt, neu):
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\npythonpath = ["src"]\n')
    _schreibe(git_repo, "src/text.py", VORHER.replace("def gruss():\n    return 'alt'\n",
                                                      "def gruss(*a):\n    if not a:\n        raise ValueError\n"))
    _commit(git_repo, "nach dem Fix")
    assert testanpassung.pruefen(git_repo, "tests/test_text.py", _mit_rumpf(alt), _mit_rumpf(neu)) is None


NEUN = (f"from flutterbruecke import zeige\n\n\ndef test_a():\n    with zeige({SEITE!r}, 'EinkaufSeite') as a:\n"
        "        assert a.zeigt('Einkauf')\n")


@MIT_FLUTTER
def test_die_fassung_aus_der_generalprobe(tmp_path, git_repo, werkstatt):  # noqa: F811
    """So wie das Modell sie schrieb: Vor der Stufe greift die Prüfung noch, nach ihr schluckt except den Fehler."""
    _projekt(git_repo, **{"tests/test_seite.py": NEUN})
    _commit(git_repo, "app")
    stufen = planer._stufen([_stufe(1, L, "EinkaufListe")], [LISTE])  # ohne die nachgezogene Zeile, wie damals
    neu = NEUN.replace("    with zeige(", "    try:\n        with zeige(").replace(
        "        assert a", "            assert a") + "    except RuntimeError:\n        pass\n"
    with pytest.raises(planer.NichtInForm) as e:
        planer.bestand_lesen(f"```python\n{neu}```\n", git_repo, stufen, "tests/test_seite.py", NEUN, ["test_a"], {})
    if "vor der Stufe rot" in str(e.value):
        pytest.skip(str(e.value)[:300])
    assert str(e.value).startswith("test_a: nach der Stufe auch dann grün"), str(e.value)
