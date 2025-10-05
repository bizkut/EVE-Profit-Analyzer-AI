import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from app.services import everef_service
from app.models.item import Item
from app.core.config import settings
from datetime import date, timedelta

def calculate_features(history_df: pd.DataFrame, days: int) -> pd.DataFrame:
    """
    Calculates features for a given period of market history.
    """
    # P_buy = 7-day avg of lowest 10% sell orders
    p_buy_percentile = history_df['lowest'].quantile(0.1)
    p_buy = history_df[history_df['lowest'] <= p_buy_percentile]['lowest'].mean()
    if pd.isna(p_buy): p_buy = p_buy_percentile # Fallback

    # P_sell = 7-day avg of highest 10% buy orders
    p_sell_percentile = history_df['highest'].quantile(0.9)
    p_sell = history_df[history_df['highest'] >= p_sell_percentile]['highest'].mean()
    if pd.isna(p_sell): p_sell = p_sell_percentile # Fallback

    profit_per_unit = p_sell - p_buy - (settings.TAX_RATE + settings.BROKER_FEE)
    roi = (profit_per_unit / p_buy) * 100 if p_buy > 0 else 0

    avg_daily_volume = history_df['volume'].mean()
    price_volatility = history_df['average'].std()

    return pd.Series({
        f'avg_buy_price_{days}d': p_buy,
        f'avg_sell_price_{days}d': p_sell,
        f'volume_{days}d': avg_daily_volume,
        f'price_volatility_{days}d': price_volatility,
        f'roi_{days}d': roi
    })

from app.services import esi_service

def update_market_data(db: Session, n_days: int = 30):
    """
    Fetches market data for the last n_days, calculates features,
    and updates the database.
    """
    print("Fetching market history...")
    history_data = everef_service.get_market_history_for_last_n_days(n_days)
    if not history_data:
        print("No market history found.")
        return

    df = pd.DataFrame([h.model_dump() for h in history_data])
    df['date'] = pd.to_datetime(df['date'])

    today = pd.to_datetime(date.today())
    df_7d = df[df['date'] > (today - timedelta(days=7))]

    # Calculate features for all items
    features_30d = df.groupby('type_id').apply(lambda x: calculate_features(x, 30), include_groups=False)
    features_7d = df_7d.groupby('type_id').apply(lambda x: calculate_features(x, 7), include_groups=False)

    # Combine features
    all_features = features_30d.join(features_7d)

    print(f"Processing {len(all_features)} items...")
    for type_id, row in all_features.iterrows():
        item = db.query(Item).filter(Item.type_id == type_id).first()

        if not item:
            # If item doesn't exist, fetch its info from ESI and create it
            print(f"New item found (TypeID: {type_id}). Fetching info from ESI...")
            type_info = esi_service.get_type_info(type_id)
            if not type_info:
                continue # Skip if we can't get info

            item = Item(
                type_id=type_id,
                name=type_info.get('name'),
                description=type_info.get('description'),
                category_id=type_info.get('category_id'),
                region_id=settings.REGION_ID
            )
            db.add(item)

        # Update item with the new features
        item.avg_buy_price = row.get('avg_buy_price_7d')
        item.avg_sell_price = row.get('avg_sell_price_7d')
        item.volume_7d = row.get('volume_7d')
        item.volume_30d = row.get('volume_30d')
        item.price_volatility = row.get('price_volatility_7d')
        item.roi_7d = row.get('roi_7d')
        item.roi_30d = row.get('roi_30d')

    db.commit()
    print("Market data update process finished.")