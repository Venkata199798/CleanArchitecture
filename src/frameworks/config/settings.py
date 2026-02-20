from pydantic_settings import BaseSettings, SettingsConfigDict

#This is our centralized config loader. It will read from a .env file we create soon.
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,
        extra="ignore"
    )
    DATABASE_URL: str
    SECRET_KEY: str
    JWT_ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int

    
settings = Settings()