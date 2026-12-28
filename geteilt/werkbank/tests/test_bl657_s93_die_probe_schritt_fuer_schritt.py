"""Welle S93 (Kit-BL-657): Was die App-Probe der Reihe nach tut, an einer kleinen App in Python, ohne Flutter.

DER ANLASS (2026-12-28)
    Die Tests mit der echten App bauen Fehler in die App ein. Umgekehrt baute ich 36 Fehler in die Probe ein, und
    fünfzehn davon blieben unbemerkt: Ohne den Schritt „auf einem kleinen Handy“ etwa war alles so grün wie vorher. Hier
    hat jeder Schritt einen Fehler, den nur er findet. Gleich der erste Versuch zeigte eine echte Lücke: Sind die Zeilen
    einer Liste nur Text, ohne Haken und ohne Wegwischen, sah die Probe nicht, dass ein Eintrag dazukam, und ließ alle
    Schritte mit Einträgen aus.

WAS DER OWNER SAGTE
    „Training des Teamkits nimmst du selbständig vor, soweit ich weiß kommen Dart und Flutter dran.“

GEPRÜFT
    1. An der heilen App findet die Probe nichts, an jeder kaputten genau eine Ursache, und der Durchgang dahinter zeigt
       sie noch einmal. Das Schlimmste steht vorn.
    2. Was sich nicht wiederholen lässt, ist kein Fund. Nach einer Endlosschleife ist Schluss.
    3. Von mehreren Wegen, auf denen etwas verloren geht, zählt der, auf dem am meisten fehlt.
"""
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import appprobe
import pytest
from appprobe import GELADEN, KLEIN, LANG, NEUSTART, QUER, Bild, Griff, Lauf, Probe, ZeitUm

_ANGABE = importlib.util.spec_from_file_location(
    "flutterbruecke_kleine_app", Path(appprobe.__file__).resolve().parent / "flutter" / "flutterbruecke.py")
_BRUECKE = importlib.util.module_from_spec(_ANGABE)
_ANGABE.loader.exec_module(_BRUECKE)
DartFehler = _BRUECKE.DartFehler


class KleineApp:
    """Eine Einkaufsliste: das Feld „Neu“ und der Knopf „Dazu“; die Zeilen sind nur Text, und auf dem Gerät liegt die
    Liste als JSON. Solange sie lädt, ist nichts zu bedienen, außer sie ist gerade dort kaputt."""

    def __init__(self, lauf, kaputt):
        self.lauf, self.kaputt, self.geraet, self.ueberlauf = lauf, kaputt, dict(lauf.speicher or {}), None
        self.neustart(lauf.laedt)

    def wirf(self, kaputt, wenn=True):
        if kaputt in self.kaputt and wenn:
            raise DartFehler("StateError", kaputt, f"src/{kaputt}.dart:7", [f"src/{kaputt}.dart"])

    def neustart(self, laedt=False):
        self.wirf("startet nicht")
        if "speichert schon beim Start" in self.kaputt:
            self.geraet.setdefault(self.wo, "[]")
        self.feld, self.liste, self.laedt = "", [], laedt
        self.gelesen = self.geraet.get(self.wo, "[]")
        if not laedt:
            self.geladen()

    def geladen(self):
        self.laedt = False
        try:
            self.liste = json.loads(self.gelesen)
        except ValueError:
            self.wirf("unlesbar stürzt ab")
            self.liste, self.stumm = [], "unlesbar bleibt leer" in self.kaputt
        else:
            self.stumm = False
        self.wirf("langer Text beim Start", LANG in self.liste)

    @property
    def wo(self):
        return "liste_neu" if "alte Daten" in self.kaputt else "liste"

    @property
    def offen(self):
        return not self.laedt or bool({"Tippen beim Laden", "beim Laden verloren"} & self.kaputt)

    def tippe(self, feld, wert):
        assert self.offen and feld == "Neu"
        self.feld = wert

    def druecke(self, name, nr=0, mal=1):
        assert self.offen and name == "Dazu" and nr == 0
        getippt = self.feld
        for _ in range(mal):
            if "schnell doppelt" in self.kaputt and self.lauf.langsam:
                self.feld = getippt  # leert das Feld erst nach dem Speichern
            self.dazu()

    def dazu(self):
        self.wirf("Tippen beim Laden", self.laedt)
        self.feld = "Strich" if "ohne Feld" in self.kaputt else self.feld
        if not self.feld.strip() or getattr(self, "stumm", False):
            return
        self.wirf("Absturz beim Eintragen")
        self.wirf("langer Text", self.feld == LANG)
        if "Schleife" in self.kaputt:
            raise DartFehler("Schleife", "Der Code lief länger als 15 s")
        self.liste, self.feld = [*self.liste, self.feld], ""
        self.wirf("zwei gleiche mit einem anderen dazwischen", self.liste[-1] in self.liste[:-2] != self.liste[1:-1])
        self.geraet[self.wo] = json.dumps(self.liste)

    def bestaetige(self):
        assert self.offen

    def zurueck(self):
        pass

    def bild(self):
        klein = self.lauf.groesse == KLEIN
        breit = {"immer": True, "klein": klein, "quer": self.lauf.groesse == QUER,
                 "langer Text in der Liste": klein and LANG in self.liste}
        teile = [{"art": "feld", "label": "Neu", "hinweis": "", "key": "", "aktiv": True, "inhalt": self.feld, "nr": 0},
                 {"art": "knopf", "name": "Dazu", "aktiv": True, "nr": 0}] if self.offen else []
        teile = teile[1:] if "ohne Feld" in self.kaputt else teile
        return Bild(teile, [*self.liste, *([self.feld, "Dazu"] if teile else [])], dict(self.geraet),
                    ueberlauf=DartFehler("Ueberlauf", "12 Punkte", "src/seite.dart:9")
                    if any(ja and kaputt in self.kaputt for kaputt, ja in breit.items()) else None)


class Gestell:
    """Steht für appprobe.Geraete: ein Gerät, das jeden Durchgang an der kleinen App spielt."""

    start, durchgaenge = Bild(), 0

    def __init__(self, *kaputt, einmal=False):
        self.kaputt, self.einmal, self.laeufe, self.gruppe = {*kaputt}, einmal, [], SimpleNamespace(map=map)
        self.alle = [SimpleNamespace(b=_BRUECKE)]

    def schluss(self):
        pass

    def spiele(self, lauf):
        self.laeufe.append(lauf)
        try:
            a = KleineApp(lauf, self.kaputt)
            for griff in lauf.griffe:
                griff.tun(a)
            return a.bild()
        except DartFehler as e:
            self.kaputt = set() if self.einmal else self.kaputt
            return Bild(fehler=e, geht=False, teuer=e.meldung == "Absturz beim Eintragen")
        except AssertionError as e:
            return Bild(geht=False, grund=str(e))


ALT = Lauf((), {"liste": json.dumps(["Fahrrad putzen", "Oma anrufen"])},
           gefuellt=tuple(Griff("tippe", ("Neu", t)) for t in ("Fahrrad putzen", "Oma anrufen")))


def _probe(*kaputt, einmal=False):
    p = Probe(Gestell(*kaputt, einmal=einmal))
    try:
        appprobe._alles(p, lambda: (ALT, ["Fahrrad putzen", "Oma anrufen"]))
    except ZeitUm:
        assert kaputt == ("Schleife",)
    return p


def test_an_der_heilen_app_findet_sie_nichts():
    p = _probe()
    assert p.pannen == {} and len(p.ansichten) == 2, "mit leerem und mit gefülltem Feld"
    laeufe = p.g.laeufe
    assert {x.groesse for x in laeufe} == {(), KLEIN, QUER} and any(x.laedt for x in laeufe)
    assert any(x.langsam for x in laeufe)
    assert any(x.speicher == {"liste": "kaputt"} for x in laeufe) and any(NEUSTART in x.griffe for x in laeufe)


@pytest.mark.parametrize("kaputt, art, klasse", [
    ("startet nicht", "start", "StateError"), ("Absturz beim Eintragen", "bedienen", "StateError"),
    ("Schleife", "haengt", "Schleife"), ("zwei gleiche mit einem anderen dazwischen", "bedienen", "StateError"),
    ("alte Daten", "altdaten", "verloren"), ("Tippen beim Laden", "laden", "StateError"),
    ("beim Laden verloren", "verloren", "verloren"), ("langer Text", "eingabe", "StateError"),
    ("langer Text beim Start", "eingabe", "StateError"), ("unlesbar stürzt ab", "unlesbar", "StateError"),
    ("unlesbar bleibt leer", "unlesbar", "verloren"), ("klein", "ueberlauf", "Ueberlauf"),
    ("quer", "ueberlauf", "Ueberlauf"), ("langer Text in der Liste", "ueberlauf", "Ueberlauf"),
    ("schnell doppelt", "doppelt", "doppelt")])
def test_jeder_schritt_findet_den_fehler_fuer_den_er_da_ist(kaputt, art, klasse):
    p = _probe(kaputt)
    panne, = p.pannen.values()
    assert (panne.art, panne.klasse) == (art, klasse)
    assert appprobe._bestaetigt(p, panne) and panne.laeufe, "der Durchgang zeigt es noch einmal"


@pytest.mark.parametrize("anders, kaputt", [("ohne Feld", "unlesbar stürzt ab"),
                                            ("speichert schon beim Start", "langer Text")])
def test_auch_wenn_ein_eintrag_die_ansicht_nicht_aendert(anders, kaputt):
    """Ohne Feld sieht sie es an dem, was auf dem Gerät liegt, sonst am Text, der jetzt dasteht."""
    p = _probe(anders, kaputt)
    assert [x.meldung for x in p.pannen.values()] == [kaputt]


@pytest.mark.parametrize("kaputt", ["langer Text", "klein"])
def test_was_sich_nicht_wiederholt_ist_kein_fund(kaputt):
    p = _probe(kaputt, einmal=kaputt != "klein")
    p.g.kaputt = set()
    panne, = p.pannen.values()
    assert not appprobe._bestaetigt(p, panne)


def test_das_schlimmste_steht_vorn(tmp_path, monkeypatch):
    """Zu breit ist schon die erste Seite, abstürzen kann erst die zweite Tat."""
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.dart").write_text("void main() {}\n", encoding="utf-8")
    monkeypatch.setattr(appprobe, "Geraete", lambda ort: Gestell("immer", "Absturz beim Eintragen"))
    pannen, satz = appprobe.probe(tmp_path)
    assert [x.art for x in pannen] == ["bedienen", "ueberlauf"] and satz.endswith(", 2 Fehler")


def test_nach_einer_endlosschleife_ist_schluss(tmp_path, monkeypatch):
    """Jeder weitere Weg hinein kostete die ganze Frist. Dass es eine ist, sagt die Brücke mit ihrem Satz."""
    p = Probe(Gestell("Schleife"))
    weg = (Griff("tippe", ("Neu", "Brot")), Griff("druecke", ("Dazu",), 0))
    with pytest.raises(ZeitUm):
        p.alle("bedienen", [Lauf(weg)])

    def app(**_):
        raise RuntimeError(f"{_BRUECKE.SCHEITERT}Der Code lief länger als 15 s, etwa eine Schleife, die nie endet")
    geraet = appprobe.Geraet(tmp_path, "schleife")
    monkeypatch.setattr(geraet.b, "app", app)
    monkeypatch.setattr(geraet.b, "_bruecke", lambda: SimpleNamespace(treiber=None))
    bild = geraet.spiele(Lauf())
    assert not bild.geht and (bild.fehler.klasse, bild.fehler.meldung) == ("Schleife", "Der Code lief länger als 15 s")


@pytest.mark.parametrize("treiber, teuer", [(None, False), (SimpleNamespace(laeuft=lambda: True), False),
                                            (SimpleNamespace(laeuft=lambda: False), True)])
def test_teuer_ist_ein_absturz_nach_dem_das_geraet_einen_neuen_prozess_braucht(tmp_path, monkeypatch, treiber, teuer):
    geraet = appprobe.Geraet(tmp_path, "teuer")

    def app(**_):
        raise geraet.b.DartFehler("StateError", "keine Liste")
    monkeypatch.setattr(geraet.b, "app", app)
    monkeypatch.setattr(geraet.b, "_bruecke", lambda: SimpleNamespace(treiber=treiber))
    bild = geraet.spiele(Lauf())
    assert (bild.geht, bild.fehler.klasse, bild.teuer) == (False, "StateError", teuer)


def test_es_zaehlt_der_weg_auf_dem_am_meisten_fehlt():
    p = Probe(Gestell())
    wege = [Lauf((Griff("druecke", (name,)),)) for name in "abcd"]
    for lauf, fehlt in zip(wege, (["Milch"], ["Milch", "Brot"], ["Brot"], ["Milch", "Brot"])):
        p.melde("verloren", lauf, DartFehler("verloren", ", ".join(fehlt)), fehlt)
    panne, = p.pannen.values()
    assert panne.weg == ("Milch", "Brot") and panne.laeufe == [wege[1], wege[3]], "nur wo beides fehlt"


def test_was_das_geraet_zweimal_einen_neuen_prozess_kostet_tut_sie_nicht_wieder():
    p = Probe(Gestell("Absturz beim Eintragen"))
    dazu = Griff("druecke", ("Dazu",), 0)
    laeufe = [Lauf((Griff("tippe", ("Neu", wert)), dazu)) for wert in ("Milch", "Brot", "Eier")]
    bilder = [p.spiele(x) for x in laeufe]
    assert p.g.laeufe == laeufe[:2] and [b.geht for b in bilder] == [False] * 3 and bilder[2].fehler is None
    assert p.spiele(Lauf((dazu,))).geht, "ohne etwas im Feld ist es eine andere Tat"
    assert not p.spiele(Lauf((GELADEN, *laeufe[2].griffe), laedt=True)).geht and len(p.g.laeufe) == 4
