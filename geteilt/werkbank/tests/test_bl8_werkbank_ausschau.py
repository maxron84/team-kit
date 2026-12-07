"""Abnahme K18, Stufe 8 (BL-8): `werkbank.py ausschau` schreibt den Bericht nach <WERKBANK_NOTIZEN>/ausschau/
und nennt ihn; [ausschau] falsch ist Exit 3, eine Quelle weg Exit 4, Notizordner im Eingang Exit 2. Ohne Netz."""
import ausschau
import werkbank


def _leer(url):
    return {"data": []} if url == ausschau.OPENROUTER else []


def _start(monkeypatch, tmp_path, hol, notizen=None):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("WERKBANK_RAW", str(tmp_path / "raw"))
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(notizen or tmp_path / "notizen"))
    monkeypatch.setattr(ausschau, "holen", hol)
    return werkbank.main(["ausschau"])


def test_bericht_geschrieben(monkeypatch, tmp_path, capsys):
    assert _start(monkeypatch, tmp_path, _leer) == 0
    aus = capsys.readouterr().out
    assert aus.startswith("Ausschau: 0 neue Modelle, Bericht: ")
    berichte = list((tmp_path / "notizen" / "ausschau").glob("ausschau-*.md"))
    assert len(berichte) == 1 and str(berichte[0]) in aus


def test_exit_3_bei_falscher_tabelle(monkeypatch, tmp_path, capsys):
    (tmp_path / "werkbank.toml").write_text("[ausschau]\ntage = 0\n", encoding="utf-8")
    assert _start(monkeypatch, tmp_path, _leer) == 3
    assert "werkbank: ausschau: werkbank.toml" in capsys.readouterr().err


def test_exit_4_ohne_netz(monkeypatch, tmp_path, capsys):
    def weg(url):
        raise ausschau.AusschauWeg(f"{url}: nicht erreichbar")

    assert _start(monkeypatch, tmp_path, weg) == 4
    assert "werkbank: ausschau: https://huggingface.co/api/models" in capsys.readouterr().err
    assert not (tmp_path / "notizen" / "ausschau").exists()


def test_exit_2_notizen_im_eingang(monkeypatch, tmp_path):
    assert _start(monkeypatch, tmp_path, _leer, tmp_path / "raw" / "notizen") == 2
    assert not (tmp_path / "raw").exists()
