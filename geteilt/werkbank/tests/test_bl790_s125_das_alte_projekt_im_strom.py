"""Welle S125 (Kit-BL-790): Was der Berater für das alte Projekt braucht, steht in der Aufstellung des Stroms für sich.

Der Owner am 2026-12-31 zur Aufstellung seines Projekts, das mit einem alten begann: „Hinweis, in der folgenden
Aufstellung fehlen in diesem Fall die Stromkosten für das extrahieren der legacy codebasis“. Gezählt waren sie, in den
Gesprächen; nur sagte es niemand.

Geprüft: welche Antwort dazugehört und welche nicht; der Vermittler bucht sie so, auch wenn sich zwei überschneiden; die
Aufstellung zeigt eine eigene Zeile, und bei Zeilen von früher steht ein Satz dabei.
"""
import http.server
import json
import threading
import urllib.request

import pytest

import consultant
import kitpfade
import strom
import werkbank


@pytest.fixture
def projekt(tmp_path, monkeypatch):
    """Ein Projekt, in das `legacy holen` ein altes geholt hat."""
    (tmp_path / "legacy").mkdir()
    (tmp_path / "legacy/.gitattributes").write_text(f"# {kitpfade.LEGACY_MARKE}\n* binary\n", encoding="utf-8")
    monkeypatch.setenv("WERKBANK_NOTIZEN", "notizen")
    (tmp_path / "werkbank.toml").write_text("[benchmark]\nstrompreis = 0.35\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _aufruf(name, **werte):
    return name, json.dumps(werte, ensure_ascii=False)


def _befehl(zeile):
    return _aufruf("run_commands", commands=[zeile])


def _davor(*aufrufe, ergebnis="…"):
    """Die Nachrichten einer Anfrage, deren letzte Antwort diese Aufrufe machte."""
    return [{"role": "user", "content": "Hol das alte Projekt."},
            {"role": "assistant", "tool_calls": [{"id": f"a{i}", "function": {"name": n, "arguments": a}}
                                                 for i, (n, a) in enumerate(aufrufe)]},
            *({"role": "tool", "tool_call_id": f"a{i}", "content": ergebnis} for i, _ in enumerate(aufrufe))]


HOLEN = _befehl("cd ~/neu && python3 team/werkbank/werkbank.py legacy holen ~/alt --ja")
LIEST = "cat {}/legacy/seite/index.html"


# --- welche Antwort dazugehört ----------------------------------------------------------------------------------------

@pytest.mark.parametrize("aufruf", [
    HOLEN, _befehl("python3 team/werkbank/werkbank.py legacy backlog | head -40"), _befehl("ls legacy"),
    _befehl("sed -n '1,40p' ./legacy/seite/index.html"), _befehl("git show HEAD:legacy/README.md"),
    _aufruf("read_files", files=[{"path": "legacy/seite/index.html"}]),
    _aufruf("execute_command", command='cat "legacy/seite/index.html"')])
def test_sie_sieht_dort_nach_oder_liest_was_sie_fand(projekt, aufruf):
    lage = {"aufrufe": [aufruf]}
    assert consultant.am_alten_projekt([{"role": "user", "content": "Hallo"}], lage, projekt)
    assert consultant.am_alten_projekt(_davor(aufruf), {"aufrufe": []}, projekt), "die Antwort auf das Ergebnis"


def test_ein_ganzer_pfad_gilt_auch(projekt):
    ganz = _befehl(LIEST.format(projekt.as_posix()))
    datei = _aufruf("read_files", files=[{"path": f"{projekt.as_posix()}/legacy/seite/index.html"}])
    for aufruf in (ganz, datei):
        assert consultant.am_alten_projekt([], {"aufrufe": [aufruf]}, projekt)


@pytest.mark.parametrize("aufruf", [
    _befehl("python3 team/werkbank/werkbank.py stand"), _befehl("git grep -nE 'Brot' -- ':!legacy/'"),
    _befehl("cat src/legacy.js"), _befehl("ls legacy-daten"),
    _aufruf("editor", path="plans/team-kaskade-1-x/auftrag.md", new_text="wie in legacy/seite/index.html"),
    _befehl("cat > plans/auftrag.md <<'EOF'\nwie in legacy/seite/index.html\nEOF"),
    _aufruf("ask_question", question="Hol ich legacy?", options=["A", "B"])])
def test_was_nicht_dazugehoert(projekt, aufruf):
    assert not consultant.am_alten_projekt(_davor(aufruf), {"aufrufe": [aufruf]}, projekt)


def test_danach_geht_das_gespraech_weiter(projekt):
    nachrichten = [*_davor(HOLEN), {"role": "assistant", "content": "Es liegt unter legacy/."},
                   {"role": "user", "content": "Dann bau mir eine Seite."}]
    assert not consultant.am_alten_projekt(nachrichten, {"aufrufe": []}, projekt)


def test_ein_eigener_ordner_dieses_namens_ist_kein_altes_projekt(projekt):
    (projekt / "legacy/.gitattributes").unlink()
    lage = {"aufrufe": [_befehl("cat legacy/alt.py")]}
    assert not consultant.am_alten_projekt([], lage, projekt)
    assert consultant.am_alten_projekt([], {"aufrufe": [HOLEN]}, projekt), "beim Holen ist der Ordner noch nicht da"
    assert not consultant.am_alten_projekt([], lage, None)


@pytest.mark.parametrize("nachrichten", [None, "x", [None, 3], [{"role": "assistant", "tool_calls": "x"}],
                                         [{"role": "assistant", "tool_calls": [None, {"function": None}, {}]}]])
def test_eine_kaputte_anfrage_haelt_das_gespraech_nicht_auf(projekt, nachrichten):
    assert not consultant.am_alten_projekt(nachrichten, {"aufrufe": [("run_commands", "{kaputt")]}, projekt)


# --- was der Vermittler bucht -----------------------------------------------------------------------------------------

@pytest.fixture
def karte(tmp_path_factory, monkeypatch):
    datei = tmp_path_factory.mktemp("zaehler") / "stand"
    datei.write_text("0\n0\n", encoding="utf-8")
    monkeypatch.setenv(strom.SCHALTER, str(datei))

    def weiter(wh):
        datei.write_text(f"{int(datei.read_text(encoding='utf-8').split()[0]) + wh * 3_600_000}\n0\n", encoding="utf-8")
    return weiter


class _LmStudio(http.server.BaseHTTPRequestHandler):
    karte, antworten = None, ()

    def log_message(self, *a):
        pass

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        type(self).karte(1)
        delta = type(self).antworten.pop(0)
        daten = f'data: {json.dumps({"choices": [{"delta": delta}]})}\n\ndata: [DONE]\n\n'.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(daten)))
        self.end_headers()
        self.wfile.write(daten)


def test_der_vermittler_bucht_sie_fuer_sich(projekt, karte):
    ruft = {"tool_calls": [{"index": 0, "function": {"name": HOLEN[0], "arguments": HOLEN[1]}}]}
    _LmStudio.karte, _LmStudio.antworten = staticmethod(karte), [ruft, {"content": "Es ist da."}, {"content": "Gern."}]
    dienst = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _LmStudio)
    threading.Thread(target=dienst.serve_forever, daemon=True).start()
    server = consultant.starte(f"http://127.0.0.1:{dienst.server_address[1]}", None, port=0)
    server.RequestHandlerClass.gespraech = strom.Gespraech(projekt / "notizen")
    server.RequestHandlerClass.wurzel = projekt
    fertig = [*_davor(HOLEN), {"role": "assistant", "content": "Es ist da."}, {"role": "user", "content": "Danke."}]
    try:
        for nachrichten in ([{"role": "user", "content": "Hol das alte Projekt."}], _davor(HOLEN), fertig):
            anfrage = urllib.request.Request(
                f"http://127.0.0.1:{server.server_address[1]}/v1/chat/completions",
                data=json.dumps({"messages": nachrichten, "stream": True}).encode("utf-8"),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(anfrage, timeout=10) as antwort:
                antwort.read()
    finally:
        for s in (server, dienst):
            s.shutdown()
            s.server_close()
    zeilen = strom._zeilen(projekt / "notizen/consultant" / strom.DATEINAME)
    assert [(z["art"], z["karte_wh"]) for z in zeilen] == [("legacy", 1.0), ("legacy", 1.0), ("gespraech", 1.0)]


def test_ueberschneiden_sich_zwei_zaehlt_die_eine_fuer_beide(tmp_path, karte):
    gespraech = strom.Gespraech(tmp_path)
    for altes in ((True, False), (False, False)):
        gespraech.rein()
        gespraech.rein()
        for ist in altes:
            karte(1)
            gespraech.raus(ist)
    assert [z["art"] for z in strom._zeilen(gespraech.datei)] == ["legacy", "gespraech"], "danach beginnt es von vorn"


# --- die Aufstellung --------------------------------------------------------------------------------------------------

def _antworten(projekt, *zeilen):
    ort = projekt / "notizen/consultant"
    ort.mkdir(parents=True)
    (ort / strom.DATEINAME).write_text("".join(
        json.dumps({**({"art": art} if art else {}), "karte_wh": wh, "karte_s": s, "prozessor_wh": wh / 10}) + "\n"
        for art, wh, s in zeilen), encoding="utf-8")


def test_die_aufstellung_zeigt_es_in_einer_eigenen_zeile(projekt, capsys):
    _antworten(projekt, ("legacy", 9.0, 90), ("gespraech", 60.0, 600), ("legacy", 3.0, 30))
    assert werkbank.main(["strom"]) == 0
    text = capsys.readouterr().out
    assert ("                  Zeit       Strom     Kosten\n"
            "Altes Projekt    2 min   0,016 kWh   0,6 Cent\n"
            "Gespräche       10 min   0,081 kWh   2,8 Cent\n"
            "Zusammen        12 min   0,097 kWh   3,4 Cent\n") in text
    assert "Wofür: Gespräche 2,8 Cent, Altes Projekt 0,6 Cent.\n" in text
    assert "vor Welle S125" not in text, "alles steht für sich"


@pytest.mark.parametrize("altes", [True, False])
def test_zeilen_von_frueher_stehen_bei_den_gespraechen_und_die_aufstellung_sagt_es(projekt, capsys, altes):
    if not altes:
        (projekt / "legacy/.gitattributes").unlink()
    _antworten(projekt, (None, 60.0, 600), ("gespraech", 6.0, 60))
    assert werkbank.main(["strom"]) == 0
    text = capsys.readouterr().out
    assert "Altes Projekt" not in text and "Gespräche   11 min" in text
    assert text.count("In den Gesprächen steckt auch, was der Berater vor Welle S125 für das alte Projekt brauchte; "
                      "seitdem steht es für sich.\n") == altes


def test_was_nicht_dabei_ist(projekt, capsys):
    """Ein Update fährt die Tests des Kits, rund drei Minuten; kein Befehl der Werkbank zählt es."""
    assert werkbank.main(["strom"]) == 0
    assert ("Nicht dabei: der Bildschirm, das Einrichten und die Updates des Kits, und die Zeit, in der der Rechner auf "
            "dich wartet; ") in capsys.readouterr().out
