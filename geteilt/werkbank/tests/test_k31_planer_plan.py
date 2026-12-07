"""Abnahme K31, Stufe 17: plan_text setzt einen Plan zusammen, den aushaertung annimmt: Kopf mit Stufen, RALPH_CAP und
Budget, der Rumpf des Auftrags, je Stufe Text und Zaun bauauftrag (funktion nur bei aendern, abnahme nach
abnahme_pfad), der Fokus im Zaun fokus."""
import abschluss
import aushaertung
import bauauftrag
import planer

S = chr(0x2014)
Z = "`" * 3
A = {"pfad": "plans/team-kaskade-20-x/auftrag.md", "plan": "plans/team-kaskade-20-x.md", "n": 20,
     "kopf": {"Plan": "Kaskade 20 " + S + " X", "Typ": "Bau", "Auftrag": "BL-9", "Vorbild": "keins"},
     "rumpf": "## Lage\n\nNeu."}
SCHNITT = [{"nr": 1, "titel": "Eins", "datei": "src/neu.py", "neu": True, "funktionen": ["f"], "inhalt": "f."},
           {"nr": 2, "titel": "Zwei", "datei": "src/werkbank.py", "neu": False, "funktionen": ["main"],
            "inhalt": "main."}]
TEXTE = [f"**Umsetzung:** neue Datei.\n\n{Z}python\ndef f():\n    return 1\n{Z}",
         f"**Umsetzung:** main ganz ersetzen.\n\n{Z}python\ndef main():\n    return 2\n{Z}"]


def test_abnahme_pfad():
    assert planer.abnahme_pfad(20, 3) == "tests/test_k20_stufe3.py"


def test_plan_den_aushaertung_annimmt(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "werkbank.py").write_text("def main():\n    pass\n", encoding="utf-8")
    text = planer.plan_text(A, SCHNITT, TEXTE, ["naht: f: liefert 1.", "bewusst: nichts"])
    (tmp_path / "plans").mkdir()
    (tmp_path / A["plan"]).write_text(text, encoding="utf-8")
    kopf = abschluss.kopf(text)
    assert kopf["Plan"] == "Kaskade 20 " + S + " X" and kopf["Stufen"] == "1" + chr(0x2013) + "2"
    assert kopf["RALPH_CAP"] == "2" and kopf["BUDGET_EMPFEHLUNG_USD"] == "0" and kopf["Vorbild"] == "keins"
    assert aushaertung.fehler_plan(tmp_path, A["plan"]) == []
    eins, zwei = bauauftrag.lies(tmp_path, A["plan"], 1), bauauftrag.lies(tmp_path, A["plan"], 2)
    assert eins.neu == ["src/neu.py"] and eins.funktionen == []
    assert zwei.aendern == ["src/werkbank.py"] and zwei.funktionen == ["main"]
    assert [x.ziel for x in zwei.abnahme] == ["tests/test_k20_stufe2.py"]
    assert "(1) f: liefert 1." in aushaertung.fokus(tmp_path, A["plan"])
    assert "## Lage\n\nNeu.\n" in text and "## Annahmen\n" in text
