import os

from dotenv import dotenv_values
from sqlalchemy import create_engine, text

# Read DATABASE_URL straight from backend/.env (run this from backend/)
url = dotenv_values(".env")["DATABASE_URL"]

engine = create_engine(url)

with engine.connect() as conn:
    version = conn.execute(text("SELECT version()")).scalar()
    print("Server:", version)

    ext = conn.execute(
        text("SELECT extname, extversion FROM pg_extension WHERE extname = 'vector'")
    ).first()
    print("pgvector:", ext)

    dist = conn.execute(
        text("SELECT '[1,2,3]'::vector <=> '[1,2,4]'::vector")
    ).scalar()
    print("Cosine distance:", dist)