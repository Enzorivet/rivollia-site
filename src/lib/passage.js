// Le passage d'une page à l'autre est fait par le navigateur (« @view-transition » dans site.css), donc toujours fluide.
// Ici, on lui dit seulement quelle photo suivre : celle du bien cliqué devient le haut de sa fiche.
// Un navigateur qui ne connaît pas ces transitions change de page normalement.
const suivre = (a) => { document.querySelectorAll('.suivie').forEach((x) => x.classList.remove('suivie')); a?.querySelector('.vue')?.classList.add('suivie'); };
addEventListener('click', (e) => suivre(e.target.closest?.('a.bien') ?? e.target.closest?.('.bien')), true);

// Un rond doré « Voir » suit la souris sur la photo des biens (ordinateur seulement).
if (matchMedia('(hover:hover) and (pointer:fine) and (prefers-reduced-motion:no-preference)').matches && document.querySelector('a.bien')) {
  const rond = Object.assign(document.createElement('div'), { className: 'curseur', textContent: 'Voir' }); rond.setAttribute('aria-hidden', 'true'); document.body.append(rond);
  let x = 0, y = 0, cx = 0, cy = 0, tourne = false;
  const suit = () => { cx += (x - cx) * .2; cy += (y - cy) * .2; rond.style.translate = `${cx}px ${cy}px`; if (tourne = rond.classList.contains('la') || Math.abs(x - cx) > .5) requestAnimationFrame(suit); };
  addEventListener('pointermove', (e) => {
    const la = !!e.target.closest?.('a.bien .vue'); x = e.clientX; y = e.clientY;
    if (la && !rond.classList.contains('la') && !tourne) { cx = x; cy = y; }
    rond.classList.toggle('la', la); if (la && !tourne) { tourne = true; suit(); }
  }, { passive: true });
  document.addEventListener('pointerleave', () => rond.classList.remove('la'));
  addEventListener('scroll', () => rond.classList.remove('la'), { passive: true });
}
