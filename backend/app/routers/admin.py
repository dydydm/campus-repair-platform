from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import AuthContext, require_admin
from app.schemas import (
    AdminCreateRequest,
    ApiResponse,
    CreatedAccountData,
    DisableRequest,
    OperationLogOut,
    RoleAdjustRequest,
    UserOut,
)
from app.services import admin_service


router = APIRouter(prefix="/admin", tags=["账号管理"])


@router.post("/users", response_model=ApiResponse[CreatedAccountData])
def create_account(
    payload: AdminCreateRequest,
    current: AuthContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[CreatedAccountData]:
    user = admin_service.create_account(db, current.user, payload)
    return ApiResponse(
        message="账号创建成功",
        data=CreatedAccountData(user_id=user.id),
    )


@router.get("/users", response_model=ApiResponse[list[UserOut]])
def list_users(
    _: AuthContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[list[UserOut]]:
    return ApiResponse(message="查询成功", data=admin_service.list_users(db))


@router.patch("/users/{user_id}/disable", response_model=ApiResponse[None])
def disable_account(
    user_id: int,
    payload: DisableRequest | None = None,
    current: AuthContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[None]:
    admin_service.disable_account(
        db,
        current.user,
        user_id,
        payload.remark if payload else None,
    )
    return ApiResponse(message="账号已禁用")


@router.patch("/users/{user_id}/enable", response_model=ApiResponse[None])
def enable_account(
    user_id: int,
    current: AuthContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[None]:
    admin_service.enable_account(db, current.user, user_id)
    return ApiResponse(message="账号已启用")


@router.patch("/users/{user_id}/role", response_model=ApiResponse[None])
def adjust_role(
    user_id: int,
    payload: RoleAdjustRequest,
    current: AuthContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[None]:
    admin_service.adjust_role(db, current.user, user_id, payload)
    return ApiResponse(message="角色调整成功")


@router.get("/logs", response_model=ApiResponse[list[OperationLogOut]])
def list_logs(
    limit: int = Query(default=10, ge=1, le=100),
    _: AuthContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[list[OperationLogOut]]:
    return ApiResponse(message="查询成功", data=admin_service.list_logs(db, limit))
