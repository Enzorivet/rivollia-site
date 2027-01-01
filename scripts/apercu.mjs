// Transforme la version construite (dist/) en dossier ouvrable partout : liens relatifs, sans serveur.
import { cp, readdir, readFile, rm, writeFile } from 'node:fs/promises';
import { dirname, join, relative } from 'node:path';
await rm('apercu', { recursive: true, force: true });
await cp('dist', 'apercu', { recursive: true });
for (const f of (await readdir('apercu', { recursive: true })).filter((x) => /\.(html|css)$/.test(x))) {
  const base = relative(dirname(f), '.') || '.';
  const chemin = (p) => {
    if (p.endsWith('/') && p !== '/') return `${join(base, p)}`;
    const [, page, reste] = p.match(/^([^?#]*)(.*)$/);
    return join(base, page === '/' ? 'index.html' : /\.\w+$/.test(page) ? page : `${page}.html`) + reste;
  };
  let t = await readFile(join('apercu', f), 'utf8');
  t = t.replace(/\b(href|src|action|value|poster|data-films|data-relief)="(\/[^"/][^"]*|\/)"/g, (_, a, p) => `${a}="${chemin(p)}"`)
    .replace(/srcset="([^"]+)"/g, (_, s) => `srcset="${s.replace(/(^|, )(\/\S+)/g, (_, d, p) => d + chemin(p))}"`)
    .replace(/url\((["']?)(\/[^)"']+)/g, (_, q, p) => `url(${q}${chemin(p)}`);
  await writeFile(join('apercu', f), t);
}
const accueil = await readFile('apercu/index.html', 'utf8');
await writeFile('apercu/index.html', accueil.replace('</title>', '</title><meta name="claude:search" content="Site immobilier Rivollia, aperçu : accueil, biens à vendre, locations, fiches de biens, calcul de rentabilité, Love Room, contact. Style noir, blanc et or avec grandes photos. Équivalent d\'un site d\'agence ou de promoteur immobilier.">'));
