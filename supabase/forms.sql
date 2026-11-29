-- i-Trace website: store Quote requests and Job applications (with CVs).
-- Run once in Supabase: SQL Editor -> New query -> paste -> Run. Safe to re-run.

-- Who may open admin.html and read submissions (add rows in Table Editor -> admins)
create table if not exists public.admins (
  email text primary key check (email = lower(email))
);
alter table public.admins enable row level security;

create or replace function public.is_admin() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.admins where email = lower(coalesce(auth.jwt() ->> 'email', '')));
$$;

drop policy if exists "admins see admins" on public.admins;
create policy "admins see admins" on public.admins for select to authenticated using (public.is_admin());

-- Quote requests
create table if not exists public.quote_requests (
  id          uuid primary key default gen_random_uuid(),
  created_at  timestamptz not null default now(),
  study       text not null check (char_length(study) <= 100),
  name        text not null check (char_length(name) between 1 and 120),
  company     text not null check (char_length(company) between 1 and 160),
  email       text not null check (char_length(email) <= 200 and email ~* '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'),
  phone       text check (char_length(phone) <= 40),
  product     text check (char_length(product) <= 200),
  market      text check (char_length(market) <= 60),
  message     text not null check (char_length(message) between 1 and 5000),
  status      text not null default 'new' check (status in ('new', 'contacted', 'quoted', 'won', 'closed')),
  notes       text check (char_length(notes) <= 5000)
);

-- Job applications
create table if not exists public.job_applications (
  id            uuid primary key default gen_random_uuid(),
  created_at    timestamptz not null default now(),
  name          text not null check (char_length(name) between 1 and 120),
  email         text not null check (char_length(email) <= 200 and email ~* '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'),
  phone         text check (char_length(phone) <= 40),
  role          text not null check (char_length(role) <= 100),
  qualification text check (char_length(qualification) <= 200),
  experience    text check (char_length(experience) <= 20),
  message       text check (char_length(message) <= 5000),
  cv_path       text check (char_length(cv_path) <= 300),
  status        text not null default 'new' check (status in ('new', 'reviewing', 'shortlisted', 'interview', 'rejected', 'hired')),
  notes         text check (char_length(notes) <= 5000)
);

alter table public.quote_requests enable row level security;
alter table public.job_applications enable row level security;

-- Visitors can submit (as new, without notes) but can never read anything back.
drop policy if exists "anyone can submit" on public.quote_requests;
create policy "anyone can submit" on public.quote_requests for insert to anon, authenticated with check (status = 'new' and notes is null);
drop policy if exists "anyone can submit" on public.job_applications;
create policy "anyone can submit" on public.job_applications for insert to anon, authenticated with check (status = 'new' and notes is null);

-- Admins can read, update and delete.
drop policy if exists "admins read" on public.quote_requests;
drop policy if exists "admins update" on public.quote_requests;
drop policy if exists "admins delete" on public.quote_requests;
create policy "admins read" on public.quote_requests for select to authenticated using (public.is_admin());
create policy "admins update" on public.quote_requests for update to authenticated using (public.is_admin()) with check (public.is_admin());
create policy "admins delete" on public.quote_requests for delete to authenticated using (public.is_admin());
drop policy if exists "admins read" on public.job_applications;
drop policy if exists "admins update" on public.job_applications;
drop policy if exists "admins delete" on public.job_applications;
create policy "admins read" on public.job_applications for select to authenticated using (public.is_admin());
create policy "admins update" on public.job_applications for update to authenticated using (public.is_admin()) with check (public.is_admin());
create policy "admins delete" on public.job_applications for delete to authenticated using (public.is_admin());

revoke all on public.quote_requests, public.job_applications, public.admins from anon;
grant insert on public.quote_requests, public.job_applications to anon;
grant select, insert, update, delete on public.quote_requests, public.job_applications to authenticated;
grant select on public.admins to authenticated;

-- Spam guard: max 3 submissions per email per hour, and 200 per table per hour overall.
create or replace function public.throttle_submissions() returns trigger
language plpgsql security definer set search_path = public as $$
declare same_email int; total int;
begin
  execute format('select count(*) from %I where lower(email) = lower($1) and created_at > now() - interval ''1 hour''', tg_table_name) into same_email using new.email;
  execute format('select count(*) from %I where created_at > now() - interval ''1 hour''', tg_table_name) into total;
  if same_email >= 3 or total >= 200 then
    raise exception 'Too many submissions, please try again later' using errcode = 'P0001';
  end if;
  return new;
end;
$$;
drop trigger if exists throttle on public.quote_requests;
create trigger throttle before insert on public.quote_requests for each row execute function public.throttle_submissions();
drop trigger if exists throttle on public.job_applications;
create trigger throttle before insert on public.job_applications for each row execute function public.throttle_submissions();

-- Private bucket for CVs: PDF or Word, up to 5 MB. Visitors can upload; only admins can open.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('cvs', 'cvs', false, 5242880, array['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'])
on conflict (id) do update set public = false, file_size_limit = excluded.file_size_limit, allowed_mime_types = excluded.allowed_mime_types;

drop policy if exists "anyone can upload a CV" on storage.objects;
create policy "anyone can upload a CV" on storage.objects for insert to anon, authenticated with check (bucket_id = 'cvs');
drop policy if exists "admins read CVs" on storage.objects;
create policy "admins read CVs" on storage.objects for select to authenticated using (bucket_id = 'cvs' and public.is_admin());
drop policy if exists "admins delete CVs" on storage.objects;
create policy "admins delete CVs" on storage.objects for delete to authenticated using (bucket_id = 'cvs' and public.is_admin());

-- Finally, add yourself (lower-case email) so you can use admin.html:
-- insert into public.admins (email) values ('you@itracepharma.com');
