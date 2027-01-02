"""Entwürfe, wie der Mensch sie haben will (Skizze H, Welle S135, Kit-BL-823, Kit-BL-824, Kit-BL-835): fürs Handy, mehr als
drei, andere Richtungen in der nächsten Runde, „die 2, nur dunkel“ als derselbe Entwurf mit einer Änderung, und die ganze
Seite, ohne leeren Platz und ohne fehlenden Abschnitt.

DER ANLASS (2027-01-02, `Feld Q`)
    Der Mensch sah drei Entwürfe für den PC; seine Seite ist zuerst fürs Handy gedacht. Zwei Runden später wollte er den
    zweiten haben, nur dunkel. Das Kit konnte ihm das nicht zeigen: Es hätte noch einmal dieselben drei Richtungen gezeichnet
    oder die Farben in den Worten getauscht, und gesehen hätte er es erst auf der fertigen Seite.

Hier ohne beide Modelle: ComfyUI und die Antworten des Hausmodells sind Attrappen (test_bl801), die Inhalte erfunden."""
# ruff: noqa: F811 (kiste ist eine Fixture)
import json

import pytest

import bildmass
import comfyui
import lmsteuerung
import spezialist
import strom
from test_bl801_s132_spezialist import AUFTRAG, NUR_LINUX, TEXTE, WORTE, _antwort, _ebene, _runde, kiste  # noqa: F401
from test_bl816_bl818_s134_was_der_auftrag_nur_nennt import LAGE, _mit_entwurf
from test_bl816_bl818_s134_was_der_auftrag_nur_nennt import WORTE as AUSSEHEN

WUNSCH = "**Wünsche:** warm, nicht bunt\n"
RICHTUNGEN = [r[0] for r in spezialist.RICHTUNGEN]


def _mit(dazu, auftrag=AUFTRAG):
    assert auftrag.count(WUNSCH) == 1
    return auftrag.replace(WUNSCH, WUNSCH + dazu)


def _zeichne(kiste, dazu=""):
    """Der Berater schreibt den Auftrag mit diesen Zeilen und lässt zeichnen. Liefert den Exit."""
    (kiste.wurzel / "notizen" / "entwurf" / "auftrag.md").write_text(_mit(dazu), encoding="utf-8")
    kiste.fragen.clear()
    kiste.gesagt.clear()
    return spezialist.design(kiste.wurzel, "notizen/entwurf/auftrag.md", kiste.sag)


def _dunkel():
    return _antwort().replace("#F6F0E3", "#14161A")


def _entwuerfe(kiste, runde):
    return spezialist.stand_lesen(kiste.wurzel / "notizen" / "entwurf" / str(runde))["entwuerfe"]


# --- was der Berater schreibt ---------------------------------------------------------------------------------------

@pytest.mark.parametrize("zeilen, format_, anzahl, vorlage", [
    ("", "", 3, None),
    ("**Format:** Handy\n", "handy", 3, None),
    ("**Format:** zuerst fürs Smartphone\n**Anzahl:** 5\n", "handy", 5, None),
    ("**Format:** Desktop\n**Anzahl:** sechs\n", "pc", 6, None),
    ("**Anzahl:** nur einen\n", "", 1, None),
    ("**Anzahl:** keine Angabe\n**Vorlage:** keine\n**Format:** keins\n", "", 3, None),
    ("**Vorlage:** 2, nur dunkel\n", "", 1, (None, 2, "nur dunkel", "")),
    ("**Vorlage:** „Die 2, nur dunkel“\n", "", 1, (None, 2, "nur dunkel", "")),
    ("**Vorlage:** Entwurf 3/2: mehr Blau\n**Anzahl:** 3\n", "", 3, (3, 2, "mehr Blau", "")),
    ("**Vorlage:** 2 (aus Runde 3), ruhiger\n", "", 1, (3, 2, "ruhiger", "")),
    ("**Vorlage:** Runde 3, Entwurf 2, ruhiger\n", "", 1, (3, 2, "ruhiger", "")),
    ("**Vorlage:** aus der 3. Runde die 2, ruhiger\n", "", 1, (3, 2, "ruhiger", "")),
    ("**Vorlage:** Nr. 2 aus der 3. Runde: ruhiger\n", "", 1, (3, 2, "ruhiger", "")),
    ("**Vorlage:** Entwurf 2 aus notizen/entwurf/3, ruhiger\n", "", 1, (3, 2, "ruhiger", "")),
    ("**Vorlage:** 2, mit runden Ecken in Grün\n", "", 1, (None, 2, "mit runden Ecken in Grün", "")),
    ("**Vorlage:** 2,\n- dunkel\n- größere Schrift\n", "", 1, (None, 2, "dunkel\n- größere Schrift", "")),
    ("**Format:** Handy\n**Vorlage:** die 2\n", "handy", 1, (None, 2, "", "")),
    ("**Vorlage:** die 2 fürs Handy\n", "", 1, (None, 2, "", "handy")),
    ("**Vorlage:** 2, für das Smartphone und dunkel\n", "", 1, (None, 2, "dunkel", "handy")),
    ("**Vorlage:** 1, nur dunkel, und auch für den PC.\n", "", 1, (None, 1, "nur dunkel", "pc")),
    ("**Vorlage:** 2, größere Schrift am Handy\n", "", 1, (None, 2, "größere Schrift am Handy", "")),
])
def test_was_er_sagt_steht_im_auftrag(zeilen, format_, anzahl, vorlage):
    a = spezialist.auftrag_aus(_mit(zeilen))
    assert (a["format"], a["anzahl"], a["wuensche"]) == (format_, anzahl, "warm, nicht bunt")
    assert a["vorlage"] == (vorlage and dict(zip(("runde", "nr", "anders", "schirm"), vorlage)))


def test_eine_form_die_niemand_ausfuellte_gilt_als_nicht_gesagt():
    """Der Berater schreibt die Form ab und lässt stehen, was er nicht weiß."""
    zeilen = "".join(z + "\n" for z in spezialist.FORM.split("\n") if z.startswith(("**Format", "**Anzahl", "**Vorlage")))
    assert zeilen.count("<") == 3
    a = spezialist.auftrag_aus(_mit(zeilen))
    assert (a["format"], a["anzahl"], a["vorlage"]) == ("", 3, None)


@pytest.mark.parametrize("zeile, sagt", [
    ("**Format:** PC und Handy\n", "eines je Runde"), ("**Anzahl:** 12\n", "**Anzahl:** geht von 1 bis 6"),
    ("**Anzahl:** 0\n", "**Anzahl:** geht von 1 bis 6"),
    ("**Vorlage:** der dunkle\n", "**Vorlage:** beginnt mit der Nummer des Entwurfs"),
    ("**Vorlage:** 2 aus der ersten Runde, dunkel\n", "aus einer früheren Runde: <Runde>/<Nummer>, nur dunkel")])
def test_was_nicht_geht_steht_in_der_meldung(kiste, zeile, sagt):
    assert _zeichne(kiste, zeile) == 3 and sagt in kiste.gesagt[0]
    assert not spezialist.runden(kiste.wurzel) and not kiste.fragen


# --- fürs Handy -----------------------------------------------------------------------------------------------------

def test_die_frage_kennt_den_schirm():
    pc, handy = (spezialist.zeichenfrage(spezialist.auftrag_aus(_mit(f"**Format:** {f}\n")), 1) for f in ("PC", "Handy"))
    assert '"2:3, 1664 x 2496 px"' in pc and "side by side in a grid" in pc and "phone" not in pc and "menu" not in pc
    assert '"1:3, 1152 x 3456 px"' in handy and "one column" in handy and "menu symbol" in handy and "grid" not in handy
    assert "exactly once, and there is no other text on the page" in pc
    assert "only the links of the bar at the top are hidden" in handy


@NUR_LINUX
def test_fuers_handy_zeichnet_es_hoch_und_schmal(kiste):
    assert _zeichne(kiste, "**Format:** Handy\n**Anzahl:** 1\n") == 0, kiste.gesagt
    werte = kiste.gerufen()[0]["prompt"]
    assert sorted(k["inputs"]["value"] for k in werte.values() if k["inputs"].get("value") in (1152, 3456)) == [1152, 3456]
    assert _entwuerfe(kiste, 1)[0]["format"] == "handy"
    seite = (kiste.wurzel / "notizen" / "entwurf" / "1" / "index.html").read_text(encoding="utf-8")
    assert 'class="reihe handy"' in seite and 'width="1152" height="3456"' in seite, "schmale Spalten, sonst ist es riesig"
    assert "1 Entwurf in " in kiste.gesagt[-1]


def test_ein_ablauf_in_jeder_groesse():
    for groesse in ((1664, 2496), (1152, 3456)):
        gefragt, sichtbar = comfyui.anfrage("x", 7, groesse), comfyui.ablauf("x", "/bilder", groesse)
        zahlen = [k["inputs"]["value"] for k in gefragt.values() if isinstance(k["inputs"].get("value"), int)]
        assert zahlen == list(groesse)
        assert [k["widgets_values"][0] for k in sichtbar["nodes"] if k["type"] == "PrimitiveInt"] == list(groesse)


def test_jedes_format_passt_ins_hausmodell():
    for form in spezialist.FORMATE.values():
        breite, hoehe = form.groesse
        assert breite % 32 == hoehe % 32 == 0 and 3_500_000 < breite * hoehe < 4_300_000, "so viele Punkte kann der Zeichner"
        gross = bildmass._schreibe(breite, hoehe, 3, [bytes(breite * 3)] * hoehe)
        assert bildmass.passend(gross)[1] == (breite // 2, hoehe // 2), "halbiert, dann bleibt die Schrift lesbar"


def test_das_hausmodell_weiss_was_es_sieht(kiste):
    ordner = _runde(kiste)
    stand = spezialist.stand_lesen(ordner)
    stand["entwuerfe"][1]["format"] = "handy"
    spezialist._stand_schreiben(ordner, stand)
    for nr, am_handy in (("1", False), ("2", True)):
        kiste.antworten = [WORTE]
        assert spezialist.nimm(kiste.wurzel, nr, kiste.sag) == 0, kiste.gesagt
        frage = kiste.fragen[-1][1]
        assert ("am Handy, dreimal so groß gezeichnet" in frage) == am_handy == ("den du daraus ableitest" in frage)
        assert "am PC (1280 Pixel breit)" in frage and "am Handy (360 Pixel breit" in frage, "gebaut wird immer beides"


def test_ein_wort_zu_viel_und_er_hoert_wie_es_geht(tmp_path, capsys):
    """In der Probe rief der Berater „nimm 2/3 auf“, erfuhr nur, dass es so nicht geht, und suchte es dann im Code des Kits."""
    assert spezialist.main(["nimm", "2/3", "auf"], tmp_path) == spezialist.EXIT_AUFRUF
    aus = capsys.readouterr().out
    assert "So nicht: spezialist nimm 2/3 auf. So geht es: nimm <Nummer>, nimm <Runde>/<Nummer>, " in aus, aus
    assert spezialist.main(["zaubern"], tmp_path) == spezialist.EXIT_AUFRUF and "zeigt es, was geht" in capsys.readouterr().out


# --- die Seite füllt das Bild, und nichts fehlt ---------------------------------------------------------------------

def _hoehen(ebenen):
    return [tuple(round(z, 2) for z in spezialist._kasten(e)[1::2]) for e in ebenen]


@pytest.mark.parametrize("vorher, nachher", [
    ([(0, 1), (0, .05), (.1, .3), (.33, .7)], [(0, 1), (0, .07), (.14, .42), (.47, .99)]),  # unten leer
    ([(0, 1), (0, .05), (.1, .6), (.94, .99)], [(0, 1), (0, .07), (.14, .84), (.92, .99)]),  # eine Lücke vor der Zeile unten
    ([(0, 1), (0, .05), (.1, .6), (.3, .4), (.94, .99), (.94, .99)],
     [(0, 1), (0, .07), (.14, .84), (.42, .56), (.92, .99), (.92, .99)]),  # eine Ebene in der anderen, zwei nebeneinander
    ([(0, 1), (0, .05), (.1, .35)], [(0, 1), (0, .08), (.16, .56)]),  # mehr als anderthalbmal so hoch wird nichts
    ([(0, 1), (0, .05), (.1, .6), (.69, .95)], None), ([(0, 1)], None)])  # gefüllt, und eine ohne Inhalt
def test_eine_kurze_seite_wird_in_die_laenge_gezogen(vorher, nachher):
    """In der Probe blieb in sechs von 21 Aufträgen bis zu einem Drittel des Bildes leer."""
    ebenen = [_ebene("x", *e, *((0, 1) if e == (0, 1) else ())) for e in vorher]
    neu = spezialist.gefuellt(ebenen)
    assert neu is ebenen if nachher is None else _hoehen(neu) == nachher


@NUR_LINUX
def test_eine_variante_bleibt_so_lang_wie_ihre_vorlage(kiste):
    """Sonst stünde auf „die 1, nur dunkel“ alles woanders als auf der 1."""
    def unten(runde):
        d = json.loads((kiste.wurzel / "notizen" / "entwurf" / str(runde) / "1.json").read_text(encoding="utf-8"))
        return max(u for _, u in _hoehen(d["layers"][1:]))
    kiste.antworten = [_antwort(0.7), _antwort(0.7).replace("#F6F0E3", "#14161A")]
    assert _zeichne(kiste, "**Anzahl:** 1\n") == 0 and _zeichne(kiste, "**Vorlage:** 1, nur dunkel\n") == 0, kiste.gesagt
    assert (unten(1), unten(2)) == (0.99, 0.69)


@NUR_LINUX
def test_fehlt_ein_abschnitt_schreibt_das_hausmodell_noch_einmal(kiste):
    """In der Probe hörte ein Auftrag vor „Kontakt“ auf, und das Kit zeichnete ihn so. Ein einzelner Text, der fehlt, hält
    nichts auf: Den kennt der Berater, und ein Versuch kostet eine halbe Minute."""
    def ohne(anzahl):
        d = json.loads(_antwort())
        return json.dumps(dict(d, layers=d["layers"][:-anzahl]), ensure_ascii=False)
    kiste.antworten = [ohne(3), _antwort()]
    assert _zeichne(kiste, "**Anzahl:** 1\n") == 0 and len(kiste.fragen) == 2
    da = json.loads((kiste.wurzel / "notizen" / "entwurf" / "1" / "1.json").read_text(encoding="utf-8"))
    assert spezialist.fehlende(da["layers"], TEXTE) == []
    kiste.antworten = [ohne(1)]
    assert _zeichne(kiste, "**Anzahl:** 1\n") == 0 and len(kiste.fragen) == 1


def test_leeren_platz_bestellt_niemand():
    leer = _ebene("Empty space below footer links, transparent, no elements", 0.9, 0.95)
    ring = _ebene("Empty circle with the text 'Kontakt'", 0.5, 0.6)
    assert spezialist.ohne_erfundenes([leer, ring], TEXTE) == [ring]


# --- mehr und andere ------------------------------------------------------------------------------------------------

@NUR_LINUX
def test_gefiel_ihm_keiner_kommen_andere_richtungen(kiste):
    for _ in range(3):
        assert _zeichne(kiste) == 0
    namen = [[e["richtung"] for e in _entwuerfe(kiste, runde)] for runde in (1, 2, 3)]
    assert namen == [RICHTUNGEN[:3], RICHTUNGEN[3:], RICHTUNGEN[:3]] and len(set(RICHTUNGEN)) == 6


@NUR_LINUX
def test_er_sieht_so_viele_wie_er_will(kiste):
    assert _zeichne(kiste, "**Anzahl:** fünf\n") == 0
    assert [e["richtung"] for e in _entwuerfe(kiste, 1)] == RICHTUNGEN[:5] and len(kiste.fragen) == 5
    assert "fünf ausführliche Aufträge" in kiste.gesagt[0] and kiste.gesagt[-1].startswith("5 Entwürfe in ")


@pytest.mark.parametrize("zeilen, satz", [
    ("", "malt jetzt drei Entwürfe, rund drei Minuten"), ("**Anzahl:** 1\n", "malt jetzt einen Entwurf, rund zwei Minuten"),
    ("**Anzahl:** 6\n", "malt jetzt sechs Entwürfe, rund fünf Minuten"),
    ("**Vorlage:** 2, dunkel\n", "malt jetzt einen Entwurf, rund zwei Minuten")])
def test_der_berater_hoert_wie_viele_es_werden(tmp_path, zeilen, satz):
    (tmp_path / "e" / "1").mkdir(parents=True)
    (tmp_path / "e" / "1" / "auftrag.md").write_text(_mit(zeilen), encoding="utf-8")
    assert satz in spezialist.angenommen({"was": "zeichne", "ordner": "e/1", "nr": None}, tmp_path)


# --- die 2, nur dunkel ----------------------------------------------------------------------------------------------

@NUR_LINUX
def test_die_zwei_nur_dunkel(kiste):
    """Derselbe Auftrag und dieselbe Zufallszahl: Dann ändert das Bild sich dort, wo er etwas will. Kommt die Seite trotzdem
    hell, schreibt das Hausmodell den Auftrag noch einmal; eine ganze Runde kam so im Feld."""
    oben = kiste.wurzel / "notizen" / "entwurf"
    assert _zeichne(kiste) == 0
    kiste.antworten = [_antwort(), _dunkel()]
    assert _zeichne(kiste, "**Vorlage:** die 2, nur dunkel\n") == 0, kiste.gesagt
    assert len(kiste.fragen) == 2 and "soll dunkel sein, und ihr Grund ist #F6F0E3" in "\n".join(kiste.gesagt)
    _, frage, werte = kiste.fragen[-1]
    assert json.dumps(json.loads((oben / "1" / "2.json").read_text(encoding="utf-8")), ensure_ascii=False) in frage
    assert "What the client wishes, in German: nur dunkel\n" in frage and "Change only what the wish needs" in frage
    assert "This is version" not in frage and werte["max_tokens"] == spezialist.VARIANTE_TOKEN
    bild = kiste.gerufen()[-1]["prompt"]
    assert bild["5"]["inputs"]["noise_seed"] == 102 and "#14161A" in bild["2"]["inputs"]["value"]
    eintrag = _entwuerfe(kiste, 2)[0]
    assert (eintrag["nr"], eintrag["richtung"], eintrag["zufall"]) == (1, "wie Entwurf 2, nur dunkel", 102)
    seite = (oben / "2" / "index.html").read_text(encoding="utf-8")
    assert '<figcaption>1/2: die Vorlage</figcaption><a href="../1/2.png">' in seite, "zum Vergleich daneben"
    assert seite.index("die Vorlage") < seite.index("1: wie Entwurf 2, nur dunkel")
    # und davon noch eine: „die 1, mit mehr Grün“ meint den dunklen
    kiste.antworten = [_dunkel()]
    assert _zeichne(kiste, "**Vorlage:** 1, mit mehr Grün\n") == 0
    assert "#14161A" in kiste.fragen[0][1] and kiste.gerufen()[-1]["prompt"]["5"]["inputs"]["noise_seed"] == 102
    # eine Variante verbraucht keine Richtung
    assert _zeichne(kiste) == 0 and [e["richtung"] for e in _entwuerfe(kiste, 4)] == RICHTUNGEN[3:]


@NUR_LINUX
def test_drei_fassungen_von_einem(kiste):
    assert _zeichne(kiste) == 0
    assert _zeichne(kiste, "**Vorlage:** 1/3, ein anderes Blau\n**Anzahl:** 3\n") == 0, kiste.gesagt
    fragen = sorted(f[1] for f in kiste.fragen)
    assert [e["richtung"] for e in _entwuerfe(kiste, 2)] == [
        f"wie Entwurf 3, ein anderes Blau, {wie}" for wie in ("naheliegend", "mutiger", "ruhiger")]
    assert all(f"This is version {n} of 3" in f and spezialist.WIE[n - 1][1] in f
               for n in (1, 2, 3) for f in fragen if f"version {n} of" in f) and len(set(fragen)) == 3
    assert {r["prompt"]["5"]["inputs"]["noise_seed"] for r in kiste.gerufen()[3:]} == {103}


@NUR_LINUX
def test_derselbe_entwurf_fuers_handy(kiste):
    """Dort steht alles anders: Das Hausmodell legt die Seite neu an und behält das Aussehen."""
    assert _zeichne(kiste) == 0
    assert _zeichne(kiste, "**Format:** Handy\n**Vorlage:** 2\n") == 0, kiste.gesagt
    frage = kiste.fragen[0][1]
    assert "Keep its look" in frage and '"1:3, 1152 x 3456 px"' in frage and "Change only" not in frage
    assert "exactly the look of the draft below" in frage and "Text 'Inspektion', bold" in frage
    assert "exactly. Lay everything out anew" in frage
    eintrag = _entwuerfe(kiste, 2)[0]
    assert (eintrag["richtung"], eintrag["format"], eintrag["zufall"]) == ("wie Entwurf 2, fürs Handy", "handy", 201)


@NUR_LINUX
def test_ein_wunsch_danach_bleibt_auf_dem_handy(kiste):
    """Der Berater schrieb „2 fürs Handy“ unter Vorlage, und Format blieb, wie es war. Sagt der Mensch dann „die 1, nur
    dunkel“, meint er das Bild vom Handy; erst eine geänderte Zeile Format gilt wieder."""
    assert _zeichne(kiste) == 0 and _zeichne(kiste, "**Vorlage:** die 2 fürs Handy\n") == 0, kiste.gesagt
    kiste.antworten = [_dunkel()]
    assert _zeichne(kiste, "**Vorlage:** 1, nur dunkel\n") == 0, kiste.gesagt
    assert "Change only what the wish needs" in kiste.fragen[0][1]
    (erste,), (zweite,) = _entwuerfe(kiste, 2), _entwuerfe(kiste, 3)
    assert (erste["format"], erste["zufall"], zweite["format"], zweite["zufall"]) == ("handy", 201, "handy", 201)
    kiste.antworten = [_dunkel()]
    assert _zeichne(kiste, "**Format:** Handy\n**Vorlage:** 1/3, nur dunkel\n") == 0, kiste.gesagt
    assert "Keep its look" in kiste.fragen[0][1] and "exactly, except for what the client wishes above. Lay" in kiste.fragen[0][1]
    assert _entwuerfe(kiste, 4)[0]["format"] == "handy", "jetzt steht es in der Zeile, also gilt beides"


@NUR_LINUX
def test_ohne_zeile_format_bleibt_der_schirm_der_vorlage(kiste):
    """In der Probe nannte der Auftrag der zweiten Runde kein Format, und aus dem Entwurf fürs Handy wurde einer für den PC."""
    assert _zeichne(kiste, "**Format:** Handy\n**Anzahl:** 2\n") == 0
    assert _zeichne(kiste, "**Vorlage:** 2, in Blau\n") == 0, kiste.gesagt
    assert _entwuerfe(kiste, 2)[0]["format"] == "handy" and "Change only" in kiste.fragen[0][1]


@NUR_LINUX
def test_vom_handy_an_den_pc(kiste):
    """Mit den Orten der Vorlage stellte das Hausmodell auch am PC alles untereinander, und unten fehlten zwei Abschnitte."""
    assert _zeichne(kiste, "**Format:** Handy\n**Anzahl:** 1\n") == 0
    assert _zeichne(kiste, "**Vorlage:** 1 für den PC\n") == 0, kiste.gesagt
    frage = kiste.fragen[0][1]
    vorlage = json.loads(frage.split("without the places of its layers:\n", 1)[1].split("\n", 1)[0])
    assert all(set(e) == {"description", "color_specs"} for e in vorlage["layers"]) and len(vorlage["layers"]) == 11
    assert "aspect_ratio" not in vorlage["canvas_settings"] and "side by side in a grid" in frage
    assert _entwuerfe(kiste, 2)[0]["format"] == "pc"


@NUR_LINUX
def test_neue_texte_halten_eine_variante_nicht_auf(kiste):
    """Zwischen zwei Runden schrieb der Berater andere Texte hinein; die Vorlage kennt sie nicht, und es geht ums Aussehen."""
    assert _zeichne(kiste) == 0
    datei = kiste.wurzel / "notizen" / "entwurf" / "auftrag.md"
    neu = _mit("**Vorlage:** 1, mehr Grün\n")
    for alt in TEXTE[3:]:
        neu = neu.replace(f"„{alt}“", "„Ganz anders gesagt“")
    datei.write_text(neu, encoding="utf-8")
    assert spezialist.design(kiste.wurzel, "notizen/entwurf/auftrag.md", kiste.sag) == 0, kiste.gesagt
    assert "nicht in Form" not in "\n".join(kiste.gesagt)


@NUR_LINUX
def test_was_er_frueher_wollte_gilt_fuer_eine_vorlage_nicht_mehr(kiste):
    """Erst wünschte er hell, dann „die 1, nur dunkel“: Die dunkle fürs Handy ist wieder dunkel, und das ist richtig."""
    datei = kiste.wurzel / "notizen" / "entwurf" / "auftrag.md"
    hell = AUFTRAG.replace(WUNSCH, "**Wünsche:** hell und freundlich\n{}")
    for dazu, antwort in (("**Anzahl:** 1\n", _antwort()), ("**Vorlage:** 1, nur dunkel\n", _dunkel()),
                          ("**Vorlage:** 1 fürs Handy\n", _dunkel())):
        datei.write_text(hell.format(dazu), encoding="utf-8")
        kiste.antworten = [antwort]
        assert spezialist.design(kiste.wurzel, "notizen/entwurf/auftrag.md", kiste.sag) == 0, kiste.gesagt
    assert "nicht in Form" not in "\n".join(kiste.gesagt) and _entwuerfe(kiste, 3)[0]["format"] == "handy"


@pytest.mark.parametrize("zeilen, sagt", [
    ("**Vorlage:** 5, dunkel\n", "gibt es Entwurf 1 und 2, nicht 5"),
    ("**Vorlage:** 7/1, dunkel\n", "Eine Runde 7 mit Entwürfen gibt es nicht."),
    ("**Vorlage:** 2\n", "etwa: 2, nur dunkel, oder: 2 fürs Handy. Soll er so bleiben: "),
    ("**Vorlage:** 1/2, dunkel\n", "spezialist nimm 1/2), und ändere danach die Worte")])
def test_ohne_brauchbare_vorlage_zeichnet_es_nicht(kiste, zeilen, sagt):
    ordner = _runde(kiste)
    (ordner / "2.json").unlink()  # so liegt ein Bild da, das er selbst mitbrachte
    assert _zeichne(kiste, zeilen) == 3 and sagt in kiste.gesagt[0], kiste.gesagt
    assert [r.name for r in spezialist.runden(kiste.wurzel)] == ["1"] and not kiste.fragen


@pytest.mark.parametrize("wunsch, ton", [
    ("nur dunkel", "dunkel"), ("Mach die Seite dunkel, mit heller Schrift", "dunkel"), ("ein dunkler Hintergrund", "dunkel"),
    ("hell und freundlich", "hell"), ("eine helle Website", "hell"), ("dark", "dunkel"),
    ("ein dunkles Blau", ""), ("dunkler", ""), ("hellgrau", ""), ("nicht dunkel", ""), ("nicht so dunkel, bitte", ""),
    ("dunkel statt hell", ""), ("die Karten hell, sonst dunkel", ""), ("zu hell", ""), ("warm", ""), ("", "")])
def test_wann_er_die_ganze_seite_dunkel_oder_hell_will(wunsch, ton):
    assert spezialist.grundton(wunsch) == ton


@pytest.mark.parametrize("farbe, ton, geht", [
    ("#14161A", "dunkel", True), ("#F6F0E3", "dunkel", False), ("#F6F0E3", "hell", True), ("#14161A", "hell", False),
    ("#F6F0E3", "", True), ("cream", "dunkel", True)])
def test_der_grund_passt_zum_wunsch(farbe, ton, geht):
    karte = {**_ebene("Karte", 0.1, 0.3), "color_specs": ["#FFFFFF"]}
    ebenen = [{**_ebene("Grund", 0, 1, 0, 1), "color_specs": [farbe]}, karte]
    if geht:
        return spezialist._im_ton(ebenen, ton)
    with pytest.raises(ValueError, match=f"soll {ton} sein, und ihr Grund ist {farbe}"):
        spezialist._im_ton(ebenen, ton)


# --- einer aus einer früheren Runde ---------------------------------------------------------------------------------

def test_er_nimmt_einen_aus_der_ersten_runde(kiste):
    erste = _runde(kiste)
    _runde(kiste, (1,))
    assert spezialist.nimm(kiste.wurzel, "2", kiste.sag) == 3
    assert ("In notizen/entwurf/2 gibt es Entwurf 1, nicht 2. Andere Runden und ihre Entwürfe: 1: 1, 2. So nennst du einen "
            "daraus: 1/1") in kiste.gesagt[-1]
    kiste.antworten = [WORTE]
    assert spezialist.main(["nimm", "1/2"], kiste.wurzel) == 0 and (erste / "worte-2.md").is_file()


@pytest.mark.parametrize("groesse, form", [((1152, 3456), "handy"), ((1664, 2496), "pc"), ((1280, 6000), "pc")])
def test_ein_eigenes_bild_vom_handy(kiste, tmp_path, groesse, form):
    """Zeichnet er eines fürs Handy selbst weiter, liest das Hausmodell es auch so; ein langes Bildschirmfoto vom PC nicht."""
    (tmp_path / "meins.png").write_bytes(bildmass._schreibe(*groesse, 3, [bytes(groesse[0] * 3)] * groesse[1]))
    kiste.antworten = [WORTE]
    assert spezialist.nimm(kiste.wurzel, str(tmp_path / "meins.png"), kiste.sag) == 0, kiste.gesagt
    assert _entwuerfe(kiste, 1)[0]["format"] == form
    assert ("am Handy, dreimal so groß gezeichnet" in kiste.fragen[-1][1]) == (form == "handy")


def test_von_hand_in_derselben_groesse(kiste, monkeypatch):
    gestartet = []
    monkeypatch.setattr(comfyui, "starten", lambda *werte: gestartet.append(werte) or 0)
    erste = _runde(kiste)
    stand = spezialist.stand_lesen(erste)
    stand["entwuerfe"][1]["format"] = "handy"
    spezialist._stand_schreiben(erste, stand)
    _runde(kiste, (1,))
    assert spezialist.main(["comfyui", "1/2"], kiste.wurzel) == 0 and spezialist.main(["comfyui"], kiste.wurzel) == 0
    assert [(w[1], w[3]) for w in gestartet] == [("Entwurf 2 aus notizen/entwurf/1", (1152, 3456)),
                                                 ("Entwurf 1 aus notizen/entwurf/2", (1664, 2496))]
    assert spezialist.main(["comfyui", "1/3"], kiste.wurzel) == 3 and len(gestartet) == 2


@pytest.mark.parametrize("satz, datei", [
    ("Entwurf 2", "2/worte-2.md"), ("Entwurf 1/2", "1/worte-2.md"), ("Entwurf 2 aus Runde 1", "1/worte-2.md"),
    ("Entwurf 1", "1/worte-1.md"), ("Entwurf 1 (wie Entwurf 2, nur dunkel)", "1/worte-1.md"), ("Entwurf 3/2", ""),
    ("wie Entwurf 2", "")])
def test_der_plan_kennt_auch_einen_aus_einer_frueheren_runde(git_repo, monkeypatch, satz, datei):
    """Welle S134 sah nur in die letzte Runde; seit er „1/2“ sagen kann, steht der gewählte oft davor."""
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)
    (git_repo / "notizen" / "entwurf" / "3").mkdir(parents=True)
    (git_repo / "notizen" / "entwurf" / "3" / "stand.json").write_text('{"titel": "x", "entwuerfe": [{"nr": 2}]}', encoding="utf-8")
    a = _mit_entwurf(git_repo, satz, LAGE, r1_1=AUSSEHEN, r1_2=AUSSEHEN, r2_2=AUSSEHEN)
    assert a["entwurf"] == (f"notizen/entwurf/{datei}" if datei else "")


# --- was der Berater hört -------------------------------------------------------------------------------------------

def test_der_berater_weiss_was_er_auf_die_antwort_tut(kiste, monkeypatch):
    """In der Ausgabe seines Aufrufs, im Hinweis danach und in der Hilfe, immer mit denselben Worten."""
    _runde(kiste)
    monkeypatch.setattr(lmsteuerung, "berater_laeuft", lambda port=None: True)
    auftrag = {"was": "zeichne", "ordner": "notizen/entwurf/1", "nr": None}
    spezialist.hilfe(kiste.wurzel, kiste.sag)
    for text in (spezialist.angenommen(auftrag, kiste.wurzel), spezialist.hinweis(auftrag, 0, 170, kiste.wurzel),
                 "\n".join(kiste.gesagt)):
        assert "nimm <Nummer>, und" in text and "nimm <Runde>/<Nummer>. " in text, "kein Wort klebt am Befehl"
        assert "**Anzahl:** 1, wenn er keine Zahl nennt" in text
        assert "(„die 2, nur dunkel“, „die 2 fürs Handy“), schreibst du genau das in notizen/entwurf/auftrag.md unter " \
               "**Vorlage:**" in text, text
        assert "dann zeichnet es andere Richtungen" in text


# --- der Strom dafür (Kit-BL-824) -----------------------------------------------------------------------------------

def _zeile(art, quelle, wh=10.0):
    return {"art": art, "quelle": quelle, "karte_wh": wh, "karte_s": 60.0, "prozessor_wh": 1.0}


def test_der_strom_der_entwuerfe_zaehlt_zu_ihrer_kaskade(tmp_path, monkeypatch):
    """Sie entstehen, bevor der Auftrag steht, und zählten zur Kaskade davor: Die war längst abgerechnet."""
    bau = [_zeile("plan", f"plans/team-kaskade-{n}-x/auftrag.md") for n in (1, 2)]
    runde, worte, fix = (_zeile("spezialist", "notizen/entwurf/1#entwuerfe"), _zeile("spezialist", "notizen/entwurf/1#worte-2"),
                         _zeile("frank", "plans/frank/hm-2.md"))
    assert strom.je_kaskade([bau[0], fix, runde, worte, bau[1], fix]) == {1: [bau[0], fix], 2: [runde, worte, bau[1], fix]}
    assert strom.je_kaskade([runde, bau[0]]) == {1: [runde, bau[0]]}, "auch vor der ersten"
    offen = strom.je_kaskade([bau[0], runde])
    assert offen == {1: [bau[0]], strom.ENTWUERFE: [runde]}
    monkeypatch.setattr(strom, "eintraege_lesen", lambda wurzel: [bau[0], bau[1], runde])
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "notizen"))
    namen = [z.split("  ")[0] for z in strom.aufstellung(tmp_path, 0.35).split("\n")[3:7]]
    assert namen == ["Kaskade 1", "Kaskade 2", "Neue Entwürfe", "Zusammen"], "sie stehen für sich, bis es eine gibt"
