# ===== AI 폐렴 예측 결과 응답 모양 (Pydantic) =====
# 예측 실행(BSH)과 결과 목록(SJS)이 같은 모양을 쓴다.
from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator


class AIAnalysisResponse(BaseModel):
    """요구사항 REQ-PRED-001·002: 폐렴 여부, Confidence, 히트맵 주소, 수행 일시, 사용한 모델"""

    model_config = ConfigDict(from_attributes=True)  # DB 객체(AIAnalysisResult)를 그대로 넣어도 된다

    id: int
    record_id: int
    is_pneumonia: bool
    confidence: float  # 0~100 (%), 소수 둘째 자리. DB는 Decimal 이지만 JSON 에서 숫자로 보이게 float
    heatmap_url: str | None  # 이번엔 히트맵을 만들지 않아서 null
    ai_model: str
    created_at: datetime

    # ===== [LYJ] 빈 히트맵 주소 → null =====
    # DB 칸이 비우기 금지(NOT NULL)라 히트맵이 없으면 "" 로 저장한다. 응답에서는 "없음"을 null 로 보여 준다.
    # schemas/medical_records.py 의 shorten_symptoms 와 같은 방식 (field_validator)
    @field_validator("heatmap_url")
    @classmethod
    def empty_heatmap_to_none(cls, v: str | None) -> str | None:
        # TODO [LYJ] v 가 "" 이면 None 을 return, 아니면 v 를 그대로 return
        return v

    # ===== [LYJ] 끝 =====
