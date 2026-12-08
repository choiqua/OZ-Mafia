# ===== 환자 API 요청·응답 모양 (Pydantic) =====
# 설계: docs/6일차_환자관리_API_설계.md · 모양과 검증은 전부 완성 (조원 작업 없음)
import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core.enums import Gender


def _check_phone_number(v: str) -> str:
    if not re.fullmatch(r"01\d{8,9}", v):
        raise ValueError("연락처는 01로 시작하는 숫자 10~11자리여야 합니다.")
    return v


# ---------- 응답 ----------
class PatientResponse(BaseModel):
    """등록·목록·수정 응답 (요구사항 REQ-PTNT-002 조회 항목)"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    age: int
    gender: Gender | None
    phone_number: str
    created_at: datetime
    updated_at: datetime | None


class PatientDetailResponse(BaseModel):
    """상세 응답 (요구사항 REQ-PTNT-003 확인 항목: 이름·성별·연락처·나이)"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    age: int
    gender: Gender | None
    phone_number: str


# ---------- 요청 ----------
class PatientCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=30, examples=["김환자"])
    age: int = Field(ge=0, le=150, examples=[45])
    gender: Gender = Field(examples=[Gender.M])
    phone_number: str = Field(examples=["01012345678"])

    @field_validator("phone_number")
    @classmethod
    def check_phone_number(cls, v: str) -> str:
        return _check_phone_number(v)


class PatientUpdateRequest(BaseModel):
    """[SJS] 환자 정보 수정. 보낸 항목만 바꾼다(Partial) → 둘 다 선택"""

    name: str | None = Field(default=None, min_length=1, max_length=30, examples=["김환자"])
    phone_number: str | None = Field(default=None, examples=["01098765432"])

    @field_validator("phone_number")
    @classmethod
    def check_phone_number(cls, v: str | None) -> str | None:
        return v if v is None else _check_phone_number(v)


class PatientListQuery(BaseModel):
    """[JYJ] 환자 목록 검색·필터 (쿼리 매개변수 모델). 전부 선택, 같이 오면 AND"""

    name: str | None = Field(default=None, description="이름 검색어 (포함)", examples=["김"])
    gender: Gender | None = Field(default=None, description="성별 필터")
    min_age: int | None = Field(default=None, ge=0, le=150, description="이 나이 이상")
    max_age: int | None = Field(default=None, ge=0, le=150, description="이 나이 이하")

    @model_validator(mode="after")
    def check_age_range(self) -> "PatientListQuery":
        if self.min_age is not None and self.max_age is not None and self.min_age > self.max_age:
            raise ValueError("min_age 는 max_age 보다 클 수 없습니다.")
        return self
