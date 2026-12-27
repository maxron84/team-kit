"""Welle S36 (Kit-BL-469 bis Kit-BL-473): Was Kaskade 6 in `Feld K` zeigte. Der Owner: „Weiter nach plan.“ Die
Kaskade füllte vier Stufen (S32 griff), und die volle Suite lief nach dem Bau (S35). Es hakte an anderen Stellen:

(1) BL-469: Nach einem Strg+C im Bau hielt die Sequenz bei jedem neuen Anlauf an (Exit 3); das Verhalten prüft
    `geteilt/tests/test_bl469_s36_abbruch_lokal.py` auf beiden Bahnen.
(2) BL-470: Eine Kit-Meldung lag uncommittet; `stand` nannte sie nur unter „Arbeitsbaum“, der Berater ließ sie liegen,
    und der Start hielt an (Exit 42). Der nächste Schritt nennt jetzt jede Datei, die kein Schritt nennt.
(3) BL-471: Zwei Funde gingen an den Menschen; einer verlangte eine dritte Abfrage, die der Auftrag mit einem Entscheid
    des Menschen ausschloss. Der Berater empfahl, Axels Fix-Plan in einer neuen Kaskade umzusetzen. `stand` und das Briefing lassen eskalierte Funde jetzt erst gegen die Entscheide lesen.
(4) BL-472: abschluss lief ein zweites Mal, nachdem das Doc stand; der Mensch meldete „exit 2“, und der Berater suchte
    sechs Minuten. Der Halt steht jetzt im Protokoll, `stand` zeigt ihn.
(5) BL-473: Der erste Plan hielt nach 16 Minuten an, weil der Auftrag die Tests der Hilfe nicht nannte; der Berater
    hatte nur nach Tests einer anderen Ausgabe gesucht. Das Briefing sagt, wie er sie findet.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import stand

WURZEL = Path(__file__).resolve().parents[3]
WERKBANK = Path(__file__).resolve().parent.parent
PLAN = "plans/team-kaskade-6-probe.md"
PFADE = {"plan": PLAN, "fragen": "plans/kaskade-6-abschluss-fragen.md", "doc": "plans/kaskade-6-abschluss.md"}
STAMM = PLAN[:-3]
KOPF = ("# Kaskade 6 — Probe\n\n**Plan:** Kaskade 6 — Probe\n**Typ:** Bau\n**Stufen:** 1–2\n"
        "**Auftrag:** Probe\n**Vorbild:** keins\nRALPH_CAP=2\nBUDGET_EMPFEHLUNG_USD=0\n\n---\n\n"
        "## Stufe 1 — a\n\n## Stufe 2 — b\n")


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _schreibe(repo, name, inhalt):
    p = Path(repo) / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(inhalt, encoding="utf-8")
    return p


def _kaskade_6(repo):
    """Auftrag, Plan, Sequenz und Skript committet, keine Stufe gebaut: Schritt 3, wie in K6 um 23:01."""
    for name, inhalt in ((f"{STAMM}/auftrag.md", "## Entscheide\n\n- 3: A — nur zwei Abfragen\n"),
                         (PLAN, KOPF), (f"{STAMM}/sequenz.md", "# Sequenz\n"),
                         (f"{STAMM}/sequenz.sh", "#!/usr/bin/env bash\n")):
        _schreibe(repo, name, inhalt)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "docs(plan): Kaskade 6")


def _stand(repo, capsys):
    assert stand.stand(repo) == 0
    return capsys.readouterr().out


def test_sonst_offen_nennt_nur_was_kein_schritt_nennt():
    status = "\n".join(("M .budget-ledger",  # die erste Zeile ohne Leerzeichen davor: _git schneidet es ab
                        "?? plans/kit-meldungen/2026-12-14-sequenz-kette.md",
                        f"?? {STAMM}/", f" M {PLAN}", "?? plans/kaskade-6-abschluss-fragen.md",
                        " M src/werkzeug.sh", "R  alt.md -> neu.md", '?? "mit leer.md"'))
    assert stand.sonst_offen(status, PFADE, STAMM) == ["plans/kit-meldungen/2026-12-14-sequenz-kette.md",
                                                       "src/werkzeug.sh", "neu.md", "mit leer.md"]
    assert stand.sonst_offen("", PFADE, STAMM) == []


def test_stand_nennt_eine_liegengebliebene_datei_vor_dem_lauf(git_repo, monkeypatch, capsys):
    _kaskade_6(git_repo)
    monkeypatch.chdir(git_repo)
    schritt = _stand(git_repo, capsys).split("Nächster Schritt laut Briefing: ")[1]
    assert schritt.startswith("Schritt 3:") and "Sonst noch offen" not in schritt, schritt
    _schreibe(git_repo, "plans/kit-meldungen/2026-12-14-sequenz-kette.md", "# Meldung\n")
    schritt = _stand(git_repo, capsys).split("Nächster Schritt laut Briefing: ")[1]
    assert ("Sonst noch offen im Baum: plans/kit-meldungen/2026-12-14-sequenz-kette.md. Vor dem nächsten Lauf "
            "committen, eine Datei des Menschen erst auf seine Antwort; sonst hält die Startprüfung an (Exit 3), "
            "nach einem Abbruch der Wiederanlauf (Exit 42, Kit-BL-470).") in schritt, schritt
    assert "Befehl für den Menschen, wörtlich:" in schritt, "die Zeile bleibt, der Hinweis kommt dazu"


def test_stand_laesst_eskalierte_funde_gegen_die_entscheide_lesen(git_repo, monkeypatch, capsys):
    _kaskade_6(git_repo)
    monkeypatch.chdir(git_repo)
    _schreibe(git_repo, "plans/beutebuch.md", "# Beutebuch\n\n### HM-7 — EOF\n\n- **Status**: an Frank übergeben\n")
    assert "Kit-BL-471" not in _stand(git_repo, capsys), "ohne eskalierten Fund kein Hinweis"
    _schreibe(git_repo, "plans/beutebuch.md", "# Beutebuch\n\n### HM-8 — Fehlende dritte Abfrage\n\n"
              "- **Status**: an Mensch eskaliert\n")
    aus = _stand(git_repo, capsys)
    assert "Offen im Beutebuch: HM-8 (an Mensch eskaliert)" in aus, aus
    assert (f"Eskaliert: Jeden Fund vorher gegen die Entscheide im Auftrag ({STAMM}/auftrag.md) lesen. Widerspricht "
            "er einem, ist er kein Fehler des Produkts: dem Menschen vorschlagen, ihn auf überholt zu setzen, den "
            "Entscheid als Grund; keine Kaskade dafür (Kit-BL-471).") in aus, aus


def test_ein_zweiter_abschluss_steht_im_protokoll(git_repo, tmp_path, monkeypatch):
    """Der Fall aus dem Feld: Das Doc steht, abschluss läuft noch einmal; im Protokoll steht der Halt mit Grund, und
    stand zeigt ihn als letzten Eintrag."""
    _schreibe(git_repo, PLAN, KOPF)
    _schreibe(git_repo, PFADE["doc"], "# Abschluss\n")
    notizen = tmp_path / "notizen"
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    env["WERKBANK_NOTIZEN"] = str(notizen)
    r = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "abschluss", PLAN], cwd=git_repo, env=env,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 3, r.stderr
    assert "Abschluss-Doc gibt es schon" in r.stderr and "Ein früherer Lauf schrieb es" in r.stderr, r.stderr
    eintrag = json.loads((notizen / "protokoll.jsonl").read_text(encoding="utf-8").strip().split("\n")[-1])
    assert (eintrag["art"], eintrag["quelle"], eintrag["ergebnis"], eintrag["exit"]) == (
        "abschluss", PLAN, "abgelehnt", 3), eintrag
    assert eintrag["grund"] == "Abschluss-Doc gibt es schon: ein früherer Lauf schrieb es, dieser nichts", eintrag
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(notizen))
    assert stand.letzter_eintrag()["grund"] == eintrag["grund"]


def test_das_briefing_sagt_es():
    briefing = WURZEL / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("Welche Tests das sind, suchst du vorher: `grep -rln -- '<Name>' {{TEST_ORDNER}}` für jede Funktion, "
            "jeden Schalter und jeden Text einer Ausgabe, die sich ändert (etwa die Hilfe).") in text
    assert "sonst hält es nach dem Modell an (Exit 46)." in text  # Welle S90 (Kit-BL-634)
    assert ("Einen eskalierten Fund liest du vorher gegen die Entscheide im Auftrag: Widerspricht er einem, ist er "
            "kein Fehler des Produkts; du schlägst vor, ihn auf „überholt“ zu setzen, mit dem Entscheid als Grund, und "
            "keine Kaskade dafür.") in text
