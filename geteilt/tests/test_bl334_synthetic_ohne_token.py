#!/usr/bin/env python3
"""BL-334: `sitzung-messen` endete mit Exit 2, weil `<synthetic>`-Saetze mit
null Token als unbekanntes Modell zaehlten — und das Architekten-Briefing
liest Exit 2 als "nicht buchen".

DER FELDBEFUND (`Feld G`, 2026-10-16)
    Im Closeout war eine Aushaertungs-Sitzung nachzubuchen. `sitzung-messen`
    warnte "Modell '<synthetic>' steht nicht in der Preistabelle", druckte
    `GESAMT` und eine Buchungszeile und endete mit Exit 2. Beide
    `<synthetic>`-Saetze trugen 0 in jedem Token-Feld; die CLI schreibt den
    Namen fuer Nachrichten, die sie ohne API-Aufruf selbst erzeugt.
    `if not usage: continue` liess einen Satz mit lauter Nullen durch, weil
    das Dict nicht leer ist. Ein `<synthetic>` nach der Buchung erzeugte
    ausserdem einen Phantom-Zuwachs.

WAS GEBAUT IST (Entscheid des Owners, 2026-12-04: wie empfohlen)
    Saetze, deren fuenf Token-Zaehler alle 0 sind, zaehlen nicht — und zwar
    VOR der Dedup ueber die Nachrichten-ID, damit ein Null-Satz keine echte
    Kennung verbraucht. Ein Modell ohne Preis ist nur dann unbekannt, wenn es
    Token hat; mit Token bleibt es verboten wie heute. Bei Exit 2 gibt es
    keine Buchungszeile. Eine Token-Regel, keine Namensliste: `<synthetic>`
    kommt NICHT mit Preis 0 in die Tabelle — sie ist auch die Versionsquelle
    von `modelle`, und die Antwortzahl bliebe falsch.
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from conftest import kit_pfad

for _tools in (Path(__file__).resolve().parents[2] / "geteilt" / "tools",
               kit_pfad("tools")):
    if _tools.is_dir():
        sys.path.insert(0, str(_tools))
        break
import kosten  # noqa: E402

KOSTEN_PY = kit_pfad("tools", "kosten.py")
NULL = {"input_tokens": 0, "output_tokens": 0, "cache_read_input_tokens": 0,
        "cache_creation_input_tokens": 0,
        "cache_creation": {"ephemeral_5m_input_tokens": 0,
                           "ephemeral_1h_input_tokens": 0}}


def _zeit(minuten):
    return (datetime(2026, 10, 16, 9, 0, tzinfo=timezone.utc)
            + timedelta(minutes=minuten)).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def _satz(kennung, modell, minuten, usage):
    return json.dumps({"type": "assistant", "uuid": f"u-{kennung}",
                       "timestamp": _zeit(minuten),
                       "message": {"id": kennung, "model": modell,
                                   "usage": usage}})


def _transkript(pfad):
    """Eine echte Antwort und zwei `<synthetic>`-Null-Saetze. Der erste steht
    VOR der Antwort und traegt DIESELBE Nachrichten-ID: Zaehlte die Dedup ihn
    mit, verbrauchte er die Kennung, und die echte Antwort fiele als Duplikat
    heraus. Der zweite kommt fuenf Minuten danach — der Phantom-Zuwachs."""
    echt = dict(NULL, input_tokens=1200, output_tokens=800)
    pfad.write_text("\n".join([
        _satz("msg-1", "<synthetic>", 0, NULL),
        _satz("msg-1", "claude-opus-5-5", 0, echt),
        _satz("syn-1", "<synthetic>", 5, NULL),
    ]) + "\n", encoding="utf-8")
    return pfad


def test_null_saetze_zaehlen_nicht(tmp_path):
    """Der Feldfall ueber die Bedienoberflaeche: Exit 0, keine Warnung,
    "Antworten: 1", und eine Buchungszeile. Vorher: Exit 2 und die Warnung
    ueber `<synthetic>`."""
    t = _transkript(tmp_path / "sitzung.jsonl")
    umgebung = dict(os.environ)
    umgebung.pop("TEAM_PREISE", None)
    r = subprocess.run([sys.executable, str(KOSTEN_PY), "sitzung-messen",
                        str(t)], cwd=tmp_path, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=umgebung)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "<synthetic>" not in r.stdout + r.stderr, r.stdout + r.stderr
    assert "Antworten: 1" in r.stdout, r.stdout
    assert "Buchen:" in r.stdout, r.stdout


def test_ein_null_satz_ist_kein_zuwachs(tmp_path):
    """Ein `<synthetic>` nach dem Fensterende ist keine Antwort: Die Messung ab
    dort findet nichts. Vorher: 1 Antwort, und `sitzungen-pruefen` meldete
    "ZUWACHS seither: 0.0000 USD in 1 Antwort(en)"."""
    t = _transkript(tmp_path / "sitzung.jsonl")
    nach = datetime(2026, 10, 16, 9, 1, tzinfo=timezone.utc)
    je, n, _ = kosten.sitzung_messen([str(t)], von=nach)
    assert n == 0 and je == {}, (n, je)
    je, n, _ = kosten.sitzung_messen([str(t)])
    assert n == 1 and list(je) == ["claude-opus-5-5"], (n, je)
    assert je["claude-opus-5-5"]["input"] == 1200, (
        "Ein Null-Satz mit derselben Nachrichten-ID hat die echte Antwort "
        "verdraengt.")


def test_ein_modell_ohne_token_ist_nicht_unbekannt():
    """Die Regel ist eine Token-Regel: Ein Kuebel ohne Token macht kein
    Modell zum unbekannten — einer mit Token schon (Verbot wie heute)."""
    leer = {"<synthetic>": kosten._tokenkuebel()}
    assert kosten.sitzung_kosten(leer)[2] == []
    voll = {"claude-zukunft-9": dict(kosten._tokenkuebel(), input=5)}
    assert kosten.sitzung_kosten(voll)[2] == ["claude-zukunft-9"]


def test_sitzungen_pruefen_sagt_gebucht_statt_zuwachs(tmp_path):
    """Dieselbe Sitzung, gebucht bis nach der echten Antwort: Die Null-Saetze
    danach sind kein Zuwachs."""
    projekt = tmp_path / "projekt"
    projekt.mkdir()
    heim = tmp_path / "heim"
    ordner = (heim / ".claude" / "projects"
              / kosten.projekt_ordnername(str(projekt.resolve())))
    ordner.mkdir(parents=True)
    t = _transkript(ordner / "aaaa1111-0000.jsonl")
    alt = datetime(2026, 10, 16, 12, 0).timestamp()
    os.utime(t, (alt, alt))
    meta = {"v": 2, "quellen": [{"transkript": "aaaa1111-0000",
                                 "bis": _zeit(1), "usd": 0.0168}]}
    (projekt / ".budget-ledger").write_text(
        f"2026-10-16 | 3 | 0.0168 | abo | produkt | architekt | "
        f"Aushaertung K3 | {json.dumps(meta)}\n", encoding="utf-8")
    umgebung = dict(os.environ, HOME=str(heim), USERPROFILE=str(heim))
    for name in ("CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "TEAM_PREISE"):
        umgebung.pop(name, None)
    r = subprocess.run([sys.executable, str(KOSTEN_PY), "sitzungen-pruefen",
                        "--projekt", str(projekt), "--seit", "2026-10-01"],
                       cwd=projekt, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=umgebung)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "gebucht" in r.stdout and "ZUWACHS" not in r.stdout, r.stdout
