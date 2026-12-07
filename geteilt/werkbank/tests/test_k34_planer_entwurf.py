"""Abnahme K34, Stufe 4 (Entscheid des Owners): entwurf schreibt bei einem Halt eine neue Datei unter notizen/plan/ mit dem
Namen des Plans und der Zeit: Plan, Grund, Schnitt, die Texte der Stufen, die es gibt, und die fehlenden Stücke (leer
heißt keine, None heißt nicht geprüft); der Pfad steht auf stderr. In derselben Sekunde folgt -2; ist das Schreiben
nicht möglich, liefert entwurf None und meldet es. Unter tmp_path."""
import re
from types import SimpleNamespace

import planer

S = chr(0x2014)
Z = "`" * 3
AUF, ZU = chr(0x201E), chr(0x201C)
A = {"pfad": "plans/team-kaskade-20-x/auftrag.md", "plan": "plans/team-kaskade-20-x.md", "n": 20}
SCHNITT = [{"nr": 1, "titel": "Eins", "datei": "src/eins.py", "neu": True, "funktionen": [], "inhalt": "x."},
           {"nr": 2, "titel": "Zwei", "datei": "src/a.py", "neu": False, "funktionen": ["g"], "inhalt": "y."}]
EINS = f"**Umsetzung:** eins.\n\n{Z}python\nX = 1\n{Z}"
FEHLT = [f"Stufe 1: {AUF}am Prüfstand ungemessen{ZU}", f"Stufe 2: {AUF}Antwort:{ZU}"]
GRUND = f"Wortlaut nach 2 Runden nicht in den Vorlagen: Stufe 1: {AUF}am Prüfstand ungemessen{ZU}"


def test_entwurf_mit_allem(tmp_path, capsys):
    pfad = planer.entwurf(tmp_path / "notizen", A, SCHNITT, [EINS], FEHLT, GRUND)
    assert pfad.parent == tmp_path / "notizen" / "plan"
    assert re.fullmatch(r"team-kaskade-20-x-\d{8}-\d{6}\.md", pfad.name)
    assert pfad.read_text(encoding="utf-8") == (
        f"Entwurf von werkbank.py plan: plans/team-kaskade-20-x.md\nHalt: {GRUND}\n\n=== SCHNITT ===\n"
        f"## Stufe 1 {S} Eins\nneu: src/eins.py\ninhalt: x.\n## Stufe 2 {S} Zwei\naendern: src/a.py\nfunktion: g\n"
        f"inhalt: y.\n\n=== STUFEN ===\n## Stufe 1 {S} Eins\n\n{EINS}\n\n=== FEHLENDE STÜCKE ===\n"
        f"{FEHLT[0]}\n{FEHLT[1]}\n")
    assert capsys.readouterr().err == f"werkbank: plan: Entwurf: {pfad}\n"


def test_gleiche_sekunde_ohne_texte(tmp_path, monkeypatch):
    monkeypatch.setattr(planer, "time", SimpleNamespace(strftime=lambda *a: "20261113-111036"))
    erster = planer.entwurf(tmp_path, A, SCHNITT, [], None, "KeyboardInterrupt: ")
    zweiter = planer.entwurf(tmp_path, A, SCHNITT, [], [], "Fokus nach 3 Versuchen nicht in Form")
    assert erster.name == "team-kaskade-20-x-20261113-111036.md"
    assert zweiter.name == "team-kaskade-20-x-20261113-111036-2.md"
    assert erster.read_text(encoding="utf-8").endswith(
        "=== STUFEN ===\nkeine\n=== FEHLENDE STÜCKE ===\nnicht geprüft\n")
    assert zweiter.read_text(encoding="utf-8").endswith("=== FEHLENDE STÜCKE ===\nkeine\n")


def test_nicht_schreibbar(tmp_path, capsys):
    (tmp_path / "plan").write_text("eine Datei, kein Ordner", encoding="utf-8")
    assert planer.entwurf(tmp_path, A, SCHNITT, [EINS], [], "x") is None
    assert capsys.readouterr().err.startswith("werkbank: plan: Entwurf nicht geschrieben: ")
