# ===== ai_analysis_results 테이블 쿼리 =====
from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai_analysis_results import AIAnalysisResult


class AIAnalysisRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ===== [JJY] 저장 (완성) =====
    async def create(self, result: AIAnalysisResult) -> AIAnalysisResult:
        self.db.add(result)
        await self.db.commit()
        await self.db.refresh(result)  # DB가 채운 id, created_at 다시 읽기
        return result

    # ===== [BSH] 같은 진료기록 + 같은 모델로 이미 예측한 결과 (없으면 None) =====
    async def get_by_record_and_model(self, record_id: int, ai_model: str) -> AIAnalysisResult | None:
        # TODO [BSH] select(AIAnalysisResult).where(조건 2개: record_id 같고, ai_model 같고)
        #            → 실행해서 scalars().first() 를 return (같은 게 여러 개여도 하나만)
        raise NotImplementedError("[BSH] 기존 예측 결과 조회")

    # ===== [BSH] 끝 =====

    # ===== [SJS] 한 진료기록의 예측 결과 목록 (최신순) =====
    async def list_by_record(self, record_id: int) -> Sequence[AIAnalysisResult]:
        # TODO [SJS] select(AIAnalysisResult).where(record_id 같고).order_by(id 큰 것부터)
        #            → 실행해서 scalars().all() 을 return
        #            참고: medical_record_repository.py 의 list_by_patient 와 같은 모양
        raise NotImplementedError("[SJS] 예측 결과 목록")

    # ===== [SJS] 끝 =====
