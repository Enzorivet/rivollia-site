const simple = (/** @type {string} */ s) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[-'’\s]+/g, ' ').trim();

/** @param {HTMLFormElement} f @returns {Record<string, string>} les critères remplis */
export const criteres = (f) => Object.fromEntries([...new FormData(f)].filter(([k, v]) => k !== 'projet' && String(v).trim()).map(([k, v]) => [k, String(v).trim()]));

/** @param {Record<string, string>} c */
export const enQuestion = (c) => { const q = new URLSearchParams(c).toString(); return q ? `?${q}` : ''; };

/**
 * Un bien sans l'information demandée (prix, surface, pièces, travaux, meublé) n'est pas proposé quand ce critère est rempli.
 * @param {Record<string, string | undefined>} b @param {Record<string, string>} c
 */
export function correspond(b, c) {
  const n = (/** @type {string | undefined} */ x) => (x ? Number(x) : NaN);
  return (!c.ville || simple(b.lieu ?? '').includes(simple(c.ville)))
    && (!c.type || b.type === c.type)
    && (!c.travaux || b.travaux === c.travaux)
    && (!c.meuble || b.meuble === c.meuble)
    && (!c.min || n(b.montant) >= +c.min)
    && (!c.max || n(b.montant) <= +c.max)
    && (!c.surface || n(b.surface) >= +c.surface)
    && (!c.pieces || n(b.pieces) >= +c.pieces);
}
