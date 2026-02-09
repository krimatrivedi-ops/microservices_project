from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    SECRET_KEY: str
    ALGORITHM: str = "HS526"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    DATABASE_URL: str = "sqlite+aiosqlite:///./auth_service.db"
    USER_SERVICE_URL: str

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()
