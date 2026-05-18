from datetime import datetime
from decimal import Decimal

from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session

from app.models.comment import PhoneComment
from app.models.phone import PhoneDetail
from app.schemas.phone import (
    FilterOptionsResponse,
    PhoneCommentResponse,
    PhoneDetailResponse,
    PhoneListItem,
    PhoneListResponse,
)


class PhoneService:
    def __init__(self, db: Session):
        self.db = db

    def list_phones(
        self,
        page: int,
        page_size: int,
        brand: str | None = None,
        ram: str | None = None,
        keyword: str | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
    ) -> PhoneListResponse:
        query = select(PhoneDetail)
        query = self._apply_phone_filters(
            query=query,
            brand=brand,
            ram=ram,
            keyword=keyword,
            min_price=min_price,
            max_price=max_price,
        )

        total = self.db.scalar(select(func.count()).select_from(query.subquery())) or 0
        records = self.db.scalars(
            query.order_by(PhoneDetail.total_score.desc(), PhoneDetail.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()

        return PhoneListResponse(
            items=[self._build_phone_item(record) for record in records],
            total=total,
            page=page,
            page_size=page_size,
        )

    def get_filter_options(self) -> FilterOptionsResponse:
        brands = self.db.scalars(
            select(PhoneDetail.brand).distinct().order_by(PhoneDetail.brand.asc())
        ).all()
        rams = self.db.scalars(
            select(PhoneDetail.ram)
            .where(PhoneDetail.ram.is_not(None))
            .distinct()
            .order_by(PhoneDetail.ram.asc())
        ).all()
        return FilterOptionsResponse(
            brands=[brand for brand in brands if brand],
            rams=[ram for ram in rams if ram],
        )

    def get_phone_detail(self, phone_id: int) -> PhoneDetailResponse | None:
        phone = self.db.get(PhoneDetail, phone_id)
        if phone is None:
            return None
        payload = self._build_phone_item(phone).model_dump()
        payload.update(
            {
                "battery": phone.battery,
                "screen_size": phone.screen_size,
                "screen_resolution": phone.screen_resolution,
                "front_camera": phone.front_camera,
                "rear_camera": phone.rear_camera,
                "price_performance_score": self._decimal_to_float(phone.price_performance_score),
                "performance_score": self._decimal_to_float(phone.performance_score),
                "battery_score": self._decimal_to_float(phone.battery_score),
                "appearance_score": self._decimal_to_float(phone.appearance_score),
                "camera_score": self._decimal_to_float(phone.camera_score),
            }
        )
        return PhoneDetailResponse(**payload)

    def get_phone_comments(self, phone_id: int, limit: int = 50) -> list[PhoneCommentResponse]:
        comments = self.db.scalars(
            select(PhoneComment)
            .where(PhoneComment.phone_id == phone_id)
            .order_by(PhoneComment.comment_time.desc(), PhoneComment.id.desc())
            .limit(limit)
        ).all()
        return [self._build_comment_item(comment) for comment in comments]

    def _apply_phone_filters(
        self,
        query: Select[tuple[PhoneDetail]],
        brand: str | None,
        ram: str | None,
        keyword: str | None,
        min_price: float | None,
        max_price: float | None,
    ) -> Select[tuple[PhoneDetail]]:
        if brand:
            query = query.where(PhoneDetail.brand == brand)
        if ram:
            query = query.where(PhoneDetail.ram == ram)
        if keyword:
            like_keyword = f"%{keyword}%"
            query = query.where(
                or_(
                    PhoneDetail.model.ilike(like_keyword),
                    PhoneDetail.brand.ilike(like_keyword),
                    PhoneDetail.cpu.ilike(like_keyword),
                )
            )
        if min_price is not None:
            query = query.where(PhoneDetail.price >= min_price)
        if max_price is not None:
            query = query.where(PhoneDetail.price <= max_price)
        return query

    def _build_phone_item(self, record: PhoneDetail) -> PhoneListItem:
        return PhoneListItem(
            id=record.id,
            phone_id=record.phone_id,
            brand=record.brand,
            model=record.model,
            image_url=record.image_url,
            price=self._decimal_to_float(record.price),
            total_score=self._decimal_to_float(record.total_score),
            review_count=record.review_count,
            cpu=record.cpu,
            ram=record.ram,
        )

    def _build_comment_item(self, comment: PhoneComment) -> PhoneCommentResponse:
        return PhoneCommentResponse(
            id=comment.id,
            username=comment.username,
            score=self._decimal_to_float(comment.score),
            comment_time=self._format_datetime(comment.comment_time),
            purchase_time=self._format_datetime(comment.purchase_time),
            purchase_location=comment.purchase_location,
            purchase_price=self._decimal_to_float(comment.purchase_price),
            pros=comment.pros or "",
            cons=comment.cons or "",
            content=comment.content or "",
        )

    @staticmethod
    def _decimal_to_float(value: Decimal | None) -> float | None:
        if value is None:
            return None
        return float(value)

    @staticmethod
    def _format_datetime(value: datetime | None) -> str | None:
        if value is None:
            return None
        return value.strftime("%Y-%m-%d %H:%M:%S")
