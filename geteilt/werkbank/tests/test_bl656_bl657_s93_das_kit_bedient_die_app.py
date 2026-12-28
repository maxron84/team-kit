"""Welle S93 (Kit-BL-656 bis 658): Das Kit bedient die App in Flutter selbst.

DER ANLASS (2026-12-27, Probe des Kits: eine Todoliste, gebaut nur mit dem lokalen Modell)
    Wer „Eintragen“ drückte, bevor die App ihre Liste geladen hatte, ließ sie abstürzen. Harry fand es, aber einen Test
    dazu konnte niemand schreiben: Die Brücke wartete immer, bis geladen war. So kam ein Test, den kein Fix grün machen
    konnte, und Frank und Axel verloren daran mehr als eine Viertelstunde.

WAS DER OWNER SAGTE
    „Training des Teamkits nimmst du selbständig vor, soweit ich weiß kommen Dart und Flutter dran.“ Und: „Vor allem was
    erheblich Verzögerungen wie heute angeht, und allgemeine unnötige Verzögerungen, das ist selbstredend zu beheben.“

GEPRÜFT
    BL-656: laedt=True hält die App im Laden an, bei app, zeige und neustart; geladen() lässt sie weiter; falsch benutzt
        sagt die Brücke, warum. bedienbar nennt, was man bedienen kann, und ein DartFehler die Dateien auf dem Weg.
        Ein Test zu einem Fund beim Laden, der erst danach hinsieht, bekommt das gesagt, bevor er läuft.
    BL-657: Die richtige App übersteht die Probe. Von den Fehlern, die hier eingebaut sind, findet sie jeden einmal;
        jeder Test, den das Kit dazu schreibt, ist am Fehler rot und an der richtigen App grün. Eine Schleife beendet
        sie sofort. Was die App vor der Kaskade speicherte, muss danach noch da sein. Harry meldet den Fund samt
        Auftrag an Frank, und nie zweimal.
    BL-658: In der ersten Kaskade wissen Harry, Marv und die Gegenprobe, dass es Daten von früher nicht gibt; in jeder
        Sprache, und nur dann.
Ohne Flutter und ohne seine Pakete (flutter pub get einmal im Netz) laufen nur die Teile, die keine App starten.
"""
import ast
import contextlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import absturzprobe
import appprobe
import frank
import lmsteuerung
import pytest
import sweep
from appprobe import GELADEN, NEUSTART, Bild, Griff, Lauf, Panne
from test_bl396_s92_der_weg_in_flutter import MIT_FLUTTER, _projekt
from test_bl396_s92_flutterbruecke import DATEIEN, E, L
from test_bl582_s84a_php_und_mariadb import _schreibe

WERKBANK = Path(appprobe.__file__).resolve().parent
SPEICHER, SEITE, START = "src/daten/speicher.dart", "src/oberflaeche/einkauf_seite.dart", "src/main.dart"
PLAN = "plans/team-kaskade-2-mehr.md"


def _anders(text, *paare):
    """text mit jeder Stelle ersetzt; jede steht genau einmal da."""
    for alt, neu in paare:
        assert text.count(alt) == 1, (text.count(alt), alt)
        text = text.replace(alt, neu)
    return text


# --- Die richtige App und ihre Fehler --------------------------------------------------------------------------------

LADEN = """    laden().then((geladen) {
      if (mounted) setState(() => _zettel = geladen);
    });
"""
GUT = {
    **{name: DATEIEN[name] for name in ("pubspec.yaml", START, E, L)},
    SPEICHER: """import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

import '../logik/einkauf.dart';

const schluessel = 'zettel';

Future<void> speichern(List<Posten> zettel) => SharedPreferencesAsync().setString(schluessel, jsonEncode(zettel));

Future<List<Posten>> laden() async {
  final text = await SharedPreferencesAsync().getString(schluessel);
  if (text == null) return [];
  try {
    return [for (final e in jsonDecode(text) as List) Posten.fromJson(e as Map<String, dynamic>)];
  } on Object {
    await SharedPreferencesAsync().setString('$schluessel.defekt', text);
    throw const FormatException('Der Zettel ist nicht lesbar.');
  }
}
""",
    SEITE: _anders(DATEIEN[SEITE], (LADEN, """    laden()
        .onError<FormatException>((fehler, _) {
          _fehler = fehler.message;
          return [];
        })
        .then((geladen) {
          if (mounted) setState(() => _zettel = geladen);
        });
""")),
}
NAME = """      title: Text(
        zettel[i].name,
        style: zettel[i].gekauft ? const TextStyle(decoration: TextDecoration.lineThrough) : null,
      ),
"""
OHNE_VORGABE = """    gekauft: json['gekauft'] as bool? ?? false,
"""
FEHLER = {  # je App ihre Fehler, jede Datei mit ihren Änderungen
    "viele": {
        SEITE: [("final zettel = _zettel;", "final zettel = _zettel ?? const <Posten>[];"),
                ("if (ja == true) await", "if (ja!) await"), (".onError<FormatException>", ".onError<StateError>")],
        L: [(NAME, "      title: Row(children: [Text(zettel[i].name)]),\n")],
        SPEICHER: [("} on Object {", "} on StateError {")],
        E: [("  return [...zettel,", "  if (name.startsWith('-')) throw StateError('Kein Name: $name');\n  return ["
                                     "...zettel,")]},
    "verliert": {
        SEITE: [("List<Posten>? _zettel;", "List<Posten>? _zettel = [];"),
                ("body: zettel == null", "body: _fehler?.contains('lesbar') ?? false\n          ? Center(child: Text("
                                         "_fehler!))\n          : zettel == null")]},
    "haengt": {E: [("  return [...zettel,", "  while (name.length > 3) {}\n  return [...zettel,")]},
    "schluessel": {SPEICHER: [("const schluessel = 'zettel';", "const schluessel = 'posten';")]},
    "form": {E: [(OHNE_VORGABE, OHNE_VORGABE.replace(" as bool? ?? false", " as bool") + "    laden: json['laden'] as "
                                                                                       "String,\n"),
                 ("this.gekauft = false}", "this.gekauft = false, this.laden = 'Markt'}"),
                 ("  final bool gekauft;\n", "  final bool gekauft;\n  final String laden;\n"),
                 ("'gekauft': gekauft}", "'gekauft': gekauft, 'laden': laden}")],
             SPEICHER: [("} on Object {", "} on StateError {")]},
}
APPS = {"gut": GUT, **{name: {**GUT, **{datei: _anders(GUT[datei], *paare) for datei, paare in je.items()}}
                       for name, je in FEHLER.items()}}
ALT = ("gut", "schluessel", "form")  # diese Apps gab es schon vor der Kaskade, in der richtigen Fassung


def _git(ort, *worte):
    wer = ("-c", "user.name=Test", "-c", "user.email=test@example.invalid")
    return subprocess.run(["git", "-C", str(ort), *wer, *worte], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _legen(ort, name):
    """Das Projekt mit dieser App; gab es sie schon vor der Kaskade, steht davor ein Commit mit dem Plan."""
    _projekt(ort, (), **(GUT if name in ALT else APPS[name]))
    _schreibe(ort, "plans/beutebuch.md", "# Beutebuch\n")
    _schreibe(ort, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    if not (ort / ".git").exists():
        _git(ort, "init", "-q")
    _schreibe(ort, ".gitignore", "__pycache__/\n.pytest_cache/\n")
    if name in ALT:
        _git(ort, "add", "-A")
        _git(ort, "commit", "-qm", "kaskade 1")
        _schreibe(ort, PLAN, "# Kaskade 2\n")
        _git(ort, "add", "-A")
        _git(ort, "commit", "-qm", "plan")
        for datei, text in APPS[name].items():
            _schreibe(ort, datei, text)
    _git(ort, "add", "-A")
    _git(ort, "commit", "-qm", "stand", "--allow-empty")
    return ort


def _pytest(ort, *tests):
    umgebung = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST")}
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rA", *tests], cwd=ort,
                       env=umgebung, capture_output=True, text=True, encoding="utf-8", timeout=300, check=False)
    return r.stdout


@pytest.fixture(scope="module", autouse=True)
def ruhig():
    """Zwei Geräte je Probe und viel Zeit, damit auch ein voller Rechner nichts rot macht; dieselbe Werkstatt wie im
    Test der Brücke."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(appprobe, "GERAETE", 2)
        mp.setattr(appprobe, "ZEIT_S", 600)
        if "FLUTTERBRUECKE_ORDNER" not in os.environ:
            mp.setenv("FLUTTERBRUECKE_ORDNER", str(Path(tempfile.gettempdir()) / "flutterbruecke-kit"))
        yield mp


@pytest.fixture(scope="module")
def laeufe(tmp_path_factory, ruhig):
    """Je App (Ordner, Pannen, Satz), drei zugleich. Die Ordner entstehen vorher, einer nach dem anderen: Der erste
    mktemp räumt den Ordner aller Tests, und zugleich räumte ihn einer dem anderen weg."""
    orte = {name: tmp_path_factory.mktemp(name) for name in APPS}

    def einer(name):
        ort = _legen(orte[name], name)
        return name, (ort, *appprobe.probe(ort, PLAN if name in ALT else None))
    ruhig.setattr(appprobe, "FRIST_S", 8)
    with ThreadPoolExecutor(3) as gruppe:
        return dict(gruppe.map(einer, APPS))


# --- BL-657: die Probe -----------------------------------------------------------------------------------------------

@MIT_FLUTTER
def test_die_richtige_app_uebersteht_die_probe(laeufe):
    _, pannen, satz = laeufe["gut"]
    assert pannen == [], [appprobe.fund(p) for p in pannen]
    m = re.fullmatch(r"App-Probe: (\d+) Ansichten, (\d+) Durchgänge in \d+ s, kein Fehler", satz)
    assert m and int(m[1]) >= 8 and int(m[2]) >= 100, satz


@MIT_FLUTTER
def test_jeden_eingebauten_fehler_findet_sie_einmal(laeufe):
    gefunden = {name: {appprobe.titel(p): (p.art, p.klasse) for p in laeufe[name][1]} for name in FEHLER}
    assert gefunden["viele"] == {
        "einkauf_seite.dart: Die App stürzt ab: Zurück drücken": ("bedienen", "_TypeError"),
        "einkauf_seite.dart: Bevor die App geladen hat, stürzt sie ab: „Dazu“ drücken": ("laden", "_TypeError"),
        "einkauf.dart: Die App stürzt ab, wenn im Feld „Neuer Posten“ „-1“ steht": ("eingabe", "StateError"),
        "speicher.dart: Kann die App ihre Daten nicht lesen, stürzt sie ab": ("unlesbar", "FormatException"),
        "einkauf_liste.dart: Ein langer Text passt nicht auf den Bildschirm": ("ueberlauf", "Ueberlauf")}
    assert gefunden["verliert"] == {
        "einkauf_seite.dart: Was man eintippt, bevor die App geladen hat, geht verloren oder löscht andere Einträge": (
            "verloren", "verloren"),
        "speicher.dart: Kann die App ihre Daten nicht lesen, lässt sich nichts mehr eintragen": (
            "unlesbar", "verloren")}
    assert gefunden["schluessel"] == {
        "speicher.dart: Was vor dieser Kaskade gespeichert war, ist danach nicht mehr zu sehen": (
            "altdaten", "verloren")}
    assert [(p.art, p.klasse, bool(p.weg)) for p in laeufe["form"][1]] == [("altdaten", "_TypeError", False)]
    assert laeufe["viele"][2].endswith(", 5 Fehler") and laeufe["form"][2].endswith(", 1 Fehler")


@MIT_FLUTTER
def test_eine_schleife_beendet_die_probe(laeufe):
    """Jeder weitere Weg in die Schleife kostete noch einmal die ganze Frist."""
    _, pannen, satz = laeufe["haengt"]
    assert [(p.art, appprobe.titel(p)) for p in pannen] == [
        ("haengt", "einkauf_seite.dart: Die App hängt: „Dazu“ drücken")], pannen
    assert "beendet" not in satz and int(re.search(r"in (\d+) s", satz)[1]) < 90, satz


@MIT_FLUTTER
def test_der_fund_sagt_was_der_mensch_sieht_und_wo_es_hingehoert(laeufe):
    je = {p.art: p for p in laeufe["viele"][1]}
    f = appprobe.fund(je["bedienen"])
    assert f["Reproschritte"] == [
        "1. Die App starten, auf dem Gerät liegt noch nichts", "2. In das Feld „Neuer Posten“ „Milch kaufen“ eintippen",
        "3. „Dazu“ drücken", "4. „Löschen“ drücken", "5. Zurück drücken"], f
    assert f["Realität"][0].startswith("Dart bricht ab: _TypeError: Null check operator used on a null value ("
                                       f"{SEITE}:"), f
    assert f["Schweregrad"] == "hoch" and je["bedienen"].dateien[0] == SEITE
    assert je["eingabe"].dateien[0] == E and je["ueberlauf"].dateien[0] == L
    assert je["unlesbar"].dateien == [SPEICHER, SEITE], "wo gelesen wird und die Seite, die lädt"
    alt = laeufe["schluessel"][1][0]
    f = appprobe.fund(alt)
    assert alt.dateien[0] == SPEICHER and f["Schweregrad"] == "kritisch", (alt, f)
    assert f["Reproschritte"][0].startswith("1. In der App, wie sie vor dieser Kaskade war: in das Feld „Neuer Posten“ "
                                            "„Fahrrad putzen“ eintippen; „Dazu“ drücken; "), f
    assert f["Realität"] == ["„Fahrrad putzen“ und „Oma anrufen“ sind danach nicht mehr da, auch nicht zwei Handgriffe "
                             "weiter."], f


@MIT_FLUTTER
def test_jeder_test_des_kits_ist_vorher_rot_und_nachher_gruen(laeufe):
    gut, je = laeufe["gut"][0], {}
    _schreibe(laeufe["haengt"][0], "tests/conftest.py", "import flutterbruecke\n\nflutterbruecke.FRIST_S = 5\n")
    for name in FEHLER:
        ort, pannen, _ = laeufe[name]
        for i, p in enumerate(pannen, 1):
            test = f"tests/test_hm{i}_{name}.py"
            text = appprobe.reproducer(p, f"HM-{i}")
            assert text.startswith(f'"""Reproducer zu HM-{i}, geschrieben von der App-Probe des Kits (Kit-BL-657): ')
            _schreibe(ort, test, text)
            _schreibe(gut, test, text)
            je.setdefault(name, []).append(test)
    with ThreadPoolExecutor(3) as gruppe:
        rot = dict(zip(je, gruppe.map(lambda name: _pytest(laeufe[name][0], *je[name]), je)))
    for name, tests in je.items():
        for test in tests:
            assert re.search(rf"^FAILED {test}::", rot[name], re.M), (name, test, rot[name][-3000:])
        assert "fehlt" not in "".join(re.findall(r"^FAILED .*", rot[name], re.M)), rot[name][-3000:]
    gruen = _pytest(gut, *sum(je.values(), []))
    assert not re.search(r"^(FAILED|ERROR)", gruen, re.M) and gruen.count("\nPASSED") >= 9, gruen[-3000:]


@MIT_FLUTTER
def test_harry_meldet_den_fund_mit_test_und_nie_zweimal(git_repo, laeufe, capsys, monkeypatch):
    _legen(git_repo, "schluessel")
    assert absturzprobe.harry(git_repo, PLAN) == 1
    aus, satz = capsys.readouterr().out, "Was vor dieser Kaskade gespeichert war, ist danach nicht mehr zu sehen"
    assert re.search(r"^App-Probe: \d+ Ansichten, \d+ Durchgänge in \d+ s, 1 Fehler \(Kit-BL-657\)$", aus, re.M), aus
    assert f"Fund HM-1: speicher.dart: {satz}" in aus, aus
    f = frank.fund((git_repo / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-1")
    assert f["status"].startswith("an Frank übergeben") and f["reproducer"] == "tests/test_hm1_speicher.py", f
    assert frank.pruefe(f, git_repo)[0] == [SPEICHER, E], "wo gelesen wird und wie ein Posten von früher entsteht"
    test = (git_repo / "plans/frank/hm-1/stufe-1/tests/test_hm1_speicher.py").read_text(encoding="utf-8")
    assert "def test_was_frueher_gespeichert_war_ist_noch_da(text):" in test
    assert _git(git_repo, "status", "--short") == "", "alles committet, nichts liegt herum"
    monkeypatch.setattr(appprobe, "probe", lambda *_: laeufe["schluessel"][1:])  # ein anderer Lauf an derselben App
    assert absturzprobe.harry(git_repo, PLAN) == 0, "derselbe Fehler heißt in jedem Lauf gleich"
    assert "1 davon stehen schon im Beutebuch (Kit-BL-657)" in capsys.readouterr().out


@MIT_FLUTTER
def test_das_verb_sagt_was_nicht_geht_und_traegt_nichts_ein(laeufe, capsys, monkeypatch):
    ort, pannen, satz = laeufe["verliert"]
    monkeypatch.setattr(appprobe, "probe", lambda wurzel, plan=None: (pannen, satz))
    assert absturzprobe.main(ort) == 6
    aus = capsys.readouterr().out
    assert aus.startswith("App-Probe: ") and "geht verloren oder löscht andere Einträge (hoch). „" in aus, aus
    assert "  Nachstellen: Die App starten; was auf dem Gerät liegt, kann sie nicht lesen → In das Feld" in aus, aus
    monkeypatch.setattr(appprobe, "probe", lambda wurzel, plan=None: ([], "App-Probe: kein Fehler"))
    assert absturzprobe.main(ort) == 0
    monkeypatch.setattr(appprobe, "probe", lambda wurzel, plan=None: ([], ""))
    assert absturzprobe.main(ort) == 3 and "src/main.dart fehlt" in capsys.readouterr().err
    assert _git(ort, "status", "--short", "plans") == ""


# --- BL-657 ohne App -------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("griff, satz, zeile", [
    (Griff("tippe", ("Neu", "Milch")), "in das Feld „Neu“ „Milch“ eintippen", 'versuche(a.tippe, "Neu", "Milch")'),
    (Griff("tippe", (None, appprobe.LANG)), "in das Feld einen langen Text (203 Zeichen) eintippen",
     "versuche(a.tippe, null, LANG)".replace("null", "None")),
    (Griff("tippe", ("Neu", "   ")), "in das Feld „Neu“ nur Leerzeichen eintippen", 'versuche(a.tippe, "Neu", "   ")'),
    (Griff("tippe", ("Neu", "x" * 120)), "in das Feld „Neu“ einen langen Text (120 Zeichen) eintippen",
     'versuche(a.tippe, "Neu", "x" * 120)'),
    (Griff("druecke", ("Dazu",)), "„Dazu“ drücken", 'versuche(a.druecke, "Dazu")'),
    (Griff("druecke", ("Löschen",), 2), "„Löschen“ (das 3. von oben) drücken", 'versuche(a.druecke, "Löschen", nr=2)'),
    (Griff("schalte", ("Milch",)), "den Haken bei „Milch“ drücken", 'versuche(a.schalte, "Milch")'),
    (Griff("wische", ("links", "Milch")), "„Milch“ nach links wischen", 'versuche(a.wische, "links", "Milch")'),
    (Griff("ziehe", ("Milch", "Brot")), "„Milch“ auf den Platz von „Brot“ ziehen",
     'versuche(a.ziehe, "Milch", "Brot")'),
    (Griff("waehle_tag", (date(2027, 1, 7),)), "im Kalender einen Tag wählen",
     "versuche(a.waehle_tag, date(2027, 1, 7))"),
    (Griff("zurueck"), "Zurück drücken", "versuche(a.zurueck)"),
    (NEUSTART, "die App schließen und wieder öffnen", "a.neustart()"),
    (Griff("neustart", laedt=True), "die App schließen und wieder öffnen, aber sie lädt noch",
     "a.neustart(laedt=True)"),
    (GELADEN, "warten, bis die App geladen hat", "a.geladen()"),
])
def test_ein_handgriff_als_satz_und_als_test(griff, satz, zeile):
    assert griff.satz == satz and appprobe._zeile(griff) == zeile
    assert ast.parse(zeile)


@pytest.mark.parametrize("name, wert", [
    ("Neue Aufgabe", "Milch kaufen"), ("Bis wann?", "24.12.2026"), ("Geburtstag", "24.12.2026"), ("Betrag", "12"),
    ("Menge in Stück", "12"), ("Uhrzeit", "10:30"), ("E-Mail", "anna@example.org"), (None, "Milch kaufen"),
    ("Alltag", "Milch kaufen"), ("Arbeit", "Milch kaufen")])
def test_was_ein_mensch_in_ein_feld_tippt(name, wert):
    assert appprobe._ueblich(name)[0] == wert


def _teil(art, name, nr=None, **dazu):
    return {"art": art, "name": name, "nr": nr, "aktiv": True, **dazu}


def _feld(label, inhalt="", **dazu):
    return {"art": "feld", "label": label, "hinweis": None, "key": None, "inhalt": inhalt, "aktiv": True, "nr": None,
            **dazu}


def test_was_man_von_einer_ansicht_aus_tun_kann():
    bild = Bild([_feld("Neu"), _teil("knopf", "Dazu"), _teil("knopf", "Aus", aktiv=False), _teil("knopf", None),
                 *(_teil("knopf", "Löschen", i) for i in range(5)), _teil("haken", "Milch kaufen"),
                 _teil("knopf", "Milch kaufen", 1),
                 _teil("wischbar", "Milch kaufen"), _teil("ziehbar", "Milch kaufen"), _teil("ziehbar", "Brot holen")])
    folgen = appprobe.folgen(bild, True)
    tippe = Griff("tippe", ("Neu", "Milch kaufen"))
    assert (Griff("druecke", ("Dazu",)),) in folgen and (tippe, Griff("druecke", ("Dazu",))) in folgen
    assert {f[0].nr for f in folgen if f[0].angaben == ("Löschen",)} == {0, 4}, "von vielen gleichen zwei"
    assert [f for f in folgen if f[-1].angaben == ("Aus",)] == [(tippe, Griff("druecke", ("Aus",)))], (
        "was gesperrt ist, drückt sie erst, wenn die Felder ausgefüllt sind")
    assert (Griff("schalte", ("Milch kaufen",)),) in folgen
    assert [f for f in folgen if f[0].tu == "halte"] == [(Griff("halte", ("Milch kaufen",), 1),)], "nur einen Eintrag"
    assert {f[0].angaben[0] for f in folgen if f[0].tu == "wische"} == {"links", "rechts"}
    assert (Griff("ziehe", ("Milch kaufen", "Brot holen")),) in folgen
    assert (tippe, Griff("bestaetige")) in folgen and folgen[-1] == (Griff("zurueck"),)
    assert Griff("zurueck") not in [g for f in appprobe.folgen(bild, False) for g in f], "auf der ersten Seite nicht"
    tag, = appprobe.folgen(Bild([{"art": "kalender", "name": None, "nr": None, "aktiv": True}]), False)
    assert tag[0].tu == "waehle_tag" and tag[0].angaben[0] > date.today()


def test_ein_griff_nimmt_von_mehreren_den_richtigen():
    getan = []
    app = SimpleNamespace(druecke=lambda *a, **k: getan.append((a, k)), neustart=lambda **k: getan.append(k))
    for griff in (Griff("druecke", ("Löschen",), 4), Griff("druecke", ("Dazu",)), NEUSTART,
                  Griff("neustart", laedt=True)):
        griff.tun(app)
    assert getan == [(("Löschen",), {"nr": 4}), (("Dazu",), {}), {}, {"laedt": True}]


def test_ist_die_zeit_um_hoert_sie_auf_und_sagt_es(git_repo, monkeypatch):
    class Geraet:
        def __init__(self, ort, name):
            self.gespielt = 0

        def spiele(self, lauf):
            self.gespielt += 1
            return Bild([_teil("knopf", f"Knopf {i} nach {lauf.griffe}") for i in range(3)])

        def schluss(self):
            zahlen.append(self.gespielt)
    zahlen = []
    monkeypatch.setattr(appprobe, "Geraet", Geraet)
    _schreibe(git_repo, START, "void main() {}\n")
    pannen, satz = appprobe.probe(git_repo, zeit_s=-1)
    assert pannen == [] and satz.endswith("; nach -1 s beendet, der Rest ist nicht geprüft"), satz
    assert sum(zahlen) == 2, "jedes Gerät nur die leere App"


def test_eine_ansicht_ist_dieselbe_mit_zwei_und_mit_drei_zeilen():
    zwei, drei = (Bild([_teil("knopf", "Löschen", i) for i in range(n)]) for n in (2, 3))
    assert zwei.ansicht == drei.ansicht
    assert Bild([_feld("Neu")]).ansicht != Bild([_feld("Neu", "Milch")]).ansicht
    bild = Bild([_feld("Neu", "Milch")], ["Neu", "Milch"])
    assert bild.liste == ["Neu"], "was im Feld steht, ist noch nicht eingetragen"
    assert Bild([_feld("Neu", "Milch")], ["Milch", "Milch"]).liste == ["Milch", "Milch"]


def test_ein_absturz_der_drei_sekunden_kostet_passiert_nur_zweimal():
    """Nach manchem Absturz lässt sich die App nicht einmal beenden, und das Gerät braucht einen neuen Prozess. In der
    dritten Kaskade der Probe ging die Hälfte der Minute dafür weg."""
    class Attrappe:
        gruppe, gefahren = ThreadPoolExecutor(1), []

        def spiele(self, lauf):
            self.gefahren.append(lauf.griffe)
            krach = any(g.angaben == ("Anlegen",) for g in lauf.griffe) and any(g.tu == "tippe" for g in lauf.griffe)
            return Bild(geht=not krach, teuer=krach)
    p, plus, dazu = appprobe.Probe(Attrappe()), Griff("druecke", ("+",)), Griff("druecke", ("Anlegen",))
    namen = [Griff("tippe", ("Name", wert)) for wert in ("a", "b", "c", "d")]
    bilder = p.alle("bedienen", [Lauf((plus, name, dazu)) for name in namen])
    assert [b.geht for b in bilder] == [False] * 4 and len(p.g.gefahren) == 2, "beim dritten Mal ist es bekannt"
    p.g.gefahren.clear()
    andere = [Lauf((plus, dazu)), Lauf((plus, namen[0], Griff("druecke", ("Abbrechen",)))),
              Lauf((namen[0], dazu), laedt=True)]
    assert [b.geht for b in p.alle("bedienen", andere)] == [True, True, False] and len(p.g.gefahren) == 3, (
        "ein leeres Feld, ein anderer Knopf und das Laden sind andere Wege")


def test_was_auf_dem_geraet_liegt_steht_im_test_als_python():
    werte = {"kurz": "kaputt", "lang": '[{"text":"Milch","fertig":false}]' * 20, "zahl": 3, "ja": True,
             "liste": ["a", "b"], "umlaut": "Grüße 🎉 \"'\\"}
    text = appprobe._speicher_literal(werte)
    assert ast.literal_eval(text) == werte and max(map(len, text.split("\n"))) <= 118, text
    assert appprobe._speicher_literal({"a": "b"}) == '{"a": "b"}'


ALLE = [
    Panne("start", "StateError", "x", "src/main.dart:3", [], [Lauf()]),
    Panne("altdaten", "_TypeError", "x", "", [SPEICHER], [Lauf((), {"a": "b"}, gefuellt=(Griff("druecke", ("+",)),))]),
    Panne("altdaten", "verloren", "Milch", "", [SPEICHER], [Lauf((), {"a": "b"})], ("Milch",)),
    Panne("bedienen", "_TypeError", "x", "", [SEITE], [Lauf((Griff("druecke", ("Dazu",)),))]),
    Panne("verloren", "verloren", "Milch, Brot", "", [SEITE], [Lauf(
        (Griff("tippe", ("Neu", "Brot")), Griff("druecke", ("Dazu",)), Griff("neustart", laedt=True),
         Griff("tippe", ("Neu", "Milch")), Griff("druecke", ("Dazu",)), GELADEN))], ("Milch", "Brot")),
    Panne("haengt", "Schleife", "x", "", [E], [Lauf((Griff("druecke", ("Dazu",)),))]),
    Panne("laden", "_TypeError", "x", "", [SEITE], [Lauf((Griff("druecke", ("Dazu",)), GELADEN), laedt=True)]),
    Panne("eingabe", "StateError", "x", "", [E], [Lauf((Griff("tippe", ("Neu", appprobe.LANG)),)), Lauf(
        (Griff("tippe", ("Neu", "-1")),))]),
    Panne("unlesbar", "FormatException", "a\n  b", "", [SPEICHER], [Lauf((), {"a": "kaputt"}), Lauf(
        (Griff("druecke", ("Dazu",)),), {"a": "kaputt"})]),
    Panne("unlesbar", "verloren", "Milch", "", [SPEICHER], [Lauf(
        (Griff("tippe", ("Neu", "Milch")), Griff("druecke", ("Dazu",))), {"a": "kaputt"})], ("Milch",)),
    Panne("ueberlauf", "Ueberlauf", "x", "", [L], [Lauf((), groesse=appprobe.QUER)]),
    Panne("veraltet", "veraltet", "x", "Knopf „Dazu“", [SEITE], [Lauf((Griff("tippe", ("Neu", "Milch")),)), Lauf()]),
    Panne("doppelt", "doppelt", "x", "Knopf „Dazu“", [SEITE], [Lauf(
        (Griff("druecke", ("Dazu",), mal=2), NEUSTART), langsam=True)], zahlen=(("Milch", 1, 2), ("1 offen", 1, 0))),
]


@pytest.mark.parametrize("panne", ALLE, ids=lambda p: p.art + ("-weg" if p.weg else ""))
def test_zu_jeder_art_ein_titel_ein_fund_und_ein_test(panne):
    f, text = appprobe.fund(panne), appprobe.reproducer(panne, "HM-7")
    baum = ast.parse(text)
    assert max(map(len, text.split("\n"))) <= 120, text
    assert all(f[k] and all("\n" not in z for z in f[k]) for k in ("Reproschritte", "Erwartung", "Realität")), f
    assert f["titel"] == appprobe.titel(panne) and f["Schweregrad"] == appprobe.ARTEN[panne.art]
    assert f["Erwartung"][0].startswith('Zusicherung "'), "danach sucht die Gegenprobe"
    tests = [k for k in baum.body if isinstance(k, ast.FunctionDef) and k.name.startswith("test_")]
    assert len(tests) == (1 if panne.weg else len(panne.laeufe)), text
    namen = {k.id for k in ast.walk(baum) if isinstance(k, ast.Name) and isinstance(k.ctx, ast.Load)}
    da = {k.name for k in ast.walk(baum) if isinstance(k, ast.FunctionDef)} | {
        n.asname or n.name for k in ast.walk(baum) if isinstance(k, (ast.Import, ast.ImportFrom)) for n in k.names} | {
        k.id for k in ast.walk(baum) if isinstance(k, ast.Name) and isinstance(k.ctx, ast.Store)} | {
        k.arg for k in ast.walk(baum) if isinstance(k, ast.arg)}
    eingebaut = set(__builtins__ if isinstance(__builtins__, dict) else dir(__builtins__))
    assert namen <= da | eingebaut, (namen - da, text)
    assert text.count("GERAET_1 = ") <= 1 and "GERAET_2" not in text, "dieselben Daten stehen nur einmal da"


def test_jede_art_ist_ganz():
    assert set(appprobe.ARTEN) == set(appprobe.ZUSAGEN) == set(appprobe.NAMEN) == {p.art for p in ALLE}
    assert set(appprobe.ARTEN.values()) == {"kritisch", "hoch", "mittel", "klein"}


def test_was_beim_laden_nicht_ging_muss_danach_nicht_da_sein():
    """Sperrt der Fix das Feld, bis geladen ist, gibt es den neuen Eintrag nicht; der von vorher bleibt trotzdem."""
    text = appprobe.reproducer(ALLE[4], "HM-1")
    assert 'getippt = versuche(a.tippe, "Neu", "Milch")' in text
    assert 'assert not getippt or any("Milch" in t for t in a.texte())' in text
    assert '        assert any("Brot" in t for t in a.texte())' in text


def test_wo_der_fix_hingehoert(tmp_path):
    for datei in (START, E, SPEICHER, L, SEITE):
        _schreibe(tmp_path, datei, GUT[datei])
    def dateien(art, da=(), weg=()):
        return appprobe._dateien(tmp_path, Panne(art, "x", "", "", list(da), [Lauf()], weg))
    assert dateien("bedienen", [START, L, "src/weg.dart"]) == [L], "der Start hat damit nichts zu tun"
    assert dateien("altdaten") == [SPEICHER, E] or dateien("altdaten") == sorted([SPEICHER, E])
    assert dateien("unlesbar", [SPEICHER]) == [SPEICHER, SEITE]
    assert dateien("verloren") == [SEITE] and dateien("bedienen") == [SEITE]


def test_der_stand_vor_der_kaskade(tmp_path):
    ort = tmp_path / "p"
    ort.mkdir()
    _legen(ort, "schluessel")
    assert appprobe._stand_vor(ort, PLAN, tmp_path / "alt")
    assert "schluessel = 'zettel'" in (tmp_path / "alt" / SPEICHER).read_text(encoding="utf-8")
    assert "schluessel = 'posten'" in (ort / SPEICHER).read_text(encoding="utf-8")
    assert not appprobe._stand_vor(ort, "plans/gibt-es-nicht.md", tmp_path / "x")
    leer = tmp_path / "leer"
    leer.mkdir()
    _legen(leer, "viele")
    _schreibe(leer, PLAN, "x\n")
    _git(leer, "rm", "-q", "--cached", START)
    _git(leer, "add", PLAN)
    _git(leer, "commit", "-qm", "plan ohne App")
    assert not appprobe._stand_vor(leer, PLAN, tmp_path / "y"), "in der ersten Kaskade gibt es nichts von früher"


def test_die_probe_haelt_nie_einen_lauf_auf(tmp_path, monkeypatch, capsys):
    _schreibe(tmp_path, "werkbank.toml", '[techstack]\nstack = "flutter"\n')
    assert absturzprobe.harry(tmp_path, PLAN) == 0 and capsys.readouterr().out == "", "noch keine App"
    gefragt = []
    monkeypatch.setattr(appprobe, "probe", lambda wurzel, plan=None: gefragt.append(plan) or 1 / 0)
    assert absturzprobe.harry(tmp_path, PLAN) == 0 and gefragt == [PLAN]
    assert "Absturzprobe: nicht gelaufen, ZeroDivisionError" in capsys.readouterr().out
    monkeypatch.setattr(appprobe, "probe", lambda wurzel, plan=None: ([], "App-Probe: 3 Ansichten, kein Fehler"))
    assert absturzprobe.nach_fix(tmp_path, None) == ([], True)
    assert capsys.readouterr().out == ("Nach dem Fix bedient das Kit die App: App-Probe: 3 Ansichten, kein Fehler "
                                       "(Kit-BL-657)\n")


# --- BL-656: die App, solange sie lädt -------------------------------------------------------------------------------

LANGSAM = """import 'package:material_ui/material_ui.dart';

import '../daten/speicher.dart';

/// Zeigt, wie viele Posten es gibt, oder dass es noch lädt.
class Zaehler extends StatefulWidget {
  final bool laedt;

  const Zaehler({super.key, this.laedt = false});

  @override
  State<Zaehler> createState() => _ZaehlerState();
}

class _ZaehlerState extends State<Zaehler> {
  int? _zahl;

  @override
  void initState() {
    super.initState();
    laden().then((zettel) => setState(() => _zahl = zettel.length));
  }

  @override
  Widget build(BuildContext context) => Text(widget.laedt ? 'von außen' : _zahl == null ? 'lädt' : '$_zahl Posten');
}

class Anzahl extends Zaehler {
  const Anzahl({super.key});
}

class Alt extends StatefulWidget {
  const Alt({super.key});

  @override
  State<Alt> createState() => _AltState();
}

class _AltState extends State<Alt> {
  String _text = 'lädt';

  @override
  void initState() {
    super.initState();
    alterStand().then((text) => setState(() => _text = text));
  }

  @override
  Widget build(BuildContext context) => Text(_text);
}
"""
KRACH = """import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// „Dazu“ im Dialog legt einen Reiter an und stürzt ab. Danach bricht auch dispose() ab, und das Feld des Dialogs, das
/// es noch nicht gab, als die Seite begann, bleibt im Prozess hängen.
class Reiter extends StatefulWidget {
  const Reiter({super.key});

  @override
  State<Reiter> createState() => _ReiterState();
}

class _ReiterState extends State<Reiter> with SingleTickerProviderStateMixin {
  late TabController _reiter = TabController(length: 1, vsync: this);

  @override
  void dispose() {
    _reiter.dispose();
    super.dispose();
  }

  Future<void> _dazu() async {
    await SharedPreferencesAsync().setString('reiter', 'zwei');
    _reiter.dispose();
    setState(() => _reiter = TabController(length: 2, vsync: this));
  }

  void _neu() => showDialog<void>(
    context: context,
    builder: (_) => AlertDialog(
      content: const TextField(autofocus: true),
      actions: [TextButton(onPressed: _dazu, child: const Text('Dazu'))],
    ),
  );

  @override
  Widget build(BuildContext context) => FilledButton(onPressed: _neu, child: const Text('Neuer Reiter'));
}

/// „Fragen“ öffnet einen Dialog, der nur ohne Tastatur auf den Bildschirm passt.
class Fragt extends StatelessWidget {
  const Fragt({super.key});

  void _fragen(BuildContext context) => showDialog<void>(
    context: context,
    builder: (_) => const Dialog(
      child: Column(mainAxisSize: MainAxisSize.min, children: [Text('Ganz sicher?'), SizedBox(height: 600)]),
    ),
  );

  @override
  Widget build(BuildContext context) => Column(
    children: [
      const TextField(decoration: InputDecoration(labelText: 'Wer?')),
      FilledButton(onPressed: () => _fragen(context), child: const Text('Fragen')),
    ],
  );
}

/// Die Überschrift heißt wie die offene Liste; „Weg“ gibt es zweimal, „Ende“ nur als Text.
class Listen extends StatefulWidget {
  const Listen({super.key});

  @override
  State<Listen> createState() => _ListenState();
}

class _ListenState extends State<Listen> {
  String _offen = 'Arbeit';
  String _lang = '';

  @override
  Widget build(BuildContext context) => Column(
    children: [
      Text(_offen),
      Text(_lang),
      for (final name in const ['Arbeit', 'Einkauf'])
        GestureDetector(
          onTap: () => setState(() => _offen = name),
          onLongPress: () => setState(() => _lang = 'lange $name'),
          child: Text(name),
        ),
      for (var i = 0; i < 2; i++) TextButton(onPressed: () {}, child: const Text('Weg')),
      for (var i = 0; i < 2; i++) const Text('Ende'),
    ],
  );
}
"""
ALTER_STAND = """
Future<String> alterStand() async => (await SharedPreferences.getInstance()).getString('stand') ?? 'nichts';
"""
TESTS = '''
import pytest
from flutterbruecke import BrueckenFehler, DartFehler, ablegen, app, merker, rufe, zeige

Z, K = "src/oberflaeche/zaehler.dart", "src/oberflaeche/krach.dart"
ALT = {"zettel": '[{"name": "Brot"}]'}


def test_solange_sie_laedt_ist_nichts_zu_bedienen():
    with app(gespeichert=ALT, laedt=True) as a:
        assert a.texte() == ["Einkauf"] and a.bedienbar() == []
        assert a.gespeichert() == ALT, "der Test sieht das Gerät auch dann"
        a.geladen()
        assert a.zeigt("Brot") and a.aktiv("Dazu")


def test_jeder_test_beginnt_wieder_offen():
    with app(gespeichert=ALT) as a:
        assert a.zeigt("Brot")


def test_nach_einem_neustart_laedt_sie_noch_einmal():
    with app() as a:
        a.tippe("Neuer Posten", "Milch")
        a.druecke("Dazu")
        a.neustart(laedt=True)
        assert not a.zeigt("Milch")
        a.geladen()
        assert a.zeigt("Milch")
        a.neustart()
        assert a.zeigt("Milch")


def test_wer_beim_laden_aufhoert_haelt_den_naechsten_nicht_auf():
    with app(gespeichert=ALT, laedt=True):
        pass
    assert rufe("src/daten/speicher.dart", "laden")[0]["name"] == "Brot"


def test_die_antwort_ist_der_stand_vom_augenblick_der_frage():
    with zeige(Z, "Anzahl", laedt=True) as a:
        assert a.texte() == ["lädt"]
        ablegen(ALT)
        a.geladen()
        assert a.texte() == ["0 Posten"]


def test_ein_widget_mit_einem_wert_der_so_heisst():
    with zeige(Z, "Zaehler", laedt=True) as a:
        assert a.texte() == ["von außen"]


def test_die_alte_schnittstelle():
    with zeige(Z, "Alt", laedt=True) as a:
        assert a.texte() == ["lädt"]
        a.geladen()
        assert a.texte() == ["nichts"]
    ablegen({"stand": "da"})
    with zeige(Z, "Alt") as a:
        assert a.texte() == ["da"]


def test_falsch_benutzt():
    with app() as a:
        with pytest.raises(ValueError, match=r"geladen\\(\\) gehört zu app\\(laedt=True\\)"):
            a.geladen()
    with zeige("src/oberflaeche/einkauf_liste.dart", "EinkaufListe", zettel=[], beiHaken=merker("haken"),
               beiLoeschen=merker("weg"), laedt=True) as a:
        with pytest.raises(ValueError, match="las seit dem Start nichts vom Gerät"):
            a.geladen()


def test_was_man_bedienen_kann():
    with app(gespeichert={"zettel": '[{"name": "Brot"}, {"name": "Milch"}, {"name": "Milch"}]'}) as a:
        teile = a.bedienbar()
        feld, = [t for t in teile if t["art"] == "feld"]
        assert (feld["label"], feld["inhalt"], feld["aktiv"]) == ("Neuer Posten", "", True)
        assert [(t["name"], t["nr"]) for t in teile if t["art"] == "haken"] == [
            ("Brot", None), ("Milch", 0), ("Milch", 1)]
        knoepfe = [(t["name"], t["nr"]) for t in teile if t["art"] == "knopf"]
        assert knoepfe == [("Dazu", None), ("Löschen", 0), ("Löschen", 1), ("Löschen", 2)]
        a.druecke("Löschen", nr=2)
        assert [t["name"] for t in a.bedienbar()] == ["Abbrechen", "Ja, löschen"], "dahinter geht nichts"


def test_ein_absturz_nennt_die_dateien_auf_dem_weg():
    with pytest.raises(DartFehler) as e:
        with app(gespeichert={"zettel": '[{"name": 3}]'}):
            pass
    assert e.value.dateien == ["src/logik/einkauf.dart", "src/daten/speicher.dart",
                               "src/oberflaeche/einkauf_seite.dart"], "die innerste zuerst"


def test_nach_einem_absturz_ist_das_geraet_noch_da():
    with pytest.raises(DartFehler, match="multiple tickers"):
        with zeige(K, "Reiter") as a:
            a.druecke("Neuer Reiter")
            a.druecke("Dazu")
    with zeige(K, "Reiter") as a:
        assert a.zeigt("Neuer Reiter") and a.gespeichert() == {"reiter": "zwei"}


def test_und_der_naechste_test_ist_wieder_gruen():
    with zeige(K, "Reiter") as a:
        assert a.gespeichert() == {}, "ein leeres Gerät"
    with app() as a:
        a.tippe("Neuer Posten", "Milch")
        a.druecke("Dazu")
        assert a.zeigt("Milch"), "nichts übrig von der App davor"


def test_heisst_eine_ueberschrift_wie_ein_knopf_ist_der_knopf_gemeint():
    with zeige(K, "Listen") as a:
        a.druecke("Einkauf")
        a.druecke("Einkauf")
        assert a.texte()[0] == "Einkauf" and a.texte().count("Einkauf") == 2
        a.halte("Einkauf")
        assert a.zeigt("lange Einkauf")
        assert [(b["name"], b["nr"]) for b in a.bedienbar()] == [
            ("Arbeit", None), ("Einkauf", None), ("Weg", 0), ("Weg", 1)]
        for name in ("Weg", "Ende"):
            with pytest.raises(BrueckenFehler, match=f"„{name}“ gibt es 2-mal"):
                a.druecke(name)


def test_ein_dialog_schliesst_die_tastatur():
    with zeige(K, "Fragt") as a:
        a.tippe("Wer?", "Emil")
        a.druecke("Fragen")
        assert a.zeigt("Ganz sicher?")
'''


@pytest.fixture(scope="module")
def bruecke(tmp_path_factory, ruhig):
    ort = tmp_path_factory.mktemp("bruecke")
    offen = {SPEICHER: _anders(GUT[SPEICHER], ("} on Object {", "} on StateError {")) + ALTER_STAND}
    _projekt(ort, (), **{**GUT, **offen, "src/oberflaeche/zaehler.dart": LANGSAM, "src/oberflaeche/krach.dart": KRACH,
                        "tests/test_laedt.py": TESTS})
    return _pytest(ort, "tests/test_laedt.py")


@MIT_FLUTTER
def test_ein_geraet_merkt_dass_es_einen_neuen_prozess_braucht(tmp_path):
    start = _anders(GUT[START], ("einkauf_seite", "krach"), ("home: EinkaufSeite()", "home: Scaffold(body: Reiter())"))
    _projekt(tmp_path, (), **{**GUT, START: start, "src/oberflaeche/krach.dart": KRACH})
    geraet = appprobe.Geraet(tmp_path, "reste")
    neu, dazu = Griff("druecke", ("Neuer Reiter",)), Griff("druecke", ("Dazu",))
    try:
        bilder = [geraet.spiele(Lauf(griffe)) for griffe in ((neu,), (neu, dazu), (neu,))]
    finally:
        geraet.schluss()
    assert [(b.geht, b.teuer) for b in bilder] == [(True, False), (False, True), (True, False)], bilder


FUND = """- **Angreifer**: Harry (lokal)
- **Reproschritte**: 1. App starten; noch bevor `_laden` sein `await lade()` abgeschlossen hat, den Knopf drücken.
- **Erwartung**: Der Knopf tut nichts.
- **Realität**: Null check operator used on a null value
- **Ort des Fixes**: `src/oberflaeche/einkauf_seite.dart`
"""
ZU_SPAET = """from flutterbruecke import zeige


def test_eintragen_vor_dem_laden():
    with zeige("src/oberflaeche/einkauf_seite.dart", "EinkaufSeite") as a:
        assert not a.aktiv("Dazu")
"""


def test_ein_test_der_erst_nach_dem_laden_hinsieht_kommt_nicht_durch(tmp_path, monkeypatch):
    """Genau dieser Test kostete Frank und Axel über eine Viertelstunde: rot vor und nach jedem richtigen Fix."""
    gelaufen = []
    monkeypatch.setattr(frank, "_laufen", lambda *args: gelaufen.append(args) or {"code": 1, "ausgabe": "", "rot": 1})
    monkeypatch.setattr(frank, "nicht_rot", lambda *_: None)
    pruefen = frank._pruefer(tmp_path, "tests/test_hm1_x.py", FUND)
    assert pruefen(ZU_SPAET) == [frank.SCHON_GELADEN] and not gelaufen, "ohne Lauf"
    assert pruefen(ZU_SPAET.replace('"EinkaufSeite")', '"EinkaufSeite", laedt=True)')) == [] and len(gelaufen) == 1
    ohne = frank._pruefer(tmp_path, "tests/test_hm1_x.py", FUND.replace("noch bevor `_laden` sein `await lade()` "
                                                                         "abgeschlossen hat, ", ""))
    assert ohne(ZU_SPAET) == [], "jeder andere Fund bleibt, wie er war"


@pytest.mark.parametrize("satz, ja", [
    ("Tippt man, solange die App noch lädt, stürzt sie ab.", True), ("Ein Tipp vor dem Laden geht verloren.", True),
    ("Während `_laden` läuft, ist `_liste` null.", True), ("Die Liste ist noch nicht ganz geladen.", True),
    ("Nach dem Laden fehlt der letzte Eintrag.", False), ("Der Eintrag steht noch in den geladenen Daten.", False),
    ("Bevor man speichert, fragt die App nicht nach.", False), ("Lädt die App unlesbare Daten, stürzt sie ab.", False)])
def test_wann_ein_fund_das_laden_meint(satz, ja):
    assert frank.schon_geladen(ZU_SPAET, f"- **Realität**: {satz}\n") == ja
    assert not frank.schon_geladen("import subprocess\n\n\ndef test_x():\n    app()\n", satz), "nur in Flutter"


@MIT_FLUTTER
@pytest.mark.parametrize("name", [k.name for k in ast.parse(TESTS).body if isinstance(k, ast.FunctionDef)])
def test_die_bruecke_haelt_die_app_im_laden_an(bruecke, name):
    assert f"PASSED tests/test_laedt.py::{name}\n" in bruecke, bruecke[-4000:]


# --- BL-658: vor der ersten Kaskade gab es nichts ---------------------------------------------------------------------

@pytest.mark.parametrize("stack, datei", [("flutter", "src/main.dart"), ("python", "src/eins.py"),
                                          ("php", "src/index.php")])
def test_in_der_ersten_kaskade_gibt_es_keine_daten_von_frueher(git_repo, stack, datei):
    _schreibe(git_repo, "werkbank.toml", f'[techstack]\nstack = "{stack}"\n')
    _schreibe(git_repo, "src/__init__.py", "")
    _schreibe(git_repo, "plans/beutebuch.md", "# Beutebuch\n")
    _schreibe(git_repo, "plans/team-kaskade-1-x.md", "# Kaskade 1\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "plan 1")
    assert sweep.erste_kaskade(git_repo, "plans/team-kaskade-1-x.md") == sweep.ERSTE_KASKADE
    _schreibe(git_repo, datei, "x\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "stufe 1")
    assert sweep.erste_kaskade(git_repo, "plans/team-kaskade-1-x.md") == sweep.ERSTE_KASKADE, "auch wenn sie gebaut ist"
    _schreibe(git_repo, PLAN, "# Kaskade 2\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "plan 2")
    assert sweep.erste_kaskade(git_repo, PLAN) == "", "jetzt gibt es Daten von früher"
    assert sweep.erste_kaskade(git_repo, "plans/fehlt.md") == ""


@pytest.mark.parametrize("rolle", ["harry", "marv"])
def test_die_rollen_und_die_gegenprobe_wissen_es(git_repo, monkeypatch, rolle):
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(git_repo.parent / "notizen"))
    _schreibe(git_repo, "plans/beutebuch.md", "# Beutebuch\n")
    _schreibe(git_repo, "plans/k.md", "# K\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "plan")
    a = "def zahl():\n    return 1\n"
    _schreibe(git_repo, "src/a.py", a)
    _schreibe(git_repo, "src/b.py", "import a\n\n\ndef zeige():\n    print(a.zahl())\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "stufe")
    texte = []

    def suche(url, modell, text):
        texte.append(text)
        raise lmsteuerung.LmStudioFehler("bis hierher")
    monkeypatch.setattr(sweep, "suche", suche)
    monkeypatch.setattr(sweep.openrouter, "sitzung", lambda url: contextlib.nullcontext(
        type("S", (), {"modell": lambda self, m: 0.0})()))
    with pytest.raises(lmsteuerung.LmStudioFehler):
        sweep.pruefe_punkt(git_repo, rolle, "plans/k.md", 1, "`src/a.py`: zahl", (["so gewollt"], []), "HEAD~1",
                           "HEAD", ["src/a.py"])
    bewusst = texte[0].split("=== BEWUSST ===\n")[1].split("\n\n")[0]
    assert bewusst == f"- so gewollt\n- {sweep.ERSTE_KASKADE}"
    text = sweep.anfrage_gegenprobe(git_repo, "plans/k.md", "### HM-1 — X", {"src/a.py": a})
    assert f"=== WAS ES VORHER GAB ===\n{sweep.ERSTE_KASKADE}\n\n=== DER FUND ===" in text, text[:3000]
    _schreibe(git_repo, PLAN, "# Kaskade 2\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "plan 2")
    text = sweep.anfrage_gegenprobe(git_repo, PLAN, "### HM-1 — X", {"src/a.py": a})
    assert "=== DER FUND ===" in text and "WAS ES VORHER GAB" not in text


def test_die_kopie_der_bruecke_stoert_die_der_tests_nicht(tmp_path):
    """Die Probe ersetzt an ihrer Fassung der Brücke zwei Funktionen; die der Tests bleibt, wie sie ist."""
    if shutil.which("git") is None:
        pytest.skip("git fehlt")
    eins, zwei = appprobe.Geraet(tmp_path, "test_1"), appprobe.Geraet(tmp_path, "test_2")
    assert eins.b is not zwei.b and eins.b._test is not zwei.b._test and eins.b._werte is not zwei.b._werte
    assert "flutterbruecke" not in sys.modules or sys.modules["flutterbruecke"] not in (eins.b, zwei.b)
    voll = {"fehler": [{"art": "Ueberlauf", "text": "um 3 Pixel", "ort": "", "dateien": []}], "wert": 7}
    assert eins.b._werte(voll) == 7 and len(eins.ueberlauf) == 1, "ein Überlauf beendet den Durchgang nicht"
    fremd = {"fehler": [{"art": "MissingPluginException", "text": "No implementation found", "ort": ""}], "wert": 8}
    assert eins.b._werte(fremd) == 8, "was nur im Test fehlt, zählt nicht"
    with pytest.raises(eins.b.DartFehler, match="StateError"):
        eins.b._werte({"fehler": [{"art": "StateError", "text": "x", "ort": "", "dateien": []}]})
