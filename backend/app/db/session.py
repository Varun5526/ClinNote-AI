"""Database session factory for ClinNote Guardian."""

import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

# psycopg3 uses 'postgresql+psycopg://' for both sync and async
DATABASE_URL_SYNC = os.getenv("DATABASE_URL_SYNC", "postgresql+psycopg://clinnote:clinnote_secret@localhost:5432/clinnote_guardian")

# Sync engine for seeding and LangGraph agents
sync_engine = create_engine(DATABASE_URL_SYNC, echo=False)
SyncSessionLocal = sessionmaker(bind=sync_engine)


def get_sync_session():
    """Get a synchronous session for seed scripts and agents."""
    session = SyncSessionLocal()
    try:
        return session
    except Exception:
        session.close()
        raise
