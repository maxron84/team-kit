"""Welle S93 (Kit-BL-656): Tests sehen die App, solange sie noch lädt; dazu Harrys Fund aus der App-Probe (Kit-BL-657).

DER ANLASS steht in test_bl656_bl657_s93_das_kit_bedient_die_app.py. Seit Welle S99 (Kit-BL-685) ist das hier eine
eigene Datei: Zusammen brauchten beide allein über drei Minuten, und der ganze Selbsttest wartete darauf.

GEPRÜFT
    laedt=True hält die App im Laden an, bei app, zeige und neustart; geladen() lässt sie weiter; falsch benutzt sagt
        die Brücke, warum. bedienbar nennt, was man bedienen kann, und ein DartFehler die Dateien auf dem Weg.
    Ein Test zu einem Fund beim Laden, der erst danach hinsieht, bekommt das gesagt, bevor er läuft.
    Harry meldet den Fund der App-Probe samt Auftrag an Frank, und nie zweimal.
Ohne Flutter und ohne seine Pakete (flutter pub get einmal im Netz) laufen nur die Teile, die keine App starten.
"""
import ast
import re
from concurrent.futures import ThreadPoolExecutor

import absturzprobe
import appprobe
import frank
import pytest
from appprobe import Griff, Lauf
from test_bl396_s92_der_weg_in_flutter import MIT_FLUTTER, _projekt
from test_bl396_s92_flutterbruecke import E
from test_bl656_bl657_s93_das_kit_bedient_die_app import (GUT, PLAN, SPEICHER, START, _anders, _git, _legen, _pytest,  # noqa: F401
                                                          ruhig)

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


# --- BL-657: Harry und der Fund der Probe ------------------------------------------------------------------------------

@MIT_FLUTTER
def test_harry_meldet_den_fund_mit_test_und_nie_zweimal(git_repo, tmp_path_factory, capsys, monkeypatch):
    _legen(git_repo, "schluessel")
    ort = _legen(tmp_path_factory.mktemp("noch-einmal"), "schluessel")
    with ThreadPoolExecutor(1) as daneben:
        noch = daneben.submit(appprobe.probe, ort, PLAN)
        assert absturzprobe.harry(git_repo, PLAN) == 1
        noch = noch.result()
    aus, satz = capsys.readouterr().out, "Was vor dieser Kaskade gespeichert war, ist danach nicht mehr zu sehen"
    assert re.search(r"^App-Probe: \d+ Ansichten, \d+ Durchgänge in \d+ s, 1 Fehler \(Kit-BL-657\)$", aus, re.M), aus
    assert f"Fund HM-1: speicher.dart: {satz}" in aus, aus
    f = frank.fund((git_repo / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-1")
    assert f["status"].startswith("an Frank übergeben") and f["reproducer"] == "tests/test_hm1_speicher.py", f
    assert frank.pruefe(f, git_repo)[0] == [SPEICHER, E], "wo gelesen wird und wie ein Posten von früher entsteht"
    test = (git_repo / "plans/frank/hm-1/stufe-1/tests/test_hm1_speicher.py").read_text(encoding="utf-8")
    assert "def test_was_frueher_gespeichert_war_ist_noch_da(text):" in test
    assert _git(git_repo, "status", "--short") == "", "alles committet, nichts liegt herum"
    monkeypatch.setattr(appprobe, "probe", lambda *_: noch)  # ein anderer Lauf an derselben App
    assert absturzprobe.harry(git_repo, PLAN) == 0, "derselbe Fehler heißt in jedem Lauf gleich"
    assert "1 davon stehen schon im Beutebuch (Kit-BL-657)" in capsys.readouterr().out
