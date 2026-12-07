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
        # TODO [JYJ]
        # 1) stmt = select(Patient).order_by(Patient.id.desc())        ← 최근 등록 순
        # 2) query.name 이 있으면     → Patient.name.contains(query.name) 인 환자만
        # 3) query.gender 가 있으면   → Patient.gender == query.gender
        # 4) query.min_age 가 있으면  → Patient.age >= query.min_age
        # 5) query.max_age 가 있으면  → Patient.age <= query.max_age
        #    조건 추가는 전부 stmt = stmt.where(...) 모양
        # 6) result = await self.db.execute(stmt) → return result.scalars().all()
        raise NotImplementedError("[JYJ] 환자 목록 쿼리")

    # ===== [JYJ] 끝 =====
