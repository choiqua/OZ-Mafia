# ===== 진료기록 라우터 (/api/v1/medical-records, /api/v1/patients/{id}/medical-records) =====
# 각자 자기 [이니셜] 블록의 함수 안쪽만 채운다. 다른 블록은 건드리지 않기 (충돌 방지)
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from app.apis.deps import get_current_active_user, get_current_medical, get_medical_record_service
from app.models.users import User
from app.schemas.medical_records import MedicalRecordListItem, MedicalRecordResponse
from app.services.medical_record_service import MedicalRecordService

router = APIRouter(tags=["medical-records"])


# ===== [BSH] 진료기록 등록 (X-ray 업로드) =====
# 파일이 섞이면 JSON body 가 아니라 multipart/form-data 로 받는다 → 칸마다 Form(), 파일은 File()
# Swagger 에서는 칸마다 입력창 + 파일 선택 버튼이 따로 나온다
@router.post(
    "/medical-records",
    response_model=MedicalRecordResponse,
    status_code=status.HTTP_201_CREATED,
    summary="진료기록 등록 (X-ray 업로드, 의료인)",
)
async def create_medical_record(
    patient_id: Annotated[int, Form(ge=1, examples=[1])],
    chart_number: Annotated[str, Form(min_length=1, max_length=50, examples=["20261207-0001"])],
    symptoms: Annotated[str, Form(min_length=1, examples=["발열, 기침, 황록색 객담"])],
    xray_image: Annotated[UploadFile, File(description="흉부 X-ray (.jpg .jpeg .png)")],
    me: User = Depends(get_current_medical),
    service: MedicalRecordService = Depends(get_medical_record_service),
):
    # TODO [BSH]
    # 1) record = await service.create(patient_id, chart_number, symptoms, xray_image, uploader_id=me.id)
    # 2) return MedicalRecordResponse.from_record(record)    ← X-ray 주소까지 담은 응답 모양으로 변환
    raise NotImplementedError("[BSH] 진료기록 등록")


# ===== [BSH] 끝 =====


# ===== [SJS] 환자별 진료기록 목록 =====
@router.get(
    "/patients/{patient_id}/medical-records",
    response_model=list[MedicalRecordListItem],
    summary="환자별 진료기록 목록",
)
async def get_patient_medical_records(
    patient_id: int,
    me: User = Depends(get_current_active_user),
    service: MedicalRecordService = Depends(get_medical_record_service),
):
    # TODO [SJS] service.list_by_patient(patient_id) 결과를 return
    #            (증상 100자 자르기는 schemas/medical_records.py 의 [SJS] 블록에서!)
    raise NotImplementedError("[SJS] 진료기록 목록")


# ===== [SJS] 끝 =====


# ===== [LYJ] 진료기록 상세 =====
@router.get("/medical-records/{record_id}", response_model=MedicalRecordResponse, summary="진료기록 상세")
async def get_medical_record(
    record_id: int,
    me: User = Depends(get_current_active_user),
    service: MedicalRecordService = Depends(get_medical_record_service),
):
    # TODO [LYJ]
    # 1) record = await service.get_detail(record_id)
    # 2) return MedicalRecordResponse.from_record(record)
    raise NotImplementedError("[LYJ] 진료기록 상세")


# ===== [LYJ] 끝 =====
