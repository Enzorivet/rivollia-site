import { textes } from './textes';
import type { ImageMetadata } from 'astro';

/** Une ligne renvoyée par la fonction `annonces_site()` du CRM. */
export interface Annonce {
  id: string;
  reference: string | null;
  titre: string | null;
  description: string | null;
  usage: 'Vente' | 'Location';
  type: string;
  etat: string | null;
  statut: string;
  commune: string | null;
  cp: string | null;
  surface: number | null;
  pieces: number | null;
  chambres: number | null;
  etage: string | null;
  exterieur: string[] | null;
  equipements: string[] | null;
  dpe: string | null;
  ges: string | null;
  dep_min: number | null;
  dep_max: number | null;
  prix: number | null;
  charges_copro_an: number | null;
  loyer_hc: number | null;
  charges_locatives: number | null;
  depot_garantie: number | null;
  photos: string[];
  contact_nom: string | null;
  contact_tel: string | null;
  emplacement: string | null;
  comprend: string | null;
  disponible_le: string | null;
  syndic: string | null;
  toiture: string | null;
  facade: string | null;
}

/** Une ligne de `biens_a_suivre()` : un logement loué, ou un bien bientôt à vendre ou à louer. */
export interface Suivi {
  id: string;
  suite: 'loue' | 'bientot';
  usage: 'Vente' | 'Location';
  type: string;
  etat: string | null;
  commune: string | null;
  surface: number | null;
  immeuble: string | null;
  prevu_le: string | null;
}

interface Donnees {
  annonces: Annonce[];
  suivis?: Suivi[];
  telephone: string | null;
}

export const DEMO = process.env.SITE_DEMO === '1';
/** Aperçu privé avec les vrais biens du CRM : même site, bandeau en haut, jamais indexé. */
export const APERCU = DEMO || process.env.SITE_APERCU === '1';

const fichiers = import.meta.glob<Donnees>('../data/*.json', { eager: true, import: 'default' });
const donnees = fichiers[DEMO ? '../data/demo.json' : '../data/annonces.json'];
if (!donnees) throw new Error('Annonces absentes : lance « npm run sync », ou « npm run build:demo » pour la démonstration.');

export const annonces = donnees.annonces;
export const telephone = donnees.telephone;
/** Le bien mis en avant passe en premier : meublé d'abord, puis le plus grand. */
const enAvant = (x: Annonce, y: Annonce) => +!!y.equipements?.includes('Meublé') - +!!x.equipements?.includes('Meublé') || (y.surface ?? 0) - (x.surface ?? 0);
export const aVendre = annonces.filter((a) => a.usage === 'Vente').sort(enAvant);
export const aLouer = annonces.filter((a) => a.usage === 'Location').sort(enAvant);

const photos = import.meta.glob<ImageMetadata>('../images/annonces/**/*.webp', { eager: true, import: 'default' });
/** Les photos téléchargées depuis le CRM, dans l'ordre choisi dans le CRM. */
export const photosDe = (a: Annonce) =>
  DEMO ? [] : a.photos.map((_, i) => photos[`../images/annonces/${a.id}/${i}.webp`]).filter(Boolean);

const suivis = donnees.suivis ?? [];
export const bientotAVendre = suivis.filter((s) => s.usage === 'Vente');
export const dejaLoues = suivis.filter((s) => s.usage === 'Location');
const photosSuivis = import.meta.glob<ImageMetadata>('../images/suivis/*.webp', { eager: true, import: 'default' });
export const photoSuivi = (id: string | null) => (DEMO || !id ? undefined : photosSuivis[`../images/suivis/${id}.webp`]);
export const nomSuivi = (s: Suivi) => `${s.type}${s.etat === 'Rénové' ? ' rénové' : ''}${s.surface ? ` de ${nombre(s.surface, 0)}\u00a0m²` : ''}`;
/** « Vers mars 2027 » : la date prévue dans le CRM, tant qu'elle n'est pas passée. */
export const quand = (s: Suivi) => (s.prevu_le && new Date(s.prevu_le) > new Date() ? `Vers ${new Date(s.prevu_le).toLocaleDateString('fr-FR', { month: 'long', year: 'numeric', timeZone: 'UTC' })}` : null);
/** Regroupés par immeuble : le plus fourni d'abord, puis par date prévue. */
export function parImmeuble(liste: Suivi[]): Suivi[][] {
  const g = new Map<string, Suivi[]>();
  for (const s of liste) g.set(s.immeuble ?? s.id, [...(g.get(s.immeuble ?? s.id) ?? []), s]);
  return [...g.values()].map((l) => l.sort((x, y) => (x.prevu_le ?? '9').localeCompare(y.prevu_le ?? '9') || (y.surface ?? 0) - (x.surface ?? 0))).sort((x, y) => y.length - x.length);
}

const nombre = (n: number, decimales = 0) => n.toLocaleString('fr-FR', { maximumFractionDigits: decimales });
export const euros = (n: number) => `${nombre(n)}\u00a0€`;
export const surface = (a: Annonce) => (a.surface ? `${nombre(a.surface, 1)}\u00a0m²` : null);

export function prix(a: Annonce): string {
  if (a.usage === 'Location') {
    if (!a.loyer_hc) return 'Loyer sur demande';
    return a.charges_locatives
      ? `${euros(a.loyer_hc + a.charges_locatives)} / mois charges comprises`
      : `${euros(a.loyer_hc)} / mois hors charges`;
  }
  return a.prix ? euros(a.prix) : 'Prix sur demande';
}

const motMeuble = (a: Annonce) => (a.equipements?.includes('Meublé') ? ' meublé' : '');
export const pieces = (a: Annonce) => (a.pieces ? `${a.pieces} pièce${a.pieces > 1 ? 's' : ''}` : null);
export const prixAuM2 = (a: Annonce) => (a.prix && a.surface ? `${euros(Math.round(a.prix / a.surface))} / m²` : null);

export function titre(a: Annonce): string {
  // La ville est toujours affichée à côté : on l'enlève si elle termine déjà le titre du CRM.
  if (a.titre) return a.commune ? a.titre.replace(new RegExp(`\\s*[–-]\\s*${a.commune}\\s*$`), '') : a.titre;
  const nom = a.type === 'Appartement' && a.pieces === 1 && (a.surface ?? 99) < 35 ? 'Studio' : a.type;
  const etat = a.etat === 'À rénover' ? ' à rénover' : a.etat === 'Rénové' ? ' rénové' : '';
  return `${nom}${motMeuble(a)}${etat}${a.surface ? ` de ${surface(a)}` : ''}`;
}

/** Pour la recherche, d'après l'état saisi dans le CRM. Vide si l'état n'est pas rempli : le bien n'est alors pas proposé quand on choisit « avec » ou « sans ». */
export const travaux = (a: Annonce) => (a.etat === 'À rénover' ? 'avec' : ['Rénové', 'Bon état', 'Neuf'].includes(a.etat ?? '') ? 'sans' : '');

/** De même pour « Meublé » ou « Non meublé », coché dans les équipements du CRM. */
export const meuble = (a: Annonce) => (a.equipements?.includes('Meublé') ? 'oui' : a.equipements?.includes('Non meublé') ? 'non' : '');

/** « 0 », « 3e », « 3e et dernier »… tels que saisis dans le CRM, écrits en clair. */
export function etage(a: Annonce): string | null {
  const e = a.etage?.trim();
  if (!e) return null;
  if (/^(0|rdc)$/i.test(e)) return 'Rez-de-chaussée';
  return /^\d+(er|e)( et dernier)?$/.test(e) ? `${e} étage` : e;
}

const etatTravaux: Record<string, string> = { 'Bon état': 'est en bon état', 'Refaite avant la vente': 'sera refaite avant la vente', 'Sera refaite': 'sera refaite' };

/** La description saisie dans le CRM ; à défaut, le texte de « textes.ts », ou une phrase faite avec la fiche.
 *  Les travaux, la toiture, la façade et la disponibilité sont toujours lus dans le CRM. */
export function description(a: Annonce): string {
  if (a.description) return a.description;
  const propre = textes[a.reference ?? ''];
  const blocs = [propre && propre.etat === a.etat ? propre.texte : presentation(a)];
  const t = a.toiture && etatTravaux[a.toiture], f = a.facade && etatTravaux[a.facade];
  const immeuble = t && t === f ? `La toiture et la façade ${t.replace('sera refaite', 'seront refaites').replace('est en', 'sont en')}.`
    : t && f ? `La toiture ${t} et la façade ${f}.` : t ? `La toiture ${t}.` : f ? `La façade ${f}.` : '';
  const aRefaire = a.etat === 'À rénover' ? "Le bien est vendu à rénover : électricité, plomberie, isolation et sols sont à reprendre." : '';
  blocs.push([aRefaire, immeuble].filter(Boolean).join(' '));
  if (a.usage === 'Location' && a.statut === 'Disponible' && !a.disponible_le) blocs.push('Le logement est disponible tout de suite.');
  return blocs.filter(Boolean).join('\n\n');
}

function presentation(a: Annonce): string {
  const e = etage(a);
  const ou = e === 'Rez-de-chaussée' ? 'au rez-de-chaussée' : e?.includes('étage') ? `au ${e}` : null;
  const lieu = a.emplacement ?? (a.commune ? `à ${a.commune}` : null);
  const phrases = [`${[titre(a), (a.pieces ?? 0) > 1 ? pieces(a) : null, ou, lieu].filter(Boolean).join(', ')}.`];
  if (a.comprend) phrases.push(`Il comprend ${a.comprend}.`);
  if (a.exterieur?.length) phrases.push(a.exterieur.includes('Extérieur') ? 'Il dispose d\'un extérieur.' : `Avec ${a.exterieur.join(', ').toLowerCase()}.`);
  return phrases.join(' ');
}

const sansAccent = (s: string) =>
  s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

/** Adresse stable de la fiche : elle garde le début de l'identifiant, même si le titre change. */
export const lien = (a: Annonce) => `/biens/${slug(a)}`;
export const slug = (a: Annonce) => sansAccent(`${a.type} ${a.commune ?? ''} ${a.id.slice(0, 8)}`);

export const communes = (liste: Annonce[]) =>
  [...new Set(liste.map((a) => a.commune).filter((c): c is string => !!c))].sort((x, y) => x.localeCompare(y, 'fr'));
