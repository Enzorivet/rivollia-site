-- Mise à jour immédiate du site (Enzo, 01/01/2027).
-- Chaque minute, le CRM regarde si ce que le site affiche a changé (annonces, biens à suivre, numéro).
-- Si oui, et si plus rien ne bouge depuis une minute, il demande à GitHub de reconstruire le site.
-- Rien n'est posé sur les tables des biens : enregistrer une fiche ne peut donc jamais échouer à cause du site.
-- Le passage toutes les 2 heures (.github/workflows/actualiser.yml) reste en secours.
--
-- La clé GitHub n'est jamais écrite ici. Le propriétaire la colle lui-même dans Supabase, Vault, sous le nom « github_site »
-- (clé limitée au dépôt rivollia-site, droit « Actions : Read and write »). Sans clé, la fonction ne fait rien.
create function public.actualiser_site() returns text
language plpgsql security definer set search_path to ''
as $$
declare
  jeton text := (select nullif(trim(decrypted_secret), '') from vault.decrypted_secrets where name = 'github_site' limit 1);
  actuel text;
  vu text := (select valeur from public.reglages_prives where cle = 'site_vu');
  envoye text := (select valeur from public.reglages_prives where cle = 'site_envoye');
begin
  if jeton is null then return 'pas de clé'; end if;

  -- « mis_a_jour » est laissé de côté : une note interne modifiée ne doit pas relancer le site.
  select md5(concat_ws('|',
    (select jsonb_agg(to_jsonb(a) - 'mis_a_jour' order by a.id)::text from public.annonces_site() a),
    (select jsonb_agg(to_jsonb(s) order by s.id)::text from public.biens_a_suivre() s),
    public.numero_equipe())) into actuel;

  if actuel = envoye then return 'à jour'; end if;
  if actuel is distinct from vu then
    insert into public.reglages_prives (cle, valeur) values ('site_vu', actuel)
      on conflict (cle) do update set valeur = excluded.valeur;
    return 'changement vu';
  end if;

  perform net.http_post(
    url := 'https://api.github.com/repos/Enzorivet/rivollia-site/actions/workflows/actualiser.yml/dispatches',
    body := '{"ref":"main"}'::jsonb,
    headers := jsonb_build_object('content-type', 'application/json', 'accept', 'application/vnd.github+json',
      'user-agent', 'rivollia-crm', 'authorization', 'Bearer ' || jeton),
    timeout_milliseconds := 10000);
  insert into public.reglages_prives (cle, valeur) values ('site_envoye', actuel)
    on conflict (cle) do update set valeur = excluded.valeur;
  return 'site relancé';
end;
$$;
revoke all on function public.actualiser_site() from public, anon, authenticated;
select cron.schedule('rivollia-site', '* * * * *', 'select public.actualiser_site()');
