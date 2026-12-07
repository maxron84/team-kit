"""HM-80: dieselbe Datei gibt dieselbe Art und Grenze, gleich wie ihr Pfad geschrieben wird."""
import textmass


def _lang(git_repo):
    (git_repo / "notizen").mkdir()
    (git_repo / "notizen" / "x.md").write_text("Wort " * 1800, encoding="utf-8", newline="\n")


def test_pfadformen_geben_dieselbe_art(git_repo):
    _lang(git_repo)
    absolut = str((git_repo / "notizen" / "x.md").resolve())
    formen = ["notizen/x.md", "notizen/../notizen/x.md", "./notizen/x.md", "notizen\\x.md", absolut]
    for f in formen:
        (b,) = textmass.bericht(git_repo, [f])
        assert b["art"] == "kurz", f
        assert b["grenze"] == textmass.GRENZE_KURZ, f
        assert b["pfad"] == "notizen/x.md", f
        assert b["hinweise"], f


def test_claude_md_bleibt_kit(git_repo):
    (git_repo / "CLAUDE.md").write_text("Ein Satz.\n", encoding="utf-8", newline="\n")
    (b,) = textmass.bericht(git_repo, [str((git_repo / "CLAUDE.md").resolve())])
    assert b["art"] == "kit"
