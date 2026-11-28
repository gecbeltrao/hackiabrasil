import { createClient } from '@supabase/supabase-js';

// Sem autenticação na demo. Use para Realtime (ex.: painel atualizando ao vivo no telão).
export const supabase = createClient(
  process.env.EXPO_PUBLIC_SUPABASE_URL ?? 'http://localhost:54321',
  process.env.EXPO_PUBLIC_SUPABASE_ANON_KEY ?? 'anon',
  { auth: { persistSession: false } },
);
