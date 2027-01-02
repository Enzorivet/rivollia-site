/** Tout ce qui se change sans toucher au reste du site. */
export const site = {
  nom: 'Rivollia',
  url: 'https://rivollia.com',
  /** Preuve de propriété pour Google Search Console (public). Ne pas l'enlever, sinon Google retire l'accès. */
  google: 'Nb-zBdJhGKq9C6vTGDZ0ZS6k4n-IkKanOXJ7lqYSgIs',
  description:
    'Appartements et maisons à vendre et à louer à Aubenas, Vals-les-Bains et en Ardèche, en direct du propriétaire.',
  instagram: 'https://www.instagram.com/grouperivollia',
  /** Affiché sur la page Contact et en bas de toutes les pages. */
  email: 'commercial@rivollia.com',

  /** La Love Room n'est pas dans le CRM : ses liens et sa note se changent ici, son texte dans src/pages/love-room.astro. */
  loveRoom: {
    /** Page du logement chez Maison Blondin, la conciergerie (prestataire) : demande par formulaire, sans calendrier ni prix. Pas de lien vers Airbnb : choix du propriétaire. */
    reserver: 'https://maisonblondin.com/maisons/50-nuances-dardeche/',
    instagram: 'https://www.instagram.com/50nuances07',
    /** À recopier depuis l'annonce Airbnb. Laisser vide pour ne rien afficher. */
    note: '5,0 sur 5 sur Airbnb, 6 commentaires en décembre 2026',
  },

  /** Page Investir (prêter de l'argent à Rivollia), retirée à la demande du propriétaire. Voir avec lui avant de mettre true.
   *  À false, la porte et le bouton « Investir » mènent seulement à l'interphone. */
  afficherInvestir: false,

  /** Obligatoire avant la mise en ligne : `npm run build` refuse de construire le site si un champ est vide. */
  /** D'après l'extrait Kbis du 7 octobre 2026. */
  legal: {
    societe: 'SASU PRO IMMO',
    formeEtCapital: 'société par actions simplifiée à associé unique au capital de 1 000 €',
    siege: '540 Montée de la Castagnette, 07200 Saint-Privat',
    rcs: '951 295 690 R.C.S. Aubenas',
    tva: 'FR30 951295690',
    directeurPublication: 'Enzo Rivet, président',
    emailContact: 'commercial@rivollia.com',
    hebergeur: 'Hostinger International Ltd, 61 Lordou Vironos Street, 6023 Larnaca, Chypre, hostinger.fr/contact',
  },
};
