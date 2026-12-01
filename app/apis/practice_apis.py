# app/apis/practice_apis.py

import re
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

router = APIRouter(prefix="/practice_api", tags=["Practice API"])

user_list = [
	{
		"id": 1,
		"name": "홍길동",
		"age": 24,
		"email": "gildong24@example.com",
		"password": "Password1234!!"
	},
	{
		"id": 2,
		"name": "장문복",
		"age": 21,
		"email": "moonluck12@example.com",
		"password": "Check1321!"
	},
	{
		"id": 3,
		"name": "임우진",
		"age": 31,
		"email": "limousine33@example.com",
		"password": "lwsPAssword12@"
	}
]

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

# ===== [JJY] 유저 목록 조회 =====


# ===== [BSH] 유저 생성 =====


# ===== [BSH] 유저 상세 조회 =====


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
            return {"message": "회원 정보가 수정되었습니다.", "user": user}

    raise HTTPException(status_code=404, detail="해당 회원을 찾을 수 없습니다.")

# ===== [SJS] 유저 삭제 =====

@router.delete("/users/{user_id}")
def delete_user(user_id: int):
    for index, user in enumerate(user_list):
        if user["id"] == user_id:
            deleted_user = user_list.pop(index)
            return {"message": "회원 정보가 삭제되었습니다.", "deleted_user": deleted_user}

    raise HTTPException(status_code=404, detail="해당 회원을 찾을 수 없습니다.")