from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.schemas.analytics import AnalyticsSummaryResponse, BrandOptionItem
from app.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get("/brands", response_model=list[BrandOptionItem])
def list_brands(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> list[BrandOptionItem]:
    return AnalyticsService(db).list_brands()


@router.get("/brands/{brand}/summary", response_model=AnalyticsSummaryResponse)
def get_brand_summary(
    brand: str,
    max_comments: int = Query(default=2000, ge=1, le=10000),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> AnalyticsSummaryResponse:
    summary = AnalyticsService(db).get_brand_summary(brand=brand, max_comments=max_comments)
    if summary.total_comments == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Brand comments not found.")
    return summary


@router.get("/phones/{phone_id}/summary", response_model=AnalyticsSummaryResponse)
def get_phone_summary(
    phone_id: int,
    max_comments: int = Query(default=2000, ge=1, le=10000),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> AnalyticsSummaryResponse:
    try:
        summary = AnalyticsService(db).get_phone_summary(phone_id=phone_id, max_comments=max_comments)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    if summary.total_comments == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Phone comments not found.")
    return summary
