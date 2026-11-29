alter table public.pitch_evaluations
  add column if not exists user_id uuid references auth.users(id) on delete cascade;

create index if not exists pitch_evaluations_user_id_created_at_idx
  on public.pitch_evaluations (user_id, created_at desc);

alter table public.pitch_evaluations enable row level security;

drop policy if exists "Users can manage their own pitch evaluations"
  on public.pitch_evaluations;
create policy "Users can manage their own pitch evaluations"
  on public.pitch_evaluations
  for all
  to authenticated
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);
