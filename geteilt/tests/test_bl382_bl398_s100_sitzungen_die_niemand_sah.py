#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (die Werkzeuge sind geteilt)
"""Welle S100 (Kit-BL-382, 398): was `sitzungen-pruefen` nicht sagte.

DER ANLASS
    BL-382: Wer vor Mitternacht plante und danach zum ersten Mal buchte, dem fehlte die Warnung zu seiner ungebuchten
        Planung: Das Fenster begann am Tag der aeltesten Buchung.
    BL-398 (Feld B): Ein Closeout kam 43 Tage nach der Aushaertung. Die Agenten-CLI loescht ihre Protokolle nach 30
        Tagen, und die Pruefung meldete trotzdem "Keine Luecke".

GEPRUEFT
    Die Planung vom Vorabend steht da. Wer mit --buchen bucht, hebt das Protokoll gleich auf, aber nur in einem Ordner,
    den Git nicht aufnimmt. Was danach dazukam, findet die Pruefung auch in der aufgehobenen Fassung; was gebucht ist
    und nirgends mehr liegt, sagt sie, ohne daraus einen Fehler zu machen.
"""
import os
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl247_ledger_traegt_die_messung as h  # noqa: E402
from test_bl247_ledger_traegt_die_messung import _saubere_umgebung  # noqa: E402,F401


def _projekt(tmp_path, ignoriert=True):
    projekt, heim, ordner = h._ablage(tmp_path)
    subprocess.run(["git", "init", "-q", str(projekt)], check=True, capture_output=True)
    if ignoriert:
        (projekt / ".gitignore").write_text(".team-protokolle/\n", encoding="utf-8")
    return projekt, heim, ordner


def _gebucht(projekt, heim, *mehr):
    rc, out, err = h._cli(projekt, heim, "sitzung-messen", "--projekt", ".", "--buchen", "produkt", "--kaskade", "7",
                          *mehr)
    assert rc == 0, out + err
    return out


def test_die_planung_vom_vorabend_steht_da(tmp_path):
    """Ohne die Uhr: Die Buchung traegt den heutigen Tag, die Sitzung endete gestern um 23:58."""
    projekt, heim, ordner = h._ablage(tmp_path)
    h._sitzung(ordner / "bbbb2222-andere.jsonl", antworten=1)
    _gebucht(projekt, heim)
    heute = datetime.fromisoformat(h._zeilen(projekt)[0]["datum"])
    abend = h._sitzung(ordner / "aaaa1111-planung.jsonl", antworten=2)
    for stunden, exit_code in ((0.03, 3), (24.5, 0)):  # 23:58 am Vortag; noch einen Tag frueher zaehlt sie nicht
        zeit = (heute - timedelta(hours=stunden)).timestamp()
        os.utime(abend, (zeit, zeit))
        rc, out, err = h._cli(projekt, heim, "sitzungen-pruefen")
        assert rc == exit_code and ("aaaa1111" in out) == bool(exit_code), (stunden, out, err)


def test_wer_bucht_hebt_das_protokoll_auf(tmp_path):
    projekt, heim, ordner = _projekt(tmp_path)
    h._sitzung(ordner / "aaaa1111-planung.jsonl", antworten=2)
    assert "1 neu" in _gebucht(projekt, heim)
    kopie = projekt / ".team-protokolle" / "aaaa1111-planung.jsonl"
    assert kopie.read_bytes() == (ordner / "aaaa1111-planung.jsonl").read_bytes()


@pytest.mark.parametrize("git", [True, False])
def test_nie_in_einen_ordner_den_git_aufnimmt(tmp_path, git):
    """In einem Protokoll steht alles, was je in eine Sitzung eingefuegt wurde (Kit-BL-242)."""
    projekt, heim, ordner = _projekt(tmp_path, ignoriert=False) if git else h._ablage(tmp_path)
    h._sitzung(ordner / "aaaa1111-planung.jsonl", antworten=2)
    _gebucht(projekt, heim)
    assert not (projekt / ".team-protokolle").exists()


def test_was_danach_dazukam_steht_auch_in_der_aufgehobenen_fassung(tmp_path):
    projekt, heim, ordner = _projekt(tmp_path)
    original = h._sitzung(ordner / "aaaa1111-planung.jsonl", antworten=3)
    _gebucht(projekt, heim, "--bis", h._zeit(1))
    original.unlink()
    h._sitzung(ordner / "cccc3333-closeout.jsonl", antworten=1)
    rc, out, err = h._cli(projekt, heim, "sitzungen-pruefen")
    zeile = [z for z in out.splitlines() if "aaaa1111" in z and "ZUWACHS" in z]
    assert rc == 3 and len(zeile) == 1 and "+10.0000 USD in 2 Antwort" in zeile[0], (rc, out, err)
    assert "nicht mehr gibt" not in out, "es liegt ja noch da"


def test_aufgehoben_und_ganz_gebucht_braucht_keine_zeile(tmp_path):
    projekt, heim, ordner = _projekt(tmp_path)
    original = h._sitzung(ordner / "aaaa1111-planung.jsonl", antworten=2)
    _gebucht(projekt, heim)
    original.unlink()
    lauf = h._sitzung(ordner / "cccc3333-closeout.jsonl", antworten=1)
    rc, out, _ = h._cli(projekt, heim, "sitzungen-pruefen")
    assert rc == 3 and "aaaa1111" not in out and "cccc3333" in out, out
    lauf.unlink()


def test_was_nirgends_mehr_liegt_sagt_sie_statt_keine_luecke(tmp_path):
    projekt, heim, ordner = h._ablage(tmp_path)
    original = h._sitzung(ordner / "aaaa1111-planung.jsonl", antworten=2)
    _gebucht(projekt, heim)
    h._sitzung(ordner / "bbbb2222-naechste.jsonl", antworten=1, start=5)
    original.unlink()
    _gebucht(projekt, heim, "--addieren")
    rc, out, err = h._cli(projekt, heim, "sitzungen-pruefen")
    assert rc == 0, out + err
    assert "1 Buchung(en), deren Sitzungsprotokoll es nicht mehr gibt" in out and "nach 30 Tagen" in out, out
    assert "-- Keine Luecke in dem, was noch da ist" in out, out


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
