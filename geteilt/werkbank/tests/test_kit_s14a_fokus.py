"""Skizze H, Welle S14a (BL-413): Der Fokus nimmt eine Naht an, die das Skript mit seiner Endung nennt.

DER ANLASS (2026-12-10)
    Im fünften Plan in Bash in `Feld J` (Kaskade 1, lokal) kamen Schnitt und alle sechs Vorlagen in Form, der Fokus in
    keinem der drei Versuche: Das Modell schrieb jede der 7 Nähte als naht: status.sh.<funktion>: …, das Kit verlangt
    status.<funktion>, und die Meldung sagte nur „nicht in der Form modul.funktion: text“. Der Lauf endete mit Exit 6,
    bevor ein Plan geschrieben war. Der Owner, wörtlich: „Kit verbessern (S14), heute neu planen (Recommended)“.

WAS HIER GEPRUEFT WIRD
    (1) planer.fokus_lesen schreibt eine Naht, die eine Datei aus dem Schnitt mit ihrer Endung nennt, ohne Endung; in
        Bash und in Python, auch für ein Skript mit Bindestrich. Die anderen Zeilen bleiben, wie sie sind.
    (2) Eine Endung, die zu keiner Datei des Schnitts passt, und jeder andere Formfehler bleiben Fehler, mit der
        Meldung von bisher; ohne Schnitt ändert sich nichts.
    (3) Ein ganzer Lauf in Bash mit so einem Fokus schreibt den Plan mit den Nähten ohne Endung, und
        aushaertung.naht_pruefen findet darin nichts.
"""
import shutil
from types import SimpleNamespace

import pytest

import abnahmetest
import aushaertung
import bauauftrag
import lmrest
import lmsteuerung
import planer
import wege

MIT_BASH = pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")
S = chr(0x2014)
Z = "`" * 3
AUF, ZU = chr(0x201E), chr(0x201C)
BASH = wege.SPRACHEN["bash"]
SCHNITT = [{"nr": 1, "titel": "Status", "datei": "src/status.sh", "neu": True, "funktionen": [], "inhalt": "s."},
           {"nr": 2, "titel": "Einstieg", "datei": "src/haus-assistent.sh", "neu": False, "funktionen": ["start"],
            "inhalt": "e."}]
# der Fall aus `Feld J`, gekürzt: jede Naht mit .sh
FOKUS = (f"{Z}fokus\nnaht: status.sh.read_debian_version: Sie liest VERSION_ID und schreibt debian: <Nummer>.\n"
         "naht: haus-assistent.sh.start: Bei status ruft sie status.sh auf.\n"
         "bewusst: status.sh.read_debian_version liest nur eine Datei.\nmarv: leere Datei, fehlendes Feld\n"
         f"{Z}\n")


# --- (1) die Naht ohne Endung ---------------------------------------------------------------------------------------

def test_eine_naht_mit_der_endung_einer_datei_aus_dem_schnitt_steht_ohne_sie_da():
    assert planer.fokus_lesen(FOKUS, SCHNITT) == [
        "naht: status.read_debian_version: Sie liest VERSION_ID und schreibt debian: <Nummer>.",
        "naht: haus-assistent.start: Bei status ruft sie status.sh auf.",
        "bewusst: status.sh.read_debian_version liest nur eine Datei.",
        "marv: leere Datei, fehlendes Feld"]
    python = [{"nr": 1, "datei": "src/zahl.py", "neu": True}]
    assert planer.fokus_lesen("naht:zahl.py.wert: liefert 1.\n", python) == ["naht: zahl.wert: liefert 1."]
    assert planer.fokus_lesen("naht: zahl.wert: liefert 1.\n", python) == ["naht: zahl.wert: liefert 1."], \
        "Ohne Endung wie bisher."


# --- (2) was ein Fehler bleibt --------------------------------------------------------------------------------------

@pytest.mark.parametrize("naht", ["status.py.read: liest.", "andere.sh.read: liest.", "status.sh.read liest."])
def test_eine_fremde_endung_und_andere_formfehler_bleiben_fehler(naht):
    with pytest.raises(planer.NichtInForm, match="nicht in der Form modul.funktion: text"):
        planer.fokus_lesen(f"naht: {naht}\n", SCHNITT)


def test_ohne_schnitt_aendert_sich_nichts():
    assert planer.fokus_lesen(FOKUS)[0] == ("naht: status.sh.read_debian_version: Sie liest VERSION_ID und schreibt "
                                            "debian: <Nummer>.")


# --- (3) ein ganzer Lauf --------------------------------------------------------------------------------------------

class _Sitzung:
    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        return 0.0


@MIT_BASH
def test_ein_lauf_mit_endungen_im_fokus_schreibt_den_plan_ohne_sie(tmp_path, monkeypatch):
    w = tmp_path / "projekt"
    (w / "src").mkdir(parents=True)
    (w / "werkbank.toml").write_text('[techstack]\nstack = "bash"\n', encoding="utf-8")
    (w / "pyproject.toml").write_text('[tool.pytest.ini_options]\ntestpaths = ["tests"]\n', encoding="utf-8")
    ort, plan = "plans/team-kaskade-1-stand/auftrag.md", "plans/team-kaskade-1-stand.md"
    (w / ort).parent.mkdir(parents=True)
    (w / ort).write_text("**Plan:** Kaskade 1 " + S + " Stand\n**Typ:** Produkt\n**Auftrag:** zeigt den Stand.\n"
                         f"**Vorbild:** keins\n---\n\n## Schnittstelle\n\n- src/status.sh (neu) schreibt "
                         f"{AUF}Debian-Version: 13{ZU}.\n", encoding="utf-8")
    skript = ('#!/usr/bin/env bash\nset -euo pipefail\n\n# Die Version.\nversion() {\n    echo "Debian-Version: 13"\n'
              '}\n\nif [[ "${BASH_SOURCE[0]}" == "$0" ]]; then\n    version\nfi\n')
    antworten = {"schnitt": [f"## Stufe 1 {S} Version\nneu: src/status.sh\nfunktion: version\ninhalt: die Version.\n"],
                 "vorlage": [f"**Umsetzung:** neu.\n\n{Z}bash\n{skript}{Z}"],
                 "fokus": [f"{Z}fokus\nnaht: status.sh.version: gibt die Version aus.\n{Z}\n"]}
    vorgaben, anfragen = planer.vorgaben(BASH, w), []

    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        was = next(was for was in ("runde", "vorlage", "schnitt", "fokus") if text.startswith(vorgaben[was]))
        anfragen.append(was)
        return SimpleNamespace(text=antworten[was].pop(0), prompt_token=1, ausgabe_token=1, denk_token=0,
                               einlesen_s=0.0, erzeugen_s=0.0)

    def abnahme_lokal(wurzel, plan_, stufe, **weiter):
        quelle = wurzel / bauauftrag.lies(wurzel, plan_, stufe, "bash").abnahme[0].quelle
        quelle.parent.mkdir(parents=True, exist_ok=True)
        quelle.write_text("import subprocess\nfrom pathlib import Path\n\nWURZEL = Path(__file__).resolve().parents[1]"
                          "\n\n\ndef test_status():\n    r = subprocess.run(['bash', str(WURZEL / 'src' / 'status.sh')], "
                          "capture_output=True, text=True)\n    assert r.stdout == 'Debian-Version: 13\\n'\n",
                          encoding="utf-8")
        return {"code": 0, "geschrieben": [str(quelle)], "uebersprungen": [], "fehler": []}

    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    monkeypatch.delenv("WERKBANK_OPENROUTER", raising=False)
    code, meldung = planer.lauf(w, ort)
    assert code == 0, meldung
    assert anfragen == ["schnitt", "vorlage", "fokus"], "Der Fokus kam im ersten Versuch in Form."
    text = (w / plan).read_text(encoding="utf-8")
    assert "\nnaht: status.version: gibt die Version aus.\n" in text and "status.sh.version" not in text
    assert aushaertung.naht_pruefen(w, plan) == []
