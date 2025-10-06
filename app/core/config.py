from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "EVE Profit Analyzer AI"

    # Database
    DATABASE_URL: str = "sqlite:///./test.db"

    # EVE Online Settings
    DEFAULT_REGION: int = 10000002
    HORIZONS: List[int] = [1, 3, 7, 14]
    CAPITAL_ISK: float = 5_000_000_000.0
    SALES_TAX: float = 0.015
    BROKER_FEE_BUY: float = 0.02
    BROKER_FEE_SELL: float = 0.02
    MIN_VOLUME: int = 100
    MIN_CONFIDENCE: float = 0.35

    # Security
    ADMIN_TOKEN: str = "supersecretadmin"

    # Data Sources
    EVEREF_BASE_URL: str = "https://data.everef.net"
    ESI_BASE_URL: str = "https://esi.evetech.net/latest"

    class Config:
        case_sensitive = True
        env_file = ".env"
        env_file_encoding = 'utf-8'

settings = Settings()