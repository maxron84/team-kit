# Fehler

## Regel

- Eine Funktion prüft ihre Eingabe dort, wo sie von außen kommt, und wirft mit `throw new <Fehler>(text)`:
  `RangeError` für einen Wert außerhalb des Bereichs (ein Feld neben dem Brett, ein besetztes Feld), `TypeError`
  für eine falsche Art (kein Brett, keine Zahl). Der Text sagt auf Deutsch, was nicht stimmt.
- Welche Fälle Fehler sind, sagt die Schnittstelle; was sie nicht nennt, liefert einen Wert (`false`, `[]`, `null`).
- Gefangen wird nur, wo man etwas tun kann: in `oberflaeche/spiel.js`, das dem Menschen den Text zeigt. Einen
  Fehler, den es nicht erwartet, wirft es weiter. Kein leeres `catch`.
- Was der Mensch wissen muss, steht in der Seite, nicht nur in der Konsole.
- Ein Test prüft über die Brücke den Namen des Fehlers, `pytest.raises(JsFehler, match="RangeError")`, und, wenn
  die Aufgabe den Text nennt, auch `fehler.value.nachricht`.

## Beispiel

```javascript
import { setzeStein } from "../logik/regeln.js";

export function pruefeLage(z, s, groesse) {
  if (!Number.isInteger(z) || !Number.isInteger(s)) {
    throw new TypeError("Zeile und Spalte sind ganze Zahlen");
  }
  if (z < 0 || z >= groesse || s < 0 || s >= groesse) {
    throw new RangeError(`Feld ${z},${s} liegt nicht auf dem Brett`);
  }
}

export function versuche(zustand, z, s, anzeige) {
  try {
    return setzeStein(zustand, z, s);
  } catch (fehler) {
    if (!(fehler instanceof RangeError)) throw fehler;
    anzeige.textContent = fehler.message;
    return zustand;
  }
}
```

## Nicht so

- `throw "kaputt"`: Ein Text ist kein Fehler; er hat keinen Namen, und der Test sieht kein `RangeError`.
- `catch (e) {}`: Der Fehler verschwindet, und das Spiel tut still nichts.
- `return -1` für einen Fall, den die Schnittstelle als Fehler nennt.
