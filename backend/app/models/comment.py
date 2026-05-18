from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class PhoneComment(Base):
    __tablename__ = "phone_comment"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    phone_id: Mapped[int] = mapped_column(ForeignKey("phone_detail.id"), index=True)
    username: Mapped[str] = mapped_column(String(100))
    score: Mapped[Decimal | None] = mapped_column(Numeric(3, 1), nullable=True)
    comment_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, index=True)
    purchase_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    purchase_location: Mapped[str | None] = mapped_column(String(100), nullable=True)
    purchase_price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    pros: Mapped[str | None] = mapped_column(Text, nullable=True)
    cons: Mapped[str | None] = mapped_column(Text, nullable=True)
    content: Mapped[str | None] = mapped_column(Text, nullable=True)

    phone = relationship("PhoneDetail", back_populates="comments")
