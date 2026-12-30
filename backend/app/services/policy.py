"""Central authorisation policy (NFR-SEC-02): permission AND scope AND ownership, deny by default, enforced on the server only.

Role grants for each operation come from the approved operation catalogue (app/graphql/manifest.py, generated). Scope is resolved
from the database on every request, never from token claims, so revocation and scope changes apply immediately (ADR-0112).
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Iterable

from sqlalchemy import and_, false, select
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.errors import DomainError
from app.db import tables as T
from app.graphql.manifest import OPERATIONS

ROLES = ("SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER")


@dataclass(frozen=True)
class Principal:
    user_id: uuid.UUID
    role: str
    session_id: uuid.UUID
    display_name: str
    # None means ALL warehouses (SUPER_ADMIN). An empty set means no warehouse access at all.
    warehouse_ids: frozenset[uuid.UUID] | None
    branch_ids: frozenset[uuid.UUID] = frozenset()
    shop_ids: frozenset[uuid.UUID] = frozenset()
    permissions: dict[str, str] = field(default_factory=dict)  # permission code -> scope rule

    @property
    def shop_id(self) -> uuid.UUID | None:
        return next(iter(sorted(self.shop_ids, key=str)), None)

    # ---- scope checks -------------------------------------------------------------------------------------------------
    def can_see_warehouse(self, warehouse_id: uuid.UUID | None) -> bool:
        if warehouse_id is None:
            return self.warehouse_ids is None
        return self.warehouse_ids is None or warehouse_id in self.warehouse_ids

    def can_see_shop(self, shop_id: uuid.UUID) -> bool:
        if self.role in ("SUPER_ADMIN",):
            return True
        return shop_id in self.shop_ids


def role_scope_rule(principal: Principal, operation: str) -> str:
    """The scope rule the catalogue assigns to this role for this operation."""
    return OPERATIONS[operation]["role_scope"].get(principal.role, "")


def authorize_operation(principal: Principal | None, operation: str) -> None:
    """Deny by default. Public operations need no principal; every other operation needs a principal whose role is granted."""
    meta = OPERATIONS.get(operation)
    if meta is None:
        raise DomainError("FORBIDDEN")
    if meta["public"]:
        return
    if principal is None:
        raise DomainError("UNAUTHENTICATED")
    if principal.role not in meta["roles"]:
        raise DomainError("FORBIDDEN")


def require_warehouse(principal: Principal, warehouse_id: uuid.UUID, *, read: bool = False) -> None:
    """Writes outside scope raise SCOPE_VIOLATION; reads of invisible records raise NOT_FOUND (error-model rules)."""
    if not principal.can_see_warehouse(warehouse_id):
        raise DomainError("NOT_FOUND" if read else "SCOPE_VIOLATION")


def require_warehouses(principal: Principal, warehouse_ids: Iterable[uuid.UUID]) -> None:
    for w in warehouse_ids:
        require_warehouse(principal, w)


def warehouse_filter(principal: Principal, column):
    """SQL predicate restricting rows to the caller's warehouses. SUPER_ADMIN gets no restriction; empty scope matches nothing."""
    if principal.warehouse_ids is None:
        return None
    return column.in_(list(principal.warehouse_ids)) if principal.warehouse_ids else false()


async def effective_scope(conn: AsyncConnection, user_id: uuid.UUID) -> tuple[frozenset[uuid.UUID], frozenset[uuid.UUID]]:
    """(warehouse ids, branch ids) a staff user can act on: direct warehouse assignments plus active warehouses of assigned branches."""
    scopes = (await conn.execute(
        select(T.user_scope_assignments.c.scope_type, T.user_scope_assignments.c.branch_id, T.user_scope_assignments.c.warehouse_id)
        .where(and_(T.user_scope_assignments.c.user_id == user_id, T.user_scope_assignments.c.is_active.is_(True)))
    )).mappings().all()
    wh: set[uuid.UUID] = {s["warehouse_id"] for s in scopes if s["scope_type"] == "WAREHOUSE"}
    branches = {s["branch_id"] for s in scopes if s["scope_type"] == "BRANCH"}
    if branches:
        wh |= set((await conn.execute(
            select(T.warehouses.c.id).where(and_(T.warehouses.c.branch_id.in_(list(branches)), T.warehouses.c.status == "ACTIVE"))
        )).scalars().all())
    return frozenset(wh), frozenset(branches)


async def load_principal(conn: AsyncConnection, *, user_id: uuid.UUID, session_id: uuid.UUID, now: datetime | None = None) -> Principal:
    """Build the principal from the database, refusing revoked sessions and inactive users immediately."""
    now = now or datetime.now(timezone.utc)
    row = (await conn.execute(
        select(T.user_sessions.c.status, T.user_sessions.c.expires_at, T.users.c.id, T.users.c.status.label("user_status"), T.users.c.display_name,
               T.roles.c.code.label("role"), T.users.c.role_id)
        .select_from(T.user_sessions.join(T.users, T.users.c.id == T.user_sessions.c.user_id).join(T.roles, T.roles.c.id == T.users.c.role_id))
        .where(and_(T.user_sessions.c.id == session_id, T.user_sessions.c.user_id == user_id))
    )).mappings().first()
    if row is None or row["status"] != "ACTIVE" or row["expires_at"] <= now:
        raise DomainError("SESSION_REVOKED")
    if row["user_status"] != "ACTIVE":
        raise DomainError("ACCOUNT_SUSPENDED")
    role = row["role"]

    warehouse_ids: frozenset[uuid.UUID] | None
    branch_ids: set[uuid.UUID] = set()
    if role == "SUPER_ADMIN":
        warehouse_ids = None
    else:
        wh, branches = await effective_scope(conn, user_id)
        branch_ids = set(branches)
        if role == "SHOPKEEPER":
            wh, branch_ids = frozenset(), set()  # shop users never carry staff scope; their data boundary is the shop
        warehouse_ids = wh

    shop_ids: frozenset[uuid.UUID] = frozenset()
    if role == "SHOPKEEPER":
        shop_ids = frozenset((await conn.execute(
            select(T.shop_members.c.shop_id).where(and_(T.shop_members.c.user_id == user_id, T.shop_members.c.status == "ACTIVE"))
        )).scalars().all())

    perms = {r[0]: r[1] for r in (await conn.execute(
        select(T.permissions.c.code, T.role_permissions.c.scope_rule)
        .select_from(T.role_permissions.join(T.permissions, T.permissions.c.id == T.role_permissions.c.permission_id))
        .where(T.role_permissions.c.role_id == row["role_id"])
    )).all()}
    return Principal(user_id=user_id, role=role, session_id=session_id, display_name=row["display_name"], warehouse_ids=warehouse_ids,
                     branch_ids=frozenset(branch_ids), shop_ids=shop_ids, permissions=perms)
