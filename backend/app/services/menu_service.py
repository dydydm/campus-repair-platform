from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Menu, RoleMenu
from app.schemas import MenuOut


def get_menus(db: Session, role_code: str) -> list[MenuOut]:
    stmt = (
        select(Menu)
        .join(RoleMenu, RoleMenu.menu_id == Menu.id)
        .where(RoleMenu.role_code == role_code)
        .order_by(Menu.sort_order, Menu.id)
    )
    menus = db.execute(stmt).scalars().all()
    return [
        MenuOut(
            id=menu.id,
            title=menu.title,
            path=menu.path,
            icon=menu.icon,
            sort_order=menu.sort_order,
            implemented=menu.implemented,
        )
        for menu in menus
    ]
