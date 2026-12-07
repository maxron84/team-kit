"""Abnahme K31, Stufe 4: lauf liest die Karte über messkern.karte_name, gibt sie vergleich als viertes Argument, nennt
sie im Bericht mit dem ersten Lauf derselben Karte und schreibt sie in die Zeile des Verlaufs; ohne Namen None.
Attrappen für LM Studio, lms, nvidia-smi und Last aus der Abnahme von K27."""
import os
from pathlib import Path

import stresstest
from test_bl35_stresstest_lauf import RUHIG, wurzel  # noqa: F401

KARTE = "NVIDIA GeForce RTX 5060 Ti"


def _smi(ordner, monkeypatch):
    smi = ordner / "smi_name.py"
    smi.write_text("import sys, time\n"
                   "if '--query-gpu=name' in sys.argv:\n"
                   f"    print({KARTE!r})\n"
                   "    sys.exit(0)\n"
                   f"zeile = {RUHIG!r}\n"
                   "while True:\n"
                   "    print(zeile, flush=True)\n"
                   "    if '-l' not in sys.argv:\n"
                   "        break\n"
                   "    time.sleep(0.05)\n", encoding="utf-8")
    monkeypatch.setenv("WERKBANK_NVIDIA_SMI", str(smi))


def test_karte_im_vergleich_im_bericht_und_im_verlauf(wurzel, monkeypatch):  # noqa: F811
    _smi(wurzel, monkeypatch)
    for zeit, karte in (("a", "NVIDIA GeForce RTX 5080"), ("b", KARTE)):
        stresstest.verlauf_schreiben({"zeit": zeit, "last": stresstest.LAST_VERSION, "karte": karte,
                                      "kennzahlen": {"prozessor.rechnen": 100.0}})
    gesehen, original = [], stresstest.vergleich

    def spion(*argumente):
        gesehen.append(argumente)
        return original(*argumente)

    monkeypatch.setattr(stresstest, "vergleich", spion)
    code, meldung = stresstest.lauf(wurzel, ["prozessor"], 0.01)
    assert code == 0, meldung
    assert len(gesehen) == 1 and gesehen[0][3] == KARTE
    verlauf = stresstest.verlauf_lesen()
    assert len(verlauf) == 3 and verlauf[-1]["karte"] == KARTE
    berichte = sorted((Path(os.environ["WERKBANK_NOTIZEN"]) / "stresstest").glob("*.md"))
    text = berichte[-1].read_text(encoding="utf-8")
    assert "Maßstab: erster Lauf a" in text
    assert f"Karte: {KARTE}; Maßstab der Kartenwerte: erster Lauf dieser Karte b" in text


def test_ohne_namen_none(wurzel):  # noqa: F811
    code, _ = stresstest.lauf(wurzel, ["prozessor"], 0.01)
    assert code == 0
    assert stresstest.verlauf_lesen()[-1]["karte"] is None
