import pytest

import lmrest
from attrappe_server import (
    FEHLER_BILD_URL,
    FEHLER_CONTENT_TYP,
    Attrappe,
    echte_stuecke,
    stueck,
)

PNG = b"\x89PNG\r\n\x1a\n" + b"x" * 8


def _auftrag(attrappe, **kw):
    return lmrest.auftrag(attrappe.url, "attrappe", "Beschreibe das.", **kw)


def test_echter_strom_liefert_antwort_ohne_denken():
    with Attrappe() as a:
        e = _auftrag(a)
    roh = b"".join(echte_stuecke()).decode()
    assert "reasoning_content" in roh
    assert e.text
    assert "The user asks" not in e.text
    assert e.stopgrund == "stop"
    assert e.prompt_token == 53
    assert e.ausgabe_token == 180
    assert e.denk_token == 92
    assert e.einlesen_s >= 0 and e.erzeugen_s >= 0


def test_denkstuecke_sind_nicht_in_der_antwort():
    import json

    denken = "".join(
        json.loads(t[6:])["choices"][0]["delta"].get("reasoning_content", "")
        for t in echte_stuecke()
        if t.startswith(b"data: {") and json.loads(t[6:])["choices"]
    )
    assert denken
    with Attrappe() as a:
        e = _auftrag(a)
    assert denken not in e.text
    assert denken[:40] not in e.text


def test_koerper_enthaelt_alle_felder(tmp_path):
    bild = tmp_path / "a.jpg"
    bild.write_bytes(PNG)
    with Attrappe() as a:
        _auftrag(a, bilder=[bild], max_tokens=77, denkstufe="medium")
    k = a.anfragen[0]["koerper"]
    assert a.anfragen[0]["pfad"] == "/v1/chat/completions"
    assert k["stream"] is True
    assert k["stream_options"] == {"include_usage": True}
    assert k["max_tokens"] == 77
    assert k["reasoning_effort"] == "medium"
    teile = k["messages"][0]["content"]
    assert k["messages"][0]["role"] == "user"
    assert teile[0] == {"type": "text", "text": "Beschreibe das."}
    assert teile[1]["type"] == "image_url"
    assert teile[1]["image_url"]["url"].startswith("data:image/jpeg;base64,")


@pytest.mark.parametrize(
    "name,mime",
    [
        ("a.png", "image/png"),
        ("a.jpg", "image/jpeg"),
        ("a.JPEG", "image/jpeg"),
        ("a.gif", "image/gif"),
    ],
)
def test_mime_typ_nach_endung(name, mime):
    assert lmrest.mime_typ(name) == mime


def test_unbekannte_bildendung_wird_abgelehnt():
    with pytest.raises(ValueError):
        lmrest.mime_typ("a.bmp")


def test_think_block_in_der_antwort_wird_entfernt():
    stuecke = [
        stueck({"content": "<think>geheim"}),
        stueck({"content": " ueberlegt</think>Das "}),
        stueck({"content": "Ergebnis."}),
        stueck({}, finish="stop"),
        stueck(usage={"prompt_tokens": 1, "completion_tokens": 2}),
        b"data: [DONE]\n\n",
    ]
    with Attrappe("eigen", stuecke=stuecke) as a:
        e = _auftrag(a)
    assert e.text == "Das Ergebnis."
    assert e.denk_token == 0


def test_server_nicht_erreichbar():
    with Attrappe() as a:
        url = a.url
    with pytest.raises(lmrest.ServerNichtErreichbar):
        lmrest.auftrag(url, "m", "x")


@pytest.mark.parametrize(
    "status,text",
    [(400, FEHLER_CONTENT_TYP), (400, FEHLER_BILD_URL), (500, "kaputt")],
)
def test_http_fehler_mit_fehlertext(status, text):
    with Attrappe("http", status=status, text=text) as a:
        with pytest.raises(lmrest.AntwortUnbrauchbar) as ex:
            _auftrag(a)
    assert str(status) in str(ex.value)
    assert text in str(ex.value)


def test_abgeschnitten_bei_length():
    with Attrappe("length") as a:
        with pytest.raises(lmrest.AntwortUnbrauchbar, match="abgeschnitten"):
            _auftrag(a)


def test_strom_ohne_done():
    with Attrappe("ohne_done") as a:
        with pytest.raises(lmrest.AntwortUnbrauchbar, match="DONE"):
            _auftrag(a)


def test_abbruch_mitten_im_strom():
    with Attrappe("abbruch") as a:
        with pytest.raises(lmrest.AntwortUnbrauchbar):
            _auftrag(a)


def test_pause_ohne_neues_stueck():
    with Attrappe("pause") as a:
        with pytest.raises(lmrest.AntwortUnbrauchbar, match="ohne neues Stueck"):
            _auftrag(a, pause_s=0.5)


def test_leere_antwort():
    stuecke = [
        stueck({"reasoning_content": "nur Denken"}),
        stueck({}, finish="stop"),
        b"data: [DONE]\n\n",
    ]
    with Attrappe("eigen", stuecke=stuecke) as a:
        with pytest.raises(lmrest.AntwortUnbrauchbar, match="leere Antwort"):
            _auftrag(a)
