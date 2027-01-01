# Règles du site Rivollia

- Parler français, simplement. Le propriétaire n'est pas développeur.
- Le CRM est la seule source des biens. Ne jamais écrire un prix ou un bien en dur dans une page. Seule exception : la Love Room, qui n'est pas dans le CRM (sans prix).
- Seule la clé publiable de Supabase est permise ici. Jamais de clé secrète, jamais de lecture directe des tables.
- Ne rien changer dans la base du CRM sans accord ; essayer d'abord sur `rivollia-crm-test`.
- Style : fond blanc sur toutes les pages, en-tête et pied compris (choix du propriétaire : ni bleu, ni blocs noirs), texte `#0c0d10`, or `#d9b768` en touches ; Montserrat comme le logo. Grandes photos, filets fins. Pas de cartes arrondies, d'ombres, de dégradés, d'icônes décoratives ni d'emoji.
- Accueil : immeuble futuriste avec deux portes (Acheter, Louer ; Investir a été retiré), en images calculées avec Blender, puis de vraies images de chantier. Jamais de 3D calculée en direct pour un bâtiment : le propriétaire l'a refusée, jugée pas réaliste. L'image de synthèse ne doit jamais passer pour un vrai bien.
- Écrire toujours « Rivollia », avec deux L.
- Ne jamais inventer d'avis client, de chiffre ou de rendement. La page Investir est retirée (`afficherInvestir: false`) ; ne la remettre qu'à la demande du propriétaire. Jamais de taux ni de promesse d'intérêts.
- Avant de livrer : `npm test`, `SITE_DEMO=1 npx astro check`, `npm run build:demo`, puis regarder en 390 px et 1440 px.
