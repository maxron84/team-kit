"""Abnahme K30, Stufe 15 (BL-37): consultant liest den Schalter mitschnitt aus werkbank.toml und macht aus Anfrage
und Antwort einen Eintrag für den Mitschnitt: die letzte Nachricht ohne environment_details, die Antwort aus dem
Strom samt Werkzeugaufrufen, ohne das Denken, alles gekürzt. Reine Funktionen und Dateien unter tmp_path."""
import json

import pytest

import consultant


def _toml(tmp_path, text):
    (tmp_path / "werkbank.toml").write_text(text, encoding="utf-8")
    return tmp_path


def test_schalter_mitschnitt(tmp_path):
    assert consultant.mitschnitt(tmp_path) is False
    assert consultant.mitschnitt(_toml(tmp_path, '[wege]\nralph = "lokal"\n')) is False
    assert consultant.mitschnitt(_toml(tmp_path, "[consultant]\nmitschnitt = true\n")) is True
    assert consultant.mitschnitt(_toml(tmp_path, "[consultant]\nmitschnitt = false\n")) is False


@pytest.mark.parametrize("text", ['[consultant]\nmitschnitt = "ja"\n', "[consultant]\nport = 1\n",
                                  "[consultant\n", "consultant = 1\n"])
def test_schalter_falsch(tmp_path, text):
    with pytest.raises(consultant.ConsultantFalsch):
        consultant.mitschnitt(_toml(tmp_path, text))


def test_frage_ist_die_letzte_nachricht():
    koerper = json.dumps({"messages": [
        {"role": "system", "content": "Du bist Cline."},
        {"role": "user", "content": [
            {"type": "text", "text": "<task>Was steht an?</task>"},
            {"type": "text", "text": "<environment_details>\nOrdner\n</environment_details>"}]},
    ]}).encode("utf-8")
    assert consultant.frage(koerper) == ("user", "<task>Was steht an?</task>")
    werkzeug = json.dumps({"messages": [{"role": "tool", "content": "x" * 5000}]}).encode("utf-8")
    rolle, text = consultant.frage(werkzeug)
    assert rolle == "tool" and text == "x" * consultant.HOECHSTENS + " ... (gekürzt)"
    assert consultant.frage(b"kein json") == ("", "") and consultant.frage(b'{"messages": []}') == ("", "")


def _zeile(delta):
    return b"data: " + json.dumps({"choices": [{"index": 0, "delta": delta}]}).encode("utf-8") + b"\n\n"


def test_antwort_aus_dem_strom():
    strom = (_zeile({"reasoning_content": "denke"}) + _zeile({"content": "Lies "}) + _zeile({"content": "das."})
             + _zeile({"tool_calls": [{"index": 0, "function": {"name": "read_file", "arguments": '{"path"'}}]})
             + _zeile({"tool_calls": [{"index": 0, "function": {"arguments": ': "a.md"}'}}]})
             + b"data: [DONE]\n\n")
    assert consultant.antwort(strom) == 'Lies das.\n[read_file] {"path": "a.md"}'
    einzeln = json.dumps({"choices": [{"message": {"content": "Fertig."}}]}).encode("utf-8")
    assert consultant.antwort(einzeln) == "Fertig."
    assert consultant.antwort(b"") == "" and consultant.antwort(b"data: kaputt\n\n") == ""


def test_eintrag():
    assert consultant.eintrag("2026-11-09T12:00:00+01:00", "user", "Frage?", "Antwort.") == (
        "## 2026-11-09T12:00:00+01:00\n\n**Mensch:** Frage?\n\n**Consultant:** Antwort.\n\n")
    assert consultant.eintrag("z", "tool", "", "") == "## z\n\n**tool:** (leer)\n\n**Consultant:** (leer)\n\n"
