from fastapi import APIRouter

router = APIRouter()


@router.get("/regions")
def get_regions():
    # Mock implementation.
    # In a future version, this should be populated from the EVE Online SDE
    # (Static Data Export) to provide a comprehensive list of regions.
    return {"regions": [{"name": "The Forge", "id": 10000002}, {"name": "Jita", "id": 60003760}]}