from pydantic import BaseModel
from datetime import date

class MarketHistory(BaseModel):
    average: float
    date: date
    highest: float
    lowest: float
    order_count: int
    volume: int
    region_id: int
    type_id: int