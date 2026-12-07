import frank


def test_attrappen_dotted_string_setattr():
    test_code = (
        "import bausteine\n"
        "\n"
        "def test_foo(monkeypatch):\n"
        '    monkeypatch.setattr("bausteine.smoke_test", "fake")\n'
        "    assert True\n"
    )
    block = "- **Realität**: Der Code ruft `bausteine.smoke_test(wurzel)` auf."
    assert frank.attrappen(test_code, block) == ["bausteine.smoke_test"]
