# ===== /api/v1/patients 라우터 =====
# 주소(@router...)와 응답 모양(response_model)은 설계 문서대로 정해 뒀다.
# 각자 자기 [이니셜] 블록의 함수 안쪽만 채운다. 다른 블록은 건드리지 않기 (충돌 방지)
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.apis.deps import get_current_active_user, get_current_medical, get_patient_service
from app.models.users import User
from app.schemas.patients import (
    PatientCreateRequest,
    PatientDetailResponse,
    PatientListQuery,
    PatientResponse,
    PatientUpdateRequest,
)
from app.services.patient_service import PatientService

router = APIRouter(prefix="/patients", tags=["patients"])


# ===== [JJY] 환자 등록 + 삭제 (완성) =====
@router.post("", response_model=PatientResponse, status_code=status.HTTP_201_CREATED, summary="환자 등록 (의료인)")
async def create_patient(
    data: PatientCreateRequest,
    me: User = Depends(get_current_medical),
    service: PatientService = Depends(get_patient_service),
):
    return await service.create(data)


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT, summary="환자 삭제 (진료기록·X-ray 포함)")
async def delete_patient(
    patient_id: int,
    me: User = Depends(get_current_active_user),
    service: PatientService = Depends(get_patient_service),
):
    await service.delete(patient_id)


# ===== [JJY] 끝 =====


# ===== [JYJ] 환자 목록 =====
@router.get("", response_model=list[PatientResponse], summary="환자 목록 (이름 검색, 성별·나이 필터)")
async def get_patients(
    query: Annotated[PatientListQuery, Query()],  # ?name=&gender=&min_age=&max_age= 를 한 묶음으로 받음
    me: User = Depends(get_current_active_user),
    service: PatientService = Depends(get_patient_service),
):
    # TODO [JYJ] service.get_list(query) 결과를 return
    raise NotImplementedError("[JYJ] 환자 목록")


# ===== [JYJ] 끝 =====


# ===== [LYJ] 환자 상세 =====
@router.get("/{patient_id}", response_model=PatientDetailResponse, summary="환자 상세")
async def get_patient(
    patient_id: int,
    me: User = Depends(get_current_active_user),
    service: PatientService = Depends(get_patient_service),
):
    # TODO [LYJ] service.get_detail(patient_id) 결과를 return
    raise NotImplementedError("[LYJ] 환자 상세")


# ===== [LYJ] 끝 =====


# ===== [SJS] 환자 정보 수정 =====
@router.patch("/{patient_id}", response_model=PatientResponse, summary="환자 정보 수정 (Partial)")
async def update_patient(
    patient_id: int,
    data: PatientUpdateRequest,
    me: User = Depends(get_current_active_user),
    service: PatientService = Depends(get_patient_service),
):
    # TODO [SJS] service.update(patient_id, data) 결과를 return
    raise NotImplementedError("[SJS] 환자 정보 수정")


# ===== [SJS] 끝 =====
