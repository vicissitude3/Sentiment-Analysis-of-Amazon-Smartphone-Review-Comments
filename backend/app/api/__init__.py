from fastapi import APIRouter

from app.api.routes import analytics, analyze, auth, phones
from app.api.routes import system

api_router = APIRouter()
api_router.include_router(system.router, tags=["system"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(phones.router, prefix="/phones", tags=["phones"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(analyze.router, prefix="/analyze", tags=["analyze"])
