// L'immeuble de l'accueil. Un film avance jusqu'aux deux portes ; un clic en ouvre une et l'on entre.
// Changer « ?v= » ici et dans index.astro quand les films changent : les navigateurs les gardent une semaine.
// Films et images calculés avec Blender : voir « Immeuble de l'accueil » dans le README.
const section = document.getElementById('portes');
if (section) {
  const calme = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const film = section.querySelector('video'), choix = section.querySelector('.choix'), portes = [...choix.children], base = film.dataset.films;
  // Place des portes dans la dernière image : centres, demi-largeur, haut (sous le nom) et bas, en fractions de l'image.
  const formats = {
    l: { w: 1440, h: 810, x: [.324, .676], l: .082, haut: .33, bas: .765 },
    p: { w: 800, h: 1250, x: [.215, .785], l: .135, haut: .48, bas: .74 },
  };
  const nom = matchMedia('(max-aspect-ratio:1/1)').matches ? 'p' : 'l', f = formats[nom];
  const sources = (v, n) => { v.replaceChildren(...[['mp4', 'video/mp4'], ['webm', 'video/webm']].map(([e, type]) => Object.assign(document.createElement('source'), { src: `${base}${n}.${e}?v=2`, type }))); v.load(); };
  function placer() {
    const W = section.clientWidth, H = section.clientHeight, z = Math.max(W / f.w, H / f.h), x = (W - f.w * z) / 2, y = (H - f.h * z) / 2;
    portes.forEach((a, i) => Object.assign(a.style, { left: `${x + (f.x[i] - f.l) * f.w * z}px`, top: `${y + f.haut * f.h * z}px`, width: `${2 * f.l * f.w * z}px`, height: `${(f.bas - f.haut) * f.h * z}px` }));
  }
  const entrees = [];
  let pris = false;
  function arrive() {
    if (section.classList.contains('la')) return;
    section.classList.add('la');
    if (calme) return;
    // Les deux ouvertures se chargent dès que l'on est devant les portes : le clic répond tout de suite.
    portes.forEach((_, i) => { const v = Object.assign(document.createElement('video'), { muted: true, playsInline: true, preload: 'auto', className: 'entree' }); v.setAttribute('aria-hidden', 'true'); sources(v, nom + i); v.lastChild.addEventListener('error', () => { entrees[i] = null; }); choix.before(v); entrees[i] = v; });
  }
  // Le zoom se rejoue à chaque arrivée sur l'accueil, sauf avec le bouton « Retour » du navigateur.
  const vu = performance.getEntriesByType('navigation')[0]?.type === 'back_forward';
  placer(); addEventListener('resize', placer);
  if (calme || vu) arrive();
  else {
    // Lecture automatique refusée (iPhone en économie d'énergie) ou film trop long à venir : même zoom avec les deux images.
    const zoomer = () => { if (/avance|zoome|la/.test(section.className.replace('portes', ''))) return; film.pause(); section.classList.add('zoome'); setTimeout(arrive, 3300); };
    film.addEventListener('timeupdate', () => film.currentTime > 0 && !section.classList.contains('zoome') && section.classList.add('avance'));
    film.addEventListener('ended', arrive, { once: true });
    sources(film, nom);
    film.lastChild.addEventListener('error', zoomer);
    film.play().catch(zoomer);
    setTimeout(zoomer, 3500);
    // Pressé ? Un toucher pendant le film mène tout de suite devant les portes.
    section.addEventListener('click', () => { if (!section.classList.contains('la')) arrive(); });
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
