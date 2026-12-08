-- ÖMER AI: hesap bazlı sohbet ve hafıza eşitlemesi
-- Supabase Dashboard > SQL Editor bölümünde bir kez çalıştır.

create table if not exists public.user_data (
  user_id uuid primary key references auth.users(id) on delete cascade,
  data jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);

alter table public.user_data enable row level security;

-- Tabloya istemci/anon erişimi açılmaz. ÖMER AI sunucusu,
-- Render'daki SUPABASE_SERVICE_ROLE_KEY ile erişir.
