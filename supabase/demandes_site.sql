-- Demandes envoyées depuis rivollia.com : crée (ou complète) le contact dans le CRM et prévient l'équipe.
-- Installé sur le CRM le 1er janvier 2027 (ne pas relancer). Essayer toute modification sur « rivollia-crm-test » d'abord.

create table public.demandes_site (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz not null default now(),
  contact_id uuid references public.contacts (id) on delete cascade,
  bien_id uuid references public.biens (id) on delete set null,
  projet text not null,
  email text not null
);
alter table public.demandes_site enable row level security; -- aucune règle : personne ne la lit depuis l'extérieur
revoke all on public.demandes_site from anon, authenticated;
create index on public.demandes_site (created_at);
create index on public.demandes_site (contact_id);
create index on public.demandes_site (bien_id);

create function public.demande_site(
  p_projet text, p_prenom text, p_nom text, p_email text, p_tel text, p_message text, p_bien uuid, p_accord boolean
) returns void
language plpgsql security definer set search_path to ''
as $$
declare
  v_email text := lower(trim(coalesce(p_email, '')));
  v_nom text := trim(coalesce(p_nom, ''));
  v_bien public.biens;
  v_contact uuid;
  v_note text;
begin
  if p_projet is null or p_projet not in ('Acheter', 'Louer', 'Investir', 'Financer', 'Vendre') then
    raise exception 'Projet inconnu.' using errcode = '22023';
  end if;
  if v_nom = '' or length(v_nom) > 80 or length(coalesce(p_prenom, '')) > 80
     or v_email !~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$' or length(v_email) > 160
     or length(coalesce(p_tel, '')) > 25 or length(coalesce(p_message, '')) > 2000 then
    raise exception 'Coordonnées incomplètes.' using errcode = '22023';
  end if;
  if p_accord is not true then
    raise exception 'Accord nécessaire pour être recontacté.' using errcode = '22023';
  end if;

  -- Freins contre les robots : une demande à la fois, 20 par quart d'heure, 5 par jour et par adresse.
  perform pg_advisory_xact_lock(hashtext('demande_site'));
  if (select count(*) from public.demandes_site where created_at > now() - interval '15 minutes') >= 20
     or (select count(*) from public.demandes_site where email = v_email and created_at > now() - interval '1 day') >= 5 then
    raise exception 'Trop de demandes, réessayez plus tard.' using errcode = '53400';
  end if;

  -- Seul un bien visible sur le site peut être cité.
  select b.* into v_bien from public.biens b
  where b.id = p_bien and (exists (select 1 from public.annonces_site() a where a.id = b.id) or exists (select 1 from public.biens_a_suivre() s where s.id = b.id));

  v_note := format('[Site %s] %s%s%s', to_char(now() at time zone 'Europe/Paris', 'DD/MM/YYYY HH24:MI'), p_projet,
    case when v_bien.id is not null then ' – ' || v_bien.titre else '' end,
    case when trim(coalesce(p_message, '')) <> '' then E'\n' || trim(p_message) else '' end);

  select c.contact_id into v_contact from public.contacts_coordonnees c
  where lower(trim(c.email)) = v_email order by c.created_at limit 1;

  if v_contact is null then
    insert into public.contacts (prenom, nom, role, source, recherche, consentement_rgpd, consentement_le, notes)
    values (nullif(trim(coalesce(p_prenom, '')), ''), v_nom,
      (case p_projet when 'Louer' then 'Locataire' when 'Financer' then 'Banque / financeur' when 'Vendre' then 'Vendeur' else 'Acheteur' end)::public.contact_role,
      'Site Rivollia',
      (case p_projet when 'Louer' then 'Location' when 'Financer' then '—' when 'Vendre' then '—' else 'Achat' end)::public.contact_recherche,
      true, now(), v_note)
    returning id into v_contact;
    insert into public.contacts_coordonnees (contact_id, tel, email)
    values (v_contact, nullif(trim(coalesce(p_tel, '')), ''), v_email);
  else
    -- Déjà connu : on ajoute la demande à ses notes, sans toucher au reste de sa fiche.
    update public.contacts set notes = concat_ws(E'\n\n', nullif(notes, ''), v_note) where id = v_contact;
  end if;

  insert into public.demandes_site (contact_id, bien_id, projet, email) values (v_contact, v_bien.id, p_projet, v_email);
  insert into public.notifications (pour_id, texte, ref_kind, ref_id, par)
  select p, format('Nouvelle demande du site : %s (%s)%s.', concat_ws(' ', nullif(trim(coalesce(p_prenom, '')), ''), v_nom), lower(p_projet),
    case when v_bien.id is not null then ' pour « ' || v_bien.titre || ' »' else '' end), 'contact', v_contact, 'Site Rivollia'
  from public.personne_ou_direction(v_bien.responsable_id) p where p is not null;
end;
$$;
revoke all on function public.demande_site(text, text, text, text, text, text, uuid, boolean) from public, authenticated;
grant execute on function public.demande_site(text, text, text, text, text, text, uuid, boolean) to anon;
