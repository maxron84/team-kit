import os

import pytest

import bauauftrag
from bauauftrag import AuftragFalsch, lies
from lmsteuerung import FENSTER

ZAUN = "```bauauftrag\naendern: src/a.py\nneu: src/b.py\nlesen: src/c.py\nabnahme: tests/test_x.py\n```\n"


def _plan(tmp_path, text, name="plans/p.md", crlf=False):
    pfad = tmp_path / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
    return name


def _stufe(zaun=ZAUN, nummer=1, kopf="##"):
    return f"# Plan\n\n{kopf} Stufe {nummer} — Rechner\n\nBaue den Rechner.\n\n{zaun}\nMehr Text.\n"


@pytest.fixture(autouse=True)
def _ohne_umgebung(monkeypatch):
    monkeypatch.delenv("WERKBANK_RAW", raising=False)
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)


# --- Plan lesen --------------------------------------------------------------------------------

@pytest.mark.parametrize("crlf", [False, True])
def test_liest_stufe(tmp_path, crlf):
    plan = _plan(tmp_path, _stufe(), crlf=crlf)
    a = lies(tmp_path, plan, 1)
    assert a.plan == "plans/p.md" and a.stufe == 1 and a.titel == "Rechner"
    assert a.aendern == ["src/a.py"] and a.neu == ["src/b.py"] and a.lesen == ["src/c.py"]
    assert [(x.ziel, x.quelle) for x in a.abnahme] == [
        ("tests/test_x.py", "plans/p/stufe-1/tests/test_x.py")]
    assert a.aufgabe == "## Stufe 1 — Rechner\n\nBaue den Rechner.\n\n\nMehr Text."
    assert "bauauftrag" not in a.aufgabe and "\r" not in a.aufgabe


def test_stufe_1_trifft_nicht_stufe_11(tmp_path):
    text = _stufe(nummer=11) + _stufe(nummer=1).replace("# Plan\n", "")
    plan = _plan(tmp_path, text)
    a = lies(tmp_path, plan, 1)
    assert a.stufe == 1 and a.titel == "Rechner"
    assert lies(tmp_path, plan, 11).stufe == 11


def test_stufe_11_allein_ist_keine_stufe_1(tmp_path):
    plan = _plan(tmp_path, _stufe(nummer=11))
    with pytest.raises(AuftragFalsch):
        lies(tmp_path, plan, 1)


def test_dritte_ebene(tmp_path):
    plan = _plan(tmp_path, _stufe(kopf="###"))
    assert lies(tmp_path, plan, 1).titel == "Rechner"


def test_titel_ohne_text(tmp_path):
    plan = _plan(tmp_path, f"## Stufe 3\n\n{ZAUN}")
    assert lies(tmp_path, plan, 3).titel == "Stufe 3"


def test_block_endet_an_naechster_ueberschrift(tmp_path):
    text = _stufe() + "\n## Stufe 2 — Anderes\n\nzweite Aufgabe\n"
    a = lies(tmp_path, _plan(tmp_path, text), 1)
    assert "zweite Aufgabe" not in a.aufgabe and a.aufgabe.endswith("Mehr Text.")


def test_untergeordnete_ueberschrift_bleibt_im_block(tmp_path):
    text = _stufe() + "\n### Unterpunkt\n\nDetail\n"
    a = lies(tmp_path, _plan(tmp_path, text), 1)
    assert "### Unterpunkt" in a.aufgabe and a.aufgabe.endswith("Detail")


def test_raute_im_codezaun_beendet_den_block_nicht(tmp_path):
    text = _stufe().replace("Mehr Text.", "```python\n# Kommentar\n## Stufe 9\nx = 1\n```\nNach dem Zaun.")
    a = lies(tmp_path, _plan(tmp_path, text), 1)
    assert "x = 1" in a.aufgabe and a.aufgabe.endswith("Nach dem Zaun.")


def test_block_reicht_bis_dateiende(tmp_path):
    a = lies(tmp_path, _plan(tmp_path, _stufe()), 1)
    assert a.aufgabe.endswith("Mehr Text.")


def test_stufe_fehlt(tmp_path):
    with pytest.raises(AuftragFalsch, match="Stufe 2"):
        lies(tmp_path, _plan(tmp_path, _stufe()), 2)


def test_stufe_doppelt(tmp_path):
    with pytest.raises(AuftragFalsch, match="mehrfach"):
        lies(tmp_path, _plan(tmp_path, _stufe() + _stufe()), 1)


def test_plan_fehlt(tmp_path):
    with pytest.raises(AuftragFalsch, match="Plan fehlt"):
        lies(tmp_path, "plans/gibt-es-nicht.md", 1)


def test_kein_zaun(tmp_path):
    with pytest.raises(AuftragFalsch, match="bauauftrag"):
        lies(tmp_path, _plan(tmp_path, "## Stufe 1\n\nText\n"), 1)


def test_zwei_zaeune(tmp_path):
    with pytest.raises(AuftragFalsch, match="bauauftrag"):
        lies(tmp_path, _plan(tmp_path, _stufe(ZAUN + "\n" + ZAUN)), 1)


def test_zaun_ohne_ende(tmp_path):
    with pytest.raises(AuftragFalsch, match="Ende"):
        lies(tmp_path, _plan(tmp_path, "## Stufe 1\n\n```bauauftrag\naendern: src/a.py\n"), 1)


def test_bauauftrag_in_fremdem_zaun_zaehlt_nicht(tmp_path):
    beispiel = "````\n" + ZAUN + "````\n"
    a = lies(tmp_path, _plan(tmp_path, _stufe(ZAUN + "\n" + beispiel)), 1)
    assert a.aendern == ["src/a.py"] and "abnahme: tests/test_x.py" in a.aufgabe


def _zaun(*zeilen):
    return "```bauauftrag\n" + "\n".join(zeilen) + "\n```\n"


def test_unbekannter_schluessel(tmp_path):
    z = _zaun("aendern: src/a.py", "abnahme: tests/t.py", "loeschen: src/x.py")
    with pytest.raises(AuftragFalsch, match="Schlüssel"):
        lies(tmp_path, _plan(tmp_path, _stufe(z)), 1)


def test_zeile_ohne_doppelpunkt(tmp_path):
    z = _zaun("aendern: src/a.py", "abnahme tests/t.py")
    with pytest.raises(AuftragFalsch, match="Doppelpunkt"):
        lies(tmp_path, _plan(tmp_path, _stufe(z)), 1)


def test_leerzeilen_im_zaun_erlaubt(tmp_path):
    z = _zaun("", "aendern: src/a.py", "", "abnahme: tests/t.py", "")
    assert lies(tmp_path, _plan(tmp_path, _stufe(z)), 1).aendern == ["src/a.py"]


def test_ohne_abnahme(tmp_path):
    with pytest.raises(AuftragFalsch, match="abnahme"):
        lies(tmp_path, _plan(tmp_path, _stufe(_zaun("aendern: src/a.py"))), 1)


def test_ohne_aendern_und_neu(tmp_path):
    z = _zaun("lesen: src/a.py", "abnahme: tests/t.py")
    with pytest.raises(AuftragFalsch, match="aendern"):
        lies(tmp_path, _plan(tmp_path, _stufe(z)), 1)


def test_nur_neu_genuegt(tmp_path):
    z = _zaun("neu: src/n.py", "abnahme: tests/t.py")
    assert lies(tmp_path, _plan(tmp_path, _stufe(z)), 1).neu == ["src/n.py"]


def test_abnahme_nicht_unter_tests(tmp_path):
    z = _zaun("aendern: src/a.py", "abnahme: src/t.py")
    with pytest.raises(AuftragFalsch, match="tests/"):
        lies(tmp_path, _plan(tmp_path, _stufe(z)), 1)


def test_quelle_nach_der_regel(tmp_path):
    z = _zaun("aendern: src/a.py", "abnahme: tests/test_k3_x.py")
    plan = _plan(tmp_path, _stufe(z, nummer=2), name="plans/team-kaskade-3-x.md")
    a = lies(tmp_path, plan, 2)
    assert a.abnahme[0].quelle == "plans/team-kaskade-3-x/stufe-2/tests/test_k3_x.py"


def test_plan_mit_backslash_wird_posix(tmp_path):
    _plan(tmp_path, _stufe())
    assert lies(tmp_path, "plans\\p.md", 1).plan == "plans/p.md"


@pytest.mark.parametrize("pfad", [
    "../draussen.py",
    "src/../../draussen.py",
    "/etc/passwd",
    "C:/Windows/x.py",
    "C:x.py",
    "src\\a.py",
    "src//a.py",
    "./src/a.py",
    "src/a.py:strom",
    ".git/config",
    ".GIT/config",
    "team/lib.sh",
    "Team/lib.sh",
    "raw/notiz.md",
    "RAW/notiz.md",
    "notizen/protokoll.jsonl",
    "plans/p.md",
    "plans/p/stufe-1/tests/test_x.py",
])
def test_verbotene_pfade_in_aendern(tmp_path, pfad):
    _plan(tmp_path, "")
    (tmp_path / "plans" / "p" / "stufe-1" / "tests").mkdir(parents=True)
    z = _zaun(f"aendern: {pfad}", "abnahme: tests/test_x.py")
    plan = _plan(tmp_path, _stufe(z))
    with pytest.raises(AuftragFalsch):
        lies(tmp_path, plan, 1)


@pytest.mark.parametrize("schluessel", ["neu", "lesen"])
def test_verbotene_pfade_auch_in_neu_und_lesen(tmp_path, schluessel):
    z = _zaun("aendern: src/a.py", f"{schluessel}: ../x.py", "abnahme: tests/t.py")
    with pytest.raises(AuftragFalsch):
        lies(tmp_path, _plan(tmp_path, _stufe(z)), 1)


def test_verbotener_abnahmepfad(tmp_path):
    z = _zaun("aendern: src/a.py", "abnahme: tests/../team/x.py")
    with pytest.raises(AuftragFalsch):
        lies(tmp_path, _plan(tmp_path, _stufe(z)), 1)


def test_eingang_und_notizordner_aus_der_umgebung(tmp_path, monkeypatch):
    monkeypatch.setenv("WERKBANK_RAW", "eingang")
    monkeypatch.setenv("WERKBANK_NOTIZEN", "ablage/notizen")
    for pfad in ("eingang/a.md", "ablage/notizen/b.md", "ablage/notizen"):
        z = _zaun(f"aendern: {pfad}", "abnahme: tests/t.py")
        with pytest.raises(AuftragFalsch, match="nur lesbar"):
            lies(tmp_path, _plan(tmp_path, _stufe(z)), 1)
    z = _zaun("aendern: raw/a.md", "abnahme: tests/t.py")
    assert lies(tmp_path, _plan(tmp_path, _stufe(z)), 1).aendern == ["raw/a.md"]


@pytest.mark.parametrize("schluessel", ["aendern", "neu"])
@pytest.mark.parametrize("pfad", [
    "tests/conftest.py",
    "conftest.py",
    "src/CONFTEST.py",
    "pyproject.toml",
    "pytest.ini",
    "setup.cfg",
    "tox.ini",
    "plans/anderer.md",
    "plans/p/stufe-2/tests/t.py",
    "Plans/x.md",
])
def test_testkonfiguration_und_plaene_sind_gesperrt(tmp_path, schluessel, pfad):
    z = _zaun("aendern: src/a.py", f"{schluessel}: {pfad}", "abnahme: tests/t.py")
    if schluessel == "aendern":
        z = _zaun(f"aendern: {pfad}", "abnahme: tests/t.py")
    with pytest.raises(AuftragFalsch, match="nicht erlaubt"):
        lies(tmp_path, _plan(tmp_path, _stufe(z)), 1)


def test_testkonfiguration_darf_gelesen_werden(tmp_path):
    z = _zaun("aendern: src/a.py", "lesen: pyproject.toml", "abnahme: tests/t.py")
    assert lies(tmp_path, _plan(tmp_path, _stufe(z)), 1).lesen == ["pyproject.toml"]


def test_eine_abnahmequelle_in_aendern(tmp_path):
    z = _zaun("aendern: plans/p/stufe-1/tests/t.py", "abnahme: tests/t.py")
    with pytest.raises(AuftragFalsch, match="Abnahmequelle"):
        lies(tmp_path, _plan(tmp_path, _stufe(z)), 1)


def test_ein_abnahmeziel_in_aendern(tmp_path):
    z = _zaun("aendern: tests/t.py", "abnahme: tests/t.py")
    with pytest.raises(AuftragFalsch, match="doppelt"):
        lies(tmp_path, _plan(tmp_path, _stufe(z)), 1)


def test_doppelter_pfad(tmp_path):
    z = _zaun("aendern: src/a.py", "lesen: src/a.py", "abnahme: tests/t.py")
    with pytest.raises(AuftragFalsch, match="doppelt"):
        lies(tmp_path, _plan(tmp_path, _stufe(z)), 1)


def test_symlink_nach_draussen(tmp_path):
    aussen = tmp_path / "aussen"
    aussen.mkdir()
    wurzel = tmp_path / "wurzel"
    wurzel.mkdir()
    try:
        os.symlink(aussen, wurzel / "link", target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink nicht anlegbar")
    z = _zaun("aendern: link/a.py", "abnahme: tests/t.py")
    with pytest.raises(AuftragFalsch, match="hinaus"):
        lies(wurzel, _plan(wurzel, _stufe(z)), 1)


def test_symlink_nach_team(tmp_path):
    (tmp_path / "team").mkdir()
    try:
        os.symlink(tmp_path / "team", tmp_path / "harmlos", target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink nicht anlegbar")
    z = _zaun("aendern: harmlos/lib.sh", "abnahme: tests/t.py")
    with pytest.raises(AuftragFalsch, match="team"):
        lies(tmp_path, _plan(tmp_path, _stufe(z)), 1)


def test_umlaute_und_leerzeichen_in_pfaden(tmp_path):
    z = _zaun("aendern: src/mein modul ä.py", "abnahme: tests/t.py")
    assert lies(tmp_path, _plan(tmp_path, _stufe(z)), 1).aendern == ["src/mein modul ä.py"]


# --- Auftragstext ------------------------------------------------------------------------------

def _auftrag(tmp_path, zaun=ZAUN):
    return lies(tmp_path, _plan(tmp_path, _stufe(zaun)), 1)


INHALTE = {"src/a.py": "a = 1\n", "src/c.py": "c = 3\n", "tests/test_x.py": "def test_x():\n    pass\n"}


def test_dateien_reihenfolge_und_rollen(tmp_path):
    text = bauauftrag.baue(_auftrag(tmp_path), INHALTE, "AUSGABE")
    i_c = text.index("--- src/c.py (nur lesen) ---")
    i_t = text.index("--- tests/test_x.py (Abnahmetest, nicht ändern) ---")
    i_a = text.index("--- src/a.py (ändern) ---")
    assert i_c < i_t < i_a
    assert text.endswith("=== AUSGABE DER ABNAHMETESTS ===\nAUSGABE\n")
    assert "--- src/c.py (nur lesen) ---\n```python\nc = 3\n```\n\n--- tests" in text
    assert "- Ändern darfst du nur: src/a.py\n- Neu anlegen darfst du nur: src/b.py\n" in text


def test_aufgabe_steht_zwischen_den_marken(tmp_path):
    a = _auftrag(tmp_path)
    text = bauauftrag.baue(a, INHALTE, "x")
    assert f"=== AUFGABE ===\n{a.aufgabe}\n\n=== DATEIEN ===\n" in text


def test_zaun_um_eins_laenger_als_backticks_im_inhalt(tmp_path):
    inhalte = dict(INHALTE, **{"src/c.py": "x\n```\ny\n"})
    text = bauauftrag.baue(_auftrag(tmp_path), inhalte, "x")
    assert "````python\nx\n```\ny\n````\n" in text
    inhalte["src/c.py"] = "x\n`````\n"
    assert "``````python\nx\n`````\n``````\n" in bauauftrag.baue(_auftrag(tmp_path), inhalte, "x")


def test_crlf_im_inhalt_erscheint_als_lf(tmp_path):
    inhalte = dict(INHALTE, **{"src/a.py": b"a = 1\r\nb = 2\r\n"})
    text = bauauftrag.baue(_auftrag(tmp_path), inhalte, "x")
    assert "\r" not in text and "a = 1\nb = 2\n" in text


def test_fehlendes_zeilenende_wird_ergaenzt(tmp_path):
    inhalte = dict(INHALTE, **{"src/a.py": "a = 1"})
    assert "```python\na = 1\n```\n" in bauauftrag.baue(_auftrag(tmp_path), inhalte, "x")


def test_sprache_nach_endung(tmp_path):
    z = _zaun("aendern: README.md", "lesen: d.json", "lesen: p.toml", "lesen: n.txt",
              "abnahme: tests/t.py")
    inhalte = {"README.md": "x\n", "d.json": "{}\n", "p.toml": "a=1\n", "n.txt": "t\n",
               "tests/t.py": "pass\n"}
    text = bauauftrag.baue(_auftrag(tmp_path, z), inhalte, "x")
    assert "(ändern) ---\n```markdown\n" in text
    assert "d.json (nur lesen) ---\n```json\n" in text
    assert "p.toml (nur lesen) ---\n```toml\n" in text
    assert "n.txt (nur lesen) ---\n```\n" in text


def test_keine_bei_leerem_neu(tmp_path):
    z = _zaun("aendern: src/a.py", "abnahme: tests/t.py")
    text = bauauftrag.baue(_auftrag(tmp_path, z), {"src/a.py": "a\n", "tests/t.py": "t\n"}, "x")
    assert "- Neu anlegen darfst du nur: keine\n" in text


def test_klammern_in_inhalt_und_aufgabe_bleiben(tmp_path):
    inhalte = dict(INHALTE, **{"src/a.py": "d = {x}\n"})
    assert "d = {x}\n" in bauauftrag.baue(_auftrag(tmp_path), inhalte, "{ausgabe}")


def test_wiederholung_haengt_an():
    text = bauauftrag.wiederholung("GRUND\n", "ANTWORT", "ROT")
    assert text == (
        "GRUND\n\n=== DEIN VORIGER VERSUCH ===\nANTWORT\n\n=== WAS DARAUS WURDE ===\nROT\n\n"
        "Gib die Änderungsblöcke noch einmal vollständig an. Sie gelten für die Dateien, wie sie "
        "oben stehen; dein voriger Versuch ist verworfen.\n")


@pytest.mark.parametrize("antwort", [None, ""])
def test_wiederholung_ohne_antwort(antwort):
    assert "=== DEIN VORIGER VERSUCH ===\n(keine Antwort)\n" in bauauftrag.wiederholung("G", antwort, "r")


# --- Grenze: Schätzung mit festen Zahlen, Grenze und Fenster aus GRENZE und FENSTER ----------------------------------
# Die Zahlen von GRENZE und FENSTER hält seit K19 tests/test_bl8_fenster_grenzen.py fest.

def test_49152_byte_passen():
    assert bauauftrag.schaetze("a" * 49152) == 16384
    assert bauauftrag.passt("a" * 49152)


def test_ein_token_ueber_der_grenze_passt_nicht():
    g = bauauftrag.GRENZE[bauauftrag.MODELL_TURBO]
    assert bauauftrag.schaetze("a" * (3 * g + 1)) == g + 1
    assert not bauauftrag.passt("a" * (3 * g + 1))


def test_hm22_auftrag_aus_der_abnahme_passt():
    assert bauauftrag.modell_fuer("a" * 55431)  # `kopfzeiten`: 18477 geschätzte Token, früher "zu groß"


def test_gezaehlt_werden_bytes_nicht_zeichen():
    g = bauauftrag.GRENZE[bauauftrag.MODELL_TURBO]
    assert len("ä" * (3 * g // 2 + 1)) == 3 * g // 2 + 1
    assert not bauauftrag.passt("ä" * (3 * g // 2 + 1))
    assert bauauftrag.passt("ä" * (3 * g // 2))


def test_hm22_max_tokens_ist_der_rest_des_fensters():
    f = FENSTER[bauauftrag.MODELL_TURBO]
    assert bauauftrag.max_tokens("a" * (3 * (f - 14291))) == 14291
    assert bauauftrag.max_tokens("a" * (3 * (f - 8768))) == 8768
    assert bauauftrag.max_tokens("a" * 3) == f - 1  # K25 (BL-34): der ganze Rest des Fensters
    assert bauauftrag.max_tokens("a" * 49152) == f - 16384  # 16384 Token Prompt


def test_hm15_prompt_plus_antwort_erreichen_das_fenster_nie():
    f = FENSTER[bauauftrag.MODELL_TURBO]
    for byte in (3, 49152, 55431, 72000, 3 * (f - 8768)):
        text = "a" * byte
        assert bauauftrag.schaetze(text) + bauauftrag.max_tokens(text) <= f


def test_schaetzung_rundet_auf():
    assert bauauftrag.schaetze("a") == 1
    assert bauauftrag.schaetze("a" * 4) == 2
    assert bauauftrag.schaetze("") == 0
