import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # "development" (default, SQLite allowed) or "production" (a real Postgres DATABASE_URL is required -
    # the app refuses to start on a missing/invalid one rather than silently falling back to SQLite).
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./homemandi.db")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-only-secret-change-me")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "10080"))

    # Comma-separated list of allowed frontend origins, e.g.
    # "https://homemandi.vercel.app,https://www.homemandi-demo.com"
    FRONTEND_ORIGIN: str = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.FRONTEND_ORIGIN.split(",") if o.strip()]

    @property
    def is_postgres(self) -> bool:
        return self.DATABASE_URL.startswith("postgresql://") or self.DATABASE_URL.startswith("postgres://")

    def validate(self) -> None:
        """Called once at startup. In production this fails fast instead of quietly running
        against SQLite or with a throwaway JWT secret - both would be silent, unrecoverable
        mistakes for a publicly reachable deployment."""
        if self.ENVIRONMENT == "production":
            if not self.is_postgres:
                raise RuntimeError(
                    "ENVIRONMENT=production but DATABASE_URL is not a PostgreSQL URL "
                    "(it must start with postgresql:// or postgres://). Refusing to start "
                    "against SQLite in production - set DATABASE_URL to your Supabase connection string."
                )
            placeholder_keys = {
                "dev-only-secret-change-me",
                "change-this-to-a-long-random-secret-in-production",
            }
            if self.SECRET_KEY in placeholder_keys or len(self.SECRET_KEY) < 32:
                raise RuntimeError(
                    "ENVIRONMENT=production but SECRET_KEY is still a development placeholder "
                    "or too short (must be at least 32 random characters). Set a long random "
                    "SECRET_KEY before deploying - e.g. generate one with: "
                    "python -c \"import secrets; print(secrets.token_urlsafe(48))\""
                )


settings = Settings()
