"""Welle S123 (Kit-BL-779 bis Kit-BL-782): Zeigt die Probe des Kits einen Fehler, behebt Frank ihn mit ihrem Test.

DER ANLASS (2026-12-31, `Feld Q`, beim Nachlesen von Welle S122)
    Seit S122 sieht sich das Kit jede Seite im Browser an und hat zu jedem Fund den Test schon. Der galt bei Harry und
    nach einem Frank-Fix. Meldete der Owner aber selbst „Am PC fehlt oben das Menü“, beschrieb der Berater den Fehler in
    eigenen Worten, und das Modell sollte einen Test dazu schreiben. Es kennt nur die Brücke zu Node, und die weiß
    nicht, wie breit ein Fenster ist: Im besten Fall entsteht nach Minuten kein Test, im schlechten einer, der etwas
    anderes prüft. Eine Kaskade nur an der Seite gab dem Modell denselben Fehler zweimal, obwohl er im Stil steckte. Und
    behob Frank in einer Kaskade etwas am Stil, sah danach niemand mehr hin. Der erste Nachweis dieser Welle war rot:
    Firefox hatte seine wartende Verbindung weggeworfen, als sich am Netz des Rechners etwas änderte, und antwortete
    nicht mehr.

WAS DER OWNER SAGTE
    „Vor allem was erheblich Verzögerungen wie heute angeht, und allgemeine unnötige Verzögerungen, das ist
    selbstredend zu beheben.“

GEPRÜFT
    (1) werkbank.py absturzprobe nennt je Fund die Zeile Probe: <Titel>, und frankfix.md versteht genau diese Zeile.
    (2) Ein Frank-Fix daraus ruft kein Modell für den Test: Der Fund trägt den Satz des Menschen und den Test der Probe.
    (3) Behebt ein Fix zwei Funde, ist der zweite erledigt; einen Titel, den die Probe nicht zeigt, lehnt der Lauf ab
        und nennt, was sie zeigt; ein Fund, der schon offen dasteht, wird fortgesetzt.
    (4) Schreibt der Berater trotzdem einen Block, der die Probe wörtlich nennt, gilt ihr Test. In eigenen Worten
        schreibt ihn das Modell wie bisher, und gelingt das nicht, nennt die Meldung die Zeilen der Probe.
    (5) Am Aussehen richtet im Plan nur eine Stufe mit dem Stil etwas; ohne sie fragt er kein Modell.
    (6) Hat Frank in der Kaskade keinen Fund mehr, sieht das Kit noch einmal hin, je Kaskade höchstens drei Funde lang.
    (7) Der Browser fragt beim Warten alle zwei Sekunden neu; ohne jedes Netz antwortet er auch nach einer langen Pause.
"""
import re
import shutil
import subprocess
import sys
import time
from types import SimpleNamespace

import pytest

import abnahmetest
import absturzprobe
import axel
import bau
import frank
import frankfix
import planer
import seitenprobe
import stand
import test_bl576_bl577_s77a_nan_ueber_die_bruecke as s77
import werkbank
from test_bl552_s64_spontane_frank_fixes import _commit, _frankfix, _git, _schreibe, _status_setzen
from test_bl777_s122_der_blick_in_den_browser import (  # noqa: F401
    BROWSER,
    DURCHSICHTIG,
    GUT,
    OHNE_BREITE,
    RAT,
    STIL,
    WERKBANK,
    _mit,
    _nur_src,
    _projekt,
    _stil,
    auge,
    b,
    geliehen,
)

GEMELDET = "Am PC fehlt oben das Menü."
MENUE = RAT["breite"][0]
UEBER = _stil("main { padding: 16px; }", "main { padding: 16px; } h1 { width: 500px; }")
RAGT = RAT["quer"][0]


# --- (1) die Zeile ---------------------------------------------------------------------------------------------------

def test_die_zeile_steht_neben_den_anderen():
    andere = "### Die Hilfe fehlt\n- **Schweregrad**: hoch"
    liste = frankfix.eintraege(f"# Frank-Fix\n\nGemeldet: {GEMELDET}\nProbe: {MENUE}\n- Probe: {RAGT}\n\n"
                               f"Aus: notizen/harry/a.md\n\nGemeldet: Die Hilfe geht nicht.\n{andere}\n")
    assert [(e["art"], e["gemeldet"]) for e in liste] == [
        ("probe", GEMELDET), ("probe", ""), ("notiz", ""), ("block", "Die Hilfe geht nicht.")]
    assert [e["probe"] for e in liste[:2]] == [MENUE, RAGT] and liste[3]["block"] == andere
    neu = "# Frank-Fix\n\n" + "\n\n".join(e["text"] for e in liste)
    assert [e["text"] for e in frankfix.eintraege(neu)] == [e["text"] for e in liste], "so schreibt der Lauf sie zurück"


@pytest.mark.parametrize("block, dazu", [
    (f"\n### {MENUE}\n- **Schweregrad**: hoch", True),       # derselbe Titel, nach einer leeren Zeile
    ("### Das Menü fehlt\n- **Schweregrad**: hoch", True),    # in eigenen Worten, direkt darunter
    ("\n### Die Hilfe fehlt\n- **Schweregrad**: hoch", False)])  # etwas anderes darf nicht verloren gehen
def test_ein_block_darunter(block, dazu):
    liste = frankfix.eintraege(f"Probe: {MENUE}\n{block}\n")
    assert [e["art"] for e in liste] == ["probe"] + ["block"] * (not dazu)


@pytest.mark.parametrize("titel, stelle", [
    (MENUE, 0), (MENUE.replace("„", '"').replace("“", '"').upper(), 0), (MENUE.replace("Tablet", "Tablett"), 0),
    ("index.html: Der Knopf „Hilfe“ tut nichts", None), (RAGT, 1), ("", None)])
def test_welcher_fund_gemeint_ist(titel, stelle):
    assert absturzprobe.aehnlich(titel, [MENUE, RAGT]) == stelle


def test_zwei_die_fast_gleich_heissen_verwechselt_es_nicht():
    knopf = "index.html: Der Knopf „Posten {} löschen“ tut nichts"
    titel = [knopf.format(1), knopf.format(2)]
    assert absturzprobe.aehnlich(titel[1], titel) == 1
    assert absturzprobe.aehnlich(knopf.format(3), titel) is None, "dann fragt es nach"


def test_nur_wo_das_kit_das_programm_selbst_bedient(git_repo):
    _frankfix(git_repo, f"Probe: {MENUE}\n")
    assert "nur in JavaScript, PHP und Flutter; schreib den Fehler als Block" in frankfix.vorpruefung(git_repo)
    _projekt(git_repo)
    _commit(git_repo, "js")
    assert frankfix.vorpruefung(git_repo) == "", "stand prüft nur die Form, die Probe läuft erst mit dem Fix"
    satz = stand.frankfix_satz(git_repo)
    assert "ein Fehler: Den Test dazu hat das Kit schon; Frank behebt ihn" in satz and "höchstens drei" in satz


@s77.NODE
@pytest.mark.usefixtures("geliehen")
def test_das_verb_nennt_die_zeilen_die_frankfix_versteht(git_repo, capsys):
    _projekt(git_repo, OHNE_BREITE, UEBER)
    assert absturzprobe.main(git_repo) == 6
    aus = capsys.readouterr().out
    zeilen = aus[aus.index("in plans/frankfix.md je Fehler genau eine dieser Zeilen, ohne Block"):].split("\n", 1)[1]
    assert zeilen == f"Probe: {MENUE}\nProbe: {RAGT}\n", aus
    assert [e["probe"] for e in frankfix.eintraege(zeilen)] == [MENUE, RAGT]
    _schreibe(git_repo, "src/stil/style.css", STIL)
    assert absturzprobe.main(git_repo) == 0 and "Probe:" not in capsys.readouterr().out


# --- (2) bis (4) der Lauf --------------------------------------------------------------------------------------------

@pytest.fixture
def feld(git_repo, monkeypatch):
    """Ein Projekt, in dem Frank ohne Modell richtet: Er schreibt die Dateien aus feld.fix. Ein Modell, das einen Test
    schreiben soll, ist ein Fehler, außer feld.modell sagt, was es tut."""
    class Feld:
        ort, fix, frank, modell = git_repo, {}, [], []

        def kaputt(self, *was):
            _projekt(git_repo, *was)
            _schreibe(git_repo, "plans/beutebuch.md", "# Beutebuch\n\n## Funde\n")
            _schreibe(git_repo, "CHANGELOG.md", "# Changelog\n\n## [Unreleased]\n")
            _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
            _commit(git_repo, "kaskade 4")

        def lauf(self, inhalt):
            _frankfix(git_repo, inhalt)
            return frankfix.main([], git_repo)

        def buch(self):
            return (git_repo / "plans/beutebuch.md").read_text(encoding="utf-8")

        def test(self, hm="hm-1"):
            datei, = (git_repo / f"plans/frank/{hm}/stufe-1/tests").glob("test_hm*.py")
            return datei.read_text(encoding="utf-8")

    def franks_fix(wurzel, hm):
        Feld.frank.append(hm)
        for name, text in Feld.fix.get(hm, {"src/stil/style.css": STIL}).items():
            _schreibe(wurzel, name, text)
        _status_setzen(wurzel, hm, "erledigt (Frank-Fix, abc1234)", f"fix(uat): {hm}")
        return 0, f"{hm} behoben"

    def abnahme_lokal(*a, **k):
        assert Feld.modell, "kein Modell schreibt einen Test, den das Kit schon hat"
        return Feld.modell.pop(0)
    Feld.frank, Feld.fix, Feld.modell = [], {}, []
    monkeypatch.setattr(frank, "frank", franks_fix)
    monkeypatch.setattr(axel, "axel", lambda *a: pytest.fail("dafür braucht es keinen Axel"))
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    monkeypatch.setattr(frankfix, "diagramm_neu", lambda *a: None)
    return Feld()


@s77.NODE
@pytest.mark.usefixtures("geliehen")
def test_der_satz_des_menschen_und_der_test_der_probe(feld, capsys):
    feld.kaputt(OHNE_BREITE)
    assert feld.lauf(f"Gemeldet: {GEMELDET}\nProbe: {MENUE}\n") == 0, capsys.readouterr()
    assert feld.frank == ["HM-1"] and not (feld.ort / "plans/frankfix.md").exists()
    fund = feld.buch()
    assert f"### HM-1 — {MENUE}" in fund and "- **Angreifer**: Mensch (Frank-Fix)" in fund
    assert f"gemeldet vom Menschen: „{GEMELDET}“, gezeigt von der Probe des Kits" in fund
    assert "#links[hidden] { display: flex !important; }" in fund, "Frank liest, wie es sich richten lässt"
    assert 'assert befunde(SEITE, "breite") == []' in feld.test()
    aus = capsys.readouterr().out
    assert f"Fehler 1 ({MENUE}): HM-1, erledigt (Frank-Fix, abc1234)" in aus
    assert "Nach dem Fix bedient das Kit jede Seite: " in aus and aus.count("Seitenprobe: ") == 2, "davor und danach"
    assert not _git(feld.ort, "status", "--short").strip()


@s77.NODE
@pytest.mark.usefixtures("geliehen")
def test_ohne_seinen_satz_ist_es_ein_fund_der_probe(feld):
    feld.kaputt(OHNE_BREITE)
    assert feld.lauf(f"Probe: {MENUE}\n") == 0
    assert "- **Angreifer**: Absturzprobe des Kits (lokal, Frank-Fix)" in feld.buch()
    assert "vom Menschen" not in feld.buch()


@s77.NODE
@pytest.mark.usefixtures("geliehen")
@pytest.mark.parametrize("zusammen", [True, False])
def test_zwei_funde_in_einer_datei(feld, capsys, zusammen):
    """Mit einem Fix für beide ist der zweite erledigt; mit einem für den ersten kommt der zweite gleich danach dran."""
    feld.kaputt(OHNE_BREITE, UEBER)
    if not zusammen:
        feld.fix["HM-1"] = {"src/stil/style.css": _mit(GUT, [UEBER])["stil/style.css"]}
    assert feld.lauf(f"Probe: {MENUE}\n\nProbe: {RAGT}\n") == 0, capsys.readouterr()
    aus = capsys.readouterr().out
    assert feld.frank == (["HM-1"] if zusammen else ["HM-1", "HM-2"])
    assert (f"Fehler 2 ({RAGT}): mit einem Fix aus diesem Lauf schon behoben" in aus) is zusammen, aus
    assert not (feld.ort / "plans/frankfix.md").exists() and "HM-3" not in aus


@s77.NODE
@pytest.mark.usefixtures("geliehen")
def test_was_sie_nicht_zeigt_nennt_sie_und_die_datei_bleibt(feld, capsys):
    feld.kaputt(OHNE_BREITE)
    assert feld.lauf("Probe: index.html: Der Knopf „Hilfe“ tut nichts\n") == 3
    fehler = capsys.readouterr().err
    assert f"das zeigt die Probe des Kits nicht; sie zeigt: „Probe: {MENUE}“. Schreib genau so eine Zeile" in fehler
    assert (feld.ort / "plans/frankfix.md").is_file() and feld.frank == []
    _schreibe(feld.ort, "src/stil/style.css", STIL)
    _commit(feld.ort, "schon gut")
    assert frankfix.main([], feld.ort) == 3
    assert "nicht mehr, und auch sonst nichts; nimm die Zeile aus der Datei" in capsys.readouterr().err


@s77.NODE
@pytest.mark.usefixtures("geliehen")
@pytest.mark.parametrize("status, nummer", [(frank.OFFEN, "HM-1"), (frank.AN_MENSCH, "HM-2"),
                                            ("überholt (Entscheid des Menschen)", "HM-2")])
def test_ein_fund_der_schon_dasteht(feld, monkeypatch, status, nummer):
    """Offen, etwa nach einem Abbruch: Es geht mit ihm weiter. Lag er beim Menschen, gilt jetzt sein neues Wort."""
    feld.kaputt(OHNE_BREITE)
    richtig = frank.frank
    monkeypatch.setattr(frank, "frank", lambda *a: (_ for _ in ()).throw(KeyboardInterrupt))
    with pytest.raises(KeyboardInterrupt):
        feld.lauf(f"Probe: {MENUE}\n")
    monkeypatch.setattr(frank, "frank", richtig)
    _status_setzen(feld.ort, "HM-1", status, "docs(beute): Status")
    assert frankfix.main([], feld.ort) == 0 and feld.frank == [nummer]


@s77.NODE
@pytest.mark.usefixtures("geliehen")
@pytest.mark.parametrize("titel, real", [
    (MENUE.removeprefix("index.html: "), "Am PC ist oben nichts."),
    ("Menü fehlt am PC", "Tablet und PC: „Brote“, „Kuchen“ und „Kontakt“ sind nicht zu erreichen, in der Breite Handy "
                         "schon; #links trägt hidden, und nichts öffnet es.")])
def test_ein_block_der_die_probe_woertlich_nennt(feld, capsys, titel, real):
    feld.kaputt(OHNE_BREITE)
    block = (f"### {titel}\n- **Schweregrad**: hoch\n- **Reproschritte**:\n  1. Die Seite am PC öffnen\n"
             f'- **Erwartung**: Zusicherung "das Menü ist da": Am PC stehen die drei Verweise\n- **Realität**: {real}\n'
             "- **Ort des Fixes**: `src/stil/style.css`\n")
    assert feld.lauf(f"Gemeldet: {GEMELDET}\n{block}") == 0, capsys.readouterr()
    assert f"Das zeigt die Probe des Kits, und ihr Test gilt: {MENUE} (Kit-BL-780)." in capsys.readouterr().out
    assert f"### HM-1 — {MENUE}" in feld.buch() and GEMELDET in feld.buch() and "befunde(SEITE" in feld.test()


@s77.NODE
@pytest.mark.usefixtures("geliehen")
def test_in_eigenen_worten_schreibt_ihn_das_modell_und_sonst_hilft_die_zeile(feld, capsys):
    feld.kaputt(OHNE_BREITE)
    feld.modell.append({"code": 6, "fehler": ["der Test ist ohne Fix grün"]})
    block = ('### Oben fehlt etwas\n- **Schweregrad**: hoch\n- **Reproschritte**:\n  1. Die Seite am PC öffnen\n'
             '- **Erwartung**: Zusicherung "oben steht alles": Am PC steht oben alles da\n'
             "- **Realität**: Oben steht nur der Name\n- **Ort des Fixes**: `src/stil/style.css`\n")
    assert feld.lauf(f"Gemeldet: {GEMELDET}\n{block}") == 6 and feld.frank == []
    aus = capsys.readouterr().out
    assert f"Die Probe des Kits zeigt: „Probe: {MENUE}“. Meint der Mensch eins davon, schreibst du statt des" in aus, aus


def test_ohne_node_haelt_die_probe_einen_block_nicht_auf(feld, monkeypatch, capsys):
    """Die Probe ist nur ein Angebot: Läuft sie nicht, geht es weiter wie bisher; eine Zeile Probe: braucht sie."""
    feld.kaputt(OHNE_BREITE)
    monkeypatch.setattr(seitenprobe, "probe", lambda *a, **k: 1 / 0)
    feld.modell.append({"code": 6, "fehler": ["der Test ist ohne Fix grün"]})
    block = ('### Oben fehlt etwas\n- **Schweregrad**: hoch\n- **Reproschritte**:\n  1. Die Seite am PC öffnen\n'
             '- **Erwartung**: Zusicherung "oben steht alles": Am PC steht oben alles da\n'
             "- **Realität**: Oben steht nur der Name\n- **Ort des Fixes**: `src/stil/style.css`\n")
    assert feld.lauf(f"Gemeldet: {GEMELDET}\n{block}") == 6 and not feld.modell
    assert "nicht gelaufen, ZeroDivisionError" in capsys.readouterr().out
    assert feld.lauf(f"Probe: {MENUE}\n") == 3
    assert "nicht gelaufen, ZeroDivisionError" in capsys.readouterr().err and (feld.ort / "plans/frankfix.md").is_file()


def test_im_briefing_steht_wann_die_zeile_gilt():
    pfad = frankfix.Path(frankfix.__file__).resolve().parents[2] / "bootstrap" / "consultant.md"
    if not pfad.is_file():
        pytest.skip("consultant.md liegt hier nicht (Installation des Projekts)")
    text = " ".join(pfad.read_text(encoding="utf-8").split())
    assert "zeigt es `absturzprobe`, nur ihre Zeile `Probe: …`, sonst je Fehler den Block unten" in text
    assert re.search(r"etwas nicht, auch am Aussehen: `werkbank\.py absturzprobe` sieht nach", text)
    assert DURCHSICHTIG and _nur_src, "die Vorlagen kommen aus den Tests zu S122"


# --- (5) im Plan -----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("dateien, art, stelle", [
    (["src/index.html", "src/main.js"], "breite", None), (["src/index.html", "src/stil/style.css"], "breite", 1),
    (["src/index.html"], "quer", None), (["src/index.html", "src/stil/style.css"], "klein", 0)])
def test_am_aussehen_richtet_nur_eine_stufe_mit_dem_stil(dateien, art, stelle):
    p = seitenprobe.Panne(art, "src/index.html", dateien=RAT[art][1])
    assert planer._stellen(p, {d: i for i, d in enumerate(dateien)}, [""] * len(dateien)) == [stelle]


@s77.NODE
@pytest.mark.usefixtures("geliehen")
def test_ohne_sie_fragt_der_plan_kein_modell(tmp_path, monkeypatch, capsys):
    """Eine Kaskade nur an der Seite, der Fehler steckt seit der vorigen im Stil: Harry meldet ihn nach dem Bau."""
    wurzel = _projekt(tmp_path, OHNE_BREITE)
    (wurzel / "src/index.html").unlink()
    schnitt = [{"nr": 1, "titel": "Seite", "datei": "src/index.html", "neu": True, "funktionen": [], "inhalt": "x"}]
    texte = [f"**Umsetzung:** neu\n\n```html\n{GUT['index.html']}```\n"]
    vorher, a = list(texte), {"sprache": SimpleNamespace(name="js"), "plan": "p.md", "rumpf": ""}
    monkeypatch.setattr(planer, "fragen", lambda *_, **__: pytest.fail("das Modell kann es hier nicht richten"))
    planer.app_vorab(wurzel, a, "http://x", tmp_path, schnitt, texte)
    assert texte == vorher and a["app_vorab"] == ([], [MENUE]), capsys.readouterr().err
    assert MENUE in planer.app_annahme(*a["app_vorab"], "js"), "der Mensch liest, was offen ist"


# --- (6) in der Kaskade, nach Franks Fixen ---------------------------------------------------------------------------

KASKADE = "plans/team-kaskade-5-korn.md"


def _kaskade(feld, monkeypatch, *was, plan=KASKADE):
    feld.kaputt(*was)
    _schreibe(feld.ort, ".ralph-plan", f"{plan}\n")
    _commit(feld.ort, "auftrag")
    monkeypatch.chdir(feld.ort)


@s77.NODE
@pytest.mark.usefixtures("geliehen")
def test_nach_franks_letztem_fund_sieht_das_kit_noch_einmal_hin(feld, monkeypatch, capsys):
    """Harry fand das Menü, Frank holte es zurück und nahm seiner Schrift die Farbe: Die nächste Runde behebt es."""
    _kaskade(feld, monkeypatch, OHNE_BREITE)
    assert absturzprobe.harry(feld.ort, KASKADE) == 1
    feld.fix["HM-1"] = {"src/stil/style.css": _mit(GUT, [DURCHSICHTIG])["stil/style.css"]}
    capsys.readouterr()
    assert werkbank._frank("HM-1") == 0
    aus = capsys.readouterr().out
    assert aus.index("HM-1 behoben") < aus.index("Nach Franks Fixen sieht das Kit noch einmal hin: Seitenprobe: "), aus
    assert "Absturzprobe: Fund HM-2: " in aus and "kaum zu lesen" in aus, aus
    assert frank.offene(feld.buch()) == ["HM-2"] and f"nach Franks Fixen zu {KASKADE})" in feld.buch()
    assert "befunde(SEITE, " in feld.test("hm-2") and not _git(feld.ort, "status", "--short").strip()
    assert werkbank._frank("HM-2") == 0 and frank.offene(feld.buch()) == [], "das Kit richtet es, niemand sagt etwas"
    assert "Fund HM-" not in capsys.readouterr().out


@pytest.mark.parametrize("hm, code, sieht_hin", [
    ("HM-1", 0, True), ("HM-1", 6, True), ("HM-1", bau.EXIT_ZU_LANG, True), ("HM-1", 2, False), ("HM-1", 4, False),
    (None, 0, False)])
def test_nur_je_fund_und_nur_wenn_der_lauf_weitergeht(monkeypatch, hm, code, sieht_hin):
    gesehen = []
    monkeypatch.setattr(frank, "frank", lambda *_: (code, "x"))
    monkeypatch.setattr(absturzprobe, "nach_frank", gesehen.append)
    assert werkbank._frank(hm) == code and bool(gesehen) is sieht_hin


@pytest.mark.parametrize("status, sieht_hin", [
    (frank.OFFEN, False), (frank.FIX_PLAN, False), (frank.AN_AXEL, False), (frank.AN_MENSCH, True),
    ("erledigt (abc1234)", True)])
def test_erst_wenn_kein_fund_mehr_in_arbeit_ist(feld, monkeypatch, status, sieht_hin):
    _kaskade(feld, monkeypatch)
    gesehen = []
    monkeypatch.setattr(absturzprobe, "_pruefen", lambda *a: gesehen.append(a) or ([], ""))
    _schreibe(feld.ort, "plans/beutebuch.md", f"# Beutebuch\n\n## Funde\n\n### HM-7 — Etwas\n- **Status**: {status}\n")
    assert absturzprobe.nach_frank(feld.ort) == 0 and gesehen == ([(feld.ort, KASKADE)] if sieht_hin else [])
    (feld.ort / ".ralph-plan").unlink()
    assert absturzprobe.nach_frank(feld.ort) == 0 and len(gesehen) == sieht_hin, "ohne Kaskade nichts"


def test_sie_dreht_sich_nicht_im_kreis(feld, monkeypatch, capsys):
    """Geht bei jedem Fix wieder etwas kaputt, ist nach drei Funden Schluss; die nächste Kaskade fängt neu an. Der
    Status kommt vom Werkzeug des Kits: Es schreibt dabei die Zeile Stand neu."""
    _kaskade(feld, monkeypatch)
    buch = feld.ort / "plans/beutebuch.md"
    immer = [seitenprobe.Panne("quer", "src/index.html", dateien=["x"]), seitenprobe.Panne("schreibweise", "x")]
    monkeypatch.setattr(absturzprobe, "_pruefen", lambda *_: (list(immer), ""))

    def anlegen(wurzel, a, angreifer, stand):
        hm = f"HM-{feld.buch().count('### HM-') + 1}"
        buch.write_text(feld.buch() + f"\n### {hm} — x\n- **Angreifer**: {angreifer}\n- **Status**: {frank.OFFEN}\n"
                                      f"- **Stand**: 2026-12-31 — {stand}\n", encoding="utf-8")
        return hm, f"Fund {hm}: x"
    monkeypatch.setattr(absturzprobe, "anlegen", anlegen)

    def runde():
        neu = absturzprobe.nach_frank(feld.ort)
        for hm in frank.offene(feld.buch()):
            frank._status(feld.ort, hm, "erledigt (abc1234)")
        return neu
    assert [runde() for _ in range(5)] == [1, 1, 1, 0, 0]
    _schreibe(feld.ort, ".ralph-plan", "plans/team-kaskade-6-korn.md\n")
    assert runde() == 1

    def kaputt(*_):
        raise OSError("Platte voll")
    monkeypatch.setattr(absturzprobe, "anlegen", kaputt)
    capsys.readouterr()
    assert runde() == 0 and "Absturzprobe: nicht eingetragen, OSError: Platte voll" in capsys.readouterr().out


# --- (7) der Browser wartet, und am Netz rührt sich etwas ------------------------------------------------------------

@BROWSER
def test_beim_warten_fragt_er_immer_wieder_neu(auge, tmp_path, monkeypatch):  # noqa: F811
    for name, text in GUT.items():
        _schreibe(tmp_path, name, text)
    auge.ordner, fragen, naechster = tmp_path.resolve(), [], auge.naechster
    monkeypatch.setattr(b, "FRAGE_S", 0.2)
    monkeypatch.setattr(auge, "naechster", lambda: fragen.append(1) or naechster())
    auge.ansicht("index.html")
    time.sleep(1.5)
    assert len(fragen) >= 3 and "quer" in auge.ansicht("index.html", messen=("quer",))


OHNE_NETZ = """import sys, time
sys.path.insert(0, sys.argv[1])
import browserblick as b
with b.Browserblick(sys.argv[2]) as blick:
    blick.ansicht("index.html")
    time.sleep(9)
    b.FRIST_S = 6
    blick.ansicht("index.html")
print("beide gesehen")
"""


def test_ohne_jedes_netz_antwortet_er_auch_nach_einer_pause(tmp_path):
    """So abgetrennt merkt Firefox jedes Mal eine Änderung am Netz; vorher kam die zweite Ansicht nie."""
    if not b.firefox() or not shutil.which("unshare") or subprocess.run(
            ["unshare", "-rn", "ip", "link", "set", "lo", "up"], capture_output=True).returncode:
        pytest.skip("ohne Firefox oder ohne ein eigenes Netz für diesen Test")
    for name, text in GUT.items():
        _schreibe(tmp_path, name, text)
    r = subprocess.run(["unshare", "-rn", "sh", "-c", 'ip link set lo up && exec "$@"', "sh", sys.executable, "-B",
                        "-c", OHNE_NETZ, str(WERKBANK / "js"), str(tmp_path)],
                       capture_output=True, text=True, timeout=90)
    assert r.stdout == "beide gesehen\n", r.stderr[-800:]
