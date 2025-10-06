from fastapi import FastAPI, Depends, HTTPException, Header
from typing import List, Optional
from app.core.config import settings
from app.schemas import (
    TopProfitResponse, ItemProfit, BuySell,
    ItemAnalysisResponse, HistoryPoint, ForecastPoint, ItemAnalysisMetrics, ModelInfo,
    BestPricesResponse, BestPriceDetail,
    Region, ItemSearchInfo,
    RefreshResponse, HealthStatus
)
import datetime

app = FastAPI(title=settings.PROJECT_NAME)

# Mock Data
mock_buy_sell = BuySell(aiRecommended=100.0, currentBest=99.0, source="esi")
mock_item = ItemProfit(
    typeId=34,
    name="Tritanium",
    group="Minerals",
    regionId=10000002,
    buy=mock_buy_sell,
    sell=BuySell(aiRecommended=110.0, currentBest=111.0, source="esi"),
    spreadPct=0.1,
    predictedVolumePerDay=1000000,
    expectedProfitPerDay=10000000.0,
    roiPct=0.1,
    confidence=0.85,
    volatility=0.05,
    sources={"history": "everef", "orders": "esi"}
)

@app.get("/api/top-profit", response_model=TopProfitResponse)
def get_top_profit(region: int = 10000002, horizon: str = "7d", limit: int = 100):
    return TopProfitResponse(
        updatedAt=datetime.datetime.now(),
        regionId=region,
        horizon=horizon,
        items=[mock_item] * min(limit, 5)
    )

@app.get("/api/items/{type_id}/analysis", response_model=ItemAnalysisResponse)
def get_item_analysis(type_id: int, region: int = 10000002):
    return ItemAnalysisResponse(
        typeId=type_id,
        name="Tritanium",
        regionId=region,
        history=[HistoryPoint(date=datetime.date(2023, 1, 1), low=90.0, high=110.0, avg=100.0, volume=1000000)],
        forecast=[ForecastPoint(date=datetime.date(2023, 1, 2), low=95.0, high=115.0, mid=105.0, volume=1200000, confidence=0.8)],
        prices={"buy": mock_buy_sell, "sell": BuySell(aiRecommended=110.0)},
        metrics=ItemAnalysisMetrics(pu=8.0, spreadPct=0.1, roiPct=0.08, expectedProfitPerDay=9600000, volatility=0.05, confidence=0.8),
        model=ModelInfo(kind="LightGBM", trainWindowDays=180, cv={"mae": 5.0, "mape": 0.05}),
        updatedAt=datetime.datetime.now()
    )

@app.get("/api/prices/best", response_model=BestPricesResponse)
def get_best_prices(typeId: int, region: int = 10000002):
    return BestPricesResponse(
        typeId=typeId,
        regionId=region,
        currentBest=BestPriceDetail(buy=99.0, sell=111.0, asOf=datetime.datetime.now()),
        aiRecommended=BestPriceDetail(buy=100.0, sell=110.0, asOf=datetime.datetime.now()),
        source={"orders": "esi"}
    )

@app.get("/api/meta/regions", response_model=List[Region])
def get_regions():
    return [Region(regionId=10000002, name="The Forge")]

@app.get("/api/meta/items/search", response_model=List[ItemSearchInfo])
def search_items(q: str):
    return [ItemSearchInfo(typeId=34, name="Tritanium", group="Minerals")]

@app.post("/api/admin/refresh", response_model=RefreshResponse, status_code=202)
def refresh_data(authorization: Optional[str] = Header(None)):
    if authorization != f"Bearer {settings.ADMIN_TOKEN}":
        raise HTTPException(status_code=403, detail="Forbidden")
    return RefreshResponse(startedAt=datetime.datetime.now(), regions=[10000002])

@app.get("/api/status/health", response_model=HealthStatus)
def get_health():
    return HealthStatus(
        status="ok",
        lastIngestAt=datetime.datetime.now(),
        lastPredictAt=datetime.datetime.now(),
        itemsCovered=1,
        models=1,
        version="0.1.0"
    )