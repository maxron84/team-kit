"""Reproducer HM-171: stresstest lage schreibt die Lage zweimal auf stdout."""
import stresstest


def test_lage_allein_schreibt_nichts_auf_stdout(monkeypatch, capsys, tmp_path):
    """Bei lage allein liefert lauf die Lage samt HWiNFO-Protokoll als Meldung und schreibt nichts auf stdout;
    die Zeile „Lage vor der Last" steht nur, wenn eine Phase mit Last folgt."""
    monkeypatch.setattr(stresstest.lmsteuerung, "_sperre_nehmen", lambda pfad: object())
    monkeypatch.setattr(stresstest.lmsteuerung, "_sperre_geben", lambda s: None)
    monkeypatch.setattr(stresstest.messkern, "WINDOWS", False)
    monkeypatch.setattr(stresstest.messkern, "einmal", lambda: {"speicher": 100, "speicher_gesamt": 8000})

    code, meldung = stresstest.lauf(str(tmp_path), ["lage"])

    out, _ = capsys.readouterr()
    assert out == ""
    assert "HWiNFO-Protokoll" in meldung
    assert "Lage vor der Last" not in meldung
