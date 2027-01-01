// Récupère les biens à montrer dans le CRM, et leurs photos.
// Si le CRM ne répond pas, le script échoue : l'hébergeur garde alors la version précédente du site.
import { mkdir, readFile, rm, writeFile } from 'node:fs/promises';
import sharp from 'sharp';

try { process.loadEnvFile('.env'); } catch { /* en ligne, les variables viennent de l'hébergeur */ }
const url = process.env.PUBLIC_SUPABASE_URL;
const cle = process.env.PUBLIC_SUPABASE_KEY;
if (!url || !cle) throw new Error('PUBLIC_SUPABASE_URL et PUBLIC_SUPABASE_KEY sont à renseigner (voir .env.example).');

const config = await readFile('src/config.ts', 'utf8');
const vides = [...config.split('legal:')[1].matchAll(/(\w+): ''/g)].map((m) => m[1]);
if (vides.length) {
  const message = `Mentions légales à compléter dans src/config.ts : ${vides.join(', ')}.`;
  if (process.env.npm_lifecycle_event === 'build') throw new Error(message);
  console.warn(message);
}

const entetes = { apikey: cle, 'content-type': 'application/json' };
async function rpc(nom) {
  const r = await fetch(`${url}/rest/v1/rpc/${nom}`, { method: 'POST', headers: entetes, body: '{}' });
  if (!r.ok) throw new Error(`Le CRM a répondu ${r.status} pour ${nom}.`);
  return r.json();
}

const [annonces, suivis, telephone] = await Promise.all([rpc('annonces_site'), rpc('biens_a_suivre'), rpc('numero_equipe')]);

async function photo(chemin, sortie) {
  const adresse = chemin.split('/').map(encodeURIComponent).join('/');
  const r = await fetch(`${url}/storage/v1/object/authenticated/photos/${adresse}`, { headers: { apikey: cle } });
  if (!r.ok) throw new Error(`Photo illisible (${r.status}) : ${sortie}.`);
  // rotate() applique l'orientation du téléphone ; les coordonnées GPS sont retirées au passage.
  await sharp(Buffer.from(await r.arrayBuffer())).rotate().resize(2000, 2000, { fit: 'inside', withoutEnlargement: true })
    .webp({ quality: 82 }).toFile(sortie);
}
for (const dossier of ['src/images/annonces', 'src/images/suivis']) { await rm(dossier, { recursive: true, force: true }); await mkdir(dossier, { recursive: true }); }

for (const a of annonces) {
  await mkdir(`src/images/annonces/${a.id}`, { recursive: true });
  await Promise.all(a.photos.map((chemin, i) => photo(chemin, `src/images/annonces/${a.id}/${i}.webp`)));
}
// Biens loués ou bientôt disponibles : leur photo de couverture, et une photo par immeuble.
const immeubles = new Map(suivis.filter((s) => s.photo_immeuble).map((s) => [s.immeuble, s.photo_immeuble]));
await Promise.all([
  ...suivis.filter((s) => s.photos.length).map((s) => photo(s.photos[0], `src/images/suivis/${s.id}.webp`)),
  ...[...immeubles].map(([id, chemin]) => photo(chemin, `src/images/suivis/${id}.webp`)),
]);
await writeFile('src/data/annonces.json', JSON.stringify({ annonces, suivis, telephone }, null, 1));
console.log(`${annonces.length} annonce(s) et ${suivis.length} bien(s) à suivre récupérés du CRM.`);
