import frank


def test_zusagen_doppelpunkt_in_zusicherung():
    block = '- **Erwartung**: Zusicherung "foo: bar": Der Test prüft X. Der Test prüft Y.'
    ergebnis = frank.zusagen({"block": block})
    assert ergebnis == ["Der Test prüft X.", "Der Test prüft Y."]
