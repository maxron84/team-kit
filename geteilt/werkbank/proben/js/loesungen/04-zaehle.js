export function zaehle(gitter, ...werte) {
  const ergebnis = {};
  for (const w of werte) ergebnis[w] = 0;
  for (const zeile of gitter) for (const w of zeile) for (const g of werte) if (w === g) ergebnis[g] += 1;
  return ergebnis;
}
