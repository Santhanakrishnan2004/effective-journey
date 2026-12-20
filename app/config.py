from pydantic_settings import BaseSettings , SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    app_name:str = "ai-service-starter"
    app_ver:str = "0.1"
    api_key :str  = "" 
    model_config=SettingsConfigDict(env_file=".env")
    answer_timeout_seconds : float = 3
@lru_cache
def get_settings():
    return Settings()


