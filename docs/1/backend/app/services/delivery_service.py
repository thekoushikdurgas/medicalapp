from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import Role, require_delivery_access, require_roles
from app.db.models import DeliveryAssignment, DeliveryStatus, PodEvidenceType, ProofOfDelivery
from app.services.auth_service import record_audit_event


class DeliveryError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def _actor_role(actor) -> str | None:
    if actor is None:
        return None
    role = getattr(actor, "role", None)
    return role.value if hasattr(role, "value") else (str(role) if role is not None else None)


async def list_my_deliveries(db: AsyncSession, *, actor) -> list[DeliveryAssignment]:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE, Role.DELIVERY)
    stmt = select(DeliveryAssignment).order_by(DeliveryAssignment.assigned_at.desc())
    if _actor_role(actor) == Role.DELIVERY.value:
        stmt = stmt.where(DeliveryAssignment.delivery_boy_id == actor.id)
    return list((await db.execute(stmt)).scalars().all())


async def assign_delivery(
    db: AsyncSession,
    *,
    actor,
    order_id: UUID,
    delivery_boy_id: UUID,
    challan_id: UUID | None = None,
    run_sequence: int | None = None,
    delivery_notes: str | None = None,
    ip_address: str | None = None,
) -> DeliveryAssignment:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    assignment = DeliveryAssignment(
        order_id=order_id,
        challan_id=challan_id,
        delivery_boy_id=delivery_boy_id,
        assigned_by=actor.id,
        run_sequence=run_sequence,
        delivery_notes=delivery_notes,
        status=DeliveryStatus.ASSIGNED,
    )
    db.add(assignment)
    await db.flush()
    await record_audit_event(
        db,
        action="delivery.assigned",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="delivery_assignment",
        entity_id=str(assignment.id),
        metadata={"order_id": str(order_id), "delivery_boy_id": str(delivery_boy_id)},
        ip_address=ip_address,
    )
    await db.commit()
    return assignment


async def _get_assignment(db: AsyncSession, assignment_id: UUID) -> DeliveryAssignment:
    assignment = (
        await db.execute(select(DeliveryAssignment).where(DeliveryAssignment.id == assignment_id))
    ).scalar_one_or_none()
    if assignment is None:
        raise DeliveryError("NOT_FOUND", "Delivery assignment not found")
    return assignment


async def confirm_delivery_pickup(
    db: AsyncSession, *, actor, assignment_id: UUID, ip_address: str | None = None
) -> DeliveryAssignment:
    assignment = await _get_assignment(db, assignment_id)
    require_delivery_access(actor, assignment.delivery_boy_id)
    if assignment.status != DeliveryStatus.ASSIGNED:
        raise DeliveryError("INVALID_STATE", f"Cannot confirm pickup from status {assignment.status.value}")

    assignment.status = DeliveryStatus.PICKED_UP
    assignment.picked_up_at = datetime.now(UTC)
    await record_audit_event(
        db,
        action="delivery.picked_up",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="delivery_assignment",
        entity_id=str(assignment.id),
        ip_address=ip_address,
    )
    await db.commit()
    return assignment


async def submit_proof_of_delivery(
    db: AsyncSession,
    *,
    actor,
    assignment_id: UUID,
    evidence_type: PodEvidenceType,
    document_id: UUID,
    recipient_name: str,
    recipient_phone: str | None = None,
    otp_verified: bool = False,
    ip_address: str | None = None,
) -> ProofOfDelivery:
    assignment = await _get_assignment(db, assignment_id)
    require_delivery_access(actor, assignment.delivery_boy_id)
    if not recipient_name.strip():
        raise DeliveryError("VALIDATION_ERROR", "recipient_name is required")

    now = datetime.now(UTC)
    pod = ProofOfDelivery(
        delivery_assignment_id=assignment.id,
        order_id=assignment.order_id,
        evidence_type=evidence_type,
        document_id=document_id,
        recipient_name=recipient_name.strip(),
        recipient_phone=recipient_phone.strip() if recipient_phone else None,
        otp_verified=otp_verified,
        is_validated=True,
        validated_by=actor.id,
        validated_at=now,
        captured_by=actor.id,
        captured_at=now,
    )
    db.add(pod)
    await db.flush()
    await record_audit_event(
        db,
        action="delivery.pod_submitted",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="pod_record",
        entity_id=str(pod.id),
        metadata={"assignment_id": str(assignment.id)},
        ip_address=ip_address,
    )
    await db.commit()
    return pod


async def update_delivery_status(
    db: AsyncSession,
    *,
    actor,
    assignment_id: UUID,
    status: DeliveryStatus,
    ip_address: str | None = None,
) -> DeliveryAssignment:
    assignment = await _get_assignment(db, assignment_id)
    require_delivery_access(actor, assignment.delivery_boy_id)

    now = datetime.now(UTC)
    if status == DeliveryStatus.IN_TRANSIT:
        if assignment.status != DeliveryStatus.PICKED_UP:
            raise DeliveryError("INVALID_STATE", f"Cannot transition to IN_TRANSIT from {assignment.status.value}")
        assignment.status = DeliveryStatus.IN_TRANSIT
        assignment.in_transit_at = now
    elif status == DeliveryStatus.DELIVERED:
        if assignment.status not in (DeliveryStatus.PICKED_UP, DeliveryStatus.IN_TRANSIT):
            raise DeliveryError("INVALID_STATE", f"Cannot mark DELIVERED from {assignment.status.value}")
        pod = (
            await db.execute(
                select(ProofOfDelivery).where(
                    ProofOfDelivery.delivery_assignment_id == assignment.id,
                    ProofOfDelivery.is_validated.is_(True),
                )
            )
        ).scalar_one_or_none()
        if pod is None or not pod.recipient_name.strip() or pod.document_id is None:
            raise DeliveryError("POD_REQUIRED", "Delivery cannot be completed without a validated Proof of Delivery")
        assignment.status = DeliveryStatus.DELIVERED
        assignment.delivered_at = now
    else:
        raise DeliveryError("VALIDATION_ERROR", f"Unsupported status transition target: {status.value}")

    await record_audit_event(
        db,
        action=f"delivery.status_{status.value.lower()}",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="delivery_assignment",
        entity_id=str(assignment.id),
        ip_address=ip_address,
    )
    await db.commit()
    return assignment


async def mark_delivery_failed(
    db: AsyncSession,
    *,
    actor,
    assignment_id: UUID,
    failure_reason: str,
    disposition_action: str = "REATTEMPT_SCHEDULED",
    ip_address: str | None = None,
) -> DeliveryAssignment:
    assignment = await _get_assignment(db, assignment_id)
    require_delivery_access(actor, assignment.delivery_boy_id)
    if not failure_reason.strip():
        raise DeliveryError("VALIDATION_ERROR", "failure_reason is required")
    if disposition_action not in ("REATTEMPT_SCHEDULED", "RETURNED"):
        raise DeliveryError("VALIDATION_ERROR", "disposition_action must be REATTEMPT_SCHEDULED or RETURNED")
    if assignment.status == DeliveryStatus.DELIVERED:
        raise DeliveryError("INVALID_STATE", "Cannot mark an already DELIVERED assignment as FAILED")

    assignment.status = DeliveryStatus.FAILED
    assignment.failure_reason = failure_reason.strip()
    assignment.disposition_action = disposition_action
    assignment.failed_at = datetime.now(UTC)
    await record_audit_event(
        db,
        action="delivery.failed",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="delivery_assignment",
        entity_id=str(assignment.id),
        metadata={"disposition_action": disposition_action},
        ip_address=ip_address,
    )
    await db.commit()
    return assignment
