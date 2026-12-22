from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import AuthContext, get_current_context
from app.schemas import (
    ApiResponse,
    LoginData,
    LoginRequest,
    MeData,
    RegisterRequest,
)
from app.services import auth_service


router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register", response_model=ApiResponse[None])
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> ApiResponse[None]:
    auth_service.register(db, payload)
    return ApiResponse(message="注册成功")


@router.post("/login", response_model=ApiResponse[LoginData])
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> ApiResponse[LoginData]:
    data = auth_service.login(db, payload)
    return ApiResponse(message="登录成功", data=data)


@router.get("/me", response_model=ApiResponse[MeData])
def me(
    current: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> ApiResponse[MeData]:
    return ApiResponse(message="获取成功", data=auth_service.get_me(db, current))


@router.post("/logout", response_model=ApiResponse[None])
def logout(
    current: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> ApiResponse[None]:
    auth_service.logout(db, current)
    return ApiResponse(message="已退出登录")
