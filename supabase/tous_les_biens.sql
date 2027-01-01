-- Le site montre aussi : les biens à vendre disponibles qui ont au moins une photo, même sans publication ;
-- les logements loués et les biens bientôt à vendre ou à louer (sans adresse, sans prix, sans nom, sans référence).
-- Remplace les fonctions de annonces_publiees.sql. Pour revenir en arrière : rejouer annonces_publiees.sql
-- puis « drop function public.biens_a_suivre(); ».

create or replace function public.biens_a_suivre()
returns table(id uuid, suite text, usage text, type text, etat text, commune text, cp text, surface numeric, pieces integer, immeuble uuid, prevu_le date, photos text[], photo_immeuble text)
language sql stable security definer set search_path to ''
as $$
  select b.id, case when b.statut = 'Loué' then 'loue' else 'bientot' end, b.usage::text, b.type::text, b.etat::text,
    b.commune, b.cp, b.surface, b.pieces, b.operation_id,
    case when b.usage = 'Vente' then b.vente_prevue_le else b.disponible_le end,
    coalesce((select array_agg(ph.chemin_storage order by ph.est_couverture desc, ph.ordre, ph.created_at)
              from public.photos ph where ph.bien_id = b.id), '{}'),
    (select ph.chemin_storage from public.photos ph where ph.operation_id = b.operation_id and ph.bien_id is null
     order by ph.est_couverture desc, ph.ordre, ph.created_at limit 1)
  from public.biens b
  where b.type in ('Appartement', 'Maison', 'Terrain')
    and ((b.usage = 'Location' and b.statut in ('Loué', 'En travaux'))
      or (b.usage = 'Vente' and b.statut in ('À venir', 'En travaux', 'À préparer')))
    and not exists (select 1 from public.annonces_site() a where a.id = b.id)
  order by b.commune, b.operation_id, b.surface desc nulls last
$$;
revoke all on function public.biens_a_suivre() from public;
grant execute on function public.biens_a_suivre() to anon, authenticated;

create or replace function public.annonces_diffusables(seulement_site boolean)
returns table(id uuid, reference text, titre text, description text, usage text, type text, etat text, statut text, commune text, cp text, surface numeric, pieces integer, chambres integer, etage text, exterieur text[], equipements text[], dpe text, ges text, dep_min numeric, dep_max numeric, prix numeric, charges_copro_an numeric, loyer_hc numeric, charges_locatives numeric, depot_garantie numeric, photos text[], mis_a_jour timestamptz, contact_nom text, contact_tel text, emplacement text, comprend text, disponible_le date, syndic text, toiture text, facade text)
language sql stable security definer set search_path to ''
as $$
  select b.id, b.ref, b.ann_titre, b.description, b.usage::text, b.type::text, b.etat::text, b.statut::text,
    b.commune, b.cp, b.surface, b.pieces, b.chambres, b.etage, b.exterieur::text[], b.equipements::text[],
    b.dpe::text, b.ges::text, b.dep_min, b.dep_max,
    case when b.usage = 'Vente' then p.prix end,
    case when b.usage = 'Vente' then p.charges_copro_an end,
    case when b.usage = 'Location' then p.loyer_hc end,
    case when b.usage = 'Location' then p.charges_locatives end,
    case when b.usage = 'Location' then p.depot_garantie end,
    coalesce((select array_agg(ph.chemin_storage order by ph.est_couverture desc, ph.ordre, ph.created_at)
              from public.photos ph where ph.bien_id = b.id), '{}'),
    b.updated_at, b.contact_nom, b.contact_tel, b.emplacement, b.comprend, b.disponible_le,
    case when b.usage = 'Vente' then o.syndic end,
    case when b.usage = 'Vente' then case when b.operation_id is null or b.type = 'Maison' then b.toiture else o.toiture end end,
    case when b.usage = 'Vente' then case when b.operation_id is null or b.type = 'Maison' then b.facade else o.facade end end
  from public.biens b
  left join public.biens_prix p on p.bien_id = b.id
  left join public.operations o on o.id = b.operation_id
  where b.usage in ('Vente', 'Location')
    and b.statut not in ('Sous compromis', 'Vendu', 'Loué', 'Gardé / retiré')
    and ((seulement_site and (b.publie
           or (b.usage = 'Vente' and b.statut in ('Disponible', 'Sous offre') and exists (select 1 from public.photos ph where ph.bien_id = b.id))))
         or exists (
      select 1 from public.diffusions d where d.bien_id = b.id and d.publie_le is not null and d.retire_le is null))
  order by b.updated_at desc
$$;

create or replace function public.photo_publique(chemin text) returns boolean
language sql stable security definer set search_path to ''
as $$
  select exists (select 1 from public.annonces_diffusables(true) a where chemin = any (a.photos))
      or exists (select 1 from public.biens_a_suivre() s where chemin = any (s.photos) or chemin = s.photo_immeuble)
$$;

