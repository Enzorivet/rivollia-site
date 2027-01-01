// La carte de l'accueil : le vrai relief du sud de l'Ardèche en courbes de niveau, avec les communes où il y a des biens.
// L'altitude (en mètres x 16) est rangée dans le rouge et le vert de src/images/relief.png, fabriquée par scripts/relief.py.
import * as T from 'three';
const zone = document.getElementById('carte'), vueCarte = zone?.querySelector('.carte-vue');
const calme = matchMedia('(prefers-reduced-motion:reduce)').matches, petit = matchMedia('(max-width:860px)').matches;
const onglets = [...(zone?.querySelectorAll('[data-commune]') ?? [])];
let voler = () => {};
const choisir = (nom) => {
  onglets.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.commune === nom)));
  zone.querySelectorAll('[data-fiches]').forEach((f) => { f.hidden = f.dataset.fiches !== nom; });
  voler(nom);
};
onglets.forEach((b) => b.addEventListener('click', () => choisir(b.dataset.commune)));
if (vueCarte) new IntersectionObserver((e, o) => { if (e.some((x) => x.isIntersecting)) { o.disconnect(); lancer().catch(() => zone.classList.add('sans-carte')); } }, { rootMargin: '900px' }).observe(vueCarte);

async function lancer() {
  const cv = vueCarte.querySelector('canvas');
  const R = new T.WebGLRenderer({ canvas: cv, antialias: true });
  const img = new Image(); img.src = vueCarte.dataset.relief; await img.decode();
  const c = document.createElement('canvas'), W = c.width = img.width, H = c.height = img.height;
  const x2 = c.getContext('2d', { willReadFrequently: true }); x2.drawImage(img, 0, 0);
  const px = x2.getImageData(0, 0, W, H).data, alt = new Float32Array(W * H);
  for (let i = 0; i < alt.length; i++) alt[i] = (px[i * 4] * 256 + px[i * 4 + 1]) / 16;
  // Une unité = un kilomètre ; le relief est accentué deux fois.
  const O = 4.02, E = 4.78, S0 = 44.34, N = 44.86, LX = 60.3, LZ = 57.8, F = 2 / 1000;
  const my = (la) => Math.asinh(Math.tan(la * Math.PI / 180));
  const lieu = (lo, la) => [(lo - O) / (E - O) * LX - LX / 2, (my(N) - my(la)) / (my(N) - my(S0)) * LZ - LZ / 2];
  const haut = (x, z) => {
    const u = Math.min(W - 1.001, Math.max(0, (x / LX + .5) * (W - 1))), v = Math.min(H - 1.001, Math.max(0, (z / LZ + .5) * (H - 1)));
    const i = u | 0, j = v | 0, a = u - i, b = v - j, q = (m, n) => alt[n * W + m];
    return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b;
  };
  const S = new T.Scene(); S.background = new T.Color('#fff');
  const cam = new T.PerspectiveCamera(32, 1, .1, 200);
  const g = new T.PlaneGeometry(LX, LZ, petit ? 220 : 380, petit ? 210 : 364); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, haut(p.getX(i), p.getZ(i)) * F); g.computeVertexNormals();
  const lieux = JSON.parse(vueCarte.dataset.lieux).map((l) => { const [x, z] = lieu(l.lng, l.lat); return { ...l, x, z, y: haut(x, z) * F }; });
  const centre = lieux.reduce((a, l) => [a[0] + l.x / lieux.length, a[1] + l.z / lieux.length], [0, 0]);
  const U = { k: { value: calme ? 1 : 0 }, onde: { value: 99 }, large: { value: 0 }, foyer: { value: new T.Vector2(...centre) } };
  S.add(new T.Mesh(g, new T.ShaderMaterial({
    uniforms: U,
    vertexShader: 'uniform float k;varying float h;varying vec2 q;varying vec3 n;void main(){vec3 p=position;h=p.y*500.;q=p.xz;n=normal;p.y*=k;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}',
    fragmentShader: `uniform float k,onde,large;uniform vec2 foyer;varying float h;varying vec2 q;varying vec3 n;
      float trait(float f){float w=fwidth(f);return (1.-smoothstep(0.,1.25,abs(fract(f-.5)-.5)/w))*clamp(1.4-w*2.6,0.,1.);}
      void main(){float d=distance(q,foyer);float o=clamp(dot(normalize(n),normalize(vec3(-.55,.75,-.4))),0.,1.);
      vec3 c=mix(vec3(.885,.88,.865),vec3(1.),smoothstep(.25,.95,mix(.95,o,k)));
      c=mix(c,vec3(.60,.585,.55),trait(h/25.)*.42);c=mix(c,vec3(.72,.55,.20),trait(h/125.)*.75);
      c=mix(c,vec3(.85,.70,.36),exp(-pow((d-onde)*1.6,2.))*.85);
      c=mix(c,vec3(1.),smoothstep(10.,21.,d));if(large>0.)c=mix(vec3(1.),c,smoothstep(.30,.52,gl_FragCoord.x/large));gl_FragColor=vec4(c,1.);}`,
  })));
  const or = new T.Color('#b98d2f'), mat = new T.LineBasicMaterial({ color: or }), pt = new T.MeshBasicMaterial({ color: or });
  const etiq = lieux.map((l, i) => {
    const tige = 1.3 + (i % 3) * (petit ? 1.7 : 1.35); // hauteurs décalées : des communes voisines ne se recouvrent pas
    const t = new T.Line(new T.BufferGeometry().setFromPoints([new T.Vector3(0, 0, 0), new T.Vector3(0, tige, 0)]), mat); S.add(t);
    const s = new T.Mesh(new T.SphereGeometry(.09, 20, 14), pt); S.add(s);
    const b = document.createElement('button'); b.type = 'button'; b.className = 'epingle'; b.dataset.nom = l.nom; b.innerHTML = '<b></b><span></span>';
    b.firstChild.textContent = l.nom; b.lastChild.textContent = l.n > 1 ? `${l.n} biens` : l.note ?? '1 bien';
    b.addEventListener('click', () => choisir(l.nom)); vueCarte.append(b); return { l, t, s, b, tige };
  });
  // La caméra tourne autour d'un point ; choisir une commune la fait voler jusqu'à elle.
  const etat = { x: centre[0], z: centre[1], d: petit ? 26 : 21, h: .62 }, but = { ...etat };
  let angle = .5, tourne = 0, debut = 0, visible = false, avant = 0, vol = 0;
  voler = (nom) => {
    const l = lieux.find((x) => x.nom === nom); if (!l) return;
    Object.assign(but, { x: l.x, z: l.z, d: petit ? 14 : 11, h: .5 }); vol = performance.now();
    etiq.forEach((e) => e.b.classList.toggle('choisie', e.l === l)); if (calme) { Object.assign(etat, but); image(vol); }
  };
  const taille = () => { const w = vueCarte.clientWidth, h = vueCarte.clientHeight; cam.aspect = w / h; cam.setViewOffset(w, h, petit ? 0 : -w * .17, 0, w, h); R.setPixelRatio(Math.min(devicePixelRatio, 1.75)); R.setSize(w, h, false); U.large.value = petit ? 0 : cv.width; if (calme) image(performance.now()); };
  let prise = null;
  vueCarte.addEventListener('pointerdown', (e) => { if (!e.target.closest('button')) { prise = e.clientX; vueCarte.setPointerCapture(e.pointerId); } });
  vueCarte.addEventListener('pointermove', (e) => { if (prise !== null) { angle -= (e.clientX - prise) * .005; tourne = -(e.clientX - prise) * .005; prise = e.clientX; if (calme) image(performance.now()); } });
  ['pointerup', 'pointercancel'].forEach((n) => vueCarte.addEventListener(n, () => { prise = null; }));
  const v = new T.Vector3();
  function image(t) {
    const dt = Math.min(50, t - avant); avant = t;
    if (!calme) {
      const k = Math.min(1, (t - debut) / 2200); U.k.value = 1 - (1 - k) ** 3; U.onde.value = vol ? (t - vol) / 90 : (t - debut) / 110;
      if (prise === null) { angle += dt * .00004 + tourne; tourne *= .93; }
      const f = 1 - Math.exp(-dt * .0028); for (const n in etat) etat[n] += (but[n] - etat[n]) * f;
      if (vol) U.foyer.value.set(etat.x, etat.z);
    }
    const sol = haut(etat.x, etat.z) * F * U.k.value;
    cam.position.set(etat.x + Math.sin(angle) * Math.cos(etat.h) * etat.d, sol + Math.sin(etat.h) * etat.d, etat.z + Math.cos(angle) * Math.cos(etat.h) * etat.d);
    cam.lookAt(etat.x, sol + .4, etat.z); cam.updateMatrixWorld();
    const w = vueCarte.clientWidth, h = vueCarte.clientHeight;
    etiq.forEach(({ l, t: tr, s, b, tige }) => {
      const y = l.y * U.k.value, e = etat.d / (petit ? 26 : 21); tr.scale.y = e; tr.position.set(l.x, y, l.z); s.position.set(l.x, y + .06, l.z);
      v.set(l.x, y + tige * e, l.z).project(cam); b.style.transform = `translate(-50%,-100%) translate(${(v.x * .5 + .5) * w}px,${(-v.y * .5 + .5) * h}px)`; b.style.opacity = U.k.value;
    });
    R.render(S, cam);
  }
  taille(); addEventListener('resize', taille); zone.classList.add('prete');
  if (calme) return image(performance.now());
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; if (visible && !debut) debut = performance.now(); R.setAnimationLoop(visible ? image : null); }, { threshold: petit ? .2 : .25 }).observe(vueCarte);
}
