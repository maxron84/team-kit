export function leeresGitter(zeilen, spalten, wert) {
  if (!Number.isInteger(zeilen) || !Number.isInteger(spalten) || zeilen < 1 || spalten < 1) {
    throw new RangeError("Größe");
  }
  return Array.from({ length: zeilen }, () => Array(spalten).fill(wert));
}
