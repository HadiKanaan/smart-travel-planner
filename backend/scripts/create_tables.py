import sys
from pathlib import Path

# Ensure the backend root is on sys.path so `app` can be imported when running
# this script directly from the `backend` folder or from the project root.
THIS_DIR = Path(__file__).resolve().parent
BACKEND_ROOT = THIS_DIR.parent
sys.path.insert(0, str(BACKEND_ROOT))

from app.models.db import init_engine, create_all_tables
import asyncio

DB_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/smart_travel"

init_engine(DB_URL)
asyncio.run(create_all_tables())
print("tables created")
