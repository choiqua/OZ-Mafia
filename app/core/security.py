# ===== [JJY] 보안 공통: 비밀번호 해시 + JWT =====
# 여기 함수는 다 완성돼 있다. 가져다 쓰기만 하면 된다.
#   hash_password / verify_password            → 회원가입, 로그인, 비밀번호 변경
#   create_access_token / create_refresh_token → 로그인, 토큰 재발급
#   decode_token                               → deps.get_current_user, 토큰 재발급
from datetime import UTC, datetime, timedelta

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.core.config import settings

_hasher = PasswordHasher()

ACCESS = "access"
REFRESH = "refresh"


# ---------- 비밀번호 ----------
def hash_password(plain_password: str) -> str:
    """평문 비밀번호 → argon2 해시 문자열 (DB의 hashed_password에 저장)"""
    return _hasher.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """입력한 비밀번호가 저장된 해시와 맞으면 True"""
    try:
        return _hasher.verify(hashed_password, plain_password)
    except (VerificationError, InvalidHashError):
        return False


# ---------- JWT ----------
def _create_token(user_id: int, token_type: str, expires_delta: timedelta) -> str:
    payload = {
        "user_id": user_id,  # 요구사항: 식별 정보는 user_id 하나만
        "type": token_type,  # access 자리에 refresh를 넣는 것을 막는 구분값
        "exp": datetime.now(UTC) + expires_delta,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_access_token(user_id: int) -> str:
    return _create_token(user_id, ACCESS, timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))


def create_refresh_token(user_id: int) -> str:
    return _create_token(user_id, REFRESH, timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS))


def decode_token(token: str, expected_type: str) -> int | None:
    """토큰이 유효하고 종류가 맞으면 user_id, 아니면 None (만료·위조·종류 불일치 전부 None)"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except jwt.PyJWTError:
        return None
    if payload.get("type") != expected_type:
        return None
    user_id = payload.get("user_id")
    return user_id if isinstance(user_id, int) else None
