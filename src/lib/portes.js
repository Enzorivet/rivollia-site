// L'immeuble de l'accueil. Un film avance jusqu'aux trois portes ; un clic en ouvre une et l'on entre.
// Films et images calculés avec Blender : voir « Immeuble de l'accueil » dans le README.
const section = document.getElementById('portes');
if (section) {
  const calme = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const film = section.querySelector('video'), choix = section.querySelector('.choix'), portes = [...choix.children], base = film.dataset.films;
  // Place des portes dans la dernière image : centres, demi-largeur, haut (sous le nom) et bas, en fractions de l'image.
  const formats = {
    l: { w: 1440, h: 810, x: [.262, .5, .738], l: .075, haut: .33, bas: .735 },
    p: { w: 640, h: 1000, x: [.172, .5, .828], l: .096, haut: .538, bas: .724 },
  };
  const nom = matchMedia('(max-aspect-ratio:1/1)').matches ? 'p' : 'l', f = formats[nom];
  const sources = (v, n) => { v.replaceChildren(...[['mp4', 'video/mp4'], ['webm', 'video/webm']].map(([e, type]) => Object.assign(document.createElement('source'), { src: `${base}${n}.${e}`, type }))); v.load(); };
  function placer() {
    const W = section.clientWidth, H = section.clientHeight, z = Math.max(W / f.w, H / f.h), x = (W - f.w * z) / 2, y = (H - f.h * z) / 2;
    choix.style.setProperty('--ecart', `${(f.x[1] - f.x[0]) * f.w * z - 8}px`);
    portes.forEach((a, i) => Object.assign(a.style, { left: `${x + (f.x[i] - f.l) * f.w * z}px`, top: `${y + f.haut * f.h * z}px`, width: `${2 * f.l * f.w * z}px`, height: `${(f.bas - f.haut) * f.h * z}px` }));
  }
  const entrees = [];
  let pris = false;
  function arrive() {
    if (section.classList.contains('la')) return;
    section.classList.add('la'); try { sessionStorage.setItem('immeuble', '1'); } catch { /* navigation privée */ }
    if (calme) return;
    // Les trois ouvertures se chargent dès que l'on est devant les portes : le clic répond tout de suite.
    portes.forEach((_, i) => { const v = Object.assign(document.createElement('video'), { muted: true, playsInline: true, preload: 'auto', className: 'entree' }); v.setAttribute('aria-hidden', 'true'); sources(v, nom + i); v.lastChild.addEventListener('error', () => { entrees[i] = null; }); choix.before(v); entrees[i] = v; });
  }
  let vu = false; try { vu = !!sessionStorage.getItem('immeuble'); } catch { /* navigation privée */ }
  placer(); addEventListener('resize', placer);
  if (calme || vu) arrive();
  else {
    film.addEventListener('playing', () => section.classList.add('avance'), { once: true });
    film.addEventListener('ended', arrive, { once: true });
    sources(film, nom);
    film.lastChild.addEventListener('error', arrive);
    film.play().catch(arrive); // lecture automatique refusée (économie d'énergie) : on arrive directement devant les portes
    setTimeout(() => section.classList.contains('avance') || arrive(), 6000);
  }

  function entrer(n, adresse) {
    pris = true; arrive();
    const v = entrees[n], partir = () => { partir.fait ||= (location.href = adresse, true); };
    if (!v) return partir();
    v.onended = v.onerror = partir; v.classList.add('ouvre');
    v.play().catch(partir);
    setTimeout(() => v.currentTime > 0 || partir(), 1500); setTimeout(partir, 5000);
  }
  // Les portes, mais aussi le menu tant que l'immeuble est à l'écran.
  addEventListener('click', (e) => {
    const a = e.target.closest?.('#portes .choix a, #nav a');
    if (!a || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const n = portes.findIndex((q) => q === a || (q.pathname === a.pathname && !q.pathname.includes('contact')));
    if (n < 0 || section.getBoundingClientRect().bottom < innerHeight * .5) return;
    e.preventDefault(); if (pris) return;
    document.getElementById('nav').classList.remove('ouvert');
    entrer(n, portes[n].href);
  }, true);
  addEventListener('pageshow', (e) => { if (e.persisted) { pris = false; entrees.forEach((v) => { if (!v) return; v.classList.remove('ouvre'); v.currentTime = 0; }); } });
}
