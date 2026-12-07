"""BL-7 (Kaskade 3, Stufe 1): Liegt der Notizordner im Ziel-Repo und ignoriert Git ihn nicht, lehnt
bau mit Exit 3 ab, bevor es etwas prüft oder schreibt."""
import subprocess
import sys

from test_bau import FIX, PLAN, WURZEL, _commit, _schreibe, eigen, projekt, umg  # noqa: F401

GRUND = ("Notizordner", "nicht ignoriert", "WERKBANK_NOTIZEN", ".gitignore")


def _starte(umg, url, *args, notizen=None):
    """Der dokumentierte Aufruf; ohne `notizen` auch ohne WERKBANK_NOTIZEN (Vorgabe: notizen/)."""
    env = umg.env(url)
    env.pop("WERKBANK_NOTIZEN", None)
    if notizen is not None:
        env["WERKBANK_NOTIZEN"] = str(notizen)
    return subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), "bau", *map(str, args)],
                          cwd=umg.repo, env=env, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


def _abgelehnt(umg, *args, notizen=None, ordner="notizen"):
    vorher = umg.zustand_repo()
    with eigen(FIX) as a:
        r = _starte(umg, a.url, *args, notizen=notizen)
    assert r.returncode == 3, f"Exit {r.returncode} statt 3:\n{r.stderr[-800:]}"
    for teil in GRUND + (ordner,):
        assert teil in r.stderr, f"{teil!r} fehlt auf stderr:\n{r.stderr[-800:]}"
    assert "bestand gruen" not in r.stderr, "erst nach dem Smoke-Test abgelehnt"
    assert a.anfragen == []
    assert umg.zustand_repo() == vorher
    assert not (umg.repo / ordner).exists(), f"{ordner}/ wurde angelegt"
    return r


def test_vorgabe_notizen_im_repo_nicht_ignoriert(umg):
    _abgelehnt(umg, PLAN, 1)


def test_trocken_ebenso(umg):
    assert _abgelehnt(umg, PLAN, 1, "--trocken").stdout == ""


def test_relativer_ordner_im_repo(umg):
    _abgelehnt(umg, PLAN, 1, notizen="eigene/notizen", ordner="eigene")


def test_absoluter_ordner_im_repo_nur_dateien_ignoriert(umg):
    _schreibe(umg.repo, ".gitignore", "__pycache__/\n.pytest_cache/\n*.jsonl\n")
    _commit(umg.repo, "nur jsonl ignoriert")
    _abgelehnt(umg, PLAN, 1, notizen=umg.repo / "notizen")


def test_ignorierter_ordner_im_repo_baut_und_der_baum_bleibt_sauber(umg):
    # /notizen/ erkennt Git für einen fehlenden Ordner nur mit "/" am Ende des Pfads
    _schreibe(umg.repo, ".gitignore", "__pycache__/\n.pytest_cache/\n/notizen/\n")
    _commit(umg.repo, "notizen ignoriert")
    with eigen(FIX) as a:
        r = _starte(umg, a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr[-800:]
    assert (umg.repo / "notizen" / "protokoll.jsonl").is_file()
    assert umg.zustand_repo()[1] == []


def test_falscher_aufruf_bleibt_exit_2(umg):
    vorher = umg.zustand_repo()
    with eigen(FIX) as a:
        r = _starte(umg, a.url, "plans/gibt-es-nicht.md", 1)
    assert r.returncode == 2, r.stderr[-800:]
    assert a.anfragen == [] and umg.zustand_repo() == vorher
