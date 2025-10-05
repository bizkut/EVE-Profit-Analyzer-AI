from pydantic import BaseModel
from typing import Optional
from sqlalchemy import Column, Integer, String, Float
from app.core.db import Base

class Item(Base):
    __tablename__ = "items"

    type_id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String, nullable=True)
    category_id = Column(Integer)
    region_id = Column(Integer)
    avg_buy_price = Column(Float, nullable=True)
    avg_sell_price = Column(Float, nullable=True)
    volume_7d = Column(Integer, nullable=True)
    volume_30d = Column(Integer, nullable=True)
    price_volatility = Column(Float, nullable=True)
    roi_7d = Column(Float, nullable=True)
    roi_30d = Column(Float, nullable=True)
    predicted_buy_price = Column(Float, nullable=True)
    predicted_sell_price = Column(Float, nullable=True)
    predicted_change_percent = Column(Float, nullable=True)
    predicted_profit_per_unit = Column(Float, nullable=True)
    confidence_score = Column(Float, nullable=True)


class ItemBase(BaseModel):
    type_id: int
    name: str
    description: Optional[str] = None
    category_id: Optional[int] = None
    region_id: Optional[int] = None
    avg_buy_price: Optional[float] = None
    avg_sell_price: Optional[float] = None
    volume_7d: Optional[int] = None
    volume_30d: Optional[int] = None
    price_volatility: Optional[float] = None
    roi_7d: Optional[float] = None
    roi_30d: Optional[float] = None
    predicted_buy_price: Optional[float] = None
    predicted_sell_price: Optional[float] = None
    predicted_change_percent: Optional[float] = None
    predicted_profit_per_unit: Optional[float] = None
    confidence_score: Optional[float] = None

class ItemCreate(ItemBase):
    pass

class ItemUpdate(ItemBase):
    pass

from pydantic import ConfigDict

class ItemResponse(ItemBase):
    model_config = ConfigDict(from_attributes=True)