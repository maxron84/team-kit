"""Welle S93 (Kit-BL-675): Das Kit bedient eine App in Flutter schon aus dem Plan, bevor etwas gebaut ist.

DER ANLASS (2026-12-28, Probe des Kits: das Projekt des Owners von seinem ersten Satz an)
    Der Plan stand nach sieben Minuten, jede Stufe im ersten Versuch. Auf seiner Seite war das Eingabefeld schon zu
    sehen, bevor die Liste geladen war: Wer etwas eintrug, ließ die App abstürzen. Den Fehler machte das Kit-Modell in
    fast jeder App, obwohl die Karte es anders sagt. Die App-Probe fand ihn erst nach dem Bau, und Frank behob ihn. An
    den Vorlagen des Plans findet sie ihn in 23 Sekunden, ohne Modell.

WAS DER OWNER SAGTE
    „Vor allem was erheblich Verzögerungen wie heute angeht, und allgemeine unnötige Verzögerungen, das ist
    selbstredend zu beheben.“

GEPRÜFT
    Der ganze Weg, die Antwort des Modells als Attrappe: Die Probe findet den Fehler in einem Plan ohne gebaute App,
    die Stufe seiner Datei bekommt ihn gesagt, danach findet sie nichts mehr, und im Projekt ändert sich nichts. Ändert
    der Plan eine App, die es schon gibt, muss noch da sein, was die von heute speichert.
    Mit einer Attrappe der Probe: Es gelten die Texte mit den wenigsten Fehlern, im Zweifel die alten; ein Fehler ohne
    Stufe, eine Probe, die nicht läuft, und eine Antwort ohne Form halten den Plan nie auf; in anderen Sprachen
    geschieht nichts. Der Plan sagt, was behoben und was offen ist.
"""
import inspect
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import appprobe
import lmrest
import planer
import pytest
import wege
from appprobe import GELADEN, Griff, Lauf, Panne
from test_bl396_s92_der_weg_in_flutter import MIT_FLUTTER, _projekt
from test_bl396_s92_flutterbruecke import E, L
from test_bl656_bl657_s93_das_kit_bedient_die_app import (GUT, SEITE, SPEICHER, START, _anders, _git, _legen,  # noqa: F401
                                                          ruhig)

Z = "`" * 3
FLUTTER = wege.SPRACHEN["flutter"]
RUMPF = "## Lage\n\nNeu.\n\n## Schnittstelle\n\n- Die Seite hat den Knopf „Dazu“.\n"
KAPUTT = _anders(GUT[SEITE], ("final zettel = _zettel;", "final zettel = _zettel ?? const <Posten>[];"))
TITEL = "einkauf_seite.dart: Bevor die App geladen hat, stürzt sie ab: „Dazu“ drücken"


def _text(code):
    return f"**Umsetzung:** Eine Datei.\n\n{Z}dart\n{code.strip()}\n{Z}"


def _plan(*dateien, neu=True, sprache=FLUTTER):
    """(a, schnitt, texte) wie in planer._lauf nach dem Abgleich des Wortlauts; dateien: (Datei, Code)."""
    a = {"plan": "plans/team-kaskade-1-einkauf.md", "pfad": "plans/team-kaskade-1-einkauf/auftrag.md", "rumpf": RUMPF,
         "text": RUMPF, "dateien": [], "sprache": sprache,
         "kopf": {"Plan": "Kaskade 1 — Einkauf", "Typ": "Bau", "Auftrag": "Ein Zettel.", "Vorbild": "keins"}}
    schnitt = [{"nr": i, "titel": f"Datei {i}", "neu": neu, "datei": d, "funktionen": [], "inhalt": "Ihr Code."}
               for i, (d, _) in enumerate(dateien, 1)]
    return a, schnitt, [_text(code) for _, code in dateien]


@pytest.fixture
def modell(monkeypatch):
    """Antworten der Reihe nach; anfragen sammelt, was das Modell zu lesen bekam."""
    m = SimpleNamespace(antworten=[], anfragen=[])

    def auftrag(url, name, text, max_tokens=0, denkstufe=""):
        m.anfragen.append(text)
        return SimpleNamespace(text=m.antworten.pop(0), prompt_token=1, ausgabe_token=1, denk_token=0, einlesen_s=0.0,
                               erzeugen_s=0.0)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    return m


# --- der ganze Weg, mit der echten Probe -----------------------------------------------------------------------------

@MIT_FLUTTER
def test_sie_findet_den_fehler_im_plan_und_die_stufe_richtet_ihn(tmp_path_factory, modell, capsys, monkeypatch):
    for schritt in ("eingaben", "unlesbar", "klein"):  # die prüft test_bl656_bl657; hier zählt der Weg
        monkeypatch.setattr(appprobe.Probe, schritt, lambda *_: None)
    erste, zweite = tmp_path_factory.mktemp("erste"), tmp_path_factory.mktemp("zweite")
    _projekt(erste, ())
    for worte in (("init", "-q"), ("add", "-A"), ("commit", "-qm", "geruest")):
        _git(erste, *worte)
    _legen(zweite, "gut")
    a, schnitt, texte = _plan((E, GUT[E]), (SPEICHER, GUT[SPEICHER]), (L, GUT[L]), (SEITE, KAPUTT), (START, GUT[START]))
    vorher = list(texte)
    modell.antworten = [_text(GUT[SEITE])]
    schluessel = planer._stufen(*_plan((SPEICHER, "const schluessel = 'posten';"), neu=False)[1:])
    with ThreadPoolExecutor(2) as gruppe:
        weg = gruppe.submit(planer.app_vorab, erste, a, "http://x", erste / "notizen", schnitt, texte)
        pannen, satz = gruppe.submit(appprobe.probe, zweite, stufen=schluessel).result()
        weg.result()
    aus = capsys.readouterr().err
    assert texte == [*vorher[:3], _text(GUT[SEITE]), vorher[4]], aus
    assert a["app_vorab"] == ([TITEL], []) and len(modell.anfragen) == 1, aus
    assert TITEL in modell.anfragen[0] and "Dart bricht ab: _TypeError" in modell.anfragen[0]
    assert ", 1 Fehler (Kit-BL-675)\n" in aus and ", kein Fehler (Kit-BL-675)\n" in aus, aus
    assert _git(erste, "status", "--porcelain").split() in ([], ["??", "notizen/"]) and not (erste / "src").exists()
    assert [(p.art, p.dateien[0]) for p in pannen] == [("altdaten", SPEICHER)], satz
    assert "'zettel'" in (zweite / SPEICHER).read_text(encoding="utf-8"), "der Plan ist noch nicht gebaut"


# --- mit einer Attrappe der Probe ------------------------------------------------------------------------------------

def _panne(datei, art="laden", ort=""):
    griff = Griff("druecke", ("Dazu",))
    return Panne(art, "_TypeError", "Null check operator used on a null value", ort, [datei], [
        Lauf((griff, GELADEN), laedt=True) if art == "laden" else Lauf((griff,))])


LAEDT, STUERZT = _panne(SEITE), _panne(SEITE, "bedienen")
LAEUFT_NICHT = ([], f"App-Probe: {appprobe.NICHT}, main.dart:3: Fehler")


@pytest.fixture
def lage(tmp_path, monkeypatch, modell):
    """Ein Plan mit zwei Stufen, der Regel und der Seite; ergebnisse sind die Pannen je Probe der Reihe nach."""
    a, schnitt, texte = _plan((E, "int eins() => 1;"), (SEITE, "int seite() => 0;"))
    lage = SimpleNamespace(a=a, schnitt=schnitt, texte=texte, ergebnisse=[], stufen=[], modell=modell, wurzel=tmp_path)

    def probe(wurzel, plan=None, zeit_s=None, stufen=None):
        lage.stufen.append([(d, code.strip()) for d, code, _ in stufen])
        e = lage.ergebnisse.pop(0)
        if isinstance(e, Exception):
            raise e
        return e if isinstance(e, tuple) else (e, f"App-Probe: 3 Ansichten, {len(e)} Fehler")

    def mit_analyse(wurzel, a, schnitt, texte, s, text):
        s["mit"] = {"src/x.dart": [("alt", text)]}
        return text
    monkeypatch.setattr(appprobe, "probe", probe)
    monkeypatch.setattr(planer, "mit_analyse", mit_analyse)
    monkeypatch.setattr(planer.dartteile, "syntaxfehler", lambda code: None)  # sonst brauchten sie alle Dart
    lage.vorab = lambda: planer.app_vorab(tmp_path, a, "http://x", tmp_path / "notizen", schnitt, texte)
    return lage


def _seite(n):
    return _text(f"const knopf = 'Dazu';\nint seite() => {n};")


def test_der_fehler_geht_an_die_stufe_seiner_datei(lage):
    lage.ergebnisse, lage.modell.antworten = [[LAEDT], []], [_seite(1)]
    lage.vorab()
    assert lage.texte == [_text("int eins() => 1;"), _seite(1)] and lage.a["app_vorab"] == ([TITEL], [])
    anfrage, = lage.modell.anfragen
    for teil in (f"- {TITEL}\n  So geschieht es: 1. Die App starten, ", "2. „Dazu“ drücken", "  Dann: Dart bricht ab: ",
                 '  Gelten muss: Zusicherung "Solange die App lädt, stürzt sie nicht ab"', "int seite() => 0;",
                 "int eins() => 1;", "Namen, Parameter und Rückgaben bleiben"):
        assert teil in anfrage, teil
    assert lage.stufen[0][1] == (SEITE, "int seite() => 0;") and "seite() => 1;" in lage.stufen[1][1][1]
    protokoll = (lage.wurzel / "notizen" / "protokoll.jsonl").read_text(encoding="utf-8")
    assert '"plans/team-kaskade-1-einkauf.md#app-2"' in protokoll


@pytest.mark.parametrize("ergebnisse, antworten, gilt, notiz", [
    ([[LAEDT], [STUERZT], []], 2, 2, ([TITEL], [])),  # erst ein anderer Fehler, dann keiner
    ([[LAEDT], [STUERZT], [LAEDT]], 2, 0, ([], [TITEL])),  # nie weniger: Es bleibt beim Alten
    ([[LAEDT, STUERZT], [LAEDT], [LAEDT, STUERZT]], 2, 1, ([appprobe.titel(STUERZT)], [TITEL])),
    ([[LAEDT], LAEUFT_NICHT], 1, 0, ([], [TITEL])),  # mit dem neuen Text startet sie nicht mehr
    ([[LAEDT], RuntimeError("Gerät weg")], 1, 0, ([], [TITEL])),
])
def test_es_gelten_die_texte_mit_den_wenigsten_fehlern(lage, ergebnisse, antworten, gilt, notiz):
    lage.ergebnisse, lage.modell.antworten = list(ergebnisse), [_seite(n) for n in range(1, antworten + 1)]
    lage.vorab()
    assert lage.texte[1] == (_seite(gilt) if gilt else _text("int seite() => 0;")), gilt
    assert lage.schnitt[1]["mit"] == ({"src/x.dart": [("alt", _seite(gilt))]} if gilt else {}), "der Nachzug dazu"
    assert lage.a["app_vorab"] == notiz and not lage.ergebnisse and not lage.modell.antworten


def test_jede_stufe_bekommt_nur_ihre_fehler(lage):
    regel = _panne(E, "bedienen")
    lage.ergebnisse, lage.modell.antworten = [[LAEDT, regel], []], [_text("int eins() => 2;"), _seite(1)]
    lage.vorab()
    erste, zweite = lage.modell.anfragen
    assert appprobe.titel(regel) in erste and TITEL not in erste, "die Regel kommt zuerst"
    assert TITEL in zweite and appprobe.titel(regel) not in zweite and "int eins() => 2;" in zweite
    assert lage.texte == [_text("int eins() => 2;"), _seite(1)] and lage.a["app_vorab"] == (
        [TITEL, appprobe.titel(regel)], [])


def test_die_zweite_runde_kennt_den_text_und_den_fehler_der_ersten(lage):
    lage.ergebnisse, lage.modell.antworten = [[LAEDT], [STUERZT], []], [_seite(1), _seite(2)]
    lage.vorab()
    erste, zweite = lage.modell.anfragen
    assert TITEL in erste and TITEL not in zweite and appprobe.titel(STUERZT) in zweite
    assert "int seite() => 0;" not in zweite and "int seite() => 1;" in zweite


@pytest.mark.parametrize("ergebnis", [[], LAEUFT_NICHT, ([], ""), RuntimeError("weg"), [_panne("src/alt.dart")]],
                         ids=["heil", "läuft nicht", "keine App", "wirft", "ohne Stufe"])
def test_ohne_einen_fehler_fuer_eine_stufe_fragt_es_niemanden(lage, ergebnis, capsys):
    lage.ergebnisse, vorher = [ergebnis], list(lage.texte)
    lage.vorab()
    aus = capsys.readouterr().err
    assert lage.texte == vorher and lage.modell.anfragen == []
    assert ("nicht gelaufen, RuntimeError: weg (Kit-BL-675)" in aus) is isinstance(ergebnis, RuntimeError)
    if ergebnis and isinstance(ergebnis, list):
        assert lage.a["app_vorab"] == ([], ["alt.dart: Bevor die App geladen hat, stürzt sie ab: „Dazu“ drücken"])
    else:
        assert "app_vorab" not in lage.a


@pytest.mark.parametrize("schlecht", ["kein Codeblock", _text("int seite() => 1;").replace("dart", "python")])
def test_ohne_eine_antwort_in_form_bleibt_der_text(lage, schlecht):
    lage.ergebnisse, lage.modell.antworten, vorher = [[LAEDT]], [schlecht] * planer.VERSUCHE, list(lage.texte)
    lage.vorab()
    assert lage.texte == vorher and lage.a["app_vorab"] == ([], [TITEL]) and len(lage.stufen) == 1


def test_ein_text_der_schnittstelle_geht_dabei_nicht_verloren(lage):
    lage.texte[1] = _seite(0)
    lage.ergebnisse, lage.modell.antworten = [[LAEDT], []], [_text("int seite() => 1;"), _seite(2)]
    lage.vorab()
    assert lage.texte[1] == _seite(2) and "„Dazu“" in lage.modell.anfragen[1].split("int seite() => 1;")[-1]


def test_passt_die_anfrage_nicht_geht_es_ohne_weiter(lage, monkeypatch):
    def zu_gross(*_):
        raise planer.PlanFalsch("passt nicht ins Fenster")
    monkeypatch.setattr(planer, "anfrage_vorlage", zu_gross)
    lage.ergebnisse = [[LAEDT]]
    lage.vorab()
    assert lage.modell.anfragen == [] and lage.a["app_vorab"] == ([], [TITEL])


@pytest.mark.parametrize("name", ["python", "bash", "js"])  # PHP seit Welle S105, Kit-BL-718
def test_in_anderen_sprachen_geschieht_nichts(lage, name, capsys):
    lage.a["sprache"] = wege.SPRACHEN[name]
    lage.vorab()
    assert lage.stufen == [] and capsys.readouterr().err == ""


def test_der_plan_sagt_was_behoben_und_was_offen_ist(lage):
    a, schnitt, texte = lage.a, lage.schnitt, lage.texte
    assert "Kit-BL-675" not in planer.plan_text(a, schnitt, texte, ["naht: x"])
    a["app_vorab"] = (["a.dart: Eins", "b.dart: Zwei"], ["c.dart: Drei"])
    assert planer.plan_text(a, schnitt, texte, ["naht: x"]).endswith(
        "- Bevor etwas gebaut war, hat das Kit die App aus diesem Plan schon bedient. Behoben ist: a.dart: Eins; "
        "b.dart: Zwei. Offen ist: c.dart: Drei. Das findet es nach dem Bau wieder, und Frank behebt es. (Kit-BL-675)\n")


def test_sie_kommt_nach_dem_wortlaut_und_vor_dem_fokus():
    ablauf = inspect.getsource(planer._schritte)
    stellen = [ablauf.index(x) for x in ("wortlaut_runden(url", "app_vorab(wurzel", "_fokus_fragen(url",
                                         "bestand_vorab(")]
    assert stellen == sorted(stellen), "der Fokus und die Tests kennen schon die gerichteten Vorlagen"
