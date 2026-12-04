#!/usr/bin/env python3
"""BL-339 und BL-371: Die Preistabelle und ihre Selbsteichung.

BL-339 (`Feld G`, 2026-10-17)
    `kosten.py` rechnete `claude-sonnet-5-5` mit dem Cache-Read-Faktor 0,10
    statt 0,05: Jede Messung eines Sonnet-5.5-Transkripts lag 18 bis 34 % zu
    hoch, und die Selbsteichung erklaerte die Tabelle fuer geeicht. Blind war
    sie aus drei Gruenden: Logs mit einem Modell ohne Preis fielen still
    heraus (38 von 86), das [5m,1h]-Intervall aus `BL-218` glich den
    Faktorfehler aus, obwohl die Logs die Aufteilung selbst tragen
    (`usage.cache_creation`), und geurteilt wurde nur ueber den Betrag des
    ganzen Logs. Dazu liess der laengste Praefix jede neue Unterversion still
    erben (`claude-opus-5-6` bekaeme den Satz von Opus 5).

BL-371 (`Feld I`, 2026-11-06)
    `claude-haiku-5-5` fehlte; der Anteil eines Hilfslesers fehlte still im
    Ledger, und `sitzung-messen` druckte trotz Exit 2 eine Buchungszeile.
    Haiku 5.5 kostet je ANFRAGE nach Promptlaenge.

DIE PREISE, AN DER PREISSEITE BESTAETIGT (2026-12-04)
    Claude Haiku 5.5, Prompt bis 100.000 Token: 0,10 USD je Mio Input, 0,125
    (5m-Write), 0,20 (1h-Write), 0,01 (Cache-Read), 0,50 (Output); darueber
    das Fuenffache: 0,50 / 0,625 / 1,00 / 0,05 / 2,50. Als Promptlaenge zaehlen
    alle Input-Token einer Anfrage, Cache-Lesen und Cache-Schreiben
    eingeschlossen; jede Anfrage wird fuer sich bepreist. Claude Sonnet 5.5
    und Opus 5.5 lesen den Cache zum 0,05-Fachen, Fable 5.2 und Mythos 5.2
    (8,00 USD) zum 0,025-Fachen.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import kit_pfad

for _tools in (Path(__file__).resolve().parents[2] / "geteilt" / "tools",
               kit_pfad("tools")):
    if _tools.is_dir():
        sys.path.insert(0, str(_tools))
        break
import kosten  # noqa: E402

KOSTEN_PY = kit_pfad("tools", "kosten.py")
MIO = 1_000_000


def _kuebel(**werte):
    k = kosten._tokenkuebel()
    k.update(werte)
    return k


# --- Die Tabelle ------------------------------------------------------------

def test_sonnet_5_5_liest_den_cache_zum_halben_satz():
    """(i) 1 Mio Cache-Read auf Sonnet 5.5 kostet 0,10 USD, nicht 0,20."""
    k = _kuebel(cache_read=MIO)
    assert kosten.kosten_aus_tokens(
        k, kosten.modell_basispreis("claude-sonnet-5-5"),
        "claude-sonnet-5-5") == pytest.approx(0.10)


@pytest.mark.parametrize("modell,preis,cache_read_usd", [
    ("claude-haiku-5-5", 0.10, 0.01),
    ("claude-fable-5-2", 8.00, 0.20),
    ("claude-mythos-5-2", 8.00, 0.20),
])
def test_die_neuen_eintraege_tragen_den_satz_der_preisseite(modell, preis,
                                                            cache_read_usd):
    """(ii) Basispreis und Cache-Read-Satz wie an der Preisseite. Vorher:
    Haiku 5.5 ohne Preis, Fable/Mythos 5.2 still mit dem Satz von 5 (10,00
    USD, Cache-Read 1,00)."""
    assert kosten.modell_basispreis(modell) == preis
    assert kosten.kosten_aus_tokens(_kuebel(cache_read=MIO), preis, modell) \
        == pytest.approx(cache_read_usd)


def test_eine_neue_unterversion_ist_laut_unbekannt():
    """Die Praefixregel: Nur exakte IDs oder solche mit Datums-, Plattform-
    oder Klammerendung treffen. Eine neue Unterversion erbt nicht still den
    Satz ihrer Vorgaengerin, sie ist unbekannt — und nach `BL-334` schadet ein
    unbekanntes Modell ohne Token nichts mehr."""
    for neu in ("claude-opus-5-6", "claude-sonnet-5-6", "claude-haiku-5-6",
                "claude-opus-5-5-fast"):
        assert kosten.modell_basispreis(neu) is None, neu
    for variante, preis in (("claude-opus-5-5-20261001", 4.00),
                            ("claude-opus-5-5@20261001", 4.00),
                            ("anthropic.claude-opus-5-5", 4.00),
                            ("us.anthropic.claude-sonnet-5-5-v1:0", 2.00),
                            ("claude-sonnet-5-5[1m]", 2.00),
                            ("claude-haiku-4-5-20251001", 1.00)):
        assert kosten.modell_basispreis(variante) == preis, variante
    assert kosten.preis_vielfache("claude-sonnet-5-5-20261001")[
        "cache_read"] == 0.05


# --- BL-371: die Preisstufe je Anfrage ----------------------------------------

def _antwort(kennung, modell, **usage):
    werte = {"input_tokens": 0, "output_tokens": 0,
             "cache_read_input_tokens": 0,
             "cache_creation": {"ephemeral_5m_input_tokens": 0,
                                "ephemeral_1h_input_tokens": 0}}
    for schluessel, wert in usage.items():
        if schluessel in ("ephemeral_5m_input_tokens",
                          "ephemeral_1h_input_tokens"):
            werte["cache_creation"][schluessel] = wert
        else:
            werte[schluessel] = wert
    return json.dumps({"type": "assistant", "uuid": kennung,
                       "timestamp": "2026-11-06T10:00:00.000Z",
                       "message": {"id": kennung, "model": modell,
                                   "usage": werte}})


def test_eine_lange_anfrage_kostet_die_obere_stufe(tmp_path):
    """Zwei Anfragen auf Haiku 5.5: eine mit 50.000 Token Prompt (untere
    Stufe), eine mit 150.000 (obere). Als Promptlaenge zaehlt der Cache mit
    — die zweite ist fast nur Cache-Lesen und trotzdem lang."""
    t = tmp_path / "s.jsonl"
    t.write_text("\n".join([
        _antwort("a1", "claude-haiku-5-5", input_tokens=50_000,
                 output_tokens=1000),
        _antwort("a2", "claude-haiku-5-5", input_tokens=10,
                 cache_read_input_tokens=149_990, output_tokens=1000),
    ]) + "\n", encoding="utf-8")
    je, n, _ = kosten.sitzung_messen([str(t)])
    gesamt, zeilen, unbekannt = kosten.sitzung_kosten(je)
    assert n == 2 and unbekannt == []
    unten = 50_000 * 0.10 / MIO + 1000 * 0.50 / MIO
    oben = 10 * 0.50 / MIO + 149_990 * 0.05 / MIO + 1000 * 2.50 / MIO
    assert gesamt == pytest.approx(unten + oben)
    assert sorted(p for _m, p, _k, _u in zeilen) == [0.10, 0.50], zeilen


def test_genau_an_der_grenze_gilt_die_untere_stufe(tmp_path):
    """„Ueber 100.000" heisst: 100.000 selbst ist noch die untere Stufe."""
    t = tmp_path / "s.jsonl"
    t.write_text(_antwort("a1", "claude-haiku-5-5", input_tokens=60_000,
                          cache_read_input_tokens=30_000,
                          ephemeral_1h_input_tokens=10_000) + "\n",
                 encoding="utf-8")
    je, _, _ = kosten.sitzung_messen([str(t)])
    assert list(je) == ["claude-haiku-5-5"], je
    gesamt, zeilen, unbekannt = kosten.sitzung_kosten(je)
    assert unbekannt == [] and [p for _m, p, _k, _u in zeilen] == [0.10], (
        zeilen, unbekannt)
    assert gesamt == pytest.approx((60_000 * 0.10 + 30_000 * 0.01
                                    + 10_000 * 0.20) / MIO)


def _messen(tmp_path, *zeilen, logs=()):
    t = tmp_path / "sitzung.jsonl"
    t.write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    for name, inhalt in logs:
        ziel = tmp_path / ".ralph-logs" / name
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(json.dumps(inhalt), encoding="utf-8")
    umgebung = dict(os.environ)
    umgebung.pop("TEAM_PREISE", None)
    return subprocess.run([sys.executable, str(KOSTEN_PY), "sitzung-messen",
                           str(t)], cwd=tmp_path, capture_output=True,
                          text=True, encoding="utf-8", errors="replace",
                          env=umgebung)


def test_der_anteil_des_hilfslesers_steht_im_betrag(tmp_path):
    """Der Feldfall aus `Feld I`: eine Sitzung auf Opus 5.5 mit einem
    Hilfsleser auf Haiku 5.5. Vorher: "ohne Preis, nicht im Betrag", Exit 2
    und trotzdem eine Buchungszeile."""
    r = _messen(tmp_path,
                _antwort("o1", "claude-opus-5-5", input_tokens=1000,
                         output_tokens=500),
                _antwort("h1", "claude-haiku-5-5", input_tokens=20_000,
                         cache_read_input_tokens=58_000,
                         ephemeral_5m_input_tokens=7_600,
                         output_tokens=740))
    assert r.returncode == 0, r.stdout + r.stderr
    assert "claude-haiku-5-5" in r.stdout and "nicht in der Preistabelle" \
        not in r.stderr, r.stdout + r.stderr
    assert "Buchen:" in r.stdout, r.stdout


def test_ein_unbekanntes_modell_mit_token_druckt_keine_buchungszeile(tmp_path):
    """Exit 2 heisst "nicht buchen" — dann darf keine Zeile dastehen, die man
    kopiert und ausfuehrt. Vorher: Exit 2 UND `Buchen:`."""
    r = _messen(tmp_path,
                _antwort("o1", "claude-opus-5-5", input_tokens=1000,
                         output_tokens=500),
                _antwort("z1", "claude-zukunft-9", input_tokens=9_000_000))
    assert r.returncode == 2, r.stdout + r.stderr
    assert "claude-zukunft-9" in r.stderr and "9,000,000" in r.stderr, (
        f"Die Meldung nennt Modell und Zahl der Token ohne Preis nicht.\n"
        f"{r.stderr}")
    assert "Buchen:" not in r.stdout, (
        f"Exit 2 und trotzdem eine Buchungszeile (BL-371).\n{r.stdout}")
    assert "NICHT buchen" in r.stdout + r.stderr, r.stdout + r.stderr


# --- BL-339: die Eichung -----------------------------------------------------

def _feldlog(costusd=0.9936584, usage=True):
    """Der Feldlauf aus der Meldung, als Zahlen."""
    d = {"total_cost_usd": costusd,
         "modelUsage": {"claude-sonnet-5-5": {
             "inputTokens": 40, "outputTokens": 25374,
             "cacheReadInputTokens": 2219224,
             "cacheCreationInputTokens": 129479, "costUSD": costusd}}}
    if usage:
        d["usage"] = {"cache_creation": {"ephemeral_5m_input_tokens": 0,
                                         "ephemeral_1h_input_tokens": 129479}}
    return d


def test_der_feldlauf_reproduziert_sich(tmp_path):
    """(iii) input 40, output 25374, cache_read 2219224, 1h-Write 129479,
    `total_cost_usd` 0,9936584 — mit 0,05 auf sechs Stellen. Vorher: 2,8 %
    daneben."""
    log = tmp_path / "stufe-43.json"
    log.write_text(json.dumps(_feldlog()), encoding="utf-8")
    befunde = kosten.preise_nachrechnen([str(log)])
    assert len(befunde) == 1 and befunde[0][3] < 1e-6, befunde


def _gattungslog(i, faktor=0.05):
    """Ein Opus-5-Log, abgerechnet mit HALBEM Cache-Read-Satz; Cache-Read das
    Zehnfache des Cache-Writes, die Laufzeit 1h in `usage.cache_creation`."""
    cw = 100_000 + 1000 * i
    cr, out, inp = 10 * cw, 20_000, 500
    usd = (inp + 5 * out + 2 * cw + faktor * cr) * 5.00 / MIO
    return {"total_cost_usd": usd,
            "usage": {"cache_creation": {"ephemeral_5m_input_tokens": 0,
                                         "ephemeral_1h_input_tokens": cw}},
            "modelUsage": {"claude-opus-5": {
                "inputTokens": inp, "outputTokens": out,
                "cacheReadInputTokens": cr, "cacheCreationInputTokens": cw,
                "costUSD": usd}}}


def test_ein_falscher_faktor_ist_nicht_mehr_geeicht(tmp_path):
    """(iv) Die Gattungsprobe: zehn Logs eines Modells, abgerechnet mit
    halbem Cache-Read-Satz. Das Intervall [5m,1h] verschluckte den Fehler —
    die Laufzeit steht aber im Log. Vorher: "✓ Preistabelle geeicht",
    Exit 0."""
    logs = [(f"stufe-{i}.json", _gattungslog(i)) for i in range(10)]
    r = _messen(tmp_path, _antwort("o1", "claude-opus-5", input_tokens=1000,
                                   output_tokens=500), logs=logs)
    assert "Preistabelle stimmt nicht mehr" in r.stderr, r.stdout + r.stderr
    assert r.returncode == 2, r.stdout + r.stderr
    assert "Buchen:" not in r.stdout, r.stdout


def _zweimodell_log(i, sonnet_faktor):
    """Opus 5 mit viel Cache-Write (weites Intervall) und Sonnet 5.5 ohne
    Cache — je Modell abgerechnet (`costUSD`), ohne `usage`. Der Betrag des
    ganzen Logs liegt im Intervall, der von Sonnet nicht."""
    opus_cw = 400_000
    opus = (1000 + 5 * 10_000 + 2 * opus_cw) * 5.00 / MIO
    sonnet_tabelle = (20_000 + 5 * 4000) * 2.00 / MIO
    sonnet = sonnet_tabelle * sonnet_faktor
    return {"total_cost_usd": opus + sonnet,
            "modelUsage": {
                "claude-opus-5": {"inputTokens": 1000, "outputTokens": 10_000,
                                  "cacheCreationInputTokens": opus_cw,
                                  "costUSD": opus},
                "claude-sonnet-5-5": {"inputTokens": 20_000 + i,
                                      "outputTokens": 4000,
                                      "costUSD": sonnet * (1 + i / 1e6)}}}


def test_geurteilt_wird_je_modell(tmp_path):
    """(b) Sonnet 5.5 laeuft nie allein, ist je Modell 20 % zu teuer
    abgerechnet, und der Betrag jedes Logs liegt trotzdem im Intervall, weil
    Opus' Cache-Write es weitet. Je Log geurteilt: geeicht. Je Modell: jeder
    Sonnet-Anteil weicht ab."""
    logs = [(f"stufe-{i}.json", _zweimodell_log(i, 1.2)) for i in range(5)]
    r = _messen(tmp_path, _antwort("o1", "claude-opus-5", input_tokens=1000,
                                   output_tokens=500), logs=logs)
    assert "Preistabelle stimmt nicht mehr" in r.stderr, r.stdout + r.stderr
    assert "claude-sonnet-5-5" in r.stderr, r.stderr
    assert r.returncode == 2


def test_uebersprungene_laeufe_werden_genannt(tmp_path):
    """(c) Ein Log mit einem Modell ohne Preis faellt nicht mehr still aus
    der Eichung: Die Ausgabe nennt, wie viele Laeufe nicht (ganz)
    nachgerechnet sind und an welchem Modell es liegt. Der bekannte Anteil
    wird je Modell trotzdem geprueft."""
    feld = _feldlog()
    feld["modelUsage"]["claude-zukunft-9"] = {"inputTokens": 1000,
                                              "costUSD": 0.01}
    feld["total_cost_usd"] += 0.01
    r = _messen(tmp_path, _antwort("o1", "claude-sonnet-5-5", input_tokens=10,
                                   output_tokens=10),
                logs=[("stufe-1.json", feld), ("stufe-2.json", _feldlog())])
    ausgabe = r.stdout + r.stderr
    assert "1 von 2" in ausgabe and "claude-zukunft-9" in ausgabe \
        and "nicht" in ausgabe, ausgabe
    assert r.returncode == 0, ausgabe
