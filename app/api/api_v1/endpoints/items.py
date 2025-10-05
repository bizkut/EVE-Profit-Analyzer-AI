from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.db import get_db
from app.models.item import Item, ItemResponse
from app.services import vertex_ai_service
from sqlalchemy import desc

router = APIRouter()

@router.get("/top-items", response_model=List[ItemResponse])
def get_top_items(region: str = "theforge", limit: int = 100, db: Session = Depends(get_db)):
    """
    Returns a list of the top profitable items with AI-predicted prices.
    """
    items = db.query(Item).order_by(desc(Item.roi_7d)).limit(limit).all()
    if not items:
        return []

    item_features = [ItemResponse.model_validate(item).model_dump() for item in items]
    predictions = vertex_ai_service.vertex_predict(item_features)

    response_items = []
    for i, item in enumerate(items):
        item_data = ItemResponse.model_validate(item)
        item_data.predicted_buy_price = predictions[i].get('predicted_buy_price')
        item_data.predicted_sell_price = predictions[i].get('predicted_sell_price')
        item_data.confidence_score = predictions[i].get('confidence_score')
        response_items.append(item_data)

    return response_items

@router.get("/item/{type_id}", response_model=ItemResponse)
def get_item(type_id: int, db: Session = Depends(get_db)):
    """
    Returns historical data + Vertex AI prediction for a specific item.
    """
    item = db.query(Item).filter(Item.type_id == type_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    item_features = ItemResponse.model_validate(item).model_dump()
    prediction = vertex_ai_service.vertex_predict([item_features])[0]

    response_item = ItemResponse.model_validate(item)
    response_item.predicted_buy_price = prediction.get('predicted_buy_price')
    response_item.predicted_sell_price = prediction.get('predicted_sell_price')
    response_item.confidence_score = prediction.get('confidence_score')

    return response_item