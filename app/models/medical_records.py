# ===== [SJS] medical_records 테이블 =====
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db.databases import Base

if TYPE_CHECKING:
    from app.models.ai_analysis_results import AIAnalysisResult
    from app.models.patients import Patient
    from app.models.xray_images import XrayImage


class MedicalRecord(Base):
    __tablename__ = "medical_records"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, comment="환자 정보 테이블 FK"
    )
    chart_number: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, comment="환자 진료 차트 번호")
    symptoms: Mapped[str] = mapped_column(Text, nullable=False, comment="환자 증상 기록")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.current_timestamp(), comment="진료 정보 등록 일시"
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime, onupdate=func.current_timestamp(), comment="진료 정보 수정 일시"
    )

    patient: Mapped["Patient"] = relationship(back_populates="medical_records")
    xray_images: Mapped[list["XrayImage"]] = relationship(
        back_populates="record", cascade="all, delete-orphan", passive_deletes=True
    )
    ai_analysis_results: Mapped[list["AIAnalysisResult"]] = relationship(
        back_populates="record", cascade="all, delete-orphan", passive_deletes=True
    )
