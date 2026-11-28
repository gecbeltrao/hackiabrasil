"""Cliente do Supabase (sem autenticação na demo)."""

from functools import lru_cache

from supabase import Client, create_client

from app import config


@lru_cache
def get_db() -> Client:
    if not (config.SUPABASE_URL and config.SUPABASE_KEY):
        raise RuntimeError("Defina SUPABASE_URL e SUPABASE_KEY em backend/.env")
    return create_client(config.SUPABASE_URL, config.SUPABASE_KEY)
