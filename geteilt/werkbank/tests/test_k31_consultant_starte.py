"""Abnahme K31, Stufe 8: starte baut den Server aus _Vermittler mit ziel und datei, ohne eigene Kopie des Kerns;
_weiter steht im Modul genau einmal, in _Vermittler."""
import inspect

import consultant


def test_kern_steht_einmal():
    assert "def _weiter" not in inspect.getsource(consultant.starte)
    assert inspect.getsource(consultant).count("def _weiter") == 1


def test_server_nutzt_den_kern_der_klasse():
    server = consultant.starte("http://127.0.0.1:9", None, port=0)
    try:
        klasse = server.RequestHandlerClass
        assert issubclass(klasse, consultant._Vermittler)
        assert klasse._weiter is consultant._Vermittler._weiter and klasse.do_POST is consultant._Vermittler._weiter
        assert klasse.ziel == "http://127.0.0.1:9" and klasse.datei is None
    finally:
        server.shutdown()
        server.server_close()
