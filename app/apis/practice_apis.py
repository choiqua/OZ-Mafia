# app/apis/practice_apis.py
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

# ===== [JJY] 유저 목록 조회 =====


# ===== [BSH] 유저 생성 =====
EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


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


@router.post("/users", status_code=status.HTTP_201_CREATED)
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
@router.get("/users/{user_id}")
async def get_user(user_id: int):
    for user in user_list:
        if user["id"] == user_id:
            return user

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="해당 유저를 찾을 수 없습니다.",
    )

# ===== [SJS] 유저 부분 수정 =====


# ===== [SJS] 유저 삭제 =====