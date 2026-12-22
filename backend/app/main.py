import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.config import settings
from app.exceptions import BusinessException
from app.routers import admin, auth, meta, users
from app.seed import init_db


logger = logging.getLogger("campus_repair")


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="校园维修服务平台 API",
    description=(
        "校园维修服务平台后端接口。当前已完成第一部分“用户与权限管理”，"
        "包含注册、登录、个人信息、修改密码、账号禁用启用和角色调整。"
    ),
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


FIELD_NAMES = {
    "username": "用户名",
    "password": "密码",
    "confirm_password": "确认密码",
    "confirmPassword": "确认密码",
    "name": "姓名",
    "student_no": "学号",
    "studentNo": "学号",
    "phone": "联系方式",
    "employee_no": "工号",
    "employeeNo": "工号",
    "initial_password": "初始密码",
    "initialPassword": "初始密码",
    "role": "角色类型",
    "skill_tags": "技能标签",
    "skillTags": "技能标签",
    "old_password": "原密码",
    "oldPassword": "原密码",
    "new_password": "新密码",
    "newPassword": "新密码",
    "confirm_new_password": "确认新密码",
    "confirmNewPassword": "确认新密码",
    "remark": "操作备注",
    "user_id": "用户编号",
    "limit": "查询条数",
}

ERROR_TYPE_MESSAGES = {
    "missing": "不能为空",
    "string_too_short": "长度太短",
    "string_too_long": "长度超出限制",
    "string_pattern_mismatch": "格式不正确",
    "enum": "取值不合法",
    "list_type": "必须是数组",
    "int_parsing": "必须是整数",
    "greater_than_equal": "取值过小",
    "less_than_equal": "取值过大",
}


@app.exception_handler(BusinessException)
async def business_exception_handler(
    _: Request,
    exc: BusinessException,
) -> JSONResponse:
    return JSONResponse(
        status_code=200,
        content={"code": exc.code, "message": exc.message, "data": None},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    message = "请求参数不合法"
    errors = exc.errors()
    if errors:
        first = errors[0]
        location = [
            str(item)
            for item in first.get("loc", [])
            if item not in ("body", "query", "path")
        ]
        field = location[-1] if location else ""
        label = FIELD_NAMES.get(field, field)
        reason = ERROR_TYPE_MESSAGES.get(first.get("type", ""), first.get("msg", "格式不正确"))
        if reason.startswith("Value error, "):
            reason = reason.removeprefix("Value error, ")
        message = f"{label}：{reason}" if label else reason
    return JSONResponse(
        status_code=200,
        content={"code": 400, "message": message, "data": None},
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    _: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    detail = exc.detail if isinstance(exc.detail, str) else "请求失败"
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.status_code, "message": detail, "data": None},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"code": 500, "message": "服务器内部错误，请稍后重试", "data": None},
    )


@app.get("/api/health", tags=["系统"])
def health() -> dict:
    return {
        "code": 200,
        "message": "服务正常",
        "data": {
            "status": "ok",
            "app": settings.app_name,
            "version": settings.app_version,
        },
    }


app.include_router(auth.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(admin.router, prefix="/api")
app.include_router(meta.router, prefix="/api")


frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if frontend_dist.exists() and (frontend_dist / "index.html").exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")
else:

    @app.get("/", include_in_schema=False)
    def root() -> dict:
        return {
            "name": settings.app_name,
            "message": "后端服务已启动",
            "docs": "/docs",
            "health": "/api/health",
        }
