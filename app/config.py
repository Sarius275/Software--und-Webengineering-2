from pydantic_settings import BaseSettings, SettingsConfigDict


class Config:
    SWAGGER = {
        "title": "Movie Matcher API",
        "uiversion": 3,
        "openapi": "3.0.3",
        "template_file": "app/routes/swagger_template.yaml",
        "specs": [
            {
                "endpoint": "swagger",
                "route": "/swagger.json",
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
        "specs_route": "/docs",
    }
    SWAGGER_UI_DISABLED = True


class DevelopmentConfig(Config):
    SWAGGER_UI_DISABLED = False


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DEV_MODE: bool = False

    # Database configuration
    DB_ROOT_PASSWORD: str = ""
    DB_DATABASE: str = "moviematcher"
    DB_USER: str = ""
    DB_PASSWORD: str = ""
    DB_HOST: str = ""

    # TMDB configuration
    TMDB_API_KEY: str = ""
    TMDB_LANGUAGE: str = "de-DE"
    TMDB_REGION: str = "DE"
    TMDB_URL: str = "https://api.themoviedb.org/3"

    # Authentication configuration
    SECRET_KEY: str = "123"
    ALGORITHM: str = "HS512"
    TOKEN_EXPIRE_SECONDS: int = 3600  # 1h

    # Swagger configuration
    FLASK_ENV: str = "development"
    FLASK_DEBUG: int = 1

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        if self.DEV_MODE:
            return "sqlite:///development.db"
        else:
            return (
                f"mariadb+mariadbconnector://{self.DB_USER}:{self.DB_PASSWORD}"
                f"@{self.DB_HOST}/{self.DB_DATABASE}"
            )


settings = Settings()
