"""Skizze H, Welle S7d: die Zahlen in „Für Menschen“ — Entscheid des Owners vor S7d, wörtlich „Zahlen prüfen
(Recommended)“.

In der zweiten Probe an K44 nannte das Modell in `abschluss --lokal` die Bauschritte „zwanzigundeinhalb Sekunden“;
die Antworten sagten 27,5, und die Prüfung kannte nur die Form. Jetzt muss jede Zahl in Ziffern in den Antworten 1 bis
5 stehen (gerundet auf ihre Nachkommastellen darf sie sein), und eine Zahl über zwölf steht in Ziffern — nur die lässt
sich prüfen. Passt eine nicht, bekommt das Modell den Fehler im nächsten Versuch; nach drei bleibt der Abschnitt offen.
Für den Berater gilt dasselbe, wenn er „Für Menschen“ als Antwort 6 schreibt. Ohne Modell: die Server-Attrappe.
"""
import json
import os
import subprocess
import sys

import abschluss
import fakten
from attrappe_server import Attrappe, stueck
from modellwahl import MODELL_TURBO
from test_kit_s5c_architekt import GUT, LMS, PLAN, WERKBANK, _kaskade, _schreibe

BELEGE = abschluss.belege_der_antworten({
    1: "Letzte volle Suite: 2484 passed, 12 skipped in 54.85s (06.12. 21:23).",
    2: "Stufe 1: 1 von 5 Versuchen, 7,5 s Werkbank. Stufe 2: 1 von 5 Versuchen, 20,0 s Werkbank. Summe: 27,5 s. "
       "Kosten wie im Ledger: architekt 24,3185 USD (abo).",
    3: "Fix 4397539: 1 von 5, 9,0 s.",
    4: "Ohne Auslieferung.",
    5: "Nichts bleibt offen."})
AUS_DER_PROBE = ("Die Bauschritte insgesamt dauerten zwanzigundeinhalb Sekunden an Maschinenzeit, und die einzige "
                 "Rolle, die über ein Abo abgerechnet wird, kostete rund vierundzwanzig Dollar.")
FALSCH = ("Die Frage war, ob die Probe gebaut werden kann. Das Programm hat sie in 20,5 Sekunden gebaut. "
          "Gekostet hat es nichts.")


def test_eine_zahl_ueber_zwoelf_in_worten_ist_ein_fehler():
    assert abschluss.zahlenfehler(AUS_DER_PROBE, BELEGE) == [
        "Zahl über zwölf in Worten: zwanzigundeinhalb, in Ziffern schreiben",
        "Zahl über zwölf in Worten: vierundzwanzig, in Ziffern schreiben"]
    # Bis zwölf darf eine Zahl ein Wort sein; „einzige“ und „Jahrhundert“ sind keine.
    assert abschluss.zahlenfehler("Zwei Stufen, neun Sekunden, zwölf Tests, die einzige Rolle seit einem "
                                  "Jahrhundert.", BELEGE) == []


def test_eine_zahl_muss_in_den_antworten_stehen():
    assert abschluss.zahlenfehler("Die Bauschritte dauerten 20,5 Sekunden.", BELEGE) == [
        "Zahl 20,5 steht nicht in den Antworten 1 bis 5"]
    assert abschluss.zahlenfehler("Die Bauschritte dauerten 27,5 Sekunden, die Suite hatte 2484 Tests.", BELEGE) == []


def test_gerundet_darf_sie_sein():
    for satz in ("Rund 24 Dollar.", "24,32 Dollar.", "Die Suite brauchte 54,9 Sekunden.", "In 9 Sekunden.",
                 "Mit 2.484 Tests."):
        assert abschluss.zahlenfehler(satz, BELEGE) == [], satz
    assert abschluss.zahlenfehler("24,4 Dollar.", BELEGE) == ["Zahl 24,4 steht nicht in den Antworten 1 bis 5"]


def test_die_vorgabe_verlangt_ziffern_aus_den_antworten():
    assert "Zahlen bis zwölf als Wort, größere in Ziffern" in abschluss.AUFTRAG_MENSCHEN
    assert "jede Zahl so, wie sie in den Antworten steht" in abschluss.AUFTRAG_MENSCHEN


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}), b"data: [DONE]\n\n"]


def _text(anfrage):
    return anfrage["koerper"]["messages"][0]["content"][0]["text"]


def test_menschen_bekommt_die_falsche_zahl_im_naechsten_versuch():
    anfrage = abschluss.auftrag_menschen("Thema", "Auftrag", "| T |", BELEGE)
    with Attrappe("drehbuch", drehbuch=[_strom(FALSCH), _strom(GUT)]) as a:
        erg = abschluss.menschen(a.url, MODELL_TURBO, anfrage, belege=BELEGE)
        anfragen = list(a.anfragen)
    assert (erg["text"], erg["versuche"]) == (GUT, 2)
    assert _text(anfragen[1]) == abschluss.wiederholung_menschen(
        anfrage, FALSCH, ["Zahl 20,5 steht nicht in den Antworten 1 bis 5"])


def test_abschluss_lokal_prueft_die_zahlen_gegen_die_antworten(git_repo, tmp_path):
    """Durchs Programm, gegen die Attrappe von LM Studio: Der erste Text nennt 20,5 Sekunden, die Antworten tragen die
    Zahl nicht; der zweite Versuch bekommt den Fehler, und ins Doc kommt der zweite Text."""
    _kaskade(git_repo)
    text = abschluss.fragen(10, "Probe fuer den Abschluss", lokal=True, kit=("keine", ""))
    _schreibe(git_repo, "plans/kaskade-10-abschluss-fragen.md", text.replace("Antwort:\n", "Antwort:\nja\n"))
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    with Attrappe("drehbuch", drehbuch=[_strom(FALSCH), _strom(GUT)]) as a:
        env.update(WERKBANK_URL=a.url, WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand))
        r = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "abschluss", PLAN, "--lokal"],
                           cwd=git_repo, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        anfragen = list(a.anfragen)
    assert r.returncode == 0, r.stdout + r.stderr
    assert len(anfragen) == 2 and "Zahl 20,5 steht nicht in den Antworten 1 bis 5" in _text(anfragen[1])
    doc = (git_repo / "plans" / "kaskade-10-abschluss.md").read_text(encoding="utf-8")
    assert "## 0. Für Menschen\n\n" + GUT + "\n\n" in doc, doc[:600]


def test_nach_drei_versuchen_nennt_abschluss_den_weg_fuer_den_berater(git_repo, tmp_path):
    _kaskade(git_repo)
    text = abschluss.fragen(10, "Probe fuer den Abschluss", lokal=True, kit=("keine", ""))
    _schreibe(git_repo, "plans/kaskade-10-abschluss-fragen.md", text.replace("Antwort:\n", "Antwort:\nja\n"))
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    with Attrappe("drehbuch", drehbuch=[_strom(FALSCH)] * 3) as a:
        env.update(WERKBANK_URL=a.url, WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand))
        r = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "abschluss", PLAN, "--lokal"],
                           cwd=git_repo, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 6, r.stdout + r.stderr
    assert "nach 3 Versuchen nicht in Form: Zahl 20,5 steht nicht in den Antworten 1 bis 5" in r.stderr, r.stderr
    assert f"werkbank.py fakten {PLAN} 6" in r.stderr, r.stderr
    assert not (git_repo / "plans" / "kaskade-10-abschluss.md").exists()


def test_fakten_prueft_antwort_6_des_beraters_ebenso(git_repo, capsys):
    _kaskade(git_repo)
    teile = abschluss.fragen(10, "Probe fuer den Abschluss", lokal=False, kit=("keine", "")).split("Antwort:\n")
    inhalte = ["ja", "Stufe 1: 1 von 5, 7,5 s.", "ja", "ja", "ja", FALSCH]
    assert len(teile) == 7
    text = teile[0] + "".join(f"Antwort:\n{inhalt}\n" + teil for inhalt, teil in zip(inhalte, teile[1:]))
    _schreibe(git_repo, "plans/kaskade-10-abschluss-fragen.md", text)
    assert fakten.main([PLAN], git_repo) == 0
    aus = capsys.readouterr().out
    assert "Antwort 6 Formfehler: Zahl 20,5 steht nicht in den Antworten 1 bis 5" in aus, aus
