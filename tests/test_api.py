from datetime import datetime
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.core.db import get_db
from app.main import app
from app.models.item import ItemProfit

# Mock database session
mock_db = MagicMock()


def override_get_db():
    try:
        yield mock_db
    finally:
        mock_db.reset_mock()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

# Mock data
mock_item_1 = ItemProfit(
    type_id=34,
    p_buy=10.0,
    p_sell=15.0,
    avg_daily_volume=100000,
    volatility=0.1,
    profit_per_unit=4.0,
    roi_percentage=40.0,
    rank_score=500.0,
    last_updated=datetime.utcnow(),
)
mock_item_2 = ItemProfit(
    type_id=35,
    p_buy=20.0,
    p_sell=30.0,
    avg_daily_volume=50000,
    volatility=0.2,
    profit_per_unit=8.0,
    roi_percentage=40.0,
    rank_score=450.0,
    last_updated=datetime.utcnow(),
)


def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the EVE Profit Analyzer AI API"}


def test_get_top_items():
    mock_db.query.return_value.order_by.return_value.limit.return_value.all.return_value = [
        mock_item_1,
        mock_item_2,
    ]
    response = client.get("/api/top-items")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) == 2
    assert data["items"][0]["type_id"] == 34


def test_get_item_details():
    mock_db.query.return_value.filter.return_value.first.return_value = mock_item_1
    response = client.get("/api/item/34")
    assert response.status_code == 200
    data = response.json()
    assert data["type_id"] == 34
    assert "prediction" in data


def test_get_item_details_not_found():
    mock_db.query.return_value.filter.return_value.first.return_value = None
    response = client.get("/api/item/9999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Item not found"}


def test_get_regions():
    response = client.get("/api/regions")
    assert response.status_code == 200
    assert "regions" in response.json()


def test_get_categories():
    response = client.get("/api/categories")
    assert response.status_code == 200
    assert "categories" in response.json()


def test_refresh_data(mocker):
    # Mock the background task function
    mock_update_task = mocker.patch("app.api.endpoints.refresh.update_database_task")

    response = client.post("/api/refresh")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Data refresh triggered successfully. It will be processed in the background."
    }
    # We can't easily test if the background task itself was added,
    # but we can check that the endpoint returns the correct message.
    # A more complex setup would be needed to test the background task execution.