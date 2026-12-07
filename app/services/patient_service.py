# ===== 환자 규칙(비즈니스 로직) =====
# 규칙을 어기면 HTTPException 을 raise. DB 작업은 self.repo(PatientRepository)에 맡긴다.
# 각자 자기 [이니셜] 블록 안에서만 작업! 다른 블록은 건드리지 않기 (충돌 방지)
from collections.abc import Sequence

from fastapi import HTTPException, status

from app.core.files import delete_media_file
from app.models.patients import Patient
from app.repositories.medical_record_repository import MedicalRecordRepository
from app.repositories.patient_repository import PatientRepository
from app.schemas.patients import PatientCreateRequest, PatientListQuery, PatientUpdateRequest


class PatientService:
    def __init__(self, repo: PatientRepository, record_repo: MedicalRecordRepository):
        self.repo = repo
        self.record_repo = record_repo

    async def get_or_404(self, patient_id: int) -> Patient:
        """[JJY] 환자를 찾고, 없으면 404. 상세·수정·삭제·진료기록에서 같이 쓴다 (완성)"""
        patient = await self.repo.get_by_id(patient_id)
        if patient is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="환자를 찾을 수 없습니다.")
        return patient

    # ===== [JJY] 환자 등록 + 삭제 (완성) =====
    async def create(self, data: PatientCreateRequest) -> Patient:
        return await self.repo.create(Patient(**data.model_dump()))

    async def delete(self, patient_id: int) -> None:
        patient = await self.get_or_404(patient_id)
        image_urls = await self.record_repo.image_urls_by_patient(patient_id)  # 1) 지울 파일 목록을 먼저 챙기고
        await self.repo.delete(patient)  # 2) DB 삭제 (CASCADE 로 진료기록·X-ray 행까지)
        for url in image_urls:  # 3) DB가 성공한 뒤에 실제 파일 삭제 (요구사항: 영구 삭제)
            delete_media_file(url)

    # ===== [JJY] 끝 =====

    # ===== [JYJ] 환자 목록 =====
    async def get_list(self, query: PatientListQuery) -> Sequence[Patient]:
        # TODO [JYJ] self.repo.get_list(query) 결과를 그대로 return
        raise NotImplementedError("[JYJ] 환자 목록")

    # ===== [JYJ] 끝 =====

    # ===== [LYJ] 환자 상세 =====
    async def get_detail(self, patient_id: int) -> Patient:
        # TODO [LYJ] 한 줄이면 끝! 위에 있는 self.get_or_404(...) 결과를 return
        raise NotImplementedError("[LYJ] 환자 상세")

    # ===== [LYJ] 끝 =====

    # ===== [SJS] 환자 정보 수정 =====
    async def update(self, patient_id: int, data: PatientUpdateRequest) -> Patient:
        # TODO [SJS] 지난번 "내 정보 수정"과 같은 모양!
        # 1) patient = await self.get_or_404(patient_id)
        # 2) data.name 이 None 이 아니면         → patient.name = data.name
        # 3) data.phone_number 가 None 이 아니면 → patient.phone_number = data.phone_number
        # 4) return await self.repo.save(patient)
        raise NotImplementedError("[SJS] 환자 정보 수정")

    # ===== [SJS] 끝 =====
