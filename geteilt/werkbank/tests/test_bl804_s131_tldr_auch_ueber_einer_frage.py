"""Welle S131 (Kit-BL-804): An zwei Tagen schrieb der Owner viermal nur „TL;DR“, jedes Mal nach einer Nachricht mit 160 bis
365 Wörtern und einer Frage. Für Fragen galt die Regel im Briefing nicht; jetzt gilt sie für jede Nachricht. Vergisst der
Berater es trotzdem, hängt der Vermittler die kurze Fassung an dieselbe Nachricht; misslingt das, erinnert ihn die nächste
Anfrage einmal daran."""
import http.client
import json
import re
from pathlib import Path

import pytest

import consultant
import kurzfassung
import stand
from test_bl430_s19_berater import MIT_TEXT, _gespraech, _ziel

BRIEFING = Path(__file__).resolve().parents[3] / "bootstrap" / "consultant.md"
LANG = "**Ergebnis**\n\n" + " ".join(f"wort{i}" for i in range(130)) + "\n\n- **A** — so machen\n- **B** — anders"
KURZ = "- Die Seite steht.\n- A: so lassen, B: kürzen?"
WERKZEUGE = [{"type": "function", "function": {"name": "run_commands", "parameters": {"type": "object"}}}]


def _ereignis(**stueck):
    return b"data: " + json.dumps({"id": "chat-1", "model": "haus", **stueck}).encode("utf-8") + b"\n\n"


def _strom(text, *aufrufe):
    teile = [{"delta": {"content": text}}] + [{"delta": {"tool_calls": [
        {"index": i, "function": {"name": "run_commands", "arguments": json.dumps({"commands": [z]})}}]}}
        for i, z in enumerate(aufrufe)] + [{"delta": {}, "finish_reason": "tool_calls" if aufrufe else "stop"}]
    return (b"".join(_ereignis(choices=[x]) for x in teile) + _ereignis(choices=[], usage={"completion_tokens": 200})
            + b"data: [DONE]\n\n")


def _antwort(text, **nachricht):
    return json.dumps({"choices": [{"message": {"role": "assistant", "content": text, **nachricht}}]}).encode("utf-8")


def _bei_cline(antworten, nachrichten=None, schluessel=None, weitere=()):
    """Was Cline auf eine Anfrage bekommt, als Liste der Ereignisse, und was das Modell alles gefragt wurde; weitere
    sind Nachrichten, die Cline danach schickt."""
    ziel, klasse = _ziel(*antworten)
    vermittler = consultant.starte(f"http://127.0.0.1:{ziel.server_address[1]}", None, port=0, schluessel=schluessel,
                                   modell="anbieter/modell" if schluessel else None)
    try:
        for n, gespraech in enumerate([nachrichten or [{"role": "user", "content": "Weiter."}], *weitere]):
            koerper = json.dumps({"model": "haus", "stream": True, "stream_options": {"include_usage": True},
                                  "tools": WERKZEUGE, "messages": gespraech}).encode("utf-8")
            verbindung = http.client.HTTPConnection("127.0.0.1", vermittler.server_address[1], timeout=10)
            verbindung.request("POST", "/v1/chat/completions", body=koerper, headers={"Content-Type": "application/json"})
            roh = verbindung.getresponse().read()
            verbindung.close()
            if n == 0:
                ereignisse = [e[5:].strip() for e in roh.decode("utf-8").split("\n\n") if e.strip()]
    finally:
        for server in (vermittler, ziel):
            server.shutdown()
            server.server_close()
    return [e if e == "[DONE]" else json.loads(e) for e in ereignisse], klasse.gesehen


def _text(ereignisse):
    return "".join(w["delta"].get("content") or "" for e in ereignisse if e != "[DONE]" for w in e["choices"])


@pytest.mark.parametrize("text, fehlt", [
    (LANG, True),
    ("**TL;DR**\n\n- kurz\n\n" + LANG, False),
    ("TLDR: kurz\n\n" + LANG, False),
    ("Soll ich die Seite so bauen?\n\n- **A** — ja, so\n- **B** — nein", False),
    ("Das gibst du ein:\n\n```bash\n" + " ".join(["echo eins"] * 90) + "\n```", False),
    ("", False),
    (None, False),
])
def test_eine_lange_nachricht_ohne_kurzfassung(text, fehlt):
    assert consultant.ohne_tldr(text) is fehlt


@pytest.mark.parametrize("ausgabe", [LANG, json.dumps([{"query": "handabnahme", "result": LANG}], ensure_ascii=False)])
def test_eine_vorlage_des_kits_bleibt_wie_sie_ist(ausgabe):
    nachrichten = [{"role": "user", "content": "Weiter."}, {"role": "tool", "tool_call_id": "1", "content": ausgabe}]
    assert not consultant.ohne_tldr(LANG, nachrichten)
    assert consultant.ohne_tldr(LANG.replace("wort", "satz"), nachrichten), "was er selbst schreibt, zählt"


def test_die_kurze_fassung_haengt_an_derselben_nachricht():
    """Cline bekommt erst den Text, dann die kurze Fassung, dann das Ende; die nächste Anfrage trägt keinen Hinweis."""
    danach = [{"role": "user", "content": "A"}]
    bei_cline, gefragt = _bei_cline([_strom(LANG), _antwort("**TL;DR**\n\n" + KURZ), MIT_TEXT], weitere=[danach])
    assert _text(bei_cline) == LANG + "\n\n---\n\n**TL;DR** (vom Kit nachgereicht)\n\n" + KURZ
    assert bei_cline[-1] == "[DONE]" and bei_cline[-2]["usage"] == {"completion_tokens": 200}
    assert [w["finish_reason"] for e in bei_cline[:-2] for w in e["choices"] if w.get("finish_reason")] == ["stop"]
    assert bei_cline[-3]["choices"][0]["finish_reason"] == "stop", "das Ende kommt nach der kurzen Fassung"
    assert {e["id"] for e in bei_cline[:-1]} == {"chat-1"}
    erste, zweite, dritte = gefragt
    assert zweite["messages"] == [*erste["messages"], {"role": "assistant", "content": LANG},
                                  {"role": "user", "content": kurzfassung.BITTE}]
    gleich = ("model", "tools", "reasoning_effort")
    assert [zweite[k] for k in gleich] == [erste[k] for k in gleich], "sonst läse das Modell alles noch einmal"
    assert "stream" not in zweite and "stream_options" not in zweite
    assert dritte["messages"] == danach


@pytest.mark.parametrize("als_liste", [False, True])
def test_im_verlauf_steht_sie_fuer_das_modell_oben(als_liste):
    """Cline schickt die Nachricht mit jeder Anfrage wieder mit. Stünde die kurze Fassung dort unten, machte das Modell
    es nach; oben zeigt sie ihm, wie eine Nachricht aussehen soll. Der Zeitstempel fällt wie immer weg."""
    vorher = "`01.01. 18:05`\n\n" + LANG + f"\n\n---\n\n{kurzfassung.KOPF}\n\n" + KURZ
    verlauf = [{"role": "user", "content": "Weiter."},
               {"role": "assistant", "content": [{"type": "text", "text": vorher}] if als_liste else vorher},
               {"role": "assistant", "content": "**TL;DR**\n\n- selbst geschrieben\n\n---\n\n**TL;DR**\n\nunten"},
               {"role": "user", "content": "A"}]
    _, gefragt = _bei_cline([MIT_TEXT], nachrichten=verlauf)
    gesehen = [n["content"] for n in gefragt[0]["messages"]]
    assert gesehen[1] == f"**TL;DR**\n\n{KURZ}\n\n**Ausführlich**\n\n{LANG}"
    assert [gesehen[0], *gesehen[2:]] == [n["content"] for n in (verlauf[0], *verlauf[2:])], "sonst bleibt alles"


@pytest.mark.parametrize("misslungen", [b"", b"{}", _antwort(""), _antwort(LANG), _antwort("- Zeile\n" * 9),
                                        _antwort("", tool_calls=[{"function": {"name": "run_commands"}}])])
def test_misslingt_sie_bleibt_die_nachricht_und_der_hinweis_kommt(misslungen):
    danach = [{"role": "user", "content": "A"}]
    bei_cline, gefragt = _bei_cline([_strom(LANG), misslungen, MIT_TEXT], weitere=[danach])
    assert _text(bei_cline) == LANG and bei_cline[-1] == "[DONE]"
    assert gefragt[2]["messages"][-1]["content"] == "A\n\n" + consultant.OHNE_TLDR


@pytest.mark.parametrize("strom, zusatz", [
    (_strom(LANG, "ls"), {}),  # was er zwischen zwei Aufrufen schreibt, wartet auf keine Antwort
    (_strom("**TL;DR**\n\n- kurz\n\n" + LANG), {}),
    (_strom("Fertig."), {}),
    (_strom(LANG), {"schluessel": "sk-probe"}),  # zu OpenRouter kostet jede Anfrage
    (_strom(LANG), {"nachrichten": [{"role": "user", "content": consultant.VERDICHTUNG + "."}]}),
])
def test_sonst_fragt_niemand_ein_zweites_mal(strom, zusatz):
    bei_cline, gefragt = _bei_cline([strom], **zusatz)
    assert len(gefragt) == 1
    assert [e for e in bei_cline if e != "[DONE]"] == [json.loads(e[5:]) for e in strom.decode("utf-8").split("\n\n")
                                                       if e.strip() and "[DONE]" not in e]


def test_das_ende_mit_dem_letzten_stueck_text():
    """So schickt es vLLM: Der Text geht vorher hinaus, das Ende wartet."""
    vorn, hinten = kurzfassung.ende(_ereignis(choices=[{"index": 0, "delta": {"content": "Ende."},
                                                        "finish_reason": "stop"}]).strip())
    vorn, hinten = (json.loads(e[5:]) for e in (vorn, hinten))
    assert vorn["choices"] == [{"index": 0, "delta": {"content": "Ende."}, "finish_reason": None}]
    assert hinten["choices"] == [{"index": 0, "delta": {}, "finish_reason": "stop"}]
    assert vorn["id"] == hinten["id"] == "chat-1"


@pytest.mark.parametrize("ereignis", [
    b'data: {"choices": [{"delta": {"content": "a"}, "finish_reason": null}]}',
    b'data: {"choices": [{"delta": {}, "finish_reason": "tool_calls"}]}',
    b'data: {"choices": [{"delta": {}, "finish_reason": "length"}]}',
    b'data: {"choices": [{"delta": {"content": "\\"finish_reason\\": \\"stop\\""}, "finish_reason": null}]}',
    b'data: {"choices": [], "finish_reason": "stop"}', b'data: [DONE]', b': warte', b''])
def test_kein_anderes_ereignis_ist_das_ende(ereignis):
    assert kurzfassung.ende(ereignis) is None


@pytest.mark.parametrize("kopf", ["**TL;DR**\n\n", "TL;DR:\n", "## TL;DR\n", "**TL;DR:** ", "Kurze Fassung:\n\n", ""])
def test_eine_eigene_ueberschrift_faellt_weg(kopf):
    assert kurzfassung.fassung(_antwort(kopf + KURZ), LANG) == KURZ


@pytest.mark.parametrize("woerter, recht", [(80, True), (90, False)])
def test_sie_ist_viel_kuerzer_als_die_nachricht(woerter, recht):
    """Zu einer Nachricht mit 291 Wörtern und drei Antworten zur Wahl hatte eine gute kurze Fassung 129."""
    kurz = " ".join(["- kurz"] + ["wort"] * (woerter - 2))
    assert len(LANG.split()) == 140 and bool(kurzfassung.fassung(_antwort(kurz), LANG)) is recht


def test_ein_a_gilt_der_frage_des_beraters():
    """An der letzten Frage liest das Kit ab, ob ein A den Lauf freigibt (Kit-BL-637). Was es selbst anhängte, ist keine."""
    frage = "Wie soll es werden?\n\nA — hell\nB — dunkel"
    angehaengt = frage + f"\n\n---\n\n{kurzfassung.KOPF}\n\n- Kaskade 9 steht.\n- {stand.FRAGE}"
    nachrichten = [{"role": "user", "content": "Weiter."}, {"role": "assistant", "content": angehaengt},
                   {"role": "user", "content": "A"}]
    assert consultant.texte_davor(nachrichten, 2) == [frage]
    assert consultant.gestellte_frage([frage]) == "" and consultant.gestellte_frage([angehaengt]) == "kaskade"


@pytest.mark.parametrize("oben", ["", f"**TL;DR**\n\n- Der Plan steht.\n- {stand.FRAGE}\n\n",
                                  f"**TL;DR**\n\n- Nach Kaskade 6 kommt etwas Neues.\n- {stand.FRAGE}\n\n"])
def test_die_kaskade_steht_vor_der_letzten_frage(oben):
    """Mit der Regel steht die Frage oft zweimal da, oben im TL;DR und unten im Wortlaut."""
    text = oben + "**Ausführlich**\n\nKaskade 6 ist zu, Kaskade 7 steht.\n\n" + stand.FRAGE_BLOCK
    assert consultant.gestellte_frage([text]) == "kaskade" and consultant.kaskade_der_frage([text]) == 7


def test_die_naechste_anfrage_erinnert_ihn_einmal(monkeypatch):
    """Nur nach einer Nachricht an den Menschen: Was er zwischen zwei Aufrufen schreibt, wartet auf keine Antwort."""
    monkeypatch.setenv("WERKBANK_BERATER_DENKSTUFE", "aus")
    gesehen = _gespraech([_strom(LANG, "ls"), _strom(LANG), b"", MIT_TEXT, MIT_TEXT], ["eins", "zwei", "A", "vier"])
    assert [g["messages"][-1]["content"] for g in gesehen] == ["eins", "zwei", kurzfassung.BITTE,
                                                               "A\n\n" + consultant.OHNE_TLDR, "vier"]
    for teil in ("Wiederhole sie nicht", "entschuldige dich nicht", "auch die Frage steht darin"):
        assert teil in consultant.OHNE_TLDR, teil  # nach einem Hinweis an seinem A tippte er einmal selbst (Kit-BL-773)


@pytest.mark.skipif(not BRIEFING.is_file(), reason="consultant.md liegt nur im Kit")
def test_briefing_und_hinweis_sagen_dasselbe():
    regel = " ".join(BRIEFING.read_text(encoding="utf-8").split())
    for text in (regel, consultant.OHNE_TLDR):
        assert re.search(r"[Jj]ede Nachricht an ihn(?: beginnt)? mit \*\*TL;DR\*\*", text), text[:200]
        assert "höchstens fünf Zeilen, auch die Frage steht darin" in text and "darunter kommt **Ausführlich**" in text
