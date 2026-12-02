import re
from typing import Optional

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, field_validator

router = APIRouter(
    prefix="/practice_api",
    tags=["Practice API"],
)

# 임시 저장소 (DB 대신 파이썬 리스트에 저장)
user_list = [
    {
        "id": 1,
        "name": "홍길동",
        "age": 24,
        "email": "gildong24@example.com",
        "password": "Password1234!!",
    },
    {
        "id": 2,
        "name": "장문복",
        "age": 21,
        "email": "moonluck12@example.com",
        "password": "Check1321!",
    },
    {
        "id": 3,
        "name": "임우진",
        "age": 31,
        "email": "limousine33@example.com",
        "password": "lwsPAssword12@",
    },
]


# ===== [공통] 다 같이 쓰는 부품 (수정이 필요하면 조장에게 먼저 말하기) =====

# 이메일: 아이디@도메인.최상위도메인
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$")
EMAIL_MAX_LENGTH = 30

# 비밀번호: 소문자·대문자·특수문자 각 1개 이상, 8~20자
PASSWORD_PATTERN = re.compile(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*[^A-Za-z0-9]).{8,20}$")

MIN_AGE = 14


def validate_email(value: str) -> str:
    """이메일 형식과 길이(최대 30자)를 검사한다. 통과하면 값을 그대로 돌려준다."""
    if len(value) > EMAIL_MAX_LENGTH:
        raise ValueError(f"이메일은 최대 {EMAIL_MAX_LENGTH}자까지 입력할 수 있습니다.")
    if not EMAIL_PATTERN.match(value):
        raise ValueError("이메일 형식이 올바르지 않습니다.")
    return value


def validate_password(value: str) -> str:
    """비밀번호 규칙(대소문자·특수문자 각 1개 이상, 8~20자)을 검사한다."""
    if not PASSWORD_PATTERN.match(value):
        raise ValueError("비밀번호는 대문자, 소문자, 특수문자를 각 1개 이상 포함한 8~20자여야 합니다.")
    return value


def validate_age(value: int) -> int:
    """나이가 최소 14세 이상인지 검사한다."""
    if value < MIN_AGE:
        raise ValueError(f"나이는 {MIN_AGE}세 이상이어야 합니다.")
    return value


def find_user(user_id: int) -> dict:
    """id로 회원을 찾는다. 없으면 404를 응답한다. (상세 조회·수정·삭제에서 사용)"""
    for user in user_list:
        if user["id"] == user_id:
            return user
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="해당 id의 회원을 찾을 수 없습니다.",
    )


class UserResponse(BaseModel):
    """응답용 모델. password가 없어서 응답에서 비밀번호가 자동으로 빠진다."""

    id: int
    name: str
    age: int
    email: str


# 사용 예시 (각자 요청 모델에서 이렇게 가져다 쓰기)
#
# from pydantic import field_validator
#
# class UserCreateRequest(BaseModel):
#     email: str
#
#     @field_validator("email")
#     @classmethod
#     def check_email(cls, value: str) -> str:
#         return validate_email(value)


# ===== [JJY] 유저 목록 조회 =====

@router.get("/users", response_model=list[UserResponse])
async def get_user_list():
    """모든 회원의 id, name, age, email을 목록으로 돌려준다."""
    return user_list


# ===== [BSH] 유저 생성 =====
EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

# [통합 시 추가] 새 회원 id: 지금 있는 id 중 가장 큰 값 + 1 부터 시작
next_user_id = max(u["id"] for u in user_list) + 1


class UserCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=10)
    age: int = Field(..., ge=14)
    email: str = Field(..., max_length=30)
    password: str = Field(..., min_length=8, max_length=20)

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        if not EMAIL_REGEX.match(v):
            raise ValueError("올바르지 않은 이메일 형식입니다.")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not re.search(r"[a-z]", v):
            raise ValueError("비밀번호에 소문자가 1개 이상 포함되어야 합니다.")
        if not re.search(r"[A-Z]", v):
            raise ValueError("비밀번호에 대문자가 1개 이상 포함되어야 합니다.")
        if not re.search(r"[^A-Za-z0-9]", v):
            raise ValueError("비밀번호에 특수문자가 1개 이상 포함되어야 합니다.")
        return v


# [통합 시 수정] response_model=UserResponse 추가 → 응답에서 password 제외
@router.post("/users", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
async def create_user(user: UserCreateRequest):
    global next_user_id

    if any(u["email"] == user.email for u in user_list):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="이미 사용 중인 이메일입니다.",
        )

    new_user = {
        "id": next_user_id,
        "name": user.name,
        "age": user.age,
        "email": user.email,
        "password": user.password,
    }
    user_list.append(new_user)
    next_user_id += 1

    return new_user


# ===== [BSH] 유저 상세 조회 =====

# [통합 시 수정] response_model=UserResponse 추가 → 응답에서 password 제외 (명세: id, name, age, email)
@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    for user in user_list:
        if user["id"] == user_id:
            return user

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="해당 유저를 찾을 수 없습니다.",
    )


# ===== [SJS] 유저 부분 수정 =====

class UserUpdateRequest(BaseModel):
    age: Optional[int] = Field(default=None, ge=14)
    email: Optional[str] = Field(default=None, max_length=30)
    password: Optional[str] = Field(default=None, min_length=8, max_length=20)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        if not EMAIL_REGEX.match(value):
            raise ValueError("올바른 이메일 형식이 아닙니다.")
        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        if not re.search(r"[A-Z]", value):
            raise ValueError("비밀번호에 대문자를 최소 1자 이상 포함해야 합니다.")
        if not re.search(r"[a-z]", value):
            raise ValueError("비밀번호에 소문자를 최소 1자 이상 포함해야 합니다.")
        if not re.search(r"[^A-Za-z0-9]", value):
            raise ValueError("비밀번호에 특수문자를 최소 1자 이상 포함해야 합니다.")
        return value


@router.patch("/users/{user_id}")
def update_user(user_id: int, body: UserUpdateRequest):
    if body.age is None and body.email is None and body.password is None:
        raise HTTPException(
            status_code=400,
            detail="수정할 항목(age, email, password) 중 최소 하나를 입력해주세요.",
        )

    for user in user_list:
        if user["id"] == user_id:
            if body.age is not None:
                user["age"] = body.age
            if body.email is not None:
                user["email"] = body.email
            if body.password is not None:
                user["password"] = body.password
            # [통합 시 수정] UserResponse로 감싸서 응답에서 password 제외
            return {"message": "회원 정보가 수정되었습니다.", "user": UserResponse(**user)}

    raise HTTPException(status_code=404, detail="해당 회원을 찾을 수 없습니다.")


# ===== [SJS] 유저 삭제 =====

@router.delete("/users/{user_id}")
def delete_user(user_id: int):
    for index, user in enumerate(user_list):
        if user["id"] == user_id:
            deleted_user = user_list.pop(index)
            # [통합 시 수정] UserResponse로 감싸서 응답에서 password 제외
            return {"message": "회원 정보가 삭제되었습니다.", "deleted_user": UserResponse(**deleted_user)}

    raise HTTPException(status_code=404, detail="해당 회원을 찾을 수 없습니다.")
