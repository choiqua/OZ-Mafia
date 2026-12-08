# ===== User API 요청·응답 모양 (Pydantic) =====
# 모양(필드)은 전부 완성. 검증 규칙 두 개만 [BSH] 담당이 채운다.
# 설계: docs/5일차_USER_API_설계.md
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.core.enums import Department, Gender, UserRole


# ---------- 응답 ----------
class UserResponse(BaseModel):
    """내 정보 조회·수정, 회원가입 응답. hashed_password는 절대 넣지 않는다"""

    model_config = ConfigDict(from_attributes=True)  # SQLAlchemy User 객체를 그대로 넘겨도 변환됨

    id: int
    email: EmailStr
    name: str | None
    department: Department
    gender: Gender
    phone_number: str | None
    role: UserRole


class AdminUserResponse(UserResponse):
    """관리자 회원 목록용: 활성화 여부 추가"""

    is_active: bool


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class MessageResponse(BaseModel):
    message: str


# ---------- 요청 ----------
class SignupRequest(BaseModel):
    email: EmailStr = Field(examples=["doctor@oz.com"])
    password: str = Field(examples=["Passw0rd!"])
    name: str = Field(min_length=1, max_length=20, examples=["홍길동"])
    department: Department = Field(examples=[Department.MEDICAL])
    gender: Gender = Field(examples=[Gender.M])
    phone_number: str = Field(examples=["01012345678"])

    # ===== [BSH] 검증 규칙 2개 =====
    # 규칙은 설계 문서 1.4 표 참고. 통과하면 값을 그대로 return, 실패하면 raise ValueError("이유")
    # 참고: https://docs.pydantic.dev/latest/concepts/validators/

    @field_validator("password")
    @classmethod
    def check_password(cls, v: str) -> str:
        # [BSH] 8자 이상 + 대문자·소문자·숫자·특수문자 각 1개 이상 
        if len(v) < 8:
            raise ValueError("비밀번호는 8자 이상이어야 합니다.")
        if not any(c.isupper() for c in v):
            raise ValueError("비밀번호에 대문자가 1개 이상 필요합니다.")
        if not any(c.islower() for c in v):
            raise ValueError("비밀번호에 소문자가 1개 이상 필요합니다.")
        if not any(c.isdigit() for c in v):
            raise ValueError("비밀번호에 숫자가 1개 이상 필요합니다.")
        if v.isalnum():
            raise ValueError("비밀번호에 특수문자가 1개 이상 필요합니다.") 
        return v

    @field_validator("phone_number")
    @classmethod
    def check_phone_number(cls, v: str) -> str:
        # [BSH] 숫자만 10~11자리, "01"로 시작
        if not v.isdigit():
            raise ValueError("휴대폰 번호는 숫자만 입력해야 합니다.")
        if not (10 <= len(v) <= 11):
            raise ValueError("휴대폰 번호는 10~11자리여야 합니다.")
        if not v.startswith("01"):
            raise ValueError("휴대폰 번호는 01로 시작해야 합니다.")
        return v

    # ===== [BSH] 끝 =====


class LoginRequest(BaseModel):
    email: EmailStr = Field(examples=["doctor@oz.com"])
    password: str = Field(examples=["Passw0rd!"])


class UserUpdateRequest(BaseModel):
    """[SJS] 내 정보 수정. 보낸 항목만 바꾼다(Partial) → 둘 다 선택"""

    department: Department | None = Field(default=None, examples=[Department.RESEARCH])
    phone_number: str | None = Field(default=None, examples=["01098765432"])

    @field_validator("phone_number")
    @classmethod
    def check_phone_number(cls, v: str | None) -> str | None:
        # 회원가입과 같은 규칙 재사용. 안 보낸 경우(None)는 검사하지 않음
        return v if v is None else SignupRequest.check_phone_number(v)


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(examples=["Passw0rd!"])
    new_password: str = Field(examples=["N3wPassw0rd!"])

    @field_validator("new_password")
    @classmethod
    def check_new_password(cls, v: str) -> str:
        # 회원가입과 같은 규칙. [BSH]가 check_password를 완성하면 그대로 재사용됨
        return SignupRequest.check_password(v)


class RoleUpdateRequest(BaseModel):
    """[JYJ] 관리자 권한 변경"""

    role: UserRole = Field(examples=[UserRole.STAFF])
