from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    DATABASE_URL: str = "mysql+pymysql://root:password@localhost:3306/errands_db"
    SECRET_KEY: str = "your-secret-key-here-2024-must-be-long-enough"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    REDIS_URL: str = "redis://localhost:6379/0"
    AMAP_KEY: str = "your-amap-key-here"
    
    class Config:
        env_file = ".env"


settings = Settings()
