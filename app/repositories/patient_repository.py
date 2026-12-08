# ===== patients 테이블 쿼리 (DB 읽기·쓰기만, 판단은 service에서) =====
from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.patients import Patient
from app.schemas.patients import PatientListQuery


class PatientRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ===== [JJY] 기본 조회·저장 (완성) =====
    async def get_by_id(self, patient_id: int) -> Patient | None:
        return await self.db.get(Patient, patient_id)

    async def create(self, patient: Patient) -> Patient:
        self.db.add(patient)
        await self.db.commit()
        await self.db.refresh(patient)
        return patient

    async def save(self, patient: Patient) -> Patient:
        """이미 있는 patient 객체의 값을 바꾼 뒤 호출하면 DB에 반영 (updated_at 도 자동 갱신)"""
        await self.db.commit()
        await self.db.refresh(patient)
        return patient

    async def delete(self, patient: Patient) -> None:
        """DB의 ON DELETE CASCADE 로 진료기록·X-ray·AI 분석 결과까지 같이 지워진다"""
        await self.db.delete(patient)
        await self.db.commit()

    # ===== [JJY] 끝 =====

    # ===== [JYJ] 환자 목록: 이름 검색 + 성별·나이 필터 =====
    async def get_list(self, query: PatientListQuery) -> Sequence[Patient]:
        stmt = select(Patient).order_by(Patient.id.desc())  # 최근 등록 순
        if query.name:  # 이름 검색 (포함)
            stmt = stmt.where(Patient.name.contains(query.name))
        if query.gender:  # 성별 필터
            stmt = stmt.where(Patient.gender == query.gender)
        if query.min_age is not None:  # 나이 범위 (0살도 유효한 값이라 is not None 으로 확인)
            stmt = stmt.where(Patient.age >= query.min_age)
        if query.max_age is not None:
            stmt = stmt.where(Patient.age <= query.max_age)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    # ===== [JYJ] 끝 =====
