"""Skizze H, Welle S106 (Kit-BL-728): Ein Formular, in dem nichts steht, speichert nichts.

DER ANLASS
    In der zweiten Kaskade des Spiels „Zahlen raten“ (2026-12-29) trug nach dem Sieg jeder weitere Druck auf „Raten“
    denselben Sieg noch einmal in die Bestenliste ein. Das Feld war gesperrt, der Knopf nicht, und der Code fragte
    nach jedem Druck nur, ob das Spiel gewonnen ist. Jeder Abnahmetest war grün. Die Karte speicher sagte es dem
    Modell, und es schrieb es trotzdem so.

WAS HIER GEPRUEFT WIRD
    (1) Die Seitenprobe füllt ein Formular zwölfmal aus und schickt es dann leer ab. Kommt in einer gespeicherten Liste
        genau ein Eintrag dazu, der schon da stand oder in dem nichts steht, ist das ein Fund, mit einem Test für Frank.
    (2) Programme, die nichts falsch machen, bleiben ohne Fund: Das Feld ist Pflicht, das Formular ist nach dem Ende
        weg, eine Uhrzeit steht dabei, ein leerer Name bekommt eine Vorgabe, ein Brett liegt als Liste im Speicher.
    (3) Harry, Marv und die Gegenprobe erfahren, was im Speicher des Browsers stehen kann. Beide meldeten einen Absturz,
        für den jemand ihn von Hand ändert; am echten Modell verwarf die Gegenprobe danach beide und behielt den Sieg,
        der doppelt zählt.
"""
import json
import re
import shutil
import subprocess
import sys

import pytest

import seitenprobe
import sweep
from test_bl722_s105_das_kit_bedient_die_seite import WERKBANK

pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="node fehlt")

SPIEL = """let spiel = { geheim: 5, versuche: [], vorbei: false };
let ende = JSON.parse(localStorage.getItem("raten.ende") || "[]");
const feld = document.querySelector("#feld");

document.querySelector("form").addEventListener("submit", (ereignis) => {
  ereignis.preventDefault();
  const vorher = spiel;
  if (!spiel.vorbei && feld.value !== "") {
    const versuche = [...spiel.versuche, Number(feld.value)];
    spiel = { ...spiel, versuche, vorbei: versuche.length > 6 };
  }
  if (%s) {
    ende.push(spiel);
    localStorage.setItem("raten.ende", JSON.stringify(ende));
  }
  feld.value = "";
  feld.disabled = spiel.vorbei;
  document.querySelector("#stand").textContent = `${spiel.versuche.length} Versuche`;
%s});
"""
ZAHL = ('<p id="stand"></p><form novalidate><label for="feld">Zahl</label><input id="feld" type="number">'
        "<button>Raten</button></form>")
LISTE = """let liste = JSON.parse(localStorage.getItem("einkauf.liste") || "[]");

document.querySelector("form").addEventListener("submit", (ereignis) => {
  ereignis.preventDefault();
  const name = document.querySelector("#feld").value;
  %s
  localStorage.setItem("einkauf.liste", JSON.stringify(liste));
  document.querySelector("#stand").textContent = `${liste.length} Sachen`;
});
"""
TEXT = ('<p id="stand"></p><form%s><label for="feld">Was fehlt?</label><input id="feld"%s><button>Eintragen</button>'
        "</form>")


def _projekt(w, code, seite):
    for name, text in (("package.json", '{"type": "module"}\n'), ("src/main.js", code), ("src/index.html", seite)):
        (w / name).parent.mkdir(exist_ok=True)
        (w / name).write_text(text, encoding="utf-8")
    (w / "tests").mkdir()
    for name in ("jsbruecke.py", "jsbruecke.mjs"):
        shutil.copy(WERKBANK / "js" / name, w / "tests" / name)
    return w


def _probe(tmp_path, code, seite):
    w = _projekt(tmp_path, code, seite)
    return w, seitenprobe.probe(w)[0]


def _seite(rumpf):
    return (f'<!doctype html><html lang="de"><head><title>Probe</title></head><body><h1>Probe</h1>{rumpf}'
            '<script type="module" src="main.js"></script></body></html>')


# --- (1) der Fund ---------------------------------------------------------------------------------------------------

def _reproducer(w, p):
    datei = w / "tests" / "test_hm1.py"
    datei.write_text(seitenprobe.reproducer(p, "HM-1"), encoding="utf-8")
    lauf = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", str(datei)], cwd=w,
                          capture_output=True, text=True, timeout=60)
    return lauf.returncode, lauf.stdout


def test_ein_klick_nach_dem_ende_speichert_dasselbe_spiel_noch_einmal(tmp_path):
    w, pannen = _probe(tmp_path, SPIEL % ("spiel.vorbei", ""), _seite(ZAHL))
    (p,) = pannen
    f = seitenprobe.fund(p)
    assert f["titel"] == "index.html: „Raten“ speichert etwas, obwohl nichts eingetragen ist"
    assert f["Schweregrad"] == "mittel" and p.dateien[0] == "src/main.js"
    assert "12-mal „Zahl“ ausfüllen (1, 2, 3 und so weiter) und „Raten“ drücken" in f["Reproschritte"][1]
    assert "Unter „raten.ende“ sind danach 7 Einträge statt 6, der neue derselbe wie einer davor" in f["Realität"][0]
    assert any("if (spiel.vorbei && !vorher.vorbei)" in z for z in f["Erwartung"])

    code, aus = _reproducer(w, p)
    assert code == 1 and "Eingetragen war nichts" in aus
    (w / "src/main.js").write_text(SPIEL % ("spiel.vorbei && !vorher.vorbei", ""), encoding="utf-8")
    assert _reproducer(w, p)[0] == 0 and seitenprobe.probe(w)[0] == []


@pytest.mark.parametrize("eintragen", [
    "liste.push(name);",
    "liste.unshift({ id: liste.length, name, erledigt: false });",
    "liste.push({ menge: name === \"\" ? null : 1 });",
])
def test_ein_leerer_eintrag(tmp_path, eintragen):
    w, pannen = _probe(tmp_path, LISTE % eintragen, _seite(TEXT % ("", "")))
    (p,) = pannen
    assert p.art == "leer" and p.wahl == ["einkauf.liste"] and "1 Eintrag statt 0, der neue ohne Inhalt" in p.meldung
    assert len(p.griffe) == 1, "der kürzeste Weg"
    assert _reproducer(w, p)[0] == 1


def test_eine_liste_in_einem_objekt(tmp_path):
    code = LISTE.replace("JSON.stringify(liste)", "JSON.stringify({ stand: 1, sachen: { alle: liste } })").replace(
        'JSON.parse(localStorage.getItem("einkauf.liste") || "[]")', "[]")
    w, (p,) = _probe(tmp_path, code % "liste.push(name);", _seite(TEXT % ("", "")))
    assert p.wahl == ["einkauf.liste", "sachen", "alle"]
    code, aus = _reproducer(w, p)
    assert code == 1 and "Eingetragen war nichts" in aus


# --- (2) kein Fund --------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("code, rumpf", [
    (LISTE % "if (name.trim()) liste.push(name);", TEXT % ("", "")),
    (LISTE % "liste.push(name);", TEXT % ("", " required")),  # der Browser schickt es gar nicht ab
    (LISTE % "liste.push({ um: new Date().toISOString(), notiz: name });", TEXT % ("", "")),
    (LISTE % "liste.push({ um: Date.now(), notiz: name });", TEXT % ("", "")),
    (LISTE % 'liste.push(name || `Spieler ${liste.length + 1}`);', TEXT % ("", "")),  # die Vorgabe
    (LISTE % "liste = Array.from({ length: 9 }, () => null);", TEXT % ("", "")),  # ein Brett
    (LISTE % "liste.push({ art: document.querySelector(\"select\").value, notiz: name });",
     TEXT.replace("<button>", "<select><option>gut</option><option>schlecht</option></select><button>") % ("", "")),
    # nach dem Ende ist das Formular weg oder der Knopf gesperrt
    (SPIEL % ("spiel.vorbei", "  document.querySelector(\"form\").hidden = spiel.vorbei;\n"), ZAHL),
    (SPIEL % ("spiel.vorbei", "  document.querySelector(\"button\").disabled = spiel.vorbei;\n"), ZAHL),
])
def test_gute_programme_bleiben_ohne_fund(tmp_path, code, rumpf):
    assert _probe(tmp_path, code, _seite(rumpf))[1] == []


def test_was_ein_eintrag_ohne_inhalt_ist():
    leer, voll = ("", "  ", {"name": "", "erledigt": False}, {"id": 3, "menge": None}, [""], [None]), (
        "Milch", {"name": "", "um": "10:00"}, {"um": 1773568800000, "notiz": ""}, 0, 5, {"id": 3}, {}, [])
    assert [seitenprobe._ohne_inhalt(e) for e in leer] == [True] * len(leer)
    assert [seitenprobe._ohne_inhalt(e) for e in voll] == [False] * len(voll)


def test_die_bruecke_zeigt_den_speicher_dazwischen(tmp_path):
    w = _projekt(tmp_path, LISTE % "liste.push(name);", _seite(TEXT % ("", "")))
    b = seitenprobe._bruecke(w)
    tun = [("#feld", "input", "Milch"), ("button", "click")]
    lauf = b.im_seite(ereignisse=tun * 2, speicher={"einkauf.liste": "[]"}, zwischen=2)
    assert json.loads(lauf.zwischen["einkauf.liste"]) == ["Milch"]
    assert json.loads(lauf.speicher["einkauf.liste"]) == ["Milch", "Milch"]
    assert b.im_seite(ereignisse=tun, zwischen=0).zwischen == {} == b.im_seite(ereignisse=tun).zwischen
    assert re.search(r"zwischen=n", b.im_seite.__doc__)


# --- (3) Harry, Marv und die Gegenprobe -----------------------------------------------------------------------------

MIT, OHNE = 'export const laden = () => localStorage.getItem("a.b");\n', "export const zwei = () => 2;\n"


@pytest.mark.parametrize("rolle", ["harry", "marv"])
def test_die_rollen_erfahren_was_im_speicher_stehen_kann(rolle):
    mit = sweep.anfrage(rolle, "speicher.laden: liest.", [], [], "", {"src/daten/speicher.js": MIT})
    assert sweep.SPEICHER_IM_BROWSER in mit and mit.index("DER SPEICHER IM BROWSER") < mit.index("=== DATEIEN ===")
    assert "SPEICHER IM BROWSER" not in sweep.anfrage(rolle, "logik.zwei: zählt.", [], [], "", {"src/logik/a.js": OHNE})


def test_die_gegenprobe_erfaehrt_es_auch_ueber_einen_aufrufer(tmp_path):
    start = 'import { zwei } from "./logik/a.js";\nlocalStorage.setItem("a.b", String(zwei()));\n'
    w = _projekt(tmp_path, start, _seite(""))
    (w / "src/logik").mkdir()
    (w / "src/logik/a.js").write_text(OHNE, encoding="utf-8")
    text = sweep.anfrage_gegenprobe(w, "plans/team-kaskade-1-x.md", "### Ein Fund", {"src/logik/a.js": OHNE})
    assert sweep.SPEICHER_IM_BROWSER in text and text.index("DER SPEICHER IM") < text.index("=== DER FUND ===")
    (w / "src/main.js").write_text('import { zwei } from "./logik/a.js";\nzwei();\n', encoding="utf-8")
    ohne = sweep.anfrage_gegenprobe(w, "plans/team-kaskade-1-x.md", "### Ein Fund", {"src/logik/a.js": OHNE})
    assert "=== DER FUND ===" in ohne and "SPEICHER IM BROWSER" not in ohne
