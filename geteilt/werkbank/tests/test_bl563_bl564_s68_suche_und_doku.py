"""Skizze H, Welle S68 (Kit-BL-563, Kit-BL-564): Der Berater sucht im Netz und liest die Doku eines Dienstes.

DER ANLASS (2026-12-21)
    Nach S67 der Owner: „Kann das local teamkit dann selbständig Dokus zu Schnittstellen finden und somit die
    Umsetzung korrekt anwenden?“, dann „außerdem dachte ich der Berater nutzt eine Suchmaschine?“ und „Suchmaschine
    und REST API Dokus finden und nutzen hat als nächstes Prio 1, und zwar beides.“ Zur Quelle der Treffer: „B,
    DuckDuckGo, bei Unzufriedenheit im Feldtest weichen wir auf A aus, so notieren.“ Im Feld hatte der Berater Google,
    Bing und DuckDuckGo als Seite geöffnet und die Doku unter Adressen gesucht, die es nicht gibt.

WAS HIER GEPRUEFT WIRD
    (1) suche: die Treffer der HTML-Seite von DuckDuckGo (ohne Anzeigen, der Umweg /l/?uddg= aufgelöst), die Sperre
        als Roboter (HTTP 202, anomaly), die Pause zwischen zwei Suchen, die Exit-Codes; über einen Server unter
        127.0.0.1 auch das Verb.
    (2) doku: die Beispielantworten einer Seite (Überschrift, Abruf davor, JSON nachsichtig gelesen, Listen gekürzt),
        die Abrufe ohne Antwort, das Wort als Filter, die Ablage im Notizordner, die Exit-Codes.
    (3) Briefing und Anleitung sagen es, mit Beispiel.
"""
import http.server
import io
import json
import os
import subprocess
import sys
import threading
import urllib.error
from pathlib import Path

import pytest

import netz

WERKBANK = Path(__file__).resolve().parents[1]
WURZEL = WERKBANK.parents[1]
DDG = """<html><body><div class="serp__results"><div id="links" class="results">
<div class="result results_links results_links_deep result--ad"><div class="links_main links_deep result__body">
<h2 class="result__title"><a rel="nofollow" class="result__a" href="https://duckduckgo.com/y.js?ad_domain=x">Anzeige:
Wetter kaufen</a></h2><a class="result__snippet" href="https://duckduckgo.com/y.js">Jetzt kaufen</a></div></div>
<div class="result results_links results_links_deep web-result "><div class="links_main links_deep result__body">
<h2 class="result__title"><a rel="nofollow" class="result__a"
 href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fdocs.example.org%2Fv1%2Fwetter&amp;rut=abc">Wetter-API &mdash; die
 <b>Antwort</b></a></h2>
<div class="result__extras"><div class="result__extras__url"><a class="result__url" href="x">docs.example.org</a></div>
</div><a class="result__snippet" href="//duckduckgo.com/l/?uddg=x">Die <b>Antwort</b> nennt ort und temperatur.</a>
</div></div>
<div class="result results_links results_links_deep web-result "><div class="links_main links_deep result__body">
<h2 class="result__title"><a rel="nofollow" class="result__a" href="https://beispiel.example.org/b">Zweiter
Treffer</a></h2></div></div>
<div class="result results_links results_links_deep web-result "><div class="links_main links_deep result__body">
<h2 class="result__title"><a rel="nofollow" class="result__a"
 href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fdocs.example.org%2Fv1%2Fwetter&amp;rut=def">Doppel</a></h2></div></div>
</div></div></body></html>"""
SPERRE = '<html><body><div class="anomaly-modal__title">Unfortunately, bots use DuckDuckGo too.</div></body></html>'
SEITE = """<html><head><title>Wetter</title><script>var x = "{}";</script></head><body>
<nav><pre>{"menue": 1}</pre></nav>
<h1>Wetter-API</h1><p>Die API liefert das Wetter.</p>
<h2 id="_jetzt">Jetzt</h2><p>Das Wetter jetzt.</p>
<pre class="highlight">curl -XGET 'https://api.example.org/v1/jetzt?ort=Bonn' -H "X-Auth-Token: DEIN_TOKEN"</pre>
<pre class="highlight"><code>{
    "ort": "Bonn",
    "messungen": [
        {"zeit": "10:00", "temperatur": 21.5},
        {"zeit": "11:00", "temperatur": 22.0},
        [ ... way more messungen ... ]
        {"zeit": "23:00", "temperatur": 14.0}
    ],
    // ein Kommentar
    "quelle": { ... },
}</code></pre>
<h2 id="_orte">Orte</h2>
<pre>GET https://api.example.org/v1/orte</pre>
<p>Die Antwort ist eine Liste wie die oben.</p>
<h2 id="_vorhersage">Vorhersage</h2>
<pre>curl 'https://api.example.org/v1/vorhersage'</pre>
<pre>[{"tag": "Mo", "hoch": 20}, {"tag": "Di", "hoch": 18}, {"tag": "Mi", "hoch": 17}]</pre>
<pre>def nicht_json(): return 1</pre>
</body></html>"""


class _Antwort(io.BytesIO):
    def __init__(self, daten, status=200, typ="text/html; charset=utf-8"):
        super().__init__(daten)
        self.status, self.headers = status, {"Content-Type": typ}


def _urlopen(monkeypatch, antworten):
    """urlopen als Attrappe: je Aufruf die nächste Antwort (Text, Status, Typ) oder Ausnahme; die Adressen in gerufen."""
    gerufen = []

    def urlopen(anfrage, timeout):
        gerufen.append((anfrage.full_url, anfrage.get_header("User-agent")))
        a = antworten.pop(0)
        if isinstance(a, Exception):
            raise a
        a = a if isinstance(a, tuple) else (a,)
        text, status, typ = a[0], (a[1] if len(a) > 1 else 200), (a[2] if len(a) > 2 else "text/html; charset=utf-8")
        return _Antwort(text.encode(typ.split("charset=")[-1] if "charset=" in typ else "utf-8"), status, typ)

    monkeypatch.setattr(netz.urllib.request, "urlopen", urlopen)
    return gerufen


# --- (1) suche ------------------------------------------------------------------------------------------------------

def test_die_treffer_ohne_anzeigen_mit_der_echten_adresse():
    liste = netz.treffer(DDG)
    assert liste == [
        {"titel": "Wetter-API — die Antwort", "adresse": "https://docs.example.org/v1/wetter",
         "satz": "Die Antwort nennt ort und temperatur."},
        {"titel": "Zweiter Treffer", "adresse": "https://beispiel.example.org/b", "satz": ""}]
    assert netz.treffer(DDG, n=1) == liste[:1]


@pytest.mark.parametrize("href, adresse", [
    ("//duckduckgo.com/l/?uddg=https%3A%2F%2Fa.example.org%2Fx%3Fy%3D1&rut=r", "https://a.example.org/x?y=1"),
    ("/l/?uddg=https%3A%2F%2Fb.example.org%2F", "https://b.example.org/"),
    ("//c.example.org/pfad", "https://c.example.org/pfad"),
    ("https://d.example.org/", "https://d.example.org/")])
def test_die_adresse_hinter_dem_link(href, adresse):
    assert netz.ziel(href) == adresse


def test_eine_sperre_als_roboter():
    assert netz.gesperrt(202, DDG) and netz.gesperrt(200, SPERRE)
    assert not netz.gesperrt(200, DDG) and not netz.gesperrt(200, "<html>nichts</html>")


def test_suche_fragt_einmal_mit_der_kennung_eines_browsers(monkeypatch, tmp_path):
    gerufen = _urlopen(monkeypatch, [DDG])
    assert netz.suche(["wetter", "api"], tmp_path)[0]["adresse"] == "https://docs.example.org/v1/wetter"
    assert gerufen == [("https://html.duckduckgo.com/html/?q=wetter+api", netz.UA)]
    assert (tmp_path / "suche" / "zuletzt").is_file()


def test_suche_meldet_die_sperre(monkeypatch, tmp_path, capsys):
    _urlopen(monkeypatch, [(SPERRE, 202)])
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path))
    assert netz.main_suche(["wetter"], tmp_path) == netz.EXIT_NETZ
    assert "DuckDuckGo hält die Suche gerade für einen Roboter" in capsys.readouterr().err


def test_suche_ohne_netz_ohne_treffer_ohne_woerter(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path))
    monkeypatch.setattr(netz, "PAUSE", 0)
    _urlopen(monkeypatch, [urllib.error.URLError("Name or service not known"), "<html><body></body></html>"])
    assert netz.main_suche(["wetter"], tmp_path) == netz.EXIT_NETZ
    assert "DuckDuckGo nicht erreichbar" in capsys.readouterr().err
    assert netz.main_suche(["wetter"], tmp_path) == netz.EXIT_NICHTS
    assert "Keine Treffer für: wetter." in capsys.readouterr().out
    assert netz.main_suche([], tmp_path) == netz.EXIT_AUFRUF and netz.main_suche([" "], tmp_path) == 2


def test_suche_zeigt_die_treffer_und_den_naechsten_schritt(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path))
    _urlopen(monkeypatch, [DDG])
    assert netz.main_suche(["wetter", "api"], tmp_path) == 0
    aus = capsys.readouterr().out
    assert aus.startswith("Treffer für: wetter api (DuckDuckGo, Kit-BL-563)\n1. Wetter-API — die Antwort\n"
                          "   https://docs.example.org/v1/wetter\n   Die Antwort nennt ort und temperatur.\n"
                          "2. Zweiter Treffer\n   https://beispiel.example.org/b\n"), aus
    assert "Die Beispielantworten einer Seite zeigt: werkbank.py doku <Adresse> (Kit-BL-564)." in aus


def test_zwischen_zwei_suchen_wartet_suche(tmp_path):
    geschlafen = []
    netz._warten(tmp_path, jetzt=1000.0, schlafen=geschlafen.append)
    assert geschlafen == []
    netz._warten(tmp_path, jetzt=1005.0, schlafen=geschlafen.append)
    assert geschlafen == [netz.PAUSE - 5]
    assert (tmp_path / "suche" / "zuletzt").read_text(encoding="utf-8").strip() == str(1000 + netz.PAUSE)
    netz._warten(tmp_path, jetzt=2000.0, schlafen=geschlafen.append)
    assert geschlafen == [netz.PAUSE - 5]


# --- (2) doku -------------------------------------------------------------------------------------------------------

def test_als_json_liest_nachsichtig():
    text = SEITE.split("<code>")[1].split("</code>")[0]
    daten = netz.als_json(text)
    assert daten == {"ort": "Bonn", "messungen": [{"zeit": "10:00", "temperatur": 21.5},
                                                  {"zeit": "11:00", "temperatur": 22.0}, [],
                                                  {"zeit": "23:00", "temperatur": 14.0}], "quelle": {}}
    assert netz.als_json('{"a": [1,\n  ...\n  2,\n]}') == {"a": [1, 2]}
    assert netz.als_json("def f(): return 1") is None


def test_kuerzen_in_jeder_tiefe():
    assert netz.kuerzen({"a": [1, 2, 3], "b": {"c": [[1, 2, 3], [4], [5]]}}) == {"a": [1, 2], "b": {"c": [[1, 2], [4]]}}


def test_die_beispiele_mit_ueberschrift_und_abruf():
    leser = netz._Leser()
    leser.feed(SEITE)
    leser.close()
    assert ("code", '{"menue": 1}') not in leser.teile, "die Navigation zählt nicht"
    liste, ohne = netz.beispiele(leser.teile)
    assert [(b["titel"], b["abruf"]) for b in liste] == [
        ("Jetzt", "curl -XGET 'https://api.example.org/v1/jetzt?ort=Bonn' -H \"X-Auth-Token: DEIN_TOKEN\""),
        ("Vorhersage", "curl 'https://api.example.org/v1/vorhersage'")]
    assert liste[0]["daten"]["ort"] == "Bonn" and len(liste[1]["daten"]) == 3
    assert ohne == [{"titel": "Orte", "abruf": "GET https://api.example.org/v1/orte"}]


def test_doku_zeigt_die_antworten_gekuerzt_und_legt_die_seite_ab(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("WERKBANK_NOTIZEN", "notizen")
    _urlopen(monkeypatch, [SEITE])
    assert netz.main_doku(["https://docs.example.org/v1/wetter"], tmp_path) == 0
    aus = capsys.readouterr().out
    assert aus.startswith("## Jetzt\nAbruf: curl -XGET 'https://api.example.org/v1/jetzt?ort=Bonn'"), aus
    kurz = json.dumps({"ort": "Bonn", "messungen": [{"zeit": "10:00", "temperatur": 21.5},
                                                    {"zeit": "11:00", "temperatur": 22.0}], "quelle": {}},
                      ensure_ascii=False, indent=2)
    assert f"```json\n{kurz}\n```" in aus, aus
    assert '"tag": "Mi"' not in aus, "die Liste ist auf zwei gekürzt"
    assert "Abruf ohne Beispielantwort (Orte): GET https://api.example.org/v1/orte" in aus
    assert ("Die ganze Seite als Text: notizen/doku/docs.example.org/v1-wetter.md; Listen auf 2 Einträge gekürzt "
            "(Kit-BL-564).") in aus
    abgelegt = (tmp_path / "notizen" / "doku" / "docs.example.org" / "v1-wetter.md").read_text(encoding="utf-8")
    assert abgelegt.startswith("# https://docs.example.org/v1/wetter\n\n## Wetter-API\n\nDie API liefert das Wetter.")
    assert "var x" not in abgelegt and "menue" not in abgelegt


def test_doku_mit_einem_wort_nur_die_passenden(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path / "n"))
    _urlopen(monkeypatch, [SEITE, SEITE])
    assert netz.main_doku(["https://docs.example.org/v1/wetter", "vorhersage"], tmp_path) == 0
    aus = capsys.readouterr().out
    assert aus.startswith("## Vorhersage\n") and "## Jetzt" not in aus and "Orte" not in aus, aus
    assert netz.main_doku(["https://docs.example.org/v1/wetter", "wind"], tmp_path) == netz.EXIT_NICHTS
    assert "Keine der 2 Beispielantworten nennt „wind“; ohne das Wort zeigt doku alle." in capsys.readouterr().out


def test_doku_ohne_beispiel_mit_json_falsch_und_ohne_netz(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path))
    _urlopen(monkeypatch, ["<html><body><h1>Leer</h1><p>Hier steht nichts.</p></body></html>",
                           ('{"a": [1, 2, 3]}', 200, "application/json"),
                           urllib.error.HTTPError("https://x", 404, "Not Found", {}, io.BytesIO(b""))])
    assert netz.main_doku(["https://docs.example.org/leer"], tmp_path) == netz.EXIT_NICHTS
    assert netz.OHNE_BEISPIEL in capsys.readouterr().out
    assert netz.main_doku(["https://api.example.org/v1/probe"], tmp_path) == 0
    assert '"a": [\n    1,\n    2\n  ]' in capsys.readouterr().out
    assert netz.main_doku(["https://docs.example.org/weg"], tmp_path) == netz.EXIT_NETZ
    assert "https://docs.example.org/weg: der Server antwortet mit 404" in capsys.readouterr().err
    assert netz.main_doku([], tmp_path) == 2 and netz.main_doku(["docs.example.org"], tmp_path) == 2
    assert netz.main_doku(["https://a", "b", "c"], tmp_path) == 2


def test_holen_liest_den_zeichensatz(monkeypatch):
    _urlopen(monkeypatch, [("Grüße", 200, "text/html; charset=iso-8859-1")])
    assert netz.holen("https://docs.example.org/") == (200, "text/html; charset=iso-8859-1", "Grüße")


# --- über die Kommandozeile, mit einem Server unter 127.0.0.1 -------------------------------------------------------

class _Server(http.server.BaseHTTPRequestHandler):
    seiten = {"/html/": DDG, "/doku.html": SEITE}

    def do_GET(self):  # noqa: N802
        pfad = self.path.split("?", 1)[0]
        daten = self.seiten.get(pfad, "").encode("utf-8")
        self.send_response(200 if daten else 404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(daten)

    def log_message(self, *_a):
        pass


@pytest.fixture
def server():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Server)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{s.server_address[1]}"
    s.shutdown()
    s.server_close()


def _werkbank(cwd, *werte, **env_dazu):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("OPENROUTER", "CLAUDE", "TEAM_", "WERKBANK_"))}
    env.update(env_dazu)
    return subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), *werte], cwd=cwd, capture_output=True,
                          text=True, encoding="utf-8", timeout=60, env=env)


def test_die_verben_ueber_die_kommandozeile(server, tmp_path):
    r = _werkbank(tmp_path, "suche", "wetter", "api", WERKBANK_SUCHE_URL=f"{server}/html/")
    assert r.returncode == 0, r.stderr
    assert "1. Wetter-API — die Antwort\n   https://docs.example.org/v1/wetter" in r.stdout
    r = _werkbank(tmp_path, "doku", f"{server}/doku.html", "jetzt")
    assert r.returncode == 0, r.stderr
    assert r.stdout.startswith("## Jetzt\nAbruf: curl") and "Die ganze Seite als Text: notizen/doku/127.0.0.1-" in r.stdout
    assert _werkbank(tmp_path, "doku", f"{server}/weg.html").returncode == 8
    assert _werkbank(tmp_path, "suche").returncode == 2


def test_die_hilfe_nennt_beide():
    hilfe = _werkbank(WERKBANK, "--hilfe").stdout
    assert "  suche <woerter>               Suche im Netz fuer den Berater, ohne Modell (Welle S68)" in hilfe
    assert "  doku <adresse> [<wort>]       Die Beispielantworten einer Seite der Doku, ohne Modell" in hilfe


# --- (3) Briefing und Anleitung -------------------------------------------------------------------------------------

def test_briefing_und_anleitung_sagen_es():
    briefing, howto = WURZEL / "bootstrap" / "consultant.md", WURZEL / "doku" / "howto-lokal-mit-cline.md"
    if not briefing.is_file():
        pytest.skip("Briefing und Anleitung liegen nur im Kit.")
    b = " ".join(briefing.read_text(encoding="utf-8").split())
    for satz in ("`{{PYTHON}} team/werkbank/werkbank.py suche <Dienst> api <Abruf>` findet ihre Seite, `{{PYTHON}} "
                 "team/werkbank/werkbank.py doku <Adresse> <Wort>` zeigt die Beispielantworten darauf",
                 "die Seite einer Suchmaschine öffnest du nicht selbst.",
                 "Eine Adresse, die du dem Menschen nennst, suchst du vorher, statt sie aus dem Gedächtnis zu schreiben.",
                 "sperrt DuckDuckGo (Exit 8); dann sagst du es dem Menschen in einem Satz und gehst den Weg ohne Suche"):
        assert satz in b, satz
    h = " ".join(howto.read_text(encoding="utf-8").split())
    for satz in ("Der Berater sucht die Doku des Dienstes selbst im Netz, über DuckDuckGo, ohne Konto und ohne "
                 "Schlüssel, und zieht die Beispielantworten heraus.",
                 "python3 team/werkbank/werkbank.py suche wetter api antwort beispiel",
                 "python3 team/werkbank/werkbank.py doku https://docs.example.org/v1/wetter wetter",
                 "| Der Berater sagt, DuckDuckGo sperrt die Suche (Exit 8) |",
                 "Dann richtet das Kit eine Suchmaschine auf deinem Rechner ein (SearXNG)."):
        assert satz in h, satz
