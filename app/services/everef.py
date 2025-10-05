import bz2
import io
import os
from datetime import date, timedelta

import pandas as pd
import requests

EVEREF_BASE_URL = os.getenv("EVEREF_BASE_URL", "https://data.everef.net")


def get_latest_market_orders() -> pd.DataFrame | None:
    """
    Fetches the latest market orders from the Everef API.
    """
    url = f"{EVEREF_BASE_URL}/market-orders/market-orders-latest.v3.csv.bz2"
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()

        decompressed_data = bz2.decompress(response.content)
        df = pd.read_csv(io.BytesIO(decompressed_data))
        return df
    except requests.exceptions.RequestException as e:
        print(f"Error fetching latest market orders: {e}")
        return None


def get_market_history_for_day(day: date) -> pd.DataFrame | None:
    """
    Fetches market history for a specific day from the Everef API.
    """
    url = f"{EVEREF_BASE_URL}/market-history/{day.strftime('%Y')}/{day.strftime('%Y-%m-%d')}.csv.bz2"
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()

        decompressed_data = bz2.decompress(response.content)
        df = pd.read_csv(io.BytesIO(decompressed_data))
        return df
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data for {day}: {e}")
        return None


def get_market_history(days: int = 30) -> pd.DataFrame:
    """
    Fetches market history for the last N days.
    """
    today = date.today()
    all_data = []
    for i in range(days):
        day = today - timedelta(days=i)
        daily_data = get_market_history_for_day(day)
        if daily_data is not None:
            all_data.append(daily_data)

    if not all_data:
        return pd.DataFrame()

    return pd.concat(all_data, ignore_index=True)