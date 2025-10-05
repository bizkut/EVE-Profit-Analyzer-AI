from fastapi import FastAPI

from app.api.main import api_router
from app.core.db import init_db

app = FastAPI(title="EVE Profit Analyzer AI")

app.include_router(api_router, prefix="/api")


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/")
def read_root():
    return {"message": "Welcome to the EVE Profit Analyzer AI API"}