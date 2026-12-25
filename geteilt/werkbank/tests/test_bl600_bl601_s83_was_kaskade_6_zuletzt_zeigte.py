"""Skizze H, Welle S83 (Kit-BL-600 und Kit-BL-601): was der letzte Lauf von Kaskade 6 im ersten Projekt in
JavaScript zeigte, bevor der Owner das Projekt abschloss.

DER ANLASS
    Der Owner am 2026-12-25: „Du darfst die letzte Kaskade analysieren und das Projekt dann abschließen, alle noch
    verbliebenen Erkenntnisse ins Teamkit zurückspielen und dann das Projekt löschen.“ Kaskade 6 lief mit Welle S82
    durch: plan in 17 Minuten ohne leere Antwort, drei Stufen je im ersten Versuch, ein Fund von Marv, behoben per
    Frank-Fix, Handabnahme A. Zwei Stellen zeigten etwas, das das Kit noch nicht trug:
    - Der neue Fund hieß HM-8. Dieselbe Nummer trug der Entwurf einer Vermutung von Marv aus Kaskade 5 (legalZuege
      ohne Nullprüfung): Eine Vermutung kommt nicht ins Beutebuch, ihre Nummer blieb frei, der nächste Fund bekam sie.
      Der Mensch hatte die Vermutung nach Kaskade 5 verworfen; die Notiz trug die Zeile „Verworfen: 2026-12-23 —
      Entscheid des Menschen: nicht weiter verfolgen“. fakten zeigte unter „Offen nach dem letzten Closeout“ aber nur
      die Antwort 5 von damals, mit „Offene Vermutung von Marv: Entwurf HM-8“. Der Berater schrieb in Antwort 3, in
      Antwort 5 und ins Doc, die Vermutung sei als Fund HM-8 aufgetaucht und eingelöst (Kit-BL-600).
    - Die Handabnahme sagte: „Spiele ein paar Züge (Schwarz und Weiß abwechselnd), bis ein Spieler keinen legalen Zug
      hat.“ Mit dem Code des Feldes in 3000 Zufallspartien gemessen: Ein Passen kam nur in 35 von 100 Partien vor, im
      Median erst nach dem 59. Zug. Der Mensch probierte 20 Minuten (Kit-BL-601).

WAS HIER GEPRUEFT WIRD
    (1) Ein Entwurf in einer Notiz ist nur dann ein Fund des Beutebuchs, wenn Nummer und Titel stimmen; trägt die
        Nummer dort einen anderen Fund, sagen Antwort 3 und 5 das.
    (2) Unter „Offen nach dem letzten Closeout“ steht je Notiz, die Antwort 5 von damals nennt, was seither zu ihr
        entschieden ist und ob ihre Nummer inzwischen ein anderer Fund trägt.
    (3) Die Handabnahme verspricht einen seltenen Zustand nicht nach „ein paar Zügen“; Briefing und Howto sagen es.
"""
import os
from pathlib import Path

import pytest

import fakten
import frankfix
import handabnahme
import test_bl438_bl439_s22_abschluss as s22
from test_bl487_s43_handabnahme import _kaskade

KIT = Path(fakten.__file__).resolve().parents[2]
NOTIZ = "marv/team-kaskade-9-alt-punkt-1.md"
ENTSCHIEDEN = "Verworfen: 2026-12-23 — Entscheid des Menschen: nicht weiter verfolgen"
VORIGE = ("# Fragen zum Closeout von Kaskade 9\n\n## 1. Stufen\n\nAntwort:\neins\n\n## 2. Bauweg\n\nAntwort:\nzwei\n\n"
          "## 3. Closeout-Funde\n\nAntwort:\ndrei\n\n## 4. Release-Strategie\n\nAntwort:\nvier\n\n"
          "## 5. Offene operative Schritte\n\nAntwort:\n- Offene Vermutung von Marv: Entwurf HM-3 — legalZuege-Ergebnis "
          f"ohne Nullprüfung (Notiz `{NOTIZ}`); ohne roten Test belegt sie keinen Fehler. Frage an den Menschen: A "
          "(empfohlen) — nicht weiter verfolgen; B — als Skizze in die Roadmap.\n")


def _notiz(name, entwurf, entscheid=""):
    """Eine Notiz von Marv mit einem Entwurf, wie werkbank.py marv sie schreibt; mit entscheid die Zeile, die
    werkbank.py frankfix anhängt."""
    pfad = Path(os.environ["WERKBANK_NOTIZEN"]) / name  # conftest: eigene Notizen
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(f"# Vermutung Marv lokal: Punkt 1\n\nGrund: kein roter Test (Code 6): Der Test schlägt ohne Fix "
                    f"nicht fehl (Code 0)\n\n## Punkt\n\nx\n\n## Antwort\n\n### {entwurf}\n- **Status**: an Frank "
                    "übergeben\n" + (f"\n{entscheid}\n" if entscheid else ""), encoding="utf-8")
    return pfad


def _projekt_mit_voriger(repo, entscheid=ENTSCHIEDEN, entwurf="HM-3 — legalZuege-Ergebnis ohne Nullprüfung"):
    """Kaskade 10 mit dem Fund HM-3 („Die Probe liefert 2“) und einem Closeout von Kaskade 9, dessen Antwort 5 eine
    Vermutung mit dem Entwurf HM-3 offen nennt; ihre Notiz trägt den Entscheid des Menschen."""
    s22._projekt(repo)
    s22._schreibe(repo, "plans/kaskade-9-abschluss-fragen.md", VORIGE)
    s22._git(repo, "add", "-A")
    s22._git(repo, "commit", "-qm", "docs(plan): Antworten Kaskade 9")
    _notiz(NOTIZ, entwurf, entscheid)


# --- (1) ein Entwurf ist nur mit Nummer und Titel ein Fund des Beutebuchs ---------------------------------------------

BUCH = {"HM-8": {fakten.TITEL: "schritt wirft im selbst erzeugten Passzustand eine RangeError", "Status": "erledigt"}}


def test_dieselbe_nummer_mit_anderem_titel_ist_ein_anderer_fund():
    entwurf = "HM-8 — legalZuege-Ergebnis ohne Nullprüfung"
    assert not fakten.entwurf_im_buch(entwurf, BUCH)
    assert fakten.anderer_fund(entwurf, BUCH) == "schritt wirft im selbst erzeugten Passzustand eine RangeError"
    stand = fakten.stand_des_entwurfs(entwurf, BUCH)
    assert stand.startswith("steht nicht im Beutebuch, sein Status gilt nicht; HM-8 ist dort ein anderer Fund "
                            "(schritt wirft im selbst erzeugten Passzustand eine RangeError): "), stand
    assert stand.endswith("und eingelöst hat er die Vermutung nicht (Kit-BL-600)"), stand


def test_derselbe_fund_steht_im_beutebuch():
    entwurf = "HM-8 —  Schritt wirft im selbst erzeugten  Passzustand eine RangeError "
    assert fakten.entwurf_im_buch(entwurf, BUCH), "Leerraum und Großschreibung zählen nicht"
    assert fakten.anderer_fund(entwurf, BUCH) == ""
    assert fakten.stand_des_entwurfs(entwurf, BUCH) == "steht im Beutebuch"


def test_eine_freie_nummer_bleibt_wie_bisher():
    entwurf = "HM-9 — etwas Neues"
    assert not fakten.entwurf_im_buch(entwurf, BUCH) and fakten.anderer_fund(entwurf, BUCH) == ""
    assert fakten.stand_des_entwurfs(entwurf, BUCH) == "steht nicht im Beutebuch, sein Status gilt nicht"


def test_das_beutebuch_traegt_die_titel(git_repo):
    s22._projekt(git_repo)
    assert fakten.main([s22.PLAN, "3"], git_repo) == 0  # setzt die Wurzel
    buch = fakten.beutebuch()
    assert buch["HM-3"][fakten.TITEL] == "Die Probe liefert 2", buch
    assert buch["HM-3"]["Status"].startswith("an Mensch eskaliert"), buch


def test_antwort_3_nennt_den_anderen_fund(git_repo, capsys):
    """Eine Vermutung dieser Kaskade, deren Entwurf die Nummer trägt, die im Beutebuch ein anderer Fund hat."""
    s22._projekt(git_repo)
    stamm = Path(s22.PLAN).stem
    _notiz(f"marv/{stamm}-punkt-1.md", "HM-3 — Ein ganz anderer Fehler")
    aus = s22._fakten(git_repo, capsys, "3")
    zeilen = aus.split("\n")
    i = next(i for i, z in enumerate(zeilen) if z.startswith(f"- marv/{stamm}-punkt-1.md: "))
    entwurf = next(z for z in zeilen[i:i + 4] if z.startswith("  Entwurf HM-3 — Ein ganz anderer Fehler: "))
    assert "HM-3 ist dort ein anderer Fund (Die Probe liefert 2)" in entwurf and "(Kit-BL-600)" in entwurf, entwurf
    assert "steht im Beutebuch" not in entwurf.replace("steht nicht im Beutebuch", ""), entwurf


def test_antwort_5_fragt_weiter_und_nennt_den_anderen_fund(git_repo, capsys):
    s22._projekt(git_repo)
    stamm = Path(s22.PLAN).stem
    _notiz(f"marv/{stamm}-punkt-1.md", "HM-3 — Ein ganz anderer Fehler")
    aus = s22._fakten(git_repo, capsys, "5")
    zeile = next(z for z in aus.split("\n") if z.startswith(f"- marv/{stamm}-punkt-1.md: "))
    assert ("; Entwurf HM-3 — Ein ganz anderer Fehler, nicht im Beutebuch (HM-3 ist dort ein anderer Fund: Die Probe "
            "liefert 2; die Nummer eines Entwurfs ist nur vorgemerkt, Kit-BL-600). ") in zeile, zeile
    assert zeile.endswith(fakten.VERMUTUNG_FRAGE), "die Frage an den Menschen bleibt"


# --- (2) was seither zu einer Notiz aus dem letzten Closeout entschieden ist ------------------------------------------

def test_die_marken_sind_die_von_frankfix():
    assert set(fakten.ENTSCHIEDE) == {frankfix.MARKE, frankfix.VERWORFEN, frankfix.GEPRUEFT}


def test_der_letzte_entscheid_zaehlt():
    text = (f"# Vermutung\n\n## Antwort\n\n### HM-1 — x\n\nGeprüft: 2026-12-20 — zeigt sich nicht\n\n{ENTSCHIEDEN}\n")
    assert fakten.entscheid(text) == ("vom Menschen verworfen", ENTSCHIEDEN)
    assert fakten.entscheid("# Vermutung\n\nGrund: x\nVerworfen:ohne Leerzeichen\n") is None


def test_der_fall_aus_dem_feld(git_repo, capsys):
    """Der Entscheid steht in der Notiz, und ihre Nummer trägt jetzt ein anderer Fund: beides steht unter „Offen nach
    dem letzten Closeout“, in Antwort 3 wie in Antwort 5."""
    _projekt_mit_voriger(git_repo)
    for antwort in ("3", "5"):
        aus = s22._fakten(git_repo, capsys, antwort)
        zeilen = aus.split("\n")
        i = next(i for i, z in enumerate(zeilen) if z.startswith("Offen nach dem letzten Closeout (K9, Antwort 5)"))
        assert zeilen[i + 1] == (
            f"- Notiz {NOTIZ}: vom Menschen verworfen ({ENTSCHIEDEN}): nicht mehr offen; eingelöst hat sie diese "
            "Kaskade nicht; ihr Entwurf HM-3 ist nicht der Fund HM-3 im Beutebuch (Die Probe liefert 2): Die Nummer "
            "eines Entwurfs ist nur vorgemerkt, der nächste Fund bekam sie (Kit-BL-600)."), zeilen[i:i + 3]


def test_ohne_entscheid_und_ohne_andere_nummer_bleibt_es_still(git_repo, capsys):
    _projekt_mit_voriger(git_repo, entscheid="", entwurf="HM-4 — legalZuege-Ergebnis ohne Nullprüfung")
    aus = s22._fakten(git_repo, capsys, "3")
    assert "Kit-BL-600" not in aus and f"- Notiz {NOTIZ}" not in aus, aus[-1500:]


def test_nur_der_entscheid(git_repo, capsys):
    _projekt_mit_voriger(git_repo, entwurf="HM-4 — legalZuege-Ergebnis ohne Nullprüfung")
    aus = s22._fakten(git_repo, capsys, "3")
    assert (f"- Notiz {NOTIZ}: vom Menschen verworfen ({ENTSCHIEDEN}): nicht mehr offen; eingelöst hat sie diese "
            "Kaskade nicht (Kit-BL-600).") in aus.split("\n"), aus[-1500:]


def test_nur_die_andere_nummer(git_repo, capsys):
    _projekt_mit_voriger(git_repo, entscheid="")
    aus = s22._fakten(git_repo, capsys, "3")
    assert (f"- Notiz {NOTIZ}: ihr Entwurf HM-3 ist nicht der Fund HM-3 im Beutebuch (Die Probe liefert 2): Die "
            "Nummer eines Entwurfs ist nur vorgemerkt, der nächste Fund bekam sie (Kit-BL-600).") in aus.split("\n")


def test_eine_notiz_die_fehlt_bleibt_still():
    assert fakten.notizen_im_text("Notiz `marv/gibt-es-nicht.md` und harry/auch-nicht.md", BUCH) == []
    assert fakten.notizen_im_text("", BUCH) == [] and fakten.notizen_im_text(None, BUCH) == []


# --- (3) die Handabnahme verspricht einen seltenen Zustand nicht --------------------------------------------------------

def test_der_satz_zum_seltenen_zustand():
    satz = " ".join(handabnahme.SELTEN.split())
    for teil in ("Braucht eine Zusage einen Zustand, der im Gebrauch selten oder erst spät kommt",
                 "nur in einer von drei Partien, und meist erst kurz vor Schluss",
                 "versprichst du ihn nicht nach „ein paar Zügen“",
                 "kommt er nicht, antwortet der Mensch C, nicht A",
                 "nennst du nur, wenn ein Test oder der Auftrag ihn belegt", "(Kit-BL-601)"):
        assert teil in satz, (teil, satz)


def test_die_handabnahme_sagt_es(git_repo, capsys):
    _kaskade(git_repo, 1)
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert "\n" + handabnahme.SELTEN + "\n" in aus, aus[-3000:]
    assert aus.index(handabnahme.SELTEN) < aus.index("2. Dann fährst du werkbank.py handabnahme noch einmal"), \
        "der Satz gehört zu Punkt 1, vor die Prüfung"


def test_das_briefing_sagt_es():
    briefing = KIT / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Das Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("Braucht eine Zusage einen Zustand, der selten oder erst spät kommt (etwa ein Passen im Brettspiel), "
            "verspricht der Schritt ihn nicht nach „ein paar Zügen“, sondern sagt ehrlich, wie lange es etwa dauert; "
            "kommt der Zustand nicht, antwortet der Mensch C (Kit-BL-601).") in text


def test_das_howto_zeigt_es_mit_beispiel():
    howto = KIT / "doku" / "howto-lokal-mit-cline.md"
    if not howto.is_file():
        pytest.skip("Das Howto liegt hier nicht (Installation des Projekts)")
    text = " ".join(howto.read_text(encoding="utf-8").split())
    assert "**Wenn etwas selten kommt.**" in text
    assert "Spiel eine Partie bis zum Ende. Ein Passen kommt nicht in jeder Partie" in text
    assert "antwortest du **C** (später), nicht A" in text
