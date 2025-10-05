import requests
import bz2
import csv
from io import StringIO
from datetime import date, timedelta
from typing import List
from app.core.config import settings
from app.models.market_history import MarketHistory

def get_market_history_for_date(day: date) -> List[MarketHistory]:
    """
    Fetches and parses market history for a specific date from EVEref.
    """
    url = f"{settings.EVEREF_BASE_URL}/market-history/{day.strftime('%Y')}/market-history-{day.strftime('%Y-%m-%d')}.csv.bz2"

    try:
        response = requests.get(url)
        response.raise_for_status()

        decompressed_data = bz2.decompress(response.content)
        csv_data = StringIO(decompressed_data.decode('utf-8'))

        reader = csv.DictReader(csv_data)
        history_list = []
        for row in reader:
            # Filter for the specific region we are interested in
            if int(row['region_id']) == settings.REGION_ID:
                history_list.append(MarketHistory(**row))
        return history_list

    except requests.exceptions.HTTPError as e:
        # It's common for there not to be a file for a given day, so we handle 404s gracefully
        if e.response.status_code == 404:
            return []
        raise e
    except Exception as e:
        # Log other exceptions
        print(f"An error occurred while fetching market history for {day}: {e}")
        return []

def get_market_history_for_last_n_days(n_days: int) -> List[MarketHistory]:
    """
    Fetches market history for the last N days.
    """
    all_history = []
    today = date.today()
    for i in range(n_days):
        day_to_fetch = today - timedelta(days=i)
        all_history.extend(get_market_history_for_date(day_to_fetch))
    return all_history