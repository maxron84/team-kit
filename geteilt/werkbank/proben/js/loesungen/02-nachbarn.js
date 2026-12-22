export const RICHTUNGEN = [[-1, 0], [-1, 1], [0, 1], [1, 1], [1, 0], [1, -1], [0, -1], [-1, -1]];
export function imGitter(gitter, z, s) {
  return z >= 0 && z < gitter.length && s >= 0 && s < gitter[z].length;
}
export function nachbarn(gitter, z, s) {
  if (!imGitter(gitter, z, s)) throw new RangeError("außerhalb");
  return RICHTUNGEN.map(([dz, ds]) => [z + dz, s + ds]).filter(([y, x]) => imGitter(gitter, y, x));
}
