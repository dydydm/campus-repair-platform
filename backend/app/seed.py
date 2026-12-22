from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.config import settings
from app.constants import AccountStatus, UserRole
from app.database import Base, SessionLocal, engine
from app.models import Menu, RoleMenu, User
from app.security import hash_password


MENUS = [
    {"id": 1, "title": "工作台", "path": "/dashboard", "icon": "HomeFilled", "sort_order": 1, "implemented": True},
    {"id": 2, "title": "账号管理", "path": "/admin/users", "icon": "UserFilled", "sort_order": 2, "implemented": True},
    {"id": 3, "title": "设备台账", "path": "/devices", "icon": "Monitor", "sort_order": 3, "implemented": False},
    {"id": 4, "title": "工单管理", "path": "/orders", "icon": "Tickets", "sort_order": 4, "implemented": False},
    {"id": 5, "title": "维修知识库", "path": "/knowledge", "icon": "Collection", "sort_order": 5, "implemented": False},
    {"id": 6, "title": "统计报表", "path": "/reports", "icon": "DataAnalysis", "sort_order": 6, "implemented": False},
    {"id": 7, "title": "消息通知", "path": "/messages", "icon": "Bell", "sort_order": 7, "implemented": False},
    {"id": 8, "title": "个人中心", "path": "/profile", "icon": "User", "sort_order": 8, "implemented": True},
    {"id": 9, "title": "修改密码", "path": "/password", "icon": "Lock", "sort_order": 9, "implemented": True},
    {"id": 10, "title": "我要报修", "path": "/repair", "icon": "EditPen", "sort_order": 3, "implemented": False},
    {"id": 11, "title": "我的报修", "path": "/my-orders", "icon": "Tickets", "sort_order": 4, "implemented": False},
    {"id": 12, "title": "待办工单", "path": "/worker/orders", "icon": "List", "sort_order": 3, "implemented": False},
]

ROLE_MENUS = {
    UserRole.STUDENT.name: [1, 10, 11, 7, 8, 9],
    UserRole.WORKER.name: [1, 12, 4, 5, 7, 8, 9],
    UserRole.ADMIN.name: [1, 2, 3, 4, 5, 6, 7, 8, 9],
}

DEMO_USERS = [
    {
        "username": "admin01",
        "password": "admin123",
        "name": "系统管理员",
        "employee_no": "1000000001",
        "phone": "13800000000",
        "role": UserRole.ADMIN.name,
        "skill_tags": None,
    },
    {
        "username": "worker01",
        "password": "worker123",
        "name": "维修师傅",
        "employee_no": "1000000002",
        "phone": "13800000002",
        "role": UserRole.WORKER.name,
        "skill_tags": "网络设备,电脑,投影,打印机,水电设施",
    },
    {
        "username": "student01",
        "password": "student123",
        "name": "张同学",
        "student_no": "2024000001",
        "phone": "13800000001",
        "role": UserRole.STUDENT.name,
        "skill_tags": None,
    },
]


def _seed_menus(db: Session) -> None:
    for item in MENUS:
        menu = db.get(Menu, item["id"])
        if menu is None:
            db.add(Menu(**item))
        else:
            for key, value in item.items():
                setattr(menu, key, value)
    db.flush()

    db.execute(delete(RoleMenu))
    for role_code, menu_ids in ROLE_MENUS.items():
        for menu_id in menu_ids:
            db.add(RoleMenu(role_code=role_code, menu_id=menu_id))
    db.commit()


def _seed_demo_users(db: Session) -> None:
    for item in DEMO_USERS:
        exists = db.scalar(select(User.id).where(User.username == item["username"]))
        if exists is not None:
            continue
        db.add(
            User(
                username=item["username"],
                password_hash=hash_password(item["password"]),
                name=item["name"],
                student_no=item.get("student_no"),
                employee_no=item.get("employee_no"),
                phone=item["phone"],
                role=item["role"],
                skill_tags=item["skill_tags"],
                status=AccountStatus.ACTIVE.name,
            )
        )
    db.commit()


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        _seed_menus(db)
        if settings.seed_demo:
            _seed_demo_users(db)
