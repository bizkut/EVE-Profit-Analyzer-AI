from sqlalchemy import Column, Integer, String, Float, Date, BigInteger
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Region(Base):
    __tablename__ = "regions"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)

class Item(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    group = Column(String)

class MarketHistory(Base):
    __tablename__ = "market_history"
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, index=True)
    region_id = Column(Integer, index=True)
    type_id = Column(Integer, index=True)
    low = Column(Float)
    high = Column(Float)
    avg = Column(Float)
    volume = Column(BigInteger)
    order_count = Column(Integer)