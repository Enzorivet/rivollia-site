-- E-mail à l'équipe pour chaque demande du site, par le service d'envoi du CRM (push_url).
-- Installé sur le CRM le 1er janvier 2027 (ne pas relancer).
-- L'adresse se change dans reglages_prives, clé « demandes_email ». Sans adresse, rien ne part.
insert into public.reglages_prives (cle, valeur) values ('demandes_email', 'commercial@rivollia.com') on conflict (cle) do nothing;

create function public.envoyer_demande_site() returns trigger
language plpgsql security definer set search_path to ''
as $$
declare
  adresse text := (select valeur from public.reglages_prives where cle = 'push_url');
  secret text := (select valeur from public.reglages_prives where cle = 'push_secret');
  pour text := (select nullif(trim(valeur), '') from public.reglages_prives where cle = 'demandes_email');
  c public.contacts;
  v_tel text;
  v_note text;
begin
  if adresse is null or secret is null or pour is null then return new; end if;
  select * into c from public.contacts where id = new.contact_id;
  select tel into v_tel from public.contacts_coordonnees where contact_id = new.contact_id and lower(trim(email)) = new.email order by created_at limit 1;
  -- La dernière demande est toujours à la fin des notes.
  v_note := regexp_replace(coalesce(c.notes, ''), '^.*\[Site [^]]*\] ', '');
  execute 'select net.http_post(url := $1, body := $2, headers := $3)' using adresse,
    jsonb_build_object('abonnements', '[]'::jsonb, 'email', pour, 'telephone', null, 'prenom', 'l''équipe', 'evenement', 'autre',
      'titre', 'Demande du site : ' || concat_ws(' ', c.prenom, c.nom),
      -- L'e-mail du CRM met tout sur une ligne : les informations sont séparées par des points.
      'texte', 'Nouvelle demande du site : ' || regexp_replace(concat_ws(' · ', concat_ws(' ', c.prenom, c.nom), new.email, v_tel, v_note), '\s*\n+\s*', ' · ', 'g'),
      'lien', '/prospects/' || new.contact_id::text),
    jsonb_build_object('content-type', 'application/json', 'x-push-secret', secret);
  return new;
exception when others then
  return new; -- un e-mail qui échoue ne doit jamais faire perdre la demande
end;
$$;
revoke all on function public.envoyer_demande_site() from public, anon, authenticated;
create trigger demandes_site_email after insert on public.demandes_site for each row execute function public.envoyer_demande_site();
