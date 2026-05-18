from fastapi import APIRouter

from app.core.config import settings

router = APIRouter()


@router.get("/info")
def get_system_info() -> dict[str, str]:
    return {
        "app_name": settings.app_name,
        "app_version": settings.app_version,
        "environment": "development" if settings.app_debug else "production",
    }
