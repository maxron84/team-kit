"""HM-207 (Rest von HM-194, Closeout K31): Den Kern hat nur _Vermittler, auch die Fehlerantwort ohne Server und
Date; starte baut die Klasse nur aus _Vermittler mit ziel und datei, ohne eigenes send_error."""
import http.client
import http.server
import threading

import consultant


def test_fehlerantwort_aus_dem_vermittler_selbst():
    klasse = type("V", (consultant._Vermittler,), {"ziel": "http://127.0.0.1:1", "datei": None})
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), klasse)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        verbindung = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=60)
        verbindung.request("POST", "/v1/chat/completions", body=b"{}",
                           headers={"Content-Type": "application/json"})
        antwort = verbindung.getresponse()
        antwort.read()
        kopf = {name.lower() for name, _ in antwort.getheaders()}
        verbindung.close()
        assert antwort.status == 502
        assert "server" not in kopf and "date" not in kopf
    finally:
        server.shutdown()
        server.server_close()


def test_starte_traegt_keinen_eigenen_kern():
    server = consultant.starte("http://127.0.0.1:1", port=0)
    try:
        assert "send_error" not in vars(server.RequestHandlerClass)
    finally:
        server.shutdown()
        server.server_close()
