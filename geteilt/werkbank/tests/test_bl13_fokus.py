"""Abnahme K16, Stufe 5 (BL-13): Der Fokus nennt den Weg; die Titel kommen aus den Überschriften, auch für
Cloud-Stufen ohne bauauftrag-Zaun. Unter tmp_path."""
import aushaertung

PLAN = "plans/team-kaskade-9-probe.md"
KOPF = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n**Typ:** Bau\n**Stufen:** 1–4\n"
        "**Auftrag:** Probe\n**Vorbild:** keins\nRALPH_CAP=4\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")
ZAUN = "```bauauftrag\naendern: src/modul.py\nabnahme: tests/test_modul_{n}.py\n```\n"
FOKUS = "\n## Red-Team-Fokus\n\n```fokus\nnaht: Die Werkbank.\n```\n"
TITEL = "(1) Titel 1; (2) Titel 2; (3) Titel 3; (4) Titel 4. "
NAEHTE = "Prüfe die Nähte zu bestehenden Verträgen: (1) Die Werkbank."


def _plan(tmp_path, lokal):
    stufen = "".join(f"\n## Stufe {n} — Titel {n}\n\nText.\n\n" + (ZAUN.format(n=n) if n <= lokal else "")
                     for n in (1, 2, 3, 4))
    (tmp_path / "plans").mkdir(exist_ok=True)
    (tmp_path / PLAN).write_text(KOPF + stufen + FOKUS, encoding="utf-8")
    return PLAN


def test_gemischt(tmp_path):
    assert aushaertung.fokus(tmp_path, _plan(tmp_path, 2), 2) == (
        "Kaskade 9 (Probe): 4 Stufen, 1 bis 2 lokal, 3 bis 4 in der Cloud (Ralph), je ein Commit "
        "feat(stufeN): " + TITEL + NAEHTE)


def test_entfernt(tmp_path):
    assert aushaertung.fokus(tmp_path, _plan(tmp_path, 0), 0) == (
        "Kaskade 9 (Probe): 4 Stufen in der Cloud (Ralph), je ein Commit feat(stufeN): " + TITEL + NAEHTE)


def test_lokal_wie_bisher(tmp_path):
    plan = _plan(tmp_path, 4)
    assert aushaertung.fokus(tmp_path, plan) == aushaertung.fokus(tmp_path, plan, 4) == (
        "Kaskade 9 (Probe): 4 lokale Stufen, je ein lokaler Commit feat(stufeN): " + TITEL + NAEHTE)


def test_kein_hochkomma(tmp_path):
    assert aushaertung.fokusfehler(aushaertung.fokus(tmp_path, _plan(tmp_path, 2), 2)) == []
