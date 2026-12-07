"""Abnahme K13, Stufe 7 (BL-19): aushaertung baut den Red-Team-Fokus aus dem fokus-Zaun des Plans und
den Stufentiteln und meldet Hochkomma und Zeilenende. Dazu der Fokus dieses Plans (K13)."""
from pathlib import Path

import pytest

import aushaertung

WURZEL = Path(__file__).resolve().parent.parent
K13 = "plans/team-kaskade-13-lokale-aushaertung.md"
PLAN = "plans/team-kaskade-9-probe.md"
KOPF = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n**Typ:** Bau\n**Stufen:** 1–2\n"
        "**Auftrag:** Probe\n**Vorbild:** keins\nRALPH_CAP=2\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")
ZAUN = ("\n## Red-Team-Fokus\n\n```fokus\nnaht: Die Werkbank.\nnaht: Der Leser.\n\nbewusst: kein Commit\n"
        "bewusst: nur lokal\nmarv: ein Plan ohne Kopf.\n```\n")


def _plan(tmp_path, zaun):
    stufen = "".join(f"\n## Stufe {n} — Titel {n}\n\nText.\n\n```bauauftrag\naendern: src/modul.py\n"
                     f"abnahme: tests/test_modul_{n}.py\n```\n" for n in (1, 2))
    pfad = tmp_path / PLAN
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(KOPF + stufen + zaun, encoding="utf-8")
    return PLAN


def test_fokus(tmp_path):
    assert aushaertung.fokus(tmp_path, _plan(tmp_path, ZAUN)) == (
        "Kaskade 9 (Probe): 2 lokale Stufen, je ein lokaler Commit feat(stufeN): (1) Titel 1; (2) Titel 2. "
        "Prüfe die Nähte zu bestehenden Verträgen: (1) Die Werkbank. (2) Der Leser. "
        "Bewusst so und kein Fund: kein Commit; nur lokal. Marv zusätzlich: ein Plan ohne Kopf.")


def test_fokus_nur_mit_naht(tmp_path):
    text = aushaertung.fokus(tmp_path, _plan(tmp_path, "\n```fokus\nnaht: Die Werkbank.\n```\n"))
    assert text.endswith("(2) Titel 2. Prüfe die Nähte zu bestehenden Verträgen: (1) Die Werkbank.")


@pytest.mark.parametrize("zaun", ["", ZAUN + ZAUN, "\n```fokus\nfrage: x\nnaht: y\n```\n",
                                  "\n```fokus\nbewusst: x\n```\n"])
def test_fokus_falsch(tmp_path, zaun):
    with pytest.raises(aushaertung.AushaertungFalsch):
        aushaertung.fokus(tmp_path, _plan(tmp_path, zaun))


def test_fokusfehler():
    assert aushaertung.fokusfehler("Entscheid des Owners") == []
    assert aushaertung.fokusfehler("Anna' Entscheid") == ["Hochkomma: U+0027"]
    assert aushaertung.fokusfehler("Anna’ und ‚x‘") == [
        "Hochkomma: U+2018", "Hochkomma: U+2019", "Hochkomma: U+201A"]
    assert aushaertung.fokusfehler("a\nb‛") == ["Hochkomma: U+201B", "Zeilenende"]
