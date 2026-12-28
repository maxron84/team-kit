"""Welle S93 (Kit-BL-676 und 677): Die App-Probe merkt, wenn die Seite nicht zeigt, was sich geändert hat.

DER ANLASS (2026-12-28, der erste Satz des Owners als Probe des Kits, geplant nur mit dem lokalen Modell)
    Im Plan war „Eintragen“ gesperrt, solange im Feld nichts steht. Nur zeichnete niemand die Seite neu, wenn der
    Mensch tippte: Der Knopf blieb für immer gesperrt und die App unbenutzbar. Es stürzte nichts ab, und die App-Probe
    sagte „kein Fehler“. Sie drückte den Knopf nicht einmal, denn die Brücke nannte gesperrte Knöpfe gar nicht.

    Der Testschreiber wollte das Eingabefeld allein zeigen. Es bekommt seinen TextEditingController von der Seite, und
    den konnte kein Test übergeben („controller: null passt nicht auf TextEditingController“). Nach zwanzig Minuten
    war die Stufe noch immer ohne Test.

WAS DER OWNER SAGTE
    „Training des Teamkits nimmst du selbständig vor, soweit ich weiß kommen Dart und Flutter dran.“

GEPRÜFT
    Die Brücke nennt einen gesperrten Knopf, jeden einmal, auch ein Symbol und einen Knopf im Feld. a.veraltet()
        zeichnet alles neu und nennt, was dann anders ist; eine Uhr, etwas Zufälliges, eine Meldung am unteren Rand
        und was beim Zeichnen lädt, zählen nicht.
    Die Probe füllt die Felder aus und drückt dann auch, was gesperrt war. Jeden eingebauten Fehler findet sie einmal,
        in der richtigen Datei; der Test dazu ist am Fehler rot und an der richtigen App grün. Eine App, die einen
        Knopf richtig sperrt, besteht sie, und eine, die in ihrem eigenen build etwas anlegt, auch.
    Ein Widget, das seinen Controller, FocusNode oder ScrollController von außen bekommt, lässt sich zeigen: Ein Text
        wird der Controller, in dem er steht.
Ohne Flutter und ohne seine Pakete laufen nur die Teile, die keine App starten.
"""
import ast
import importlib.util
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import appprobe
import pytest
from appprobe import Bild, Griff, Lauf, Panne
from test_bl396_s92_der_weg_in_flutter import MIT_FLUTTER, _projekt
from test_bl582_s84a_php_und_mariadb import _schreibe
from test_bl656_bl657_s93_das_kit_bedient_die_app import (E, GUT, IM_KIT, L, NUR_IM_KIT, SEITE, SPEICHER, START,
                                                          WERKBANK, _anders, _feld, _git, _pytest, _teil, ruhig)

__all__ = ["ruhig"]  # die Umgebung der Probe, wie in ihrem eigenen Test

# --- Die App und ihre Fehler -----------------------------------------------------------------------------------------

KNOPF = "FilledButton(onPressed: _dazu, child: const Text('Dazu')),"
GESPERRT = "FilledButton(onPressed: _feld.text.trim().isEmpty ? null : _dazu, child: const Text('Dazu')),"
RICHTIG = f"ListenableBuilder(listenable: _feld, builder: (_, _) => {GESPERRT.rstrip(',')}),"
FERTIG = "                  onSubmitted: (_) => _dazu(),\n"
HAKEN = "beiHaken: (i) => _setzen(["
STILL = """beiHaken: (i) => speichern(_zettel = ["""
APPS = {
    "richtig": {SEITE: [(KNOPF, RICHTIG), (FERTIG, "")]},
    "gesperrt": {SEITE: [(KNOPF, GESPERRT), (HAKEN, STILL)]},
    "feld": {SEITE: [("controller: _feld,", "controller: TextEditingController(), onChanged: (t) => _feld.text = t,")]},
    "zweimal": {SEITE: [("  List<Posten>? _zettel;\n", "  List<Posten>? _zettel;\n  late final String _titel;\n"),
                        ("    final zettel = _zettel;\n", "    final zettel = _zettel;\n    if (zettel != null) _titel "
                                                         "= 'Neuer Posten';\n"),
                        ("labelText: 'Neuer Posten'", "labelText: _titel")]},
    "dreht": {START: [("einkauf_seite", "alt"), ("home: EinkaufSeite()", "home: Scaffold(body: Einmal())")]},
    "rahmen": {START: [("einkauf_seite", "alt"), ("const MaterialApp(title: 'Einkauf', home: EinkaufSeite())",
                                                  "const Rahmen()")]},
}


@pytest.fixture(scope="module")
def laeufe(tmp_path_factory, ruhig):
    """Je App (Ordner, Pannen, Satz), drei zugleich; ohne die Schritte, die ihr eigener Test prüft. In einem Projekt
    nur die zwei ohne Fehler (Kit-BL-685)."""
    for schritt in ("eingaben", "unlesbar", "klein"):
        ruhig.setattr(appprobe.Probe, schritt, lambda *_: None)
    orte = {name: tmp_path_factory.mktemp(name) for name in APPS if IM_KIT or name in ("richtig", "rahmen")}

    def einer(name):
        ort = orte[name]
        dazu = {"src/oberflaeche/alt.dart": DART} if START in APPS[name] else {}
        _projekt(ort, (), **{**GUT, **dazu, **{d: _anders(GUT[d], *paare) for d, paare in APPS[name].items()}})
        if not (ort / ".git").exists():
            _git(ort, "init", "-q")
        _git(ort, "add", "-A")
        _git(ort, "commit", "-qm", "stand", "--allow-empty")
        return name, (ort, *appprobe.probe(ort))
    with ThreadPoolExecutor(3) as gruppe:
        return dict(gruppe.map(einer, orte))


@MIT_FLUTTER
def test_ein_richtig_gesperrter_knopf_ist_kein_fund_und_haelt_die_probe_nicht_auf(laeufe):
    """Eintragen geht hier nur über den Knopf, und der ist am Anfang gesperrt."""
    _, pannen, satz = laeufe["richtig"]
    assert pannen == [], [appprobe.fund(p) for p in pannen]
    m = re.fullmatch(r"App-Probe: (\d+) Ansichten, (\d+) Durchgänge in \d+ s, kein Fehler", satz)
    assert m and int(m[1]) >= 8 and int(m[2]) >= 60, satz


@MIT_FLUTTER
def test_was_die_app_in_ihrem_eigenen_build_anlegt_bleibt(laeufe):
    """Den Rahmen um alle Seiten zeichnet auch ein gedrehtes Handy nicht neu."""
    _, pannen, satz = laeufe["rahmen"]
    assert pannen == [] and satz.startswith("App-Probe: 2 Ansichten, "), (satz, [appprobe.fund(p) for p in pannen])


@MIT_FLUTTER
@NUR_IM_KIT
def test_jeden_eingebauten_fehler_findet_sie_einmal(laeufe):
    alt = "einkauf_seite.dart: Die Seite zeigt einen alten Stand, "
    gefunden = {name: [(p.art, appprobe.titel(p), p.dateien[0]) for p in laeufe[name][1]] for name in APPS}
    assert sorted(gefunden["gesperrt"]) == [
        ("veraltet", f"{alt}Haken bei „Milch kaufen“: nicht gesetzt, neu gezeichnet schon", SEITE),
        ("veraltet", f"{alt}Knopf „Dazu“: gesperrt, neu gezeichnet nicht", SEITE)], gefunden["gesperrt"]
    (art, titel, datei), = gefunden["feld"]
    assert (art, datei) == ("veraltet", SEITE), gefunden["feld"]
    assert re.fullmatch(f"{alt}Feld „Neuer Posten“: darin steht „.+“, neu gezeichnet nichts", titel), titel
    assert gefunden["zweimal"] == [("bedienen", "einkauf_seite.dart: Die App stürzt ab: „Dazu“ drücken", SEITE)], (
        "beim Neuzeichnen stürzt sie an derselben Stelle ab, das ist ein Fund und nicht zwei")
    (art, titel, datei), = gefunden["dreht"]
    assert (art, datei) == ("veraltet", "src/oberflaeche/alt.dart"), gefunden["dreht"]
    assert titel.startswith("alt.dart: Zeichnet die App alles neu, etwa beim Drehen des Handys, stürzt sie ab: LateE")


@MIT_FLUTTER
@NUR_IM_KIT
def test_der_test_dazu_ist_vorher_rot_und_nachher_gruen(laeufe):
    gut, je = laeufe["richtig"][0], {}
    for name in ("gesperrt", "feld", "zweimal", "dreht"):
        ort, pannen, _ = laeufe[name]
        for i, p in enumerate(pannen, 1):
            datei, text = f"tests/test_hm{i}_{name}.py", appprobe.reproducer(p, f"HM-{i}")
            _schreibe(ort, datei, text)
            _schreibe(gut, datei, text)
            je.setdefault(name, []).append(datei)
    with ThreadPoolExecutor(3) as gruppe:
        rot = dict(zip(je, gruppe.map(lambda name: _pytest(laeufe[name][0], *je[name]), je)))
    for name, tests in je.items():
        for test in tests:
            assert re.search(rf"^FAILED {test}::", rot[name], re.M), (name, test, rot[name][-3000:])
    assert "Knopf „Dazu“: gesperrt, neu gezeichnet nicht" in rot["gesperrt"], "der Test sagt Frank, was nicht stimmt"
    gruen = _pytest(gut, *sum(je.values(), []))
    assert not re.search(r"^(FAILED|ERROR)", gruen, re.M) and gruen.count("\nPASSED") >= 5, gruen[-3000:]


# --- Was die Probe tut, ohne App -------------------------------------------------------------------------------------

def test_ein_gesperrter_knopf_kommt_dran_wenn_die_felder_ausgefuellt_sind():
    zu, tippe = Griff("druecke", ("Dazu",)), Griff("tippe", ("Neu", "Milch kaufen"))
    folgen = appprobe.folgen(Bild([_feld("Neu"), _teil("knopf", "Dazu", aktiv=False)]), False)
    assert (tippe, zu) in folgen and (zu,) not in folgen, folgen
    assert appprobe.folgen(Bild([_teil("knopf", "Dazu", aktiv=False), _teil("knopf", None, aktiv=False)]), False) == []
    assert appprobe.folgen(Bild([_feld("Neu"), _teil("haken", "Fertig", aktiv=False)]), False) == [
        (tippe, Griff("bestaetige"))], "ein gesperrter Haken bleibt es"
    zwei = appprobe.folgen(Bild([_feld("Neu"), _teil("knopf", "Weg", 1, aktiv=False)]), False)
    assert (tippe, Griff("druecke", ("Weg",), 1)) in zwei, "von mehreren gleichen der richtige"


class _Fehler(Exception):
    def __init__(self, klasse, meldung, ort="", dateien=()):
        self.klasse, self.meldung, self.ort, self.dateien = klasse, meldung, ort, list(dateien)


def _geraet(antwort):
    """Ein Gerät ohne Brücke; antwort: was App._veraltet liefert oder wirft."""
    geraet = object.__new__(appprobe.Geraet)
    geraet.b, geraet.ueberlauf, geraet.gefragt = SimpleNamespace(DartFehler=_Fehler), [{"art": "Ueberlauf"}], []

    def veraltet(genau):
        geraet.gefragt.append(genau)
        geraet.ueberlauf.append({"art": "Ueberlauf", "text": "erst beim Neuzeichnen"})
        if isinstance(antwort, Exception):
            raise antwort
        return antwort
    return geraet, SimpleNamespace(_veraltet=veraltet)


@pytest.mark.parametrize("was, griff, ort", [
    ("Knopf „Dazu“", Griff("tippe", ("Neu", "Milch kaufen")), "Knopf „Dazu“"),
    ("Feld „Neu“", Griff("tippe", ("Neu", "Milch kaufen")), "Feld „Neu“"),
    ("Knopf „Milch kaufen“", Griff("druecke", ("Sperren",)), "nach druecke Sperren"),
    ("Haken bei „Milch kaufen“", Griff("schalte", ("Milch kaufen",)), "nach schalte"),
    (f"Haken bei „{appprobe.LANG}“", Griff("schalte", (appprobe.LANG,)), "nach schalte"),
    ("Knopf „10“", Griff("druecke", ("Zehn",)), "Knopf „10“"),
    ("„Brot holen“", Griff("druecke", ("Dazu",)), "nach druecke Dazu"),
    ("„3 offen“", Griff("wische", ("links", "Brot holen")), "nach wische links"),
    ("Die Reihenfolge", None, "nach")])
def test_dieselbe_ursache_hat_denselben_ort(was, griff, ort):
    geraet, app = _geraet([(was, "so, neu gezeichnet anders"), ("„x“", "noch etwas")])
    fehler = geraet._veraltet(app, Lauf((griff,) if griff else (), genau=True))
    assert (fehler.klasse, fehler.ort) == ("veraltet", ort) and geraet.gefragt == [True]
    assert fehler.meldung == f"Die Seite zeigt einen alten Stand, {was}: so, neu gezeichnet anders"
    assert len(geraet.ueberlauf) == 1, "was erst beim Neuzeichnen überläuft, gehört nicht zu diesem Durchgang"


def test_stimmt_alles_oder_stuerzt_sie_beim_neuzeichnen_ab():
    geraet, app = _geraet([])
    assert geraet._veraltet(app, Lauf()) is None and geraet.gefragt == [False] and len(geraet.ueberlauf) == 1
    geraet, app = _geraet(_Fehler("TypeError", "null", f"{SEITE}:7", [SEITE]))
    fehler = geraet._veraltet(app, Lauf())
    assert (fehler.klasse, fehler.ort, fehler.dateien) == ("veraltet", f"{SEITE}:7", [SEITE])
    assert fehler.meldung == ("Zeichnet die App alles neu, etwa beim Drehen des Handys, stürzt sie ab: "
                              "TypeError: null")
    assert len(geraet.ueberlauf) == 1


def test_ein_absturz_geht_vor_sonst_zaehlt_beides():
    ueber, alt, krach = (_Fehler(k, k, f"{k}-Ort") for k in ("Ueberlauf", "veraltet", "TypeError"))
    bilder = {("a",): Bild(ueberlauf=ueber, veraltet=alt), ("b",): Bild(fehler=krach, ueberlauf=ueber, veraltet=alt),
              ("c",): Bild()}

    class Attrappe:
        gruppe = ThreadPoolExecutor(1)

        def spiele(self, lauf):
            return bilder[lauf.griffe[0].angaben]
    p = appprobe.Probe(Attrappe())
    p.alle("bedienen", [Lauf((Griff("druecke", name),)) for name in bilder])
    assert sorted((x.art, x.klasse, len(x.laeufe)) for x in p.pannen.values()) == [
        ("bedienen", "TypeError", 1), ("ueberlauf", "Ueberlauf", 1), ("veraltet", "veraltet", 1)]


def test_vor_dem_melden_sieht_sie_genau_hin():
    """Eine Uhr zeigt nach dem Neuzeichnen auch etwas anderes; das kostet eine Sekunde und kommt darum erst hier."""
    gespielt, lauf = [], Lauf((Griff("druecke", ("Dazu",)),))
    antworten = [Bild(veraltet=_Fehler("veraltet", "x")), Bild()]

    def spiele(x):
        gespielt.append(x)
        return antworten[len(gespielt) - 1]
    p = SimpleNamespace(g=SimpleNamespace(spiele=spiele))
    panne = Panne("veraltet", "veraltet", "x", "Knopf „Dazu“", [], [lauf])
    assert appprobe._bestaetigt(p, panne) and [x.genau for x in gespielt] == [True]
    assert panne.laeufe == [lauf] and not panne.laeufe[0].genau
    assert not appprobe._bestaetigt(p, panne), "eine Uhr"


def test_wo_der_fix_hingehoert(tmp_path):
    for datei in (START, E, SPEICHER, L, SEITE):
        _schreibe(tmp_path, datei, GUT[datei])

    def dateien(ort, *griffe):
        return appprobe._dateien(tmp_path, Panne("veraltet", "veraltet", "", ort, [], [Lauf(griffe)]))
    assert dateien("Knopf „Dazu“") == [SEITE] and dateien("Knopf „Löschen“") == [L]
    assert dateien("nach druecke Löschen", Griff("druecke", ("Löschen",), 2)) == [L]
    assert dateien("Knopf „Löschen“", Griff("tippe", ("Neuer Posten", "x"))) == [L, SEITE], "erst wo der Knopf steht"
    assert dateien("Knopf „Dazu“", Griff("druecke", ("Dazu",))) == [SEITE], "jede Datei nur einmal"
    assert dateien("nach schalte", Griff("schalte", ("Milch kaufen",))) == [SEITE], "sonst die Seite, die lädt"


# --- Die Sätze der Brücke, ohne App ----------------------------------------------------------------------------------

def _bruecke():
    spec = importlib.util.spec_from_file_location("bruecke_bl676", WERKBANK / "flutter/flutterbruecke.py")
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    return b


def _menge(*dinge):
    return Counter(("text", d) if isinstance(d, str) else tuple(d.items()) for d in dinge)


DAZU, NEU = _teil("knopf", "Dazu"), _feld("Neu", "Milch", hinweis="etwa Brot", fehler=None)


@pytest.mark.parametrize("vorher, neu, saetze", [
    ([{**DAZU, "aktiv": False}], [DAZU], [("Knopf „Dazu“", "gesperrt, neu gezeichnet nicht")]),
    ([DAZU], [{**DAZU, "aktiv": False}], [("Knopf „Dazu“", "nicht gesperrt, neu gezeichnet schon")]),
    ([NEU, "Milch"], [{**NEU, "inhalt": ""}, "etwa Brot"], [
        ("Feld „Neu“", "darin steht „Milch“, neu gezeichnet nichts")]),
    ([NEU, "x"], [{**NEU, "fehler": "Fehlt."}, "Fehlt.", "x"], [
        ("Feld „Neu“", "darunter steht nichts, neu gezeichnet „Fehlt.“")]),
    ([{**_feld(None, "a"), "fehler": None}, "a"], [{**_feld(None, "b"), "fehler": None}, "b"], [
        ("Feld", "darin steht „a“, neu gezeichnet „b“")]),
    ([_teil("knopf", "Dazu", 1, aktiv=False)], [DAZU], [("Knopf „Dazu“", "gesperrt, neu gezeichnet nicht")]),
    ([_teil("knopf", "Weg", i, aktiv=i > 0) for i in range(2)], [_teil("knopf", "Weg", i) for i in range(2)], [
        ("Knopf „Weg“", "gesperrt, neu gezeichnet nicht")]),
    ([_teil("knopf", "Weg", i, aktiv=i > 0) for i in range(2)], [_teil("knopf", "Weg", i, aktiv=i < 1)
                                                                 for i in range(2)], [
        ("Knopf „Weg“", "gesperrt, neu gezeichnet nicht"), ("Knopf „Weg“", "nicht gesperrt, neu gezeichnet schon")]),
    ([_teil("haken", "Brot", gesetzt=False)], [_teil("haken", "Brot", gesetzt=True)], [
        ("Haken bei „Brot“", "nicht gesetzt, neu gezeichnet schon")]),
    ([_teil("haken", "Brot", gesetzt=True)], [_teil("haken", "Brot", gesetzt=False)], [
        ("Haken bei „Brot“", "gesetzt, neu gezeichnet nicht")]),
    (["0 offen"], ["1 offen"], [("„0 offen“", "neu gezeichnet „1 offen“")]),
    ([], ["Brot"], [("„Brot“", "nicht zu sehen, neu gezeichnet schon")]),
    (["Brot"], [], [("„Brot“", "noch zu sehen, neu gezeichnet nicht mehr")]),
    ([_teil("knopf", "Weg", 0)], [_teil("knopf", "Weg", 0), _teil("knopf", "Weg", 1), "Brot"], [
        ("„Brot“", "nicht zu sehen, neu gezeichnet schon")]),
    ([], [_teil("knopf", "Weg")], [("„Weg“", "nicht zu bedienen, neu gezeichnet schon")]),
    ([_teil("knopf", "Weg")], [], [("„Weg“", "noch zu bedienen, neu gezeichnet nicht mehr")]),
    (["0", {**DAZU, "aktiv": False}, NEU, "Milch"], ["1", DAZU, {**NEU, "inhalt": ""}], [
        ("Feld „Neu“", "darin steht „Milch“, neu gezeichnet nichts"),
        ("Knopf „Dazu“", "gesperrt, neu gezeichnet nicht"), ("„0“", "neu gezeichnet „1“")]),
])
def test_was_anders_ist_als_satz(vorher, neu, saetze):
    a, b = _menge(*vorher), _menge(*neu)
    assert _bruecke()._was_anders_ist(b - a, a - b) == saetze


# --- a.veraltet() an echten Bausteinen -------------------------------------------------------------------------------

DART = """import 'dart:math';

import 'package:material_ui/material_ui.dart';

import '../daten/speicher.dart';

/// Jeder Knopf ändert nur die Variable, niemand zeichnet neu.
class Vergisst extends StatefulWidget {
  const Vergisst({super.key});

  @override
  State<Vergisst> createState() => _VergisstState();
}

class _VergisstState extends State<Vergisst> {
  final _feld = TextEditingController();
  var _zahl = 0;
  var _an = false;
  var _liste = ['Arbeit', 'Einkauf'];
  var _platz = 0.0;

  @override
  void dispose() {
    _feld.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Column(
    children: [
      TextField(controller: _feld, decoration: const InputDecoration(labelText: 'Neu')),
      FilledButton(onPressed: _feld.text.isEmpty ? null : () {}, child: const Text('Dazu')),
      Text('$_zahl Mal'),
      TextButton(onPressed: () => _zahl++, child: const Text('Zählen')),
      ListTile(leading: Checkbox(value: _an, onChanged: (_) => _an = !_an), title: const Text('Fertig')),
      TextButton(onPressed: () => _liste = [..._liste.reversed], child: const Text('Umdrehen')),
      TextButton(onPressed: () => _liste = ['Arbeit'], child: const Text('Kürzen')),
      for (final name in _liste) Text(name),
      Padding(
        padding: EdgeInsets.only(left: _platz),
        child: TextButton(onPressed: () => _platz = 40, child: const Text('Rücken')),
      ),
      TextButton(
        onPressed: () {
          _zahl++;
          ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Gezählt')));
        },
        child: const Text('Melden'),
      ),
    ],
  );
}

/// Der Text im Feld gehört niemandem: Beim nächsten Zeichnen ist er weg.
class ImBuild extends StatelessWidget {
  const ImBuild({super.key});

  @override
  Widget build(BuildContext context) => TextField(
    controller: TextEditingController(text: 'Alt'),
    decoration: const InputDecoration(labelText: 'Titel'),
  );
}

/// Zeichnet nur ein einziges Mal.
class Einmal extends StatefulWidget {
  const Einmal({super.key});

  @override
  State<Einmal> createState() => _EinmalState();
}

class _EinmalState extends State<Einmal> {
  late final String _text;

  @override
  Widget build(BuildContext context) => Text(_text = 'einmal');
}

/// Was die App selbst in ihrem build anlegt, bleibt: Sie zeichnet nur einmal.
class Rahmen extends StatelessWidget {
  const Rahmen({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(home: Merkt(<String>[]));
}

class Merkt extends StatefulWidget {
  final List<String> gemerkt;

  const Merkt(this.gemerkt, {super.key});

  @override
  State<Merkt> createState() => _MerktState();
}

class _MerktState extends State<Merkt> {
  @override
  Widget build(BuildContext context) => Scaffold(
    body: Column(
      children: [
        if (widget.gemerkt.isEmpty)
          FilledButton(onPressed: () => setState(() => widget.gemerkt.add('da')), child: const Text('Merken')),
        for (final text in widget.gemerkt) Text(text),
      ],
    ),
  );
}

/// Alles richtig, auch wenn es bei jedem Zeichnen etwas anderes zeigt.
class Stimmt extends StatelessWidget {
  final String was;
  final int ms;

  const Stimmt({super.key, required this.was, this.ms = 4000});

  @override
  Widget build(BuildContext context) => switch (was) {
    'Uhr' => Text('${DateTime.now().microsecondsSinceEpoch}'),
    'Zufall' => Text('Würfel ${Random().nextInt(1 << 30)}'),
    'Laden' => FutureBuilder(
      future: laden(),
      builder: (_, stand) => Text(stand.connectionState == ConnectionState.done ? 'geladen' : 'lädt'),
    ),
    _ => FilledButton(
      onPressed: () => ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: const Text('Gespeichert'), duration: Duration(milliseconds: ms)),
      ),
      child: const Text('Speichern'),
    ),
  };
}

/// Ein Feld, das der Seite gehört: Sie gibt den Controller mit.
class VonAussen extends StatelessWidget {
  final TextEditingController controller;
  final ScrollController rollen;
  final FocusNode fokus;
  final VoidCallback beiEintragen;

  const VonAussen({
    super.key,
    required this.controller,
    required this.rollen,
    required this.beiEintragen,
    required this.fokus,
  });

  @override
  Widget build(BuildContext context) => SingleChildScrollView(
    controller: rollen,
    child: Column(
      children: [
        TextField(controller: controller, focusNode: fokus, decoration: const InputDecoration(labelText: 'Was?')),
        ListenableBuilder(
          listenable: controller,
          builder: (_, _) => FilledButton(
            onPressed: controller.text.isEmpty ? null : beiEintragen,
            child: const Text('Eintragen'),
          ),
        ),
      ],
    ),
  );
}

/// Gesperrte Knöpfe jeder Art, einer davon im Feld.
class Gesperrt extends StatelessWidget {
  const Gesperrt({super.key});

  @override
  Widget build(BuildContext context) => Column(
    children: [
      const TextField(
        decoration: InputDecoration(
          labelText: 'Suche',
          suffixIcon: IconButton(onPressed: null, tooltip: 'Leeren', icon: Icon(Icons.clear)),
        ),
      ),
      const FilledButton(onPressed: null, child: Text('Dazu')),
      FilledButton.icon(onPressed: null, icon: const Icon(Icons.add), label: const Text('Neu')),
      const TextButton(onPressed: null, child: Text('Weg')),
      TextButton(onPressed: () {}, child: const Text('Weg')),
      const IconButton(onPressed: null, tooltip: 'Löschen', icon: Icon(Icons.delete)),
      const FloatingActionButton(onPressed: null, tooltip: 'Plus', child: Icon(Icons.add)),
      const IconButton(onPressed: null, icon: Icon(Icons.star)),
    ],
  );
}
"""
TESTS = '''
import pytest
from flutterbruecke import BrueckenFehler, DartFehler, app, merker, zeige

D = "src/oberflaeche/alt.dart"


@pytest.mark.parametrize("tu, was, saetze", [
    ("tippe", ("Neu", "Milch"), ["Knopf „Dazu“: gesperrt, neu gezeichnet nicht"]),
    ("druecke", ("Zählen",), ["„0 Mal“: neu gezeichnet „1 Mal“"]),
    ("schalte", ("Fertig",), ["Haken bei „Fertig“: nicht gesetzt, neu gezeichnet schon"]),
    ("druecke", ("Umdrehen",), ["Die Reihenfolge: neu gezeichnet eine andere"]),
    ("druecke", ("Kürzen",), ["„Einkauf“: noch zu sehen, neu gezeichnet nicht mehr"]),
    ("druecke", ("Rücken",), []),
    ("druecke", ("Melden",), ["„0 Mal“: neu gezeichnet „1 Mal“"])])
def test_was_niemand_neu_zeichnet(tu, was, saetze):
    with zeige(D, "Vergisst") as a:
        assert a.veraltet() == []
        getattr(a, tu)(*was)
        assert a.veraltet() == saetze
        assert a.veraltet() == [], "jetzt ist es gezeichnet"


def test_ein_text_der_beim_zeichnen_verschwindet():
    with zeige(D, "ImBuild") as a:
        assert a.veraltet() == []
        a.tippe("Titel", "Neu")
        assert a.veraltet() == ["Feld „Titel“: darin steht „Neu“, neu gezeichnet „Alt“"]


def test_stuerzt_sie_beim_zeichnen_ab_ist_der_test_rot():
    with pytest.raises(DartFehler, match="LateInitializationError"):
        with zeige(D, "Einmal") as a:
            assert a.texte() == ["einmal"]
            a.veraltet()


@pytest.mark.parametrize("was", ["Uhr", "Zufall", "Laden"])
def test_was_jedes_mal_anders_ist_zaehlt_nicht(was):
    with zeige(D, "Stimmt", was=was) as a:
        assert a.veraltet() == [] and (was != "Laden" or a._veraltet(genau=False) == [])


def test_eine_meldung_am_unteren_rand_bleibt_stehen():
    with zeige(D, "Stimmt", was="Meldung") as a:
        a.druecke("Speichern")
        assert a.zeigt("Gespeichert") and a.veraltet() == [] and a.zeigt("Gespeichert")


def test_verschwindet_die_meldung_gerade_von_selbst_zaehlt_das_nicht():
    for ms in range(50, 1500, 50):
        with zeige(D, "Stimmt", was="Meldung", ms=ms) as a:
            a.druecke("Speichern")
            assert a.veraltet() == [], ms


def test_ein_gesperrter_knopf_steht_da_jeder_einmal():
    with zeige(D, "Gesperrt") as a:
        knoepfe = [(t["name"], t["nr"], t["aktiv"]) for t in a.bedienbar() if t["art"] == "knopf"]
        assert knoepfe == [("Leeren", None, False), ("Dazu", None, False), ("Neu", None, False), ("Weg", 0, False),
                           ("Weg", None, True), ("Löschen", None, False), ("Plus", None, False), (None, None, False)]
        a.druecke("Dazu")
        assert not a.aktiv("Dazu")


@pytest.mark.parametrize("text", [None, "", "Milch"])
def test_ein_controller_von_aussen_ist_ein_text(text):
    with zeige(D, "VonAussen", controller=text, rollen=None, fokus=None, beiEintragen=merker("rein")) as a:
        assert a.feld("Was?") == (text or "") and a.aktiv("Eintragen") == bool(text)
        a.tippe("Was?", "Brot")
        assert a.veraltet() == []
        a.druecke("Eintragen")
        assert a.aufrufe["rein"] == [[]] and a.feld("Was?") == "Brot"


def test_etwas_anderes_als_ein_text_wird_kein_controller():
    with pytest.raises(BrueckenFehler, match="controller: 3 passt nicht auf TextEditingController$"):
        with zeige(D, "VonAussen", controller=3, rollen=None, fokus="", beiEintragen=merker("rein")):
            pass


def test_die_app_selbst_zeigt_immer_den_neuesten_stand():
    with app(gespeichert={"zettel": '[{"name": "Brot"}]'}) as a:
        a.tippe("Neuer Posten", "Milch")
        a.druecke("Dazu")
        a.schalte("Milch")
        assert a.veraltet() == [] and a.haken("Milch") and a.zeigt("1 offen")
'''


@pytest.fixture(scope="module")
def bruecke(tmp_path_factory, ruhig):
    ort = tmp_path_factory.mktemp("bruecke")
    _projekt(ort, (), **{**GUT, "src/oberflaeche/alt.dart": DART, "tests/test_alt.py": TESTS})
    return _pytest(ort, "tests/test_alt.py")


@MIT_FLUTTER
@pytest.mark.parametrize("name", [k.name for k in ast.parse(TESTS).body if isinstance(k, ast.FunctionDef)])
def test_die_bruecke_zeichnet_neu(bruecke, name):
    zeilen = re.findall(rf"^(\w+) tests/test_alt\.py::{name}\b", bruecke, re.M)
    assert zeilen and set(zeilen) == {"PASSED"}, bruecke[-5000:]
