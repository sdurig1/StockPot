from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Defaults to a local Postgres container URL if no env var is set
    database_url: str
    app_name: str = "Pantry & Shopping List API"

    # Reads from a local .env file during development
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
