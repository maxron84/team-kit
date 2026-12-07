import lmrest

BLOCK = (
    "src/x.py\n<<<<<<< SEARCH\na\n=======\n"
    'text = re.sub(r"<think>.*?</think>", "", text)\n>>>>>>> REPLACE\n'
)


def test_denkmarken_im_code_bleiben():
    assert lmrest._bereinige(BLOCK) == BLOCK.strip()


def test_schliessmarke_im_zweiten_block_loescht_den_ersten_nicht():
    text = BLOCK + BLOCK.replace("<think>.*?", "x</think>")
    assert lmrest._bereinige(text) == text.strip()


def test_denkanteil_am_anfang_wird_entfernt():
    assert lmrest._bereinige("<think>a</think>\n" + BLOCK) == BLOCK.strip()


def test_denkanteil_am_anfang_mit_suchmarke_wird_entfernt():
    denken = "<think>Ich schreibe <<<<<<< SEARCH mit x = 1.</think>\n"
    assert lmrest._bereinige(denken + BLOCK) == BLOCK.strip()


def test_denkanteil_ohne_eroeffnung_wird_entfernt():
    assert lmrest._bereinige("ueberlegt</think>Antwort") == "Antwort"
