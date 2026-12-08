# ===== [JJY] 테스트용 유저 만들기 + access token 출력 (개발 전용, 실제 서비스에서 쓰지 않음) =====
# 회원가입·로그인(BSH)이 아직 안 끝났어도 각자 자기 API를 Swagger에서 테스트할 수 있게 해 준다.
#
# 사용법 (레포 폴더에서, Docker MySQL 켜고 upgrade head 한 뒤):
#   uv run python -m app.dev.create_test_user                     → staff@test.com (staff, 개발팀)
#   uv run python -m app.dev.create_test_user admin@test.com admin → 관리자 계정
#   [day06] 세 번째 칸 = 부서 (medical / dev / research). 환자·진료기록 등록은 의료인만 가능
#   uv run python -m app.dev.create_test_user doctor@test.com staff medical → 의료인 계정
#
# 출력된 access token 을 Swagger 오른쪽 위 Authorize 에 붙여 넣으면 로그인 상태가 된다 (30분 유효).
# 같은 이메일로 다시 실행하면 새로 만들지 않고 권한만 맞춘 뒤 토큰을 다시 발급한다.
import asyncio
import random
import sys

from app.core.db.databases import AsyncSessionLocal
from app.core.enums import Department, Gender, UserRole
from app.core.security import create_access_token, hash_password
from app.models.users import User
from app.repositories.user_repository import UserRepository

TEST_PASSWORD = "Passw0rd!"


async def main(email: str, role: UserRole, department: Department) -> None:
    async with AsyncSessionLocal() as db:
        repo = UserRepository(db)
        user = await repo.get_by_email(email)
        if user is None:
            user = await repo.create(
                User(
                    email=email,
                    hashed_password=hash_password(TEST_PASSWORD),
                    name=email.split("@")[0],
                    department=department,
                    gender=Gender.M,
                    phone_number="010" + "".join(random.choices("0123456789", k=8)),
                    role=role,
                )
            )
            print(f"✅ 새 테스트 유저 생성: {email} / 비밀번호 {TEST_PASSWORD} / 권한 {role} / 부서 {department}")
        else:
            user.role = role
            user.department = department
            user = await repo.save(user)
            print(f"♻️  기존 유저 사용: {email} / 권한 {role} / 부서 {department}")
        print("\n👇 아래 토큰을 Swagger Authorize 에 붙여 넣기 (30분 유효)\n")
        print(create_access_token(user.id))


if __name__ == "__main__":
    email = sys.argv[1] if len(sys.argv) > 1 else "staff@test.com"
    role = UserRole[sys.argv[2].upper()] if len(sys.argv) > 2 else UserRole.STAFF
    department = Department[sys.argv[3].upper()] if len(sys.argv) > 3 else Department.DEV
    asyncio.run(main(email, role, department))
