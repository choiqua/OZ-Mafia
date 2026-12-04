# ===== [JJY] 의존성(Depends) 모음 (완성) =====
# 라우터 함수 매개변수에 이렇게 쓰면 끝:
#   service: UserService = Depends(get_user_service)     → 서비스 객체
#   me: User = Depends(get_current_user)                  → 로그인한 나 (토큰 없거나 틀리면 자동 401)
#   admin: User = Depends(get_current_admin)              → 관리자인 나 (관리자 아니면 자동 403)
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db.databases import async_get_db
from app.core.enums import UserRole
from app.core.security import ACCESS, decode_token
from app.models.users import User
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService

# Swagger 오른쪽 위 Authorize 버튼에 access token을 붙여 넣는 방식
bearer_scheme = HTTPBearer(auto_error=False)


async def get_user_service(db: AsyncSession = Depends(async_get_db)) -> UserService:
    return UserService(UserRepository(db))


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    service: UserService = Depends(get_user_service),
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="로그인이 필요합니다.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized
    user_id = decode_token(credentials.credentials, expected_type=ACCESS)
    if user_id is None:
        raise unauthorized
    user = await service.repo.get_by_id(user_id)
    if user is None:  # 토큰은 멀쩡한데 그 사이 탈퇴한 경우
        raise unauthorized
    return user


async def get_current_admin(me: User = Depends(get_current_user)) -> User:
    if me.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="관리자 권한이 필요합니다.")
    return me
