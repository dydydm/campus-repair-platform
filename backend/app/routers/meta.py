from fastapi import APIRouter

from app.constants import SKILL_TAGS, AccountStatus, UserRole
from app.schemas import ApiResponse, MetaOptionsOut


router = APIRouter(prefix="/meta", tags=["元数据"])


@router.get("/options", response_model=ApiResponse[MetaOptionsOut])
def get_options() -> ApiResponse[MetaOptionsOut]:
    return ApiResponse(
        message="查询成功",
        data=MetaOptionsOut(
            roles=[role.value for role in UserRole],
            skills=SKILL_TAGS,
            statuses=[status.value for status in AccountStatus],
        ),
    )
