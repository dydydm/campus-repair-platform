import re
from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel

from app.constants import UserRole


T = TypeVar("T")


class APIModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class ApiResponse(APIModel, Generic[T]):
    code: int = 200
    message: str = "success"
    data: T | None = None


class RegisterRequest(APIModel):
    username: str = Field(min_length=6, max_length=20)
    password: str = Field(min_length=8, max_length=16)
    confirm_password: str = Field(min_length=1)
    name: str = Field(min_length=1, max_length=50)
    role: UserRole = UserRole.STUDENT
    student_no: str | None = Field(default=None, min_length=10, max_length=12)
    employee_no: str | None = Field(default=None, min_length=10, max_length=12)
    phone: str = Field(pattern=r"^1\d{10}$")
    skill_tags: list[str] = Field(default_factory=list)

    @field_validator("username", mode="before")
    @classmethod
    def strip_username(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value

    @field_validator("student_no", "employee_no", mode="before")
    @classmethod
    def strip_optional_code(cls, value: str | None) -> str | None:
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not re.search(r"[A-Za-z]", value) or not re.search(r"\d", value):
            raise ValueError("须为 8-16 位且同时包含字母和数字")
        return value


class LoginRequest(APIModel):
    username: str = Field(min_length=1, max_length=20)
    password: str = Field(min_length=1)

    @field_validator("username", mode="before")
    @classmethod
    def strip_username(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value


class UpdateProfileRequest(APIModel):
    name: str = Field(min_length=1, max_length=50)
    phone: str = Field(pattern=r"^1\d{10}$")


class ChangePasswordRequest(APIModel):
    old_password: str = Field(min_length=1)
    new_password: str = Field(min_length=8, max_length=16)
    confirm_new_password: str = Field(min_length=1)


class AdminCreateRequest(APIModel):
    username: str = Field(min_length=6, max_length=20)
    name: str = Field(min_length=1, max_length=50)
    employee_no: str = Field(min_length=10, max_length=12)
    phone: str = Field(pattern=r"^1\d{10}$")
    initial_password: str = Field(min_length=8, max_length=16)
    role: UserRole
    skill_tags: list[str] = Field(default_factory=list)


class RoleAdjustRequest(APIModel):
    role: UserRole


class DisableRequest(APIModel):
    remark: str | None = Field(default=None, max_length=200)


class UserOut(APIModel):
    id: int
    username: str
    name: str
    student_no: str | None = None
    employee_no: str | None = None
    phone: str
    role: str
    role_code: str
    skill_tags: list[str] = Field(default_factory=list)
    status: str
    status_code: str
    created_at: datetime | None = None


class MenuOut(APIModel):
    id: int
    title: str
    path: str
    icon: str
    sort_order: int
    implemented: bool


class LoginData(APIModel):
    token: str
    role: str
    role_code: str
    menus: list[MenuOut]
    user: UserOut
    expires_in: int


class MeData(APIModel):
    user: UserOut
    role: str
    role_code: str
    menus: list[MenuOut]


class CreatedAccountData(APIModel):
    user_id: int


class OperationLogOut(APIModel):
    id: int
    operator_id: int | None = None
    operator_name: str
    action: str
    target_user_id: int | None = None
    target_username: str | None = None
    detail: str | None = None
    created_at: datetime | None = None


class MetaOptionsOut(APIModel):
    roles: list[str]
    skills: list[str]
    statuses: list[str]
