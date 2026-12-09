from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings

settings.validate()

if settings.DATABASE_URL.startswith("sqlite"):
    # check_same_thread=False: FastAPI serves one SQLite connection across multiple threads in dev.
    engine = create_engine(settings.DATABASE_URL, connect_args={"check_same_thread": False})
else:
    # pool_pre_ping avoids "server closed the connection unexpectedly" errors from a managed
    # Postgres instance (like Supabase) that recycles idle connections; pool_recycle keeps
    # connections from going stale between requests on a free-tier/paused-when-idle project.
    engine = create_engine(
        settings.DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=300,
        pool_size=5,
        max_overflow=10,
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
