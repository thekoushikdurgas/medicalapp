from enum import StrEnum
from uuid import UUID


class Role(StrEnum):
    SUPER_ADMIN = "SUPER_ADMIN"
    ADMIN = "ADMIN"
    WAREHOUSE = "WAREHOUSE"
    DELIVERY = "DELIVERY"
    SHOPKEEPER = "SHOPKEEPER"
    SUPPLIER = "SUPPLIER"


INTERNAL_STAFF_ROLES = {
    Role.SUPER_ADMIN.value,
    Role.ADMIN.value,
    Role.WAREHOUSE.value,
    Role.DELIVERY.value,
}


class PermissionDeniedError(Exception):
    """Raised when an actor lacks role or object-level permission."""

    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(message)
        self.message = message


def _role_value(user) -> str | None:
    if user is None:
        return None
    role = getattr(user, "role", None)
    return role.value if hasattr(role, "value") else str(role) if role is not None else None


def is_staff(user) -> bool:
    return _role_value(user) in INTERNAL_STAFF_ROLES


def require_roles(user, *roles: Role) -> None:
    role_val = _role_value(user)
    if user is None or role_val not in {r.value for r in roles}:
        raise PermissionDeniedError("Insufficient permissions")


def can_manage_role(actor_role: str, target_role: str) -> bool:
    if actor_role == Role.SUPER_ADMIN.value:
        return target_role in {r.value for r in Role}
    if actor_role == Role.ADMIN.value:
        return target_role in {
            Role.ADMIN.value,
            Role.WAREHOUSE.value,
            Role.DELIVERY.value,
            Role.SHOPKEEPER.value,
            Role.SUPPLIER.value,
        }
    return False


def can_modify_user(actor_role: str, target_role: str) -> bool:
    if actor_role == Role.SUPER_ADMIN.value:
        return True
    if actor_role == Role.ADMIN.value:
        return target_role != Role.SUPER_ADMIN.value
    return False


def require_chemist_access(user, chemist_user_id: UUID) -> None:
    """Allow staff or the owning shopkeeper/chemist."""
    role_val = _role_value(user)
    if role_val in INTERNAL_STAFF_ROLES:
        return
    if role_val == Role.SHOPKEEPER.value and getattr(user, "id", None) == chemist_user_id:
        return
    raise PermissionDeniedError("Access denied for this chemist resource")


def require_supplier_access(user, supplier_id: UUID, user_supplier_ids: set[UUID] | None = None) -> None:
    """Allow procurement/admin staff or a supplier user belonging to supplier_id."""
    role_val = _role_value(user)
    if role_val in {Role.SUPER_ADMIN.value, Role.ADMIN.value, Role.WAREHOUSE.value}:
        return
    if role_val == Role.SUPPLIER.value and user_supplier_ids and supplier_id in user_supplier_ids:
        return
    raise PermissionDeniedError("Access denied for this supplier tenant")


def require_delivery_access(user, assigned_delivery_user_id: UUID | None) -> None:
    """Allow admin/warehouse staff or the assigned delivery agent."""
    role_val = _role_value(user)
    if role_val in {Role.SUPER_ADMIN.value, Role.ADMIN.value, Role.WAREHOUSE.value}:
        return
    if (
        role_val == Role.DELIVERY.value
        and assigned_delivery_user_id is not None
        and getattr(user, "id", None) == assigned_delivery_user_id
    ):
        return
    raise PermissionDeniedError("Access denied for this delivery assignment")
