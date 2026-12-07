# ===== 진료기록 API 응답 모양 (Pydantic) =====
# 등록 요청은 파일이 섞인 폼(multipart)이라 스키마가 아니라 apis/medical_records.py 에서 Form·File 로 받는다.
from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator

from app.models.medical_records import MedicalRecord


class MedicalRecordResponse(BaseModel):
    """등록·상세 응답 (증상 전체 + X-ray 주소)"""

    id: int
    patient_id: int
    chart_number: str
    symptoms: str
    xray_image_url: str | None
    created_at: datetime

    @classmethod
    def from_record(cls, record: MedicalRecord) -> "MedicalRecordResponse":
        """[JJY] DB의 MedicalRecord(+ xray_images) → 응답 모양. 등록(BSH)·상세(LYJ)에서 그대로 쓰면 된다"""
        return cls(
            id=record.id,
            patient_id=record.patient_id,
            chart_number=record.chart_number,
            symptoms=record.symptoms,
            xray_image_url=record.xray_images[0].image_url if record.xray_images else None,
            created_at=record.created_at,
        )


class MedicalRecordListItem(BaseModel):
    """[SJS] 목록 응답 한 줄 (요구사항 REQ-MDR-002: 기록 ID, 차트 넘버, 증상, 생성일시)"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    chart_number: str
    symptoms: str
    created_at: datetime

    # ===== [SJS] 증상 100자 생략 =====
    @field_validator("symptoms")
    @classmethod
    def shorten_symptoms(cls, v: str) -> str:
        # TODO [SJS] 100자를 넘으면 앞 100자 + "..." 를 return, 아니면 그대로 return
        #            힌트: len(v), v[:100]
        return v

    # ===== [SJS] 끝 =====
