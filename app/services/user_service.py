# ===== 회원 규칙(비즈니스 로직) =====
# 규칙을 어기면 HTTPException을 raise 한다. DB 작업은 self.repo(UserRepository)에 맡긴다.
# 각자 자기 [이니셜] 블록 안에서만 작업! 다른 블록은 건드리지 않기 (충돌 방지)
from collections.abc import Sequence

from fastapi import HTTPException, status

from app.core.enums import Department, UserRole
from app.core.security import (
    REFRESH,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.users import User
from app.repositories.user_repository import UserRepository
from app.schemas.users import (
    LoginRequest,
    PasswordChangeRequest,
    SignupRequest,
    UserUpdateRequest,
)


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    # ===== [BSH] 회원가입 + 로그인 =====
    async def signup(self, data: SignupRequest) -> User:
        if await self.repo.get_by_email(data.email):
            raise HTTPException(status_code=409, detail="이미 가입된 이메일입니다.")

        if await self.repo.get_by_phone_number(data.phone_number):
            raise HTTPException(status_code=409, detail="이미 등록된 휴대폰 번호입니다.")

        user = User(
            email=data.email,
            hashed_password=hash_password(data.password),
            name=data.name,
            department=data.department,
            gender=data.gender,
            phone_number=data.phone_number,
        )
        return await self.repo.create(user)

    async def login(self, data: LoginRequest) -> tuple[str, str]:
        user = await self.repo.get_by_email(data.email)
        if user is None or not verify_password(data.password, user.hashed_password):
            raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")

        return create_access_token(user.id), create_refresh_token(user.id)

    # ===== [BSH] 끝 =====

    # ===== [JJY] 토큰 재발급 + 비밀번호 변경 (완성) =====
    async def refresh_access_token(self, refresh_token: str | None) -> str:
        invalid = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="다시 로그인해 주세요.",
        )
        if not refresh_token:
            raise invalid
        user_id = decode_token(refresh_token, expected_type=REFRESH)
        if user_id is None or await self.repo.get_by_id(user_id) is None:  # 만료·위조·탈퇴 회원
            raise invalid
        return create_access_token(user_id)

    async def change_password(self, user: User, data: PasswordChangeRequest) -> None:
        if not verify_password(data.current_password, user.hashed_password):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="기존 비밀번호가 일치하지 않습니다.")
        user.hashed_password = hash_password(data.new_password)
        await self.repo.save(user)

    # ===== [JJY] 끝 =====

    # ===== [SJS] 내 정보 수정 =====
    async def update_me(self, user: User, data: UserUpdateRequest) -> User:
        if data.department is not None:
            user.department = data.department

        if data.phone_number is not None and data.phone_number != user.phone_number:
            if await self.repo.get_by_phone_number(data.phone_number) is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="이미 등록된 휴대폰 번호입니다.",
                )
            user.phone_number = data.phone_number

        return await self.repo.save(user)

    # ===== [SJS] 끝 =====

    # ===== [LYJ] 회원 탈퇴 =====
    async def withdraw(self, user: User) -> None:
        # TODO [LYJ] 한 줄이면 끝! self.repo 에 있는 삭제 함수를 부르기
        raise NotImplementedError("[LYJ] 회원 탈퇴")

    # ===== [LYJ] 끝 =====

    # ===== [JYJ] 관리자: 회원 목록 + 권한 변경 =====
    async def get_users(self, search: str | None, department: Department | None) -> Sequence[User]:
        # TODO [JYJ] self.repo.get_list(...) 결과를 그대로 return
        raise NotImplementedError("[JYJ] 회원 목록")

    async def change_role(self, user_id: int, role: UserRole) -> User:
        # TODO [JYJ]
        # 1) self.repo.get_by_id(user_id) 로 회원 찾기 → 없으면 404 "회원을 찾을 수 없습니다."
        # 2) user.role = role
        # 3) return await self.repo.save(user)
        raise NotImplementedError("[JYJ] 권한 변경")

    # ===== [JYJ] 끝 =====
