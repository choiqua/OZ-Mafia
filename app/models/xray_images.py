# ===== [LYJ] xray_images 테이블 =====
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db.databases import Base

if TYPE_CHECKING:
    from app.models.medical_records import MedicalRecord
    from app.models.users import User


class XrayImage(Base):
    __tablename__ = "xray_images"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    record_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("medical_records.id", ondelete="CASCADE"), nullable=False, comment="진료 기록 id"
    )
    # ERD 수정 2곳: users.id가 integer라 타입을 Integer로 맞춤 / ON DELETE SET NULL이라 NULL 허용
    uploader_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="X-ray 이미지를 업로드한 유저의 id",
    )
    image_url: Mapped[str] = mapped_column(String(2048), nullable=False, comment="이미지 url")
    shooting_datetime: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="X-ray 촬영일시")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.current_timestamp(), comment="X-ray 이미지 등록 일시"
    )

    record: Mapped["MedicalRecord"] = relationship(back_populates="xray_images")
    uploader: Mapped["User | None"] = relationship(back_populates="xray_images")
