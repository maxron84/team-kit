"""HM-67: funde liest Felder auch aus dem Archiv, kennt keine \r am Titel und zaehlt Umbenennungen nicht als neuen Fund."""
import subprocess

import abschluss

PLAN = "plans/team-kaskade-99-x.md"


def _git(w, *a):
    subprocess.run(["git", "-C", str(w), "-c", "user.name=t", "-c", "user.email=t@t", *a],
                   check=True, capture_output=True)


def _block(n, titel, von="Harry"):
    return f"### HM-{n} — {titel}\n- **Angreifer**: {von}\n- **Schweregrad**: klein\n- **Status**: offen\n\n"


def _commit(w, nachricht):
    _git(w, "add", "-A")
    _git(w, "commit", "-q", "-m", nachricht)


def _repo(w, crlf=False):
    _git(w, "init", "-q")
    (w / "plans").mkdir()
    buch = w / "plans" / "beutebuch.md"
    buch.write_bytes(_block(1, "alt").encode())
    _commit(w, "start")
    (w / PLAN).write_text("x\n", encoding="utf-8")
    text = _block(1, "alt korrigiert") + _block(2, "neu", "Marv")
    buch.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode())
    _commit(w, "feat(stufe1): a")
    (w / "plans" / "team-kaskade-100-y.md").write_text("y\n", encoding="utf-8")
    _commit(w, "plan 100")
    return buch


def test_umbenannter_alter_fund_zaehlt_nicht(tmp_path):
    _repo(tmp_path)
    assert [f["nummer"] for f in abschluss.funde(tmp_path, PLAN)] == ["HM-2"]


def test_felder_aus_dem_archiv_nach_rotation(tmp_path):
    buch = _repo(tmp_path)
    (tmp_path / "plans" / "beutebuch-archiv.md").write_bytes(_block(2, "neu geaendert", "Marv").encode())
    buch.write_bytes(_block(1, "alt korrigiert").encode())
    _commit(tmp_path, "rotiert")
    assert abschluss.funde(tmp_path, PLAN) == [{
        "nummer": "HM-2", "titel": "neu", "angreifer": "Marv", "schweregrad": "klein", "status": "offen"}]


def test_crlf_beutebuch_liefert_titel_und_felder(tmp_path):
    _repo(tmp_path, crlf=True)
    f = abschluss.funde(tmp_path, PLAN)
    assert f == [{"nummer": "HM-2", "titel": "neu", "angreifer": "Marv", "schweregrad": "klein", "status": "offen"}]
