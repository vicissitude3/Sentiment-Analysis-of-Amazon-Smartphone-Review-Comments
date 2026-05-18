from decimal import Decimal

from sqlalchemy import Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class PhoneDetail(Base):
    __tablename__ = "phone_detail"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    phone_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    brand: Mapped[str] = mapped_column(String(120), index=True)
    model: Mapped[str] = mapped_column(String(255), index=True)
    image_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    total_score: Mapped[Decimal | None] = mapped_column(Numeric(3, 1), nullable=True)
    review_count: Mapped[int] = mapped_column(Integer, default=0)
    cpu: Mapped[str | None] = mapped_column(String(100), nullable=True)
    front_camera: Mapped[str | None] = mapped_column(String(50), nullable=True)
    rear_camera: Mapped[str | None] = mapped_column(String(50), nullable=True)
    ram: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    battery: Mapped[str | None] = mapped_column(String(50), nullable=True)
    screen_size: Mapped[str | None] = mapped_column(String(50), nullable=True)
    screen_resolution: Mapped[str | None] = mapped_column(String(50), nullable=True)
    price_performance_score: Mapped[Decimal | None] = mapped_column(Numeric(3, 1), nullable=True)
    performance_score: Mapped[Decimal | None] = mapped_column(Numeric(3, 1), nullable=True)
    battery_score: Mapped[Decimal | None] = mapped_column(Numeric(3, 1), nullable=True)
    appearance_score: Mapped[Decimal | None] = mapped_column(Numeric(3, 1), nullable=True)
    camera_score: Mapped[Decimal | None] = mapped_column(Numeric(3, 1), nullable=True)

    comments = relationship("PhoneComment", back_populates="phone")
