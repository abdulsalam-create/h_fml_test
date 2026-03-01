from fastapi import FastAPI
from app.api.endpoints import router as api_router
from app.core.config import settings
from app.core.db import engine, Base
import app.models.database # Ensure models are loaded before creating all

# Initialize database schema
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Modular AI-powered bug bounty assistant API.",
    version="1.0.0",
)

app.include_router(api_router, prefix="/api/v1")

@app.get("/api/v1/health")
def health_check():
    return {"status": "ok"}
