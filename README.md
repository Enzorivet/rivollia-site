# Site Rivollia

Site public de vente, location et investissement, relié au CRM Rivollia (Supabase). Fait avec [Astro](https://docs.astro.build/fr/) : des pages simples, sans serveur à entretenir.

## Reprendre le projet

Il faut Node 22 ou plus récent.

```bash
npm install
npm run build:demo   # construit le site avec des biens d'exemple (src/data/demo.json)
npx astro preview    # l'ouvre sur http://localhost:4321
```

Pour travailler avec les vraies annonces : copier `.env.example` en `.env`, y mettre la clé **publiable** de Supabase, puis `npm run sync` et `npm run dev`.

Avec Claude Code : ouvrir ce dépôt et demander « lis le README et continue ». `CLAUDE.md` contient les règles du projet.

## Où changer quoi

| Pour changer | Fichier |
|---|---|
| Mentions légales, e-mail, Instagram, bloc « Financer » | `src/config.ts` |
| Textes d'une page | `src/pages/` |
| Couleurs, tailles, mise en page | `src/styles/site.css` |
| Description des biens | le champ « description » du CRM ; s'il est vide, `src/lib/textes.ts` (par référence), sinon une phrase automatique |
| Love Room : lien de réservation, Instagram et note | `src/config.ts` (texte dans `src/pages/love-room.astro`) |
| Photos fixes et logo | `src/images/` |
| Prix, titres et photos des biens | dans le CRM, jamais ici |

## Lien avec le CRM

- **Lecture** : `scripts/synchroniser.mjs` appelle `annonces_site()`. Un bien apparaît quand il est publié dans le CRM (n'importe quel canal), ou dès qu'il est à vendre, disponible et avec au moins une photo (règle de `supabase/tous_les_biens.sql`), et disparaît dès qu'il passe sous compromis, vendu, loué ou retiré.
- **Mise à jour** : `.github/workflows/actualiser.yml` reconstruit le site toutes les 2 heures en journée. Entre-temps, une fiche ouverte vérifie en direct que le bien est encore en ligne. Avec la clé « github_site » dans Supabase (Vault), le CRM relance aussi le site une à deux minutes après un changement (`supabase/actualiser_site.sql`, installé le 01/01/2027).
- **Demandes** : le formulaire appelle `demande_site()`, qui crée le contact dans le CRM (source « Site Rivollia ») et notifie l'équipe.

## Pages

- **Recherche** : `src/components/Recherche.astro` (la barre) et `src/lib/recherche.mjs` (les règles, testées)
- **Carte en relief** : `src/lib/carte3d.js` et `src/components/Carte.astro`. Altitudes dans `src/images/relief.png` (refaites par `scripts/relief.py`), position des communes dans `src/lib/communes.json` (GeoNames). Une commune absente de ce fichier reste dans la liste, sans repère sur la carte
- **Biens loués et bientôt disponibles** : `src/components/Suivis.astro`, lus par `biens_a_suivre()` dans le CRM (voir `supabase/tous_les_biens.sql`). « Me prévenir » passe par `demande_site`, comme le formulaire de contact
- **Immeuble de l'accueil** : `src/lib/portes.js`. Un film (`public/films/l.mp4`, `p.mp4` pour téléphone) avance jusqu'aux deux portes, puis un clic lance l'ouverture (`l0` et `l1`, `p0` et `p1`). Si le téléphone refuse la lecture automatique (économie d'énergie), le même zoom est fait avec les images `-debut` et `-fin`. Pour le refaire, dans un dossier de travail avec le module Python `bpy` et `opencv-python-headless` : copier `scripts/immeuble/`, lancer `cles.py` (images clés), puis `films.py la`, `ld`, `pa`, `pd`, puis `monter.py <dossier>` depuis la racine du site. Si la caméra change dans `film.py`, corriger la place des portes en haut de `portes.js`
- **Vidéo de chantier de l'accueil** : `public/films/chantier.mp4`, tirée de « avant_apres_1.mp4 » du Drive d'Enzo
- **Interphone** (accueil et Contact) : `src/components/Interphone.astro`. Le bouton choisi remplit le projet du formulaire `Demande.astro`. Images faites par `scripts/immeuble/interphone.py`
- **Passage d'une page à l'autre** : fait par le navigateur (`@view-transition` dans `site.css`), `src/lib/passage.js` indique seulement la photo à suivre
- **Love Room** : hors CRM. Textes et photos viennent de l'annonce Airbnb du propriétaire ; aucun prix n'est affiché, les boutons envoient vers la page du logement chez Maison Blondin, jamais vers Airbnb (choix du propriétaire). La conciergerie qui la gère est un prestataire : ne pas la présenter comme une marque Rivollia
- **Aperçu privé** : `npm run apercu` construit le dossier `apercu/` avec les biens publiés

## Reste à faire

- [x] `supabase/demandes_site.sql` appliqué sur le vrai CRM le 01/01/2027, essayé puis annulé sans laisser de trace
- [ ] Remplir les descriptions dans le CRM : elles sont toutes vides au 31/12/2026. En attendant, le site écrit un texte à partir de la fiche
- [x] `legal` rempli dans `src/config.ts` d'après le Kbis du 7 octobre 2026 (SASU PRO IMMO)
- [ ] Page Investir : retirée (`afficherInvestir: false` dans `src/config.ts`). Voir avec Enzo avant de la remettre. Le calcul de rentabilité est dans Acheter
- [x] Hébergeur : Hostinger, site rivollia.com. `.github/workflows/actualiser.yml` construit le site (toutes les 2 heures et à chaque modification de `main`) et l'envoie dans la branche `en-ligne`, celle que Hostinger affiche
- [x] GitHub prévient Hostinger à chaque envoi (GitHub : Settings, Webhooks). Essayé : une nouvelle version de `en-ligne` s'affiche toute seule en quelques secondes
- [x] rivollia.com est branché (ligne A chez Squarespace). Les lignes MX (e-mails Google) ne doivent pas être touchées
- [x] E-mail pour chaque demande : `supabase/demandes_email.sql` est installé et le service d'e-mails du CRM est activé. Essai réussi
- [ ] Essayer l'envoi réel d'une demande depuis le site en ligne.
- [ ] Remplacer les photos de location qui portent un filigrane

Déjà fait et vérifié le 31/12/2026 : `supabase/tous_les_biens.sql` est appliqué sur le vrai CRM (il remplace `annonces_publiees.sql`) ; la synchronisation lit 10 annonces et 38 biens loués ou à venir.

Derrière un proxy, ajouter `NODE_USE_ENV_PROXY=1` devant `npm run sync`.

## Pages par ville
`src/lib/villes.ts` : ajouter une ville (par exemple Les Vans) y suffit. Ses biens viennent du CRM par le nom de la commune ; la page, le pied de page et le plan du site se font tout seuls.
