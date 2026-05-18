from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import generate_access_token, hash_password, verify_password
from app.models.user import User
from app.schemas.auth import AuthTokenResponse, UserLoginRequest, UserRegisterRequest, UserResponse


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def register_user(self, payload: UserRegisterRequest) -> AuthTokenResponse:
        existing_user = self.db.scalar(
            select(User).where(User.username == payload.username)
        )
        if existing_user:
            raise ValueError("Username already exists.")

        if payload.password != payload.confirm_password:
            raise ValueError("Passwords do not match.")

        user = User(
            username=payload.username,
            email="",
            password_hash=hash_password(payload.password),
            is_admin=False,
            is_active=True,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return self._build_auth_response(user)

    def login_user(self, payload: UserLoginRequest) -> AuthTokenResponse:
        user = self.db.scalar(
            select(User).where(User.username == payload.username)
        )
        if user is None or not verify_password(payload.password, user.password_hash):
            raise ValueError("Invalid username or password.")
        if not user.is_active:
            raise ValueError("User account is inactive.")
        return self._build_auth_response(user)

    def get_user_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def _build_auth_response(self, user: User) -> AuthTokenResponse:
        user_data = UserResponse.model_validate(user)
        access_token = generate_access_token(user.id, user.username)
        return AuthTokenResponse(access_token=access_token, user=user_data)
