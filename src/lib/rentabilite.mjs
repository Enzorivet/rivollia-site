/** Rentabilité brute : loyers d'un an / (prix + frais de notaire + travaux). */
export function rentabilite(prix, travaux, fraisPourcent, loyer) {
  if (!(prix > 0) || !(loyer > 0) || travaux < 0 || fraisPourcent < 0) return null;
  const cout = prix * (1 + fraisPourcent / 100) + travaux;
  return { taux: (loyer * 1200) / cout, loyers: loyer * 12, cout };
}
