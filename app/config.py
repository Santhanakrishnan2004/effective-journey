from pydantic_settings import BaseSettings , SettingsConfigDict

class Settings(BaseSettings):
    app_name:str = "ai-service-starter"
    app_ver:str = "0.1"
    api_key :str  = "" 
    model_config=SettingsConfigDict(env_file=".env")
settings = Settings()