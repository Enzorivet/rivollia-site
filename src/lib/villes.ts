/** Les pages par ville (/immobilier/…). `nom` doit s'écrire comme la commune dans le CRM : les biens viennent de là.
 *  Ne mettre ici que des faits vérifiés sur la ville, jamais de prix ni de chiffre du marché. */
export interface Ville { slug: string; nom: string; accroche: string; vivre: [string, string][]; rivollia: string; chantiers?: boolean }
export const villes: Ville[] = [
  {
    slug: 'vals-les-bains', nom: 'Vals-les-Bains',
    accroche: "Une ville d'eau au bord de la Volane, à cinq kilomètres d'Aubenas.",
    vivre: [
      ["La ville d'eau", "Vals-les-Bains est une station thermale, connue pour ses sources d'eau minérale. Dans le parc, la source intermittente jaillit d'elle-même plusieurs fois par jour."],
      ['Au bord de la rivière', "Le centre s'étire le long de la Volane, entre le parc, le casino et les commerces. Les collines commencent juste derrière les façades."],
      ['À côté d\'Aubenas', "Les deux villes ne sont séparées que de cinq kilomètres. On peut travailler dans l'une et habiter dans l'autre."],
    ],
    rivollia: "C'est ici que nous avons mené plusieurs de nos chantiers, rue Jean Jaurès, avenue Paul Ribeyre et montée des Taillades.",
    chantiers: true,
  },
  {
    slug: 'aubenas', nom: 'Aubenas',
    accroche: "Une vieille ville perchée au-dessus de la vallée de l'Ardèche, et la ville où Rivollia est née.",
    vivre: [
      ['La vieille ville', "Des rues étroites qui tournent autour d'un château classé monument historique. On y vit à pied, avec les commerces en bas de chez soi."],
      ['Le samedi matin', "Le marché du samedi anime le centre. C'est le rendez-vous de la ville et des villages alentour."],
      ['Au carrefour du sud Ardèche', "Aubenas est l'une des plus grandes villes du département. Vals-les-Bains n'est qu'à cinq kilomètres."],
    ],
    rivollia: "Rivollia est née à Aubenas en 2022. Nous y rénovons et y louons des logements, du studio à l'appartement.",
  },
];
export const pageVille = (commune: string | null) => { const v = villes.find((x) => x.nom === commune); return v && `/immobilier/${v.slug}`; };
