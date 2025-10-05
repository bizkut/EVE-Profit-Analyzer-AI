from fastapi import APIRouter

router = APIRouter()


@router.get("/categories")
def get_categories():
    # Mock implementation.
    # In a future version, this should be populated from the EVE Online SDE
    # to provide a comprehensive list of item categories.
    return {"categories": ["Minerals", "Planetary Materials", "Components"]}