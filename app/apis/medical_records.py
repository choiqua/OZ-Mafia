# ===== 진료기록 라우터 (/api/v1/medical-records, /api/v1/patients/{id}/medical-records) =====
# 각자 자기 [이니셜] 블록의 함수 안쪽만 채운다. 다른 블록은 건드리지 않기 (충돌 방지)
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from app.apis.deps import (
    get_ai_analysis_service,
    get_current_active_user,
    get_current_medical,
    get_medical_record_service,
)
from app.models.users import User
from app.schemas.ai_analysis_results import AIAnalysisResponse
from app.schemas.medical_records import MedicalRecordListItem, MedicalRecordResponse
from app.services.ai_analysis_service import AIAnalysisService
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
        # 1) 서비스 호출: 환자/차트번호 확인, 파일 저장, DB 저장
    record = await service.create(
        patient_id, chart_number, symptoms, xray_image, uploader_id=me.id
    )
    # 2) X-ray 주소까지 담은 응답 모양으로 변환
    return MedicalRecordResponse.from_record(record)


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
    return await service.list_by_patient(patient_id)


# ===== [SJS] 끝 =====


# ===== [LYJ] 진료기록 상세 =====
@router.get("/medical-records/{record_id}", response_model=MedicalRecordResponse, summary="진료기록 상세")
async def get_medical_record(
    record_id: int,
    me: User = Depends(get_current_active_user),
    service: MedicalRecordService = Depends(get_medical_record_service),
):
    record = await service.get_detail(record_id)
    return MedicalRecordResponse.from_record(record)


# ===== [LYJ] 끝 =====


# ===== [day07] AI 폐렴 예측 =====
# 권한: 의료인·개발진·연구진 모두 → 승인된 사용자면 OK (get_current_active_user)


# ===== [BSH] 폐렴 예측 실행 (REQ-PRED-001) =====
# 같은 모델로 예측한 결과가 이미 있으면 모델을 다시 돌리지 않고 저장된 결과를 준다 → 그래서 항상 200
@router.post(
    "/medical-records/{record_id}/predict",
    response_model=AIAnalysisResponse,
    summary="AI 폐렴 예측 실행",
)
async def predict_pneumonia(
    record_id: int,
    me: User = Depends(get_current_active_user),
    service: AIAnalysisService = Depends(get_ai_analysis_service),
):
    # TODO [BSH] service.predict(record_id) 결과를 return
    raise NotImplementedError("[BSH] 폐렴 예측 실행")


# ===== [BSH] 끝 =====


# ===== [SJS] 예측 결과 목록 (REQ-PRED-002) =====
@router.get(
    "/medical-records/{record_id}/analyses",
    response_model=list[AIAnalysisResponse],
    summary="AI 폐렴 예측 결과 목록",
)
async def get_record_analyses(
    record_id: int,
    me: User = Depends(get_current_active_user),
    service: AIAnalysisService = Depends(get_ai_analysis_service),
):
    # TODO [SJS] service.list_by_record(record_id) 결과를 return
    raise NotImplementedError("[SJS] 예측 결과 목록")


# ===== [SJS] 끝 =====
