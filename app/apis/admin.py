# ===== [JYJ] /api/v1/admin 라우터 (관리자 전용) =====
# admin: User = Depends(get_current_admin) 이 붙어 있어서 관리자가 아니면 자동으로 403
# 이 파일은 [JYJ] 혼자 쓰는 파일이라 다른 사람과 충돌하지 않는다
from fastapi import APIRouter, Depends, Query

from app.apis.deps import get_current_admin, get_user_service
from app.core.enums import Department
from app.models.users import User
from app.schemas.users import AdminUserResponse, RoleUpdateRequest
from app.services.user_service import UserService

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users", response_model=list[AdminUserResponse], summary="회원 목록 조회 (검색·부서 필터)")
async def get_users(
    search: str | None = Query(default=None, description="이메일 또는 이름 검색어", examples=["홍"]),
    department: Department | None = Query(default=None, description="부서 필터"),
    admin: User = Depends(get_current_admin),
    service: UserService = Depends(get_user_service),
):
    # TODO [JYJ] service.get_users(search, department) 결과를 return
    raise NotImplementedError("[JYJ] 회원 목록 조회")


@router.patch("/users/{user_id}/role", response_model=AdminUserResponse, summary="회원 권한 변경")
async def change_role(
    user_id: int,
    data: RoleUpdateRequest,
    admin: User = Depends(get_current_admin),
    service: UserService = Depends(get_user_service),
):
    # TODO [JYJ] service.change_role(user_id, data.role) 결과를 return
    raise NotImplementedError("[JYJ] 권한 변경")
