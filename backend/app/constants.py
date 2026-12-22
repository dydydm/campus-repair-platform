from enum import Enum


class UserRole(str, Enum):
    """角色值使用中文标签，写入数据库时使用成员名作为角色编码。"""

    STUDENT = "学生"
    WORKER = "维修人员"
    ADMIN = "管理员"


class AccountStatus(str, Enum):
    ACTIVE = "正常"
    DISABLED = "禁用"


SKILL_TAGS = ["网络设备", "电脑", "投影", "打印机", "水电设施"]

ROLE_LABELS = {role.name: role.value for role in UserRole}
STATUS_LABELS = {status.name: status.value for status in AccountStatus}


def role_label(code: str) -> str:
    return ROLE_LABELS.get(code, code)


def status_label(code: str) -> str:
    return STATUS_LABELS.get(code, code)
