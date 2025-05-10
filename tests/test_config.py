import os
from unittest.mock import patch

from app.config import Settings, settings


class TestConfig:
    def test_default_values(self):
        """Test that default values are set correctly"""
        config = Settings()
        assert config.DB_DATABASE == "moviematcher"
        assert config.SECRET_KEY == "123"
        assert config.ALGORITHM == "HS512"
        assert config.TOKEN_EXPIRE_SECONDS == 3600

    @patch.dict(
        os.environ,
        {
            "DB_ROOT_PASSWORD": "root_password",
            "DB_DATABASE": "test_db",
            "DB_USER": "test_user",
            "DB_PASSWORD": "test_password",
            "DB_HOST": "test_host",
            "TMDB_API_KEY": "test_api_key",
            "TMDB_LANGUAGE": "en-US",
            "SECRET_KEY": "test_secret_key",
            "ALGORITHM": "HS256",
            "TOKEN_EXPIRE_SECONDS": "7200",
        },
    )
    def test_env_variable_loading(self):
        """Test that environment variables are loaded correctly"""
        config = Settings()
        assert config.DB_ROOT_PASSWORD == "root_password"
        assert config.DB_DATABASE == "test_db"
        assert config.DB_USER == "test_user"
        assert config.DB_PASSWORD == "test_password"
        assert config.DB_HOST == "test_host"
        assert config.TMDB_API_KEY == "test_api_key"
        assert config.TMDB_LANGUAGE == "en-US"
        assert config.SECRET_KEY == "test_secret_key"
        assert config.ALGORITHM == "HS256"
        assert config.TOKEN_EXPIRE_SECONDS == 7200

    def test_settings_instance(self):
        """Test that the settings instance is created correctly"""
        assert settings is not None
        assert isinstance(settings, Settings)

    def test_model_config(self):
        """Test that model_config is set up correctly"""
        assert Settings.model_config["env_file"] == ".env"
        assert Settings.model_config["extra"] == "ignore"

    def test_required_settings_keys(self):
        """Test that all required settings keys are present"""
        # Database settings
        assert hasattr(settings, "DB_ROOT_PASSWORD")
        assert hasattr(settings, "DB_DATABASE")
        assert hasattr(settings, "DB_USER")
        assert hasattr(settings, "DB_PASSWORD")
        assert hasattr(settings, "DB_HOST")

        # TMDB settings
        assert hasattr(settings, "TMDB_API_KEY")
        assert hasattr(settings, "TMDB_LANGUAGE")

        # Authentication settings
        assert hasattr(settings, "SECRET_KEY")
        assert hasattr(settings, "ALGORITHM")
        assert hasattr(settings, "TOKEN_EXPIRE_SECONDS")
