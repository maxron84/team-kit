import consultant
import lmrest
import werkbank


def test_consultant_server_nicht_erreichbar_liefert_exit_4(monkeypatch):
    """HM-190: _consultant() fängt ServerNichtErreichbar und liefert Exit 4."""

    def _werfe(*args, **kwargs):
        raise lmrest.ServerNichtErreichbar("LM Studio nicht erreichbar")

    monkeypatch.setattr(consultant, "lauf", _werfe)
    try:
        ergebnis = werkbank._consultant()
    except lmrest.ServerNichtErreichbar:
        ergebnis = None
    assert ergebnis == werkbank.EXIT_LMSTUDIO
