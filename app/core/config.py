import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    model_config = SettingsConfigDict(case_sensitive=True, env_file='.env')

    # EVE Online API Settings
    EVEREF_BASE_URL: str = "https://data.everef.net"
    REGION_ID: int = 10000002
    TAX_RATE: float = 0.08
    BROKER_FEE: float = 0.03

    # Google Cloud Settings
    VERTEX_PROJECT_ID: str
    VERTEX_ENDPOINT_ID: str
    DATABASE_URL: str

    # Application Settings
    APP_NAME: str = "EVE Profit Analyzer AI"
    API_V1_STR: str = "/api/v1"


settings = Settings()