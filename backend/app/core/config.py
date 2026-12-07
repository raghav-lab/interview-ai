
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application
    app_name: str = "InterviewAI"
    environment: str = "development"

    # Security
    secret_key: str = "development-only-change-me"
    access_token_expire_minutes: int = 1440

    # Database
    database_url: str = "sqlite:///./interviewai.db"

    # AI Provider
    ai_provider: str = "gemini"

    # Gemini
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"

    # Groq
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"

    # Frontend / CORS
    frontend_origins: str = "http://localhost:5173"

    # File uploads
    upload_dir: str = "uploads"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False
    )

    @property
    def cors_origins(self):
        return [
            origin.strip()
            for origin in self.frontend_origins.split(",")
            if origin.strip()
        ]


settings = Settings()
