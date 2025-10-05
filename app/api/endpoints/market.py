from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models.item import ItemProfit
from app.services import vertex_ai

router = APIRouter()


@router.get("/top-items")
def get_top_items(region: str = "theforge", limit: int = 100, db: Session = Depends(get_db)):
    # The 'region' parameter is noted, but the data is pre-filtered by region
    # during the /refresh job. A multi-region system would require a more
    # complex implementation.

    items = db.query(ItemProfit).order_by(ItemProfit.rank_score.desc()).limit(limit).all()

    # Convert to list of dicts
    top_items = [item.__dict__ for item in items]

    for item in top_items:
        # The database stores SQLAlchemy internal state, which we remove
        item.pop('_sa_instance_state', None)

        # Add mock prediction
        mock_features = {
            "avg_buy_price": item.get("p_buy"),
            "avg_sell_price": item.get("p_sell"),
            "volume_30d": item.get("avg_daily_volume"),
            "price_volatility": item.get("volatility"),
            "roi_30d": item.get("roi_percentage"),
            "item_category": "mock_category",
        }
        item["prediction"] = vertex_ai.vertex_predict(mock_features)

    return {"items": top_items}


@router.get("/item/{type_id}")
def get_item_details(type_id: int, db: Session = Depends(get_db)):
    item = db.query(ItemProfit).filter(ItemProfit.type_id == type_id).first()

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    item_data = item.__dict__
    item_data.pop('_sa_instance_state', None)

    mock_features = {
        "avg_buy_price": item_data.get("p_buy"),
        "avg_sell_price": item_data.get("p_sell"),
        "volume_30d": item_data.get("avg_daily_volume"),
        "price_volatility": item_data.get("volatility"),
        "roi_30d": item_data.get("roi_percentage"),
        "item_category": "mock_category",
    }
    item_data["prediction"] = vertex_ai.vertex_predict(mock_features)

    return item_data