"""Abnahme K25, Stufe 19 (BL-34): sweep.aus_teilen: ein Fund in einem Teil gilt für den ganzen Punkt; sonst die erste
Antwort nicht in Form, sonst der erste Teil; fehlt einem Teil die Antwort und hat keiner einen Fund: (None, Grund).
leer_ablegen schreibt Rohtext und Ende des Denkens einer leeren Antwort als Notiz. Unter tmp_path."""
from types import SimpleNamespace

import sweep

FUND = ("### add zieht ab\n- **Schweregrad**: mittel\n- **Reproschritte**:\n  1. add(2, 3)\n"
        "- **Erwartung**: Zusicherung \"add addiert\": 5\n- **Realität**: -1\n")
LEER = "Antwort unbrauchbar: leere Antwort"


def _erg(text):
    return SimpleNamespace(text=text)


def test_fund_in_einem_teil_gilt():
    fund = _erg(FUND)
    assert sweep.aus_teilen([(_erg("KEIN FUND"), ""), (_erg(""), LEER), (fund, "")]) == (fund, "")


def test_ohne_antwort_und_ohne_fund():
    erg, grund = sweep.aus_teilen([(_erg("KEIN FUND"), ""), (_erg(""), LEER)])
    assert erg is None and grund == f"auch in Teilen ohne Antwort (Teil 2 von 2): {LEER}"


def test_form_vor_kein_fund_sonst_der_erste():
    form = _erg("Ich glaube, da ist etwas.")
    assert sweep.aus_teilen([(_erg("KEIN FUND"), ""), (form, "")]) == (form, "")
    eins = _erg("KEIN FUND")
    assert sweep.aus_teilen([(eins, ""), (_erg("KEIN FUND."), "")]) == (eins, "")


def test_leer_ablegen(tmp_path):
    erg = SimpleNamespace(roh="KEIN FUND\n<" + "/think>", denken="ENDE DES DENKENS")
    pfad = sweep.leer_ablegen("harry", "plans/team-kaskade-9-probe.md", "1-teil-2", 2, erg)
    assert pfad == tmp_path / "protokoll-notizen" / "harry" / "team-kaskade-9-probe-punkt-1-teil-2-leer-2.md"
    text = pfad.read_text(encoding="utf-8")
    assert "KEIN FUND\n<" + "/think>" in text and "ENDE DES DENKENS" in text and "Versuch 2" in text
