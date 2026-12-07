"""Abnahme K24, Stufe 7 (BL-25): Frank kennt die Kette der Status bis zum Menschen und den Ordner der Akten; offene
nimmt ohne Angabe die Funde an Frank und die mit Fix-Plan, mit Angabe die genannten Status."""
import frank

BUCH = ("# Beutebuch\n\n## Vorlage\n\n```markdown\n### HM-<Nr> — <Kurztitel>\n- **Status**: Fix-Plan liegt vor\n```\n\n"
        "## Funde\n\n"
        "### HM-7 — a\n- **Status**: an Frank übergeben\n\n"
        "### HM-8 — b\n- **Status**: an Axel übergeben\n\n"
        "### HM-9 — c\n- **Status**: Fix-Plan liegt vor\n\n"
        "### HM-10 — d\n- **Status**: an Mensch eskaliert\n\n"
        "### HM-11 — e\n- **Status**: an Axel übergeben\n")


def test_die_kette():
    assert (frank.OFFEN, frank.AN_AXEL, frank.FIX_PLAN, frank.AN_MENSCH) == (
        "an Frank übergeben", "an Axel übergeben", "Fix-Plan liegt vor", "an Mensch eskaliert")
    assert frank.AKTEN == "plans/ermittlungsakten"


def test_offene_ohne_angabe_frank_und_fix_plan():
    assert frank.offene(BUCH) == ["HM-7", "HM-9"]
    assert frank.offene(BUCH.replace("\n", "\r\n")) == ["HM-7", "HM-9"]


def test_offene_mit_angabe():
    assert frank.offene(BUCH, (frank.AN_AXEL,)) == ["HM-8", "HM-11"]
    assert frank.offene(BUCH, [frank.AN_MENSCH, frank.OFFEN]) == ["HM-7", "HM-10"]
    assert frank.offene(BUCH, ()) == []
