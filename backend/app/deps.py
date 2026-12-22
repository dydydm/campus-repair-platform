from dataclasses import dataclass
from datetime import datetime

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.constants import AccountStatus, UserRole
from app.database import get_db
from app.models import AuthSession, User
from app.security import decode_access_token


bearer_scheme = HTTPBearer(auto_error=False)


@dataclass
class AuthContext:
    user: User
    session_id: str


def get_current_context(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> AuthContext:
    if credentials is None:
        raise HTTPException(status_code=401, detail="未登录或登录已过期")

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload.get("sub"))
        session_id = str(payload.get("sid") or "")
        if not session_id:
            raise ValueError("缺少会话编号")
    except (jwt.PyJWTError, ValueError, TypeError):
        raise HTTPException(status_code=401, detail="登录已失效，请重新登录") from None

    session = db.get(AuthSession, session_id)
    now = datetime.now()
    if session is None or session.user_id != user_id or session.expires_at <= now:
        if session is not None and session.expires_at <= now:
            db.delete(session)
            db.commit()
        raise HTTPException(status_code=401, detail="登录已失效，请重新登录")

    user = db.get(User, user_id)
    if user is None or user.status != AccountStatus.ACTIVE.name:
        raise HTTPException(status_code=401, detail="账号不可用，请联系管理员")

    return AuthContext(user=user, session_id=session_id)


def require_admin(
    context: AuthContext = Depends(get_current_context),
) -> AuthContext:
    if context.user.role != UserRole.ADMIN.name:
        raise HTTPException(status_code=403, detail="无权执行该操作")
    return context
