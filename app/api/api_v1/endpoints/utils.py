from fastapi import APIRouter
from typing import List

router = APIRouter()

@router.get("/regions", response_model=List[dict])
def get_regions():
    """
    Returns a list of available regions.
    """
    # In a real app, this might come from a database or a config file.
    return [
        {"name": "The Forge", "id": 10000002},
        {"name": "Jita", "id": 10000002}, # Jita is in The Forge
        {"name": "Domain", "id": 10000043},
        {"name": "Heimatar", "id": 10000030},
        {"name": "Sinq Laison", "id": 10000032},
    ]

@router.get("/categories", response_model=List[dict])
def get_categories():
    """
    Returns a list of tradable item categories.
    """
    # This would also likely come from a database or the SDE.
    return [
        {"name": "Minerals", "id": 1},
        {"name": "Ship Equipment", "id": 2},
        {"name": "Ships", "id": 3},
        {"name": "Commodities", "id": 4},
        {"name": "Drones", "id": 5},
    ]

from fastapi import Depends
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.services import data_service, vertex_ai_service

@router.post("/refresh")
def refresh_data(db: Session = Depends(get_db)):
    """
    Triggers a data refresh and model retraining.
    This would be called by a scheduler.
    """
    # In a real implementation, this would trigger a background task.
    data_service.update_market_data(db)
    # The training part remains a simulation for now.
    vertex_ai_service.train_model(db)

    return {"message": "Data refresh and model training process initiated."}