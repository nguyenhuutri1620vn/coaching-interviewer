"""Băm mật khẩu và tạo/giải mã JWT.

Phần này đã làm sẵn để bạn đọc và học cách JWT hoạt động:
- Mật khẩu KHÔNG BAO GIỜ lưu dạng thô, chỉ lưu hash (Argon2).
- Token JWT chứa `sub` (id user) và `exp` (hết hạn), ký bằng JWT_SECRET.
"""

from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings

_password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return _password_hash.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return _password_hash.verify(password, hashed)


def create_access_token(user_id: int) -> str:
    settings = get_settings()
    expire = datetime.now(UTC) + timedelta(minutes=settings.jwt_expire_minutes)
    payload = {"sub": str(user_id), "exp": expire}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> int | None:
    """Trả về user_id nếu token hợp lệ, None nếu sai/hết hạn."""
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except jwt.PyJWTError:
        return None
    sub = payload.get("sub")
    return int(sub) if isinstance(sub, str) and sub.isdigit() else None
