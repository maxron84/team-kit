"""HM-21: beim Zurücksetzen löscht bau nur, was der Lauf kennt (`neu`, Abnahmeziele).

Zusicherungen: jede andere unversionierte, nicht ignorierte Datei wird mit Pfad und unveränderten
Bytes unter <WERKBANK_NOTIZEN>/bau/<plan>-stufe-<N>-<zeit>-zurueckgelegt/ abgelegt; nichts wird
überschrieben (zwei Versuche mit derselben Datei: beide Fassungen bleiben); der Baum ist danach
sauber; stderr und der `grund` der letzten Protokollzeile nennen sie.

Seit K30 laufen die Tests je Versuch in einer Wegwerf-Kopie. Die Tests hier schreiben deshalb über ORT, den
absoluten Pfad des Repos: So trifft ihre Datei das Repo wie vorher, wie Code eines Modells über einen absoluten
Pfad, und das Zurücklegen bleibt geprüft."""
import json

import bau
from test_bau import (FIX, KAPUTT, PLAN, QUELLE, _commit, _git, _schreibe, _unterbrich, bausteine,  # noqa: F401
                      drehbuch, eigen, inproc, projekt, umg)

ZAEHLER = ("import pathlib\n\nfrom rechner import add\n\n\ndef test_add():\n"
           "    d = pathlib.Path(ORT + 'erzeugt')\n    d.mkdir(exist_ok=True)\n"
           "    n = len(list(d.iterdir()))\n"
           "    (d / 'a.txt').write_bytes(b'x\\r\\n' + str(n).encode())\n"
           "    assert add(2, 3) == 5\n")
TEST_VERIRRT = ("from rechner import add\n\n\ndef test_add():\n"
                "    open(ORT + 'verirrt.txt', 'wb').write(b'\\xff\\r\\nmax')\n"
                "    import os\n    os.makedirs(ORT + 'neuer/ordner', exist_ok=True)\n"
                "    open(ORT + 'neuer/ordner/b.txt', 'w').write('b')\n    assert add(2, 3) == 5\n")


def _im_repo(repo, test):
    """Der Test mit ORT, dem absoluten Pfad des Repos (K30: er läuft in der Wegwerf-Kopie)."""
    return f"ORT = {repo.as_posix() + '/'!r}\n" + test


def tmp_path_notizen(tmp_path):
    return tmp_path / "protokoll-notizen"


def _ordner(tmp_path):
    return sorted((tmp_path_notizen(tmp_path) / "bau").glob("*-zurueckgelegt"))


def test_datei_des_tests_liegt_nach_exit_6_im_ordner_baum_sauber(umg, tmp_path):
    repo = umg.repo
    _schreibe(repo, QUELLE, _im_repo(repo, TEST_VERIRRT))
    _commit(repo, "quelle")
    with eigen(KAPUTT) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr
    assert not (repo / "verirrt.txt").exists()
    assert _git(repo, "status", "--porcelain", "--untracked-files=all") == ""
    ordner = _ordner(tmp_path)
    assert len(ordner) == 1 and ordner[0].name.startswith("plan-stufe-1-")
    assert (ordner[0] / "verirrt.txt").read_bytes() == b"\xff\r\nmax"
    assert (ordner[0] / "neuer" / "ordner" / "b.txt").read_text() == "b"
    assert "ckgelegt: verirrt.txt" in r.stderr
    assert "ckgelegt: neuer/ordner/b.txt" in r.stderr
    letzte = json.loads((tmp_path_notizen(tmp_path) / "protokoll.jsonl").read_text().splitlines()[-1])
    assert ordner[0].name in letzte["grund"]
    bericht = next((tmp_path_notizen(tmp_path) / "bau").glob("*.md")).read_text(encoding="utf-8")
    # HM-24: der Abschnitt selbst, nicht nur der Name (der steht auch im zitierten Auftrag)
    assert "\n## Zurückgelegte Dateien\n\n" in bericht
    assert "\n- verirrt.txt\n" in bericht and "\n- neuer/ordner/b.txt\n" in bericht


def test_zwei_versuche_legen_dieselbe_datei_an_beide_fassungen_bleiben(umg, tmp_path):
    repo = umg.repo
    _schreibe(repo, QUELLE, _im_repo(repo, ZAEHLER))
    _commit(repo, "quelle")
    with eigen(KAPUTT) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr
    ordner = _ordner(tmp_path)
    assert len(ordner) == 1
    dateien = sorted(p.name for p in (ordner[0] / "erzeugt").iterdir())
    assert len(dateien) >= 2, dateien
    assert (ordner[0] / "erzeugt" / "a.txt").read_bytes().startswith(b"x\r\n")
    assert _git(repo, "status", "--porcelain", "--untracked-files=all") == ""


# HM-24: Exit 3, 4, 130 und 0 legen je nach Weg ab oder gerade nicht.
LEGT_AN_ROT = ("from rechner import add\n\n\ndef test_add():\n"
               "    open(ORT + 'verirrt.txt', 'wb').write(b'\\xff\\r\\nmax')\n    assert add(2, 3) == 5\n")
LEGT_AN_GRUEN = ("def test_immer():\n    open(ORT + 'verirrt.txt', 'wb').write(b'\\xff\\r\\nmax')\n"
                 "    assert True\n")


def _liegt_im_ordner(tmp_path, repo):
    assert not (repo / "verirrt.txt").exists()
    assert _git(repo, "status", "--porcelain", "--untracked-files=all") == ""
    (ordner,) = _ordner(tmp_path)
    assert (ordner / "verirrt.txt").read_bytes() == b"\xff\r\nmax"


def test_exit_3_abnahme_ohne_aenderung_gruen_legt_die_datei_ab(umg, tmp_path):
    repo = umg.repo
    _schreibe(repo, QUELLE, _im_repo(repo, LEGT_AN_GRUEN))
    _commit(repo, "quelle")
    with eigen(KAPUTT) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 3, r.stderr
    assert a.anfragen == []
    _liegt_im_ordner(tmp_path, repo)


def test_exit_4_ohne_lm_studio_legt_die_datei_des_rot_laufs_ab(umg, tmp_path):
    repo = umg.repo
    _schreibe(repo, QUELLE, _im_repo(repo, LEGT_AN_ROT))
    _commit(repo, "quelle")
    with eigen(KAPUTT) as a:
        url = a.url
    r = umg.starte(url, PLAN, 1)
    assert r.returncode == 4, r.stderr
    _liegt_im_ordner(tmp_path, repo)


def test_strg_c_legt_die_datei_ab(inproc, monkeypatch, tmp_path):
    repo = inproc.repo
    _schreibe(repo, QUELLE, _im_repo(repo, LEGT_AN_ROT))
    _commit(repo, "quelle")
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(tmp_path_notizen(tmp_path)))
    monkeypatch.setattr(bau.lmrest, "auftrag", _unterbrich)
    with eigen(KAPUTT) as a:
        monkeypatch.setenv("WERKBANK_URL", a.url)
        code = bau.baue_stufe(PLAN, 1)
    assert code == 130
    _liegt_im_ordner(tmp_path, repo)


def test_exit_0_laesst_die_datei_im_baum_und_legt_nichts_ab(umg, tmp_path):
    repo = umg.repo
    _schreibe(repo, QUELLE, _im_repo(repo, LEGT_AN_ROT))
    _commit(repo, "quelle")
    with eigen(FIX) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr
    assert (repo / "verirrt.txt").read_bytes() == b"\xff\r\nmax"
    assert _ordner(tmp_path) == []
    assert "zurückgelegt" not in r.stderr
