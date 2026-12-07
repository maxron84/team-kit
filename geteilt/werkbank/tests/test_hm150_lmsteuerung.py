import re

import lmsteuerung


def test_schluss_entladen_scheitert_modell_fehlt_und_docstring(tmp_path, monkeypatch):
    """HM-150: Scheitert das Entladen, fehlt das Modell in der ersten Liste; der Docstring
    dokumentiert das Verhalten."""
    zustand_pfad = lmsteuerung.zustand_pfad()
    zustand_pfad.write_text(
        '{"geladen": ["model_a"], "verdraengt": []}', encoding="utf-8"
    )

    monkeypatch.setattr(lmsteuerung, "geladene_modelle", lambda lms: ["model_a"])

    def _entladen(lms, schluessel):
        raise lmsteuerung.LmStudioFehler(
            f"lms unload {schluessel} endete mit 1: LM-Studio-Timeout"
        )
    monkeypatch.setattr(lmsteuerung, "entladen", _entladen)

    monkeypatch.setattr(lmsteuerung, "laden", lambda lms, schluessel, leerlauf_s=None: 1.0)

    entladen, zurueck = lmsteuerung.schluss("lms")

    assert (entladen, zurueck) == ([], [])
    assert not zustand_pfad.exists()
    doc = re.sub(r"\s+", " ", lmsteuerung.schluss.__doc__)
    assert "Scheitert das Entladen, steht es auf stderr, und das Modell fehlt in der ersten Liste." in doc
