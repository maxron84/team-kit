export function zeichne(gitter, wurzel, dok) {
  wurzel.replaceChildren();
  gitter.forEach((zeile, z) => {
    const reihe = dok.createElement("div");
    reihe.className = "zeile";
    zeile.forEach((wert, s) => {
      const zelle = dok.createElement("div");
      zelle.className = "zelle";
      zelle.dataset.z = String(z);
      zelle.dataset.s = String(s);
      zelle.textContent = String(wert);
      reihe.appendChild(zelle);
    });
    wurzel.appendChild(reihe);
  });
}
