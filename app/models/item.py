from sqlalchemy import Column, DateTime, Float, Integer, String
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class ItemProfit(Base):
    __tablename__ = "item_profits"

    id = Column(Integer, primary_key=True, index=True)
    type_id = Column(Integer, unique=True, index=True)
    p_buy = Column(Float)
    p_sell = Column(Float)
    avg_daily_volume = Column(Float)
    volatility = Column(Float)
    profit_per_unit = Column(Float)
    roi_percentage = Column(Float)
    rank_score = Column(Float)
    last_updated = Column(DateTime)