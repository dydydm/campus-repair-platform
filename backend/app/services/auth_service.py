from datetime import datetime, timedelta
from uuid import uuid4

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.config import settings
from app.constants import SKILL_TAGS, AccountStatus, UserRole, role_label
from app.deps import AuthContext
from app.exceptions import BusinessException
from app.models import AuthSession, User
from app.schemas import LoginData, LoginRequest, MeData, RegisterRequest
from app.security import create_access_token, hash_password, verify_password
from app.services.menu_service import get_menus
from app.services.user_service import user_to_out
from app.utils import join_skill_tags


def register(db: Session, payload: RegisterRequest) -> None:
    if payload.password != payload.confirm_password:
        raise BusinessException("两次输入的密码不一致")

    if payload.role not in (UserRole.STUDENT, UserRole.WORKER):
        raise BusinessException("身份类型无效")

    if db.scalar(select(User.id).where(User.username == payload.username)) is not None:
        raise BusinessException("用户名已存在，注册失败")

    if payload.role == UserRole.STUDENT:
        if not payload.student_no:
            raise BusinessException("学生须填写学号")
        if db.scalar(
            select(User.id).where(User.student_no == payload.student_no)
        ) is not None:
            raise BusinessException("学号已存在，注册失败")

        student_no = payload.student_no
        employee_no = None
        skill_tags = None
    else:
        if not payload.employee_no:
            raise BusinessException("维修人员须填写工号")

        skills: list[str] = []
        for tag in payload.skill_tags:
            if tag not in SKILL_TAGS:
                raise BusinessException("技能标签包含无效值")
            if tag not in skills:
                skills.append(tag)
        if not skills:
            raise BusinessException("维修人员须填写技能标签")

        student_no = None
        employee_no = payload.employee_no
        skill_tags = join_skill_tags(skills)

    user = User(
        username=payload.username,
        password_hash=hash_password(payload.password),
        name=payload.name,
        student_no=student_no,
        employee_no=employee_no,
        phone=payload.phone,
        role=payload.role.name,
        skill_tags=skill_tags,
        status=AccountStatus.ACTIVE.name,
    )
    db.add(user)
    db.commit()


def login(db: Session, payload: LoginRequest) -> LoginData:
    user = db.scalar(select(User).where(User.username == payload.username))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise BusinessException("用户名或密码错误")

    if user.status != AccountStatus.ACTIVE.name:
        raise BusinessException("账号已禁用")

    db.execute(delete(AuthSession).where(AuthSession.expires_at < datetime.now()))

    session_id = uuid4().hex
    expires_at = datetime.now() + timedelta(minutes=settings.jwt_expire_minutes)
    db.add(
        AuthSession(
            id=session_id,
            user_id=user.id,
            expires_at=expires_at,
        )
    )
    token = create_access_token(user.id, user.role, session_id)
    db.commit()

    menus = get_menus(db, user.role)
    return LoginData(
        token=token,
        role=role_label(user.role),
        role_code=user.role,
        menus=menus,
        user=user_to_out(user),
        expires_in=settings.jwt_expire_minutes * 60,
    )


def get_me(db: Session, context: AuthContext) -> MeData:
    return MeData(
        user=user_to_out(context.user),
        role=role_label(context.user.role),
        role_code=context.user.role,
        menus=get_menus(db, context.user.role),
    )


def logout(db: Session, context: AuthContext) -> None:
    session = db.get(AuthSession, context.session_id)
    if session is not None:
        db.delete(session)
        db.commit()
