from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.constants import (
    SKILL_TAGS,
    AccountStatus,
    UserRole,
    role_label,
)
from app.deps import AuthContext
from app.exceptions import BusinessException
from app.models import AuthSession, OperationLog, User
from app.schemas import (
    AdminCreateRequest,
    OperationLogOut,
    RoleAdjustRequest,
    UserOut,
)
from app.security import hash_password
from app.services.user_service import user_to_out
from app.utils import join_skill_tags


def list_users(db: Session) -> list[UserOut]:
    users = db.execute(select(User).order_by(User.id.asc())).scalars().all()
    return [user_to_out(user) for user in users]


def _write_log(
    db: Session,
    operator: User,
    action: str,
    target: User | None = None,
    detail: str | None = None,
) -> None:
    db.add(
        OperationLog(
            operator_id=operator.id,
            operator_name=operator.name,
            action=action,
            target_user_id=target.id if target else None,
            target_username=target.username if target else None,
            detail=detail,
        )
    )


def create_account(
    db: Session,
    operator: User,
    payload: AdminCreateRequest,
) -> User:
    if payload.role not in (UserRole.WORKER, UserRole.ADMIN):
        raise BusinessException("角色类型无效，只能创建维修人员或管理员账号")

    if db.scalar(select(User.id).where(User.username == payload.username)) is not None:
        raise BusinessException("用户名已存在，创建失败")

    skills: list[str] = []
    if payload.role == UserRole.WORKER:
        for tag in payload.skill_tags:
            if tag not in SKILL_TAGS:
                raise BusinessException("技能标签包含无效值")
            if tag not in skills:
                skills.append(tag)
        if not skills:
            raise BusinessException("维修人员须填写技能标签")

    user = User(
        username=payload.username,
        password_hash=hash_password(payload.initial_password),
        name=payload.name,
        student_no=None,
        employee_no=payload.employee_no,
        phone=payload.phone,
        role=payload.role.name,
        skill_tags=join_skill_tags(skills),
        status=AccountStatus.ACTIVE.name,
    )
    db.add(user)
    db.flush()

    # 菜单和接口权限按角色动态关联，角色即决定初始化结果。
    _write_log(
        db,
        operator,
        "新增账号",
        user,
        f"角色：{role_label(user.role)}",
    )
    db.commit()
    db.refresh(user)
    return user


def disable_account(
    db: Session,
    operator: User,
    target_id: int,
    remark: str | None,
) -> None:
    if target_id == operator.id:
        raise BusinessException("不能对本人执行该操作")

    target = db.get(User, target_id)
    if target is None:
        raise BusinessException("用户不存在")

    target.status = AccountStatus.DISABLED.name
    db.execute(delete(AuthSession).where(AuthSession.user_id == target.id))
    note = (remark or "").strip() or None
    detail = f"操作备注：{note}" if note else None
    _write_log(db, operator, "禁用账号", target, detail)
    db.commit()


def enable_account(db: Session, operator: User, target_id: int) -> None:
    target = db.get(User, target_id)
    if target is None:
        raise BusinessException("用户不存在")

    if target.status == AccountStatus.ACTIVE.name:
        raise BusinessException("账号状态正常，无需启用")

    target.status = AccountStatus.ACTIVE.name
    _write_log(db, operator, "启用账号", target, None)
    db.commit()


def adjust_role(
    db: Session,
    operator: User,
    target_id: int,
    payload: RoleAdjustRequest,
) -> None:
    target = db.get(User, target_id)
    if target is None:
        raise BusinessException("用户不存在")

    old_role = target.role
    target.role = payload.role.name
    _write_log(
        db,
        operator,
        "角色调整",
        target,
        f"{role_label(old_role)} → {role_label(target.role)}",
    )
    db.commit()


def list_logs(db: Session, limit: int = 10) -> list[OperationLogOut]:
    logs = db.execute(
        select(OperationLog)
        .order_by(OperationLog.id.desc())
        .limit(limit)
    ).scalars().all()
    return [
        OperationLogOut(
            id=log.id,
            operator_id=log.operator_id,
            operator_name=log.operator_name,
            action=log.action,
            target_user_id=log.target_user_id,
            target_username=log.target_username,
            detail=log.detail,
            created_at=log.created_at,
        )
        for log in logs
    ]
