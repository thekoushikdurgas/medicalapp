from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.permissions import (
    PermissionDeniedError,
    Role,
    can_manage_role,
    can_modify_user,
    require_chemist_access,
    require_delivery_access,
    require_roles,
    require_supplier_access,
)


def _user(role: Role, user_id=None):
    return SimpleNamespace(id=user_id or uuid4(), role=role)


def test_role_hierarchy_and_escalation_guards():
    assert can_manage_role(Role.SUPER_ADMIN.value, Role.SUPER_ADMIN.value) is True
    assert can_manage_role(Role.SUPER_ADMIN.value, Role.SUPPLIER.value) is True
    assert can_manage_role(Role.ADMIN.value, Role.SUPER_ADMIN.value) is False
    assert can_manage_role(Role.ADMIN.value, Role.WAREHOUSE.value) is True
    assert can_manage_role(Role.ADMIN.value, Role.SUPPLIER.value) is True
    assert can_modify_user(Role.ADMIN.value, Role.SUPER_ADMIN.value) is False
    assert can_modify_user(Role.WAREHOUSE.value, Role.SHOPKEEPER.value) is False


def test_require_roles_denies_unauthorized():
    shopkeeper = _user(Role.SHOPKEEPER)
    with pytest.raises(PermissionDeniedError):
        require_roles(shopkeeper, Role.ADMIN, Role.SUPER_ADMIN)
    with pytest.raises(PermissionDeniedError):
        require_roles(None, Role.SHOPKEEPER)


def test_cross_chemist_access_denied():
    chemist_a = _user(Role.SHOPKEEPER)
    chemist_b_id = uuid4()
    require_chemist_access(chemist_a, chemist_a.id)
    with pytest.raises(PermissionDeniedError):
        require_chemist_access(chemist_a, chemist_b_id)

    staff = _user(Role.WAREHOUSE)
    require_chemist_access(staff, chemist_b_id)


def test_cross_supplier_tenant_access_denied():
    supplier_a_id = uuid4()
    supplier_b_id = uuid4()
    supplier_user = _user(Role.SUPPLIER)

    require_supplier_access(supplier_user, supplier_a_id, {supplier_a_id})
    with pytest.raises(PermissionDeniedError):
        require_supplier_access(supplier_user, supplier_b_id, {supplier_a_id})

    chemist = _user(Role.SHOPKEEPER)
    with pytest.raises(PermissionDeniedError):
        require_supplier_access(chemist, supplier_a_id, {supplier_a_id})

    admin = _user(Role.ADMIN)
    require_supplier_access(admin, supplier_b_id)


def test_delivery_object_level_access():
    agent_a = _user(Role.DELIVERY)
    agent_b_id = uuid4()

    require_delivery_access(agent_a, agent_a.id)
    with pytest.raises(PermissionDeniedError):
        require_delivery_access(agent_a, agent_b_id)
    with pytest.raises(PermissionDeniedError):
        require_delivery_access(agent_a, None)

    warehouse = _user(Role.WAREHOUSE)
    require_delivery_access(warehouse, agent_b_id)


class _FakeScalarResult:
    def __init__(self, value):
        self._value = value

    def scalar_one_or_none(self):
        return self._value


class _FakeAsyncSession:
    def __init__(self, results):
        self._results = list(results)
        self.added = []
        self.executed = []
        self.committed = 0

    def add(self, obj):
        self.added.append(obj)

    async def flush(self):
        return None

    async def commit(self):
        self.committed += 1

    async def rollback(self):
        return None

    async def execute(self, stmt):
        self.executed.append(stmt)
        if not self._results:
            return _FakeScalarResult(None)
        return _FakeScalarResult(self._results.pop(0))


@pytest.mark.asyncio
async def test_create_managed_user_escalation_and_supplier_rejection():
    from app.db.models import UserRole
    from app.services.auth_service import AuthError, create_managed_user

    admin = _user(UserRole.ADMIN)
    shopkeeper = _user(UserRole.SHOPKEEPER)
    db = _FakeAsyncSession([])

    # Unauthorized role cannot create users
    with pytest.raises(PermissionDeniedError):
        await create_managed_user(
            db,
            actor=shopkeeper,
            full_name="Test User",
            phone="9876543210",
            password="StrongPharmacyPass#2026",
            role="WAREHOUSE",
        )

    # ADMIN cannot create SUPER_ADMIN
    with pytest.raises(PermissionDeniedError):
        await create_managed_user(
            db,
            actor=admin,
            full_name="Escalate User",
            phone="9876543210",
            password="StrongPharmacyPass#2026",
            role="SUPER_ADMIN",
        )

    # SUPPLIER cannot be created as internal User
    with pytest.raises(AuthError) as exc_info:
        await create_managed_user(
            db,
            actor=admin,
            full_name="Supplier User",
            phone="9876543210",
            password="StrongPharmacyPass#2026",
            role="SUPPLIER",
        )
    assert exc_info.value.code == "VALIDATION_ERROR"


@pytest.mark.asyncio
async def test_update_user_role_revokes_sessions():
    from app.db.models import UserRole
    from app.services.auth_service import update_user_role

    super_admin = _user(UserRole.SUPER_ADMIN)
    target = _user(UserRole.WAREHOUSE)
    db = _FakeAsyncSession([target])

    updated = await update_user_role(
        db,
        actor=super_admin,
        target_user_id=target.id,
        new_role="ADMIN",
    )
    assert updated.role == UserRole.ADMIN
    assert len(db.executed) == 2  # select(User) + update(UserSession)
    assert db.committed == 1
