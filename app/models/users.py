# ===== [JJY] users 테이블 =====
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db.databases import Base
from app.models.enums import Department, Gender, Role

if TYPE_CHECKING:
    from app.models.xray_images import XrayImage


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str | None] = mapped_column(String(255), unique=True)
    hashed_password: Mapped[str | None] = mapped_column(
        String(255), comment="평문 저장 x -> 해시화된 비밀번호 저장"
    )
    name: Mapped[str | None] = mapped_column(String(20))
    phone_number: Mapped[str | None] = mapped_column(String(20), unique=True, comment="유저 휴대폰 번호")
    gender: Mapped[Gender] = mapped_column(Enum(Gender, name="gender"), nullable=False, comment="성별 선택")
    department: Mapped[Department] = mapped_column(
        Enum(Department, name="department"), nullable=False, comment="부서 선택"
    )
    role: Mapped[Role] = mapped_column(Enum(Role, name="role"), nullable=False, comment="부여된 역할 권한")
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="1", comment="계정 활성화 여부"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.current_timestamp(), comment="유저 생성 일시"
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime, onupdate=func.current_timestamp(), comment="유저 정보 수정 일시"
    )

    # 이 유저가 업로드한 X-ray 이미지들 (유저가 삭제되면 uploader_id는 NULL로)
    xray_images: Mapped[list["XrayImage"]] = relationship(back_populates="uploader", passive_deletes=True)
