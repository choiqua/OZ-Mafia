# ===== [BSH] ai_analysis_results 테이블 =====
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db.databases import Base

if TYPE_CHECKING:
    from app.models.medical_records import MedicalRecord


class AIAnalysisResult(Base):
    __tablename__ = "ai_analysis_results"
    # [day05] 신뢰도는 0~100 사이만 DB가 받도록 검사
    __table_args__ = (
        CheckConstraint("confidence >= 0 AND confidence <= 100", name="ck_ai_analysis_results_confidence_range"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    record_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("medical_records.id", ondelete="CASCADE"), nullable=False, comment="진료 기록 id"
    )
    is_pneumonia: Mapped[bool] = mapped_column(Boolean, nullable=False, comment="폐렴 진단 여부")
    confidence: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, comment="AI 예측 신뢰도")
    heatmap_url: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="AI가 판별한 병변 표시 이미지 url"
    )
    ai_model: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="AI 예측에 사용된 모델명 혹은 모델파일"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.current_timestamp(), comment="AI 폐렴 예측 결과 생성일시"
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime, onupdate=func.current_timestamp(), comment="수정 일시"
    )

    record: Mapped["MedicalRecord"] = relationship(back_populates="ai_analysis_results")
