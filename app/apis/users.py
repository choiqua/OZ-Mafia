# ===== /api/v1/users 라우터 =====
# 주소(@router...)와 응답 모양(response_model)은 설계 문서대로 이미 정해 뒀다.
# 각자 자기 [이니셜] 블록의 함수 안쪽만 채운다. 다른 블록은 건드리지 않기 (충돌 방지)
from fastapi import APIRouter, Cookie, Depends, Response, status

from app.apis.deps import get_current_user, get_user_service
from app.core.config import settings
from app.models.users import User
from app.schemas.users import (
    LoginRequest,
    MessageResponse,
    PasswordChangeRequest,
    SignupRequest,
    TokenResponse,
    UserResponse,
    UserUpdateRequest,
)
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])

# refresh token 쿠키 설정 (로그인에서 심고, 로그아웃·탈퇴에서 지움 → 같은 값을 써야 지워짐)
REFRESH_COOKIE = "refresh_token"
REFRESH_COOKIE_PATH = "/api/v1/users"


def set_refresh_cookie(response: Response, refresh_token: str) -> None:
    response.set_cookie(
        key=REFRESH_COOKIE,
        value=refresh_token,
        httponly=True,  # 자바스크립트로 못 읽게 (요구사항)
        samesite="strict",
        secure=False,  # 로컬은 http라 False. 배포(https)에서는 True
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        path=REFRESH_COOKIE_PATH,
    )


def delete_refresh_cookie(response: Response) -> None:
    response.delete_cookie(key=REFRESH_COOKIE, path=REFRESH_COOKIE_PATH, httponly=True, samesite="strict")


# ===== [BSH] 회원가입 + 로그인 =====
@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED, summary="회원가입")
async def signup(data: SignupRequest, service: UserService = Depends(get_user_service)):
    # TODO [BSH] service.signup(data) 결과를 return
    raise NotImplementedError("[BSH] 회원가입")


@router.post("/login", response_model=TokenResponse, summary="로그인")
async def login(data: LoginRequest, response: Response, service: UserService = Depends(get_user_service)):
    # TODO [BSH]
    # 1) access_token, refresh_token = await service.login(data)
    # 2) set_refresh_cookie(response, refresh_token)   ← refresh는 body가 아니라 쿠키로!
    # 3) return {"access_token": access_token, "token_type": "bearer"}
    raise NotImplementedError("[BSH] 로그인")


# ===== [BSH] 끝 =====


# ===== [JJY] 토큰 재발급 + 로그아웃 + 비밀번호 변경 (완성) =====
@router.post("/token/refresh", response_model=TokenResponse, summary="access token 재발급")
async def refresh_token(
    refresh_token: str | None = Cookie(default=None),
    service: UserService = Depends(get_user_service),
):
    access_token = await service.refresh_access_token(refresh_token)
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/logout", response_model=MessageResponse, summary="로그아웃")
async def logout(response: Response):
    delete_refresh_cookie(response)
    return {"message": "로그아웃되었습니다."}


@router.patch("/me/password", response_model=MessageResponse, summary="비밀번호 변경")
async def change_password(
    data: PasswordChangeRequest,
    me: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    await service.change_password(me, data)
    return {"message": "비밀번호가 변경되었습니다."}


# ===== [JJY] 끝 =====


# ===== [LYJ] 내 정보 조회 + 회원 탈퇴 =====
@router.get("/me", response_model=UserResponse, summary="내 정보 조회")
async def get_me(me: User = Depends(get_current_user)):
    # TODO [LYJ] 로그인한 나(me)를 그대로 return 하면 끝!
    #            response_model=UserResponse 가 비밀번호를 빼고 보여 준다
    raise NotImplementedError("[LYJ] 내 정보 조회")


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT, summary="회원 탈퇴")
async def withdraw(
    response: Response,
    me: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    # TODO [LYJ]
    # 1) await service.withdraw(me)
    # 2) delete_refresh_cookie(response)   ← 탈퇴했으니 로그인 쿠키도 지우기
    # 3) return None   (204는 body가 없다)
    raise NotImplementedError("[LYJ] 회원 탈퇴")


# ===== [LYJ] 끝 =====


# ===== [SJS] 내 정보 수정 =====
@router.patch("/me", response_model=UserResponse, summary="내 정보 수정 (Partial)")
async def update_me(
    data: UserUpdateRequest,
    me: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    # TODO [SJS] service.update_me(me, data) 결과를 return
    raise NotImplementedError("[SJS] 내 정보 수정")


# ===== [SJS] 끝 =====
