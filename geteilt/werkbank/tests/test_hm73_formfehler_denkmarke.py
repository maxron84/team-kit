"""HM-73: formfehler meldet Denkmarken (<think>, </think>), auch unvollstaendige und mitten im Text."""
import abschluss

SATZ = "Das ist ein Satz mit 3,68 USD und 24.000 Token. "


def test_offene_denkmarke_ohne_schluss():
    assert abschluss.formfehler("<think>Ich überlege. Erst die Kosten. Dann der Rest.") == ["Denkmarke"]


def test_marke_mitten_im_text_und_schlussmarke():
    assert abschluss.formfehler("Erst das. </think> Dann das. Und Ende.") == ["Denkmarke"]
    assert abschluss.formfehler("Satz eins. Satz <THINK> zwei. Satz drei.") == ["Denkmarke"]


def test_normaler_text_bleibt_in_form():
    assert abschluss.formfehler(SATZ * 3) == []
    assert abschluss.formfehler("Wir denken (think) an 3 < 5 und 7 > 2. Ja. Nein.") == []
