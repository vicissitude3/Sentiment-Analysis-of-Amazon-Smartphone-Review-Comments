from app.core.db import Base
from app.models.comment import PhoneComment
from app.models.phone import PhoneDetail
from app.models.user import User

__all__ = ["Base", "PhoneComment", "PhoneDetail", "User"]
