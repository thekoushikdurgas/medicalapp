from enum import StrEnum
from fastapi import HTTPException, status

class Role(StrEnum):
    SUPER_ADMIN = "SUPER_ADMIN"
    ADMIN = "ADMIN"
    WAREHOUSE = "WAREHOUSE"
    DELIVERY = "DELIVERY"
    SHOPKEEPER = "SHOPKEEPER"

def require_roles(user, *roles: Role) -> None:
    if user is None or user.role not in {r.value for r in roles}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

def can_manage_role(actor_role: str, target_role: str) -> bool:
    if actor_role == Role.SUPER_ADMIN.value:
        return target_role in {r.value for r in Role}
    if actor_role == Role.ADMIN.value:
        return target_role in {Role.ADMIN.value, Role.WAREHOUSE.value, Role.DELIVERY.value, Role.SHOPKEEPER.value}
    return False

def can_modify_user(actor_role: str, target_role: str) -> bool:
    if actor_role == Role.SUPER_ADMIN.value:
        return True
    if actor_role == Role.ADMIN.value:
        return target_role != Role.SUPER_ADMIN.value
    return False
