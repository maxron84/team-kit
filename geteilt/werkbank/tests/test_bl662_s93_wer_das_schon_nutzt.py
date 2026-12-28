"""Welle S93 (Kit-BL-662): plan sagt dem Modell gleich, welche Zeilen der App nach der Stufe weiterlaufen müssen.

DER ANLASS (2026-12-28, Generalprobe in Flutter: die dritte Kaskade, zweimal geplant, nur mit dem lokalen Modell)
    Eine Todoliste bekam mehrere Listen. Die Stufe mit dem Speicher stellte lade und speichere auf mehrere Listen um,
    die Seite ruft beide, und ihre Stufe kommt erst zwei später. Dann lässt sich die App nicht mehr übersetzen, und das
    Kit lehnt die Stufe ab (Kit-BL-654). Beide Male fiel so der erste Versuch durch, und der zweite dachte bis zu drei
    Minuten nach: Welche Zeilen es sind, stand vorher nirgends in der Anfrage.

WAS DER OWNER SAGTE
    „Vor allem was erheblich Verzögerungen wie heute angeht, und allgemeine unnötige Verzögerungen, das ist
    selbstredend zu beheben.“

GEPRÜFT
    1. Die Anfrage nennt jede Zeile, die nutzt, was die Stufe ändert, mit der Stufe, die sie erst später ändert.
    2. Ein Name nur als Typ, in einem Kommentar oder einem Text zählt nicht, eine neue Datei hat keine Nutzer.
    3. Es gilt der Stand nach den Stufen davor. In den anderen Sprachen ändert sich an der Anfrage nichts.
"""
import planer
import pytest
import wege

LADEN, SEITE, START = "src/daten/speicher.dart", "src/oberflaeche/hauptseite.dart", "src/main.dart"
Z = "`" * 3
DATEIEN = {
    "src/logik/todo.dart": "class TodoListe {\n  final List<String> items;\n  TodoListe({this.items = const []});\n}\n",
    LADEN: "Future<List<String>> lade() async => [];\n\nFuture<void> speichere(List<String> items) async {}\n",
    SEITE: """import '../daten/speicher.dart';
import '../logik/todo.dart';

// lade() kommt vom Gerät
class Hauptseite {
  TodoListe? _liste;
  final List<TodoListe> alle = [];

  Future<void> laden() async {
    _liste = TodoListe(items: await lade());
    print('lade()');
  }

  Future<void> setzen(TodoListe neu) => speichere(neu.items);
}
""",
    START: "import 'oberflaeche/hauptseite.dart';\n\nvoid main() => Hauptseite().laden();\n",
}


def _stufe(nr, datei, *funktionen, neu=False):
    return {"nr": nr, "titel": f"T{nr}", "datei": datei, "neu": neu, "funktionen": [*funktionen], "inhalt": "I."}


@pytest.fixture
def projekt(tmp_path):
    for name, text in DATEIEN.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text, encoding="utf-8")
    return tmp_path


SCHNITT = [_stufe(1, LADEN, "lade", "speichere", "ladeListen"), _stufe(2, "src/oberflaeche/dialog.dart", neu=True),
           _stufe(3, SEITE, "Hauptseite")]


def _stellen(text):
    return [z for z in text.split("\n") if z.startswith("src/")]


def test_jede_zeile_die_es_nutzt_mit_ihrer_stufe(projekt):
    assert _stellen(planer._nutzer(projekt, SCHNITT, [], SCHNITT[0])) == [
        f"{SEITE} (Stufe 3), Zeile 10: _liste = TodoListe(items: await lade());",
        f"{SEITE} (Stufe 3), Zeile 14: Future<void> setzen(TodoListe neu) => speichere(neu.items);"]
    assert _stellen(planer._nutzer(projekt, SCHNITT, ["", ""], SCHNITT[2])) == [
        f"{START} (keine Stufe danach), Zeile 3: void main() => Hauptseite().laden();"]


def test_nur_als_typ_zaehlt_ein_name_nicht(projekt):
    s = _stufe(1, "src/logik/todo.dart", "TodoListe")
    assert _stellen(planer._nutzer(projekt, [s], [], s)) == [
        f"{SEITE} (keine Stufe danach), Zeile 10: _liste = TodoListe(items: await lade());"]


@pytest.mark.parametrize("s", [_stufe(1, "src/daten/neu.dart", "lade", neu=True), _stufe(1, LADEN, "ladeListen"),
                               _stufe(1, LADEN), _stufe(1, "src/daten/gibt_es_nicht.dart", "lade")])
def test_ohne_nutzer_steht_nichts_da(projekt, s):
    assert planer._nutzer(projekt, [s], [], s) == ""


def test_es_gilt_der_stand_nach_den_stufen_davor(projekt):
    """Eine frühere Stufe änderte die Seite schon: Sie ruft lade jetzt woanders."""
    schnitt = [_stufe(1, SEITE, "Hauptseite"), _stufe(2, LADEN, "lade")]
    text = f"**Umsetzung:** x.\n\n{Z}dart\nclass Hauptseite {{\n  Future<void> laden() => lade();\n}}\n{Z}"
    (stelle,) = _stellen(planer._nutzer(projekt, schnitt, [text], schnitt[1]))
    assert stelle.startswith(f"{SEITE} (keine Stufe danach), Zeile ")
    assert stelle.endswith(": Future<void> laden() => lade();")


def test_hoechstens_so_viele_dass_die_frage_kurz_bleibt(projekt):
    (projekt / START).write_text("void main() {\n" + "  lade();\n" * 30 + "}\n", encoding="utf-8")
    assert len(_stellen(planer._nutzer(projekt, SCHNITT, [], SCHNITT[0]))) == planer.NUTZER_ZEILEN


@pytest.mark.parametrize("sprache, da", [("flutter", True), ("js", False), ("python", False)])
def test_es_steht_in_der_anfrage_der_stufe(projekt, sprache, da):
    a = {"text": "AUFTRAG", "dateien": [], "sprache": wege.SPRACHEN[sprache]}
    anfrage = planer.anfrage_vorlage(a, projekt, SCHNITT, [], SCHNITT[0])
    assert ("=== WER DAS SCHON NUTZT ===" in anfrage) == da
    if da:
        vorn, hinten = anfrage.split("=== DIESE STUFE ===")[1].split("=== FRÜHERE STUFEN ===")
        assert "Zeile 10: " in vorn and "bleibt die alte unverändert stehen" in vorn and "WER DAS" not in hinten
    assert ("neben lade etwa ladeListen" in planer.SCHNITT_FLUTTER) and "ladeListen" not in planer.SCHNITT_JS
