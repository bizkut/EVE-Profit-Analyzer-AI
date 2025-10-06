from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import datetime

class BuySell(BaseModel):
    aiRecommended: float
    currentBest: Optional[float] = None
    source: Optional[str] = None

class ItemProfit(BaseModel):
    typeId: int
    name: str
    group: str
    regionId: int
    buy: BuySell
    sell: BuySell
    spreadPct: float
    predictedVolumePerDay: int
    expectedProfitPerDay: float
    roiPct: float
    confidence: float
    volatility: float
    sources: Dict[str, str]

class TopProfitResponse(BaseModel):
    updatedAt: datetime.datetime
    regionId: int
    horizon: str
    items: List[ItemProfit]

class HistoryPoint(BaseModel):
    date: datetime.date
    low: float
    high: float
    avg: float
    volume: int

class ForecastPoint(BaseModel):
    date: datetime.date
    low: float
    high: float
    mid: float
    volume: int
    confidence: float

class ItemAnalysisMetrics(BaseModel):
    pu: float
    spreadPct: float
    roiPct: float
    expectedProfitPerDay: float
    volatility: float
    confidence: float

class ModelInfo(BaseModel):
    kind: str
    trainWindowDays: int
    cv: Dict[str, float]

class ItemAnalysisResponse(BaseModel):
    typeId: int
    name: str
    regionId: int
    history: List[HistoryPoint]
    forecast: List[ForecastPoint]
    prices: Dict[str, BuySell]
    metrics: ItemAnalysisMetrics
    model: ModelInfo
    updatedAt: datetime.datetime

class BestPriceDetail(BaseModel):
    buy: float
    sell: float
    asOf: datetime.datetime

class BestPricesResponse(BaseModel):
    typeId: int
    regionId: int
    currentBest: Optional[BestPriceDetail] = None
    aiRecommended: BestPriceDetail
    source: Dict[str, str]

class Region(BaseModel):
    regionId: int
    name: str

class ItemSearchInfo(BaseModel):
    typeId: int
    name: str
    group: str

class RefreshResponse(BaseModel):
    startedAt: datetime.datetime
    regions: List[int]

class HealthStatus(BaseModel):
    status: str
    lastIngestAt: Optional[datetime.datetime] = None
    lastPredictAt: Optional[datetime.datetime] = None
    itemsCovered: int
    models: int
    version: str