import socket

from consultant import starte


def test_hm201_chunked_abgerissen(tmp_path, monkeypatch):
    """Ein abgerissener chunked-Rumpf (leere Zeile vor erster Chunk-Größe) liefert eine HTTP-Antwort,
    keine ungefangene Ausnahme."""
    server = starte("http://127.0.0.1:9/kein-lm-studio-im-test", None, port=0)
    port = server.server_address[1]
    try:
        sock = socket.create_connection(("127.0.0.1", port), timeout=5)
        sock.sendall(
            b"POST /v1/chat/completions HTTP/1.1\r\n"
            b"Host: 127.0.0.1\r\n"
            b"Transfer-Encoding: chunked\r\n"
            b"\r\n"
            b"\r\n"
        )
        sock.settimeout(5)
        try:
            roh = sock.recv(4096)
        except (ConnectionResetError, OSError):
            roh = b""
        assert roh.startswith(b"HTTP/"), f"Keine HTTP-Antwort erhalten, Handler gestürzt: {roh!r}"
    finally:
        server.shutdown()
        server.server_close()
