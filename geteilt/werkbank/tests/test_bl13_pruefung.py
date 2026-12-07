"""Abnahme K16, Stufe 3 (BL-13): fehler_plan prüft Bauaufträge nur für Stufe 1 bis LOKAL_BIS; eine Cloud-Stufe
darf keinen bauauftrag-Zaun haben. Unter tmp_path."""
import aushaertung

PLAN = "plans/team-kaskade-9-probe.md"
KOPF = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n**Typ:** Bau\n**Stufen:** 1–3\n"
        "**Auftrag:** Probe\n**Vorbild:** keins\nRALPH_CAP=3\nLOKAL_BIS=1\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")
LOKAL = "\n## Stufe 1 — Lokal\n\nText.\n\n```bauauftrag\naendern: src/modul.py\nabnahme: tests/test_a.py\n```\n"
CLOUD = "\n## Stufe {n} — Cloud {n}\n\nRalph ändert fünf Dateien.\n\n**Promise.** `<promise>STUFE_{n}_COMPLETE</promise>`\n"
ZAUN = "\n```bauauftrag\naendern: src/x.py\nabnahme: tests/test_x.py\n```\n"


def _plan(tmp_path, text):
    (tmp_path / "plans").mkdir(exist_ok=True)
    (tmp_path / PLAN).write_text(text, encoding="utf-8")
    return PLAN


def test_cloud_stufen_ohne_bauauftrag(tmp_path):
    plan = _plan(tmp_path, KOPF + LOKAL + CLOUD.format(n=2) + CLOUD.format(n=3))
    assert aushaertung.fehler_plan(tmp_path, plan, 1) == []


def test_ohne_lokal_bis_wie_bisher(tmp_path):
    plan = _plan(tmp_path, KOPF + LOKAL + CLOUD.format(n=2) + CLOUD.format(n=3))
    fehler = aushaertung.fehler_plan(tmp_path, plan)
    assert [f[:8] for f in fehler] == ["Stufe 2:", "Stufe 3:"]
    assert all("gefunden 0" in f for f in fehler)


def test_cloud_stufe_mit_zaun(tmp_path):
    plan = _plan(tmp_path, KOPF + LOKAL + CLOUD.format(n=2) + ZAUN + CLOUD.format(n=3))
    assert aushaertung.fehler_plan(tmp_path, plan, 1) == ["Stufe 2: Cloud-Stufe (LOKAL_BIS=1) mit bauauftrag-Zaun"]


def test_alles_in_der_cloud(tmp_path):
    plan = _plan(tmp_path, KOPF + CLOUD.format(n=1) + CLOUD.format(n=2) + CLOUD.format(n=3))
    assert aushaertung.fehler_plan(tmp_path, plan, 0) == []


def test_lokale_stufe_braucht_den_zaun(tmp_path):
    plan = _plan(tmp_path, KOPF + CLOUD.format(n=1) + CLOUD.format(n=2) + CLOUD.format(n=3))
    fehler = aushaertung.fehler_plan(tmp_path, plan, 1)
    assert len(fehler) == 1 and fehler[0].startswith("Stufe 1:") and "gefunden 0" in fehler[0]


def test_cap_wird_weiter_geprueft(tmp_path):
    kopf = KOPF.replace("RALPH_CAP=3", "RALPH_CAP=4")
    plan = _plan(tmp_path, kopf + LOKAL + CLOUD.format(n=2) + CLOUD.format(n=3))
    assert aushaertung.fehler_plan(tmp_path, plan, 1) == ["RALPH_CAP=4, letzte Stufe 3"]
