# ===== [SJS] medical_records 테이블 — 서준식 =====
# ERD: https://dbdiagram.io/d/ai_health_assignment-69d5f55f808962968443c041
# 작성법: docs/3일차_프로젝트_뜯어보기.md 4번 섹션 (Base, Mixin, Mapped, ForeignKey, relationship)
# ⚠️ alembic 명령어(revision, upgrade)는 치지 않기. 마이그레이션은 조장이 한 번에 실행

# from sqlalchemy import String, ForeignKey
# from sqlalchemy.orm import Mapped, mapped_column, relationship
# from app.core.db.databases import Base
# from app.core.db.models import UUIDMixin, TimestampMixin


# class MedicalRecord(Base, ...):
#     __tablename__ = "medical_records"

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db.databases import Base
from app.core.db.models import TimestampMixin, UUIDMixin


class MedicalRecord(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "medical_records"

    # ⚠️ 아래 외래키/컬럼명과 back_populates 이름은 ERD 및 patients.py / users.py와 반드시 대조하세요!
    patient_id: Mapped[str] = mapped_column(
        ForeignKey("patients.id", ondelete="CASCADE"),
        nullable=False,
    )
    doctor_id: Mapped[str | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    diagnosis: Mapped[str] = mapped_column(String(255), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # 필요 시 관계 설정 (상대 모델에 정의된 back_populates 이름과 일치해야 함)
    # patient: Mapped["Patient"] = relationship(back_populates="medical_records")

# ### 담당 모델
# - `app/models/medical_records.py` (`medical_records` 테이블)

# ### 컬럼 타입·제약조건 선택 이유
# - `patient_id` (`ForeignKey("patients.id")`, `nullable=False`): 모든 진료 기록은 특정 환자와 연결되어야 하므로 외래키 제약과 필수(`nullable=False`) 조건을 두었습니다.
# - `diagnosis` (`String(255)`, `nullable=False`): 진단명은 검색이나 목록 표시에 자주 쓰이는 짧은 문자열이므로 길이 제한이 있는 `String(255)` 타입과 빈 값 방지를 위한 `nullable=False`를 지정했습니다.