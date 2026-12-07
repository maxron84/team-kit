"""Abnahme K33, Stufe 4 (Entscheid des Owners): plan_text schreibt bei aendern die Zeilen funktion aus dem Text der Stufe
(zaun_namen), nicht aus dem Schnitt; bei neu und ohne Namen keine. aushaertung nimmt den Plan an, bauauftrag liest die
Namen. Unter tmp_path."""
import aushaertung
import bauauftrag
import planer

S = chr(0x2014)
Z = "`" * 3
A = {"pfad": "plans/team-kaskade-20-x/auftrag.md", "plan": "plans/team-kaskade-20-x.md", "n": 20,
     "kopf": {"Plan": "Kaskade 20 " + S + " X", "Typ": "Bau", "Auftrag": "BL-9", "Vorbild": "keins"},
     "rumpf": "## Lage\n\nNeu."}
SCHNITT = [{"nr": 1, "titel": "Eins", "datei": "src/neu.py", "neu": True, "funktionen": [], "inhalt": "f."},
           {"nr": 2, "titel": "Zwei", "datei": "src/werkbank.py", "neu": False, "funktionen": ["_interview"],
            "inhalt": "Das Verb."}]
EINS = f"**Umsetzung:** neue Datei.\n\n{Z}python\ndef f():\n    return 1\n{Z}"
ZWEI = (f"**Umsetzung:** das Verb.\n\n{Z}python\nimport interview\n\n\ndef _parser():\n    return 1\n\n\n"
        f"def _interview():\n    return 2\n\n\ndef main():\n    return 3\n{Z}")
FOKUS = ["naht: f: liefert 1.", "bewusst: nichts"]


def test_zaun_aus_der_vorlage(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "werkbank.py").write_text("def _parser():\n    pass\n\n\ndef main():\n    pass\n",
                                                  encoding="utf-8")
    (tmp_path / "plans").mkdir()
    (tmp_path / A["plan"]).write_text(planer.plan_text(A, SCHNITT, [EINS, ZWEI], FOKUS), encoding="utf-8")
    assert aushaertung.fehler_plan(tmp_path, A["plan"]) == []
    assert bauauftrag.lies(tmp_path, A["plan"], 1).funktionen == []
    assert bauauftrag.lies(tmp_path, A["plan"], 2).funktionen == ["_parser", "_interview", "main"]


def test_ohne_namen_keine_zeile_funktion():
    nur_import = f"**Umsetzung:** nur ein import.\n\n{Z}python\nimport os\n{Z}"
    text = planer.plan_text(A, SCHNITT, [EINS, nur_import], FOKUS)
    assert f"{Z}bauauftrag\naendern: src/werkbank.py\nabnahme: tests/test_k20_stufe2.py\n{Z}" in text
