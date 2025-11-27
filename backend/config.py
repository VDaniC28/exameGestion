# backend/config.py
import os
from dotenv import load_dotenv
from supabase import create_client, Client
from typing import Optional
import logging

load_dotenv()
logger = logging.getLogger(__name__)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# supabase: Client | None = None
supabase: Optional[Client] = None

if not SUPABASE_URL or not SUPABASE_KEY:
    logger.warning("SUPABASE_URL o SUPABASE_KEY no están configurados en .env")
else:
    try:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        logger.info("Supabase client created in config")
    except Exception as e:
        logger.error(f"Error creating Supabase client: {e}")
        supabase = None
