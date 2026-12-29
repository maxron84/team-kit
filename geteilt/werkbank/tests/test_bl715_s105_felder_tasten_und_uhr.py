"""Welle S105 (Kit-BL-715): Die Brücke zu JavaScript kann, was der Mensch an einer Seite tut: schreiben, auswählen,
ankreuzen, Tasten drücken, ein Formular abschicken; dazu Zeit, Speicher und Rückfragen des Browsers.

DER ANLASS (2026-12-28)
    Ein kleines neues Projekt mit dem echten Modell, „Zahlen raten“: Die Vorlage las `eingabe.value`, wie es im Browser
    richtig ist. In der Brücke hatte ein Feld kein value, und element("input", attribute={"value": "25"}) wurde still zu
    data-attribute. Drei Minuten dachte das Modell über den roten Test nach und urteilte dann, die Vorlage solle
    getAttribute("value") lesen; im Browser steht dort nie, was der Mensch schreibt.
"""
import pytest

import abnahmetest
import bauauftrag
import planer
import test_bl576_bl577_s77a_nan_ueber_die_bruecke as s77
import wissen

pytestmark = s77.NODE
SEITE = """<!doctype html>
<html lang="de"><head><title>Zahlen raten</title></head><body>
<form id="spiel"><label for="zahl">Deine Zahl</label>
<input id="zahl" name="zahl" type="number" min="1" max="100" required><button id="raten">Raten</button>
<button id="neu" type="button">Neu spielen</button></form>
<p id="meldung"></p><ul id="liste"></ul>
<script type="module" src="main.js"></script></body></html>
"""
MAIN = """const feld = document.getElementById("zahl");
document.getElementById("spiel").addEventListener("submit", (ereignis) => {
  ereignis.preventDefault();
  const zahl = Number(feld.value);
  document.getElementById("meldung").textContent = zahl < 50 ? "Die Zahl ist größer." : "Die Zahl ist kleiner.";
  const li = document.createElement("li");
  li.textContent = String(new FormData(ereignis.target).get("zahl"));
  document.getElementById("liste").append(li);
  feld.value = "";
  feld.focus();
});
document.getElementById("neu").onclick = () => {
  document.getElementById("liste").innerHTML = "";
  document.getElementById("raten").disabled = true;
};
"""


@pytest.fixture
def b(tmp_path):
    """Die Brücke eines Projekts mit der Seite oben; js(name, code) legt ein Modul dazu."""
    bruecke = s77._bruecke(s77._js_projekt(tmp_path))
    (tmp_path / "src" / "index.html").write_text(SEITE, encoding="utf-8")
    (tmp_path / "src" / "main.js").write_text(MAIN, encoding="utf-8")
    bruecke.js = lambda code: (tmp_path / "src" / "x.js").write_text(code, encoding="utf-8") and "src/x.js"
    return bruecke


def _teil(lauf, nr):
    return lauf.dom["kinder"][nr]


# --- schreiben und abschicken ------------------------------------------------------------------------------------------

def test_schreiben_und_klicken_schickt_das_formular_ab(b):
    lauf = b.im_seite("src/index.html", ereignisse=[("#zahl", "input", "25"), ("#raten", "click"),
                                                    ("#zahl", "input", 75), ("#raten", "click")])
    assert _teil(lauf, 1)["text"] == "Die Zahl ist kleiner."
    assert [li["text"] for li in _teil(lauf, 2)["kinder"]] == ["25", "75"]
    feld = _teil(lauf, 0)["kinder"][1]
    assert feld["wert"] == "" and lauf.fokus["id"] == "zahl", "das Feld ist wieder leer und bereit"
    offen = b.im_seite("src/index.html", ereignisse=[("#zahl", "input", "25")])
    assert _teil(offen, 0)["kinder"][1]["wert"] == "25" and _teil(offen, 2)["kinder"] == []


def test_enter_im_feld_schickt_auch_ab(b):
    lauf = b.im_seite("src/index.html", ereignisse=[("#zahl", "input", "25"), ("#zahl", "keydown", "Enter")])
    assert _teil(lauf, 2)["kinder"][0]["text"] == "25"


@pytest.mark.parametrize("zahl, grund", [("", "valueMissing"), ("0", "rangeUnderflow"), ("101", "rangeOverflow"),
                                         ("2.5", "stepMismatch"), ("abc", "valueMissing")])
def test_was_der_browser_selbst_aufhaelt_kommt_nicht_an(b, zahl, grund):
    """min, max und required stehen in der Seite: Der Browser zeigt seine eigene Meldung, submit kommt nie."""
    lauf = b.im_seite("src/index.html", ereignisse=[("#zahl", "input", zahl), ("#raten", "click")])
    assert _teil(lauf, 2)["kinder"] == [] and _teil(lauf, 1)["text"] == ""
    assert lauf.konsole == [f"Der Browser schickt das Formular nicht ab und zeigt seine eigene Meldung: zahl ({grund})"]


def test_ohne_preventdefault_laedt_die_seite_neu(b, tmp_path):
    (tmp_path / "src" / "main.js").write_text(MAIN.replace("  ereignis.preventDefault();\n", ""), encoding="utf-8")
    with pytest.raises(b.JsFehler, match="SeiteNeuGeladen: .*fehlt ereignis.preventDefault"):
        b.im_seite("src/index.html", ereignisse=[("#zahl", "input", "25"), ("#raten", "click")])


def test_ein_gesperrter_knopf_tut_nichts(b):
    lauf = b.im_seite("src/index.html", ereignisse=[("#neu", "click"), ("#zahl", "input", "25"), ("#raten", "click")])
    knopf = _teil(lauf, 0)["kinder"][2]
    assert "disabled" in knopf["attribute"] and _teil(lauf, 2)["kinder"] == []


def test_die_vorlage_der_nacht_mit_dem_test_des_modells(b):
    """Wörtlich gekürzt: So schrieb das Modell den Test, und so las die Vorlage das Feld."""
    modul = b.js('export function starte(wurzel, anzeige) {\n  const eingabe = wurzel.querySelector("input");\n'
                 '  wurzel.querySelector("button[data-aktion=\'raten\']").addEventListener("click", () => {\n'
                 '    anzeige.textContent = `Geraten: ${Number(eingabe.value.trim())}`;\n    eingabe.value = "";\n  });\n}\n')
    wurzel = b.element("div", id="spiel", kinder=[b.element("input", attribute={"value": "25"}),
                                                  b.element("button", aktion="raten", text="Raten"),
                                                  b.element("span", versuche="0", text="0 Versuche")])
    lauf = b.im_dom(modul, "starte", wurzel, b.element("p", id="meldung"),
                    ereignisse=[("button[data-aktion='raten']", "click")])
    assert _teil(lauf, 1)["text"] == "Geraten: 25"
    feld, knopf, span = _teil(lauf, 0)["kinder"]
    assert feld["wert"] == "" and (knopf["text"], knopf["daten"]) == ("Raten", {"aktion": "raten"})
    assert span == {"tag": "span", "daten": {"versuche": "0"}, "text": "0 Versuche"}


# --- auswählen und ankreuzen --------------------------------------------------------------------------------------------

WAHL = """export function starte(form, raus) {
  const zeige = () => {
    raus.textContent = [form.elements.art.value, form.elements.fertig.checked, form.elements.farbe.value,
      form.querySelectorAll("input:checked").length].join(" ");
  };
  form.addEventListener("change", zeige);
  zeige();
}
"""


def _formular(b):
    e = b.element
    return e("form", id="f", kinder=[
        e("select", id="art", name="art", kinder=[e("option", value="a", text="Apfel"), e("option", value="b", text="Birne")]),
        e("label", id="l", kinder=[e("input", type="checkbox", name="fertig"), "fertig"]),
        e("input", type="radio", name="farbe", value="rot", checked=True), e("input", type="radio", name="farbe", value="blau")])


@pytest.mark.parametrize("ereignisse, text", [
    ([], "a false rot 1"), ([("#art", "change", "b")], "b false rot 1"), ([("#art", "input", "Birne")], "b false rot 1"),
    ([("#art option[value='b']", "click")], "b false rot 1"), ([("[name=fertig]", "click")], "a true rot 2"),
    ([("[name=fertig]", "change", True), ("[name=fertig]", "change", True)], "a true rot 2"),
    ([("#l", "click"), ("#l", "click")], "a false rot 1"), ([("[value=blau]", "click")], "a false blau 1")])
def test_auswahl_und_kreuze(b, ereignisse, text):
    lauf = b.im_dom(b.js(WAHL), "starte", _formular(b), b.element("p"), ereignisse=ereignisse)
    assert _teil(lauf, 1)["text"] == text
    kreuz = _teil(lauf, 0)["kinder"][1]["kinder"][0]
    assert kreuz["an"] is ("true" in text), "im Baum steht, ob es angekreuzt ist"


def test_einen_eintrag_den_es_nicht_gibt_waehlt_niemand(b):
    with pytest.raises(b.JsFehler, match="keinen Eintrag Kirsche"):
        b.im_dom(b.js(WAHL), "starte", _formular(b), b.element("p"), ereignisse=[("#art", "change", "Kirsche")])


# --- Tasten --------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("ziel", ["document", "window", "document.body"])
def test_tasten_kommen_bis_zum_fenster(b, ziel):
    modul = b.js(f'export function starte(raus) {{\n  {ziel}.addEventListener("keydown", (e) => {{\n'
                 '    raus.textContent += `${e.key}${e.ctrlKey ? "+strg" : ""} `;\n  });\n}\n')
    lauf = b.im_dom(modul, "starte", b.element("p"), ereignisse=[
        ("body", "keydown", "ArrowLeft"), ("body", "keydown", {"key": "s", "ctrlKey": True})])
    assert _teil(lauf, 0)["text"] == "ArrowLeft s+strg "


# --- die Uhr -------------------------------------------------------------------------------------------------------------

STOPPUHR = """export function starte(raus) {
  const anfang = Date.now();
  let nr = setInterval(() => { raus.textContent = `${Math.round((Date.now() - anfang) / 1000)} s`; }, 1000);
  raus.addEventListener("click", () => { clearInterval(nr); nr = null; });
}

export async function spaeter(raus) {
  await new Promise((weiter) => { setTimeout(weiter, 300); });
  raus.textContent = "da";
  return new Date().toISOString();
}

export function wartet(raus) {
  return new Promise((weiter) => { raus.addEventListener("click", () => { raus.textContent = "geklickt"; weiter(1); }); });
}
"""


def test_die_uhr_geht_erst_wenn_der_test_sie_vorstellt(b):
    """Vorher lief setInterval in echt, Node endete nie, und nach 60 s hieß es „eine Schleife, die nie endet“."""
    modul, p = b.js(STOPPUHR), b.element("p", id="uhr")
    assert _teil(b.im_dom(modul, "starte", p), 0)["text"] == ""
    assert _teil(b.im_dom(modul, "starte", p, ereignisse=[b.warte(3500)]), 0)["text"] == "3 s"
    lauf = b.im_dom(modul, "starte", p, ereignisse=[b.warte(2000), ("#uhr", "click"), b.warte(60000)])
    assert _teil(lauf, 0)["text"] == "2 s", "nach dem Anhalten bleibt sie stehen"


def test_eine_funktion_die_wartet_kommt_an(b):
    lauf = b.im_dom(b.js(STOPPUHR), "spaeter", b.element("p"), uhr="2026-12-28T10:00:00Z")
    assert _teil(lauf, 0)["text"] == "da" and lauf.wert == "2026-12-28T10:00:00.300Z"
    lauf = b.im_dom(b.js(STOPPUHR), "wartet", b.element("p"), ereignisse=[("p", "click")])
    assert _teil(lauf, 0)["text"] == "geklickt", "was auf einen Klick wartet, hält den Test nicht auf"


# --- Speicher und Rückfragen ----------------------------------------------------------------------------------------------

def test_was_im_browser_gespeichert_ist(b):
    modul = b.js('export function starte(p) {\n  const alt = JSON.parse(localStorage.getItem("liste") ?? "[]");\n'
                 '  localStorage.setItem("liste", JSON.stringify([...alt, alt.length]));\n'
                 '  p.textContent = `${alt.length}`;\n}\n')
    erster = b.im_dom(modul, "starte", b.element("p"))
    assert _teil(erster, 0)["text"] == "0" and erster.speicher == {"liste": "[0]"}
    zweiter = b.im_dom(modul, "starte", b.element("p"), speicher=erster.speicher)
    assert _teil(zweiter, 0)["text"] == "1" and zweiter.speicher == {"liste": "[0,1]"}


def test_rueckfragen_des_browsers(b):
    modul = b.js('export function starte(p) {\n  p.textContent = confirm("Wirklich löschen?") ? "weg" : "noch da";\n'
                 '  alert("fertig");\n}\n')
    assert _teil(b.im_dom(modul, "starte", b.element("p")), 0)["text"] == "weg"
    lauf = b.im_dom(modul, "starte", b.element("p"), antworten=[False])
    assert _teil(lauf, 0)["text"] == "noch da" and lauf.konsole == ["confirm: Wirklich löschen?", "alert: fertig"]


# --- was sonst zum DOM gehört ---------------------------------------------------------------------------------------------

@pytest.mark.parametrize("wahl, namen", [
    ("[aria-label='Feld 1, 2']", "b"), ("li:not(.weg)", "a c"), ("li:first-child, li:last-child", "a c"), ("li + li", "b c"),
    ("li:nth-child(2)", "b"), ("ul > li.weg", "b"), ("ul li[data-n^=c]", "c"), ("#a ~ .weg", "b"), ("*:not(ul):not(p)", "a b c")])
def test_selektoren(b, wahl, namen):
    modul = b.js('export function starte(ul, p, wahl) {\n  const [a, b, c] = ["a", "b", "c"].map((n) => {\n'
                 '    const li = document.createElement("li"); li.id = n; li.dataset.n = `${n}1`; return li;\n  });\n'
                 '  b.ariaLabel = "Feld 1, 2"; b.className = "weg";\n  const alle = document.createDocumentFragment();\n'
                 '  alle.append(a, c);\n  ul.append(alle);\n  c.before(b);\n'
                 '  return [...document.body.querySelectorAll(wahl)].map((e) => e.id).join(" ");\n}\n')
    assert b.im_dom(modul, "starte", b.element("ul"), b.element("p"), wahl).wert == namen


@pytest.mark.parametrize("wahl", ["li:hover", "li[", "..x", ">", ""])
def test_ein_selektor_den_die_bruecke_nicht_kann_ist_laut(b, wahl):
    modul = b.js("export function starte(ul, wahl) {\n  return ul.querySelector(wahl);\n}\n")
    with pytest.raises(b.JsFehler, match="SyntaxError: Selektor nicht verstanden"):
        b.im_dom(modul, "starte", b.element("ul"), wahl)


def test_ereignisse_wie_im_browser(b):
    modul = b.js('export function starte(div, knopf) {\n  div.append(knopf);\n  const log = (t) => () => console.log(t);\n'
                 '  div.addEventListener("still", log("steigt nicht auf"));\n  div.addEventListener("laut", log("steigt auf"));\n'
                 '  knopf.addEventListener("click", log("einmal"), { once: true });\n'
                 '  knopf.onclick = async () => {\n    await null;\n    knopf.dispatchEvent(new CustomEvent("still"));\n'
                 '    knopf.dispatchEvent(new CustomEvent("laut", { bubbles: true }));\n  };\n'
                 '  knopf.style.backgroundColor = "red";\n  knopf.style.setProperty("--n", 3);\n}\n')
    lauf = b.im_dom(modul, "starte", b.element("div"), b.element("button", type="button"),
                    ereignisse=[("button", "click"), ("button", "click")])
    assert lauf.konsole == ["einmal", "steigt auf", "steigt auf"]
    knopf = _teil(lauf, 0)["kinder"][0]
    assert knopf["attribute"] == {"type": "button", "style": "background-color: red; --n: 3;"}


def test_ein_fehler_nach_dem_warten_gilt_dem_code(b):
    modul = b.js('export function starte(p) {\n  p.onclick = async () => { await null; throw new RangeError("zu groß"); };\n}\n')
    with pytest.raises(b.JsFehler, match="RangeError: zu groß"):
        b.im_dom(modul, "starte", b.element("p"), ereignisse=[("p", "click")])


# --- der Aufruf des Tests ---------------------------------------------------------------------------------------------------

def test_element_nimmt_attribute_und_text(b):
    e = b.element
    assert e("input", id="zahl", type="number", min=1, required=True, disabled=False) == {"$element": {
        "tag": "input", "id": "zahl", "attribute": {"type": "number", "min": "1", "required": ""}}}
    assert e("label", for_="zahl", text="Zahl") == {"$element": {"tag": "label", "attribute": {"for": "zahl"}, "kinder": ["Zahl"]}}
    assert e("li", name="Milch", value="7") == {"$element": {"tag": "li", "daten": {"name": "Milch", "value": "7"}}}, \
        "außer an Feldern bleibt es dataset, wie bisher"


def test_die_seite_steht_auch_ohne_ihr_modul_da(b, tmp_path):
    """Die Stufe der Seite kommt vor der Stufe von main.js. Ohne module=False bleibt der Aufruf rot, bis es main.js gibt:
    Sonst wäre ein schwacher Test des Starts schon vorher grün, und der Plan ließe die Stufe weg."""
    (tmp_path / "src" / "main.js").unlink()
    assert b.im_seite("src/index.html", module=False).dom["kinder"]
    with pytest.raises(ValueError, match="src/main.js gibt es noch nicht.*im_seite.*module=False"):
        b.im_seite("src/index.html")


def test_ein_feld_steht_vorab_so_da_wie_das_dom_es_nennt(b, tmp_path):
    """Der Test der Probe schrieb element("input", id="zahl", wert="42"), weil das DOM der Brücke es so nennt; es wurde
    data-wert, und feld.value war leer."""
    (tmp_path / "src" / "feld.js").write_text(
        "export function lies(...f) { return f.map((e) => e.type === 'checkbox' ? e.checked : e.value); }\n", encoding="utf-8")
    e = b.element
    lauf = b.im_dom("src/feld.js", "lies", e("input", id="zahl", wert="42"), e("input", type="checkbox", an=True),
                    e("input", type="checkbox", an=False), e("textarea", wert="Hallo"),
                    e("select", wert="b", kinder=[e("option", value="a", text="A"), e("option", value="b", text="B")]),
                    e("select", wert="Rot", kinder=[e("option", text="Blau"), e("option", text="Rot")]))
    assert lauf.wert == ["42", True, False, "Hallo", "b", "Rot"]
    assert e("li", wert="3") == {"$element": {"tag": "li", "daten": {"wert": "3"}}}, "außer an Feldern bleibt es dataset"


@pytest.mark.parametrize("ereignisse", [["#los"], [("#los",)], [("#los", "click", 1, 2)], [(1, "click")]])
def test_was_kein_ereignis_ist_liegt_am_test(b, ereignisse):
    with pytest.raises(b.BrueckenFehler, match="das ist kein Ereignis"):
        b.im_dom("src/gitter.js", "echo", ereignisse=ereignisse)
    assert b._ereignisse(("#los", "click")) == [["#los", "click"]], "eins ohne Liste ist trotzdem klar"


def test_plan_test_und_karten_wissen_es():
    karten = s77.WERKBANK / "wissen" / "js"
    for text in (abnahmetest.AUFTRAG_TEST_JS, " ".join((karten / "tests.md").read_text(encoding="utf-8").split())):
        assert '("#zahl", "input", "25")' in text and "warte(" in text and "speicher" in text
    assert "value, checked, disabled" in planer.VORLAGE_JS and "preventDefault" in planer.VORLAGE_JS
    karte = (karten / "dom.md").read_text(encoding="utf-8")
    assert "ereignis.preventDefault()" in karte and "feld.value" in karte
    for name in ("dom", "tests"):
        assert bauauftrag.schaetze((karten / f"{name}.md").read_text(encoding="utf-8")) <= wissen.GRENZE_KARTE_TOKEN
