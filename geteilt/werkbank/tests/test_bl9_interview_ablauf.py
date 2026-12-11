"""Abnahme K20, Stufe 5 (BL-9): interview.interview legt die Fragen an, meldet Offenes (Exit 7), schreibt die
Empfehlung vor die Zeile ## 1. und traegt den Entscheid ein (Exit 0). Formfehler schreiben nichts."""
import tomllib

import pytest

import interview


def _setze(p, *antworten):
    teile = p.read_text(encoding="utf-8").split("Antwort:\n")
    assert len(teile) == 7
    text = teile[0]
    for antwort, teil in zip(antworten, teile[1:]):
        text += "Antwort:\n" + (antwort + "\n" if antwort else "") + teil
    p.write_bytes(text.encode("utf-8"))


def test_drei_laeufe(tmp_path):
    p = tmp_path / "plans" / "techstack.md"
    code, meldung = interview.interview(tmp_path)
    assert code == 7 and "plans/techstack.md" in meldung
    assert p.read_text(encoding="utf-8") == interview.fragen()
    assert interview.interview(tmp_path) == (7, "Fragen offen: 1, 2, 3, 5 in plans/techstack.md")
    _setze(p, "Notizen ordnen", "kommandozeile", "python 3, csharp 2", "", "stark", "")
    code, meldung = interview.interview(tmp_path)
    assert code == 7 and "1. Python: 12 Punkte" in meldung and "2. C# (.NET): 6 Punkte" in meldung
    assert "Entscheid unter 6." in meldung and not (tmp_path / "werkbank.toml").exists()
    text = p.read_text(encoding="utf-8")
    assert text.startswith(interview.KOPF + "## Empfehlung\n") and "Antwort:\nNotizen ordnen\n" in text
    p.write_bytes((text + "csharp\n").encode("utf-8"))
    code, meldung = interview.interview(tmp_path)
    assert code == 0 and meldung.endswith("Für AGENTS.md, Zeile Technik: C# (.NET)")  # Kit-BL-420, Welle S15a
    toml = tomllib.loads((tmp_path / "werkbank.toml").read_text(encoding="utf-8"))
    assert toml["techstack"]["stack"] == "csharp" and "wege" not in toml  # im Kit kein Weg (Welle S5d)
    assert p.read_text(encoding="utf-8").count("## Empfehlung") == 1


def test_formfehler_schreiben_nichts(tmp_path):
    p = tmp_path / "plans" / "techstack.md"
    interview.interview(tmp_path)
    _setze(p, "A", "spiel", "python 3", "", "stark", "")
    vorher = p.read_bytes()
    with pytest.raises(interview.InterviewFalsch):
        interview.interview(tmp_path)
    assert p.read_bytes() == vorher and not (tmp_path / "werkbank.toml").exists()


@pytest.mark.parametrize("inhalt", [b"", "Antwort:\nA\n".encode(), b"# Kopf\n\n## 2. Plattform\nAntwort:\nx\n"])
def test_hm99_fehlende_zeile_ist_formfehler(tmp_path, inhalt):
    p = tmp_path / "plans" / "techstack.md"
    p.parent.mkdir()
    p.write_bytes(inhalt)
    with pytest.raises(interview.InterviewFalsch) as e:
        interview.interview(tmp_path)
    assert "## 1." in str(e.value)
    assert p.read_bytes() == inhalt and not (tmp_path / "werkbank.toml").exists()


def test_kaputte_toml_schreibt_nichts(tmp_path):
    p = tmp_path / "plans" / "techstack.md"
    interview.interview(tmp_path)
    _setze(p, "A", "daten", "python 3", "", "stark", "python")
    (tmp_path / "werkbank.toml").write_bytes(b"[wege\n")
    vorher = p.read_bytes()
    with pytest.raises(interview.InterviewFalsch):
        interview.interview(tmp_path)
    assert p.read_bytes() == vorher and (tmp_path / "werkbank.toml").read_bytes() == b"[wege\n"


def test_unlesbar_laut(tmp_path):
    p = tmp_path / "plans" / "techstack.md"
    p.parent.mkdir()
    p.write_bytes(b"\xff\xfe kaputt")
    with pytest.raises(interview.InterviewFalsch) as e:
        interview.interview(tmp_path)
    assert "plans/techstack.md" in str(e.value)
