import http.client

import consultant


def test_hm194_fehlerantwort_ohne_server_date():
    """Die 502-Antwort des Vermittlers trägt keinen Server- und keinen Date-Header (HM-189)."""
    server = consultant.starte("http://127.0.0.1:1", port=0)
    try:
        verbindung = http.client.HTTPConnection("127.0.0.1", server.server_address[1])
        verbindung.request("POST", "/v1/chat/completions", body=b"{}",
                           headers={"Content-Type": "application/json"})
        antwort = verbindung.getresponse()
        antwort.read()
        kopf = {name.lower(): wert for name, wert in antwort.getheaders()}
        assert "server" not in kopf
        assert "date" not in kopf
        verbindung.close()
    finally:
        server.shutdown()
        server.server_close()
