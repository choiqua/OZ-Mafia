# ===== AI 폐렴 예측 서비스 =====
# 모델은 서버 켤 때 한 번 올라가 있다 (worker/model.py 의 pneumonia_model, app/main.py 에서 load)
from collections.abc import Sequence
from decimal import ROUND_HALF_UP, Decimal

from fastapi import HTTPException, status
from starlette.concurrency import run_in_threadpool

from app.core.files import xray_path_from_url
from app.models.ai_analysis_results import AIAnalysisResult
from app.models.medical_records import MedicalRecord
from app.repositories.ai_analysis_repository import AIAnalysisRepository
from app.repositories.medical_record_repository import MedicalRecordRepository
from worker.model import pneumonia_model

NO_HEATMAP = ""  # 히트맵은 이번에 만들지 않음. DB 칸이 비우기 금지라 빈 글자로 저장 (응답에서는 null)


class AIAnalysisService:
    def __init__(self, repo: AIAnalysisRepository, record_repo: MedicalRecordRepository):
        self.repo = repo
        self.record_repo = record_repo

    # ===== [JJY] 공통 도우미 (완성) =====
    async def get_record_or_404(self, record_id: int) -> MedicalRecord:
        """진료기록 + X-ray 목록. 없으면 404"""
        record = await self.record_repo.get_by_id(record_id)
        if record is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="진료기록을 찾을 수 없습니다.")
        return record

    @staticmethod
    async def run_prediction(image_path) -> dict:
        """모델 예측 → {"is_pneumonia": bool, "confidence": Decimal(0~100, 소수 둘째 자리)}
        예측은 계산이 무거운 일이라 별도 일꾼(스레드)에게 맡겨서, 그동안 서버가 다른 요청을 받을 수 있게 한다."""
        result = await run_in_threadpool(pneumonia_model.predict, image_path)
        percent = Decimal(str(result["confidence"] * 100)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return {"is_pneumonia": result["is_pneumonia"], "confidence": percent}

    # ===== [BSH] 폐렴 예측 실행 (REQ-PRED-001) =====
    async def predict(self, record_id: int) -> AIAnalysisResult:
        # 1) 진료기록 찾기 (없으면 get_record_or_404가 알아서 404를 던짐)
        record = await self.get_record_or_404(record_id)

        # 2) 같은 모델로 만든 결과가 이미 있으면 모델 안 돌리고 그대로 반환
        existing = await self.repo.get_by_record_and_model(record_id, pneumonia_model.name)
        if existing:
            return existing

        # 3) X-ray 이미지가 하나도 없으면 400
        if not record.xray_images:
            raise HTTPException(status_code=400, detail="X-ray 이미지가 없는 진료기록입니다.")

        # 4) 첫 번째 이미지의 주소 → 파일 경로, 디스크에 파일이 없으면 404
        image_path = xray_path_from_url(record.xray_images[0].image_url)
        if not image_path.exists():
            raise HTTPException(status_code=404, detail="X-ray 이미지 파일을 찾을 수 없습니다.")

        # 5) 예측 → 결과 객체 만들기 → 저장 → 반환
        prediction = await self.run_prediction(image_path)
        result = AIAnalysisResult(
            record_id=record_id,
            is_pneumonia=prediction["is_pneumonia"],
            confidence=prediction["confidence"],
            heatmap_url=NO_HEATMAP,
            ai_model=pneumonia_model.name,
        )
        return await self.repo.create(result)

    # ===== [BSH] 끝 =====

    # ===== [SJS] 예측 결과 목록 (REQ-PRED-002) =====
    async def list_by_record(self, record_id: int) -> Sequence[AIAnalysisResult]:
        # TODO [SJS] 1) await self.get_record_or_404(record_id)   → 없는 진료기록이면 404 (빈 목록 아님!)
        #            2) self.repo.list_by_record(record_id) 결과를 return
        raise NotImplementedError("[SJS] 예측 결과 목록")

    # ===== [SJS] 끝 =====
