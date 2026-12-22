export function setze(gitter, z, s, wert) {
  if (!(z >= 0 && z < gitter.length && s >= 0 && s < gitter[z].length)) throw new RangeError("außerhalb");
  return gitter.map((zeile, i) => (i === z ? zeile.map((w, j) => (j === s ? wert : w)) : [...zeile]));
}
