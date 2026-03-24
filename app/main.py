from fastapi import FastAPI
from loguru import logger
from app.api import transactions

def create_app() -> FastAPI:
    app = FastAPI(title="AuraGold Webhook Handler POC")
    app.include_router(transactions.router, prefix="/api")
    return app

app = create_app()


@app.on_event("startup")
async def startup_event():
    logger.info("Starting AuraGold webhook-handler app")
