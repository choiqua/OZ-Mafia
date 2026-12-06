# ===== [JYJ] patients 테이블 =====
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, Enum, SmallInteger, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db.databases import Base
from app.core.enums import Gender

if TYPE_CHECKING:
    from app.models.medical_records import MedicalRecord


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(30), nullable=False, comment="환자 성명")
    age: Mapped[int] = mapped_column(SmallInteger, nullable=False, comment="환자 나이")
    gender: Mapped[Gender | None] = mapped_column(Enum(Gender, name="gender"), nullable=True, comment="환자 성별")
    # [day05] users.phone_number 와 이름 통일 (phone → phone_number)
    phone_number: Mapped[str] = mapped_column(String(11), nullable=False, comment="환자 연락처, 국내 전화번호로 한정")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.current_timestamp(), comment="환자 정보 등록 일시"
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime, onupdate=func.current_timestamp(), comment="환자 정보 수정 일시"
    )

    # 환자가 삭제되면 진료 기록도 같이 삭제 (DB의 ON DELETE CASCADE에 맡김)
    medical_records: Mapped[list["MedicalRecord"]] = relationship(
        back_populates="patient", cascade="all, delete-orphan", passive_deletes=True
    )
