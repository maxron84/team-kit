"""Welle S93 (Kit-BL-678): Die App-Probe tippt schnell doppelt, während das Handy noch speichert.

DER ANLASS (2026-12-28, der erste Satz des Owners als Probe des Kits, zum dritten Mal geplant mit dem lokalen Modell)
    Beim Lesen des Plans fiel auf: „Eintragen“ speichert erst und leert dann das Feld. Auf einem schnellen Gerät ist das
    gleich; speichert es langsam, etwa im Emulator, trägt ein schneller zweiter Tipp dieselbe Aufgabe noch einmal ein.
    Die App-Probe sagte „kein Fehler“, denn in der Brücke dauerte das Speichern nie. Zwei von fünf Apps, die das Modell
    bis dahin für die Probe geschrieben hatte, bauten es so.

WAS DER OWNER SAGTE
    „In Zukunft wird bei Analysen wenn Auffälligkeiten sind sofort ein Fix erarbeitet.“

GEPRÜFT
    app(langsam=True) ist ein Handy, das zum Speichern länger braucht als ein Finger zum zweiten Tippen. Der Wert liegt
        gleich da, die App erfährt es später; die Brücke wartet, bis alles gespeichert ist.
    Die Probe tippt auf jeden Knopf, der etwas speichert, schnell doppelt, auf einem schnellen und auf einem langsamen
        Handy, und vergleicht, was nach einem Neustart dasteht. Was dabei anders ist, ist ein Fund, je Knopf mit der
        Zahl, die stimmt; eine Uhr ist keiner. Der Test dazu ist am Fehler rot und an der richtigen App grün.
    Eine App, die mit jedem Tipp weiterzählt, darf das.
Ohne Flutter und ohne seine Pakete laufen nur die Teile, die keine App starten.
"""
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import abnahmetest
import appprobe
import pytest
from appprobe import NEUSTART, Bild, Griff, Lauf, Panne
from test_bl396_s92_der_weg_in_flutter import MIT_FLUTTER, _projekt
from test_bl582_s84a_php_und_mariadb import _schreibe
from test_bl656_bl657_s93_das_kit_bedient_die_app import (GUT, IM_KIT, L, NUR_IM_KIT, SEITE, START, _anders, _git,
                                                          _pytest, ruhig)

__all__ = ["ruhig"]  # die Umgebung der Probe, wie in ihrem eigenen Test

# --- Die Apps --------------------------------------------------------------------------------------------------------

DAZU = """  void _dazu() {
    try {
      final neu = dazu(_zettel!, _feld.text);
      _feld.clear();
      _setzen(neu);
"""
SPAET = """  Future<void> _dazu() async {
    try {
      final neu = dazu(_zettel!, _feld.text);
      await _setzen(neu);
      _feld.clear();
"""
ZAEHLER = """import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() => runApp(const MaterialApp(home: Zaehler()));

class Zaehler extends StatefulWidget {
  const Zaehler({super.key});

  @override
  State<Zaehler> createState() => _ZaehlerState();
}

class _ZaehlerState extends State<Zaehler> {
  int? _zahl;

  @override
  void initState() {
    super.initState();
    _laden();
  }

  Future<void> _laden() async {
    final zahl = await SharedPreferencesAsync().getInt('zahl') ?? 0;
    if (mounted) setState(() => _zahl = zahl);
  }

  Future<void> _mehr() async {
    final neu = _zahl! + 1;
    ZUERST
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    body: SafeArea(
      child: Column(
        children: [
          Text('${_zahl ?? 'lädt'} Mal'),
          FilledButton(onPressed: _zahl == null ? null : _mehr, child: const Text('Zählen')),
        ],
      ),
    ),
  );
}
"""
ZEIGT, SPEICHERT = "setState(() => _zahl = neu);", "await SharedPreferencesAsync().setInt('zahl', neu);"
APPS = {
    "gut": GUT,
    "spaet": {**GUT, SEITE: _anders(GUT[SEITE], (DAZU, SPAET))},
    "zaehlt": {"pubspec.yaml": GUT["pubspec.yaml"], START: ZAEHLER.replace("ZUERST", f"{ZEIGT}\n    {SPEICHERT}")},
    "vergisst": {"pubspec.yaml": GUT["pubspec.yaml"], START: ZAEHLER.replace("ZUERST", f"{SPEICHERT}\n    {ZEIGT}")},
}


@pytest.fixture(scope="module")
def laeufe(tmp_path_factory, ruhig):
    """Je App (Ordner, Pannen, Satz), zwei zugleich; ohne die Schritte, die ihr eigener Test prüft. In einem Projekt
    nur zwei der vier (Kit-BL-685)."""
    for schritt in ("eingaben", "unlesbar", "klein", "laden"):
        ruhig.setattr(appprobe.Probe, schritt, lambda *_: None)
    orte = {name: tmp_path_factory.mktemp(name) for name in APPS if IM_KIT or name in ("gut", "spaet")}

    def einer(name):
        ort = orte[name]
        _projekt(ort, (), **APPS[name])
        if not (ort / ".git").exists():
            _git(ort, "init", "-q")
        _git(ort, "add", "-A")
        _git(ort, "commit", "-qm", "stand", "--allow-empty")
        return name, (ort, *appprobe.probe(ort))
    with ThreadPoolExecutor(2) as gruppe:
        return dict(gruppe.map(einer, orte))


@MIT_FLUTTER
def test_wer_das_feld_zuerst_leert_oder_weiterzaehlt_besteht(laeufe):
    for name in ("gut", "zaehlt") if IM_KIT else ("gut",):
        _, pannen, satz = laeufe[name]
        assert pannen == [] and satz.endswith(", kein Fehler"), (name, satz, [appprobe.fund(p) for p in pannen])


@MIT_FLUTTER
@NUR_IM_KIT
def test_was_doppelt_dasteht_oder_verloren_geht_ist_ein_fund(laeufe):
    p, = laeufe["spaet"][1]
    assert (p.art, p.ort, p.dateien[0]) == ("doppelt", "Knopf „Dazu“", SEITE), p
    assert ("Milch kaufen", 1, 2) in p.zahlen and ("1 offen", 1, 0) in p.zahlen, p.zahlen
    assert appprobe.titel(p) == ("einkauf_seite.dart: Wer auf einem langsamen Handy schnell doppelt auf „Dazu“ tippt: "
                                 "„Milch kaufen“ steht danach zweimal da statt einmal")
    p, = laeufe["vergisst"][1]
    assert (p.art, p.zahlen) == ("doppelt", (("1 Mal", 0, 1), ("2 Mal", 1, 0))), "der zweite Tipp rechnet mit dem alten"


@MIT_FLUTTER
@NUR_IM_KIT
def test_der_test_dazu_ist_vorher_rot_und_nachher_gruen(laeufe):
    for schlecht, gut in (("spaet", "gut"), ("vergisst", "zaehlt")):
        ort, (p,), _ = laeufe[schlecht]
        text = appprobe.reproducer(p, "HM-1")
        for wo in (ort, laeufe[gut][0]):
            _schreibe(wo, f"tests/test_hm1_{schlecht}.py", text)
        rot = _pytest(ort, f"tests/test_hm1_{schlecht}.py")
        assert re.search(r"^E +AssertionError: assert \d == \d$", rot, re.M), rot[-3000:]
        gruen = _pytest(laeufe[gut][0], f"tests/test_hm1_{schlecht}.py")
        assert "1 passed" in gruen, gruen[-3000:]


BRUECKE = '''
from flutterbruecke import ablegen, app, gespeichert


def _doppelt(**wie):
    with app(**wie) as a:
        a.tippe("Neuer Posten", "Milch")
        a.druecke("Dazu", mal=2)
        gleich = a.gespeichert()
        a.neustart()
        return a.texte().count("Milch"), gleich == a.gespeichert(), a.feld("Neuer Posten")


def test_schnell_steht_es_einmal_da():
    assert _doppelt() == (1, True, "")


def test_langsam_steht_es_zweimal_da_und_das_naechste_handy_ist_wieder_schnell():
    assert _doppelt(langsam=True) == (2, True, "")


def test_danach_ist_das_handy_wieder_schnell():
    assert _doppelt(langsam=False) == (1, True, "")


def test_was_der_test_hinlegt_liegt_gleich_da():
    with app(gespeichert={"zettel": '[{"name": "Brot"}]'}, langsam=True) as a:
        assert a.zeigt("Brot")
        a.druecke("Löschen")
        a.druecke("Ja, löschen")
        assert not a.zeigt("Brot") and a.gespeichert() == {"zettel": "[]"}
        assert a._treiber.frage({"tu": "ruhe"})["laeuft"] is False, "ist gespeichert, wartet die Brücke nicht weiter"
        ablegen({"zettel": '[{"name": "Käse"}]'})
        a.neustart()
        assert a.zeigt("Käse") and gespeichert() == {"zettel": '[{"name": "Käse"}]'}
'''


@MIT_FLUTTER
def test_ein_langsames_handy_in_der_bruecke(laeufe):
    ort = laeufe["spaet"][0]
    _schreibe(ort, "tests/test_langsam.py", BRUECKE)
    aus = _pytest(ort, "tests/test_langsam.py")
    assert "4 passed" in aus, aus[-3000:]


WARTET = """import 'dart:async';

import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// Speichert auf jede Art und zeigt, bei welcher die App länger wartet als ein Finger zum zweiten Tippen.
class Wartet extends StatefulWidget {
  const Wartet({super.key});

  @override
  State<Wartet> createState() => _WartetState();
}

class _WartetState extends State<Wartet> {
  var _text = 'bereit';

  Future<void> _alles() async {
    final neu = SharedPreferencesAsync(), alt = await SharedPreferences.getInstance(), lange = <String>[];
    var zeit = 0;
    final uhr = Timer.periodic(const Duration(milliseconds: 10), (_) => zeit++);
    for (final (name, speichere) in <(String, Future<Object?> Function())>[
      ('Text', () => neu.setString('text', 'a')),
      ('Zahl', () => neu.setInt('zahl', 1)),
      ('Komma', () => neu.setDouble('komma', 1.5)),
      ('Ja', () => neu.setBool('ja', true)),
      ('Liste', () => neu.setStringList('liste', ['a'])),
      ('Weg', () => neu.remove('ja')),
      ('alt', () => alt.setString('text', 'a')),
      ('alt weg', () => alt.remove('text')),
    ]) {
      final vorher = zeit;
      await speichere();
      if (zeit - vorher > 15) lange.add(name);
    }
    uhr.cancel();
    setState(() => _text = 'langsam: ${lange.join(', ')}');
  }

  @override
  Widget build(BuildContext context) => TextButton(onPressed: _alles, child: Text(_text));
}
"""


@MIT_FLUTTER
def test_jede_art_zu_speichern_dauert(laeufe):
    """Auch ein einzelnes Widget läuft auf einem langsamen Handy, und auch die alte Schnittstelle speichert langsam. Es
    ist hier der erste Aufruf des Laufs: Daran scheiterte zeige(…, laedt=True) bis dahin (Kit-BL-679)."""
    ort = laeufe["gut"][0]
    _schreibe(ort, "src/oberflaeche/wartet.dart", WARTET)
    _schreibe(ort, "tests/test_arten.py", '''
from flutterbruecke import zeige


def _langsam(**wie):
    with zeige("src/oberflaeche/wartet.dart", "Wartet", **wie) as a:
        a.druecke("bereit")
        return a.texte()


def test_es_dauert():
    assert _langsam(langsam=True) == ["langsam: Text, Zahl, Komma, Ja, Liste, Weg, alt, alt weg"]
    assert _langsam() == ["langsam: "]
''')
    aus = _pytest(ort, "tests/test_arten.py")
    assert "1 passed" in aus, aus[-3000:]


# --- Was die Probe tut, ohne App -------------------------------------------------------------------------------------

class _Fehler(Exception):
    def __init__(self, klasse, meldung, ort="", dateien=()):
        self.klasse, self.meldung, self.ort, self.dateien = klasse, meldung, ort, list(dateien)


class _Geraete:
    """Geräte ohne Brücke; antwort(lauf) sagt, was danach zu sehen ist."""

    def __init__(self, antwort):
        self.gruppe, self.antwort, self.gespielt = ThreadPoolExecutor(1), antwort, []
        self.alle = [type("G", (), {"b": type("B", (), {"DartFehler": _Fehler})})]

    def spiele(self, lauf):
        self.gespielt.append(lauf)
        return self.antwort(lauf)


TIPPE, KNOPF = Griff("tippe", ("Neu", "Milch kaufen")), Griff("druecke", ("Dazu",))
LEER, VOLL = {}, {"zettel": "[Milch]"}
WEGE = [((), Bild(speicher=LEER)), ((TIPPE,), Bild(speicher=LEER)), ((TIPPE, KNOPF), Bild(speicher=VOLL)),
        ((TIPPE, KNOPF, Griff("druecke", ("Löschen",), 1)), Bild(speicher={"zettel": "[]"})),
        ((TIPPE, KNOPF, Griff("druecke", ("Hilfe",))), Bild(speicher=VOLL)),
        ((TIPPE, KNOPF, TIPPE, KNOPF), Bild(speicher={"zettel": "[Milch, Milch]"})),
        ((TIPPE, Griff("bestaetige")), Bild(speicher=VOLL))]


def test_sie_tippt_auf_jeden_knopf_der_speichert_einmal_je_handy():
    p = appprobe.Probe(_Geraete(lambda lauf: Bild(texte=["Milch kaufen"])))
    p.doppelt(WEGE)
    zweimal = [(TIPPE, Griff("druecke", ("Dazu",), mal=2), NEUSTART),
               (TIPPE, KNOPF, Griff("druecke", ("Löschen",), 1, mal=2), NEUSTART)]
    assert p.g.gespielt == [Lauf(w, langsam=ja) for ja in (False, True) for w in zweimal], p.g.gespielt
    assert p.pannen == {}, "überall dasselbe"
    p.doppelt([((), Bild()), ((KNOPF,), Bild())])
    assert len(p.g.gespielt) == 4, "ein Knopf, der nichts speichert, ist nicht dran"


def test_nur_was_zweimal_dasselbe_zeigt_ist_ein_fund():
    zeit = iter(range(100))

    def antwort(lauf):
        texte = ["Milch kaufen"] * (2 if lauf.langsam and "Dazu" in str(lauf) and "Löschen" not in str(lauf) else 1)
        return Bild(texte=[*texte, f"Stand 10:{next(zeit)} Uhr", "3 offen"])
    p = appprobe.Probe(_Geraete(antwort))
    p.doppelt(WEGE)
    panne, = p.pannen.values()
    assert (panne.art, panne.klasse, panne.ort) == ("doppelt", "doppelt", "Knopf „Dazu“")
    assert panne.zahlen == (("Milch kaufen", 1, 2),), "die Uhr zählt nicht"
    assert panne.meldung == "„Milch kaufen“ steht danach zweimal da statt einmal"
    assert panne.laeufe == [Lauf((TIPPE, Griff("druecke", ("Dazu",), mal=2), NEUSTART), langsam=True)]
    assert appprobe._bestaetigt(p, panne) and panne.laeufe, "sie hat es schon zweimal gesehen"


def test_was_nicht_ging_oder_abstuerzt_wird_nicht_verglichen():
    p = appprobe.Probe(_Geraete(lambda lauf: Bild(geht=not lauf.langsam, texte=["a"] * (1 + lauf.langsam))))
    p.doppelt(WEGE)
    assert p.pannen == {}
    krach = _Fehler("TypeError", "null", f"{SEITE}:7")
    p = appprobe.Probe(_Geraete(lambda lauf: Bild(geht=False, fehler=krach) if lauf.langsam else Bild()))
    p.doppelt(WEGE)
    panne, = p.pannen.values()
    assert (panne.art, panne.klasse) == ("bedienen", "TypeError"), "ein Absturz ist sein eigener Fund"
    text = appprobe.reproducer(panne, "HM-1")
    assert "with app(langsam=True) as a:" in text and 'versuche(a.druecke, "Dazu", mal=2)' in text, text


def test_der_eingetippte_text_steht_im_titel_vor_den_anderen():
    p = appprobe.Probe(_Geraete(lambda lauf: Bild(texte=["2 offen", "Brot holen", "Brot holen"] if lauf.langsam else
                                                  ["1 offen", "Brot holen"])))
    p.doppelt(WEGE[:3])
    panne, = p.pannen.values()
    assert panne.zahlen == (("Brot holen", 1, 2), ("1 offen", 1, 0), ("2 offen", 0, 1))
    text = appprobe.reproducer(panne, "HM-1")
    assert "        texte = a.texte()\n" in text and '        assert texte.count("Brot holen") == 1\n' in text, text
    assert '        assert texte.count("1 offen") == 1\n        assert texte.count("2 offen") == 0\n' in text


DOPPELT = Panne("doppelt", "doppelt", "„Milch“ steht danach gar nicht da statt 3-mal", "Knopf „Hier tippen“", [SEITE], [
    Lauf((Griff("druecke", ("Hier tippen",), 1, mal=2), NEUSTART), langsam=True)], zahlen=(("Milch", 3, 0),))


def test_titel_fund_und_griff():
    griff = DOPPELT.laeufe[0].griffe[0]
    assert griff.satz == "schnell doppelt auf „Hier tippen“ (das 2. von oben) tippen"
    assert appprobe._zeile(griff) == 'versuche(a.druecke, "Hier tippen", nr=1, mal=2)'
    assert appprobe.titel(DOPPELT) == ("einkauf_seite.dart: Wer auf einem langsamen Handy schnell doppelt auf „Hier "
                                       "tippen“ (das 2. von oben) tippt: „Milch“ steht danach gar nicht da statt 3-mal")
    f = appprobe.fund(DOPPELT)
    assert f["Reproschritte"] == [
        "1. Die App starten, auf dem Gerät liegt noch nichts; das Handy speichert langsam",
        "2. Schnell doppelt auf „Hier tippen“ (das 2. von oben) tippen", "3. Die App schließen und wieder öffnen"]
    assert f["Schweregrad"] == "mittel" and "erst danach wartet sie mit await auf das Speichern" in f["Erwartung"][0]
    assert f["Realität"][0].startswith("„Milch“ steht danach gar nicht da statt 3-mal. Speichert das Handy schnell, ")
    getan = []
    griff.tun(type("A", (), {"druecke": lambda self, *a, **k: getan.append((a, k))})())
    assert getan == [(("Hier tippen",), {"nr": 1, "mal": 2})]


def test_wo_der_fix_hingehoert(tmp_path):
    for datei in GUT:
        _schreibe(tmp_path, datei, GUT[datei])
    for name, datei in (("Dazu", SEITE), ("Löschen", L)):  # die Seite, die lädt, käme auch ohne den Knopf heraus
        assert appprobe._dateien(tmp_path, Panne("doppelt", "doppelt", "", f"Knopf „{name}“", [], [
            Lauf((TIPPE, Griff("druecke", (name,), mal=2), NEUSTART), langsam=True)])) == [datei]


def test_karte_und_testschreiber_kennen_es():
    karten = Path(appprobe.__file__).resolve().parent / "wissen/flutter"
    eingaben = " ".join((karten / "eingaben.md").read_text(encoding="utf-8").split())
    assert "leert `_titel.clear()` das Feld, vor `await speichern(…)`" in eingaben
    assert "`app(langsam=True)`" in (karten / "tests.md").read_text(encoding="utf-8")
    regel = Path(abnahmetest.__file__).read_text(encoding="utf-8").replace('"\n                  "', "")
    assert "(mal=2: zweimal, so schnell wie ein Mensch doppelt tippt, in app(langsam=True), während das Gerät" in regel
