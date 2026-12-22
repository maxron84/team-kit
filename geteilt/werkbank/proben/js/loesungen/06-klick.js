export function verdrahte(wurzel, beiKlick) {
  const zuhoerer = (ereignis) => {
    const zelle = ereignis.target.closest(".zelle");
    if (zelle) beiKlick(Number(zelle.dataset.z), Number(zelle.dataset.s));
  };
  wurzel.addEventListener("click", zuhoerer);
  return () => wurzel.removeEventListener("click", zuhoerer);
}
