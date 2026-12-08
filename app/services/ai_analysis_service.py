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
        # TODO [BSH] 아래 순서 그대로
        # 1) record = await self.get_record_or_404(record_id)          → 없으면 알아서 404
        # 2) 같은 모델(pneumonia_model.name)로 만든 결과가 있으면 그대로 return  (모델을 다시 돌리지 않는다)
        #       existing = await self.repo.get_by_record_and_model(record_id, pneumonia_model.name)
        # 3) record.xray_images 가 비어 있으면 400 "X-ray 이미지가 없는 진료기록입니다."
        # 4) image_path = xray_path_from_url(record.xray_images[0].image_url)
        #    image_path.exists() 가 아니면 404 "X-ray 이미지 파일을 찾을 수 없습니다."
        # 5) prediction = await self.run_prediction(image_path)
        #    AIAnalysisResult(record_id=..., is_pneumonia=..., confidence=..., heatmap_url=NO_HEATMAP,
        #                     ai_model=pneumonia_model.name) 를 만들어 self.repo.create(...) 결과를 return
        raise NotImplementedError("[BSH] 폐렴 예측 실행")

    # ===== [BSH] 끝 =====

    # ===== [SJS] 예측 결과 목록 (REQ-PRED-002) =====
    async def list_by_record(self, record_id: int) -> Sequence[AIAnalysisResult]:
        # TODO [SJS] 1) await self.get_record_or_404(record_id)   → 없는 진료기록이면 404 (빈 목록 아님!)
        #            2) self.repo.list_by_record(record_id) 결과를 return
        raise NotImplementedError("[SJS] 예측 결과 목록")

    # ===== [SJS] 끝 =====
