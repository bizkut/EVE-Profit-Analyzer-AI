from fastapi import FastAPI
from app.api.api_v1.api import api_router
from app.core.config import settings
from app.core.db import Base, engine

# Create the database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME)

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
def read_root():
    return {"message": f"Welcome to the {settings.APP_NAME} API"}