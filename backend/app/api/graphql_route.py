"""POST /graphql: the single business API endpoint (ADR-0104)."""
from __future__ import annotations

import json
import uuid

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.core.context import RequestContext
from app.graphql.runtime import MAX_QUERY_BYTES, execute_request

router = APIRouter()
MAX_BODY = MAX_QUERY_BYTES + 200_000  # query plus variables


def _correlation_id(request: Request) -> str:
    supplied = request.headers.get("x-correlation-id", "")
    try:
        return str(uuid.UUID(supplied))
    except ValueError:
        return str(uuid.uuid4())


@router.post("/graphql")
async def graphql_endpoint(request: Request):
    cid = _correlation_id(request)
    headers = {"X-Correlation-Id": cid, "Cache-Control": "no-store"}
    declared = request.headers.get("content-length")
    if declared and declared.isdigit() and int(declared) > MAX_BODY:
        return JSONResponse({"errors": [{"message": "The request is too large.", "extensions": {"code": "QUERY_TOO_COMPLEX", "correlationId": cid}}]}, status_code=413, headers=headers)
    raw = await request.body()
    if len(raw) > MAX_BODY:
        return JSONResponse({"errors": [{"message": "The request is too large.", "extensions": {"code": "QUERY_TOO_COMPLEX", "correlationId": cid}}]}, status_code=413, headers=headers)
    try:
        body = json.loads(raw)
        query = body["query"]
        variables = body.get("variables")
        if not isinstance(query, str) or not (variables is None or isinstance(variables, dict)):
            raise ValueError
    except (ValueError, KeyError, TypeError):
        return JSONResponse({"errors": [{"message": "The body must be JSON with a string query.", "extensions": {"code": "VALIDATION_FAILED", "correlationId": cid}}]}, status_code=400, headers=headers)
    auth = request.headers.get("authorization", "")
    token = auth[7:].strip() if auth.lower().startswith("bearer ") else None
    ctx = RequestContext(db=request.app.state.db, settings=request.app.state.settings, correlation_id=cid,
                         ip_address=request.client.host if request.client else None, user_agent=request.headers.get("user-agent"), bearer_token=token,
                         otp_delivery=getattr(request.app.state, "otp_delivery", None))
    payload = await execute_request(ctx, query=query, variables=variables, operation_name=body.get("operationName"))
    return JSONResponse(payload, status_code=200, headers=headers)
