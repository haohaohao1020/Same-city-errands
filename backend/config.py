import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./errands.db"
    )
    SECRET_KEY: str = os.getenv(
        "SECRET_KEY",
        "your-secret-key-here-2024-must-be-long-enough-for-jwt"
    )
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440")
    )
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    AMAP_KEY: str = os.getenv("AMAP_KEY", "your-amap-key-here")


settings = Settings()
