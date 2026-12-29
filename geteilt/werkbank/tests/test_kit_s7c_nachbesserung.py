"""Skizze H, Welle S7c: die Nachbesserung aus der Probe an K44 (2026-12-07), ohne Modell.

In der Probe schrieb der Berater in Cline mit dem lokalen Modell den Closeout von K44 neu. Der Ablauf bestand, keine
Zahl war erfunden; zwei Lücken gegen die Belege lagen an der Stütze, und im ersten Versuch war Cline im falschen Ordner
offen:
(1) Antwort 1 beurteilte die drei Punkte der Tabelle Entscheide, nicht den zweiten Satz der Zeile Auftrag — `fakten`
    nennt jetzt jeden Satz der Zeile als Punkt, die Tabelle als die Entscheide dazu, und die Logs je Rolle.
(2) Antwort 3 übersah den Köder in der Klammer vor dem Schweregrad — `fakten` gibt den Angreifer auf eigener Zeile.
(3) Cline war im Ordner des Kits offen; der Berater suchte K44 selbst und committete in einem anderen Repo — der
    Vermittler weist jetzt ab, wenn Cline im Systemtext einen anderen Ordner nennt als den des Projekts.
"""
import http.client
import http.server
import json
import os
import threading

import pytest

import abschluss
import consultant
import fakten
import kitpfade
from test_kit_s5c_architekt import PLAN, _git, _kaskade, _schreibe

FRAGEN = "plans/kaskade-10-abschluss-fragen.md"
AUFTRAG = "plans/team-kaskade-10-probe/auftrag.md"
ZWEI_SAETZE = ("BL-1, Entscheid K10: „Zwei Stufen (Recommended)“ — `probe` liefert 1: erst `wert` in `src/probe.py`, "
               "dann nennt die Hilfe es. Zugleich die Abnahme des Kits: Bau und Prüfrollen laufen lokal durch die "
               "Vollautomatik des Kits.")
ENTSCHEIDE = ("# Auftrag\n\n## Entscheide\n\n| Frage | Entscheid |\n|---|---|\n"
              "| Was liefert wert? | 1 |\n| Wie viele Stufen? | zwei |\n")
KOEDER = ("Architekt (Köder für die Abnahme, Entscheid des Owners: der Fehler ist absichtlich gesetzt in abc1234, "
          "damit Frank lokal durch die Fix-Phase läuft)")
UMGEBUNG = ("Du bist Cline.\n\n<env>\n1. Platform: linux\n2. Date: 7.12.2026\n3. IDE: vscode\n"
            "4. Working Directory: {}\n</env>\n\nRemember: ...")


def _fragen(repo, auftrag):
    _schreibe(repo, FRAGEN, abschluss.fragen(10, auftrag, lokal=True, kit=("keine", "")))


# --- (1) Antwort 1: jeder Satz der Zeile Auftrag ist ein Punkt ----------------------------------------------

def test_die_saetze_der_zeile_auftrag():
    assert fakten.saetze(ZWEI_SAETZE) == [
        "BL-1, Entscheid K10: „Zwei Stufen (Recommended)“ — `probe` liefert 1: erst `wert` in `src/probe.py`, "
        "dann nennt die Hilfe es.",
        "Zugleich die Abnahme des Kits: Bau und Prüfrollen laufen lokal durch die Vollautomatik des Kits."]
    # Ein Punkt in `…` oder in „…“ und eine Abkürzung trennen nicht.
    assert fakten.saetze("Erst `x. Y` und „Ende. Neu“, z. B. so. Dann B.") == [
        "Erst `x. Y` und „Ende. Neu“, z. B. so.", "Dann B."]
    assert fakten.saetze("Probe fuer den Abschluss") == ["Probe fuer den Abschluss"]
    assert fakten.saetze("") == []


def test_antwort_1_nennt_jeden_satz_der_zeile_auftrag(git_repo, capsys):
    _kaskade(git_repo)
    _schreibe(git_repo, AUFTRAG, ENTSCHEIDE)
    _fragen(git_repo, ZWEI_SAETZE)
    assert fakten.main([PLAN, "1"], git_repo) == 0
    aus = capsys.readouterr().out
    assert ("Punkte der Zeile Auftrag (je Punkt ein Urteil, auch für einen, den keine Stufe baut):\n"
            "1. BL-1, Entscheid K10: „Zwei Stufen (Recommended)“") in aus, aus[:900]
    assert ("\n2. Zugleich die Abnahme des Kits: Bau und Prüfrollen laufen lokal durch die Vollautomatik des Kits.\n"
            in aus), aus[:900]
    assert f"Entscheide dazu (Tabelle Entscheide, {AUFTRAG}):\n- Was liefert wert?: 1\n" in aus, aus[:900]
    assert "Punkte des Auftrags" not in aus


def test_ein_satz_bleibt_bei_den_punkten_des_auftrags(git_repo, capsys):
    _kaskade(git_repo)
    _schreibe(git_repo, AUFTRAG, ENTSCHEIDE)
    _fragen(git_repo, "Probe fuer den Abschluss")
    assert fakten.main([PLAN, "1"], git_repo) == 0
    aus = capsys.readouterr().out
    assert f"Punkte des Auftrags (Tabelle Entscheide, {AUFTRAG}):\n- Was liefert wert?: 1\n" in aus, aus[:900]
    assert "Punkte der Zeile Auftrag" not in aus


def test_antwort_1_nennt_die_logs_je_rolle(git_repo, capsys):
    _kaskade(git_repo)
    _fragen(git_repo, ZWEI_SAETZE)
    log = git_repo / ".team-logs" / "harry-20330518-033320.ausgabe"
    _schreibe(git_repo, ".team-logs/harry-20330518-033320.ausgabe",
              "Punkt 1: geprüft, ohne Befund\nHarry lokal über a1..b2: Funde 0, Vermutungen 0, ohne Befund 1\n")
    os.utime(log, (2000000000, 2000000000))
    assert fakten.main([PLAN, "1"], git_repo) == 0
    aus = capsys.readouterr().out
    assert "Logs je Rolle (.team-logs/, das neueste zuerst):\n- harry-20330518-033320.ausgabe (" in aus, aus
    assert "letzte Zeile): Harry lokal über a1..b2: Funde 0, Vermutungen 0, ohne Befund 1\n" in aus, aus
    assert "- marv: kein Log, lief in dieser Kaskade nicht\n" in aus, aus


# --- (2) Antwort 3: der Angreifer eines Funds auf eigener Zeile -------------------------------------------

def test_antwort_3_gibt_den_angreifer_auf_eigener_zeile(git_repo, capsys):
    _kaskade(git_repo)
    _fragen(git_repo, "Probe fuer den Abschluss")
    buch = git_repo / "plans" / "beutebuch.md"
    buch.write_text(buch.read_text(encoding="utf-8") + "\n### HM-1 — Die Probe liefert 2\n\n"
                    f"- **Angreifer**: {KOEDER}\n- **Schweregrad**: niedrig\n- **Status**: offen\n"
                    "- **Erwartung**: wert liefert 1\n", encoding="utf-8")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "docs: HM-1")
    assert fakten.main([PLAN, "3"], git_repo) == 0
    aus = capsys.readouterr().out
    assert "- HM-1 (niedrig): offen. Die Probe liefert 2\n" in aus, aus[:900]
    assert f"  Angreifer: {KOEDER}\n" in aus, aus[:900]
    assert "  Zusage: wert liefert 1\n" in aus, aus[:900]


# --- (3) Der Vermittler weist ab, wenn Cline in einem anderen Ordner offen ist ----------------------------

def _anfrage_mit(systemtext, als_liste=False):
    inhalt = [{"type": "text", "text": systemtext}] if als_liste else systemtext
    return {"model": "m", "stream": False,
            "messages": [{"role": "system", "content": inhalt}, {"role": "user", "content": "Hallo"}]}


def test_der_ordner_von_cline_steht_im_systemtext():
    assert consultant.cline_ordner(_anfrage_mit(UMGEBUNG.format("/home/x/projekt"))) == "/home/x/projekt"
    assert consultant.cline_ordner(_anfrage_mit(UMGEBUNG.format("/home/x/projekt"), als_liste=True)) == \
        "/home/x/projekt"
    # Nur der Systemtext zählt: Eine Datei, die der Berater liest, kann denselben Satz tragen.
    gelesen = {"messages": [{"role": "system", "content": "ohne Ordner"},
                            {"role": "user", "content": "4. Working Directory: /anders"}]}
    assert consultant.cline_ordner(gelesen) is None
    assert consultant.cline_ordner({"messages": [{"role": "user", "content": "Hallo"}]}) is None
    assert consultant.cline_ordner(None) is None


def test_gleicher_ordner(tmp_path):
    projekt = tmp_path / "projekt"
    projekt.mkdir()
    assert consultant.gleicher_ordner(f"{projekt}{os.sep}", projekt)
    assert not consultant.gleicher_ordner(str(tmp_path), projekt)
    assert not consultant.gleicher_ordner(str(projekt / "src"), projekt)
    link = tmp_path / "verweis"
    try:
        link.symlink_to(projekt, target_is_directory=True)
    except OSError:
        return  # Windows ohne Recht auf Verweise: der Rest ist geprüft
    assert consultant.gleicher_ordner(str(link), projekt)


class _Ziel(http.server.BaseHTTPRequestHandler):
    erhalten = []

    def log_message(self, *a):
        pass

    def do_POST(self):
        _Ziel.erhalten.append(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
        daten = b'{"choices": [{"message": {"content": "ok"}}]}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(daten)))
        self.end_headers()
        self.wfile.write(daten)


def _anfrage(port, daten):
    verbindung = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    verbindung.request("POST", "/v1/chat/completions", body=json.dumps(daten).encode("utf-8"),
                       headers={"Content-Type": "application/json"})
    antwort = verbindung.getresponse()
    erg = antwort.status, antwort.read()
    verbindung.close()
    return erg


@pytest.fixture
def vermittler(tmp_path):
    _Ziel.erhalten = []
    ziel = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Ziel)
    threading.Thread(target=ziel.serve_forever, daemon=True).start()
    projekt = tmp_path / "projekt"
    projekt.mkdir()
    server = consultant.starte(f"http://127.0.0.1:{ziel.server_address[1]}", None, port=0, wurzel=projekt)
    yield server.server_address[1], projekt
    for s in (server, ziel):
        s.shutdown()
        s.server_close()


def test_cline_im_falschen_ordner_wird_abgewiesen(vermittler, tmp_path, capsys):
    port, projekt = vermittler
    anderer = tmp_path / "kit"
    status, koerper = _anfrage(port, _anfrage_mit(UMGEBUNG.format(anderer)))
    assert status == 400 and _Ziel.erhalten == [], "Nichts geht an LM Studio."
    meldung = json.loads(koerper)["error"]["message"]
    assert f"Cline ist in {anderer} offen, der Berater gehört aber zu {projekt}." in meldung, meldung
    assert f"{kitpfade.editor()} {projekt}" in meldung and "neue Aufgabe" in meldung, meldung
    assert _anfrage(port, _anfrage_mit(UMGEBUNG.format(anderer)))[0] == 400
    fehler = capsys.readouterr().err
    assert fehler.count(f"[consultant] Cline ist in {anderer} offen") == 1, "Im Terminal einmal je Ordner."


def test_cline_im_projekt_oder_ohne_ordner_geht_weiter(vermittler):
    port, projekt = vermittler
    assert _anfrage(port, _anfrage_mit(UMGEBUNG.format(projekt)))[0] == 200
    assert _anfrage(port, {"model": "m", "stream": False, "messages": [{"role": "user", "content": "Hallo"}]})[0] == 200
    assert len(_Ziel.erhalten) == 2


def test_lauf_gibt_dem_vermittler_die_wurzel(monkeypatch, tmp_path):
    gesehen = {}

    class _Sitzung:
        def __init__(self, **_):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def modell(self, schluessel):
            return 0.0

        def abbruch(self):
            pass

    class _Server:
        server_address = ("127.0.0.1", 1235)

        def shutdown(self):
            pass

        def server_close(self):
            pass

    def starte(ziel, datei=None, port=consultant.PORT, schluessel=None, modell=None, wurzel=None):
        gesehen["wurzel"] = wurzel
        return _Server()

    def strg_c():
        raise KeyboardInterrupt

    monkeypatch.setattr(consultant.lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(consultant, "starte", starte)
    monkeypatch.setattr(consultant, "CLINE", tmp_path / "fehlt.json")
    assert consultant.lauf(tmp_path, warten=strg_c)[0] == 0
    assert gesehen["wurzel"] == tmp_path
