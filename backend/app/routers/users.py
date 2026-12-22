from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import AuthContext, get_current_context
from app.schemas import (
    ApiResponse,
    ChangePasswordRequest,
    UpdateProfileRequest,
)
from app.services import user_service


router = APIRouter(prefix="/users", tags=["个人中心"])


@router.put("/me", response_model=ApiResponse[None])
def update_profile(
    payload: UpdateProfileRequest,
    current: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> ApiResponse[None]:
    user_service.update_profile(db, current.user.id, payload)
    return ApiResponse(message="修改成功")


@router.put("/me/password", response_model=ApiResponse[None])
def change_password(
    payload: ChangePasswordRequest,
    current: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> ApiResponse[None]:
    user_service.change_password(db, current.user.id, payload)
    return ApiResponse(message="密码修改成功，请重新登录")
