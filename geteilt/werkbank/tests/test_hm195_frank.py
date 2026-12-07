"""HM-195 war ein Fehlalarm (Closeout K31): setattr("mod.name", attr, None) ersetzt in pytest nichts. attrappen zählt
bei setattr mit gepunkteter Zeichenkette nur das Paar (mod, name); der Fund nennt bar, also zählt nichts (HM-206)."""
import frank


def test_hm195_frank():
    test_code = 'def test_foo():\n    attr = "bar"\n    monkeypatch.setattr("mod.name", attr, None)\n'
    block = '- **Ort des Fixes**: `src/mod.py` `bar`\n'
    assert frank.attrappen(test_code, block) == []
