# ===== users 테이블 쿼리 (DB 읽기·쓰기만, 판단은 service에서) =====
from collections.abc import Sequence

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import Department
from app.models.users import User


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ===== [JJY] 기본 조회·저장 (완성) =====
    async def get_by_id(self, user_id: int) -> User | None:
        return await self.db.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def get_by_phone_number(self, phone_number: str) -> User | None:
        result = await self.db.execute(select(User).where(User.phone_number == phone_number))
        return result.scalar_one_or_none()

    async def create(self, user: User) -> User:
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)  # DB가 만든 id, role 기본값, created_at 을 다시 읽어 옴
        return user

    async def save(self, user: User) -> User:
        """이미 있는 user 객체의 값을 바꾼 뒤 호출하면 DB에 반영"""
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def delete(self, user: User) -> None:
        await self.db.delete(user)
        await self.db.commit()

    # ===== [JJY] 끝 =====

    # ===== [JYJ] 관리자 회원 목록: 검색 + 부서 필터 =====
    async def get_list(self, search: str | None, department: Department | None) -> Sequence[User]:
        stmt = select(User).order_by(User.id)  # 가입 순
        if search:  # 이메일 "또는" 이름에 검색어가 들어간 회원
            stmt = stmt.where(or_(User.email.contains(search), User.name.contains(search)))
        if department:  # 부서 필터 (검색어와 같이 오면 AND)
            stmt = stmt.where(User.department == department)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    # ===== [JYJ] 끝 =====
