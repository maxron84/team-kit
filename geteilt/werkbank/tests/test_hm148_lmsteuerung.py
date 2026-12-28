"""HM-148: Ein verdrängtes, vorher geladenes Modell kommt erst bei Strg+C, nach abbruch oder beim Schlussbefehl zurück, ohne Leerlauf."""
import lmsteuerung
from modellwahl import MODELL_TURBO, MODELL_GROSS


def _attrappen(monkeypatch, geladen_liste, aufrufe):
    def geladene_atch(lms):  # Welle S96: Sitzung.modell sieht auch, wie ein Modell geladen ist
        return {name: {"type": "llm", "identifier": name, "modelKey": name} for name in geladen_liste}

    def laden_atch(lms, schluessel, leerlauf_s=None, **werte):
        aufrufe.append(["load", schluessel, *(["--ttl", str(leerlauf_s)] if leerlauf_s else [])])
        geladen_liste.append(schluessel)
        return 1.0

    def entladen_atch(lms, schluessel):
        aufrufe.append(["unload", schluessel])
        if schluessel in geladen_liste:
            geladen_liste.remove(schluessel)

    monkeypatch.setattr(lmsteuerung, "geladene", geladene_atch)
    monkeypatch.setattr(lmsteuerung, "laden", laden_atch)
    monkeypatch.setattr(lmsteuerung, "entladen", entladen_atch)
    monkeypatch.setattr(lmsteuerung, "_fenster_pruefen", lambda lms, schluessel: None)


def test_schluss_laedt_verdraengtes_zurueck_ohne_leerlauf(tmp_path, monkeypatch):
    geladen_liste = [MODELL_GROSS]
    aufrufe = []
    _attrappen(monkeypatch, geladen_liste, aufrufe)
    lmsteuerung.zustand_schreiben({"geladen": [MODELL_GROSS], "verdraengt": [MODELL_TURBO]})

    sitzung = lmsteuerung.Sitzung(lms="attrappe", erreichbar_fn=lambda url: True)
    sitzung.__enter__()
    sitzung.modell(MODELL_TURBO)
    sitzung.__exit__(None, None, None)

    # verdrängtes Modell bleibt in der Zustandsdatei
    assert MODELL_TURBO in lmsteuerung.zustand_lesen()["verdraengt"]

    lmsteuerung.schluss("attrappe")

    # nach schluss ist es geladen
    assert MODELL_TURBO in geladen_liste
    # letzter laden-Aufruf für das Modell hat keinen Leerlauf
    assert [a for a in aufrufe if a[0] == "load" and a[1] == MODELL_TURBO][-1] == ["load", MODELL_TURBO]
    # Zustandsdatei ist weg
    assert not lmsteuerung.zustand_pfad().exists()


def test_strg_c_laedt_verdraengtes_zurueck_ohne_leerlauf(tmp_path, monkeypatch):
    geladen_liste = [MODELL_GROSS]
    aufrufe = []
    _attrappen(monkeypatch, geladen_liste, aufrufe)
    lmsteuerung.zustand_schreiben({"geladen": [MODELL_GROSS], "verdraengt": [MODELL_TURBO]})

    sitzung = lmsteuerung.Sitzung(lms="attrappe", erreichbar_fn=lambda url: True)
    sitzung.__enter__()
    sitzung.modell(MODELL_TURBO)
    sitzung.__exit__(KeyboardInterrupt, KeyboardInterrupt("Strg+C"), None)

    # nach Strg+C ist es geladen
    assert MODELL_TURBO in geladen_liste
    # letzter laden-Aufruf für das Modell hat keinen Leerlauf
    assert [a for a in aufrufe if a[0] == "load" and a[1] == MODELL_TURBO][-1] == ["load", MODELL_TURBO]
