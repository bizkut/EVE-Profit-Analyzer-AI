from fastapi import APIRouter

from app.api.endpoints import categories, market, regions, refresh

api_router = APIRouter()

api_router.include_router(market.router, tags=["Market"])
api_router.include_router(regions.router, tags=["Regions"])
api_router.include_router(categories.router, tags=["Categories"])
api_router.include_router(refresh.router, tags=["System"])