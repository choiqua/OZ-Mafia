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
        # TODO [BSH] 순서가 중요! (설계 문서 4.1)
        # 1) await self.patient_service.get_or_404(patient_id)                  ← 환자 없으면 404
        # 2) 차트 번호 중복이면 409 "이미 등록된 차트 번호입니다."          (self.repo.get_by_chart_number)
        # 3) image_url = await save_xray_image(xray_image)                     ← 확장자 틀리면 알아서 400
        # 4) DB 저장: self.repo.create_with_xray(patient_id, chart_number, symptoms, image_url, uploader_id)
        #    단, 4번이 실패하면 3번에서 저장한 파일을 지워야 한다:
        #        try:
        #            return await self.repo.create_with_xray(...)
        #        except Exception:
        #            delete_media_file(image_url)
        #            raise
        raise NotImplementedError("[BSH] 진료기록 등록")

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
        record = await self.repo.get_by_id(record_id)
        if record is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="진료기록을 찾을 수 없습니다.")
        return record
        raise NotImplementedError("[LYJ] 진료기록 상세")

    # ===== [LYJ] 끝 =====
