"""Welle S98 (Kit-BL-692): Ohne virtuelles Handy zeigt werkbank.py app die App im Browser so breit wie ein Handy, und
die Handabnahme sagt dem Menschen, dass es ein virtuelles gibt.

Im Feld O war die App für 412 Punkte gebaut und geprüft; im Browser füllte sie das ganze Fenster und sah aus wie ein
Programm für den Schreibtisch. Vom virtuellen Handy sprach der Berater in der ganzen ersten Kaskade nicht."""
import contextlib
import re
import socket
import urllib.error
import urllib.request
from pathlib import Path

import pytest

import flutterapp
import handabnahme
import handyrahmen

APP = "http://127.0.0.1:8123/"


def _hole(adresse):
    with urllib.request.urlopen(adresse, timeout=5) as antwort:
        return antwort.read().decode("utf-8")


def test_der_rahmen_zeigt_die_app_in_der_breite_die_das_kit_prueft():
    text = handyrahmen.seite(APP, 'Meine "App" <1>')
    assert f'<iframe src="{APP}"' in text and f'<a href="{APP}">Im ganzen Fenster</a>' in text
    assert ".handy { width: 412px;" in text and "height: min(915px, calc(100vh - 44px))" in text
    assert "Meine &quot;App&quot; &lt;1&gt;" in text and '"App" <1>' not in text
    bruecke = (Path(flutterapp.__file__).parent / "flutter" / "flutterbruecke.py").read_text(encoding="utf-8")
    assert f"\nHANDY = ({handyrahmen.BREITE}, {handyrahmen.HOEHE})\n" in bruecke, "dieselbe Größe wie in den Tests"
    assert "http" not in re.sub(re.escape(APP), "", text), "nichts aus dem Netz"


def test_er_laeuft_nur_auf_dieser_maschine_und_nur_mit_seiner_seite():
    adresse = handyrahmen.starten(APP)
    assert adresse.startswith("http://127.0.0.1:") and f'src="{APP}"' in _hole(adresse)
    with pytest.raises(urllib.error.HTTPError) as fehler:
        _hole(adresse + "etc/passwd")
    assert fehler.value.code == 404
    port = int(adresse.rstrip("/").rsplit(":", 1)[1])
    assert handyrahmen.laufende(port) == adresse


def test_ist_seine_adresse_belegt_nimmt_er_eine_andere():
    with contextlib.closing(socket.socket()) as s:
        s.bind(("127.0.0.1", 0))
        s.listen()
        port = s.getsockname()[1]
        adresse = handyrahmen.starten(APP, port=port)
        assert adresse and not adresse.endswith(f":{port}/") and handyrahmen.MARKE in _hole(adresse)


def test_wo_kein_rahmen_antwortet_ist_die_adresse_leer():
    with contextlib.closing(socket.socket()) as s:
        s.bind(("127.0.0.1", 0))
        frei = s.getsockname()[1]
    assert handyrahmen.laufende(frei) == ""


def _browser(monkeypatch, tmp_path, breit):
    """Was _im_browser sagt und öffnet, sobald Flutter seine Adresse nennt; ohne Flutter."""
    (tmp_path / "pubspec.yaml").write_text("name: probe\n", encoding="utf-8")
    gesagt, offen = [], []
    monkeypatch.setattr(flutterapp, "_sag", gesagt.append)
    monkeypatch.setattr(flutterapp, "oeffnen", lambda adresse: offen.append(adresse) or True)
    monkeypatch.setattr(flutterapp, "_flutter", lambda *a: list(a))
    monkeypatch.setattr(flutterapp, "_frei", lambda port: True)

    def laufen(befehl, wurzel, muster, bereit, was):
        return bereit(muster.search("lib/main.dart is being served at http://127.0.0.1:8123"))
    monkeypatch.setattr(flutterapp, "laufen", laufen)
    return flutterapp._im_browser(tmp_path, True, breit), "\n".join(gesagt), offen


def test_der_browser_oeffnet_den_rahmen_und_nennt_die_ganze_seite(monkeypatch, tmp_path):
    wo, gesagt, offen = _browser(monkeypatch, tmp_path, False)
    assert offen == [wo] and wo != APP and f'src="{APP}"' in _hole(wo)
    assert f"Die App läuft: {wo}\nDort ist sie so breit wie auf einem Handy; im ganzen Fenster: {APP}" in gesagt


def test_mit_breit_wie_vorher(monkeypatch, tmp_path):
    wo, gesagt, offen = _browser(monkeypatch, tmp_path, True)
    assert wo == APP and offen == [APP] and "Handy" not in gesagt
    assert "--breit" in flutterapp.SCHALTER


@pytest.mark.parametrize("handy, dabei", [(False, True), (True, False)])
def test_die_handabnahme_nennt_das_virtuelle_handy_solange_es_keins_gibt(monkeypatch, tmp_path, handy, dabei):
    (tmp_path / "werkbank.toml").write_text('[techstack]\nstack = "flutter"\n', encoding="utf-8")
    monkeypatch.setattr(flutterapp, "virtuelles_handy", lambda: handy)
    text = handabnahme.seite(tmp_path)
    assert "so breit wie auf einem Handy" in text
    assert ("werkbank.py android nennt je Aufruf einen Schritt" in text) is dabei
