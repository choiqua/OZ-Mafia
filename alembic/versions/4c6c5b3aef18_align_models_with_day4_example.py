"""align models with day4 example

Revision ID: 4c6c5b3aef18
Revises: 7dcc3ba309da
Create Date: 2026-12-04 10:43:59.972662

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = '4c6c5b3aef18'
down_revision: Union[str, Sequence[str], None] = '7dcc3ba309da'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # 1) 이름 변경: autogenerate는 "phone 삭제 + phone_number 추가"로 만들어서 데이터가 날아감 → 손으로 rename으로 고침
    op.alter_column(
        "patients",
        "phone",
        new_column_name="phone_number",
        existing_type=mysql.VARCHAR(length=11),
        existing_nullable=False,
        existing_comment="환자 연락처, 국내 전화번호로 한정",
    )

    # 2) autogenerate가 잡은 것: NOT NULL / NULL 변경
    op.alter_column("users", "email", existing_type=mysql.VARCHAR(length=255), nullable=False)
    op.alter_column(
        "users",
        "hashed_password",
        existing_type=mysql.VARCHAR(length=255),
        nullable=False,
        existing_comment="평문 저장 x -> 해시화된 비밀번호 저장",
    )
    op.alter_column(
        "xray_images",
        "shooting_datetime",
        existing_type=mysql.DATETIME(),
        nullable=True,
        existing_comment="X-ray 촬영일시",
    )

    # 3) autogenerate가 못 잡은 것: DB 기본값(server_default)과 CHECK 제약 → 손으로 추가
    op.alter_column(
        "users",
        "role",
        existing_type=mysql.ENUM("PENDING", "STAFF", "ADMIN"),
        existing_nullable=False,
        existing_comment="부여된 역할 권한",
        server_default="PENDING",
    )
    op.create_check_constraint(
        "ck_ai_analysis_results_confidence_range",
        "ai_analysis_results",
        "confidence >= 0 AND confidence <= 100",
    )


def downgrade() -> None:
    """Downgrade schema."""
    # upgrade의 정확한 역순
    op.drop_constraint("ck_ai_analysis_results_confidence_range", "ai_analysis_results", type_="check")
    op.alter_column(
        "users",
        "role",
        existing_type=mysql.ENUM("PENDING", "STAFF", "ADMIN"),
        existing_nullable=False,
        existing_comment="부여된 역할 권한",
        server_default=None,
    )
    op.alter_column(
        "xray_images",
        "shooting_datetime",
        existing_type=mysql.DATETIME(),
        nullable=False,
        existing_comment="X-ray 촬영일시",
    )
    op.alter_column(
        "users",
        "hashed_password",
        existing_type=mysql.VARCHAR(length=255),
        nullable=True,
        existing_comment="평문 저장 x -> 해시화된 비밀번호 저장",
    )
    op.alter_column("users", "email", existing_type=mysql.VARCHAR(length=255), nullable=True)
    op.alter_column(
        "patients",
        "phone_number",
        new_column_name="phone",
        existing_type=mysql.VARCHAR(length=11),
        existing_nullable=False,
        existing_comment="환자 연락처, 국내 전화번호로 한정",
    )
