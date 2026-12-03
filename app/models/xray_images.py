# ===== [LYJ] xray_images 테이블 — 이예지 =====
# ERD: https://dbdiagram.io/d/ai_health_assignment-69d5f55f808962968443c041
# 작성법: docs/3일차_프로젝트_뜯어보기.md 4번 섹션 (Base, Mixin, Mapped, ForeignKey, relationship)
# ⚠️ alembic 명령어(revision, upgrade)는 치지 않기. 마이그레이션은 조장이 한 번에 실행

# from sqlalchemy import String, ForeignKey
# from sqlalchemy.orm import Mapped, mapped_column, relationship
# from app.core.db.databases import Base
# from app.core.db.models import UUIDMixin, TimestampMixin


# class XrayImage(Base, ...):
#     __tablename__ = "xray_images"


from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.db.databases import Base
from app.core.db.models import UUIDMixin, TimestampMixin


class XrayImage(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "xray_images"

    patient_id: Mapped[str] = mapped_column(
        String, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False
    )
    image_url: Mapped[str] = mapped_column(String, nullable=False)

    # Relationships
    patient: Mapped["Patient"] = relationship("Patient", back_populates="xray_images")
    ai_analysis_results: Mapped[list["AIAnalysisResult"]] = relationship(
        "AIAnalysisResult", back_populates="xray_image"
    )