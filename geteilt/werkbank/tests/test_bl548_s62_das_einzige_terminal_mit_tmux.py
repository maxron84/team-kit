"""Skizze H, Welle S62 (Kit-BL-548): Kennt Cline das Terminal des Beraters nicht, gilt das einzige mit tmux im Projekt.

DER ANLASS (2026-12-20)
    Nach dem Update des nächsten Felds des local kit auf Welle S61 schrieb der Owner: „Jetzt startet cline den
    consultant nicht mehr“. Im Feld lagen zwei Terminals von VSCodium im Ordner des Projekts, eines mit tmux (Sitzung
    „4“, eben von Hand gestartet) und eines ohne. Einen Merkzettel gab es nicht, denn seit dem Update war der Berater
    nicht gelaufen, und auch keine Sitzung berater-<Ordner>. Der Hook von Welle S59 fand so kein Terminal des Beraters
    und tippte nirgends; Cline zeigte zweimal „Aborted“. So wäre es auch nach jedem Neustart von VSCodium gekommen: Die
    alte Sitzung hängt dann an keinem Bildschirm mehr, und die neue kennt der Berater nicht.

WAS HIER GEPRUEFT WIRD
    (1) Ist kein Terminal des Beraters erreichbar, bekommt das einzige erreichbare Terminal mit tmux im Projekt den
        Befehl.
    (2) Zwei solche, auch wenn eines belegt oder verdeckt ist: keines; dann rät der Hook nicht. Ist sein gemerkter
        Bereich erreichbar, aber nicht frei, auch keines.
    (3) Was an keinem Bildschirm hängt, zählt nicht: der gemerkte Bereich, die Sitzung des Beraters, ein Terminal im
        Projekt.
    (4) Lief der Berater zuletzt ohne tmux, vermerkt er das, und der Hook rät nicht; ein alter Bereich im Merkzettel
        hält ihn nicht auf.
    (5) Mit echtem tmux; und die Anleitung sagt es, mit einem Beispiel.
"""
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

import berater_terminal
import cline_hook
from test_bl451_s28_berater_startet import (_Attrappen, _bereich, _bildschirm, _echtes_tmux, _freier_port, _hook,
                                            _projekt)

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="tmux gibt es unter Windows nicht")
WURZEL = Path(__file__).resolve().parents[3]
BEFEHL = "python3 team/werkbank/werkbank.py consultant"


@pytest.fixture
def attrappen(tmp_path):
    a = _Attrappen(tmp_path)
    yield a
    a.weg()


def _merken(projekt, umgebung, inhalt):
    """Schreibt den Merkzettel dorthin, wo der Hook mit dieser Umgebung ihn sucht."""
    pfad = cline_hook.bereich_datei(projekt, umgebung)
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(inhalt + "\n", encoding="utf-8")


def _fahren(projekt, attrappen, tmp_path):
    """Der Hook wie aus Cline; liefert (Antwort, stderr, die Bereiche, in die er tippte)."""
    antwort, fehler, _ = _hook(projekt, attrappen.umgebung(WERKBANK_SPERRE=str(tmp_path / "sperre.lock")))
    return antwort, fehler, [a[a.index("-t") + 1] for a in attrappen.getippt()]


# --- (1) das einzige Terminal mit tmux ------------------------------------------------------------------------------

def test_der_fall_aus_dem_feld_das_einzige_terminal_mit_tmux_bekommt_den_befehl(tmp_path, attrappen):
    """Sitzung „4“ im Projekt, daneben Sitzungen anderswo; kein Merkzettel, keine Sitzung des Beraters."""
    projekt = _projekt(tmp_path)
    anderswo = tmp_path / "anderswo"
    anderswo.mkdir()
    attrappen.bereiche(_bereich(1, attrappen.shell("belegt"), anderswo, sitzung="1"),
                       _bereich(3, attrappen.shell("lauscher"), anderswo, sitzung="2"),
                       _bereich(5, attrappen.shell("lauscher"), projekt, sitzung="4"))
    antwort, fehler, getippt = _fahren(projekt, attrappen, tmp_path)
    assert antwort == {"cancel": False, "contextModification": "", "errorMessage": ""}, fehler
    assert getippt == ["%5", "%5"] and "in tmux %5" in fehler


# --- (2) zwei sind zu viel -------------------------------------------------------------------------------------------

@pytest.mark.parametrize("zweites", [{"art": "lauscher"}, {"art": "belegt"}, {"art": "lauscher", "fenster": 0}],
                         ids=["frei", "belegt", "verdeckt"])
def test_zwei_terminals_mit_tmux_im_projekt_bekommen_nichts(tmp_path, attrappen, zweites):
    projekt = _projekt(tmp_path)
    zweites = dict(zweites)
    art = zweites.pop("art")
    attrappen.bereiche(_bereich(4, attrappen.shell("lauscher"), projekt, sitzung="4"),
                       _bereich(6, attrappen.shell(art), projekt, sitzung="4" if zweites else "5", **zweites))
    antwort, _, getippt = _fahren(projekt, attrappen, tmp_path)
    assert antwort["cancel"] is True and antwort["errorMessage"] == cline_hook.MELDUNG and getippt == []


def test_ist_der_gemerkte_bereich_erreichbar_aber_nicht_frei_raet_der_hook_nicht(tmp_path, attrappen):
    """Das Terminal des Beraters ist offen, aber der Mensch arbeitet darin, hier in einem anderen Ordner."""
    projekt = _projekt(tmp_path)
    anderswo = tmp_path / "anderswo"
    anderswo.mkdir()
    _merken(projekt, attrappen.umgebung(), "%4")
    attrappen.bereiche(_bereich(4, attrappen.shell("lauscher"), anderswo, sitzung="4"),
                       _bereich(6, attrappen.shell("lauscher"), projekt, sitzung="5"))
    antwort, _, getippt = _fahren(projekt, attrappen, tmp_path)
    assert antwort["cancel"] is True and getippt == []


# --- (3) was an keinem Bildschirm hängt, zählt nicht -----------------------------------------------------------------

def test_ein_terminal_an_keinem_bildschirm_zaehlt_nicht(tmp_path, attrappen):
    projekt = _projekt(tmp_path)
    attrappen.bereiche(_bereich(4, attrappen.shell("lauscher"), projekt, sitzung="4", angehaengt=0),
                       _bereich(6, attrappen.shell("lauscher"), projekt, sitzung="5"))
    antwort, fehler, getippt = _fahren(projekt, attrappen, tmp_path)
    assert antwort["cancel"] is False and getippt == ["%6", "%6"], fehler


def test_nach_einem_neustart_von_vscodium_gilt_das_neue_terminal(tmp_path, attrappen):
    """Der gemerkte Bereich lebt noch, aber seine Sitzung hängt an keinem Bildschirm mehr; der Mensch hat in einem
    neuen Terminal tmux gestartet."""
    projekt = _projekt(tmp_path)
    _merken(projekt, attrappen.umgebung(), "%4")
    attrappen.bereiche(_bereich(4, attrappen.shell("lauscher"), projekt, sitzung="4", angehaengt=0),
                       _bereich(6, attrappen.shell("lauscher"), projekt, sitzung="5"))
    antwort, fehler, getippt = _fahren(projekt, attrappen, tmp_path)
    assert antwort["cancel"] is False and getippt == ["%6", "%6"], fehler


def test_haengt_die_sitzung_des_beraters_an_keinem_bildschirm_gilt_das_neue_terminal(tmp_path, attrappen):
    projekt = _projekt(tmp_path)
    attrappen.bereiche(_bereich(2, attrappen.shell("lauscher"), projekt, angehaengt=0),
                       _bereich(6, attrappen.shell("lauscher"), projekt, sitzung="5"))
    antwort, fehler, getippt = _fahren(projekt, attrappen, tmp_path)
    assert antwort["cancel"] is False and getippt == ["%6", "%6"], fehler


# --- (4) der Merkzettel ----------------------------------------------------------------------------------------------

def test_lief_der_berater_zuletzt_ohne_tmux_raet_der_hook_nicht(tmp_path, attrappen):
    projekt = _projekt(tmp_path)
    ohne = {k: v for k, v in attrappen.umgebung().items() if k not in ("TMUX", "TMUX_PANE")}
    assert berater_terminal.merken(projekt, ohne) is None
    assert cline_hook.bereich_datei(projekt, ohne).read_text(encoding="utf-8") == cline_hook.OHNE_TMUX + "\n"
    attrappen.bereiche(_bereich(4, attrappen.shell("lauscher"), projekt, sitzung="4"))
    antwort, _, getippt = _fahren(projekt, attrappen, tmp_path)
    assert antwort["cancel"] is True and getippt == []


def test_ein_alter_bereich_im_merkzettel_haelt_den_hook_nicht_auf(tmp_path, attrappen):
    projekt = _projekt(tmp_path)
    _merken(projekt, attrappen.umgebung(), "%9")
    attrappen.bereiche(_bereich(4, attrappen.shell("lauscher"), projekt, sitzung="4"))
    antwort, fehler, getippt = _fahren(projekt, attrappen, tmp_path)
    assert antwort["cancel"] is False and getippt == ["%4", "%4"], fehler


def test_merkzettel_ohne_datei_und_mit_inhalt(tmp_path, monkeypatch):
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)
    assert cline_hook.merkzettel(tmp_path) is None and cline_hook.gemerkt(tmp_path) == ""
    assert berater_terminal.merken(tmp_path, {"TMUX": "/tmp/tmux-1000/default,1,0", "TMUX_PANE": "%5"}) == "%5"
    assert cline_hook.merkzettel(tmp_path) == "%5" and cline_hook.gemerkt(tmp_path) == "%5"


# --- (5) echtes tmux und die Anleitung --------------------------------------------------------------------------------

@pytest.mark.skipif(shutil.which("tmux") is None, reason="tmux fehlt")
def test_mit_echtem_tmux_startet_er_im_einzigen_terminal(tmp_path):
    projekt = _projekt(tmp_path)
    tmux, umgebung, weg = _echtes_tmux(projekt, _freier_port(), sitzung="terminal")
    try:
        antwort, fehler, _ = _hook(projekt, dict(umgebung, WERKBANK_TMUX=shlex.join(tmux),
                                                 WERKBANK_SPERRE=str(tmp_path / "sperre.lock")))
        assert antwort == {"cancel": False, "contextModification": "", "errorMessage": ""}, fehler
        time.sleep(0.3)
        bild = _bildschirm(tmux, umgebung, "terminal")
        assert BEFEHL in bild and "Attrappe des Beraters lauscht" in bild, bild
    finally:
        weg()


@pytest.mark.skipif(shutil.which("tmux") is None, reason="tmux fehlt")
def test_mit_echtem_tmux_bleiben_zwei_terminals_unberuehrt(tmp_path):
    projekt = _projekt(tmp_path)
    tmux, umgebung, weg = _echtes_tmux(projekt, _freier_port(), sitzung="terminal")
    try:
        subprocess.run(tmux + ["split-window", "-t", "terminal", "-c", str(projekt), "bash --norc --noprofile"],
                       env=umgebung, check=True, timeout=20)
        time.sleep(0.3)
        antwort, fehler, _ = _hook(projekt, dict(umgebung, WERKBANK_TMUX=shlex.join(tmux),
                                                 WERKBANK_SPERRE=str(tmp_path / "sperre.lock")))
        assert antwort["cancel"] is True, fehler
        bereiche = subprocess.run(tmux + ["list-panes", "-t", "terminal", "-F", "#{pane_id}"], env=umgebung,
                                  capture_output=True, text=True, timeout=20, check=False).stdout.split()
        assert len(bereiche) == 2
        for bereich in bereiche:
            assert "consultant" not in _bildschirm(tmux, umgebung, bereich)
    finally:
        weg()


def test_die_anleitung_sagt_es_mit_einem_beispiel():
    howto = WURZEL / "doku" / "howto-lokal-mit-cline.md"
    if not howto.is_file():
        pytest.skip("Die Anleitung liegt nur im Kit.")
    text = " ".join(howto.read_text(encoding="utf-8").split())
    saetze = (("Ist es zu, etwa nach einem Neustart von VSCodium, oder kennt Cline es noch nicht, etwa gleich nach "
               "einem Update, gilt das einzige Terminal mit tmux in deinem Projekt als seins."),
              ("Ein Beispiel: Unten hast du zwei Terminals, eins mit grüner Leiste (das ist tmux) und eins ohne, in "
               "dem du ausprobierst. Dann startet Cline den Berater in dem mit der grünen Leiste. Hast du zwei mit "
               "grüner Leiste, rät Cline nicht."),
              ("Zum Ausprobieren nimmst du ein zweites Terminal. Starte darin kein tmux, dann hält Cline es nie für "
               "das des Beraters."),
              ("| Cline zeigt „Aborted“ und startet den Berater nicht, obwohl ein Terminal mit grüner Leiste offen "
               "ist | Cline weiß nicht, welches Terminal dem Berater gehört"))
    for satz in saetze:
        assert satz in text, satz
