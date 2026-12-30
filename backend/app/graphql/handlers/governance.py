"""Governance GraphQL operations: audit logs, health, org/branch/GST, legal, settings, exports/imports, dashboard."""
from __future__ import annotations

from datetime import date

from app.core.context import RequestContext
from app.db import tables as T
from app.graphql.handlers._common import one
from app.graphql.registry import field, operation
from app.services import governance
from app.services.shops import parse_uuid


@operation("auditLogs")
async def audit_logs(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await governance.list_audit_logs(ctx, filter=filter, first=first, after=after)


@operation("systemHealth")
async def system_health(ctx: RequestContext):
    return await governance.get_system_health(ctx)


@operation("organizationProfile")
async def organization_profile(ctx: RequestContext):
    return await governance.organization_profile(ctx)


@operation("upsertOrganization")
async def upsert_organization(ctx: RequestContext, input: dict):
    return await governance.upsert_organization(ctx, input=input)


@operation("branches")
async def branches(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await governance.list_branches(ctx, filter=filter, first=first, after=after)


@operation("upsertBranch")
async def upsert_branch(ctx: RequestContext, input: dict):
    return await governance.upsert_branch(ctx, input=input)


@operation("upsertGstRegistration")
async def upsert_gst_registration(ctx: RequestContext, input: dict):
    return await governance.upsert_gst_registration(ctx, input=input)


@operation("legalDocuments")
async def legal_documents(ctx: RequestContext, docType: str | None = None):
    return await governance.list_legal_documents(ctx, doc_type=docType)


@operation("upsertLegalDocument")
async def upsert_legal_document(ctx: RequestContext, input: dict):
    return await governance.upsert_legal_document(ctx, input=input)


@operation("updateTaxAndSystemSettings")
async def update_tax_and_system_settings(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await governance.update_tax_and_system_settings(ctx, input=input)


@operation("clientConfig")
async def client_config(ctx: RequestContext):
    return await governance.get_client_config(ctx)


@operation("createExport")
async def create_export(ctx: RequestContext, reportType: str, parameters: dict, idempotencyKey: str):
    return await governance.create_export(ctx, report_type=reportType, parameters=parameters)


@operation("exportJobs")
async def export_jobs(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await governance.list_export_jobs(ctx, filter=filter, first=first, after=after)


@operation("bulkSeedImport")
async def bulk_seed_import(ctx: RequestContext, fileId: str, idempotencyKey: str):
    return await governance.bulk_seed_import(ctx, file_id=parse_uuid(fileId, "fileId"))


@operation("dashboardMetrics")
async def dashboard_metrics(
    ctx: RequestContext, dashboard: str, warehouseId: str | None = None, dateFrom: date | None = None, dateTo: date | None = None
):
    wid = parse_uuid(warehouseId, "warehouseId") if warehouseId is not None else None
    return await governance.dashboard_metrics(ctx, dashboard=dashboard, warehouse_id=wid, date_from=dateFrom, date_to=dateTo)


@field("Branch", "organization")
async def branch_organization(source: dict, ctx: RequestContext):
    return await one(ctx, T.organizations, source.get("organizationId"))


@field("ExportJob", "file")
async def export_job_file(source: dict, ctx: RequestContext):
    return await one(ctx, T.files, source.get("fileId"))


@field("ExportJob", "warehouse")
async def export_job_warehouse(source: dict, ctx: RequestContext):
    return await one(ctx, T.warehouses, source.get("warehouseId"))


@field("ImportJob", "file")
async def import_job_file(source: dict, ctx: RequestContext):
    return await one(ctx, T.files, source.get("fileId"))


@field("ImportJob", "warehouse")
async def import_job_warehouse(source: dict, ctx: RequestContext):
    return await one(ctx, T.warehouses, source.get("warehouseId"))
