"""Skizze H, Welle S7a: der Berater (consultant) im Kit — mit dem Vermittler, ohne Käfig.

Entscheid des Owners vor S7, wörtlich: „Ohne Käfig“ — consultant mit dem Vermittler (LM Studio, mit --entfernt
OpenRouter) zieht ein, der Käfig bleibt in `Feld H`. Übernommen ist die Fassung von `Feld H` vor dem Käfig (K42):
Clines Einstellungen liegen im echten Zuhause, und die Ansage nennt keinen Käfig.
"""
import io
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace

import consultant
import werkbank

WERKBANK = Path(__file__).resolve().parent.parent


def test_ohne_kaefig():
    assert not (WERKBANK / "kaefig.py").exists()
    quelle = (WERKBANK / "consultant.py").read_text(encoding="utf-8")
    assert "import kaefig" not in quelle and "kaefig." not in quelle
    assert consultant.CLINE == Path.home() / ".cline" / "data" / "globalState.json"


def test_die_ansage_nennt_cline_und_keinen_kaefig(tmp_path, monkeypatch):
    monkeypatch.setattr(consultant, "CLINE", tmp_path / "fehlt.json")
    server = SimpleNamespace(server_address=("127.0.0.1", 1235))
    aus = io.StringIO()
    with redirect_stdout(aus):
        consultant._ansage(server, None)
    text = aus.getvalue()
    assert "Cline: API Provider OpenAI Compatible, Base URL http://127.0.0.1:1235/v1" in text, text
    assert "Hinweis: Clines Einstellungen nicht lesbar" in text and "ohne Mitschnitt" in text, text
    assert "Käfig" not in text and "Ende mit Strg+C" in text, text


def test_die_hilfe_nennt_den_berater_ohne_kaefig():
    teil = werkbank.HILFE_ENDE.split("\n  consultant ")[1].split("\n  ")[0]
    block = werkbank.HILFE_ENDE.split("\n  consultant ")[1].split("\nDen Weg gibt das Kit")[0]
    assert teil.strip().startswith("Berater in Cline"), teil
    for wort in ("127.0.0.1:1235", "Context Window Size", "--entfernt", "Exit 1: Port belegt",
                 "Exit 4: LM Studio nicht erreichbar oder Sperre belegt", "Ohne Kaefig"):
        assert wort in block, wort
    assert "bubblewrap" not in werkbank.HILFE_ENDE and "VSCodium mit Cline laeuft unter" not in werkbank.HILFE_ENDE
