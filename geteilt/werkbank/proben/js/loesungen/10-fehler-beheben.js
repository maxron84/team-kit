export const RICHTUNGEN = [[-1, 0], [-1, 1], [0, 1], [1, 1], [1, 0], [1, -1], [0, -1], [-1, -1]];

function imGitter(gitter, z, s) {
  return z >= 0 && z < gitter.length && s >= 0 && s < gitter[z].length;
}

export function umzudrehen(gitter, z, s, spieler) {
  const gegner = spieler === "S" ? "W" : "S";
  const ergebnis = [];
  for (const [dz, ds] of RICHTUNGEN) {
    const reihe = [];
    let [y, x] = [z + dz, s + ds];
    while (imGitter(gitter, y, x) && gitter[y][x] === gegner) {
      reihe.push([y, x]);
      y += dz;
      x += ds;
    }
    if (reihe.length > 0 && imGitter(gitter, y, x) && gitter[y][x] === spieler) {
      ergebnis.push(...reihe);
    }
  }
  return ergebnis;
}
