"""Abnahme K20, Stufe 6 (BL-9): `werkbank.py interview` arbeitet im aktuellen Ordner: Fragen angelegt Exit 7,
Formfehler Exit 3, Entscheid eingetragen Exit 0, nicht schreibbar Exit 1; die Meldung steht auf stdout."""
import interview
import werkbank


def _datei(tmp_path, *antworten):
    teile = interview.fragen().split("Antwort:\n")
    text = teile[0]
    for antwort, teil in zip(antworten, teile[1:]):
        text += "Antwort:\n" + (antwort + "\n" if antwort else "") + teil
    (tmp_path / "plans").mkdir()
    (tmp_path / "plans" / "techstack.md").write_bytes(text.encode("utf-8"))


def test_fragen_angelegt_exit_7(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    assert werkbank.main(["interview"]) == 7
    assert "plans/techstack.md" in capsys.readouterr().out
    assert (tmp_path / "plans" / "techstack.md").read_text(encoding="utf-8") == interview.fragen()


def test_formfehler_exit_3(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    _datei(tmp_path, "A", "spiel", "python 3", "", "stark", "")
    assert werkbank.main(["interview"]) == 3
    assert "werkbank: interview: 2. Zielplattform" in capsys.readouterr().err


def test_entscheid_exit_0(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    _datei(tmp_path, "A", "daten", "python 2", "", "mittel", "python")
    assert werkbank.main(["interview"]) == 0
    assert "Für AGENTS.md, Zeile Technik: Python" in capsys.readouterr().out  # Kit-BL-420, Welle S15a
    assert "[techstack]" in (tmp_path / "werkbank.toml").read_text(encoding="utf-8")


def test_nicht_schreibbar_exit_1(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)

    def gesperrt(wurzel):
        raise PermissionError("gesperrt")

    monkeypatch.setattr(interview, "interview", gesperrt)
    assert werkbank.main(["interview"]) == 1
    assert "werkbank: interview: nicht schreibbar" in capsys.readouterr().err
