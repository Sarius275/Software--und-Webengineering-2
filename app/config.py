from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Database configuration
    DB_ROOT_PASSWORD: str = ""
    DB_DATABASE: str = "moviematcher"
    DB_USER: str = ""
    DB_PASSWORD: str = ""
    DB_HOST: str = ""

    # TMDB configuration
    TMDB_API_KEY: str = ""
    TMDB_LANGUAGE: str = ""

    # Authentication configuration
    SECRET_KEY: str = "123"
    ALGORITHM: str = "HS512"
    TOKEN_EXPIRE_SECONDS: int = 3600  # 1h


settings = Settings()
