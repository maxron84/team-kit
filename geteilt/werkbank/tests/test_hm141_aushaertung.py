import lmsteuerung


def test_schluss_entladen_fehler_blockiert_nicht(tmp_path, monkeypatch):
    """HM-141: Ein Fehlschlag von entladen im Schlussbefehl darf weder das Zurueckladen
    des verdraengten Modells noch das Loeschen der Zustandsdatei verhindern."""
    zustand_pfad = lmsteuerung.zustand_pfad()
    zustand_pfad.write_text(
        '{"geladen": ["model_a"], "verdraengt": ["model_b"]}', encoding="utf-8"
    )

    entladen_aufrufe = []
    laden_aufrufe = []

    monkeypatch.setattr(lmsteuerung, "geladene_modelle", lambda lms: ["model_a"])

    def _entladen(lms, schluessel):
        entladen_aufrufe.append(schluessel)
        raise lmsteuerung.LmStudioFehler(
            f"lms unload {schluessel} endete mit 1: LM-Studio-Timeout"
        )
    monkeypatch.setattr(lmsteuerung, "entladen", _entladen)

    def _laden(lms, schluessel, leerlauf_s=None):
        laden_aufrufe.append((schluessel, leerlauf_s))
        return 1.0
    monkeypatch.setattr(lmsteuerung, "laden", _laden)

    try:
        lmsteuerung.schluss("lms")
    except lmsteuerung.LmStudioFehler:
        pass

    assert entladen_aufrufe == ["model_a"]
    assert laden_aufrufe == [("model_b", None)]
    assert not zustand_pfad.exists()
