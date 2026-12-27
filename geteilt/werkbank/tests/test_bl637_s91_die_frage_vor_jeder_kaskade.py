"""Welle S91 (Kit-BL-637): Eine Kaskade beginnt erst nach der Antwort auf die Frage aus stand, ob der Berater fährt.

Feld N, Kaskade 4, 2026-12-27: Der Berater fragte, wie etwas gebaut werden soll, der Mensch antwortete A. Der Berater
schrieb und committete den Auftrag, stand gab ihm die Frage „Soll ich den Befehl selbst im Terminal fahren?“ wörtlich
vor, und er rief werkbank.py fahren, ohne sie zu stellen. Das Kit sah nur die letzte Eingabe, das A, und nahm es als
Freigabe für die ganze Kaskade. Der Owner: „Es ist fleißig am werkeln , aber ich glaube ich wurde als Nutzer garnicht
mehr gefragt ob ich die Kaskade automatisch durchlaufen lassen möchte.“

Geprüft: Der Ablauf im Feld fährt nicht mehr, und die Ablehnung gibt dem Berater Satz und Frage wörtlich; nach der
richtigen Frage fährt die ganze Kaskade ohne weitere; in ihr zählt sein A auf eine andere Frage wie bisher, auch nach
Strg+C, in der nächsten nicht; B, Frank-Fix, Rückfragen, Clines Werkzeug ask_question und eine Verdichtung.
"""
import json
import sys
from pathlib import Path

import pytest

import aushaertung
import consultant
import stand

WURZEL = Path(__file__).resolve().parents[3]
PLAN = "plans/team-kaskade-4-probe.md"
FRANKFIX = "python3 team/werkbank/werkbank.py frankfix" + aushaertung.ENDE["bash"]
SATZ = "Kaskade 4 — Probe: Der Auftrag steht. Als Nächstes schreibt das Modell den Plan."
WELCHE = "**Mit welcher Kaskade geht es weiter?**\n- **A** (empfohlen) — die Liste sortieren\n- **B** — etwas anderes"
WIE = "**Wie soll die Liste sortiert sein?**\n- **A** (empfohlen) — nach Datum\n- **B** — nach Name"
NUR_LINUX = pytest.mark.skipif(sys.platform == "win32", reason="fahren gibt es nur unter Linux (Kit-BL-387)")


def _mensch(text):
    """Eine Nachricht des Menschen, wie Cline 4.1.28 sie schickt."""
    return {"role": "user", "content": f'<user_input mode="act">{text}</user_input>'}


def _berater(text):
    return {"role": "assistant", "content": text}


def _werkzeug(nr, name, argumente, ergebnis):
    """Ein Aufruf des Beraters und sein Ergebnis, wie Cline sie schickt."""
    aufruf = {"id": nr, "type": "function", "function": {"name": name, "arguments": argumente}}
    return [{"role": "assistant", "content": "", "tool_calls": [aufruf]},
            {"role": "tool", "tool_call_id": nr, "content": ergebnis}]


def _stand(nr):
    """Der Berater liest stand; die Ausgabe trägt die Frage, gestellt ist sie damit nicht."""
    return _werkzeug(nr, "run_commands", '{"commands": ["python3 team/werkbank/werkbank.py stand"]}',
                     f"{stand.WAS_JETZT}{SATZ}\n{stand.SELBST}\n")


def _gefragt(nr, frage, optionen, antwort):
    """Clines Werkzeug ask_question mit der Antwort und der Nachricht des Hooks danach (im Feld gesehen)."""
    return _werkzeug(nr, "ask_question", json.dumps({"question": frage, "options": optionen}), antwort) + [
        {"role": "user", "content": '<hook_context source="ToolSuccess" tool_name="ask__question">\nThe user has '
                                    'answered the question.\n</hook_context>'}]


ANFANG = [{"role": "system", "content": "s"}, _mensch("Hallo, wo stehen wir?"), _berater(WELCHE), _mensch("A"),
          _berater(WIE), _mensch("A")]
FRAGE = [_berater("Der Auftrag steht.\n\n" + stand.FRAGE_BLOCK)]


def _fahrer(repo, monkeypatch, zeile=None, kaskade=4, plan=PLAN):
    fahrer = consultant.Fahrer(repo)
    _lage(fahrer, monkeypatch, zeile or aushaertung.befehl_plan(plan), kaskade, plan)
    return fahrer


def _lage(fahrer, monkeypatch, zeile, kaskade=4, plan=PLAN):
    lage = {"kaskade": kaskade, "plan": plan, "schritt": "Schritt 2: …", "zeile": zeile,
            "text": f"Kaskade {kaskade}: …\n{stand.WAS_JETZT}{SATZ}\n{stand.SELBST}\n"}
    monkeypatch.setattr(fahrer, "lage", lambda: lage)


def _versuch(fahrer, verlauf):
    """Der Berater ruft werkbank.py fahren am Ende dieses Verlaufs; der Lauf selbst fährt hier nicht."""
    fahrer.eingabe_merken(verlauf)
    ok, text = fahrer.annehmen()
    fahrer.laeuft, fahrer.auftrag = False, None
    return ok, text


class _Halter:
    def frei(self):
        pass

    def wieder(self, frist_s=0):
        pass


# --- der Ablauf im Feld -----------------------------------------------------------------------------------------------

@NUR_LINUX
def test_ein_a_auf_eine_andere_frage_startet_keine_kaskade(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch)
    verlauf = ANFANG + _stand("s1")
    ok, text = _versuch(fahrer, verlauf)
    assert not ok and text.startswith("Die letzte Antwort des Menschen gehört zu einer anderen Frage."), text
    assert "Ob Kaskade 4 im Terminal läuft, hat er noch nicht entschieden" in text and "Kit-BL-637" in text, text
    assert f"„{SATZ}“" in text and f"\n{stand.FRAGE_BLOCK}\n" in text, "Satz und Frage wörtlich, wie in stand"
    assert not _versuch(fahrer, verlauf + [_berater("Ich starte den Plan.")] + _stand("s2"))[0], "auch beim zweiten Mal"

    verlauf = verlauf + FRAGE + [_mensch("A")]
    ok, text = _versuch(fahrer, verlauf)
    assert ok and "Freigabe A, bis Kaskade 4 durch ist" in text, text
    for zeile in (aushaertung.befehl(PLAN), aushaertung.befehl_abschluss(PLAN),
                  aushaertung.befehl_buchen(4, "produkt")):
        _lage(fahrer, monkeypatch, zeile)
        verlauf = verlauf + _stand(f"s{len(verlauf)}")
        assert _versuch(fahrer, verlauf)[0], f"die Kaskade läuft ohne neue Frage durch: {zeile}"


@NUR_LINUX
def test_was_nur_in_der_ausgabe_von_stand_steht_hat_der_mensch_nicht_gelesen(git_repo, monkeypatch):
    verlauf = ANFANG + _stand("s1") + [_berater("Der Auftrag steht und ist committet."), _mensch("A")]
    ok, text = _versuch(_fahrer(git_repo, monkeypatch), verlauf)
    assert not ok and stand.FRAGE_BLOCK in text, text


@NUR_LINUX
def test_in_der_kaskade_zaehlt_sein_a_wie_bisher_in_der_naechsten_nicht(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch)
    verlauf = ANFANG + FRAGE + [_mensch("ja")]
    assert _versuch(fahrer, verlauf)[0]
    verlauf = verlauf + [_berater("Der Fund braucht dich. Was tun?\n- **A** — in dieser Kaskade\n- **B** — später"),
                         _mensch("A")]
    _lage(fahrer, monkeypatch, aushaertung.befehl(PLAN))
    assert _versuch(fahrer, verlauf)[0], "ein A auf eine Frage in derselben Kaskade hält sie nicht auf"
    assert _versuch(fahrer, verlauf + [_berater("Passt es so?"), _mensch("Moment noch.")]) == (
        False, consultant.OHNE_FREIGABE), "etwas anderes als A, B oder ja: Er fragt wieder"

    neu = "plans/team-kaskade-5-probe.md"
    _lage(fahrer, monkeypatch, aushaertung.befehl_plan(neu), 5, neu)
    verlauf = verlauf + [_berater("**Wie war es?**\n- **A** — passt\n- **B** — etwas stimmt nicht"), _mensch("A")]
    ok, text = _versuch(fahrer, verlauf)
    assert not ok and "Ob Kaskade 5 im Terminal läuft" in text, text
    assert _versuch(fahrer, verlauf + FRAGE + [_mensch("A")])[0]


@NUR_LINUX
def test_nach_strg_c_zaehlt_seine_neue_antwort_wie_bisher(git_repo, monkeypatch):
    """Der Owner am 2026-12-25: „Sehr gut finde ich, dass der Consultant nach meinem STRG+C automatisch eingeschaltet
    wird und entsprechend reagiert.“"""
    fahrer = _fahrer(git_repo, monkeypatch)
    verlauf = ANFANG + FRAGE + [_mensch("A")]
    assert _versuch(fahrer, verlauf)[0]
    fahrer.zu_ende.add(fahrer.eingabe)  # wie fahren nach Strg+C
    ok, text = _versuch(fahrer, verlauf + _stand("s1"))
    assert not ok and text.startswith("Der Mensch hat den letzten Lauf mit Strg+C angehalten"), text
    verlauf = verlauf + _stand("s1") + [_berater("Du hast angehalten. Wie geht es weiter?\n- **A** — weiter\n- **B** — "
                                                 "erst etwas ändern"), _mensch("A")]
    assert _versuch(fahrer, verlauf)[0], "eine Frage reicht, wie bisher"


@NUR_LINUX
def test_nach_b_braucht_der_naechste_lauf_wieder_die_frage(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch)
    verlauf = ANFANG + FRAGE + [_mensch("B")]
    ok, text = _versuch(fahrer, verlauf)
    assert ok and "Freigabe B, für diesen einen Lauf" in text, text
    assert _versuch(fahrer, verlauf + _stand("s1"))[1].startswith("Die Freigabe B galt für einen Lauf")
    verlauf = verlauf + [_berater(WIE), _mensch("A")]
    assert not _versuch(fahrer, verlauf)[0], "B hieß: Frag mich vor dem nächsten wieder"
    assert _versuch(fahrer, verlauf + FRAGE + [_mensch("B")])[0]


# --- der Frank-Fix ----------------------------------------------------------------------------------------------------

@NUR_LINUX
def test_der_frank_fix_braucht_seine_eigene_frage(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch)
    verlauf = ANFANG + FRAGE + [_mensch("A")]
    assert _versuch(fahrer, verlauf)[0]
    _lage(fahrer, monkeypatch, FRANKFIX)
    assert consultant.art_der_zeile(FRANKFIX, PLAN) == "frankfix"
    ok, text = _versuch(fahrer, verlauf + _stand("s1"))
    assert not ok and "Ob der Frank-Fix im Terminal läuft" in text and stand.FRAGE_BLOCK_FRANKFIX in text, text
    verlauf = verlauf + [_berater("**Wie war es?**\n- **A** — passt\n- **B** — etwas stimmt nicht"), _mensch("A")]
    assert not _versuch(fahrer, verlauf)[0], "das A aus der Handabnahme"
    ok, text = _versuch(fahrer, verlauf + [_berater(stand.FRAGE_BLOCK_FRANKFIX), _mensch("A")])
    assert ok and "Freigabe A, für den Frank-Fix" in text, text


@NUR_LINUX
@pytest.mark.parametrize("code, danach", [(0, False), (6, True)])
def test_ein_fertiger_frank_fix_gibt_den_naechsten_nicht_frei(git_repo, monkeypatch, code, danach):
    """Nach Exit 0 braucht der nächste Frank-Fix die Frage neu. Hielt er an, zählt die neue Antwort auf den Vorschlag
    des Beraters wie bisher."""
    zeile = f"exit {code}  # werkbank.py frankfix" + aushaertung.ENDE["bash"].replace(";", "\n", 1)
    fahrer = _fahrer(git_repo, monkeypatch, zeile)
    monkeypatch.setattr(aushaertung, "ohne_ende", lambda z: f"exit {code}")
    verlauf = ANFANG + [_berater(stand.FRAGE_BLOCK_FRANKFIX), _mensch("A")]
    fahrer.eingabe_merken(verlauf)
    assert fahrer.annehmen()[0]
    assert fahrer.ein_lauf(_Halter(), fahrer.naechster()) == code
    verlauf = verlauf + _stand("s1")
    assert not _versuch(fahrer, verlauf)[0], "mit derselben Antwort kein zweiter Frank-Fix"
    verlauf = verlauf + [_berater("Mein Vorschlag?\n- **A** — noch einmal\n- **B** — lassen"), _mensch("A")]
    assert _versuch(fahrer, verlauf)[0] is danach


# --- welche Frage der Mensch beantwortet ------------------------------------------------------------------------------

@pytest.mark.parametrize("texte, art", [
    ([stand.FRAGE_BLOCK], "kaskade"), ([stand.FRAGE_BLOCK_FRANKFIX], "frankfix"),
    (["`27.12. 14:07`\n\nSoll ich den **Plan** selbst\nim Terminal fahren?"], "kaskade"),
    ([WIE], ""), ([WELCHE], ""), ([], ""), (["Ist der Titel richtig?"], ""),
    (["- A — nach Datum\n- B — nach Name\n\nJetzt du: A oder B"], ""),
    (["Alles klar, ich warte.", stand.FRAGE_BLOCK], "kaskade"),
    (["Ist der Titel richtig?", stand.FRAGE_BLOCK], ""),
    (["Jetzt du:\nA — nach Datum\nB — nach Name", stand.FRAGE_BLOCK], ""),
    (["Alles klar, ich warte.", "Der Auftrag steht."], ""),
])
def test_es_zaehlt_die_letzte_frage_des_beraters(texte, art):
    assert consultant.gestellte_frage(texte) == art


@NUR_LINUX
def test_eine_rueckfrage_des_menschen_kostet_keine_zweite_antwort(git_repo, monkeypatch):
    verlauf = ANFANG + FRAGE + [_mensch("Was heißt das?")]
    erklaert = verlauf + [_berater("Mit A fahre ich alles bis zum Ende. Sag einfach A oder B."), _mensch("A")]
    assert _versuch(_fahrer(git_repo, monkeypatch), erklaert)[0]
    anderes = verlauf + [_berater(WIE), _mensch("A")]
    assert not _versuch(_fahrer(git_repo, monkeypatch), anderes)[0], "danach kam eine andere Frage"
    beantwortet = ANFANG + FRAGE + [_mensch("B"), _berater("Der Lauf ist durch."), _mensch("A")]
    assert not _versuch(_fahrer(git_repo, monkeypatch), beantwortet)[0], "die Frage war schon beantwortet"


@NUR_LINUX
def test_die_frage_ueber_clines_ask_question(git_repo, monkeypatch):
    """Cline hängt an die Antwort eine Nachricht eines Hooks an. Ein zweites A galt darum als das alte, und das Kit
    hätte die Antwort auf die richtige Frage nie gesehen."""
    fahrer = _fahrer(git_repo, monkeypatch)
    verlauf = ANFANG[:2] + _gefragt("q1", "Wie soll die Liste sortiert sein?", ["A — nach Datum", "B — nach Name"], "A")
    assert not _versuch(fahrer, verlauf + _stand("s1"))[0]
    verlauf = verlauf + _stand("s1") + _gefragt("q2", stand.FRAGE, [a.replace("*", "") for a in stand.ANTWORTEN], "A")
    ok, text = _versuch(fahrer, verlauf)
    assert ok and fahrer.eingabe == (len(verlauf) - 2, "A"), text
    assert _versuch(fahrer, verlauf + _stand("s2"))[0], "dieselbe Eingabe in der nächsten Anfrage"


@NUR_LINUX
def test_nach_einer_verdichtung_gilt_die_freigabe_weiter(git_repo, monkeypatch):
    fahrer = _fahrer(git_repo, monkeypatch)
    lang = ANFANG + FRAGE + [_mensch("A")] + _stand("s1")
    fahrer.eingabe_merken(lang)
    fahrer.eingabe_merken(lang + [{"role": "user", "content": consultant.VERDICHTUNG + " …"}])
    kurz = [{"role": "system", "content": "s"}, _berater("Zusammenfassung: Der Auftrag steht."), _mensch("A")]
    ok, text = _versuch(fahrer, kurz + _stand("s1"))
    assert ok, f"die Frage steht nicht mehr im Verlauf, beantwortet ist sie: {text}"


# --- was der Berater und der Mensch lesen -----------------------------------------------------------------------------

def test_stand_sagt_dass_ein_anderes_a_keine_freigabe_ist():
    assert "Sein A auf eine andere Frage, etwa wie etwas gebaut wird, ist keine Freigabe" in stand.SELBST
    assert "Fragt er zurück, erklärst du es ihm und stellst die vier Zeilen noch einmal." in stand.SELBST
    assert "Sein A auf eine andere Frage, etwa aus der Handabnahme, ist keine Freigabe" in stand.SELBST_FRANKFIX


def test_briefing_und_howto_sagen_es():
    briefing = WURZEL / "bootstrap" / "consultant.md"
    howto = WURZEL / "doku" / "howto-lokal-mit-cline.md"
    if not briefing.is_file() or not howto.is_file():
        pytest.skip("Briefing und Howto liegen hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert "Jede Kaskade und jeder Frank-Fix braucht die Frage neu" in text and "(Kit-BL-637)" in text
    how = " ".join(howto.read_text(encoding="utf-8").split())
    assert "**Jede neue Kaskade beginnt mit dieser Frage** (Welle S91)" in how
