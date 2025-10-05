import os

import numpy as np
import pandas as pd

from app.services.everef import get_latest_market_orders, get_market_history

TAX_RATE = float(os.getenv("TAX_RATE", "0.08"))
BROKER_FEE = float(os.getenv("BROKER_FEE", "0.03"))


def calculate_market_metrics(region_id: int) -> pd.DataFrame:
    """
    Fetches live and historical data to calculate profitability metrics.
    """
    # 1. Fetch live market orders
    orders_df = get_latest_market_orders()
    if orders_df is None or orders_df.empty:
        return pd.DataFrame()

    # Filter for the specific region
    orders_df = orders_df[orders_df['region_id'] == region_id]

    # Separate buy and sell orders
    buy_orders = orders_df[orders_df['is_buy_order'] == True]
    sell_orders = orders_df[orders_df['is_buy_order'] == False]

    # 2. Calculate P_buy and P_sell from live orders
    # P_buy: The price to buy at (lowest sell orders)
    p_buy_series = sell_orders.groupby('type_id')['price'].nsmallest(int(len(sell_orders) * 0.1) or 1).groupby('type_id').mean()

    # P_sell: The price to sell at (highest buy orders)
    p_sell_series = buy_orders.groupby('type_id')['price'].nlargest(int(len(buy_orders) * 0.1) or 1).groupby('type_id').mean()

    metrics_df = pd.DataFrame({'p_buy': p_buy_series, 'p_sell': p_sell_series})
    metrics_df.dropna(inplace=True)

    # 3. Fetch historical data for volume and volatility
    history_df = get_market_history(days=30)
    if history_df is None or history_df.empty:
        # If history is unavailable, we can't calculate volume/volatility
        return pd.DataFrame()

    history_df = history_df[history_df['region_id'] == region_id]

    # Avg_daily_volume: mean of 30 days volume
    avg_daily_volume = history_df.groupby('type_id')['volume'].mean()

    # Volatility: stddev of daily average price changes
    history_df['price_change'] = history_df.groupby('type_id')['average'].pct_change()
    volatility = history_df.groupby('type_id')['price_change'].std()

    # 4. Merge metrics
    metrics_df['avg_daily_volume'] = avg_daily_volume
    metrics_df['volatility'] = volatility
    metrics_df.dropna(inplace=True) # Drop items that don't have all metrics

    # 5. Calculate final metrics
    tax = metrics_df['p_sell'] * TAX_RATE
    broker_fee_total = (metrics_df['p_buy'] * BROKER_FEE) + (metrics_df['p_sell'] * BROKER_FEE)
    metrics_df['profit_per_unit'] = metrics_df['p_sell'] - metrics_df['p_buy'] - tax - broker_fee_total
    metrics_df['roi_percentage'] = (metrics_df['profit_per_unit'] / metrics_df['p_buy']) * 100

    # Calculate Rank Score
    metrics_df['rank_score'] = metrics_df['roi_percentage'] * np.log1p(metrics_df['avg_daily_volume'])

    # Reset index to make 'type_id' a column
    metrics_df.reset_index(inplace=True)

    return metrics_df.sort_values(by='rank_score', ascending=False)


def get_top_items(region_id: int, limit: int = 100):
    """
    Calculates metrics and returns the top N profitable items.
    """
    metrics_df = calculate_market_metrics(region_id=region_id)
    if metrics_df.empty:
        return []

    return metrics_df.head(limit).to_dict(orient='records')