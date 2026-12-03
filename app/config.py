import os


class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./mediscribe.db")
    secret_key: str = os.getenv("SECRET_KEY", "dev-secret-change-me")
    token_expire_minutes: int = int(os.getenv("TOKEN_EXPIRE_MINUTES", "480"))
    seed_demo: bool = os.getenv("SEED_DEMO", "1") == "1"
    cors_origins: list[str] = [
        o.strip()
        for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")
        if o.strip()
    ]


settings = Settings()
