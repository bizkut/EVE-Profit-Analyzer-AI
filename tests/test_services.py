import pytest
from app.services import everef_service, data_service, esi_service
from app.models.market_history import MarketHistory
from app.models.item import Item
from datetime import date
import bz2
import pandas as pd
from freezegun import freeze_time

# Sample CSV data for mocking the EVEref API response
SAMPLE_CSV = """average,date,highest,lowest,order_count,volume,http_last_modified,region_id,type_id
100,2023-10-27,110,90,50,10000,2023-10-27T11:19:27Z,10000002,34
200,2023-10-27,220,180,60,20000,2023-10-27T11:19:27Z,10000002,35
"""
COMPRESSED_SAMPLE_CSV = bz2.compress(SAMPLE_CSV.encode('utf-8'))

def test_get_market_history_for_date_success(mocker):
    """
    Test fetching market history for a specific date successfully.
    """
    mock_response = mocker.Mock()
    mock_response.status_code = 200
    mock_response.content = COMPRESSED_SAMPLE_CSV
    mock_response.raise_for_status.return_value = None
    mocker.patch('requests.get', return_value=mock_response)

    day = date(2023, 10, 27)
    history = everef_service.get_market_history_for_date(day)

    assert len(history) == 2
    assert isinstance(history[0], MarketHistory)
    assert history[0].type_id == 34

def test_calculate_features():
    """
    Test the feature calculation logic in data_service.
    """
    data = {
        'lowest': [90, 95, 100, 105, 110],
        'highest': [100, 105, 110, 115, 120],
        'volume': [1000, 1500, 1200, 1800, 1300],
        'average': [95, 100, 105, 110, 115]
    }
    df = pd.DataFrame(data)

    features = data_service.calculate_features(df, 7)
    assert round(features['avg_buy_price_7d'], 2) == 90.0
    assert round(features['avg_sell_price_7d'], 2) == 120.0

@freeze_time("2023-10-28")
def test_update_market_data(db_session, mocker):
    """
    Test the full data pipeline service, ensuring it writes to the DB.
    """
    # Mock the external services
    mock_history = [
        MarketHistory(average=100, date='2023-10-27', highest=110, lowest=90, order_count=50, volume=10000, region_id=10000002, type_id=34),
        MarketHistory(average=200, date='2023-10-27', highest=220, lowest=180, order_count=60, volume=20000, region_id=10000002, type_id=35)
    ]
    mocker.patch('app.services.everef_service.get_market_history_for_last_n_days', return_value=mock_history)
    mocker.patch('app.services.esi_service.get_type_info', return_value={
        "name": "Tritanium", "description": "A mineral", "category_id": 1
    })

    # Run the service function
    data_service.update_market_data(db_session, n_days=1)

    # Verify the results in the database
    items = db_session.query(Item).all()
    assert len(items) == 2

    tritanium = db_session.query(Item).filter(Item.type_id == 34).first()
    assert tritanium is not None
    assert tritanium.name == "Tritanium"
    assert tritanium.roi_7d is not None

    pyerite = db_session.query(Item).filter(Item.type_id == 35).first()
    assert pyerite is not None