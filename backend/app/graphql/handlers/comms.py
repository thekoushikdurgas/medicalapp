"""Notifications, support tickets, announcements, and partner enquiries (FR-COM-01..04, FR-PUB-03)."""
from __future__ import annotations

from app.core.context import RequestContext
from app.db import tables as T
from app.graphql.handlers._common import one
from app.graphql.registry import field, operation
from app.services import comms


@operation("notificationsInbox")
async def notifications_inbox(ctx: RequestContext, unreadOnly: bool = False, first: int = 25, after: str | None = None):
    return await comms.list_notifications_inbox(ctx, unread_only=unreadOnly, first=first, after=after)


@operation("markNotificationsRead")
async def mark_notifications_read(ctx: RequestContext, ids: list[str] | None = None, all: bool = False):
    return await comms.mark_notifications_read(ctx, ids=ids, all_items=all)


@operation("helpAndSupportTickets")
async def help_and_support_tickets(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await comms.list_support_tickets(ctx, filter=filter, first=first, after=after)


@operation("createSupportTicket")
async def create_support_ticket(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await comms.create_support_ticket(ctx, input=input)


@operation("announcements")
async def announcements(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await comms.list_announcements(ctx, filter=filter, first=first, after=after)


@operation("upsertAnnouncement")
async def upsert_announcement(ctx: RequestContext, input: dict):
    return await comms.upsert_announcement(ctx, input=input)


@operation("notificationDelivery")
async def notification_delivery(ctx: RequestContext, notificationId: str):
    return await comms.list_notification_deliveries(ctx, notificationId=notificationId)


@operation("updateNotificationPreferences")
async def update_notification_preferences(ctx: RequestContext, preferences: list):
    return await comms.update_notification_preferences(ctx, preferences=preferences)


@operation("replyToTicket")
async def reply_to_ticket(ctx: RequestContext, ticketId: str, body: str, isInternal: bool = False, fileId: str | None = None, idempotencyKey: str = ""):
    return await comms.reply_to_ticket(ctx, ticketId=ticketId, body=body, isInternal=isInternal, fileId=fileId)


@operation("updateSupportTicket")
async def update_support_ticket(ctx: RequestContext, ticketId: str, status: str | None = None, priority: str | None = None, assignedTo: str | None = None):
    return await comms.update_support_ticket(ctx, ticketId=ticketId, status=status, priority=priority, assignedTo=assignedTo)


@operation("registerPushDevice")
async def register_push_device(ctx: RequestContext, platform: str, token: str):
    return await comms.register_push_device(ctx, platform=platform, token=token)


@operation("submitPartnerEnquiry")
async def submit_partner_enquiry(ctx: RequestContext, input: dict):
    return await comms.submit_partner_enquiry(ctx, input=input)


# ------------------------------------------------------------------------------------------------------------------ nested fields
for _type, _fields in {
    "Announcement": (("branch", "branchId", T.branches), ("warehouse", "warehouseId", T.warehouses)),
    "NotificationDelivery": (("notification", "notificationId", T.notifications),),
    "SupportTicketMessage": (("ticket", "ticketId", T.support_tickets), ("file", "fileId", T.files)),
}.items():
    for _name, _col, _table in _fields:
        def _make(col=_col, table=_table):
            async def resolve(source: dict, ctx: RequestContext):
                return await one(ctx, table, source.get(col))
            return resolve
        field(_type, _name)(_make())
