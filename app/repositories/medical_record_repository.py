# ===== medical_records · xray_images 테이블 쿼리 (완성) =====
# 진료기록은 X-ray 와 붙어 다녀서, 꺼낼 때 selectinload 로 X-ray 까지 한 번에 읽는다.
# (비동기 DB에서는 나중에 record.xray_images 를 따로 읽으려 하면 에러가 난다)
from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.medical_records import MedicalRecord
from app.models.xray_images import XrayImage


class MedicalRecordRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, record_id: int) -> MedicalRecord | None:
        """진료기록 1개 + 그 X-ray 들"""
        result = await self.db.execute(
            select(MedicalRecord).options(selectinload(MedicalRecord.xray_images)).where(MedicalRecord.id == record_id)
        )
        return result.scalar_one_or_none()

    async def get_by_chart_number(self, chart_number: str) -> MedicalRecord | None:
        result = await self.db.execute(select(MedicalRecord).where(MedicalRecord.chart_number == chart_number))
        return result.scalar_one_or_none()

    async def list_by_patient(self, patient_id: int) -> Sequence[MedicalRecord]:
        """한 환자의 진료기록 목록 (최근 순)"""
        result = await self.db.execute(
            select(MedicalRecord).where(MedicalRecord.patient_id == patient_id).order_by(MedicalRecord.id.desc())
        )
        return result.scalars().all()

    async def create_with_xray(
        self, patient_id: int, chart_number: str, symptoms: str, image_url: str, uploader_id: int
    ) -> MedicalRecord:
        """진료기록 1행 + X-ray 1행을 한 번에 저장하고, X-ray 까지 읽어 온 진료기록을 돌려준다"""
        record = MedicalRecord(patient_id=patient_id, chart_number=chart_number, symptoms=symptoms)
        record.xray_images.append(XrayImage(image_url=image_url, uploader_id=uploader_id))
        self.db.add(record)
        await self.db.commit()
        return await self.get_by_id(record.id)

    async def image_urls_by_patient(self, patient_id: int) -> list[str]:
        """환자 삭제 전에, 지워야 할 X-ray 파일 주소들을 모아 둔다"""
        result = await self.db.execute(
            select(XrayImage.image_url)
            .join(MedicalRecord, XrayImage.record_id == MedicalRecord.id)
            .where(MedicalRecord.patient_id == patient_id)
        )
        return list(result.scalars().all())
