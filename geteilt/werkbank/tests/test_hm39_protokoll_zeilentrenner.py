"""HM-39: `protokoll.lies` trennt nur an `\n`; U+2028/U+2029/U+0085 im `grund` zerbrechen die Zeile nicht."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import protokoll  # noqa: E402

TRENNER = [" ", " ", "\u0085", "\x1c", "\x1d", "\x1e", "\x0b", "\x0c"]


def test_grund_mit_unicode_zeilentrennern_ist_round_trip_fest(tmp_path):
    for i, z in enumerate(TRENNER):
        protokoll.anhaengen(tmp_path, ergebnis="fehler", grund=f"a{z}b", versuch=i)
    zeilen = protokoll.lies(tmp_path)
    assert [x["grund"] for x in zeilen] == [f"a{z}b" for z in TRENNER]
    assert [x["versuch"] for x in zeilen] == list(range(len(TRENNER)))


def test_leere_zeilen_werden_uebergangen(tmp_path):
    protokoll.anhaengen(tmp_path, ergebnis="ok")
    with open(tmp_path / protokoll.DATEINAME, "a", encoding="utf-8", newline="\n") as f:
        f.write("\n\n")
    assert len(protokoll.lies(tmp_path)) == 1
