"""Skizze H, Welle S106 (Kit-BL-729): Was der Mensch im Browser gespeichert hat, ist nach der nächsten Kaskade noch da.

DER ANLASS
    Der Mensch wünschte sich eine Einkaufsliste: „Morgen soll alles noch da sein.“ In Flutter öffnet das Kit die neue
    Fassung seit Welle S93 mit dem, was die alte gespeichert hat; im Browser prüfte das niemand. Bekommt ein Eintrag in
    der nächsten Kaskade eine Menge oder der Schlüssel einen anderen Namen, wäre die Liste leer, und jeder Test grün.

WAS HIER GEPRUEFT WIRD
    (1) Die Seitenprobe trägt mit der Fassung von vor der Kaskade etwas ein und öffnet damit die neue. Ein Fund ist es,
        wenn davon nichts mehr zu sehen ist oder die Seite abstürzt; der Test dazu ist rot und nach dem Fix grün.
    (2) Kein Fund: Die neue übernimmt die alte Form, zeigt sie nur einen Handgriff weiter, oder es gab noch keine Seite.
    (3) Lässt sich das Gespeicherte nicht lesen, sagt die Seite es, und kein Eintrag überschreibt es. In der Liste der
        Probe stand die Meldung im Code, und „Die Liste ist leer.“ löschte sie im selben Atemzug.
    (4) Im Plan zählt, was committet ist, und der Fund geht an die Stufe der Datei, die liest; nach dem Bau zählt der
        Stand vor dem Plan der Kaskade.
"""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import absturzprobe
import planer
import seitenprobe

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js fehlt")
JS = Path(seitenprobe.__file__).resolve().parent / "js"
PLAN = "plans/team-kaskade-2-menge.md"
SEITE = """<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><title>Liste</title></head><body><h1>Liste</h1>
<form id="neu" novalidate><label for="was">Einkauf</label><input id="was"><button type="submit">Hinzufügen</button></form>
{knopf}<ul id="liste"></ul><p id="meldung"></p><script type="module" src="main.js"></script></body></html>
"""
SPEICHER = """const SCHLUESSEL = "liste.posten";

export function laden() {
  return JSON.parse(localStorage.getItem(SCHLUESSEL) ?? "[]");
}

export function speichern(posten) {
  localStorage.setItem(SCHLUESSEL, JSON.stringify(posten));
}
"""
START = """import { laden, speichern } from "./daten/posten.js";

const liste = document.getElementById("liste");
let posten = laden();

function zeichne() {
  liste.replaceChildren(...posten.map((p) => {
    const zeile = document.createElement("li");
    zeile.textContent = TEXT;
    return zeile;
  }));
}

document.getElementById("neu").addEventListener("submit", (ereignis) => {
  ereignis.preventDefault();
  const was = document.getElementById("was");
  if (was.value.trim() === "") return;
  posten = [...posten, NEU];
  speichern(posten);
  was.value = "";
  zeichne();
});

zeichne();
"""
ALT = {"src/index.html": SEITE.replace("{knopf}", ""), "src/daten/posten.js": SPEICHER,
       "src/main.js": START.replace("TEXT", "p").replace("NEU", "was.value")}
# jeder Eintrag bekommt eine Menge
NEU = START.replace("NEU", "{ name: was.value, menge: 1 }")
LIEST_BEIDES = SPEICHER.replace('?? "[]");', '?? "[]")\n    .map((p) => (typeof p === "string" ? { name: p, menge: 1 } : p));')
UMBAU = {
    "anderes Feld": {"src/main.js": NEU.replace("TEXT", "`${p.menge} x ${p.name}`")},
    "Absturz": {"src/main.js": NEU.replace("TEXT", "`${p.menge.toFixed(0)} x ${p.name}`")},
    "anderer Schlüssel": {"src/daten/posten.js": SPEICHER.replace("liste.posten", "liste.einkauf"),
                          "src/main.js": NEU.replace("TEXT", "`${p.menge} x ${p.name}`")},
}
GUT = {
    "liest beides": {"src/main.js": NEU.replace("TEXT", "`${p.menge} x ${p.name}`"), "src/daten/posten.js": LIEST_BEIDES},
    "erst nach einem Druck": {
        "src/index.html": SEITE.replace("{knopf}", '<button type="button" id="alle">Alle zeigen</button>'),
        "src/main.js": ALT["src/main.js"].replace(
            "\nzeichne();\n", '\ndocument.getElementById("alle").addEventListener("click", zeichne);\n')},
    "nichts daran geändert": {"src/index.html": SEITE.replace("{knopf}", "<p>Guten Tag</p>")},
}


def _git(ort, *worte):
    return subprocess.run(["git", "-C", str(ort), "-c", "user.name=Probe", "-c", "user.email=probe@example.invalid",
                           *worte], capture_output=True, text=True, encoding="utf-8", check=True).stdout


def _schreibe(ort, dateien, satz=""):
    for name, text in dateien.items():
        (ort / name).parent.mkdir(parents=True, exist_ok=True)
        (ort / name).write_text(text, encoding="utf-8")
    if satz:
        _git(ort, "add", "-A")
        _git(ort, "commit", "-q", "-m", satz)


@pytest.fixture
def projekt(tmp_path):
    """Ein Projekt nach seiner ersten Kaskade; der Plan der zweiten liegt da."""
    ort = tmp_path / "projekt"
    ort.mkdir()
    _git(ort, "init", "-q")
    _schreibe(ort, {**ALT, "werkbank.toml": '[techstack]\nstack = "js"\n',
                    **{f"tests/{n}": (JS / n).read_text(encoding="utf-8") for n in ("jsbruecke.py", "jsbruecke.mjs")}},
              "Kaskade 1")
    _schreibe(ort, {PLAN: "# Kaskade 2\n"}, "Plan")
    return ort


def _test_dazu(ort, panne):
    """Der Exit des Tests, den das Kit zum Fund schreibt."""
    (ort / "tests/test_hm1.py").write_text(seitenprobe.reproducer(panne, "HM-1"), encoding="utf-8")
    lauf = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_hm1.py"],
                          cwd=ort, capture_output=True, text=True, encoding="utf-8", check=False)
    assert lauf.returncode in (0, 1), lauf.stdout + lauf.stderr
    return lauf.returncode


@pytest.mark.parametrize("name", UMBAU)
def test_was_vorher_da_war_ist_weg(projekt, name):
    _schreibe(projekt, UMBAU[name], "Kaskade 2")
    (p,), _ = seitenprobe.probe(projekt, PLAN)
    f = seitenprobe.fund(p)
    assert p.art == "altdaten" and p.schweregrad == "kritisch" and p.dateien[0] == "src/daten/posten.js"
    assert f["titel"] == ("index.html: Was vor dieser Kaskade gespeichert war, "
                          + ("lässt die Seite abstürzen" if name == "Absturz" else "ist danach nicht mehr zu sehen"))
    assert f["Reproschritte"][0] == ("1. Mit der Seite, wie sie vor dieser Kaskade war: „Einkauf“ ausfüllen und "
                                     "„Hinzufügen“ drücken")
    assert f["Realität"][-1] == 'Gespeichert war: liste.posten = ["Brot von gestern"]'
    assert _test_dazu(projekt, p) == 1
    _schreibe(projekt, {"src/daten/posten.js": LIEST_BEIDES})
    assert _test_dazu(projekt, p) == 0 and seitenprobe.probe(projekt, PLAN)[0] == []


@pytest.mark.parametrize("name", GUT)
def test_ein_guter_umbau_ist_kein_fund(projekt, name):
    _schreibe(projekt, GUT[name], "Kaskade 2")
    pannen, satz = seitenprobe.probe(projekt, PLAN)
    assert pannen == [] and satz.endswith("kein Fehler")


HEBT_AUF = SPEICHER.replace("""  return JSON.parse(localStorage.getItem(SCHLUESSEL) ?? "[]");
""", """  const text = localStorage.getItem(SCHLUESSEL) ?? "[]";
  try {
    return JSON.parse(text);
  } catch {
    localStorage.setItem(`${SCHLUESSEL}.defekt`, text);
    throw new Error("Die Liste ist nicht lesbar.");
  }
""")
WIRFT = HEBT_AUF.replace("    localStorage.setItem(`${SCHLUESSEL}.defekt`, text);\n", "")
FAENGT = ALT["src/main.js"].replace("let posten = laden();\n", """const meldung = document.getElementById("meldung");
let posten = [];
try {
  posten = laden();
} catch (fehler) {
  meldung.textContent = fehler.message;
}
""")
LOESCHT_DIE_MELDUNG = FAENGT.replace("function zeichne() {\n", """function zeichne() {
  meldung.textContent = posten.length === 0 ? "Die Liste ist leer." : "";
""")


@pytest.mark.parametrize("speicher, start, titel, datei, gut", [
    (HEBT_AUF, LOESCHT_DIE_MELDUNG, "sagt die Seite nichts davon", "src/main.js", {"src/main.js": FAENGT}),
    (WIRFT, FAENGT, "überschreibt der nächste Eintrag alles", "src/daten/posten.js", {"src/daten/posten.js": HEBT_AUF}),
])
def test_unlesbares_wird_gemeldet_und_aufgehoben(projekt, speicher, start, titel, datei, gut):
    _schreibe(projekt, {"src/daten/posten.js": speicher, "src/main.js": start})
    (p,), _ = seitenprobe.probe(projekt)
    f = seitenprobe.fund(p)
    assert (p.art, p.schweregrad, p.dateien[0]) == ("unlesbar", "mittel", datei)
    assert f["titel"] == f"index.html: Lässt sich das Gespeicherte nicht lesen, {titel}"
    assert f["Reproschritte"][0] == "1. Im Browser liegt unter „liste.posten“ etwas, das sich nicht lesen lässt"
    assert f["Realität"][-1] == 'Gespeichert war: liste.posten = ["Brot von gestern"'
    assert _test_dazu(projekt, p) == 1
    _schreibe(projekt, gut)
    assert _test_dazu(projekt, p) == 0 and seitenprobe.probe(projekt)[0] == []


@pytest.mark.parametrize("dateien", [
    {},  # sie stürzt davon ab: Es geht nichts verloren
    {"src/daten/posten.js": HEBT_AUF, "src/main.js": FAENGT.replace("meldung.textContent = fehler", "alert(fehler").replace(
        ".message;", ".message);")},
    # nur Text, ein Notizzettel: Er ist immer lesbar
    {"src/daten/posten.js": SPEICHER.replace("JSON.parse(localStorage.getItem(SCHLUESSEL) ?? \"[]\")",
                                             "(localStorage.getItem(SCHLUESSEL) ?? \"\").split(\"|\").filter(Boolean)")
     .replace("JSON.stringify(posten)", "posten.join(\"|\")")},
])
def test_sonst_ist_unlesbares_kein_fund(projekt, dateien):
    _schreibe(projekt, dateien)
    assert seitenprobe.probe(projekt)[0] == []


def test_ohne_eine_fassung_davor_gibt_es_nichts_zu_vergleichen(projekt, monkeypatch):
    _schreibe(projekt, UMBAU["anderes Feld"], "Kaskade 2")
    assert seitenprobe._frueher(projekt, None, 9e9) == {} == seitenprobe._frueher(projekt, "plans/keiner.md", 9e9)
    assert seitenprobe.probe(projekt)[0] == []
    monkeypatch.setattr(seitenprobe.bausteine, "fassung", lambda *_: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        seitenprobe._frueher(projekt, PLAN, 9e9)
    monkeypatch.setattr(seitenprobe.bausteine, "fassung",
                        lambda *_: (_ for _ in ()).throw(subprocess.CalledProcessError(128, "git")))
    assert seitenprobe.probe(projekt, PLAN)[0] == [], "Es hält die Probe nicht auf"


def test_schon_im_plan_geht_es_an_die_stufe_die_liest(projekt, capsys):
    texte = [f"**Umsetzung:** {d}.\n\n```javascript\n{UMBAU['anderer Schlüssel'][d]}```\n"
             for d in ("src/daten/posten.js", "src/main.js")]
    schnitt = [{"nr": 1, "neu": False, "datei": "src/daten/posten.js", "titel": "Speicher"},
               {"nr": 2, "neu": False, "datei": "src/main.js", "titel": "Start"}]
    (stelle, p), = planer._app_proben(projekt, schnitt, texte, "js")
    assert (stelle, p.art) == (0, "altdaten")
    assert "Seitenprobe: 1 Seite" in capsys.readouterr().err
    text = planer._app_fund(p)
    assert "Gespeichert war: liste.posten" in text and "Die Seite liest auch die Form von früher" in text


def test_nach_dem_bau_prueft_harry_gegen_den_stand_vor_dem_plan(projekt, monkeypatch):
    gerufen = []
    monkeypatch.setattr(seitenprobe, "probe", lambda *a, **k: gerufen.append((a, k)) or ([], "Seitenprobe: kein Fehler"))
    assert absturzprobe.harry(projekt, PLAN) == 0
    assert gerufen == [((projekt, PLAN), {})]
