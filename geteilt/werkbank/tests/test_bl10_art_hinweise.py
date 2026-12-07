"""Abnahme K14, Stufe 2 (BL-10): Art und Grenze je Datei, Hinweise in fester Form und Reihenfolge."""
import textmass

KIT = " (gehört dem Kit: nur per Meldung)"


def _m(token=10, wjs=5.0):
    return {"token": token, "woerter": 0, "saetze": 0, "woerter_je_satz": wjs}


def test_art():
    assert textmass.art("plans/beutebuch-archiv.md") == "archiv"
    assert textmass.art("CLAUDE.md") == "kit"
    assert textmass.art("TEAM.md") == "kit"
    assert textmass.art("team/prompts/rolle-frank.md") == "kit"
    assert textmass.art("plans/kaskade-13-abschluss.md") == "kurz"
    assert textmass.art("plans/kaskade-13-abschluss-fragen.md") == "kurz"
    assert textmass.art("plans/kit-meldungen/2026-11-02-x.md") == "kurz"
    assert textmass.art("notizen/extern/a/b.png.md") == "kurz"
    assert textmass.art("plans/team-kaskade-13-lokale-aushaertung.md") == "wissen"
    assert textmass.art("CHANGELOG.md") == "wissen"


def test_art_mit_rueckstrich():
    assert textmass.art("plans\\kit-meldungen\\a.md") == "kurz"
    assert textmass.art("team\\prompts\\rolle-ralph.md") == "kit"


def test_grenze():
    assert textmass.grenze("archiv") is None
    assert textmass.grenze("kurz") == textmass.GRENZE_KURZ
    assert textmass.grenze("kit") == textmass.GRENZE_DATEI
    assert textmass.grenze("wissen") == textmass.GRENZE_DATEI


def test_token_an_der_grenze():
    assert textmass.hinweise("plans/x.md", _m(token=8192)) == []
    assert textmass.hinweise("plans/x.md", _m(token=8193)) == ["plans/x.md: 8193 Token, höchstens 8192"]
    assert textmass.hinweise("plans/kaskade-9-abschluss.md", _m(token=4097)) == [
        "plans/kaskade-9-abschluss.md: 4097 Token, höchstens 4096"]


def test_kit_nur_per_meldung():
    assert textmass.hinweise("CLAUDE.md", _m(token=15053)) == ["CLAUDE.md: 15053 Token, höchstens 8192" + KIT]
    assert textmass.hinweise("TEAM.md", _m(wjs=21.0)) == ["TEAM.md: 21.0 Wörter je Satz, höchstens 20" + KIT]


def test_saetze_und_reihenfolge():
    assert textmass.hinweise("plans/x.md", _m(wjs=20.0)) == []
    assert textmass.hinweise("plans/x.md", _m(wjs=20.1)) == ["plans/x.md: 20.1 Wörter je Satz, höchstens 20"]
    assert textmass.hinweise("plans/x.md", _m(token=9000, wjs=25.0)) == [
        "plans/x.md: 9000 Token, höchstens 8192", "plans/x.md: 25.0 Wörter je Satz, höchstens 20"]


def test_archiv_ohne_hinweis():
    assert textmass.hinweise("plans/beutebuch-archiv.md", _m(token=99999, wjs=50.0)) == []
