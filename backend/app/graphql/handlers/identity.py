"""Identity module operations (FR-IAM-01, 04..08, 10). Handlers are thin: authorisation happened in the gate, rules live in services."""
from __future__ import annotations

import uuid

from sqlalchemy import select

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.handlers._common import one
from app.graphql.registry import field, operation, to_gql
from app.services import auth, users


def _uuid(value, name: str) -> uuid.UUID:
    try:
        return uuid.UUID(str(value))
    except ValueError as exc:
        raise DomainError("VALIDATION_FAILED", fields=[field_error(name, "INVALID_ID", "Not a valid identifier.")]) from exc


@operation("loginWithCredentials")
async def login_with_credentials(ctx: RequestContext, identifier: str, password: str, deviceLabel: str | None = None):
    if not identifier.strip() or not password:
        raise DomainError("INVALID_CREDENTIALS")
    return await auth.login(ctx, identifier=identifier, password=password, device_label=deviceLabel)


@operation("refreshAccessToken")
async def refresh_access_token(ctx: RequestContext, refreshToken: str):
    return await auth.refresh(ctx, refresh_token=refreshToken)


@operation("activeSessions")
async def active_sessions(ctx: RequestContext):
    return await auth.active_sessions(ctx)


@operation("revokeSession")
async def revoke_session(ctx: RequestContext, sessionId: str):
    return await auth.revoke_session(ctx, _uuid(sessionId, "sessionId"))


@operation("changeMyPassword")
async def change_my_password(ctx: RequestContext, currentPassword: str, newPassword: str):
    return await auth.change_password(ctx, current_password=currentPassword, new_password=newPassword)


@operation("requestPasswordReset")
async def request_password_reset(ctx: RequestContext, identifier: str):
    return await auth.request_password_reset(ctx, identifier=identifier)


@operation("completePasswordReset")
async def complete_password_reset(ctx: RequestContext, token: str, newPassword: str):
    return await auth.complete_password_reset(ctx, token=token, new_password=newPassword)


@operation("permissionCatalogue")
async def permission_catalogue(ctx: RequestContext):
    return await users.permission_catalogue(ctx)


@operation("scopePolicy")
async def scope_policy(ctx: RequestContext):
    return await users.scope_policy(ctx)


@operation("users")
async def list_users(ctx: RequestContext, filter=None, first=25, after=None):
    return await users.list_users(ctx, filter=filter, first=first, after=after)


@operation("warehouses")
async def warehouses(ctx: RequestContext, filter=None, first=25, after=None):
    return await users.list_warehouses(ctx, filter=filter, first=first, after=after)


@operation("createUser")
async def create_user(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await users.create_user(ctx, input=input)


@operation("updateUser")
async def update_user(ctx: RequestContext, id: str, input: dict):
    return await users.update_user(ctx, id=_uuid(id, "id"), input=input)


@operation("deactivateUser")
async def deactivate_user(ctx: RequestContext, id: str, reason: str):
    return await users.deactivate_user(ctx, id=_uuid(id, "id"), reason=reason)


@operation("assignUserScope")
async def assign_user_scope(ctx: RequestContext, userId: str, scopes: list):
    return await users.assign_user_scope(ctx, user_id=_uuid(userId, "userId"), scopes=scopes)


@operation("updateMyProfile")
async def update_my_profile(ctx: RequestContext, input: dict):
    return await users.update_my_profile(ctx, input=input)


@operation("rolesWithPermissions")
async def roles_with_permissions(ctx: RequestContext):
    return await users.roles_with_permissions(ctx)


@operation("updateRolePermissions")
async def update_role_permissions(ctx: RequestContext, roleId: str, grants: list[dict], reason: str):
    return await users.update_role_permissions(ctx, role_id=_uuid(roleId, "roleId"), grants=grants, reason=reason)


@operation("shopTeamMembers")
async def shop_team_members(ctx: RequestContext):
    return await users.shop_team_members(ctx)


@operation("inviteShopMember")
async def invite_shop_member(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await users.invite_shop_member(ctx, input=input)


@operation("removeShopMember")
async def remove_shop_member(ctx: RequestContext, userId: str):
    return await users.remove_shop_member(ctx, user_id=_uuid(userId, "userId"))


@operation("updateMyPreferences")
async def update_my_preferences(ctx: RequestContext, theme: str | None = None, settings=None):
    return await users.update_my_preferences(ctx, theme=theme, settings=settings)


@field("User", "roleCode")
async def user_role_code(source: dict, ctx: RequestContext):
    if source.get("roleCode"):
        return source["roleCode"]
    role = source.get("role")
    if isinstance(role, dict) and role.get("code"):
        return role["code"]
    role_id = source.get("roleId")
    if role_id is None:
        return None
    role_row = await one(ctx, T.roles, role_id)
    return role_row.get("code") if role_row else None


@field("ShopMember", "shop")
async def shop_member_shop(source: dict, ctx: RequestContext):
    return await one(ctx, T.shops, source.get("shopId"))


@field("ShopMember", "user")
async def shop_member_user(source: dict, ctx: RequestContext):
    uid = source.get("userId")
    if uid is None:
        return None
    async with ctx.db.transaction() as conn:
        row = (await conn.execute(select(T.users).where(T.users.c.id == uuid.UUID(str(uid))))).mappings().first()
    return to_gql(row, drop=("password_hash",)) if row else None


@field("UserPreferences", "user")
async def user_preferences_user(source: dict, ctx: RequestContext):
    uid = source.get("userId")
    if uid is None:
        return None
    async with ctx.db.transaction() as conn:
        row = (await conn.execute(select(T.users).where(T.users.c.id == uuid.UUID(str(uid))))).mappings().first()
    return to_gql(row, drop=("password_hash",)) if row else None


@field("Warehouse", "zones")
async def warehouse_zones(source: dict, ctx: RequestContext):
    from sqlalchemy import select

    from app.db import tables as T
    from app.graphql.registry import to_gql
    conn = ctx.conn
    if conn is None:
        async with ctx.db.transaction() as c:
            rows = (await c.execute(select(T.warehouse_zones).where(T.warehouse_zones.c.warehouse_id == uuid.UUID(str(source["id"]))).order_by(T.warehouse_zones.c.code))).mappings().all()
    else:
        rows = (await conn.execute(select(T.warehouse_zones).where(T.warehouse_zones.c.warehouse_id == uuid.UUID(str(source["id"]))).order_by(T.warehouse_zones.c.code))).mappings().all()
    return [to_gql(r) for r in rows]
