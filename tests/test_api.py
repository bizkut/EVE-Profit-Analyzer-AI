from app.models.item import Item

# The `client` and `db_session` fixtures are now auto-injected from conftest.py

def test_read_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_get_regions(client):
    response = client.get("/api/v1/utils/regions")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) > 0
    assert "name" in response.json()[0]
    assert "id" in response.json()[0]

def test_get_item_not_found(client):
    response = client.get("/api/v1/items/item/999999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Item not found"}

def test_get_item(client, db_session):
    # Add an item to the test database
    test_item = Item(
        type_id=34, name="Tritanium", region_id=10000002,
        avg_buy_price=5.0, avg_sell_price=5.5, volume_30d=1000000,
        roi_30d=10.0, price_volatility=0.1, roi_7d=12.0
    )
    db_session.add(test_item)
    db_session.commit()

    response = client.get(f"/api/v1/items/item/{test_item.type_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["type_id"] == test_item.type_id
    assert data["name"] == "Tritanium"
    # Check that the prediction simulation added its fields
    assert "predicted_sell_price" in data

def test_get_top_items(client, db_session):
    # Add a few items to the database with prices
    item1 = Item(type_id=34, name="Tritanium", roi_7d=15.5, avg_buy_price=5.0, avg_sell_price=6.0)
    item2 = Item(type_id=35, name="Pyerite", roi_7d=25.0, avg_buy_price=10.0, avg_sell_price=13.0)
    item3 = Item(type_id=36, name="Mexallon", roi_7d=10.0, avg_buy_price=20.0, avg_sell_price=22.0)
    db_session.add_all([item1, item2, item3])
    db_session.commit()

    response = client.get("/api/v1/items/top-items")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    # The response should be sorted by roi_7d descending
    assert data[0]["name"] == "Pyerite"
    assert data[1]["name"] == "Tritanium"
    assert data[2]["name"] == "Mexallon"
    assert "predicted_sell_price" in data[0]