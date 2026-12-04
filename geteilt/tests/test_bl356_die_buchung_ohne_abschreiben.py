#!/usr/bin/env python3
"""BL-356: Die Scharfschalt-Sequenz verlangte vom Menschen Werte zum
Abschreiben, die nur das Werkzeug kennt — und schon der stehengebliebene
Platzhalter brach sie.

WAS IM FELD PASSIERT IST (`Feld B`, 2026-10-26, win32/pwsh)
    Schritt 0 der Sequenz mass die Sitzung und buchte sie, mit `<USD>` und
    `<zeit>` als Platzhaltern aus der gedruckten Buchungszeile. In pwsh
    eingefuegt endete der ganze Block mit `ParserError … The '<' operator is
    reserved for future use.` — auch Zeigerwechsel und Start liefen nicht. In
    bash eingefuegt faellt nur die Buchung aus, und der Lauf startet. Und der
    Mensch kennt die Werte nicht: „bitte automatisch ermittelt und eingesetzt".

WAS GEBAUT IST (Entscheid des Owners, 2026-12-04: wie empfohlen)
    (1) `sitzung-messen … --buchen DOMAENE --kaskade N` misst und bucht in
        einem Aufruf: jeden Vorschlag, den das Werkzeug als `Buchen:`-Zeile
        druckte, ueber denselben Weg wie `akteur-abschluss --rolle architekt`
        — mit dessen Pruefungen und dessen Meldung samt Achse (BL-143). Wo
        das Werkzeug verweigert (ungeeicht, Exit 2), bucht es nichts.
    (2) Der Architekt bucht seine Aushaertung selbst, BEVOR er die Sequenz
        ausgibt; die Sequenz traegt keine Platzhalter mehr.
    (3) In den kopierfertigen Bloecken des Architekten-Briefings, gerendert
        fuer beide Bahnen, steht kein `<` ausserhalb von Anfuehrungszeichen.
        `TEAM.md` Abschnitt 4 sagt von sich, dass er eine Gebrauchsform ist.
"""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl247_ledger_traegt_die_messung as h  # noqa: E402
from conftest import kit_pfad  # noqa: E402

BIS = h._zeit(30)


def _messen(projekt, heim, *args):
    return h._cli(projekt, heim, "sitzung-messen", "--projekt", ".", *args)


def _architekt(projekt):
    return [z for z in h._zeilen(projekt) if z["rolle"] == "architekt"]


def _sitzung(tmp_path, modell="claude-opus-5"):
    projekt, heim, ordner = h._ablage(tmp_path)
    zeilen = [h._prompt(f"Auftrag {i}", 0) for i in range(2)]
    zeilen += [h._antwort(f"m{i}", i, modell=modell) for i in range(2)]
    pfad = ordner / "aaaa1111-aushaertung.jsonl"
    pfad.write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    h._alter(pfad, 3)
    return projekt, heim


# --- (1) messen und buchen in einem Aufruf -----------------------------------

def test_buchen_bucht_genau_die_gedruckte_zeile(tmp_path):
    projekt, heim = _sitzung(tmp_path)
    rc, out, err = _messen(projekt, heim, "--bis", BIS)
    assert rc == 0, out + err
    zeile = [z for z in out.splitlines() if "Buchen:" in z]
    assert len(zeile) == 1, out
    betrag = zeile[0].split("architekt abo ")[1].split()[0]
    assert h._wert(zeile[0], "--transkript") == "aaaa1111-aushaertung", zeile
    assert h._wert(zeile[0], "--bis") == BIS, zeile
    assert _architekt(projekt) == [], "die Messung allein bucht nichts"

    rc, out, err = _messen(projekt, heim, "--bis", BIS, "--buchen", "produkt",
                           "--kaskade", "2", "--notiz", "Kaskade 2 geplant")
    assert rc == 0, out + err
    assert f"Architekt-Zeile Kaskade 2 (produkt) angelegt: {betrag} USD (abo)" \
        in out, out                                                    # BL-143
    assert "Buchen:" not in out, "mit --buchen wird gebucht, nicht gedruckt"
    zeilen = _architekt(projekt)
    assert len(zeilen) == 1, zeilen
    assert f"{float(zeilen[0]['usd']):.4f}" == betrag, zeilen
    assert zeilen[0]["kaskade"] == "2" and zeilen[0]["auth"] == "abo", zeilen
    quelle = zeilen[0]["meta"]["quellen"][0]
    assert quelle["transkript"] == "aaaa1111-aushaertung", quelle
    assert quelle["bis"] == BIS, quelle


def test_ein_schon_gebuchtes_fenster_wird_verweigert(tmp_path):
    """BL-116: Dasselbe Fenster zweimal buchen bricht ab — nicht mit 0, und
    das Ledger bleibt, wie es war."""
    projekt, heim = _sitzung(tmp_path)
    rc, out, err = _messen(projekt, heim, "--bis", BIS, "--buchen", "produkt",
                           "--kaskade", "2")
    assert rc == 0, out + err
    vorher = (projekt / ".budget-ledger").read_text(encoding="utf-8")
    rc, out, err = _messen(projekt, heim, "--von", h._zeit(-5), "--bis", BIS,
                           "--buchen", "produkt", "--kaskade", "2", "--addieren")
    assert rc != 0, out + err
    assert "Kit-BL-116" in err, err
    assert (projekt / ".budget-ledger").read_text(encoding="utf-8") == vorher


def test_ohne_zuwachs_bucht_ein_zweiter_aufruf_nichts(tmp_path):
    projekt, heim = _sitzung(tmp_path)
    for _ in range(2):
        rc, out, err = _messen(projekt, heim, "--bis", BIS, "--buchen",
                               "produkt", "--kaskade", "2")
        assert rc == 0, out + err
    assert len(_architekt(projekt)) == 1
    assert "nichts zu buchen" in out, out


def test_ungeeicht_bucht_nichts_und_endet_mit_2(tmp_path):
    """Ein Modell ohne Preis: Exit 2 wie bisher, und kein Byte im Ledger."""
    projekt, heim = _sitzung(tmp_path, modell="claude-ohne-preis-9")
    rc, out, err = _messen(projekt, heim, "--bis", BIS, "--buchen", "produkt",
                           "--kaskade", "2")
    assert rc == 2, out + err
    assert "NICHT buchen" in err, err
    assert not (projekt / ".budget-ledger").exists() or _architekt(projekt) == []


def test_buchen_verlangt_die_kaskade(tmp_path):
    """Ohne --kaskade buchte das Werkzeug auf `.ralph-plan` — vor dem
    Zeigerwechsel die VORIGE Kaskade (BL-330, „Ungeprueft")."""
    projekt, heim = _sitzung(tmp_path)
    rc, out, err = _messen(projekt, heim, "--buchen", "produkt")
    assert rc == 1 and "--kaskade" in err, out + err
    rc, out, err = _messen(projekt, heim, "--kaskade", "2")
    assert rc == 1 and "nur mit --buchen" in err, out + err


# --- (3) kein Platzhalter ausserhalb von Anfuehrungszeichen ------------------

def _marke(name):
    """Eine Platzhalter-Marke, zusammengesetzt (BL-163): ausgeschrieben
    meldete Schritt 3 von kit-test.sh diese Datei als ungefuellt."""
    return "".join(("{" * 2, name, "}" * 2))


PY, RUF, ENDUNG = _marke("PYTHON"), _marke("RUF"), _marke("ENDUNG")
BAHNEN = {"bash": {PY: "python3", RUF: "./", ENDUNG: ".sh"},
          "pwsh": {PY: "python", RUF: ".\\", ENDUNG: ".cmd"}}
BEFEHL = re.compile(r"^(python3?|\./|\.\\|git |\$env:|TEAM_|echo )")


def _ausserhalb_der_anfuehrungszeichen(zeile):
    """Die Zeichen einer Zeile, die in keinem '…'- oder "…"-Paar stehen."""
    frei, zeichen = [], None
    for c in zeile:
        if zeichen:
            if c == zeichen:
                zeichen = None
        elif c in "'\"":
            zeichen = c
        else:
            frei.append(c)
    return "".join(frei)


def befunde(text, bahn):
    """Die Zeilen der kopierfertigen Befehlsbloecke, die ein `<` ausserhalb
    von Anfuehrungszeichen tragen — gerendert fuer die Bahn."""
    for marke, wert in BAHNEN[bahn].items():
        text = text.replace(marke, wert)
    funde = []
    for m in re.finditer(r"^( *)```[^\n]*\n(.*?)^\1```", text, re.S | re.M):
        zeilen = [z.strip() for z in m.group(2).splitlines() if z.strip()]
        if not zeilen or not BEFEHL.match(zeilen[0]):
            continue
        funde += [z for z in zeilen
                  if "<" in _ausserhalb_der_anfuehrungszeichen(z)]
    return funde


def _briefing():
    pfad = kit_pfad("prompts", "rolle-architekt.md")
    if not pfad.is_file():
        pytest.skip("rolle-architekt.md liegt hier nicht")
    return pfad.read_text(encoding="utf-8")


@pytest.mark.parametrize("bahn", sorted(BAHNEN))
def test_kein_kopierfertiger_block_traegt_einen_freien_platzhalter(bahn):
    funde = befunde(_briefing(), bahn)
    assert not funde, (
        f"{bahn}: Diese Zeilen tragen ein `<` ausserhalb von "
        f"Anfuehrungszeichen — in pwsh bricht das den ganzen Block, in bash "
        f"faellt die Zeile aus (BL-356):\n  " + "\n  ".join(funde))


# Feste IDs: Die Zeilen tragen zur Laufzeit die Marke, und pytest schriebe
# sie als Fall-ID in .pytest_cache — Schritt 3 von kit-test.sh meldete die
# installierte Ablage dann als ungefuellt (die Gattung von BL-163).
@pytest.mark.parametrize("zeile, rot", [
    (f'{PY} team/tools/kosten.py x --bis <zeit>', True),
    (f'{PY} team/tools/kosten.py x --bis "<zeit>"', False),
    (f"{PY} team/tools/kosten.py x --bis '<zeit>'", False),
    (f'{PY} team/tools/kosten.py x --bis 2026-12-04T10:00:00', False),
], ids=["frei", "doppelt-gequotet", "einfach-gequotet", "ohne-platzhalter"])
def test_der_waechter_unterscheidet(zeile, rot):
    """Gegenprobe: Er wird an einem freien Platzhalter rot und an einem
    gequoteten oder fehlenden nicht (BL-14)."""
    text = f"   ```\n   {zeile}\n   ```\n"
    for bahn in BAHNEN:
        assert bool(befunde(text, bahn)) is rot, (bahn, zeile)


def test_der_architekt_bucht_vor_der_sequenz_selbst():
    """(2): Der Absatz nennt die Selbstbuchung mit `--buchen`, und die
    Sequenz beginnt nicht mehr mit einem Buchungsschritt des Menschen."""
    t = _briefing()
    assert "Ich buche selbst, der Mensch schreibt nichts ab" in t
    assert "--buchen" in t and "Kit-BL-356" in t
    kopf = t[t.index("**Scharfschalt-Sequenz ausgeben**"):]
    kopf = kopf[:kopf.index("\n   **")]
    assert "Vorher buche ich meine Sitzung selbst" in kopf, kopf
    assert "Altlasten" in kopf and "Kostenabschluss dieser Sitzung →" not in kopf


def test_team_md_abschnitt_4_nennt_sich_gebrauchsform():
    pfad = None
    for kandidat in (Path(__file__).resolve().parents[2] / "bootstrap" / "TEAM.md",
                     Path(__file__).resolve().parents[2] / "TEAM.md"):
        if kandidat.is_file():
            pfad = kandidat
            break
    if pfad is None:
        pytest.skip("TEAM.md liegt hier nicht")
    t = pfad.read_text(encoding="utf-8-sig")
    abschnitt = t[t.index("### 4. Closeout"):]
    abschnitt = abschnitt[:abschnitt.index("```")]
    assert "Gebrauchsform, nicht kopierfertig" in abschnitt, abschnitt
