import os
from datetime import datetime

from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models.item import ItemProfit
from app.services import market_analyzer

router = APIRouter()

REGION_ID = int(os.getenv("REGION_ID", "10000002"))


def update_database_task(db: Session):
    """
    The background task to update the database.
    """
    print("Starting data refresh...")
    metrics_df = market_analyzer.calculate_market_metrics(region_id=REGION_ID)

    if not metrics_df.empty:
        try:
            # Clear existing data
            db.query(ItemProfit).delete()

            # Insert new data
            for _, row in metrics_df.iterrows():
                item = ItemProfit(
                    type_id=row['type_id'],
                    p_buy=row['p_buy'],
                    p_sell=row['p_sell'],
                    avg_daily_volume=row['avg_daily_volume'],
                    volatility=row['volatility'],
                    profit_per_unit=row['profit_per_unit'],
                    roi_percentage=row['roi_percentage'],
                    rank_score=row['rank_score'],
                    last_updated=datetime.utcnow()
                )
                db.add(item)

            db.commit()
            print("Data refresh completed successfully.")
        except Exception as e:
            db.rollback()
            print(f"Error during database update: {e}")
        finally:
            db.close()


@router.post("/refresh")
def refresh_data(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Triggers a background task to refresh market data and update the database.
    """
    background_tasks.add_task(update_database_task, db)
    return {"message": "Data refresh triggered successfully. It will be processed in the background."}