# ===== [JJY] 의존성(Depends) 모음 (완성) =====
# 라우터 함수 매개변수에 이렇게 쓰면 끝:
#   service: UserService = Depends(get_user_service)     → 서비스 객체
#   me: User = Depends(get_current_user)                  → 로그인한 나 (토큰 없거나 틀리면 자동 401)
#   admin: User = Depends(get_current_admin)              → 관리자인 나 (관리자 아니면 자동 403)
#   [day06] me: User = Depends(get_current_active_user)   → 승인된 나 (대기자면 자동 403)
#   [day06] me: User = Depends(get_current_medical)       → 의료인인 나 (의료인·관리자 아니면 자동 403)
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db.databases import async_get_db
from app.core.enums import Department, UserRole
from app.core.security import ACCESS, decode_token
from app.models.users import User
from app.repositories.ai_analysis_repository import AIAnalysisRepository
from app.repositories.medical_record_repository import MedicalRecordRepository
from app.repositories.patient_repository import PatientRepository
from app.repositories.user_repository import UserRepository
from app.services.ai_analysis_service import AIAnalysisService
from app.services.medical_record_service import MedicalRecordService
from app.services.patient_service import PatientService
from app.services.user_service import UserService

# Swagger 오른쪽 위 Authorize 버튼에 access token을 붙여 넣는 방식
bearer_scheme = HTTPBearer(auto_error=False)


async def get_user_service(db: AsyncSession = Depends(async_get_db)) -> UserService:
    return UserService(UserRepository(db))


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    service: UserService = Depends(get_user_service),
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="로그인이 필요합니다.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized
    user_id = decode_token(credentials.credentials, expected_type=ACCESS)
    if user_id is None:
        raise unauthorized
    user = await service.repo.get_by_id(user_id)
    if user is None:  # 토큰은 멀쩡한데 그 사이 탈퇴한 경우
        raise unauthorized
    return user


async def get_current_admin(me: User = Depends(get_current_user)) -> User:
    if me.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="관리자 권한이 필요합니다.")
    return me


# ===== [day06] 환자·진료기록용 (완성) =====
async def get_patient_service(db: AsyncSession = Depends(async_get_db)) -> PatientService:
    return PatientService(PatientRepository(db), MedicalRecordRepository(db))


async def get_medical_record_service(db: AsyncSession = Depends(async_get_db)) -> MedicalRecordService:
    patient_service = PatientService(PatientRepository(db), MedicalRecordRepository(db))
    return MedicalRecordService(MedicalRecordRepository(db), patient_service)


async def get_current_active_user(me: User = Depends(get_current_user)) -> User:
    """요구사항: 대기자(pending)는 마이페이지 외 모든 서비스 접근 불가"""
    if me.role == UserRole.PENDING:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="승인 대기 중인 사용자입니다.")
    return me


async def get_current_medical(me: User = Depends(get_current_active_user)) -> User:
    """요구사항: 환자·진료기록 등록은 사내 의료인만 (관리자는 전체 접근 가능)"""
    if me.role != UserRole.ADMIN and me.department != Department.MEDICAL:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="의료인만 등록할 수 있습니다.")
    return me


# ===== [day07] AI 폐렴 예측용 (완성) =====
async def get_ai_analysis_service(db: AsyncSession = Depends(async_get_db)) -> AIAnalysisService:
    return AIAnalysisService(AIAnalysisRepository(db), MedicalRecordRepository(db))
