from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.schemas.phone import (
    FilterOptionsResponse,
    PhoneCommentResponse,
    PhoneDetailResponse,
    PhoneListResponse,
)
from app.services.phone_service import PhoneService

router = APIRouter()


@router.get("", response_model=PhoneListResponse)
def list_phones(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    brand: str | None = None,
    ram: str | None = None,
    keyword: str | None = None,
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> PhoneListResponse:
    phone_service = PhoneService(db)
    return phone_service.list_phones(
        page=page,
        page_size=page_size,
        brand=brand,
        ram=ram,
        keyword=keyword,
        min_price=min_price,
        max_price=max_price,
    )


@router.get("/filters", response_model=FilterOptionsResponse)
def get_filter_options(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> FilterOptionsResponse:
    phone_service = PhoneService(db)
    return phone_service.get_filter_options()


@router.get("/{phone_id}", response_model=PhoneDetailResponse)
def get_phone_detail(
    phone_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> PhoneDetailResponse:
    phone_service = PhoneService(db)
    phone = phone_service.get_phone_detail(phone_id)
    if phone is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Phone not found.")
    return phone


@router.get("/{phone_id}/comments", response_model=list[PhoneCommentResponse])
def get_phone_comments(
    phone_id: int,
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> list[PhoneCommentResponse]:
    phone_service = PhoneService(db)
    phone = phone_service.get_phone_detail(phone_id)
    if phone is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Phone not found.")
    return phone_service.get_phone_comments(phone_id=phone_id, limit=limit)
