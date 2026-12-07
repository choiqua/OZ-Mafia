# ===== 진료기록 규칙(비즈니스 로직) =====
# 각자 자기 [이니셜] 블록 안에서만 작업! 다른 블록은 건드리지 않기 (충돌 방지)
from collections.abc import Sequence

from fastapi import HTTPException, UploadFile, status

from app.core.files import delete_media_file, save_xray_image
from app.models.medical_records import MedicalRecord
from app.repositories.medical_record_repository import MedicalRecordRepository
from app.services.patient_service import PatientService


class MedicalRecordService:
    def __init__(self, repo: MedicalRecordRepository, patient_service: PatientService):
        self.repo = repo
        self.patient_service = patient_service  # 환자 확인(404)은 patient_service.get_or_404 로

    # ===== [BSH] 진료기록 등록 (X-ray 업로드) =====
    async def create(
        self, patient_id: int, chart_number: str, symptoms: str, xray_image: UploadFile, uploader_id: int
    ) -> MedicalRecord:
        # 1) 환자 존재 확인 (없으면 404)
        await self.patient_service.get_or_404(patient_id)

        # 2) 차트 번호 중복 확인 (있으면 409)
        existing = await self.repo.get_by_chart_number(chart_number)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="이미 등록된 차트 번호입니다.",
            )

        # 3) 파일 저장 (확장자가 틀리면 save_xray_image 안에서 400)
        image_url = await save_xray_image(xray_image)

        # 4) DB 저장, 실패하면 저장한 파일 삭제
        try:
            return await self.repo.create_with_xray(
                patient_id, chart_number, symptoms, image_url, uploader_id
            )
        except Exception:
            delete_media_file(image_url)
            raise

    # ===== [BSH] 끝 =====

    # ===== [SJS] 환자별 진료기록 목록 =====
    async def list_by_patient(self, patient_id: int) -> Sequence[MedicalRecord]:
        # TODO [SJS]
        # 1) await self.patient_service.get_or_404(patient_id)   ← 없는 환자면 404 (빈 목록이 아니라!)
        # 2) return await self.repo.list_by_patient(patient_id)
        raise NotImplementedError("[SJS] 진료기록 목록")

    # ===== [SJS] 끝 =====

    # ===== [LYJ] 진료기록 상세 =====
    async def get_detail(self, record_id: int) -> MedicalRecord:
        # TODO [LYJ]
        # 1) record = await self.repo.get_by_id(record_id)
        # 2) record 가 None 이면 404 "진료기록을 찾을 수 없습니다."
        #    (모양은 patient_service.py 의 get_or_404 를 참고!)
        # 3) return record
        raise NotImplementedError("[LYJ] 진료기록 상세")

    # ===== [LYJ] 끝 =====
