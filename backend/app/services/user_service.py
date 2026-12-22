from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.constants import AccountStatus, UserRole, role_label, status_label
from app.exceptions import BusinessException
from app.models import AuthSession, User
from app.schemas import ChangePasswordRequest, UpdateProfileRequest, UserOut
from app.security import hash_password, verify_password
from app.utils import split_skill_tags


def user_to_out(user: User) -> UserOut:
    return UserOut(
        id=user.id,
        username=user.username,
        name=user.name,
        student_no=user.student_no,
        employee_no=user.employee_no,
        phone=user.phone,
        role=role_label(user.role),
        role_code=user.role,
        skill_tags=split_skill_tags(user.skill_tags),
        status=status_label(user.status),
        status_code=user.status,
        created_at=user.created_at,
    )


def update_profile(
    db: Session,
    user_id: int,
    payload: UpdateProfileRequest,
) -> None:
    user = db.get(User, user_id)
    if user is None:
        raise BusinessException("用户不存在")
    user.name = payload.name
    user.phone = payload.phone
    db.commit()
    db.refresh(user)


def change_password(
    db: Session,
    user_id: int,
    payload: ChangePasswordRequest,
) -> None:
    user = db.get(User, user_id)
    if user is None:
        raise BusinessException("用户不存在")

    if not verify_password(payload.old_password, user.password_hash):
        raise BusinessException("原密码错误")

    if payload.new_password != payload.confirm_new_password:
        raise BusinessException("两次输入的新密码不一致")

    user.password_hash = hash_password(payload.new_password)
    db.execute(delete(AuthSession).where(AuthSession.user_id == user_id))
    db.commit()
