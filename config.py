from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    github_token: str | None = None
    news_api_key: str | None = None
    serper_api_key: str | None = None
    whois_api_key: str | None = None

    ollama_base_url: str = "http://localhost:11434"
    app_port: int = 8000

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()