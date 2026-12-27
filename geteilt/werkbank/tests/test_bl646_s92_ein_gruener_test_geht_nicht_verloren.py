"""Skizze H, Welle S92 (Kit-BL-646): Lief zu einem Fund schon ein guter Test und war grün, sagt es die Begründung auch
dann, wenn erst der letzte Versuch an etwas anderem scheitert.

DER ANLASS
    In der Generalprobe für Flutter meldete Harry einen Fehler, den es nicht gab. Der Testschreiber schrieb zwei
    richtige Tests, den einen über die Funktion, den anderen über die App; der Gegenleser ließ beide gelten, und beide
    waren grün: Der Code tat, was die Erwartung verlangt. Der dritte Versuch scheiterte am Gegenleser, und nur sein
    Einwand stand in der Notiz. fakten nannte die Vermutung darum „ungeprüft, nicht widerlegt“ (Kit-BL-551): Der Berater
    sollte ihre Schritte ausprobieren und den Menschen fragen, ob Frank sie behebt.

WAS HIER GEPRUEFT WIRD
    (1) Ein grüner Test vor dem letzten Versuch steht in der Begründung, und fakten liest daraus: Er lief.
    (2) War kein Test grün, bleibt die Vermutung ungeprüft; war es der letzte, steht der Satz nur einmal da.
"""
import pytest

import abnahmetest
import bausteine
import fakten
import frank
from test_bl25_frank_rot_an_pruefung import GRUEN, SAMMELFEHLER, SELBST, ZIEL, _anlegen, projekt  # noqa: F401

EINWAND = 'fehlt: "5." Kein assert prüft die Erwartung'


def _testschreiber(monkeypatch, tests, letzter=None):
    """Der Testschreiber als Attrappe: Er gibt der Prüfung nacheinander tests; letzter ist der Grund eines Versuchs,
    der gar nicht erst lief (sonst gilt der Grund des letzten Tests)."""
    def schreibe(wurzel, plan, stufe, pruefen=None, **_):
        gruende = [pruefen(t) for t in tests]
        return {"code": 6, "geschrieben": [], "uebersprungen": [], "fehler": [letzter] if letzter else gruende[-1]}
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", schreibe)


def _notiz(meldung):
    return f"# Vermutung Harry lokal: Punkt 8\n\nGrund: kein roter Test (Code 6): {meldung}\n\n## Punkt\n\nx\n"


@pytest.mark.parametrize("tests, letzter, ungeprueft", [
    ([GRUEN], EINWAND, False),
    ([GRUEN, SELBST, GRUEN], EINWAND, False),
    ([SELBST, GRUEN], None, False),
    ([GRUEN, SELBST], None, False),
    ([SELBST, SAMMELFEHLER], EINWAND, True),
    ([], EINWAND, True),
])
def test_ein_gruener_test_steht_in_der_begruendung(projekt, monkeypatch, tests, letzter, ungeprueft):  # noqa: F811
    _testschreiber(monkeypatch, tests, letzter)
    code, meldung = _anlegen(projekt)
    assert code == 6 and meldung.startswith("HM-7: kein Test geschrieben (Code 6): ")
    assert (letzter or "") in meldung, "der Grund des letzten Versuchs bleibt"
    assert meldung.count(f"{frank.GRUEN} (Code 0)") == (not ungeprueft), meldung
    assert fakten.ungeprueft(_notiz(meldung)) is ungeprueft
    assert not (projekt / ZIEL).exists() and bausteine.unsauber(projekt) == [], "der Baum ist wie vorher"
